"""
Step 4b: Generation function.

Feeds retrieved chunks to Gemini and produces a ranked, step-by-step action
plan where every step cites which retrieved chunk it came from.

Requires a GEMINI_API_KEY environment variable. If it's missing, or the API
call fails for any reason (no network, rate limit, bad key, etc.), this
falls back to a retrieval-only plan built directly from the chunks — so a
demo never hard-fails just because the LLM call didn't go through.

NOTE: this file was NOT tested end-to-end against the live Gemini API in
this build environment (no network access to generativelanguage.googleapis.com
from here). The retrieval half (everything up to the prompt) was tested and
works. Test the actual API call yourself once you have your GEMINI_API_KEY —
see the __main__ block below.
"""

import json
import os
import re
from dotenv import load_dotenv

import requests
load_dotenv(".env")

GEMINI_API_KEY = os.environ.get("Google_API_Key", "")
GEMINI_MODEL = "gemini-2.5-flash"
GEMINI_URL = (
    f"https://generativelanguage.googleapis.com/v1beta/models/"
    f"{GEMINI_MODEL}:generateContent"
)


def _build_prompt(chunks, risk_level: str, disaster: str, location: str) -> str:
    context_blocks = []
    for i, chunk in enumerate(chunks, start=1):
        context_blocks.append(
            f"[Chunk {i}] Source: {chunk['source']}, Page {chunk['page']}\n{chunk['text']}"
        )
    context = "\n\n".join(context_blocks)

    return f"""You are Sahayak, a flood-preparedness assistant for communities in India.

SITUATION:
- Disaster type: {disaster}
- Risk level: {risk_level}
- Location: {location or "not specified"}

You must produce a ranked, step-by-step action plan for a person facing this
situation. CRITICAL RULES:
1. Use ONLY the information in the CONTEXT chunks below. Do not use outside
   knowledge, and do not invent guidance that isn't supported by a chunk.
2. Every step must cite exactly which chunk it came from (by chunk number).
3. Rank steps by urgency/importance for someone facing this risk level right now.
4. Keep each step short, concrete, and actionable — plain language, not policy language.
5. Output ONLY valid JSON, no markdown fences, no preamble, in this exact shape:

{{
  "risk_level": "{risk_level}",
  "disaster": "{disaster}",
  "location": "{location}",
  "actions": [
    {{
      "step": 1,
      "action": "<concrete action in plain language>",
      "source": "<source document name>",
      "page": <page number>
    }}
  ]
}}

CONTEXT:
{context}
"""


def _call_gemini(prompt: str) -> str:
    response = requests.post(
        GEMINI_URL,
        params={"key": GEMINI_API_KEY},
        json={
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.2},
        },
        timeout=30,
    )
    response.raise_for_status()
    data = response.json()
    return data["candidates"][0]["content"]["parts"][0]["text"]


def _parse_json_response(raw_text: str) -> dict:
    # strip markdown fences if the model added them despite instructions
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw_text.strip())
    return json.loads(cleaned)


def _fallback_plan(chunks, risk_level: str, disaster: str, location: str) -> dict:
    """Used when Gemini isn't available. Not as polished as LLM synthesis, but
    still 100% grounded — it's the retrieved chunks themselves, ranked by
    relevance score, each self-citing its real source."""
    actions = []
    for i, chunk in enumerate(chunks, start=1):
        snippet = chunk["text"].strip().split(". ")[0]
        if len(snippet) > 180:
            snippet = snippet[:180].rsplit(" ", 1)[0] + "..."
        actions.append({
            "step": i,
            "action": snippet,
            "source": chunk["source"],
            "page": chunk["page"],
        })

    return {
        "risk_level": risk_level,
        "disaster": disaster,
        "location": location,
        "actions": actions,
        "generated_by": "retrieval_fallback",
    }


def generate_action_plan(chunks, risk_level: str, disaster: str, location: str = "") -> dict:
    if not chunks:
        return {
            "risk_level": risk_level,
            "disaster": disaster,
            "location": location,
            "actions": [],
            "generated_by": "none",
            "note": "No relevant guidance found for this query.",
        }

    if not GEMINI_API_KEY:
        return _fallback_plan(chunks, risk_level, disaster, location)

    prompt = _build_prompt(chunks, risk_level, disaster, location)

    try:
        raw = _call_gemini(prompt)
        plan = _parse_json_response(raw)
        plan["generated_by"] = "gemini"
        return plan
    except Exception as e:
        fallback = _fallback_plan(chunks, risk_level, disaster, location)
        fallback["generation_error"] = str(e)
        return fallback


if __name__ == "__main__":
    from retrieval import get_relevant_chunks

    chunks = get_relevant_chunks("High", "flood", "near a river", k=5)
    plan = generate_action_plan(chunks, "High", "flood", "near a river")
    print(json.dumps(plan, indent=2, ensure_ascii=False))

    if not GEMINI_API_KEY:
        print("\n[No GEMINI_API_KEY set — this ran the retrieval-only fallback.")
        print(" Set GEMINI_API_KEY and re-run to test real Gemini generation.]")
