"""
Person A's task: rule-based flood risk scoring.

Given rainfall (mm) + river water level (m) [+ optional river discharge],
returns a risk level (Low / Medium / High) with reasoning.

Thresholds are derived from the actual percentile distribution of
flood_risk_dataset_india.csv (n=10,000), not arbitrary guesses:

    Rainfall (mm):            p25=76   p50=151  p75=223  max=300
    Water Level (m):          p25=2.5  p50=5.0  p75=7.5  max=10
    River Discharge (m3/s):   p25=1285 p50=2531 p75=3768 max=5000

Rule of thumb used: p75+ on either rainfall or water level pushes risk up
a level; both p75+ together (or either near max) pushes to High. This is
a simple, explainable rule-based system as specced — no ML.
"""

RAINFALL_MEDIUM = 150   # mm
RAINFALL_HIGH = 220     # mm

WATER_LEVEL_MEDIUM = 5.0   # m
WATER_LEVEL_HIGH = 7.5     # m


def assess_flood_risk(location: str, rainfall_mm: float, water_level_m: float) -> dict:
    """
    Rule-based flood risk scoring.

    Args:
        location: free-text location name
        rainfall_mm: rainfall in millimetres
        water_level_m: river water level in metres

    Returns:
        dict with location, rainfall_mm, water_level_m, risk_level, reasoning
    """
    rainfall_flag = (
        "high" if rainfall_mm >= RAINFALL_HIGH
        else "medium" if rainfall_mm >= RAINFALL_MEDIUM
        else "low"
    )
    water_flag = (
        "high" if water_level_m >= WATER_LEVEL_HIGH
        else "medium" if water_level_m >= WATER_LEVEL_MEDIUM
        else "low"
    )

    flags = {rainfall_flag, water_flag}

    if "high" in flags:
        risk_level = "High"
    elif "medium" in flags:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    reason = (
        f"Rainfall {rainfall_mm:.1f}mm ({rainfall_flag}) and water level "
        f"{water_level_m:.1f}m ({water_flag}) in {location} "
        f"→ {risk_level} flood risk."
    )

    return {
        "location": location,
        "rainfall_mm": rainfall_mm,
        "water_level_m": water_level_m,
        "risk_level": risk_level,
        "reason": reason,
    }


if __name__ == "__main__":
    tests = [
        ("Guwahati, Assam", 240, 8.5),   # both high -> High
        ("Patna, Bihar", 180, 4.0),       # rainfall medium, water low -> Medium
        ("Jaipur, Rajasthan", 40, 1.5),   # both low -> Low
        ("Kochi, Kerala", 100, 6.5),      # rainfall low, water medium -> Medium
    ]
    for location, rainfall, water in tests:
        result = assess_flood_risk(location, rainfall, water)
        print(result["reason"])
