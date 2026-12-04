
import logging
import httpx

from sqlalchemy.orm import Session

from app.database import settings, SessionLocal
from app.models import Job


logger = logging.getLogger(__name__)

EMBEDDING_MODEL = "nomic-embed-text:latest"

BATCH_SIZE = 16

OLLAMA_URL = (
    f"{settings.OLLAMA_URL.rstrip('/')}/api/embed"
)

TIMEOUT = httpx.Timeout(
    timeout=180.0,
    connect=10.0,
    read=180.0,
    write=30.0,
    pool=10.0
)


# -----------------------------------------
# 1. Construct job document
# -----------------------------------------

def build_job_document(job: Job) -> str:

    required_skills = ", ".join(
        job.required_skills or []
    )

    preferred_skills = ", ".join(
        job.preferred_skills or []
    )

    return f"""
search_document:
Job Title: {job.title}

Company: {job.company}

Description: {job.description}

Required Skills: {required_skills}

Preferred Skills: {preferred_skills}

Location: {job.location}

Work Mode: {job.work_mode}
""".strip()


# -----------------------------------------
# 2. Generate embeddings through Ollama
# -----------------------------------------

def generate_embeddings(texts: list[str]) -> list[list[float]]:

    if not texts:
        return []

    payload = {
        "model": EMBEDDING_MODEL,
        "input": texts,
        "truncate": True,
        "keep_alive": "10m"
    }

    try:
        with httpx.Client(timeout=TIMEOUT) as client:

            response = client.post(
                OLLAMA_URL,
                json=payload
            )

            response.raise_for_status()

            result = response.json()

        embeddings = result.get("embeddings")

        if not isinstance(embeddings, list):
            raise RuntimeError(
                "Ollama did not return an embeddings list."
            )

        if len(embeddings) != len(texts):
            raise RuntimeError(
                "Embedding count does not match input count."
            )

        for vector in embeddings:

            if not isinstance(vector, list) or not vector:
                raise RuntimeError(
                    "Ollama returned an empty embedding."
                )

        return embeddings

    except httpx.ConnectError as exc:
        raise RuntimeError(
            "Cannot connect to Ollama. "
            "Make sure Ollama is running."
        ) from exc

    except httpx.TimeoutException as exc:
        raise RuntimeError(
            "Embedding generation timed out."
        ) from exc

    except httpx.HTTPStatusError as exc:
        raise RuntimeError(
            f"Ollama embedding API error: "
            f"{exc.response.status_code}"
        ) from exc


# -----------------------------------------
# 3. Generate and store job embeddings
# -----------------------------------------

def generate_job_embeddings(db: Session) -> dict:

    jobs = (
        db.query(Job)
        .filter(Job.embedding.is_(None))
        .order_by(Job.id.asc())
        .all()
    )

    total_pending = len(jobs)

    if total_pending == 0:
        return {
            "total_pending": 0,
            "processed": 0,
            "failed": 0,
            "embedding_dimensions": None
        }

    processed = 0
    failed = 0
    dimensions = None

    for start in range(0, total_pending, BATCH_SIZE):

        batch = jobs[start:start + BATCH_SIZE]

        documents = [
            build_job_document(job)
            for job in batch
        ]

        try:
            embeddings = generate_embeddings(documents)

            for job, embedding in zip(batch, embeddings):

                job.embedding = embedding

            db.commit()

            processed += len(batch)

            if dimensions is None and embeddings:
                dimensions = len(embeddings[0])

            print(
                f"Processed {processed}/{total_pending} jobs"
            )

        except Exception:
            db.rollback()

            failed += len(batch)

            logger.exception(
                "Embedding batch failed at position %s",
                start
            )

            raise

    return {
        "total_pending": total_pending,
        "processed": processed,
        "failed": failed,
        "embedding_dimensions": dimensions
    }


# -----------------------------------------
# 4. Command-line execution
# -----------------------------------------

def main():

    db = SessionLocal()

    try:

        print("=" * 50)
        print("CAREERPILOT JOB EMBEDDING GENERATION")
        print("=" * 50)

        result = generate_job_embeddings(db)

        for key, value in result.items():
            print(f"{key.replace('_', ' ').title()}: {value}")

        print("\nEmbedding generation completed.")

    except Exception as exc:

        print(f"\nEmbedding generation failed: {exc}")

    finally:
        db.close()


if __name__ == "__main__":
    main()
