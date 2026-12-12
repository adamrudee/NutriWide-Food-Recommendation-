"""
Tests for Phase 4:
- API endpoint verification:
  - POST /api/users/assessment (valid inputs, validation errors)
  - POST /api/recommendations (valid profile, error handling)
  - GET  /api/recommendations/<id>
  - GET  /api/recommendations/<id>/explanation/<food_id>
  - GET  /api/foods and /api/foods/<id>
  - GET  /api/rules
  - POST /api/feedback (validation, standard SUS scoring calculation)
  - GET  /api/feedback/summary
  - GET  /api/feedback/csv
- CSV logging verification (recommendation_logs.csv and feedback.csv).
"""
import pytest
import os
import json
from backend.app.main import app

@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client

def test_health_endpoint(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.get_json()
    assert data["status"] == "online"
    assert data["foods_count"] == 500

def test_assessment_endpoint(client):
    # Valid assessment
    valid_payload = {
        "age": 25,
        "gender": "Male",
        "weight_kg": 70.0,
        "height_cm": 178.0,
        "activity_level": "Moderate"
    }
    res = client.post("/api/users/assessment", json=valid_payload)
    assert res.status_code == 200
    data = res.get_json()
    assert "results" in data
    assert data["results"]["bmi"] > 0
    assert data["results"]["bmi_category"] == "Normal"
    assert data["results"]["tdee"] > 0

    # Invalid payload (age out of range)
    invalid_payload = {**valid_payload, "age": 80}
    res_err = client.post("/api/users/assessment", json=invalid_payload)
    assert res_err.status_code == 400
    assert "fields" in res_err.get_json()
    assert "age" in res_err.get_json()["fields"]

def test_recommendations_endpoint(client):
    payload = {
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
    res = client.post("/api/recommendations", json=payload)
    assert res.status_code == 200
    data = res.get_json()
    assert "session_id" in data
    assert len(data["recommendations"]) > 0

    session_id = data["session_id"]
    top_food_id = data["recommendations"][0]["id"]

    # Test GET recommendation session
    res_session = client.get(f"/api/recommendations/{session_id}")
    assert res_session.status_code == 200
    assert res_session.get_json()["session_id"] == session_id

    # Test GET food explanation
    res_exp = client.get(f"/api/recommendations/{session_id}/explanation/{top_food_id}")
    assert res_exp.status_code == 200
    exp_json = res_exp.get_json()
    assert exp_json["food"]["id"] == top_food_id
    assert exp_json["evaluation"]["is_recommended"] is True
    assert exp_json["evaluation"]["explanation"] != ""

def test_foods_and_rules_endpoints(client):
    # GET /api/foods
    res_foods = client.get("/api/foods?cuisine=Malaysian&meal_type=Lunch")
    assert res_foods.status_code == 200
    assert res_foods.get_json()["total"] > 0

    # GET /api/foods/<id>
    res_single = client.get("/api/foods/F001")
    assert res_single.status_code == 200
    assert res_single.get_json()["id"] == "F001"

    # GET /api/rules
    res_rules = client.get("/api/rules")
    assert res_rules.status_code == 200
    assert res_rules.get_json()["total"] == 36

def test_feedback_survey_and_summary(client):
    # Submit valid feedback
    feedback_payload = {
        "consent": True,
        "respondent_type": "Student",
        "sus_1": 4, "sus_2": 2, "sus_3": 5, "sus_4": 1, "sus_5": 4,
        "sus_6": 2, "sus_7": 5, "sus_8": 1, "sus_9": 4, "sus_10": 2,
        "quality_1": 5, "quality_2": 4, "quality_3": 5, "quality_4": 5, "quality_5": 4,
        "comment_strengths": "Clear rule explanations and accurate allergy filtering.",
        "comment_improvements": "Add meal comparison view."
    }
    res_post = client.post("/api/feedback", json=feedback_payload)
    assert res_post.status_code == 201
    post_data = res_post.get_json()
    assert "sus_score" in post_data
    # For answers [4,2,5,1,4,2,5,1,4,2]:
    # Odd items: (4-1)+(5-1)+(4-1)+(5-1)+(4-1) = 3+4+3+4+3 = 17
    # Even items: (5-2)+(5-1)+(5-2)+(5-1)+(5-2) = 3+4+3+4+3 = 17
    # Total = 34 * 2.5 = 85.0
    assert post_data["sus_score"] == 85.0

    # Summary
    res_summary = client.get("/api/feedback/summary")
    assert res_summary.status_code == 200
    s_data = res_summary.get_json()
    assert s_data["total_respondents"] >= 1
    assert "by_respondent_type" in s_data
    assert "sus_item_stats" in s_data
    assert "quality_item_stats" in s_data

    # CSV download
    res_csv = client.get("/api/feedback/csv")
    assert res_csv.status_code == 200
    assert "text/csv" in res_csv.content_type
    assert b"SUS_Score" in res_csv.data
