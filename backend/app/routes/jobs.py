
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.database import get_db
from app.models import Job
from app.job_schemas import JobResponse


router = APIRouter(
    prefix="/jobs",
    tags=["Jobs"]
)


# -----------------------------------------
# 1. List jobs with pagination
# -----------------------------------------

@router.get(
    "/",
    response_model=list[JobResponse]
)
def get_jobs(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db)
):
    return (
        db.query(Job)
        .order_by(Job.id.asc())
        .offset(offset)
        .limit(limit)
        .all()
    )


# -----------------------------------------
# 2. Search jobs
# -----------------------------------------

@router.get(
    "/search",
    response_model=list[JobResponse]
)
def search_jobs(
    q: str | None = Query(default=None, min_length=1),
    location: str | None = None,
    work_mode: str | None = None,
    minimum_salary: float | None = Query(default=None, ge=0),
    maximum_salary: float | None = Query(default=None, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db)
):
    query = db.query(Job)

    # Search title, company and description
    if q:
        search_term = f"%{q.strip()}%"

        query = query.filter(
            or_(
                Job.title.ilike(search_term),
                Job.company.ilike(search_term),
                Job.description.ilike(search_term)
            )
        )

    # Filter by location
    if location:
        query = query.filter(
            Job.location.ilike(f"%{location.strip()}%")
        )

    # Filter by work mode
    if work_mode:
        normalized_mode = work_mode.strip().lower()

        allowed_modes = {
            "remote": "Remote",
            "hybrid": "Hybrid",
            "on-site": "On-site",
            "onsite": "On-site"
        }

        if normalized_mode not in allowed_modes:
            raise HTTPException(
                status_code=400,
                detail="Work mode must be Remote, Hybrid or On-site"
            )

        query = query.filter(
            Job.work_mode == allowed_modes[normalized_mode]
        )

    # A job qualifies if its maximum salary
    # reaches the candidate's minimum expectation.
    if minimum_salary is not None:
        query = query.filter(
            Job.salary_max >= minimum_salary
        )

    # A job qualifies if its minimum salary
    # does not exceed the supplied upper limit.
    if maximum_salary is not None:
        query = query.filter(
            Job.salary_min <= maximum_salary
        )

    if (
        minimum_salary is not None
        and maximum_salary is not None
        and minimum_salary > maximum_salary
    ):
        raise HTTPException(
            status_code=400,
            detail="Minimum salary cannot exceed maximum salary"
        )

    return (
        query
        .order_by(Job.id.asc())
        .offset(offset)
        .limit(limit)
        .all()
    )


# -----------------------------------------
# 3. Retrieve one job by database ID
# -----------------------------------------

@router.get(
    "/{job_id}",
    response_model=JobResponse
)
def get_job(
    job_id: int,
    db: Session = Depends(get_db)
):
    job = db.get(Job, job_id)

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Job not found"
        )

    return job
