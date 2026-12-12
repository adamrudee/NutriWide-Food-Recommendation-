"""
Script to create the working copy NutriWise_Dataset.xlsx from NutriWise_Dataset_Corrected.xlsx
and add the two required sheets: Expert_Rules and Parameters.
"""
import os
import shutil
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SOURCE_XLSX = os.path.join(BASE_DIR, "NutriWise_Dataset_Corrected.xlsx")
DATA_DIR = os.path.join(BASE_DIR, "data")
TARGET_XLSX = os.path.join(DATA_DIR, "NutriWise_Dataset.xlsx")

def build_sheets():
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(os.path.join(DATA_DIR, "logs"), exist_ok=True)

    # 1. Copy original to working copy if target doesn't exist or refresh
    print(f"Copying {SOURCE_XLSX} -> {TARGET_XLSX}...")
    shutil.copyfile(SOURCE_XLSX, TARGET_XLSX)

    wb = openpyxl.load_workbook(TARGET_XLSX)

    # Remove existing Expert_Rules or Parameters if present
    for s in ["Expert_Rules", "Parameters"]:
        if s in wb.sheetnames:
            del wb[s]

    # 2. Add Expert_Rules sheet
    ws_rules = wb.create_sheet(title="Expert_Rules")
    rule_headers = [
        "Rule_ID", "Rule_Category", "Rule_Name", "IF_Condition", 
        "THEN_Action", "Priority", "Rule_Type", "Is_Active"
    ]
    ws_rules.append(rule_headers)

    rules_data = [
        # BMI Classification (R01 - R06)
        ("R01", "BMI Classification", "Underweight Screening", "BMI < 18.5", "Classify as Underweight. Provide balanced-diet guidance.", 1, "classification", True),
        ("R02", "BMI Classification", "Normal Weight Screening", "BMI >= 18.5 AND BMI < 23.0", "Classify as Normal. Maintain healthy eating and physical activity.", 1, "classification", True),
        ("R03", "BMI Classification", "Overweight Screening", "BMI >= 23.0 AND BMI < 27.5", "Classify as Pre-obese / Overweight. Recommend healthy portions and physical activity.", 1, "classification", True),
        ("R04", "BMI Classification", "Obese Class I Screening", "BMI >= 27.5 AND BMI < 32.5", "Classify as Obese Class I. Prioritise individualised healthy eating and weight management.", 1, "classification", True),
        ("R05", "BMI Classification", "Obese Class II Screening", "BMI >= 32.5 AND BMI < 37.5", "Classify as Obese Class II. Recommend professional support.", 1, "classification", True),
        ("R06", "BMI Classification", "Obese Class III Screening", "BMI >= 37.5", "Classify as Obese Class III. Recommend professional healthcare and nutrition assessment.", 1, "classification", True),

        # Health Conditions (R07 - R11)
        ("R07", "Health Condition", "Diabetes Dietary Guidance", "Disease_Type = 'Diabetes'", "Prioritise appropriate carbohydrate portions, fibre-rich carbohydrate sources and limited added sugar (total carbohydrates, not sugar alone).", 2, "guidance", True),
        ("R08", "Health Condition", "Hypertension Dietary Guidance", "Disease_Type = 'Hypertension'", "Prioritise lower-sodium foods; limit salt, salty sauces and high-sodium processed foods.", 2, "guidance", True),
        ("R09", "Health Condition", "Obesity Dietary Guidance", "Disease_Type = 'Obesity'", "Prioritise balanced meals with vegetables, fruit, whole grains and fibre-rich foods; consider portion size and energy.", 2, "guidance", True),
        ("R10", "Health Condition", "General Healthy Dietary Guidance", "Disease_Type = 'None'", "Recommend balanced eating with a variety of food groups.", 2, "guidance", True),
        ("R11", "Health Condition", "Severe Condition Safety Advisory", "Severity = 'Severe'", "Severity = Severe -> consult a qualified healthcare professional or dietitian before personalised dietary changes.", 1, "warning", True),

        # Calorie Estimation (R12 - R14)
        ("R12", "Calorie Estimation", "Sedentary Activity Factor", "Physical_Activity_Level = 'Sedentary'", "Apply activity factor 1.2 to BMR for provisional daily energy requirement estimate.", 1, "calculation", True),
        ("R13", "Calorie Estimation", "Moderate Activity Factor", "Physical_Activity_Level = 'Moderate'", "Apply activity factor 1.55 to BMR for provisional daily energy requirement estimate.", 1, "calculation", True),
        ("R14", "Calorie Estimation", "Active Activity Factor", "Physical_Activity_Level = 'Active'", "Apply activity factor 1.725 to BMR for provisional daily energy requirement estimate.", 1, "calculation", True),

        # Dietary Restrictions (R15 - R19)
        ("R15", "Dietary Restriction", "Low Sugar Hard Exclusion", "Dietary_Restrictions = 'Low_Sugar' AND Food Sugars > 10 g", "Reject food (hard-exclude policy).", 1, "hard_filter", True),
        ("R16", "Dietary Restriction", "Low Sodium Hard Exclusion", "Dietary_Restrictions = 'Low_Sodium' AND Food Sodium > 600 mg", "Reject food (hard-exclude policy).", 1, "hard_filter", True),
        ("R17", "Dietary Restriction", "No Restriction Screening", "Dietary_Restrictions = 'None'", "No extra low-sugar or low-sodium filtering applied.", 1, "soft", True),
        ("R18", "Dietary Restriction", "Low Sugar Compliance", "Dietary_Restrictions = 'Low_Sugar' AND Food Sugars <= 10 g", "Retain food (within 10 g sugar limit per serving).", 1, "soft", True),
        ("R19", "Dietary Restriction", "Low Sodium Compliance", "Dietary_Restrictions = 'Low_Sodium' AND Food Sodium <= 600 mg", "Retain food (within 600 mg sodium limit per serving).", 1, "soft", True),

        # Allergy Safety (R20 - R24)
        ("R20", "Allergy Safety", "Peanut Allergy Screening", "Allergies = 'Peanut' AND Food Allergen_Tags contains 'Peanut'", "Reject food (mandatory hard filter - never bypassed).", 1, "hard_filter", True),
        ("R21", "Allergy Safety", "Dairy Allergy Screening", "Allergies = 'Dairy' AND Food Allergen_Tags contains 'Dairy'", "Reject food (mandatory hard filter - never bypassed).", 1, "hard_filter", True),
        ("R22", "Allergy Safety", "Gluten Allergy Screening", "Allergies = 'Gluten' AND Food Allergen_Tags contains 'Gluten'", "Reject food (mandatory hard filter - never bypassed).", 1, "hard_filter", True),
        ("R23", "Allergy Safety", "No Allergy Screening", "Allergies = 'None'", "No allergy exclusion applied.", 1, "soft", True),
        ("R24", "Allergy Safety", "Multi-Allergen Tag Matching", "Food has multiple allergen tags AND at least one matches user allergy", "Reject food (mandatory hard filter).", 1, "hard_filter", True),

        # Cuisine Matching (R25 - R29)
        ("R25", "Cuisine Matching", "Malaysian Cuisine Match", "Preferred_Cuisine = 'Malaysian' AND Food Cuisine = 'Malaysian'", "Retain food; reject foods of different cuisine.", 1, "hard_filter", True),
        ("R26", "Cuisine Matching", "Chinese Cuisine Match", "Preferred_Cuisine = 'Chinese' AND Food Cuisine = 'Chinese'", "Retain food; reject foods of different cuisine.", 1, "hard_filter", True),
        ("R27", "Cuisine Matching", "Indian Cuisine Match", "Preferred_Cuisine = 'Indian' AND Food Cuisine = 'Indian'", "Retain food; reject foods of different cuisine.", 1, "hard_filter", True),
        ("R28", "Cuisine Matching", "Italian Cuisine Match", "Preferred_Cuisine = 'Italian' AND Food Cuisine = 'Italian'", "Retain food; reject foods of different cuisine.", 1, "hard_filter", True),
        ("R29", "Cuisine Matching", "Mexican Cuisine Match", "Preferred_Cuisine = 'Mexican' AND Food Cuisine = 'Mexican'", "Retain food; reject foods of different cuisine.", 1, "hard_filter", True),

        # Meal Matching (R30)
        ("R30", "Meal Matching", "Meal Type Match", "Selected Meal_Type = Food Meal_Type", "Retain food if meal types match; reject otherwise.", 1, "hard_filter", True),

        # Calorie Allocation (R31)
        ("R31", "Calorie Allocation", "Per-Meal Calorie Cap", "Food Calories > 35% of estimated daily requirement", "Reject food (hard-exclude policy; prevents single-meal caloric excess).", 1, "hard_filter", True),

        # Prioritisation & Ranking (R32 - R33)
        ("R32", "Prioritisation", "Obesity Fibre-First Ranking", "Disease_Type = 'Obesity' AND multiple foods pass all filters", "Rank by higher fibre first, then lower calories.", 2, "ranking", True),
        ("R33", "Prioritisation", "Condition-Specific Ranking", "Multiple foods pass all required filters", "Rank by disease-tailored nutritional balance (Diabetes: fibre/sugars/carbs; Hypertension: sodium/fibre; None: fibre/sodium).", 2, "ranking", True),

        # Recommendation & Safety Fallback (R34 - R35)
        ("R34", "Recommendation", "Recommended Meal Presentation", "Food passes allergy, restriction, cuisine, meal-type and calorie screening", "Display as recommended food with nutrition details and explanation.", 3, "recommendation", True),
        ("R35", "Recommendation", "No Suitable Food Fallback", "No food passes all required filters", "Display no-suitable-food message and suggest adjusting meal type or cuisine; allergy restrictions never bypassed.", 3, "recommendation", True),

        # Dataset Constraint (DS) - not R36
        ("DS", "Dataset Constraint", "Dietary Tags Compatibility", "User Dietary_Tags = Food Dietary_Tags", "Retain food if vegetarian/non-vegetarian tags match; reject otherwise.", 1, "hard_filter", True)
    ]

    for r in rules_data:
        ws_rules.append(r)

    # 3. Add Parameters sheet
    ws_params = wb.create_sheet(title="Parameters")
    param_headers = ["Parameter_Name", "Parameter_Value", "Unit", "Description", "Status"]
    ws_params.append(param_headers)

    params_data = [
        ("sugar_limit", 10.0, "g", "Maximum allowed sugars per serving under Low_Sugar restriction", "Configured"),
        ("sodium_limit", 600.0, "mg", "Maximum allowed sodium per serving under Low_Sodium restriction", "Configured"),
        ("calorie_share_limit", 0.35, "ratio", "Maximum proportion of estimated daily energy intake for a single meal (35%)", "Configured"),
        ("activity_factor_sedentary", 1.2, "multiplier", "BMR multiplier for Sedentary activity level (provisional estimate, not official MOH value)", "Provisional"),
        ("activity_factor_moderate", 1.55, "multiplier", "BMR multiplier for Moderate activity level (provisional estimate, not official MOH value)", "Provisional"),
        ("activity_factor_active", 1.725, "multiplier", "BMR multiplier for Active activity level (provisional estimate, not official MOH value)", "Provisional"),
        ("bmi_underweight_max", 18.5, "kg/m^2", "Upper boundary for Underweight classification (< 18.5)", "Clinical guideline"),
        ("bmi_normal_max", 23.0, "kg/m^2", "Upper boundary for Normal weight Asian classification (< 23.0)", "Clinical guideline"),
        ("bmi_overweight_max", 27.5, "kg/m^2", "Upper boundary for Pre-obese / Overweight Asian classification (< 27.5)", "Clinical guideline"),
        ("bmi_obese1_max", 32.5, "kg/m^2", "Upper boundary for Obese Class I classification (< 32.5)", "Clinical guideline"),
        ("bmi_obese2_max", 37.5, "kg/m^2", "Upper boundary for Obese Class II classification (< 37.5)", "Clinical guideline"),
        ("age_min", 18, "years", "Minimum validated age for adult assessment", "Validation range"),
        ("age_max", 75, "years", "Maximum validated age for adult assessment", "Validation range"),
        ("weight_min", 30.0, "kg", "Minimum validated weight", "Validation range"),
        ("weight_max", 300.0, "kg", "Maximum validated weight", "Validation range"),
        ("height_min", 100.0, "cm", "Minimum validated height", "Validation range"),
        ("height_max", 230.0, "cm", "Maximum validated height", "Validation range")
    ]

    for p in params_data:
        ws_params.append(p)

    # Style header row for both sheets
    header_fill = PatternFill(start_color="E2F2E8", end_color="E2F2E8", fill_type="solid")
    header_font = Font(name="Segoe UI", size=10, bold=True, color="17301F")

    for ws in [ws_rules, ws_params]:
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center")

    wb.save(TARGET_XLSX)
    print(f"Successfully saved {TARGET_XLSX} with sheets: {wb.sheetnames}")

if __name__ == "__main__":
    build_sheets()
