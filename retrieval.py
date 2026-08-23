"""
Step 4a: Retrieval function.

Given a risk level + disaster context, embeds the query with the same
TF-IDF vectorizer used to build the index, and returns the top-k most
relevant chunks with their source/page metadata attached.
"""

import json
from pathlib import Path
from typing import Optional

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from text_clean import clean_text

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
CHUNKS_PATH = DATA_DIR / "chunks.json"
VECTORIZER_PATH = DATA_DIR / "vectorizer.joblib"
MATRIX_PATH = DATA_DIR / "chunk_matrix.joblib"

_chunks: Optional[list] = None
_vectorizer: Optional[TfidfVectorizer] = None
_matrix = None


def _load():
    global _chunks, _vectorizer, _matrix
    if _chunks is None:
        _chunks = json.loads(CHUNKS_PATH.read_text(encoding="utf-8"))
        _vectorizer = joblib.load(VECTORIZER_PATH)
        _matrix = joblib.load(MATRIX_PATH)


def build_query(risk_level: str, disaster: str, location: str = "") -> str:
    """Turns structured risk info into a natural-language query for retrieval."""
    parts = [f"{risk_level} risk {disaster}"]
    if location:
        parts.append(f"in {location}")
    parts.append("safety actions preparedness guidance what to do")
    return " ".join(parts)


def retrieve(query: str, k: int = 5, diversify: bool = True):
    """Returns the top-k chunks most relevant to `query`, each with source metadata.

    diversify=True applies source diversification: the corpus is dominated by
    two large NDMA policy documents (611 + 371 chunks) versus a much smaller
    WHO citizen-guidance document (17 chunks), so a plain top-k by score tends
    to bury genuinely useful WHO content under NDMA's institutional/legal
    language. With diversify on, we pull a wider candidate pool, then greedily
    select the best-scoring chunk per source in round-robin order so no single
    source can dominate all k slots — while never including an irrelevant
    (near-zero score) chunk just to fill a slot.
    """
    _load()
    assert _chunks is not None and _vectorizer is not None and _matrix is not None

    query_vec = _vectorizer.transform([clean_text(query)])
    scores = cosine_similarity(query_vec, _matrix).flatten()

    pool_size = k * 6 if diversify else k
    candidate_indices = [i for i in scores.argsort()[::-1][:pool_size] if scores[i] > 0]

    if not diversify:
        selected = candidate_indices[:k]
    else:
        by_source = {}
        for idx in candidate_indices:
            source = _chunks[idx]["source"]
            by_source.setdefault(source, []).append(idx)  # already score-sorted

        selected = []
        while len(selected) < k and any(by_source.values()):
            for source in list(by_source.keys()):
                if len(selected) >= k:
                    break
                if by_source[source]:
                    selected.append(by_source[source].pop(0))
                else:
                    del by_source[source]

    results = []
    for idx in selected:
        chunk = _chunks[idx]
        results.append({
            "chunk_id": chunk["chunk_id"],
            "source": chunk["source"],
            "page": chunk["page"],
            "text": chunk["text"],
            "score": round(float(scores[idx]), 4),
        })

    results.sort(key=lambda r: r["score"], reverse=True)
    return results


def get_relevant_chunks(risk_level: str, disaster: str, location: str = "", k: int = 5):
    """Convenience wrapper matching the interface described in the project plan."""
    query = build_query(risk_level, disaster, location)
    return retrieve(query, k=k)


if __name__ == "__main__":
    # quick manual sanity check
    test_cases = [
        ("High", "flood", "near a river"),
        ("Medium", "flood", "urban area"),
        ("High", "glacial lake outburst flood", "Himalayan region"),
    ]

    for risk, disaster, location in test_cases:
        print("=" * 70)
        print(f"QUERY: risk={risk}, disaster={disaster}, location={location}")
        print("=" * 70)
        results = get_relevant_chunks(risk, disaster, location, k=3)
        for r in results:
            print(f"\n[{r['source']} | page {r['page']} | score {r['score']}]")
            print(r["text"][:300] + "...")
        print()