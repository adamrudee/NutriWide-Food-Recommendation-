"""
Explanation Engine Module.
Generates rule evaluations and dynamic natural-language sentences
based on actual values from the rule trace, never from generic templates.
"""
from typing import Dict, Any, List

def format_num(val: float, decimals: int = 1) -> str:
    s = f"{val:.{decimals}f}"
    return s.rstrip("0").rstrip(".") if "." in s else s

def generate_recommendation_sentence(
    food: Dict[str, Any],
    user: Dict[str, Any],
    tdee: float,
    rank: int,
    total_recs: int,
    why_ranked: str
) -> str:
    """
    Constructs an evidence-based explanation sentence from actual evaluation values.
    """
    parts = []
    # Cuisine and meal match
    parts.append(f"matches your {user['preferred_cuisine']} cuisine and {user['meal_type_filter'].lower()} meal type")
    
    # Dietary tag
    parts.append(f"satisfies your {user['dietary_tags']} dietary tag")

    # Allergy screening
    raw_alg = user.get("allergies", "None")
    alg_str = ", ".join(raw_alg) if isinstance(raw_alg, list) else str(raw_alg)
    if alg_str == "None":
        parts.append("applies no allergy exclusion because none was declared")
    else:
        parts.append(f"passes the {alg_str} allergy screening (Allergen_Tags = {food['allergen_tags_raw']})")

    # Dietary restriction(s)
    raw_res = user.get("dietary_restrictions", "None")
    if isinstance(raw_res, list):
        res_list = [r.strip() for r in raw_res if r and r.strip()]
    else:
        res_list = [r.strip() for r in str(raw_res).split(",") if r.strip()]

    if "Low_Sugar" in res_list or "High_Sugar" in res_list:
        label = "low-sugar" if "Low_Sugar" in res_list else "high-sugar restriction"
        parts.append(f"meets the {label} requirement (Sugars {format_num(food['sugars'])} g <= 10 g)")
    if "Low_Sodium" in res_list or "High_Sodium" in res_list:
        label = "low-sodium" if "Low_Sodium" in res_list else "high-sodium restriction"
        parts.append(f"meets the {label} requirement (Sodium {format_num(food['sodium'])} mg <= 600 mg)")

    # Calorie allocation
    cal_pct = (food["calories"] / tdee * 100.0) if tdee > 0 else 0
    parts.append(
        f"stays within the 35% per-meal calorie allocation ({format_num(food['calories'])} kcal is {format_num(cal_pct)}% of your estimated {format_num(tdee, 0)} kcal/day)"
    )

    all_except_last = ", ".join(parts[:-1])
    sentence = f"This meal was recommended because it {all_except_last}, and {parts[-1]}. It is ranked #{rank} of {total_recs} by {why_ranked}."
    return sentence

def generate_rejection_sentence(food: Dict[str, Any], user: Dict[str, Any], trace: List[Dict[str, Any]]) -> str:
    """
    Constructs a rejection explanation from the failed rule evaluations.
    """
    failed_reasons = []
    for step in trace:
        if step["result"] == "REJECTED":
            failed_reasons.append(f"{step['rule_id']} ({step['then_action']})")

    if not failed_reasons:
        return "This food passed all individual filters."

    return "This food was rejected by: " + "; ".join(failed_reasons) + ". Rejected foods are never shown as recommendations."
