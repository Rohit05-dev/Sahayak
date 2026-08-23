"""
Step 5: The single entry point Person C's /action-plan endpoint should call.

    from rag_pipeline import get_action_plan
    plan = get_action_plan(risk_level="High", disaster="flood", location="Guwahati")

This replaces the hardcoded if/else action lists currently in main.py.
"""

from retrieval import get_relevant_chunks
from generation import generate_action_plan


def get_action_plan(risk_level: str, disaster: str, location: str = "", k: int = 5) -> dict:
    """
    Full grounded guidance pipeline: retrieve relevant chunks from NDMA/WHO
    guidance, then generate a ranked, cited, step-by-step action plan.

    Args:
        risk_level: "Low" | "Medium" | "High" (from Person A's risk-scoring function)
        disaster: e.g. "flood"
        location: free-text location string (optional, improves query specificity)
        k: number of source chunks to retrieve and ground the plan in

    Returns:
        dict with risk_level, disaster, location, and a list of cited actions.
        See generation.py for the exact shape.
    """
    chunks = get_relevant_chunks(risk_level, disaster, location, k=k)
    plan = generate_action_plan(chunks, risk_level, disaster, location)
    return plan


if __name__ == "__main__":
    import json

    plan = get_action_plan("High", "flood", "Guwahati, Assam")
    print(json.dumps(plan, indent=2, ensure_ascii=False))
