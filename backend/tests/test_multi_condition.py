"""
Tests for multiple primary conditions and multiple/high-sugar/high-sodium clinical restrictions.
"""
import os
import sys

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from backend.app.dataset_service import DatasetService
from backend.app.recommendation_service import RecommendationService

DATA_PATH = os.path.join(ROOT_DIR, "data", "NutriWise_Dataset.xlsx")
LOGS_DIR = os.path.join(ROOT_DIR, "data", "logs")


def test_multi_condition_and_multi_restriction():
    ds = DatasetService.get_instance(DATA_PATH)
    svc = RecommendationService(ds, LOGS_DIR)

    payload = {
        "age": 50,
        "gender": "Male",
        "weight_kg": 85,
        "height_cm": 170,
        "disease_type": ["Diabetes", "Hypertension"],
        "severity": "Moderate",
        "activity_level": "Sedentary",
        "dietary_tags": "Non-Vegetarian",
        "dietary_restrictions": ["Low_Sugar", "Low_Sodium"],
        "allergies": "None",
        "preferred_cuisine": "Malaysian",
        "meal_type_filter": "Lunch",
    }
    err, cleaned = svc.validate_user_input(payload)
    assert err is None, f"Unexpected validation error: {err}"
    assert cleaned["disease_type"] == "Diabetes, Hypertension"
    assert cleaned["dietary_restrictions"] == "Low_Sugar, Low_Sodium"

    res = svc.engine.run(cleaned)
    rule_ids = [r["rule_id"] for r in res["profile_rules"]]
    assert "R07" in rule_ids
    assert "R08" in rule_ids

    for food in res["recommendations"]:
        assert food["sugars"] <= 10.0
        assert food["sodium"] <= 600.0


def test_high_sugar_and_high_sodium_restrictions():
    ds = DatasetService.get_instance(DATA_PATH)
    svc = RecommendationService(ds, LOGS_DIR)

    payload = {
        "age": 42,
        "gender": "Female",
        "weight_kg": 65,
        "height_cm": 162,
        "disease_type": ["Diabetes"],
        "severity": "Mild",
        "activity_level": "Moderate",
        "dietary_tags": "Vegetarian",
        "dietary_restrictions": ["High_Sugar", "High_Sodium"],
        "allergies": "None",
        "preferred_cuisine": "Indian",
        "meal_type_filter": "Dinner",
    }
    err, cleaned = svc.validate_user_input(payload)
    assert err is None, f"Unexpected validation error: {err}"

    res = svc.engine.run(cleaned)
    for food in res["recommendations"]:
        assert food["sugars"] <= 10.0
        assert food["sodium"] <= 600.0


def test_multiple_allergies_exclusion():
    ds = DatasetService.get_instance(DATA_PATH)
    svc = RecommendationService(ds, LOGS_DIR)

    payload = {
        "age": 35,
        "gender": "Male",
        "weight_kg": 75,
        "height_cm": 175,
        "disease_type": ["None"],
        "severity": "None",
        "activity_level": "Moderate",
        "dietary_tags": "Non-Vegetarian",
        "dietary_restrictions": ["None"],
        "allergies": ["Dairy", "Peanut"],
        "preferred_cuisine": "Malaysian",
        "meal_type_filter": "Lunch",
    }
    err, cleaned = svc.validate_user_input(payload)
    assert err is None, f"Unexpected validation error: {err}"
    assert cleaned["allergies"] == "Dairy, Peanut"

    res = svc.engine.run(cleaned)
    for food in res["recommendations"]:
        assert "Dairy" not in food["allergen_tags"]
        assert "Peanut" not in food["allergen_tags"]

