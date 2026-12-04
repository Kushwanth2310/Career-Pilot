
import logging

from sqlalchemy.orm import Session

from app.services.dense_retrieval import dense_search
from app.services.bm25_retrieval import bm25_search


logger = logging.getLogger(__name__)

RRF_K = 60


# -----------------------------------------
# 1. Calculate Reciprocal Rank Fusion
# -----------------------------------------

def reciprocal_rank_fusion(
    dense_results: list[dict],
    bm25_results: list[dict],
    top_k: int = 10,
    rrf_k: int = RRF_K
) -> list[dict]:

    if top_k < 1 or top_k > 100:
        raise ValueError("top_k must be between 1 and 100")

    if rrf_k < 1:
        raise ValueError("rrf_k must be positive")

    fused_results = {}

    # Process Dense Retrieval rankings.
    for result in dense_results:

        job_id = result["job_id"]

        if job_id not in fused_results:
            fused_results[job_id] = {
                **result,
                "rrf_score": 0.0,
                "dense_rank": None,
                "bm25_rank": None
            }

        rank = result["rank"]

        fused_results[job_id]["dense_rank"] = rank

        fused_results[job_id]["rrf_score"] += (
            1 / (rrf_k + rank)
        )

    # Process BM25 rankings.
    for result in bm25_results:

        job_id = result["job_id"]

        if job_id not in fused_results:
            fused_results[job_id] = {
                **result,
                "rrf_score": 0.0,
                "dense_rank": None,
                "bm25_rank": None
            }

        rank = result["rank"]

        fused_results[job_id]["bm25_rank"] = rank

        fused_results[job_id]["rrf_score"] += (
            1 / (rrf_k + rank)
        )

    # Sort by combined RRF score.
    ranked_results = sorted(
        fused_results.values(),
        key=lambda item: item["rrf_score"],
        reverse=True
    )

    # Return top K jobs.
    final_results = []

    for final_rank, result in enumerate(
        ranked_results[:top_k],
        start=1
    ):

        final_results.append({

            "final_rank": final_rank,

            "job_id": result["job_id"],
            "external_id": result["external_id"],

            "title": result["title"],
            "company": result["company"],

            "location": result["location"],
            "work_mode": result["work_mode"],

            "required_skills": result["required_skills"],
            "preferred_skills": result["preferred_skills"],

            "salary_min": result["salary_min"],
            "salary_max": result["salary_max"],

            "dense_rank": result["dense_rank"],
            "bm25_rank": result["bm25_rank"],

            "rrf_score": round(
                result["rrf_score"],
                6
            )
        })

    return final_results


# -----------------------------------------
# 2. Hybrid retrieval pipeline
# -----------------------------------------

def hybrid_search(
    db: Session,
    query: str,
    top_k: int = 10,
    candidate_k: int = 50
) -> list[dict]:

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty")

    if candidate_k < top_k or candidate_k > 100:
        raise ValueError(
            "candidate_k must be >= top_k and <= 100"
        )

    # Retrieve a larger candidate pool from both systems.
    dense_results = dense_search(
        db=db,
        query=query,
        top_k=candidate_k
    )

    bm25_results = bm25_search(
        db=db,
        query=query,
        top_k=candidate_k
    )

    # Fuse the two ranked lists.
    final_results = reciprocal_rank_fusion(
        dense_results=dense_results,
        bm25_results=bm25_results,
        top_k=top_k
    )

    return final_results


# -----------------------------------------
# 3. Command-line test
# -----------------------------------------

def main():

    from app.database import SessionLocal

    db = SessionLocal()

    try:

        query = (
            "Python backend development roles involving "
            "REST APIs, FastAPI and PostgreSQL"
        )

        print("=" * 65)
        print("CAREERPILOT HYBRID RETRIEVAL - RRF")
        print("=" * 65)

        print(f"\nSearch query: {query}\n")

        results = hybrid_search(
            db=db,
            query=query,
            top_k=10,
            candidate_k=50
        )

        if not results:
            print("No matching jobs found.")
            return

        for result in results:

            print("-" * 65)

            print(
                f"Final Rank: {result['final_rank']} | "
                f"RRF Score: {result['rrf_score']}"
            )

            print(f"Job: {result['title']}")
            print(f"Company: {result['company']}")

            print(f"Location: {result['location']}")
            print(f"Work mode: {result['work_mode']}")

            print(
                f"Dense Rank: {result['dense_rank']} | "
                f"BM25 Rank: {result['bm25_rank']}"
            )

            print(
                f"Required Skills: "
                f"{', '.join(result['required_skills'])}"
            )

        print("\nHybrid retrieval completed successfully.")

    except Exception as exc:

        logger.exception("Hybrid retrieval failed")
        print(f"\nRetrieval failed: {exc}")

    finally:
        db.close()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
