
import logging

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.candidate_matcher import recommend_jobs


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/recommendations",
    tags=["Job Recommendations"]
)


@router.get("/{candidate_id}")
def get_recommendations(
    candidate_id: int,
    top_k: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db)
):

    try:

        results = recommend_jobs(
            db=db,
            candidate_id=candidate_id,
            top_k=top_k
        )

        return {
            "candidate_id": candidate_id,
            "total_recommendations": len(results),
            "recommendations": results
        }

    except ValueError as exc:

        message = str(exc)

        if message == "Candidate not found":
            raise HTTPException(
                status_code=404,
                detail=message
            )

        if message == "Candidate preferences not found":
            raise HTTPException(
                status_code=404,
                detail=message
            )

        if message == "Parsed candidate profile not found":
            raise HTTPException(
                status_code=404,
                detail=message
            )

        raise HTTPException(
            status_code=400,
            detail=message
        )

    except Exception:

        logger.exception(
            "Failed to generate recommendations for candidate %s",
            candidate_id
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to generate job recommendations"
        )
