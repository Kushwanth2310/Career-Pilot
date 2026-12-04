
import logging
import re

from sqlalchemy.orm import Session

from app.models import Candidate, Resume, Preference, Job

from app.services.hybrid_retrieval import hybrid_search
from app.services.skill_normalizer import normalize_skill
from app.services.match_explainer import generate_match_explanation


logger = logging.getLogger(__name__)


# -----------------------------------------
# SCORING WEIGHTS
# -----------------------------------------

WEIGHTS = {
    "required_skills": 50,
    "preferred_skills": 15,
    "target_role": 15,
    "location": 10,
    "work_mode": 5,
    "salary": 5
}


# -----------------------------------------
# 1. NORMALIZATION UTILITIES
# -----------------------------------------

def clean_list(values):

    if not isinstance(values, list):
        return []

    return [
        str(value).strip()
        for value in values
        if value and str(value).strip()
    ]


def normalize_text(value):

    if not value:
        return ""

    return re.sub(
        r"\s+",
        " ",
        str(value).lower().strip()
    )


def normalized_skill_set(skills):

    return {
        normalize_skill(skill)
        for skill in clean_list(skills)
        if normalize_skill(skill)
    }


# -----------------------------------------
# 2. EXTRACT CANDIDATE SKILLS
# -----------------------------------------

def extract_candidate_skills(profile):

    if not isinstance(profile, dict):
        return []

    skills = profile.get("skills", [])

    if isinstance(skills, dict):
        skills = list(skills.keys())

    if not isinstance(skills, list):
        return []

    return sorted(
        normalized_skill_set(skills)
    )


# -----------------------------------------
# 3. BUILD CANDIDATE SEARCH QUERY
# -----------------------------------------

def build_candidate_query(profile, preference):

    candidate_skills = extract_candidate_skills(
        profile
    )

    target_roles = clean_list(
        preference.target_roles
    )

    preferred_skills = clean_list(
        preference.preferred_skills
    )

    query_parts = (
        target_roles
        + candidate_skills
        + preferred_skills
    )

    # Remove duplicates while preserving order.
    unique_parts = list(
        dict.fromkeys(query_parts)
    )

    return " ".join(unique_parts)


# -----------------------------------------
# 4. REQUIRED SKILL COVERAGE
# -----------------------------------------

def calculate_required_skill_match(
    candidate_skills,
    job_required_skills
):

    candidate_set = normalized_skill_set(
        candidate_skills
    )

    required_set = normalized_skill_set(
        job_required_skills
    )

    matched = sorted(
        candidate_set & required_set
    )

    missing = sorted(
        required_set - candidate_set
    )

    if not required_set:

        return {
            "score": None,
            "matched": matched,
            "missing": missing,
            "percentage": None
        }

    score = (
        len(matched) / len(required_set)
    )

    return {
        "score": score,
        "matched": matched,
        "missing": missing,
        "percentage": round(score * 100, 2)
    }


# -----------------------------------------
# 5. PREFERRED SKILL ALIGNMENT
# -----------------------------------------

def calculate_preferred_skill_match(
    candidate_preferred_skills,
    job
):

    preferred_set = normalized_skill_set(
        candidate_preferred_skills
    )

    job_skill_set = (
        normalized_skill_set(
            job.required_skills or []
        )
        |
        normalized_skill_set(
            job.preferred_skills or []
        )
    )

    matched = sorted(
        preferred_set & job_skill_set
    )

    missing = sorted(
        preferred_set - job_skill_set
    )

    if not preferred_set:

        return {
            "score": None,
            "matched": matched,
            "missing": missing
        }

    score = (
        len(matched) / len(preferred_set)
    )

    return {
        "score": score,
        "matched": matched,
        "missing": missing
    }


# -----------------------------------------
# 6. TARGET ROLE RELEVANCE
# -----------------------------------------

def calculate_role_score(job, target_roles):

    if not target_roles:
        return None

    title = normalize_text(job.title)

    best_score = 0

    for role in target_roles:

        role = normalize_text(role)

        if not role:
            continue

        if role == title:
            return 1.0

        if role in title or title in role:

            best_score = max(
                best_score,
                1.0
            )

            continue

        role_tokens = set(
            re.findall(r"\w+", role)
        )

        title_tokens = set(
            re.findall(r"\w+", title)
        )

        if role_tokens:

            overlap = len(
                role_tokens & title_tokens
            )

            score = (
                overlap / len(role_tokens)
            )

            best_score = max(
                best_score,
                score
            )

    return best_score


# -----------------------------------------
# 7. LOCATION RELEVANCE
# -----------------------------------------

def calculate_location_score(
    job,
    preferred_locations
):

    if not preferred_locations:
        return None

    job_location = normalize_text(
        job.location
    )

    job_mode = normalize_text(
        job.work_mode
    )

    for location in preferred_locations:

        location = normalize_text(location)

        # Remote is treated as a location preference.
        if location == "remote":

            if job_mode == "remote":
                return 1.0

        elif location == job_location:
            return 1.0

    return 0.0


# -----------------------------------------
# 8. WORK MODE RELEVANCE
# -----------------------------------------

def calculate_work_mode_score(
    job,
    preference
):

    if not preference.work_mode:
        return None

    return float(
        normalize_text(job.work_mode)
        == normalize_text(preference.work_mode)
    )


# -----------------------------------------
# 9. SALARY COMPATIBILITY
# -----------------------------------------

def calculate_salary_score(
    job,
    preference
):

    minimum_salary = preference.minimum_salary

    if minimum_salary is None:
        return None

    if job.salary_max is None:
        return 0.0

    return float(
        job.salary_max >= minimum_salary
    )


# -----------------------------------------
# 10. HARD EXCLUSION FILTER
# -----------------------------------------

def get_excluded_skill_matches(
    job,
    preference
):

    excluded_skills = normalized_skill_set(
        preference.excluded_skills
    )

    job_skills = (
        normalized_skill_set(
            job.required_skills or []
        )
        |
        normalized_skill_set(
            job.preferred_skills or []
        )
    )

    return sorted(
        excluded_skills & job_skills
    )


def is_job_excluded(job, preference):

    return bool(
        get_excluded_skill_matches(
            job,
            preference
        )
    )


# -----------------------------------------
# 11. WEIGHTED COMPATIBILITY CALCULATION
# -----------------------------------------

def calculate_job_match(
    job,
    profile,
    preference
):

    candidate_skills = extract_candidate_skills(
        profile
    )

    # Required skill matching.
    required_match = calculate_required_skill_match(
        candidate_skills,
        job.required_skills or []
    )

    # Candidate preference alignment.
    preferred_match = calculate_preferred_skill_match(
        preference.preferred_skills or [],
        job
    )

    # Other compatibility dimensions.
    role_score = calculate_role_score(
        job,
        clean_list(preference.target_roles)
    )

    location_score = calculate_location_score(
        job,
        clean_list(preference.preferred_locations)
    )

    work_mode_score = calculate_work_mode_score(
        job,
        preference
    )

    salary_score = calculate_salary_score(
        job,
        preference
    )

    components = {
        "required_skills": required_match["score"],
        "preferred_skills": preferred_match["score"],
        "target_role": role_score,
        "location": location_score,
        "work_mode": work_mode_score,
        "salary": salary_score
    }

    # Only applicable components contribute.
    weighted_score = 0.0
    active_weight = 0

    for component, score in components.items():

        if score is None:
            continue

        weight = WEIGHTS[component]

        weighted_score += (
            score * weight
        )

        active_weight += weight

    # Normalize when some preference dimensions
    # are not configured.
    final_score = (
        (weighted_score / active_weight) * 100
        if active_weight
        else 0
    )

    # Score breakdown contains weighted points.
    score_breakdown = {}

    for component, score in components.items():

        if score is None:

            score_breakdown[component] = None

        else:

            score_breakdown[component] = round(
                score * WEIGHTS[component],
                2
            )

    return {

        "job_id": job.id,
        "external_id": job.external_id,

        "title": job.title,
        "company": job.company,

        "location": job.location,
        "work_mode": job.work_mode,

        "salary_min": job.salary_min,
        "salary_max": job.salary_max,

        "match_score": round(
            final_score,
            2
        ),

        "score_breakdown": score_breakdown,

        "matched_required_skills": (
            required_match["matched"]
        ),

        "missing_required_skills": (
            required_match["missing"]
        ),

        "matched_preferred_skills": (
            preferred_match["matched"]
        ),

        "missing_preferred_skills": (
            preferred_match["missing"]
        ),

        "excluded_skill_matches": []
    }


# -----------------------------------------
# 12. CANDIDATE RECOMMENDATION PIPELINE
# -----------------------------------------

def recommend_jobs(
    db: Session,
    candidate_id: int,
    top_k: int = 10
):

    if top_k < 1 or top_k > 100:

        raise ValueError(
            "top_k must be between 1 and 100"
        )

    # Fetch candidate.
    candidate = (
        db.query(Candidate)
        .filter(
            Candidate.id == candidate_id
        )
        .first()
    )

    if not candidate:
        raise ValueError("Candidate not found")

    # Fetch preferences.
    preference = (
        db.query(Preference)
        .filter(
            Preference.candidate_id == candidate_id
        )
        .first()
    )

    if not preference:
        raise ValueError(
            "Candidate preferences not found"
        )

    # Fetch latest resume.
    resume = (
        db.query(Resume)
        .filter(
            Resume.candidate_id == candidate_id
        )
        .order_by(
            Resume.id.desc()
        )
        .first()
    )

    if (
        not resume
        or not isinstance(resume.parsed_data, dict)
    ):

        raise ValueError(
            "Parsed candidate profile not found"
        )

    profile = resume.parsed_data

    # Build personalized retrieval query.
    candidate_query = build_candidate_query(
        profile,
        preference
    )

    if not candidate_query.strip():

        raise ValueError(
            "Insufficient candidate profile information"
        )

    # -------------------------------------
    # Hybrid retrieval
    # -------------------------------------

    retrieved_jobs = hybrid_search(
        db=db,
        query=candidate_query,
        top_k=100,
        candidate_k=100
    )

    if not retrieved_jobs:
        return []

    retrieved_ids = [
        result["job_id"]
        for result in retrieved_jobs
    ]

    jobs = (
        db.query(Job)
        .filter(
            Job.id.in_(retrieved_ids)
        )
        .all()
    )

    job_lookup = {
        job.id: job
        for job in jobs
    }

    recommendations = []
    excluded_count = 0

    # -------------------------------------
    # Candidate-job matching
    # -------------------------------------

    for retrieved in retrieved_jobs:

        job = job_lookup.get(
            retrieved["job_id"]
        )

        if not job:
            continue

        # Exclude jobs containing unwanted skills.
        if is_job_excluded(job, preference):

            excluded_count += 1
            continue

        # Calculate deterministic compatibility.
        match = calculate_job_match(
            job=job,
            profile=profile,
            preference=preference
        )

        # Attach hybrid retrieval evidence.
        match["retrieval"] = {

            "rrf_rank": retrieved["final_rank"],

            "rrf_score": retrieved["rrf_score"],

            "dense_rank": retrieved["dense_rank"],

            "bm25_rank": retrieved["bm25_rank"]
        }

        # Generate deterministic explanation.
        match["explanation"] = (
            generate_match_explanation(
                match,
                preference=preference
            )
        )

        recommendations.append(match)

    # -------------------------------------
    # Final ranking
    # -------------------------------------

    recommendations.sort(
        key=lambda item: (
            -item["match_score"],
            item["retrieval"]["rrf_rank"]
        )
    )

    logger.info(
        "Candidate %s: %s recommendations, %s excluded jobs",
        candidate_id,
        len(recommendations),
        excluded_count
    )

    return recommendations[:top_k]


# -----------------------------------------
# 13. COMMAND-LINE TEST
# -----------------------------------------

def main():

    from app.database import SessionLocal

    db = SessionLocal()

    try:

        candidate_id = 1

        print("=" * 65)

        print(
            "CAREERPILOT CANDIDATE MATCHING "
            "WITH EXPLANATIONS"
        )

        print("=" * 65)

        results = recommend_jobs(
            db=db,
            candidate_id=candidate_id,
            top_k=10
        )

        if not results:

            print(
                "No eligible recommendations found."
            )

            return

        for result in results:

            print("\n" + "-" * 65)

            print(
                f"Job: {result['title']}"
            )

            print(
                f"Company: {result['company']}"
            )

            print(
                f"Compatibility: "
                f"{result['match_score']}/100"
            )

            print(
                f"Location: {result['location']}"
            )

            print(
                f"Work mode: {result['work_mode']}"
            )

            print(
                "Matched required skills: "
                + ", ".join(
                    result["matched_required_skills"]
                )
            )

            print(
                "Missing required skills: "
                + ", ".join(
                    result["missing_required_skills"]
                )
            )

            print(
                "Matched preferred skills: "
                + ", ".join(
                    result["matched_preferred_skills"]
                )
            )

            print("\nScore breakdown:")

            for component, score in (
                result["score_breakdown"].items()
            ):

                if score is None:

                    print(
                        f"  {component}: Not applicable"
                    )

                else:

                    print(
                        f"  {component}: {score}"
                    )

            # ---------------------------------
            # Explanation output
            # ---------------------------------

            explanation = result["explanation"]

            print("\nWHY THIS JOB MATCHES")

            print(
                explanation["summary"]
            )

            print(
                f"Assessment: {explanation['assessment']}"
            )

            print("\nStrengths:")

            for item in explanation["strengths"]:
                print(f"- {item}")

            print("\nSkill gaps:")

            for item in explanation["skill_gaps"]:
                print(f"- {item}")

            print("\nPreference alignment:")

            for item in explanation["preference_alignment"]:
                print(f"- {item}")

            print(
                "\nHybrid retrieval rank: "
                f"{result['retrieval']['rrf_rank']}"
            )

        print(
            "\nCandidate matching completed successfully."
        )

    except Exception as exc:

        logger.exception(
            "Candidate matching failed"
        )

        print(
            f"\nMatching failed: {exc}"
        )

    finally:
        db.close()


if __name__ == "__main__":

    logging.basicConfig(
        level=logging.INFO
    )

    main()
