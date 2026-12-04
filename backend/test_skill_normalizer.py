
from app.services.skill_normalizer import (
    normalize_skills,
    compare_skills
)


candidate_skills = [
    "React.js",
    "JavaScript (ES6+)",
    "Python",
    "PostgreSQL",
    "FastAPI",
    "C++",
    "HTML5",
    "CSS3"
]

normalized = normalize_skills(candidate_skills)

print("Original skills:")
print(candidate_skills)

print("\nNormalized skills:")
print(normalized)

print("\nSkill comparison:")

result = compare_skills(
    candidate_skills=candidate_skills,
    required_skills=[
        "React",
        "Python",
        "Node.js",
        "Postgres",
        "HTML"
    ],
    preferred_skills=[
        "Fast API",
        "Docker"
    ]
)

print(result)
