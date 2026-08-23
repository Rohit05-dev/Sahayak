# Sahayak — Full Integrated Project

This folder now contains the **complete, wired-together app**: real
rule-based risk scoring (Person A's task), real cited RAG guidance (Person
B's task), and a FastAPI backend + frontend (Person C's task) that actually
call each other — not placeholders.

## What's real vs. what to double-check

| Layer | Status |
|---|---|
| `risk_scoring.py` — rainfall + water level → risk level | ✅ Built + tested. Thresholds are derived from real percentiles of `flood_risk_dataset_india.csv` |
| `retrieval.py` / `build_index.py` — local vector store over NDMA/WHO PDFs | ✅ Built + tested |
| `main.py` — FastAPI endpoints wired to real functions | ✅ Built + tested end-to-end (`/risk-check`, `/action-plan`, `/sahayak` all verified live with curl) |
| `index.html` / `script.js` — frontend now asks for rainfall + water level instead of a severity dropdown, renders citations | ✅ Updated to match new API contract, not yet tested in a real browser |
| `generation.py` — Gemini call for polished, synthesized action plans | ⚠️ **NOT tested against the live Gemini API** (no network access to Google's API from the build sandbox). Verified the fallback path works. **You must test this yourself — see below.** |

## Setup

```bash
pip install -r requirements.txt
export GEMINI_API_KEY="your-key-here"
uvicorn main:app --reload --port 8001
```

Then open `index.html` in a browser (or serve it) — it points at
`http://127.0.0.1:8000`.

## IMPORTANT — test the Gemini call before demo day

Run this and confirm you get `"generated_by": "gemini"` with clean, well
written steps — not `"generated_by": "retrieval_fallback"`:

```bash
export GEMINI_API_KEY="your-key-here"
python3 generation.py
```

Everything else in this project — risk scoring, retrieval, the FastAPI
endpoints, the frontend contract — has been run and verified live. This is
the one piece that hasn't been.

---

## Guidance layer detail (Person B's original task)

Retrieval + generation over NDMA/WHO flood guidance, producing a ranked,
cited action plan.

## What's in here

| File | Purpose |
|---|---|
| `text_clean.py` | Fixes a PDF-extraction spacing artifact before chunking |
| `build_index.py` | Chunks the extracted PDF text and builds a local TF-IDF vector store |
| `retrieval.py` | `get_relevant_chunks(risk_level, disaster, location, k)` — returns top-k relevant, cited chunks |
| `generation.py` | `generate_action_plan(chunks, risk_level, disaster, location)` — calls Gemini to synthesize a cited action plan, with a retrieval-only fallback if Gemini isn't available |
| `rag_pipeline.py` | **The one function to import: `get_action_plan(risk_level, disaster, location)`** |
| `data/` | Pre-built chunks + vector store (already run once — see below) |

## Setup

```bash
pip install -r requirements.txt
export GEMINI_API_KEY="your-key-here"
```

Get a Gemini API key from https://aistudio.google.com/apikey (free tier is
fine for a hackathon demo).

## IMPORTANT — test this yourself before demo day

The `data/` folder already has a pre-built vector store (chunks + TF-IDF
index), so retrieval works out of the box — no need to re-run
`build_index.py` unless you add more source documents.

**However, the actual Gemini API call in `generation.py` was NOT tested
against the live API** — this was built in an environment with no network
access to `generativelanguage.googleapis.com`. Run this before you rely on
it:

```bash
export GEMINI_API_KEY="your-key-here"
python3 generation.py
```

If it prints `"generated_by": "gemini"` with clean, well-written steps —
you're good. If it prints `"generated_by": "retrieval_fallback"` with a
`generation_error` field, something's wrong with the API call (bad key, no
network, wrong model name/endpoint) — read the error and fix it.

The fallback (no Gemini key, or Gemini fails) still returns real, cited
chunks, so the app won't crash — but the output is rougher (literal chunk
fragments, not polished prose). Don't demo on the fallback if you can help it.

## How the vector store works (and why it's TF-IDF, not FAISS/dense embeddings)

The original plan named FAISS/ChromaDB with a dense embedding model. Those
typically download pretrained model weights from the internet on first run
(e.g. sentence-transformers pulls from huggingface.co) — which cuts against
Sahayak's own "local-first, minimal external dependencies" design goal, and
wasn't reachable from the build environment either. This uses scikit-learn's
TF-IDF + cosine similarity instead: a real, working local vector store, no
model download required, fast enough for ~1000 chunks, and fully offline
after `pip install`. If you want dense embeddings later (e.g. once deployed
somewhere with full internet access), only `build_index.py` and the
vectorizer load in `retrieval.py` need to change — `get_action_plan()`'s
interface stays the same.

## Source documents used

| Document | Chunks | Best for |
|---|---|---|
| NDMA Guidelines on Flood (2008) | 611 | General flood management, institutional response |
| NDMA Guidelines on Management of GLOFs | 371 | Glacial lake outburst floods (Himalayan region) |
| WHO — Protecting Your Health Before, During and After Floods | 17 | Practical citizen safety/health actions |

Note: retrieval uses **source diversification** (see `retrieve()` in
`retrieval.py`) so the much smaller WHO document doesn't get buried by the
two much larger NDMA documents — without it, plain top-k-by-score results
were dominated by NDMA's institutional/legal language almost entirely.

## Integration — already done

`main.py` now takes `location`, `rainfall_mm`, and `water_level_m` (not a
severity dropdown), runs them through `risk_scoring.py`, and feeds the
resulting real risk level into `rag_pipeline.get_action_plan()`. All three
endpoints were tested live:

- `POST /risk-check` — risk score only
- `POST /action-plan` — risk score computed internally, then cited action plan
- `POST /sahayak` — combined response (what the frontend calls)

The frontend form was updated to match (rainfall + water level inputs
instead of a severity dropdown), and action items now render with their
source citation underneath each step.

## Known limitations (be upfront about these if asked)

1. **Fallback output is rough.** It's genuinely grounded (real chunks, real
   citations) but reads like raw document fragments, not clean prose. Only
   use it as a safety net, not the primary demo path.
2. **Font-spacing artifacts.** A few NDMA section headers extracted with
   spaced-out letters (e.g. a PDF font quirk). `text_clean.py` fixes most
   of it but not all — occasionally a citation source will look slightly odd
   in raw form. Doesn't affect the majority of body text.
3. **TF-IDF is lexical, not semantic.** It matches on shared words/phrases,
   not deep meaning — good enough for this corpus size and hackathon
   timeline, but a real production system would want dense embeddings.
