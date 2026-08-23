from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

from risk_scoring import assess_flood_risk
from rag_pipeline import get_action_plan

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve script.js, style.css, and any other static assets from the project
# root. Mounted under /static so it doesn't collide with the API routes below.
app.mount("/static", StaticFiles(directory="."), name="static")


class RiskCheckInput(BaseModel):
    location: str
    rainfall_mm: float
    water_level_m: float


class SahayakInput(BaseModel):
    location: str
    rainfall_mm: float
    water_level_m: float
    disaster: str = "flood"


@app.get("/")
def home():
    return {"message": "Sahayak API is running!"}


@app.get("/app")
def serve_ui():
    """Serves the frontend (index.html) so the whole thing runs from one server."""
    return FileResponse("index.html")


@app.post("/risk-check")
def risk_check(data: RiskCheckInput):
    """Person A's risk-scoring layer: rainfall + water level -> risk level."""
    return assess_flood_risk(
        location=data.location,
        rainfall_mm=data.rainfall_mm,
        water_level_m=data.water_level_m,
    )


@app.post("/action-plan")
def action_plan(data: SahayakInput):
    """Person B's RAG layer: risk level -> cited, ranked action plan.

    Runs risk scoring first (so this endpoint is usable standalone with raw
    conditions, matching the original spec of two independent endpoints),
    then feeds the resulting risk level into the RAG pipeline.
    """
    risk = assess_flood_risk(
        location=data.location,
        rainfall_mm=data.rainfall_mm,
        water_level_m=data.water_level_m,
    )
    plan = get_action_plan(
        risk_level=risk["risk_level"],
        disaster=data.disaster,
        location=data.location,
    )
    return plan


@app.post("/sahayak")
def sahayak(data: SahayakInput):
    """Combined endpoint: real risk score + real cited action plan in one call."""
    risk = assess_flood_risk(
        location=data.location,
        rainfall_mm=data.rainfall_mm,
        water_level_m=data.water_level_m,
    )
    plan = get_action_plan(
        risk_level=risk["risk_level"],
        disaster=data.disaster,
        location=data.location,
    )

    return {
        "disaster": data.disaster,
        "location": data.location,
        "risk_level": risk["risk_level"],
        "reason": risk["reason"],
        "actions": plan["actions"],
        "generated_by": plan.get("generated_by"),
    }