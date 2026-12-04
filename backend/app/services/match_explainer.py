
def generate_match_explanation(match: dict, preference=None) -> dict:

    title = match.get("title", "This role")
    company = match.get("company", "the employer")
    score = match.get("match_score", 0)

    matched = match.get("matched_required_skills", [])
    missing = match.get("missing_required_skills", [])
    preferred = match.get("matched_preferred_skills", [])

    breakdown = match.get("score_breakdown", {})

    strengths = []
    gaps = []
    preference_alignment = []

    def normalize(value):
        return str(value or "").strip().lower()

    # -------------------------------------
    # 1. Required skill analysis
    # -------------------------------------

    if matched:
        strengths.append(
            "Your existing skills match these job requirements: "
            + ", ".join(matched)
            + "."
        )

    if missing:
        gaps.append(
            "Consider developing these missing required skills: "
            + ", ".join(missing)
            + "."
        )
    elif matched:
        strengths.append(
            "You currently match all listed required skills."
        )

    # -------------------------------------
    # 2. Preferred skill alignment
    # -------------------------------------

    if preferred:
        preference_alignment.append(
            "This role includes skills you want to work with: "
            + ", ".join(preferred)
            + "."
        )

    # -------------------------------------
    # 3. Target role alignment
    # -------------------------------------

    role_points = breakdown.get("target_role")

    if role_points is not None:

        if role_points > 0:
            strengths.append(
                "The job title aligns with at least one "
                "of your target career roles."
            )
        else:
            gaps.append(
                "The job title does not closely match "
                "your saved target roles."
            )

    # -------------------------------------
    # 4. Location alignment
    # -------------------------------------

    location_points = breakdown.get("location")

    if location_points is not None:

        preferred_locations = [
            normalize(location)
            for location in getattr(
                preference,
                "preferred_locations",
                []
            )
        ] if preference else []

        job_location = normalize(
            match.get("location")
        )

        job_mode = normalize(
            match.get("work_mode")
        )

        remote_preferred = (
            "remote" in preferred_locations
        )

        city_match = (
            job_location in preferred_locations
            and job_location != "remote"
        )

        remote_match = (
            remote_preferred
            and job_mode == "remote"
        )

        if city_match:

            preference_alignment.append(
                f"The job location ({match.get('location')}) "
                "matches one of your preferred cities."
            )

        elif remote_match:

            preference_alignment.append(
                "This job offers Remote work, which matches "
                "your Remote location preference."
            )

        else:

            gaps.append(
                f"The job location ({match.get('location')}) "
                "does not match your saved location preferences."
            )

    # -------------------------------------
    # 5. Work mode alignment
    # -------------------------------------

    preferred_mode = normalize(
        getattr(preference, "work_mode", None)
    )

    job_mode = normalize(
        match.get("work_mode")
    )

    if preferred_mode:

        if job_mode == preferred_mode:

            preference_alignment.append(
                f"The {match.get('work_mode')} work mode "
                "matches your saved preference."
            )

        else:

            gaps.append(
                f"The {match.get('work_mode')} work mode "
                f"differs from your preferred "
                f"{getattr(preference, 'work_mode')} work mode."
            )

    # -------------------------------------
    # 6. Salary alignment
    # -------------------------------------

    salary_points = breakdown.get("salary")

    if salary_points is not None:

        if salary_points > 0:

            preference_alignment.append(
                "The listed maximum salary meets or exceeds "
                "your minimum salary expectation."
            )

        else:

            gaps.append(
                "The listed maximum salary does not meet "
                "your minimum salary expectation, or salary "
                "information is unavailable."
            )

    # -------------------------------------
    # 7. Overall compatibility assessment
    # -------------------------------------

    if score >= 80:
        assessment = "Strong compatibility"

    elif score >= 65:
        assessment = "Good compatibility"

    elif score >= 50:
        assessment = "Moderate compatibility"

    else:
        assessment = "Limited compatibility"

    summary = (
        f"{title} at {company} has a compatibility score "
        f"of {score}/100. {assessment} based on your "
        "stored skills and career preferences."
    )

    # -------------------------------------
    # 8. Default explanations
    # -------------------------------------

    if not strengths:
        strengths.append(
            "No strong matching signals were identified "
            "in the available job data."
        )

    if not gaps:
        gaps.append(
            "No significant skill or preference gaps "
            "were identified in the available job data."
        )

    if not preference_alignment:
        preference_alignment.append(
            "No additional preference alignment "
            "was identified."
        )

    # -------------------------------------
    # 9. Structured response
    # -------------------------------------

    return {
        "summary": summary,
        "assessment": assessment,
        "strengths": strengths,
        "skill_gaps": gaps,
        "preference_alignment": preference_alignment
    }
