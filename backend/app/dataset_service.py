"""
Dataset Service.
Loads the Excel workbook once at startup into memory using keep_default_na=False so that
the literal string 'None' is preserved as a string and never converted to NaN.
Generates Food_ID F001 to F500 by row order.
Provides access to Food_Master, User_Profiles, Expert_Rules, and Parameters.
"""
import os
import pandas as pd
from typing import List, Dict, Any, Optional

class DatasetService:
    _instance: Optional["DatasetService"] = None

    def __init__(self, excel_path: str):
        if not os.path.exists(excel_path):
            raise FileNotFoundError(f"Workbook not found at {excel_path}")
        
        self.excel_path = excel_path
        self._load_data()

    def _load_data(self):
        print(f"Loading NutriWise dataset from {self.excel_path} (keep_default_na=False)...")
        
        # 1. Food_Master
        df_food = pd.read_excel(self.excel_path, sheet_name="Food_Master", keep_default_na=False)
        self.foods: List[Dict[str, Any]] = []
        for idx, row in df_food.iterrows():
            food_id = f"F{str(idx + 1).zfill(3)}"
            all_str = str(row.get("Allergen_Tags", "None")).strip()
            tags = [] if all_str in ["", "None"] else [t.strip() for t in all_str.split("|")]
            
            food_item = {
                "id": food_id,
                "name": str(row.get("Food_Item", "")).strip(),
                "category": str(row.get("Category", "")).strip(),
                "calories": float(row.get("Calories (kcal)", 0.0)),
                "protein": float(row.get("Protein (g)", 0.0)),
                "carbs": float(row.get("Carbohydrates (g)", 0.0)),
                "fat": float(row.get("Fat (g)", 0.0)),
                "fiber": float(row.get("Fiber (g)", 0.0)),
                "sugars": float(row.get("Sugars (g)", 0.0)),
                "sodium": float(row.get("Sodium (mg)", 0.0)),
                "cholesterol": float(row.get("Cholesterol (mg)", 0.0)),
                "meal_type": str(row.get("Meal_Type", "")).strip(),
                "water_intake": float(row.get("Water_Intake (ml)", 0.0)),
                "ingredients": [i.strip() for i in str(row.get("Ingredient_Text", "")).split("|") if i.strip()],
                "ingredient_text": str(row.get("Ingredient_Text", "")).strip(),
                "allergen_tags_raw": all_str,
                "allergen_tags": tags,
                "cuisine": str(row.get("Cuisine", "")).strip(),
                "dietary_tags": str(row.get("Dietary_Tags", "")).strip()
            }
            self.foods.append(food_item)

        # 2. Expert_Rules
        df_rules = pd.read_excel(self.excel_path, sheet_name="Expert_Rules", keep_default_na=False)
        self.rules: Dict[str, Dict[str, Any]] = {}
        for _, row in df_rules.iterrows():
            r_id = str(row.get("Rule_ID", "")).strip()
            is_act = row.get("Is_Active", True)
            if isinstance(is_act, str):
                is_act = is_act.lower() in ["true", "1", "yes"]
            else:
                is_act = bool(is_act)

            self.rules[r_id] = {
                "rule_id": r_id,
                "category": str(row.get("Rule_Category", "")).strip(),
                "name": str(row.get("Rule_Name", "")).strip(),
                "if_condition": str(row.get("IF_Condition", "")).strip(),
                "then_action": str(row.get("THEN_Action", "")).strip(),
                "priority": int(row.get("Priority", 1)),
                "rule_type": str(row.get("Rule_Type", "")).strip(),
                "is_active": is_act
            }

        # 3. Parameters
        df_params = pd.read_excel(self.excel_path, sheet_name="Parameters", keep_default_na=False)
        self.parameters: Dict[str, Any] = {}
        for _, row in df_params.iterrows():
            p_name = str(row.get("Parameter_Name", "")).strip()
            p_val = row.get("Parameter_Value")
            self.parameters[p_name] = p_val

        # 4. User_Profiles (for testing and demo samples)
        df_users = pd.read_excel(self.excel_path, sheet_name="User_Profiles", keep_default_na=False)
        self.user_profiles: List[Dict[str, Any]] = []
        for idx, row in df_users.iterrows():
            # Never read Excel formulas for BMI or Daily_Caloric_Intake; store raw inputs
            self.user_profiles.append({
                "patient_id": str(row.get("Patient_ID", f"P{str(idx+1).zfill(3)}")),
                "age": int(row.get("Age", 0)),
                "gender": str(row.get("Gender", "")).strip(),
                "weight_kg": float(row.get("Weight_kg", 0.0)),
                "height_cm": float(row.get("Height_cm", 0.0)),
                "disease_type": str(row.get("Disease_Type", "None")).strip(),
                "severity": str(row.get("Severity", "None")).strip(),
                "activity_level": str(row.get("Physical_Activity_Level", "Sedentary")).strip(),
                "dietary_restrictions": str(row.get("Dietary_Restrictions", "None")).strip(),
                "allergies": str(row.get("Allergies", "None")).strip(),
                "preferred_cuisine": str(row.get("Preferred_Cuisine", "Malaysian")).strip(),
                "meal_type_filter": str(row.get("Meal_Type_Filter", "Lunch")).strip(),
                "dietary_tags": str(row.get("Dietary_Tags", "Non-Vegetarian")).strip()
            })

        print(f"Dataset loaded: {len(self.foods)} foods, {len(self.rules)} rules, {len(self.parameters)} parameters, {len(self.user_profiles)} user profiles.")

    def get_foods(self) -> List[Dict[str, Any]]:
        return self.foods

    def get_food_by_id(self, food_id: str) -> Optional[Dict[str, Any]]:
        for f in self.foods:
            if f["id"] == food_id:
                return f
        return None

    def get_rules(self) -> Dict[str, Dict[str, Any]]:
        return self.rules

    def is_rule_active(self, rule_id: str) -> bool:
        r = self.rules.get(rule_id)
        return r["is_active"] if r else False

    def set_rule_active(self, rule_id: str, active: bool):
        if rule_id in self.rules:
            self.rules[rule_id]["is_active"] = active

    def get_parameter(self, name: str, default: Any = None) -> Any:
        return self.parameters.get(name, default)

    @classmethod
    def get_instance(cls, excel_path: Optional[str] = None) -> "DatasetService":
        if cls._instance is None:
            if excel_path is None:
                base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
                excel_path = os.path.join(base_dir, "data", "NutriWise_Dataset.xlsx")
            cls._instance = cls(excel_path)
        return cls._instance
