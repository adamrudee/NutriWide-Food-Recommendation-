"""
BMI Calculation Module.
Calculates Body Mass Index (BMI) and classifies into continuous bands according to prompt:
< 18.5  -> Underweight (R01)
< 23.0  -> Normal (R02)
< 27.5  -> Pre-obese / Overweight (R03)
< 32.5  -> Obese Class I (R04)
< 37.5  -> Obese Class II (R05)
>= 37.5 -> Obese Class III (R06)
"""
from typing import Dict, Any

def calculate_bmi(weight_kg: float, height_cm: float) -> float:
    """Calculates BMI from weight (kg) and height (cm)."""
    if height_cm <= 0 or weight_kg <= 0:
        raise ValueError("Weight and height must be strictly positive.")
    height_m = height_cm / 100.0
    return weight_kg / (height_m * height_m)

def classify_bmi(bmi: float) -> Dict[str, Any]:
    """
    Classifies BMI according to non-gapped boundaries:
    < 18.5: Underweight (R01)
    < 23.0: Normal (R02)
    < 27.5: Pre-obese / Overweight (R03)
    < 32.5: Obese Class I (R04)
    < 37.5: Obese Class II (R05)
    >= 37.5: Obese Class III (R06)
    """
    if bmi < 18.5:
        return {
            "rule_id": "R01",
            "category": "Underweight",
            "guidance": "Provide balanced-diet guidance."
        }
    elif bmi < 23.0:
        return {
            "rule_id": "R02",
            "category": "Normal",
            "guidance": "Maintain healthy eating and physical activity."
        }
    elif bmi < 27.5:
        return {
            "rule_id": "R03",
            "category": "Pre-obese / Overweight",
            "guidance": "Recommend healthy portions and physical activity."
        }
    elif bmi < 32.5:
        return {
            "rule_id": "R04",
            "category": "Obese Class I",
            "guidance": "Prioritise individualised healthy eating and weight management."
        }
    elif bmi < 37.5:
        return {
            "rule_id": "R05",
            "category": "Obese Class II",
            "guidance": "Recommend professional support."
        }
    else:
        return {
            "rule_id": "R06",
            "category": "Obese Class III",
            "guidance": "Recommend professional healthcare and nutrition assessment."
        }
