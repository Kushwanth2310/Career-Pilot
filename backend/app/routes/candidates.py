
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.database import get_db
from app.models import Candidate, Resume, Preference

from app.schemas import (
    CandidateCreate,
    CandidateResponse,
    CandidateProfileResponse,
    ResumeResponse,
    PreferenceCreate,
    PreferenceUpdate,
    PreferenceResponse
)


router = APIRouter(
    prefix="/candidates",
    tags=["Candidates"]
)


# -----------------------------------------
# 1. Create a candidate
# -----------------------------------------

@router.post(
    "/",
    response_model=CandidateResponse,
    status_code=201
)
def create_candidate(
    candidate_data: CandidateCreate,
    db: Session = Depends(get_db)
):
    existing = db.query(Candidate).filter(
        Candidate.email == candidate_data.email
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Candidate already exists"
        )

    new_candidate = Candidate(
        name=candidate_data.name,
        email=candidate_data.email
    )

    try:
        db.add(new_candidate)
        db.commit()
        db.refresh(new_candidate)

        return new_candidate

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to create candidate"
        )


# -----------------------------------------
# 2. Retrieve all candidates
# -----------------------------------------

@router.get(
    "/",
    response_model=list[CandidateResponse]
)
def get_candidates(
    db: Session = Depends(get_db)
):
    return db.query(Candidate).all()


# -----------------------------------------
# 3. Retrieve one candidate
# -----------------------------------------

@router.get(
    "/{candidate_id}",
    response_model=CandidateResponse
)
def get_candidate(
    candidate_id: int,
    db: Session = Depends(get_db)
):
    candidate = db.get(Candidate, candidate_id)

    if not candidate:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found"
        )

    return candidate


# -----------------------------------------
# 4. Retrieve latest candidate profile
# -----------------------------------------

@router.get(
    "/{candidate_id}/profile",
    response_model=CandidateProfileResponse
)
def get_candidate_profile(
    candidate_id: int,
    db: Session = Depends(get_db)
):
    candidate = db.get(Candidate, candidate_id)

    if not candidate:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found"
        )

    latest_resume = (
        db.query(Resume)
        .filter(Resume.candidate_id == candidate_id)
        .order_by(Resume.id.desc())
        .first()
    )

    if not latest_resume:
        raise HTTPException(
            status_code=404,
            detail="No resume uploaded for this candidate"
        )

    if not latest_resume.parsed_data:
        raise HTTPException(
            status_code=404,
            detail="No parsed profile available"
        )

    return {
        "candidate_id": candidate.id,
        "candidate_name": candidate.name,
        "candidate_email": candidate.email,
        "resume_id": latest_resume.id,
        "profile": latest_resume.parsed_data
    }


# -----------------------------------------
# 5. Retrieve candidate resumes
# -----------------------------------------

@router.get(
    "/{candidate_id}/resumes",
    response_model=list[ResumeResponse]
)
def get_candidate_resumes(
    candidate_id: int,
    db: Session = Depends(get_db)
):
    candidate = db.get(Candidate, candidate_id)

    if not candidate:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found"
        )

    return (
        db.query(Resume)
        .filter(Resume.candidate_id == candidate_id)
        .order_by(Resume.id.desc())
        .all()
    )


# -----------------------------------------
# 6. Create candidate preferences
# -----------------------------------------

@router.post(
    "/{candidate_id}/preferences",
    response_model=PreferenceResponse,
    status_code=201
)
def create_preferences(
    candidate_id: int,
    preference_data: PreferenceCreate,
    db: Session = Depends(get_db)
):
    candidate = db.get(Candidate, candidate_id)

    if not candidate:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found"
        )

    existing = db.query(Preference).filter(
        Preference.candidate_id == candidate_id
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Preferences already exist. Use PUT to update."
        )

    new_preference = Preference(
        candidate_id=candidate_id,
        **preference_data.model_dump()
    )

    try:
        db.add(new_preference)
        db.commit()
        db.refresh(new_preference)

        return new_preference

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to save candidate preferences"
        )


# -----------------------------------------
# 7. Retrieve candidate preferences
# -----------------------------------------

@router.get(
    "/{candidate_id}/preferences",
    response_model=PreferenceResponse
)
def get_preferences(
    candidate_id: int,
    db: Session = Depends(get_db)
):
    candidate = db.get(Candidate, candidate_id)

    if not candidate:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found"
        )

    preference = db.query(Preference).filter(
        Preference.candidate_id == candidate_id
    ).first()

    if not preference:
        raise HTTPException(
            status_code=404,
            detail="Preferences not found"
        )

    return preference


# -----------------------------------------
# 8. Update candidate preferences
# -----------------------------------------

@router.put(
    "/{candidate_id}/preferences",
    response_model=PreferenceResponse
)
def update_preferences(
    candidate_id: int,
    preference_data: PreferenceUpdate,
    db: Session = Depends(get_db)
):
    candidate = db.get(Candidate, candidate_id)

    if not candidate:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found"
        )

    preference = db.query(Preference).filter(
        Preference.candidate_id == candidate_id
    ).first()

    if not preference:
        raise HTTPException(
            status_code=404,
            detail="Preferences not found. Create them first."
        )

    updates = preference_data.model_dump(
        exclude_unset=True
    )

    for field, value in updates.items():
        setattr(preference, field, value)

    try:
        db.commit()
        db.refresh(preference)

        return preference

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to update candidate preferences"
        )
