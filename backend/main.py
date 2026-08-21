from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class DisasterInput(BaseModel):
    disaster: str
    location: str
    severity: str


@app.get("/")
def home():
    return {"message": "Sahayak API is running!"}


@app.post("/risk-check")
def risk_check(data: DisasterInput):

    severity = data.severity.lower()

    if severity == "high":
        risk_level = "High"
        reason = f"High severity {data.disaster} reported in {data.location}"

    elif severity == "medium":
        risk_level = "Medium"
        reason = f"Medium severity {data.disaster} reported in {data.location}"

    else:
        risk_level = "Low"
        reason = f"Low severity {data.disaster} reported in {data.location}"

    return {
        "disaster": data.disaster,
        "location": data.location,
        "risk_level": risk_level,
        "reason": reason
    }
@app.post("/action-plan")
def action_plan(data: DisasterInput):

    if data.disaster.lower() == "flood":
        actions = [
            "Move to higher ground",
            "Avoid flooded roads",
            "Keep emergency documents ready",
            "Contact local emergency services"
        ]

    elif data.disaster.lower() == "earthquake":
        actions = [
            "Move away from buildings",
            "Drop, cover and hold on",
            "Avoid damaged structures",
            "Contact local emergency services"
        ]

    else:
        actions = [
            "Move to a safe location",
            "Follow local emergency instructions",
            "Keep emergency documents ready",
            "Contact local emergency services"
        ]

    return {
        "disaster": data.disaster,
        "location": data.location,
        "severity": data.severity,
        "actions": actions
    }
@app.post("/sahayak")
def sahayak(data: DisasterInput):

    # Risk Check
    severity = data.severity.lower()

    if severity == "high":
        risk_level = "High"
        reason = f"High severity {data.disaster} reported in {data.location}"

    elif severity == "medium":
        risk_level = "Medium"
        reason = f"Medium severity {data.disaster} reported in {data.location}"

    else:
        risk_level = "Low"
        reason = f"Low severity {data.disaster} reported in {data.location}"

    # Action Plan
    if data.disaster.lower() == "flood":
        actions = [
            "Move to higher ground",
            "Avoid flooded roads",
            "Keep emergency documents ready",
            "Contact local emergency services"
        ]

    elif data.disaster.lower() == "earthquake":
        actions = [
            "Move away from buildings",
            "Drop, cover and hold on",
            "Avoid damaged structures",
            "Contact local emergency services"
        ]

    else:
        actions = [
            "Move to a safe location",
            "Follow local emergency instructions",
            "Keep emergency documents ready",
            "Contact local emergency services"
        ]

    # Combined Sahayak Response
    return {
        "disaster": data.disaster,
        "location": data.location,
        "severity": data.severity,
        "risk_level": risk_level,
        "reason": reason,
        "actions": actions
    }