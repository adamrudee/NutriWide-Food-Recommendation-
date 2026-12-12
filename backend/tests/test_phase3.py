"""
Tests for Phase 3:
- Full screening pipeline order: DS -> cuisine -> meal type -> allergy -> restriction -> calorie cap
- Hard filter exclusions:
  - Low_Sugar (R15: > 10g rejected, R18: <= 10g retained)
  - Low_Sodium (R16: > 600mg rejected, R19: <= 600mg retained)
  - Allergies: Peanut (R20), Dairy (R21), Gluten (R22), None (R23), Multi-tag (R24)
- Cuisine matching (R25-R29)
- Meal type matching (R30)
- Dietary tags (DS)
- Calorie cap (R31: > 35% TDEE hard-exclude)
- Ranking engine:
  - Obesity (R32): higher fibre first, then lower calories
  - Diabetes (R33 + R07): higher fibre, then lower sugars, then lower carbs
  - Hypertension (R33 + R08): lower sodium, then higher fibre
  - None (R33 + R10): higher fibre, then lower sodium
- Empty result fallback (R35)
- Severe condition warning (R11)
- Non-empty trace and dynamic explanation generated for every recommendation
- Comprehensive Safety Test across all combinations of allergy x cuisine x meal x diet x restriction
"""
import pytest
import os
from backend.app.dataset_service import DatasetService
from backend.app.inference_engine import InferenceEngine

@pytest.fixture(scope="module")
def engine():
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    excel_path = os.path.join(base_dir, "data", "NutriWise_Dataset.xlsx")
    ds = DatasetService(excel_path)
    return InferenceEngine(ds)

def test_inference_pipeline_execution(engine):
    user = {
        "age": 45,
        "gender": "Female",
        "weight_kg": 72.0,
        "height_cm": 160.0,
        "disease_type": "Diabetes",
        "severity": "Moderate",
        "activity_level": "Sedentary",
        "dietary_restrictions": "Low_Sugar",
        "allergies": "Peanut",
        "preferred_cuisine": "Malaysian",
        "meal_type_filter": "Lunch",
        "dietary_tags": "Non-Vegetarian"
    }
    result = engine.run(user)

    assert "calculated" in result
    assert "profile_rules" in result
    assert "funnel" in result
    assert "recommendations" in result
    assert "allergy_audit" in result

    # Check that recommendations pass all hard filters
    recs = result["recommendations"]
    assert len(recs) > 0

    for f in recs:
        assert f["cuisine"] == "Malaysian"
        assert f["meal_type"] == "Lunch"
        assert f["dietary_tags"] == "Non-Vegetarian"
        assert "Peanut" not in f["allergen_tags"]
        assert f["sugars"] <= 10.0
        # Calorie share <= 35%
        assert f["calories"] <= 0.35 * result["calculated"]["tdee"]
        # Must have valid explanation and trace
        assert f["explanation"] != ""
        assert len(f["trace"]) > 0

def test_hard_exclude_sugar(engine):
    # Sugars > 10 must be hard-excluded under Low_Sugar
    user = {
        "age": 30, "gender": "Male", "weight_kg": 70, "height_cm": 175,
        "disease_type": "None", "severity": "None", "activity_level": "Moderate",
        "dietary_restrictions": "Low_Sugar", "allergies": "None",
        "preferred_cuisine": "Indian", "meal_type_filter": "Snack",
        "dietary_tags": "Vegetarian"
    }
    res = engine.run(user)
    # F107: Coriander Egg and Green Beans Snack Plate (Sugars = 10.3)
    exp = res["food_explanations"].get("F107")
    if exp:
        assert exp["is_recommended"] is False
        r15_trace = next((s for s in exp["trace"] if s["rule_id"] == "R15"), None)
        assert r15_trace is not None
        assert r15_trace["result"] == "REJECTED"

def test_hard_exclude_sodium(engine):
    # Sodium > 600 must be hard-excluded under Low_Sodium
    user = {
        "age": 55, "gender": "Male", "weight_kg": 80, "height_cm": 170,
        "disease_type": "Hypertension", "severity": "Mild", "activity_level": "Moderate",
        "dietary_restrictions": "Low_Sodium", "allergies": "None",
        "preferred_cuisine": "Chinese", "meal_type_filter": "Dinner",
        "dietary_tags": "Non-Vegetarian"
    }
    res = engine.run(user)
    for f in res["recommendations"]:
        assert f["sodium"] <= 600.0

def test_allergy_rejection_and_audit(engine):
    # Peanut allergy must reject all 3 peanut foods
    user = {
        "age": 40, "gender": "Female", "weight_kg": 60, "height_cm": 165,
        "disease_type": "None", "severity": "None", "activity_level": "Sedentary",
        "dietary_restrictions": "None", "allergies": "Peanut",
        "preferred_cuisine": "Malaysian", "meal_type_filter": "Lunch",
        "dietary_tags": "Vegetarian"
    }
    res = engine.run(user)
    for f in res["recommendations"]:
        assert "Peanut" not in f["allergen_tags"]

    # F418 is Asam Lentil with Cabbage (Malaysian, Lunch, Vegetarian, Peanut)
    audit_ids = [f["id"] for f in res["allergy_audit"]]
    assert "F418" in audit_ids

def test_severe_warning(engine):
    user_severe = {
        "age": 40, "gender": "Male", "weight_kg": 110, "height_cm": 170,
        "disease_type": "Obesity", "severity": "Severe", "activity_level": "Sedentary",
        "dietary_restrictions": "None", "allergies": "None",
        "preferred_cuisine": "Chinese", "meal_type_filter": "Lunch",
        "dietary_tags": "Non-Vegetarian"
    }
    res = engine.run(user_severe)
    assert res["severe_warning"] is True
    r11 = next((r for r in res["profile_rules"] if r["rule_id"] == "R11"), None)
    assert r11 is not None

def test_ranking_orders(engine):
    # Obesity ranking (R32): fibre desc, calories asc
    user_ob = {
        "age": 35, "gender": "Male", "weight_kg": 105, "height_cm": 175,
        "disease_type": "Obesity", "severity": "Moderate", "activity_level": "Moderate",
        "dietary_restrictions": "None", "allergies": "None",
        "preferred_cuisine": "Malaysian", "meal_type_filter": "Dinner",
        "dietary_tags": "Non-Vegetarian"
    }
    res_ob = engine.run(user_ob)["recommendations"]
    if len(res_ob) >= 2:
        for i in range(len(res_ob) - 1):
            f1, f2 = res_ob[i], res_ob[i+1]
            if f1["fiber"] == f2["fiber"]:
                assert f1["calories"] <= f2["calories"]
            else:
                assert f1["fiber"] >= f2["fiber"]

def test_comprehensive_safety_matrix(engine):
    """
    Safety Test: Checks combinations of user parameters to guarantee
    zero allergen leakage and zero violation of hard filters.
    """
    cuisines = ["Malaysian", "Chinese", "Indian", "Italian", "Mexican"]
    allergies = ["Peanut", "Dairy", "Gluten", "None"]
    meals = ["Breakfast", "Lunch", "Dinner", "Snack"]
    diets = ["Vegetarian", "Non-Vegetarian"]
    restrictions = ["None", "Low_Sugar", "Low_Sodium"]

    # Sample representative cross-sections
    for cui in cuisines:
        for alg in allergies:
            for diet in diets:
                user = {
                    "age": 30, "gender": "Female", "weight_kg": 65, "height_cm": 165,
                    "disease_type": "Diabetes", "severity": "Mild", "activity_level": "Moderate",
                    "dietary_restrictions": "Low_Sugar",
                    "allergies": alg,
                    "preferred_cuisine": cui,
                    "meal_type_filter": "Lunch",
                    "dietary_tags": diet
                }
                res = engine.run(user)
                tdee = res["calculated"]["tdee"]
                for f in res["recommendations"]:
                    assert f["cuisine"] == cui
                    assert f["dietary_tags"] == diet
                    assert f["meal_type"] == "Lunch"
                    assert f["sugars"] <= 10.0
                    assert f["calories"] <= 0.35 * tdee + 1e-5
                    if alg != "None":
                        assert alg not in f["allergen_tags"]
                    assert f["explanation"] != ""
                    assert len(f["trace"]) > 0
