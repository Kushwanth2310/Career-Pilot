
import logging

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.assistant_service import chat_with_candidate


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/assistant",
    tags=["Career Assistant"]
)


# --------------------------------------------------
# REQUEST SCHEMA
# --------------------------------------------------

class ChatRequest(BaseModel):

    message: str = Field(
        min_length=1,
        max_length=2000,
        description="Message sent to the CareerPilot assistant"
    )


# --------------------------------------------------
# RESPONSE SCHEMA
# --------------------------------------------------

class ChatResponse(BaseModel):

    candidate_id: int
    answer: str
    intent: str
    tool_used: str


# --------------------------------------------------
# CHAT ENDPOINT
# --------------------------------------------------

@router.post(
    "/{candidate_id}/chat",
    response_model=ChatResponse
)
async def chat(
    candidate_id: int,
    request: ChatRequest,
    db: Session = Depends(get_db)
):

    try:

        result = await chat_with_candidate(
            db=db,
            candidate_id=candidate_id,
            message=request.message
        )

        return result

    except ValueError as exc:

        message = str(exc)

        if "Candidate not found" in message:
            status_code = 404

        elif (
            "preferences" in message.lower()
            or "resume" in message.lower()
            or "profile" in message.lower()
        ):
            status_code = 404

        else:
            status_code = 400

        raise HTTPException(
            status_code=status_code,
            detail=message
        )

    except RuntimeError as exc:

        logger.error(
            "CareerPilot assistant service error: %s",
            exc
        )

        raise HTTPException(
            status_code=503,
            detail=(
                "The AI assistant is temporarily unavailable. "
                "Check that Ollama is running and try again."
            )
        )

    except Exception:

        logger.exception(
            "Unexpected error in CareerPilot chat endpoint."
        )

        raise HTTPException(
            status_code=500,
            detail="An unexpected assistant error occurred."
        )
