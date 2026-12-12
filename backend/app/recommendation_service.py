"""
Recommendation Service Module.
Orchestrates request validation, inference engine execution, in-memory caching of sessions,
and thread-safe logging to data/logs/recommendation_logs.csv with Food_ID foreign key.
"""
import os
import csv
import uuid
from datetime import datetime, timezone
from threading import Lock
from typing import Dict, Any, Optional

from backend.app.inference_engine import InferenceEngine
from backend.app.dataset_service import DatasetService

log_lock = Lock()

class RecommendationService:
    def __init__(self, dataset_service: DatasetService, logs_dir: str):
        self.ds = dataset_service
        self.engine = InferenceEngine(dataset_service)
        self.logs_dir = logs_dir
        self.log_file = os.path.join(logs_dir, "recommendation_logs.csv")
        self.sessions: Dict[str, Dict[str, Any]] = {}
        self._init_logs()

    def _init_logs(self):
        os.makedirs(self.logs_dir, exist_ok=True)
        if not os.path.exists(self.log_file):
            with open(self.log_file, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow([
                    "Timestamp", "Session_ID", "Age", "Gender", "Weight_kg", "Height_cm",
                    "BMI", "BMI_Category", "Disease_Type", "Severity", "Activity_Level",
                    "TDEE_kcal", "Dietary_Restrictions", "Allergies", "Preferred_Cuisine",
                    "Meal_Type", "Dietary_Tags", "Recommendations_Count", "Top_Food_IDs",
                    "Top_Food_Names"
                ])

    def validate_user_input(self, data: Dict[str, Any]) -> Tuple_or_None:
        """
        Validates assessment and recommendation input data according to prompt specifications:
        Age: 18 - 75
        Weight: 30 - 300 kg
        Height: 100 - 230 cm
        Gender: Male | Female
        Disease: None | Diabetes | Hypertension | Obesity
        Severity: None | Mild | Moderate | Severe (Must match disease logic)
        Activity: Sedentary | Moderate | Active
        Dietary Tags: Vegetarian | Non-Vegetarian
        Restrictions: None | Low_Sugar | Low_Sodium
        Allergies: None | Dairy | Gluten | Peanut
        Cuisine: Malaysian | Chinese | Indian | Italian | Mexican
        Meal Type: Breakfast | Lunch | Dinner | Snack
        """
        errors = {}

        # Age
        try:
            age = int(data.get("age"))
            if not (18 <= age <= 75):
                errors["age"] = "Age must be an integer between 18 and 75."
        except (ValueError, TypeError):
            errors["age"] = "Age must be an integer between 18 and 75."

        # Weight
        try:
            weight = float(data.get("weight_kg"))
            if not (30.0 <= weight <= 300.0):
                errors["weight_kg"] = "Weight must be between 30.0 and 300.0 kg."
        except (ValueError, TypeError):
            errors["weight_kg"] = "Weight must be a number between 30.0 and 300.0 kg."

        # Height
        try:
            height = float(data.get("height_cm"))
            if not (100.0 <= height <= 230.0):
                errors["height_cm"] = "Height must be between 100.0 and 230.0 cm."
        except (ValueError, TypeError):
            errors["height_cm"] = "Height must be a number between 100.0 and 230.0 cm."

        # Gender
        gender = str(data.get("gender", "")).strip().capitalize()
        if gender not in ["Male", "Female"]:
            errors["gender"] = "Gender must be either 'Male' or 'Female'."

        # Disease & Severity (supports single string, comma-separated string, or list)
        raw_disease = data.get("disease_type", "None")
        if isinstance(raw_disease, list):
            disease_list = [str(d).strip() for d in raw_disease if str(d).strip()]
        else:
            disease_list = [d.strip() for d in str(raw_disease).split(",") if d.strip()]

        if not disease_list:
            disease_list = ["None"]
        # Deduplicate while preserving order
        disease_list = list(dict.fromkeys(disease_list))
        if len(disease_list) > 1 and "None" in disease_list:
            disease_list = [d for d in disease_list if d != "None"]

        valid_diseases = ["None", "Diabetes", "Hypertension", "Obesity"]
        invalid_diseases = [d for d in disease_list if d not in valid_diseases]
        if invalid_diseases:
            errors["disease_type"] = "Disease type must be None, Diabetes, Hypertension, or Obesity."

        disease = ", ".join(disease_list)

        severity = str(data.get("severity", "")).strip()
        if severity not in ["None", "Mild", "Moderate", "Severe"]:
            errors["severity"] = "Severity must be None, Mild, Moderate, or Severe."

        if disease_list == ["None"] and severity != "None":
            errors["severity"] = "Severity must be 'None' when Disease type is 'None'."
        elif disease_list != ["None"] and severity == "None":
            errors["severity"] = f"Severity must be Mild, Moderate, or Severe for condition '{disease}'."

        # Activity level
        act = str(data.get("activity_level", "")).strip()
        if act not in ["Sedentary", "Moderate", "Active"]:
            errors["activity_level"] = "Activity level must be Sedentary, Moderate, or Active."

        # Dietary preference
        diet = str(data.get("dietary_tags", "")).strip()
        if diet not in ["Vegetarian", "Non-Vegetarian"]:
            errors["dietary_tags"] = "Dietary preference must be Vegetarian or Non-Vegetarian."

        # Restrictions (supports single string, comma-separated string, or list)
        raw_res = data.get("dietary_restrictions", "None")
        if isinstance(raw_res, list):
            res_list = [str(r).strip() for r in raw_res if str(r).strip()]
        else:
            res_list = [r.strip() for r in str(raw_res).split(",") if r.strip()]

        if not res_list:
            res_list = ["None"]
        res_list = list(dict.fromkeys(res_list))
        if len(res_list) > 1 and "None" in res_list:
            res_list = [r for r in res_list if r != "None"]

        valid_restrictions = ["None", "Low_Sugar", "Low_Sodium", "High_Sugar", "High_Sodium"]
        invalid_res = [r for r in res_list if r not in valid_restrictions]
        if invalid_res:
            errors["dietary_restrictions"] = "Dietary restriction must be None, Low_Sugar, Low_Sodium, High_Sugar, or High_Sodium."

        res = ", ".join(res_list)

        # Allergies (supports single string, comma-separated string, or list)
        raw_alg = data.get("allergies", "None")
        if isinstance(raw_alg, list):
            alg_list = [str(a).strip() for a in raw_alg if str(a).strip()]
        else:
            alg_list = [a.strip() for a in str(raw_alg).split(",") if a.strip()]

        if not alg_list:
            alg_list = ["None"]
        alg_list = list(dict.fromkeys(alg_list))
        if len(alg_list) > 1 and "None" in alg_list:
            alg_list = [a for a in alg_list if a != "None"]

        valid_allergies = ["None", "Dairy", "Gluten", "Peanut"]
        if any(a not in valid_allergies for a in alg_list):
            errors["allergies"] = "Allergies must be None, Dairy, Gluten, or Peanut."

        alg = ", ".join(alg_list)

        # Preferred cuisine
        cui = str(data.get("preferred_cuisine", "")).strip()
        if cui not in ["Malaysian", "Chinese", "Indian", "Italian", "Mexican"]:
            errors["preferred_cuisine"] = "Preferred cuisine must be Malaysian, Chinese, Indian, Italian, or Mexican."

        # Meal type
        meal = str(data.get("meal_type_filter", "")).strip()
        if meal not in ["Breakfast", "Lunch", "Dinner", "Snack"]:
            errors["meal_type_filter"] = "Meal type must be Breakfast, Lunch, Dinner, or Snack."

        if errors:
            return errors, None

        cleaned_user = {
            "age": age,
            "gender": gender,
            "weight_kg": weight,
            "height_cm": height,
            "disease_type": disease,
            "disease_types": disease_list,
            "severity": severity,
            "activity_level": act,
            "dietary_restrictions": res,
            "dietary_restrictions_list": res_list,
            "allergies": alg,
            "allergies_list": alg_list,
            "preferred_cuisine": cui,
            "meal_type_filter": meal,
            "dietary_tags": diet
        }
        return None, cleaned_user

    def generate_recommendations(self, user: Dict[str, Any]) -> Dict[str, Any]:
        """Runs the inference engine, caches the session, and writes an audit log."""
        result = self.engine.run(user)
        session_id = str(uuid.uuid4())
        result["session_id"] = session_id
        
        # Cache for lookup by id
        self.sessions[session_id] = result

        # Log recommendation entry
        self._log_recommendation(session_id, user, result)

        return result

    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        return self.sessions.get(session_id)

    def _log_recommendation(self, session_id: str, user: Dict[str, Any], result: Dict[str, Any]):
        recs = result["recommendations"]
        top_ids = "|".join([r["id"] for r in recs[:10]])
        top_names = "|".join([r["name"] for r in recs[:10]])

        row = [
            datetime.now(timezone.utc).isoformat(),
            session_id,
            user["age"],
            user["gender"],
            user["weight_kg"],
            user["height_cm"],
            round(result["calculated"]["bmi"], 2),
            result["calculated"]["bmi_category"],
            user["disease_type"],
            user["severity"],
            user["activity_level"],
            round(result["calculated"]["tdee"], 1),
            user["dietary_restrictions"],
            user["allergies"],
            user["preferred_cuisine"],
            user["meal_type_filter"],
            user["dietary_tags"],
            len(recs),
            top_ids,
            top_names
        ]

        with log_lock:
            with open(self.log_file, "a", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(row)
