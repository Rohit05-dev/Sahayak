"""
Step 3: Chunk extracted text and embed it into a local vector store.

DESIGN NOTE ON VECTOR STORE CHOICE:
The original plan named FAISS/ChromaDB with a dense embedding model.
Both of those typically download pretrained model weights from the internet
the first time they run (e.g. sentence-transformers pulls from
huggingface.co). That cuts against Sahayak's own "local-first, minimal
external dependencies, works in low-connectivity conditions" design goal,
and also isn't reachable from this build environment.

Instead this uses scikit-learn's TF-IDF vectorizer + cosine similarity as
the retrieval backbone: it's a real, working local vector store, needs no
model download (just a pip install), is fast enough for a few thousand
chunks, and is transparent/debuggable for a hackathon demo. If you want to
swap in FAISS + sentence-transformers later (e.g. once deployed with proper
internet access), retrieval.py's interface (retrieve(query, k)) stays the
same — only build_index.py and the vectorizer inside retrieval.py would
need to change.
"""

import json
import re
from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer

from text_clean import clean_text

BASE_DIR = Path(__file__).resolve().parent
EXTRACTED_PATH = BASE_DIR / "data" / "extracted_docs.json"
DATA_DIR = BASE_DIR / "data"
CHUNKS_PATH = DATA_DIR / "chunks.json"
VECTORIZER_PATH = DATA_DIR / "vectorizer.joblib"
MATRIX_PATH = DATA_DIR / "chunk_matrix.joblib"

CHUNK_SIZE = 900       # characters (~roughly 200-300 tokens)
CHUNK_OVERLAP = 150     # characters of overlap between consecutive chunks


def split_into_chunks(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP):
    """Sentence-aware sliding-window chunking. Falls back to hard splits for
    runs of text with no sentence punctuation (rare, but happens in tables)."""
    sentences = re.split(r"(?<=[.!?])\s+", text)

    chunks = []
    current = ""

    for sentence in sentences:
        if len(current) + len(sentence) + 1 <= chunk_size:
            current = f"{current} {sentence}".strip()
        else:
            if current:
                chunks.append(current)
            # start new chunk, carrying overlap from the tail of the previous one
            overlap_text = current[-overlap:] if current else ""
            current = f"{overlap_text} {sentence}".strip()

            # guard against a single sentence longer than chunk_size
            while len(current) > chunk_size * 1.5:
                chunks.append(current[:chunk_size])
                current = current[chunk_size - overlap:]

    if current:
        chunks.append(current)

    return [c.strip() for c in chunks if len(c.strip()) > 40]  # drop tiny fragments


def build_chunks():
    records = json.loads(EXTRACTED_PATH.read_text(encoding="utf-8"))
    all_chunks = []
    chunk_id = 0

    for record in records:
        cleaned = clean_text(record["text"])
        page_chunks = split_into_chunks(cleaned)

        for chunk_text in page_chunks:
            all_chunks.append({
                "chunk_id": chunk_id,
                "source": record["source"],
                "filename": record["filename"],
                "page": record["page"],
                "text": chunk_text,
            })
            chunk_id += 1

    return all_chunks


def build_vector_store(chunks):
    texts = [c["text"] for c in chunks]

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2),
        max_features=20000,
        sublinear_tf=True,
    )
    matrix = vectorizer.fit_transform(texts)

    return vectorizer, matrix


if __name__ == "__main__":
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    print("Chunking extracted text...")
    chunks = build_chunks()
    print(f"  {len(chunks)} chunks created")

    per_source = {}
    for c in chunks:
        per_source[c["source"]] = per_source.get(c["source"], 0) + 1
    for source, count in per_source.items():
        print(f"    - {source}: {count} chunks")

    CHUNKS_PATH.write_text(json.dumps(chunks, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"  Saved chunk data to {CHUNKS_PATH}")

    print("\nBuilding TF-IDF vector store...")
    vectorizer, matrix = build_vector_store(chunks)
    print(f"  Vocabulary size: {len(vectorizer.vocabulary_)}")
    print(f"  Matrix shape: {matrix.shape}")

    joblib.dump(vectorizer, VECTORIZER_PATH)
    joblib.dump(matrix, MATRIX_PATH)
    print(f"  Saved vectorizer to {VECTORIZER_PATH}")
    print(f"  Saved chunk matrix to {MATRIX_PATH}")

    print("\nStep 3 complete.")