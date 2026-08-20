from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def home():
    return {"message": "Sahayak API is running!"}


@app.get("/risk-check")
def risk_check():
    return {
        "risk_level": "Medium",
        "reason": "Heavy rainfall detected"
    }