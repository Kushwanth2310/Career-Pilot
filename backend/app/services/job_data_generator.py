
import json
import random
from pathlib import Path


RANDOM_SEED = 42
TOTAL_JOBS = 200

OUTPUT_DIR = Path(__file__).resolve().parent.parent / "data"
OUTPUT_FILE = OUTPUT_DIR / "jobs.json"


ROLE_TEMPLATES = [
    {
        "category": "Software Engineering",
        "titles": [
            "Software Engineer",
            "Junior Software Engineer",
            "Associate Software Engineer",
            "Software Development Engineer"
        ],
        "skills": ["Python", "Java", "C++", "SQL", "Git", "Data Structures"],
        "preferred": ["Docker", "Linux", "REST APIs"]
    },
    {
        "category": "Full Stack Development",
        "titles": [
            "Full Stack Developer",
            "MERN Stack Developer",
            "Full Stack Engineer",
            "Web Application Developer"
        ],
        "skills": ["React", "JavaScript", "Node.js", "Express", "MongoDB", "HTML", "CSS"],
        "preferred": ["TypeScript", "Tailwind CSS", "Redis"]
    },
    {
        "category": "AI / ML Engineering",
        "titles": [
            "AI Engineer",
            "Machine Learning Engineer",
            "Junior AI Developer",
            "Applied AI Engineer"
        ],
        "skills": ["Python", "Machine Learning", "NumPy", "Pandas", "Scikit-learn"],
        "preferred": ["PyTorch", "TensorFlow", "LLM", "RAG"]
    },
    {
        "category": "Data Engineering / Analytics",
        "titles": [
            "Data Analyst",
            "Data Engineer",
            "Business Intelligence Analyst",
            "Junior Data Scientist"
        ],
        "skills": ["Python", "SQL", "Pandas", "Excel", "Data Analysis"],
        "preferred": ["Power BI", "Tableau", "Apache Spark"]
    },
    {
        "category": "Backend Development",
        "titles": [
            "Backend Developer",
            "Python Backend Engineer",
            "API Developer",
            "Backend Software Engineer"
        ],
        "skills": ["Python", "FastAPI", "PostgreSQL", "SQL", "REST APIs"],
        "preferred": ["Redis", "Docker", "AWS"]
    },
    {
        "category": "Frontend Development",
        "titles": [
            "Frontend Developer",
            "React Developer",
            "UI Engineer",
            "Frontend Software Engineer"
        ],
        "skills": ["React", "JavaScript", "HTML", "CSS", "TypeScript"],
        "preferred": ["Tailwind CSS", "Figma", "Next.js"]
    },
    {
        "category": "Cloud / DevOps",
        "titles": [
            "Cloud Engineer",
            "DevOps Engineer",
            "Junior Cloud Developer",
            "Infrastructure Engineer"
        ],
        "skills": ["Linux", "Docker", "Git", "AWS", "CI/CD"],
        "preferred": ["Kubernetes", "Terraform", "Jenkins"]
    }
]


COMPANIES = [
    "Northstar Sample Systems",
    "Vertex Sample Technologies",
    "BlueOrbit Sample Labs",
    "NovaBridge Sample Solutions",
    "Pinnacle Sample Digital",
    "CloudSpring Sample Software",
    "QuantumLeaf Sample Innovations",
    "NextWave Sample Technologies",
    "BrightPath Sample Analytics",
    "CoreStack Sample Systems"
]


LOCATIONS = [
    "Bengaluru",
    "Hyderabad",
    "Mumbai",
    "Pune",
    "Chennai",
    "Delhi NCR",
    "Gurugram",
    "Noida"
]


WORK_MODES = ["Remote", "Hybrid", "On-site"]


def generate_description(title, required, preferred, category):
    required_text = ", ".join(required)
    preferred_text = ", ".join(preferred)

    return (
        f"This is a synthetic sample listing for a {title} role "
        f"in the {category} domain. "
        f"The selected candidate will contribute to software "
        f"development, technical problem-solving and team projects. "
        f"Required technical skills include {required_text}. "
        f"Additional preferred skills include {preferred_text}. "
        f"Candidates should demonstrate programming fundamentals, "
        f"problem-solving ability, communication and collaboration."
    )


def generate_jobs():
    random.seed(RANDOM_SEED)

    jobs = []

    for index in range(1, TOTAL_JOBS + 1):
        template = ROLE_TEMPLATES[
            (index - 1) % len(ROLE_TEMPLATES)
        ]

        title = random.choice(template["titles"])
        required = random.sample(
            template["skills"],
            k=min(len(template["skills"]), random.randint(3, 5))
        )

        preferred = random.sample(
            template["preferred"],
            k=min(len(template["preferred"]), random.randint(1, 2))
        )

        salary_min = random.randrange(
            400000,
            1200000,
            100000
        )

        salary_max = salary_min + random.randrange(
            200000,
            700000,
            100000
        )

        location = random.choice(LOCATIONS)
        work_mode = random.choice(WORK_MODES)
        company = random.choice(COMPANIES)

        job = {
            "external_id": f"SAMPLE-{index:04d}",
            "company": f"{company} {index:03d}",
            "title": title,
            "description": generate_description(
                title,
                required,
                preferred,
                template["category"]
            ),
            "required_skills": required,
            "preferred_skills": preferred,
            "location": location,
            "work_mode": work_mode,
            "salary_min": salary_min,
            "salary_max": salary_max
        }

        jobs.append(job)

    return jobs


def main():
    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    jobs = generate_jobs()

    with OUTPUT_FILE.open(
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            jobs,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("=" * 50)
    print("CAREERPILOT JOB DATA GENERATOR")
    print("=" * 50)
    print(f"Total jobs generated: {len(jobs)}")
    print(f"Output file: {OUTPUT_FILE}")

    categories = {}

    for job in jobs:
        # Categories are assigned through the
        # deterministic role-template sequence.
        category = next(
            template["category"]
            for template in ROLE_TEMPLATES
            if job["title"] in template["titles"]
        )

        categories[category] = categories.get(category, 0) + 1

    print("\nCategory distribution:")

    for category, count in categories.items():
        print(f"{category}: {count}")

    print("\nDataset generation completed.")


if __name__ == "__main__":
    main()
