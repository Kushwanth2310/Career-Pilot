
import re
from collections import defaultdict


# -----------------------------------------
# Canonical skill mappings
# -----------------------------------------

SKILL_ALIASES = {
    "react": [
        "react.js",
        "reactjs",
        "react"
    ],
    "javascript": [
        "javascript",
        "js",
        "ecmascript",
        "javascript es6",
        "javascript es6+",
        "javascript (es6+)",
        "es6",
        "es6+"
    ],
    "typescript": [
        "typescript",
        "ts"
    ],
    "node.js": [
        "node.js",
        "nodejs",
        "node",
        "node js",
        "node.js runtime",
        "nodejs runtime",
        "node runtime"
    ],
    "next.js": [
        "next.js",
        "nextjs"
    ],
    "python": [
        "python",
        "python3",
        "python 3",
        "python 3.x",
        "python 3.6",
        "python 3.7",
        "python 3.8",
        "python 3.9",
    ],
    "c++": [
        "c++",
        "cpp"
    ],
    "c": [
        "c language",
        "c programming"
    ],
    "machine learning": [
        "machine learning",
        "ml"
    ],
    "deep learning": [
        "deep learning",
        "dl"
    ],
    "scikit-learn": [
        "scikit-learn",
        "sklearn"
    ],
    "postgresql": [
        "postgresql",
        "postgres",
        "psql"
    ],
    "mongodb": [
        "mongodb",
        "mongo"
    ],
    "fastapi": [
        "fastapi",
        "fast api"
    ],
    "html": [
        "html",
        "html5"
    ],
    "css": [
        "css",
        "css3"
    ],
    "tailwind css": [
        "tailwind",
        "tailwind css"
    ],
    "rest api": [
        "rest api",
        "rest apis",
        "restful api",
        "restful apis"
    ],
    "large language models": [
        "llm",
        "llms",
        "large language model",
        "large language models"
    ],
    "retrieval augmented generation": [
        "rag",
        "retrieval augmented generation"
    ],
    "power bi": [
        "power bi",
        "powerbi"
    ]
}


# -----------------------------------------
# Build reverse lookup
# -----------------------------------------

ALIAS_TO_CANONICAL = {}

for canonical, aliases in SKILL_ALIASES.items():
    ALIAS_TO_CANONICAL[canonical] = canonical

    for alias in aliases:
        ALIAS_TO_CANONICAL[alias.lower()] = canonical


# -----------------------------------------
# Normalize one skill
# -----------------------------------------

def normalize_skill(skill: str) -> str:

    if not isinstance(skill, str):
        return ""

    cleaned = skill.strip().lower()

    if not cleaned:
        return ""

    cleaned = re.sub(r"\s+", " ", cleaned)

    return ALIAS_TO_CANONICAL.get(
        cleaned,
        cleaned
    )


# -----------------------------------------
# Normalize a skill collection
# -----------------------------------------

def normalize_skills(skills: list[str]) -> list[str]:

    normalized = []

    seen = set()

    for skill in skills:

        canonical = normalize_skill(skill)

        if canonical and canonical not in seen:
            normalized.append(canonical)
            seen.add(canonical)

    return normalized


# -----------------------------------------
# Normalize candidate profile skills
# -----------------------------------------

def normalize_candidate_skills(
    profile: dict
) -> dict:

    normalized_profile = profile.copy()

    normalized_profile["skills"] = normalize_skills(
        profile.get("skills", [])
    )

    return normalized_profile


# -----------------------------------------
# Normalize job skills
# -----------------------------------------

def normalize_job_skills(job: dict) -> dict:

    normalized_job = job.copy()

    normalized_job["required_skills"] = normalize_skills(
        job.get("required_skills", [])
    )

    normalized_job["preferred_skills"] = normalize_skills(
        job.get("preferred_skills", [])
    )

    return normalized_job


# -----------------------------------------
# Compare candidate and job skills
# -----------------------------------------

def compare_skills(
    candidate_skills: list[str],
    required_skills: list[str],
    preferred_skills: list[str]
) -> dict:

    candidate = set(normalize_skills(candidate_skills))
    required = set(normalize_skills(required_skills))
    preferred = set(normalize_skills(preferred_skills))

    matched_required = sorted(candidate & required)
    missing_required = sorted(required - candidate)

    matched_preferred = sorted(candidate & preferred)

    return {
        "matched_required": matched_required,
        "missing_required": missing_required,
        "matched_preferred": matched_preferred,
        "required_match_count": len(matched_required),
        "required_skill_count": len(required),
        "preferred_match_count": len(matched_preferred)
    }
