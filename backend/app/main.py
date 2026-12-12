"""
Flask Application Entry Point.
Initializes REST API endpoints:
- POST /api/users/assessment
- POST /api/recommendations
- GET  /api/recommendations/<id>
- GET  /api/recommendations/<id>/explanation
- GET  /api/foods
- GET  /api/foods/<id>
- GET  /api/rules
- POST /api/feedback
- GET  /api/feedback/summary
- GET  /api/feedback/csv (CSV download for administrative analysis)
Consistent JSON errors, HTTP 400 for validation failures, HTTP 404 for missing entities.
"""
import os
from flask import Flask, request, jsonify, send_file, Response
from flask_cors import CORS
from dotenv import load_dotenv

from backend.app.dataset_service import DatasetService
from backend.app.recommendation_service import RecommendationService
from backend.app.feedback_service import FeedbackService
from backend.app.bmi_engine import calculate_bmi, classify_bmi
from backend.app.calorie_engine import calculate_bmr, calculate_daily_energy

load_dotenv()

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATASET_PATH = os.getenv("DATASET_PATH", os.path.join(BASE_DIR, "data", "NutriWise_Dataset.xlsx"))
if not os.path.isabs(DATASET_PATH):
    DATASET_PATH = os.path.join(BASE_DIR, DATASET_PATH)

LOGS_DIR = os.getenv("LOGS_DIR", os.path.join(BASE_DIR, "data", "logs"))
if not os.path.isabs(LOGS_DIR):
    LOGS_DIR = os.path.join(BASE_DIR, LOGS_DIR)

app = Flask(__name__)
CORS(app)

# Initialize Services
dataset_service = DatasetService.get_instance(DATASET_PATH)
rec_service = RecommendationService(dataset_service, LOGS_DIR)
feedback_service = FeedbackService(LOGS_DIR)

# --- Standardized Error Handling ---
@app.errorhandler(400)
def bad_request(error):
    return jsonify({"error": "Bad Request", "message": str(error)}), 400

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Not Found", "message": str(error)}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Internal Server Error", "message": "An unexpected server error occurred."}), 500

# --- Health Check ---
@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "online",
        "foods_count": len(dataset_service.get_foods()),
        "rules_count": len(dataset_service.get_rules()),
        "engine": "NutriWise KBS Expert System"
    })

# --- Assessment Endpoint ---
@app.route("/api/users/assessment", methods=["POST"])
def user_assessment():
    """
    Validates user personal & physical parameters and returns computed
    BMI, BMI category, clinical guidance, BMR, and daily energy requirement.
    """
    data = request.get_json() or {}
    errors = {}

    try:
        age = int(data.get("age"))
        if not (18 <= age <= 75):
            errors["age"] = "Age must be between 18 and 75."
    except (ValueError, TypeError):
        errors["age"] = "Age must be an integer between 18 and 75."

    gender = str(data.get("gender", "")).strip().capitalize()
    if gender not in ["Male", "Female"]:
        errors["gender"] = "Gender must be either 'Male' or 'Female'."

    try:
        weight = float(data.get("weight_kg"))
        if not (30.0 <= weight <= 300.0):
            errors["weight_kg"] = "Weight must be between 30.0 and 300.0 kg."
    except (ValueError, TypeError):
        errors["weight_kg"] = "Weight must be between 30.0 and 300.0 kg."

    try:
        height = float(data.get("height_cm"))
        if not (100.0 <= height <= 230.0):
            errors["height_cm"] = "Height must be between 100.0 and 230.0 cm."
    except (ValueError, TypeError):
        errors["height_cm"] = "Height must be between 100.0 and 230.0 cm."

    act = str(data.get("activity_level", "Sedentary")).strip()
    if act not in ["Sedentary", "Moderate", "Active"]:
        errors["activity_level"] = "Activity level must be Sedentary, Moderate, or Active."

    if errors:
        return jsonify({"error": "Validation Error", "fields": errors}), 400

    bmi = calculate_bmi(weight, height)
    bmi_info = classify_bmi(bmi)
    bmr = calculate_bmr(weight, height, age, gender)
    energy_info = calculate_daily_energy(bmr, act)

    return jsonify({
        "inputs": {
            "age": age,
            "gender": gender,
            "weight_kg": weight,
            "height_cm": height,
            "activity_level": act
        },
        "results": {
            "bmi": round(bmi, 2),
            "bmi_category": bmi_info["category"],
            "bmi_rule_id": bmi_info["rule_id"],
            "bmi_guidance": bmi_info["guidance"],
            "bmr": round(bmr, 1),
            "tdee": round(energy_info["tdee"], 1),
            "activity_rule_id": energy_info["rule_id"],
            "activity_factor": energy_info["factor"],
            "disclaimer": "Caloric and BMI metrics are provisional estimates for academic demonstration."
        }
    })

# --- Recommendations Endpoints ---
@app.route("/api/recommendations", methods=["POST"])
def get_recommendations():
    """
    Runs the inference engine on the full 500-food dataset against the user profile.
    Returns session_id, calculated metrics, activated profile rules, funnel,
    ranked recommendations, and allergy safety audit.
    """
    data = request.get_json() or {}
    validation_errs, cleaned_user = rec_service.validate_user_input(data)

    if validation_errs:
        return jsonify({"error": "Validation Error", "fields": validation_errs}), 400

    result = rec_service.generate_recommendations(cleaned_user)
    return jsonify(result), 200

@app.route("/api/recommendations/<session_id>", methods=["GET"])
def get_recommendation_session(session_id: str):
    session = rec_service.get_session(session_id)
    if not session:
        return jsonify({"error": "Not Found", "message": f"No recommendation session found for id '{session_id}'."}), 404
    return jsonify(session), 200

@app.route("/api/recommendations/<session_id>/explanation/<food_id>", methods=["GET"])
def get_food_explanation(session_id: str, food_id: str):
    session = rec_service.get_session(session_id)
    if not session:
        return jsonify({"error": "Not Found", "message": f"Session '{session_id}' not found."}), 404

    food = dataset_service.get_food_by_id(food_id)
    if not food:
        return jsonify({"error": "Not Found", "message": f"Food '{food_id}' not found in dataset."}), 404

    exp_data = session["food_explanations"].get(food_id)
    if not exp_data:
        return jsonify({"error": "Not Found", "message": f"No evaluation trace for food '{food_id}' in this session."}), 404

    return jsonify({
        "session_id": session_id,
        "food": food,
        "evaluation": exp_data
    }), 200

# --- Foods Endpoints ---
@app.route("/api/foods", methods=["GET"])
def list_foods():
    cuisine = request.args.get("cuisine")
    meal = request.args.get("meal_type")
    diet = request.args.get("dietary_tags")

    foods = dataset_service.get_foods()
    if cuisine:
        foods = [f for f in foods if f["cuisine"].lower() == cuisine.lower()]
    if meal:
        foods = [f for f in foods if f["meal_type"].lower() == meal.lower()]
    if diet:
        foods = [f for f in foods if f["dietary_tags"].lower() == diet.lower()]

    return jsonify({
        "total": len(foods),
        "foods": foods
    })

@app.route("/api/foods/<food_id>", methods=["GET"])
def get_food(food_id: str):
    food = dataset_service.get_food_by_id(food_id)
    if not food:
        return jsonify({"error": "Not Found", "message": f"Food '{food_id}' not found."}), 404
    return jsonify(food)

# --- Rules Endpoint ---
@app.route("/api/rules", methods=["GET"])
def list_rules():
    rules_dict = dataset_service.get_rules()
    return jsonify({
        "total": len(rules_dict),
        "rules": list(rules_dict.values())
    })

# --- Feedback Endpoints ---
@app.route("/api/feedback", methods=["POST"])
def submit_feedback():
    data = request.get_json() or {}
    validation_errs, cleaned = feedback_service.validate_feedback(data)
    if validation_errs:
        return jsonify({"error": "Validation Error", "fields": validation_errs}), 400

    res = feedback_service.submit_feedback(cleaned)
    return jsonify(res), 201

@app.route("/api/feedback/summary", methods=["GET"])
def feedback_summary():
    summary = feedback_service.get_summary()
    return jsonify(summary), 200

@app.route("/api/feedback/csv", methods=["GET"])
def download_feedback_csv():
    csv_path = feedback_service.feedback_file
    if not os.path.exists(csv_path):
        return jsonify({"error": "Not Found", "message": "No feedback log file exists yet."}), 404

    with open(csv_path, "r", encoding="utf-8") as f:
        content = f.read()

    return Response(
        content,
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=nutriwise_feedback_data.csv"}
    )

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
