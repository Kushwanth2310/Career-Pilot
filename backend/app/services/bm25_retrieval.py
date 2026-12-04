
import logging
import re

from rank_bm25 import BM25Okapi
from sqlalchemy.orm import Session

from app.models import Job


logger = logging.getLogger(__name__)


# -----------------------------------------
# 1. Tokenization
# -----------------------------------------

def tokenize(text: str) -> list[str]:

    if not text:
        return []

    return re.findall(
        r"[a-z0-9+#.]+",
        text.lower()
    )


# -----------------------------------------
# 2. Build searchable job documents
# -----------------------------------------

def build_job_document(job: Job) -> list[str]:

    required_skills = job.required_skills or []
    preferred_skills = job.preferred_skills or []

    # Repeating title and skills gives them
    # greater influence in BM25 ranking.
    searchable_text = " ".join([

        job.title or "",
        job.title or "",

        job.company or "",

        job.description or "",

        " ".join(required_skills),
        " ".join(required_skills),

        " ".join(preferred_skills),

        job.location or "",
        job.work_mode or ""
    ])

    return tokenize(searchable_text)


# -----------------------------------------
# 3. BM25 search
# -----------------------------------------

def bm25_search(
    db: Session,
    query: str,
    top_k: int = 10
) -> list[dict]:

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty")

    if top_k < 1 or top_k > 100:
        raise ValueError(
            "top_k must be between 1 and 100"
        )

    jobs = (
        db.query(Job)
        .order_by(Job.id.asc())
        .all()
    )

    if not jobs:
        return []

    # Create tokenized corpus.
    corpus = []
    valid_jobs = []

    for job in jobs:

        tokens = build_job_document(job)

        if not tokens:
            continue

        corpus.append(tokens)
        valid_jobs.append(job)

    if not corpus:
        return []

    # Initialize BM25 ranking model.
    bm25 = BM25Okapi(corpus)

    # Tokenize the candidate query.
    query_tokens = tokenize(query)

    if not query_tokens:
        return []

    # Calculate BM25 scores.
    scores = bm25.get_scores(query_tokens)

    # Rank results in descending order.
    ranked_indices = sorted(
        range(len(scores)),
        key=lambda index: scores[index],
        reverse=True
    )[:top_k]

    results = []

    for rank, index in enumerate(ranked_indices, start=1):

        job = valid_jobs[index]

        results.append({

            "rank": rank,

            "job_id": job.id,
            "external_id": job.external_id,

            "title": job.title,
            "company": job.company,

            "location": job.location,
            "work_mode": job.work_mode,

            "required_skills": job.required_skills,
            "preferred_skills": job.preferred_skills,

            "salary_min": job.salary_min,
            "salary_max": job.salary_max,

            "bm25_score": round(
                float(scores[index]),
                4
            )
        })

    return results


# -----------------------------------------
# 4. Command-line test
# -----------------------------------------

def main():

    from app.database import SessionLocal

    db = SessionLocal()

    try:

        query = (
            "Python backend development roles involving "
            "REST APIs, FastAPI and PostgreSQL"
        )

        print("=" * 60)
        print("CAREERPILOT BM25 KEYWORD RETRIEVAL")
        print("=" * 60)

        print(f"\nSearch query: {query}\n")

        results = bm25_search(
            db=db,
            query=query,
            top_k=10
        )

        if not results:
            print("No matching jobs found.")
            return

        for result in results:

            print("-" * 60)

            print(
                f"Rank: {result['rank']} | "
                f"BM25 Score: {result['bm25_score']}"
            )

            print(f"Job: {result['title']}")
            print(f"Company: {result['company']}")
            print(f"Location: {result['location']}")

            print(
                f"Required skills: "
                f"{', '.join(result['required_skills'])}"
            )

        print("\nBM25 retrieval completed.")

    except Exception as exc:

        logger.exception("BM25 retrieval failed")
        print(f"\nRetrieval failed: {exc}")

    finally:
        db.close()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
