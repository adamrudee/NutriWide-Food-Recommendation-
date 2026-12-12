"""
Tests for Phase 2:
- BMI engine calculations and boundary classifications (22.9, 23.0, 27.4, 27.5, 32.4, 32.5, 37.4, 37.5)
- Calorie engine BMR calculations (Mifflin-St Jeor) and TDEE activity factor rules (R12-R14)
- Dataset loader validation: 500 foods, 1000 profiles, 'None' preserved, Food_ID F001-F500, parameters, active rules switch.
"""
import pytest
import os
from backend.app.bmi_engine import calculate_bmi, classify_bmi
from backend.app.calorie_engine import calculate_bmr, calculate_daily_energy
from backend.app.dataset_service import DatasetService

def test_bmi_calculation():
    # 70 kg, 175 cm -> 70 / (1.75^2) = 22.857
    bmi = calculate_bmi(70, 175)
    assert round(bmi, 2) == 22.86

def test_bmi_classification_boundaries():
    # Boundary: < 18.5 -> Underweight (R01)
    assert classify_bmi(18.49)["rule_id"] == "R01"
    assert classify_bmi(18.49)["category"] == "Underweight"

    # Boundary: 18.5 to 22.9 -> Normal (R02)
    assert classify_bmi(18.5)["rule_id"] == "R02"
    assert classify_bmi(22.9)["rule_id"] == "R02"
    assert classify_bmi(22.999)["rule_id"] == "R02"

    # Boundary: 23.0 to 27.4 -> Pre-obese / Overweight (R03)
    assert classify_bmi(23.0)["rule_id"] == "R03"
    assert classify_bmi(27.4)["rule_id"] == "R03"
    assert classify_bmi(27.499)["rule_id"] == "R03"

    # Boundary: 27.5 to 32.4 -> Obese Class I (R04)
    assert classify_bmi(27.5)["rule_id"] == "R04"
    assert classify_bmi(32.4)["rule_id"] == "R04"
    assert classify_bmi(32.499)["rule_id"] == "R04"

    # Boundary: 32.5 to 37.4 -> Obese Class II (R05)
    assert classify_bmi(32.5)["rule_id"] == "R05"
    assert classify_bmi(37.4)["rule_id"] == "R05"
    assert classify_bmi(37.499)["rule_id"] == "R05"

    # Boundary: >= 37.5 -> Obese Class III (R06)
    assert classify_bmi(37.5)["rule_id"] == "R06"
    assert classify_bmi(42.0)["rule_id"] == "R06"

def test_calorie_engine_bmr():
    # Men: 10*70 + 6.25*175 - 5*25 + 5 = 700 + 1093.75 - 125 + 5 = 1673.75
    bmr_m = calculate_bmr(70, 175, 25, "Male")
    assert bmr_m == 1673.75

    # Women: 10*60 + 6.25*160 - 5*30 - 161 = 600 + 1000 - 150 - 161 = 1289.0
    bmr_f = calculate_bmr(60, 160, 30, "Female")
    assert bmr_f == 1289.0

def test_calorie_engine_activity_factors():
    bmr = 1500.0
    # Sedentary (R12) -> 1.2
    res_sed = calculate_daily_energy(bmr, "Sedentary")
    assert res_sed["rule_id"] == "R12"
    assert res_sed["factor"] == 1.2
    assert res_sed["tdee"] == 1800.0

    # Moderate (R13) -> 1.55
    res_mod = calculate_daily_energy(bmr, "Moderate")
    assert res_mod["rule_id"] == "R13"
    assert res_mod["factor"] == 1.55
    assert res_mod["tdee"] == 2325.0

    # Active (R14) -> 1.725
    res_act = calculate_daily_energy(bmr, "Active")
    assert res_act["rule_id"] == "R14"
    assert res_act["factor"] == 1.725
    assert res_act["tdee"] == 2587.5

def test_dataset_service_loading():
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    excel_path = os.path.join(base_dir, "data", "NutriWise_Dataset.xlsx")
    ds = DatasetService(excel_path)

    # 1. Check Foods
    foods = ds.get_foods()
    assert len(foods) == 500
    assert foods[0]["id"] == "F001"
    assert foods[499]["id"] == "F500"

    # 2. Check string 'None' is preserved and not NaN
    none_allergen_foods = [f for f in foods if f["allergen_tags_raw"] == "None"]
    assert len(none_allergen_foods) > 0

    # Check peanut foods count (exactly 3)
    peanut_foods = [f for f in foods if "Peanut" in f["allergen_tags"]]
    assert len(peanut_foods) == 3

    # Check sugar > 10 count (exactly 2)
    sug_gt_10 = [f for f in foods if f["sugars"] > 10.0]
    assert len(sug_gt_10) == 2

    # Check sodium > 600 count (exactly 62)
    sod_gt_600 = [f for f in foods if f["sodium"] > 600.0]
    assert len(sod_gt_600) == 62

    # 3. Check Rules
    rules = ds.get_rules()
    assert len(rules) == 36 # R01-R35 + DS
    assert "R01" in rules
    assert "R35" in rules
    assert "DS" in rules
    assert "R36" not in rules

    # Test Is_Active switch
    assert ds.is_rule_active("R01") is True
    ds.set_rule_active("R01", False)
    assert ds.is_rule_active("R01") is False
    ds.set_rule_active("R01", True)
    assert ds.is_rule_active("R01") is True

    # 4. Check Parameters
    assert ds.get_parameter("sugar_limit") == 10.0
    assert ds.get_parameter("sodium_limit") == 600.0
    assert ds.get_parameter("calorie_share_limit") == 0.35
    assert ds.get_parameter("age_min") == 18
    assert ds.get_parameter("age_max") == 75

    # 5. Check User Profiles
    profiles = ds.user_profiles
    assert len(profiles) == 1000
    assert profiles[0]["disease_type"] in ["Diabetes", "Hypertension", "Obesity", "None"]
