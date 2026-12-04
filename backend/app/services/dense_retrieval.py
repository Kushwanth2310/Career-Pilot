
import logging

import numpy as np

from sqlalchemy.orm import Session

from app.models import Job
from app.services.embedding_service import generate_embeddings


logger = logging.getLogger(__name__)

EXPECTED_DIMENSIONS = 768


# -----------------------------------------
# 1. Generate candidate query embedding
# -----------------------------------------

def generate_query_embedding(query: str) -> np.ndarray:

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty")

    # Nomic query prefix distinguishes queries
    # from documents used during indexing.
    query_document = f"search_query: {query.strip()}"

    embeddings = generate_embeddings([query_document])

    if len(embeddings) != 1:
        raise RuntimeError(
            "Unable to generate query embedding"
        )

    vector = np.asarray(
        embeddings[0],
        dtype=np.float32
    )

    if vector.ndim != 1:
        raise RuntimeError("Invalid query embedding shape")

    if vector.size != EXPECTED_DIMENSIONS:
        raise RuntimeError(
            f"Expected {EXPECTED_DIMENSIONS} dimensions, "
            f"received {vector.size}"
        )

    if not np.all(np.isfinite(vector)):
        raise RuntimeError(
            "Query embedding contains invalid numeric values"
        )

    return vector


# -----------------------------------------
# 2. Calculate cosine similarity
# -----------------------------------------

def cosine_similarity(
    query_vector: np.ndarray,
    document_vectors: np.ndarray
) -> np.ndarray:

    if document_vectors.ndim != 2:
        raise ValueError(
            "Document vectors must be a 2D matrix"
        )

    if query_vector.ndim != 1:
        raise ValueError(
            "Query vector must be one-dimensional"
        )

    if query_vector.shape[0] != document_vectors.shape[1]:
        raise ValueError(
            "Query and document dimensions do not match"
        )

    query_norm = np.linalg.norm(query_vector)

    document_norms = np.linalg.norm(
        document_vectors,
        axis=1
    )

    if query_norm == 0:
        raise ValueError("Query vector has zero magnitude")

    if np.any(document_norms == 0):
        raise ValueError("A document vector has zero magnitude")

    similarities = np.dot(
        document_vectors,
        query_vector
    ) / (document_norms * query_norm)

    return similarities


# -----------------------------------------
# 3. Retrieve semantically similar jobs
# -----------------------------------------

def dense_search(
    db: Session,
    query: str,
    top_k: int = 10
) -> list[dict]:

    if top_k < 1 or top_k > 100:
        raise ValueError(
            "top_k must be between 1 and 100"
        )

    # Generate the query embedding.
    query_vector = generate_query_embedding(query)

    # Fetch jobs that already have embeddings.
    jobs = (
        db.query(Job)
        .filter(Job.embedding.isnot(None))
        .order_by(Job.id.asc())
        .all()
    )

    if not jobs:
        return []

    valid_jobs = []
    vectors = []

    # Validate stored vectors before comparison.
    for job in jobs:

        vector = np.asarray(
            job.embedding,
            dtype=np.float32
        )

        if vector.shape != (EXPECTED_DIMENSIONS,):
            logger.warning(
                "Skipping job %s due to invalid embedding dimensions",
                job.id
            )
            continue

        if not np.all(np.isfinite(vector)):
            logger.warning(
                "Skipping job %s due to invalid embedding values",
                job.id
            )
            continue

        if np.linalg.norm(vector) == 0:
            logger.warning(
                "Skipping job %s due to zero embedding",
                job.id
            )
            continue

        valid_jobs.append(job)
        vectors.append(vector)

    if not valid_jobs:
        return []

    document_matrix = np.vstack(vectors)

    similarities = cosine_similarity(
        query_vector,
        document_matrix
    )

    # Sort by descending semantic similarity.
    ranked_indices = np.argsort(
        similarities
    )[::-1][:top_k]

    results = []

    for rank, index in enumerate(ranked_indices, start=1):

        job = valid_jobs[int(index)]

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
            "similarity_score": round(
                float(similarities[index]),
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
        print("CAREERPILOT DENSE RETRIEVAL")
        print("=" * 60)

        print(f"\nSearch query: {query}\n")

        results = dense_search(
            db=db,
            query=query,
            top_k=10
        )

        if not results:
            print("No jobs with valid embeddings were found.")
            return

        for result in results:

            print("-" * 60)

            print(
                f"Rank: {result['rank']} | "
                f"Similarity: {result['similarity_score']}"
            )

            print(
                f"Job: {result['title']}"
            )

            print(
                f"Company: {result['company']}"
            )

            print(
                f"Location: {result['location']}"
            )

            print(
                f"Work mode: {result['work_mode']}"
            )

            print(
                f"Required skills: "
                f"{', '.join(result['required_skills'])}"
            )

        print("\nDense retrieval completed.")

    except Exception as exc:

        logger.exception("Dense retrieval failed")
        print(f"\nRetrieval failed: {exc}")

    finally:
        db.close()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
