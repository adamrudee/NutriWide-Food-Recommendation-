"""
Ranking Engine Module.
Orders foods that passed all hard filters according to health conditions:
- Obesity: higher fibre first, then lower calories (R32).
- Diabetes: higher fibre, then lower sugars, then lower carbohydrates (R33 + R07).
- Hypertension: lower sodium first, then higher fibre (R33 + R08).
- None: higher fibre first, then lower sodium (R33 + R10).
- Ties broken by Food_ID (ascending).
"""
from typing import List, Dict, Any, Tuple, Union

def rank_foods(foods: List[Dict[str, Any]], disease_type: Union[str, List[str]]) -> Tuple[List[Dict[str, Any]], str]:
    """
    Ranks filtered foods based on single or multiple condition prioritisation.
    Returns (ranked_foods, reason_text).
    """
    if isinstance(disease_type, list):
        conditions = [c.strip() for c in disease_type if c and c.strip() and c.strip() != "None"]
    else:
        conditions = [c.strip() for c in str(disease_type).split(",") if c.strip() and c.strip() != "None"]

    cond_set = set(conditions)

    if cond_set == {"Obesity"}:
        # higher fibre first (desc), then lower calories (asc), then id (asc)
        reason = "R32: higher fibre first, then lower calories"
        ranked = sorted(
            foods,
            key=lambda f: (-f["fiber"], f["calories"], f["id"])
        )
    elif cond_set == {"Diabetes"}:
        # higher fibre first (desc), then lower sugars (asc), then lower carbs (asc), then id (asc)
        reason = "R33 + R07: higher fibre, then lower sugars, then lower carbohydrates"
        ranked = sorted(
            foods,
            key=lambda f: (-f["fiber"], f["sugars"], f["carbs"], f["id"])
        )
    elif cond_set == {"Hypertension"}:
        # lower sodium first (asc), then higher fibre (desc), then id (asc)
        reason = "R33 + R08: lower sodium first, then higher fibre"
        ranked = sorted(
            foods,
            key=lambda f: (f["sodium"], -f["fiber"], f["id"])
        )
    elif cond_set == {"Diabetes", "Hypertension"}:
        reason = "R33 + R07 + R08: higher fibre, lower sugars, lower sodium, then lower carbohydrates"
        ranked = sorted(
            foods,
            key=lambda f: (-f["fiber"], f["sugars"], f["sodium"], f["carbs"], f["id"])
        )
    elif cond_set == {"Diabetes", "Obesity"}:
        reason = "R32 + R33 + R07 + R09: higher fibre, lower sugars, lower calories, then lower carbohydrates"
        ranked = sorted(
            foods,
            key=lambda f: (-f["fiber"], f["sugars"], f["calories"], f["carbs"], f["id"])
        )
    elif cond_set == {"Hypertension", "Obesity"}:
        reason = "R32 + R33 + R08 + R09: lower sodium, higher fibre, then lower calories"
        ranked = sorted(
            foods,
            key=lambda f: (f["sodium"], -f["fiber"], f["calories"], f["id"])
        )
    elif cond_set == {"Diabetes", "Hypertension", "Obesity"}:
        reason = "R32 + R33 + R07 + R08 + R09: higher fibre, lower sugars, lower sodium, then lower calories"
        ranked = sorted(
            foods,
            key=lambda f: (-f["fiber"], f["sugars"], f["sodium"], f["calories"], f["carbs"], f["id"])
        )
    else:
        # None: higher fibre first (desc), then lower sodium (asc), then id (asc)
        reason = "R33 + R10: higher fibre, then lower sodium (balanced profile)"
        ranked = sorted(
            foods,
            key=lambda f: (-f["fiber"], f["sodium"], f["id"])
        )

    for idx, item in enumerate(ranked):
        item["rank"] = idx + 1
        item["why_ranked"] = reason

    return ranked, reason
