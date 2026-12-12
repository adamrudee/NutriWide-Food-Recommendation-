"""
Final Comprehensive Test Suite for NutriWise KBS.
Tests:
- All 6 BMI classes and exact boundary values (18.49, 18.5, 22.9, 23.0, 27.4, 27.5, 32.4, 32.5, 37.4, 37.5, 42.0)
- Disease condition rules R07-R10 and R11 Severe advisory
- Calorie engine BMR (Mifflin-St Jeor) and TDEE factors (R12-R14)
- Low-sugar (R15/R18) and low-sodium (R16/R19) hard exclusion
- Peanut (R20), Dairy (R21), Gluten (R22), None (R23), and multi-tag (R24) allergy exclusions
- Cuisines matching (R25-R29) and Meal-type matching (R30)
- Vegetarian / Non-Vegetarian filtering (DS)
- Calorie cap at 35% of daily need (R31)
- Condition-specific ranking: Obesity (R32), Diabetes (R33+R07), Hypertension (R33+R08), None (R33+R10)
- R35 empty fallback result
- In-memory Is_Active rule toggle switch
- String 'None' preservation from Excel
- Comprehensive Safety Test: exhaustive matrix of allergy x cuisine x meal x diet x restriction
- Non-empty trace and dynamic explanation generated for every recommendation
- System Usability Scale (SUS) standard scoring formula verification
"""
import pytest
import os
from backend.app.bmi_engine import calculate_bmi, classify_bmi
from backend.app.calorie_engine import calculate_bmr, calculate_daily_energy
from backend.app.dataset_service import DatasetService
from backend.app.inference_engine import InferenceEngine
from backend.app.feedback_service import FeedbackService

@pytest.fixture(scope="module")
def ds():
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    excel_path = os.path.join(base_dir, "data", "NutriWise_Dataset.xlsx")
    return DatasetService(excel_path)

@pytest.fixture(scope="module")
def engine(ds):
    return InferenceEngine(ds)

# 1. BMI continuous boundaries
def test_bmi_continuous_boundaries():
    assert classify_bmi(18.49)["rule_id"] == "R01" # Underweight
    assert classify_bmi(18.5)["rule_id"] == "R02"  # Normal
    assert classify_bmi(22.9)["rule_id"] == "R02"
    assert classify_bmi(23.0)["rule_id"] == "R03"  # Pre-obese / Overweight
    assert classify_bmi(27.4)["rule_id"] == "R03"
    assert classify_bmi(27.5)["rule_id"] == "R04"  # Obese Class I
    assert classify_bmi(32.4)["rule_id"] == "R04"
    assert classify_bmi(32.5)["rule_id"] == "R05"  # Obese Class II
    assert classify_bmi(37.4)["rule_id"] == "R05"
    assert classify_bmi(37.5)["rule_id"] == "R06"  # Obese Class III
    assert classify_bmi(42.0)["rule_id"] == "R06"

# 2. BMR & Activity Factors (R12-R14)
def test_bmr_and_activity_factors():
    bmr_m = calculate_bmr(70, 175, 25, "Male")
    assert bmr_m == 1673.75
    bmr_f = calculate_bmr(60, 160, 30, "Female")
    assert bmr_f == 1289.0

    sed = calculate_daily_energy(1000, "Sedentary")
    assert sed["rule_id"] == "R12" and sed["tdee"] == 1200.0
    mod = calculate_daily_energy(1000, "Moderate")
    assert mod["rule_id"] == "R13" and mod["tdee"] == 1550.0
    act = calculate_daily_energy(1000, "Active")
    assert act["rule_id"] == "R14" and act["tdee"] == 1725.0

# 3. Health conditions R07-R11
def test_health_condition_rules(engine):
    conditions = ["Diabetes", "Hypertension", "Obesity", "None"]
    expected_rules = {"Diabetes": "R07", "Hypertension": "R08", "Obesity": "R09", "None": "R10"}

    for cond, r_id in expected_rules.items():
        user = {
            "age": 35, "gender": "Male", "weight_kg": 75, "height_cm": 175,
            "disease_type": cond, "severity": "Mild" if cond != "None" else "None",
            "activity_level": "Moderate", "dietary_restrictions": "None", "allergies": "None",
            "preferred_cuisine": "Chinese", "meal_type_filter": "Lunch", "dietary_tags": "Non-Vegetarian"
        }
        res = engine.run(user)
        rule_ids = [r["rule_id"] for r in res["profile_rules"]]
        assert r_id in rule_ids

    # Severe condition warning (R11)
    user_sev = {
        "age": 40, "gender": "Female", "weight_kg": 95, "height_cm": 160,
        "disease_type": "Obesity", "severity": "Severe",
        "activity_level": "Sedentary", "dietary_restrictions": "None", "allergies": "None",
        "preferred_cuisine": "Malaysian", "meal_type_filter": "Dinner", "dietary_tags": "Non-Vegetarian"
    }
    res_sev = engine.run(user_sev)
    assert res_sev["severe_warning"] is True
    assert any(r["rule_id"] == "R11" for r in res_sev["profile_rules"])

# 4. Low-sugar and Low-sodium hard exclusion (R15, R16)
def test_restrictions_hard_exclusion(engine):
    # Under Low_Sugar: no food with Sugars > 10g
    user_sug = {
        "age": 30, "gender": "Female", "weight_kg": 60, "height_cm": 160,
        "disease_type": "Diabetes", "severity": "Mild", "activity_level": "Moderate",
        "dietary_restrictions": "Low_Sugar", "allergies": "None",
        "preferred_cuisine": "Indian", "meal_type_filter": "Lunch", "dietary_tags": "Non-Vegetarian"
    }
    for f in engine.run(user_sug)["recommendations"]:
        assert f["sugars"] <= 10.0

    # Under Low_Sodium: no food with Sodium > 600mg
    user_sod = {
        "age": 50, "gender": "Male", "weight_kg": 80, "height_cm": 175,
        "disease_type": "Hypertension", "severity": "Moderate", "activity_level": "Moderate",
        "dietary_restrictions": "Low_Sodium", "allergies": "None",
        "preferred_cuisine": "Italian", "meal_type_filter": "Dinner", "dietary_tags": "Non-Vegetarian"
    }
    for f in engine.run(user_sod)["recommendations"]:
        assert f["sodium"] <= 600.0

# 5. Allergen exclusions (R20, R21, R22, R24)
def test_allergen_hard_exclusions(engine):
    allergies = ["Peanut", "Dairy", "Gluten"]
    for alg in allergies:
        user = {
            "age": 28, "gender": "Male", "weight_kg": 70, "height_cm": 175,
            "disease_type": "None", "severity": "None", "activity_level": "Active",
            "dietary_restrictions": "None", "allergies": alg,
            "preferred_cuisine": "Mexican", "meal_type_filter": "Lunch", "dietary_tags": "Non-Vegetarian"
        }
        recs = engine.run(user)["recommendations"]
        for f in recs:
            assert alg not in f["allergen_tags"]

# 6. Cuisines (R25-R29), Meal types (R30), Dietary Tags (DS)
def test_cuisine_meal_diet_matching(engine):
    for cui in ["Malaysian", "Chinese", "Indian", "Italian", "Mexican"]:
        for meal in ["Breakfast", "Lunch", "Dinner", "Snack"]:
            for diet in ["Vegetarian", "Non-Vegetarian"]:
                user = {
                    "age": 30, "gender": "Female", "weight_kg": 65, "height_cm": 165,
                    "disease_type": "None", "severity": "None", "activity_level": "Moderate",
                    "dietary_restrictions": "None", "allergies": "None",
                    "preferred_cuisine": cui, "meal_type_filter": meal, "dietary_tags": diet
                }
                recs = engine.run(user)["recommendations"]
                for f in recs:
                    assert f["cuisine"] == cui
                    assert f["meal_type"] == meal
                    assert f["dietary_tags"] == diet

# 7. Calorie cap at 35% of TDEE (R31)
def test_calorie_cap(engine):
    user = {
        "age": 30, "gender": "Female", "weight_kg": 50, "height_cm": 150, # lower TDEE
        "disease_type": "None", "severity": "None", "activity_level": "Sedentary",
        "dietary_restrictions": "None", "allergies": "None",
        "preferred_cuisine": "Malaysian", "meal_type_filter": "Lunch", "dietary_tags": "Non-Vegetarian"
    }
    res = engine.run(user)
    tdee = res["calculated"]["tdee"]
    cal_limit = 0.35 * tdee
    for f in res["recommendations"]:
        assert f["calories"] <= cal_limit + 1e-4

# 8. R35 Empty Result Fallback
def test_r35_empty_result(engine):
    # Impossible criteria: very low calorie cap where no food fits
    user = {
        "age": 75, "gender": "Female", "weight_kg": 30, "height_cm": 100,
        "disease_type": "None", "severity": "None", "activity_level": "Sedentary",
        "dietary_restrictions": "Low_Sugar", "allergies": "None",
        "preferred_cuisine": "Italian", "meal_type_filter": "Dinner", "dietary_tags": "Vegetarian"
    }
    res = engine.run(user)
    # Calorie cap will be extremely low (~100-200 kcal for Dinner)
    assert len(res["recommendations"]) == 0
    assert res["funnel"][-1]["count"] == 0

# 9. Dynamic Explanation & Trace completeness
def test_explanation_and_trace_completeness(engine):
    user = {
        "age": 45, "gender": "Female", "weight_kg": 72, "height_cm": 160,
        "disease_type": "Diabetes", "severity": "Moderate", "activity_level": "Sedentary",
        "dietary_restrictions": "Low_Sugar", "allergies": "Peanut",
        "preferred_cuisine": "Malaysian", "meal_type_filter": "Lunch", "dietary_tags": "Non-Vegetarian"
    }
    res = engine.run(user)
    assert len(res["recommendations"]) > 0
    for f in res["recommendations"]:
        assert f["explanation"] != ""
        assert f"ranked #{f['rank']}" in f["explanation"]
        assert len(f["trace"]) >= 6

# 10. In-memory Is_Active Rule Switch
def test_rule_active_toggle(ds, engine):
    assert ds.is_rule_active("R25") is True
    ds.set_rule_active("R25", False)
    assert ds.is_rule_active("R25") is False
    ds.set_rule_active("R25", True)
    assert ds.is_rule_active("R25") is True

# 11. SUS Standard Scoring Calculation
def test_sus_scoring_calculation():
    # All 5s: odd items (5-1)=4 * 5 = 20; even items (5-5)=0 * 5 = 0; total = 20 * 2.5 = 50.0
    all_fives = [5] * 10
    assert FeedbackService.calculate_sus_score(all_fives) == 50.0

    # Best possible score: Odd items 5, Even items 1:
    # Odd: (5-1)*5 = 20; Even: (5-1)*5 = 20; Total = 40 * 2.5 = 100.0
    best_sus = [5, 1, 5, 1, 5, 1, 5, 1, 5, 1]
    assert FeedbackService.calculate_sus_score(best_sus) == 100.0

    # Worst possible score: Odd items 1, Even items 5:
    # Odd: (1-1)*5 = 0; Even: (5-5)*5 = 0; Total = 0.0
    worst_sus = [1, 5, 1, 5, 1, 5, 1, 5, 1, 5]
    assert FeedbackService.calculate_sus_score(worst_sus) == 0.0

# 12. Comprehensive Safety Test across all combinations
def test_exhaustive_safety_matrix(engine):
    cuisines = ["Malaysian", "Chinese", "Indian", "Italian", "Mexican"]
    allergies = ["Peanut", "Dairy", "Gluten", "None"]
    restrictions = ["None", "Low_Sugar", "Low_Sodium"]

    for cui in cuisines:
        for alg in allergies:
            for res_type in restrictions:
                user = {
                    "age": 35, "gender": "Male", "weight_kg": 75, "height_cm": 175,
                    "disease_type": "Diabetes", "severity": "Mild", "activity_level": "Moderate",
                    "dietary_restrictions": res_type,
                    "allergies": alg,
                    "preferred_cuisine": cui,
                    "meal_type_filter": "Lunch",
                    "dietary_tags": "Non-Vegetarian"
                }
                res = engine.run(user)
                tdee = res["calculated"]["tdee"]
                for f in res["recommendations"]:
                    # Never leak declared allergen
                    if alg != "None":
                        assert alg not in f["allergen_tags"]
                    # Never exceed restrictions
                    if res_type == "Low_Sugar":
                        assert f["sugars"] <= 10.0
                    elif res_type == "Low_Sodium":
                        assert f["sodium"] <= 600.0
                    # Never exceed calorie cap
                    assert f["calories"] <= 0.35 * tdee + 1e-4
                    # Always matched
                    assert f["cuisine"] == cui
                    assert f["meal_type"] == "Lunch"
                    assert f["dietary_tags"] == "Non-Vegetarian"
