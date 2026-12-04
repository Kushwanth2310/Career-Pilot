
import json
import logging

from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.database import SessionLocal
from app.models import Job


logger = logging.getLogger(__name__)

DATASET_PATH = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "jobs.json"
)


# -----------------------------------------
# 1. Job data validation
# -----------------------------------------

class JobRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    external_id: str = Field(min_length=1)
    company: str = Field(min_length=1)
    title: str = Field(min_length=1)
    description: str = Field(min_length=1)

    required_skills: list[str] = Field(default_factory=list)
    preferred_skills: list[str] = Field(default_factory=list)

    location: str = Field(min_length=1)
    work_mode: str

    salary_min: float = Field(ge=0)
    salary_max: float = Field(ge=0)

    @field_validator(
        "external_id",
        "company",
        "title",
        "description",
        "location"
    )
    @classmethod
    def validate_non_empty_strings(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("Field cannot be empty")

        return value

    @field_validator("work_mode")
    @classmethod
    def validate_work_mode(cls, value):
        allowed = {"Remote", "Hybrid", "On-site"}

        if value not in allowed:
            raise ValueError(
                "Work mode must be Remote, Hybrid or On-site"
            )

        return value

    @field_validator("required_skills", "preferred_skills")
    @classmethod
    def validate_skills(cls, values):
        cleaned = []

        for skill in values:
            skill = skill.strip()

            if not skill:
                raise ValueError("Skills cannot contain empty values")

            cleaned.append(skill)

        return cleaned

    @model_validator(mode="after")
    def validate_salary_range(self):
        if self.salary_min > self.salary_max:
            raise ValueError(
                "Minimum salary cannot exceed maximum salary"
            )

        return self


# -----------------------------------------
# 2. Load and validate the dataset
# -----------------------------------------

def load_job_dataset() -> tuple[list[JobRecord], int]:

    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Job dataset not found: {DATASET_PATH}"
        )

    with DATASET_PATH.open(
        "r",
        encoding="utf-8"
    ) as file:
        raw_jobs = json.load(file)

    if not isinstance(raw_jobs, list):
        raise ValueError(
            "Job dataset must contain a JSON array"
        )

    valid_jobs = []
    failed_records = 0
    seen_ids = set()

    for index, raw_job in enumerate(raw_jobs):

        try:
            job = JobRecord.model_validate(raw_job)

            if job.external_id in seen_ids:
                raise ValueError(
                    f"Duplicate external ID: {job.external_id}"
                )

            seen_ids.add(job.external_id)
            valid_jobs.append(job)

        except Exception as exc:
            failed_records += 1

            logger.warning(
                "Skipping invalid job record at index %s: %s",
                index,
                exc
            )

    return valid_jobs, failed_records


# -----------------------------------------
# 3. Ingest jobs into PostgreSQL
# -----------------------------------------

def ingest_jobs(db: Session) -> dict:

    jobs, failed_records = load_job_dataset()

    external_ids = [
        job.external_id
        for job in jobs
    ]

    existing_ids = set()

    if external_ids:
        existing_ids = set(
            db.query(Job.external_id)
            .filter(Job.external_id.in_(external_ids))
            .all()
        )

        # SQLAlchemy returns one-element tuples.
        existing_ids = {
            row[0] for row in existing_ids
        }

    new_jobs = []
    skipped_records = 0

    for job in jobs:

        if job.external_id in existing_ids:
            skipped_records += 1
            continue

        new_jobs.append(
            Job(
                external_id=job.external_id,
                company=job.company,
                title=job.title,
                description=job.description,
                required_skills=job.required_skills,
                preferred_skills=job.preferred_skills,
                location=job.location,
                work_mode=job.work_mode,
                salary_min=job.salary_min,
                salary_max=job.salary_max
            )
        )

    try:
        db.add_all(new_jobs)
        db.commit()

    except SQLAlchemyError:
        db.rollback()

        logger.exception("Job ingestion database transaction failed")

        raise RuntimeError(
            "Unable to insert jobs into PostgreSQL"
        )

    return {
        "total_records": len(jobs) + failed_records,
        "valid_records": len(jobs),
        "inserted_records": len(new_jobs),
        "skipped_records": skipped_records,
        "failed_records": failed_records
    }


# -----------------------------------------
# 4. Command-line execution
# -----------------------------------------

def main():

    db = SessionLocal()

    try:
        result = ingest_jobs(db)

        print("=" * 50)
        print("CAREERPILOT JOB INGESTION")
        print("=" * 50)

        for key, value in result.items():
            print(f"{key.replace('_', ' ').title()}: {value}")

        print("\nJob ingestion completed.")

    except Exception as exc:
        print(f"\nJob ingestion failed: {exc}")

    finally:
        db.close()


if __name__ == "__main__":
    main()
