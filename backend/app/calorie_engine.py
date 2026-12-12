"""
Calorie Engine Module.
Calculates Basal Metabolic Rate (BMR) using the Mifflin-St Jeor equation:
Men:   BMR = 10 * weight(kg) + 6.25 * height(cm) - 5 * age(y) + 5
Women: BMR = 10 * weight(kg) + 6.25 * height(cm) - 5 * age(y) - 161

Total Daily Energy Expenditure (TDEE):
TDEE = BMR * activity_factor
Activity factors:
- Sedentary: 1.2 (R12)
- Moderate:  1.55 (R13)
- Active:    1.725 (R14)
(Marked clearly as provisional estimates, not official MOH values)
"""
from typing import Dict, Any

ACTIVITY_FACTORS = {
    "Sedentary": {"factor": 1.2, "rule_id": "R12"},
    "Moderate": {"factor": 1.55, "rule_id": "R13"},
    "Active": {"factor": 1.725, "rule_id": "R14"}
}

def calculate_bmr(weight_kg: float, height_cm: float, age: int, gender: str) -> float:
    """Calculates BMR using Mifflin-St Jeor equation."""
    if weight_kg <= 0 or height_cm <= 0 or age <= 0:
        raise ValueError("Weight, height, and age must be strictly positive.")
    
    base = 10.0 * weight_kg + 6.25 * height_cm - 5.0 * age
    g_lower = gender.strip().lower()
    if g_lower == "male":
        return base + 5.0
    elif g_lower == "female":
        return base - 161.0
    else:
        raise ValueError(f"Unknown gender: {gender}. Must be 'Male' or 'Female'.")

def calculate_daily_energy(bmr: float, activity_level: str) -> Dict[str, Any]:
    """Calculates TDEE and returns rule metadata."""
    act_info = ACTIVITY_FACTORS.get(activity_level)
    if not act_info:
        raise ValueError(f"Invalid activity level: {activity_level}. Choose from Sedentary, Moderate, Active.")
    
    factor = act_info["factor"]
    rule_id = act_info["rule_id"]
    tdee = bmr * factor

    return {
        "rule_id": rule_id,
        "activity_level": activity_level,
        "factor": factor,
        "tdee": tdee,
        "note": "Provisional activity multiplier, not official MOH clinical value."
    }
