
import logging
from pathlib import Path
from uuid import uuid4

from fastapi import (
    APIRouter,
    Depends,
    UploadFile,
    File,
    HTTPException
)
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Candidate, Resume
from app.services.resume_parser import extract_text_from_pdf
from app.services.profile_parser import extract_candidate_profile


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/resumes",
    tags=["Resumes"]
)

UPLOAD_DIR = Path("uploads")
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB


@router.post("/upload/{candidate_id}")
async def upload_resume(
    candidate_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # 1. Verify candidate exists
    candidate = db.get(Candidate, candidate_id)

    if not candidate:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found"
        )

    # 2. Validate file extension
    if Path(file.filename or "").suffix.lower() != ".pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    try:
        # 3. Read PDF with a size limit
        file_bytes = await file.read(MAX_FILE_SIZE + 1)

        if len(file_bytes) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="Resume must be smaller than 5 MB"
            )

        # 4. Validate PDF signature
        if not file_bytes.startswith(b"%PDF-"):
            raise HTTPException(
                status_code=400,
                detail="Invalid PDF file"
            )

        # 5. Extract text from PDF
        try:
            extracted_text = extract_text_from_pdf(file_bytes)

        except ValueError as exc:
            raise HTTPException(
                status_code=422,
                detail=str(exc)
            )

        except Exception:
            logger.exception("PDF text extraction failed")
            raise HTTPException(
                status_code=400,
                detail="Unable to extract text from this PDF"
            )

        # 6. Extract structured profile using Ollama
        try:
            parsed_data = await extract_candidate_profile(
                extracted_text
            )

        except ValueError as exc:
            raise HTTPException(
                status_code=422,
                detail=f"Invalid resume profile: {exc}"
            )

        except RuntimeError:
            logger.exception("AI profile extraction failed")
            raise HTTPException(
                status_code=503,
                detail="AI profile extraction is temporarily unavailable"
            )

        except Exception:
            logger.exception("Unexpected AI extraction error")
            raise HTTPException(
                status_code=500,
                detail="Unable to process the resume profile"
            )

        # 7. Save resume file
        UPLOAD_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        stored_filename = f"{uuid4().hex}.pdf"
        file_path = UPLOAD_DIR / stored_filename

        file_path.write_bytes(file_bytes)

        # 8. Save extracted profile in PostgreSQL
        try:
            new_resume = Resume(
                candidate_id=candidate_id,
                file_name=stored_filename,
                extracted_text=extracted_text,
                parsed_data=parsed_data
            )

            db.add(new_resume)
            db.commit()
            db.refresh(new_resume)

        except Exception:
            db.rollback()
            file_path.unlink(missing_ok=True)

            logger.exception("Resume database storage failed")

            raise HTTPException(
                status_code=500,
                detail="Unable to save resume"
            )

        # 9. Return safe response
        return {
            "message": "Resume uploaded and AI profile extracted successfully",
            "resume_id": new_resume.id,
            "candidate_id": candidate_id,
            "extracted_skills": parsed_data["skills"],
            "total_skills_found": len(parsed_data["skills"]),
            "education_records": len(parsed_data["education"]),
            "experience_records": len(parsed_data["experience"]),
            "project_records": len(parsed_data["projects"])
        }

    finally:
        await file.close()
