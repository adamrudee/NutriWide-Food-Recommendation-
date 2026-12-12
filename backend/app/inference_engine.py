"""
Inference Engine Module.
Executes the genuine rule-based screening pipeline:
1. Validates inputs
2. Calculates BMI & category (R01-R06)
3. Calculates BMR & Daily Energy (R12-R14)
4. Evaluates health condition rules (R07-R11)
5. For each food:
   - Dietary_Tags (DS)
   - Cuisine (R25-R29)
   - Meal type (R30)
   - Allergy (R20-R24)
   - Restriction (R15-R19)
   - Calorie cap (R31)
6. Compiles Filtering Funnel
7. Compiles Allergy Safety Audit
8. Executes Ranking (R32-R33)
9. Generates Explanations (R34-R35)
"""
from typing import Dict, Any, List, Tuple
from backend.app.bmi_engine import calculate_bmi, classify_bmi
from backend.app.calorie_engine import calculate_bmr, calculate_daily_energy
from backend.app.rule_base import DISEASE_GUIDANCE, CUISINE_RULES, ALLERGY_RULES
from backend.app.ranking_engine import rank_foods
from backend.app.explanation_engine import generate_recommendation_sentence, generate_rejection_sentence, format_num
from backend.app.dataset_service import DatasetService

PASSED = "PASSED"
REJECTED = "REJECTED"
NOT_APPLICABLE = "NA"

class InferenceEngine:
    def __init__(self, dataset_service: DatasetService):
        self.ds = dataset_service

    def evaluate_food(self, food: Dict[str, Any], user: Dict[str, Any], tdee: float) -> List[Dict[str, Any]]:
        """
        Evaluates a single food item against all screening rules in strict order.
        Produces full rule trace with rule_id, category, if_condition, actual_user_value,
        actual_food_value, result, then_action, stage.
        """
        trace = []

        def add_trace(rule_id: str, category: str, if_cond: str, act_user: str, act_food: str, res: str, then_act: str, stage: str):
            trace.append({
                "rule_id": rule_id,
                "category": category,
                "if_condition": if_cond,
                "actual_user_value": act_user,
                "actual_food_value": act_food,
                "result": res,
                "then_action": then_act,
                "stage": stage
            })

        # 1. Dietary_Tags (DS)
        if self.ds.is_rule_active("DS"):
            diet_ok = (user["dietary_tags"] == food["dietary_tags"])
            add_trace(
                "DS",
                "Dataset Constraint",
                "User Dietary_Tags = Food Dietary_Tags",
                f"User: {user['dietary_tags']}",
                f"Food: {food['dietary_tags']}",
                PASSED if diet_ok else REJECTED,
                "Retain food." if diet_ok else "Reject food (dietary tag mismatch).",
                "DS"
            )

        # 2. Cuisine Matching (R25 - R29)
        user_cui = user["preferred_cuisine"]
        cui_rule_id = CUISINE_RULES.get(user_cui, "R25")
        if self.ds.is_rule_active(cui_rule_id):
            cui_ok = (user_cui == food["cuisine"])
            add_trace(
                cui_rule_id,
                "Cuisine Matching",
                f"Preferred_Cuisine = '{user_cui}' AND Food Cuisine = '{user_cui}'",
                f"User: {user_cui}",
                f"Food: {food['cuisine']}",
                PASSED if cui_ok else REJECTED,
                "Retain food." if cui_ok else f"Reject food (different cuisine '{food['cuisine']}').",
                "cui"
            )

        # 3. Meal-type Matching (R30)
        if self.ds.is_rule_active("R30"):
            user_meal = user["meal_type_filter"]
            meal_ok = (user_meal == food["meal_type"])
            add_trace(
                "R30",
                "Meal Matching",
                "Selected Meal_Type = Food Meal_Type",
                f"User: {user_meal}",
                f"Food: {food['meal_type']}",
                PASSED if meal_ok else REJECTED,
                "Retain food." if meal_ok else f"Reject food (different meal type '{food['meal_type']}').",
                "meal"
            )

        # 4. Food Allergies (R20 - R24) - supports single or multiple allergies
        raw_alg = user.get("allergies_list") or user.get("allergies", "None")
        if isinstance(raw_alg, list):
            alg_list = [str(a).strip() for a in raw_alg if str(a).strip()]
        else:
            alg_list = [a.strip() for a in str(raw_alg).split(",") if a.strip()]
        if not alg_list:
            alg_list = ["None"]

        if alg_list == ["None"]:
            if self.ds.is_rule_active("R23"):
                add_trace(
                    "R23",
                    "Allergy Safety",
                    "User Allergies = 'None'",
                    "User: None",
                    f"Food Allergen_Tags: {food['allergen_tags_raw']}",
                    NOT_APPLICABLE,
                    "No allergy exclusion applied.",
                    "alg"
                )
        else:
            any_matched = False
            for user_alg in alg_list:
                alg_rule_id = ALLERGY_RULES.get(user_alg, "R20")
                has_allergen = user_alg in food["allergen_tags"]
                if has_allergen:
                    any_matched = True
                if self.ds.is_rule_active(alg_rule_id):
                    add_trace(
                        alg_rule_id,
                        "Allergy Safety",
                        f"User Allergies = '{user_alg}' AND Food contains '{user_alg}'",
                        f"User: {user_alg}",
                        f"Food Allergen_Tags: {food['allergen_tags_raw']}",
                        REJECTED if has_allergen else PASSED,
                        "Reject food (mandatory hard filter - never bypassed)." if has_allergen else f"Food passes the {user_alg.lower()}-allergy screening.",
                        "alg"
                    )
            # R24: multi-tag matching
            if len(food["allergen_tags"]) > 1 and self.ds.is_rule_active("R24"):
                add_trace(
                    "R24",
                    "Allergy Safety",
                    "Food has multiple allergen tags AND at least one matches user allergy",
                    f"User: {', '.join(alg_list)}",
                    f"Tags: {', '.join(food['allergen_tags'])}",
                    REJECTED if any_matched else NOT_APPLICABLE,
                    "Reject food." if any_matched else "No tag matches user allergy, rule not triggered.",
                    "alg"
                )

        # 5. Dietary Restrictions (R15 - R19)
        raw_res = user.get("dietary_restrictions_list") or user.get("dietary_restrictions", "None")
        if isinstance(raw_res, list):
            res_list = [str(r).strip() for r in raw_res if str(r).strip()]
        else:
            res_list = [r.strip() for r in str(raw_res).split(",") if r.strip()]
        if not res_list:
            res_list = ["None"]

        sug_lim = float(self.ds.get_parameter("sugar_limit", 10.0))
        sod_lim = float(self.ds.get_parameter("sodium_limit", 600.0))

        if res_list == ["None"]:
            if self.ds.is_rule_active("R17"):
                add_trace(
                    "R17",
                    "Dietary Restriction",
                    "Dietary_Restrictions = 'None'",
                    "User: None",
                    f"Sugars: {food['sugars']}g, Sodium: {food['sodium']}mg",
                    NOT_APPLICABLE,
                    "No extra low-sugar or low-sodium filtering applied.",
                    "res"
                )
        else:
            sugar_tags = [r for r in res_list if r in ("Low_Sugar", "High_Sugar")]
            if sugar_tags:
                sugar_ok = food["sugars"] <= sug_lim
                r_id = "R18" if sugar_ok else "R15"
                tag_label = ", ".join(sugar_tags)
                if self.ds.is_rule_active(r_id):
                    add_trace(
                        r_id,
                        "Dietary Restriction",
                        f"{tag_label} AND Food Sugars {'<=' if sugar_ok else '>'} {sug_lim} g",
                        f"User: {tag_label}",
                        f"Food Sugars: {food['sugars']} g",
                        PASSED if sugar_ok else REJECTED,
                        f"Retain food (within {sug_lim} g limit per serving)." if sugar_ok else f"Reject food (hard-exclude policy; exceeds {sug_lim} g).",
                        "res"
                    )

            sodium_tags = [r for r in res_list if r in ("Low_Sodium", "High_Sodium")]
            if sodium_tags:
                sodium_ok = food["sodium"] <= sod_lim
                r_id = "R19" if sodium_ok else "R16"
                tag_label = ", ".join(sodium_tags)
                if self.ds.is_rule_active(r_id):
                    add_trace(
                        r_id,
                        "Dietary Restriction",
                        f"{tag_label} AND Food Sodium {'<=' if sodium_ok else '>'} {sod_lim} mg",
                        f"User: {tag_label}",
                        f"Food Sodium: {food['sodium']} mg",
                        PASSED if sodium_ok else REJECTED,
                        f"Retain food (within {sod_lim} mg limit per serving)." if sodium_ok else f"Reject food (hard-exclude policy; exceeds {sod_lim} mg).",
                        "res"
                    )

        # 6. Calorie Allocation (R31)
        cal_share = float(self.ds.get_parameter("calorie_share_limit", 0.35))
        cal_limit = cal_share * tdee
        if self.ds.is_rule_active("R31"):
            cal_exceeded = food["calories"] > cal_limit
            cal_pct = (food["calories"] / tdee * 100.0) if tdee > 0 else 0
            add_trace(
                "R31",
                "Calorie Allocation",
                f"Food Calories > 35% of estimated daily requirement ({format_num(cal_limit, 0)} kcal)",
                f"User TDEE: {format_num(tdee, 0)} kcal, 35% cap: {format_num(cal_limit, 0)} kcal",
                f"Food Calories: {food['calories']} kcal ({format_num(cal_pct)}%)",
                REJECTED if cal_exceeded else PASSED,
                f"Reject food (hard-exclude policy; exceeds {format_num(cal_limit, 0)} kcal limit)." if cal_exceeded else "Calories within the per-meal allocation.",
                "cal"
            )

        return trace

    def run(self, user: Dict[str, Any]) -> Dict[str, Any]:
        """
        Runs the full inference pipeline for a given user profile.
        """
        # A. Profile Calculations
        bmi = calculate_bmi(user["weight_kg"], user["height_cm"])
        bmi_info = classify_bmi(bmi)
        bmr = calculate_bmr(user["weight_kg"], user["height_cm"], user["age"], user["gender"])
        energy_info = calculate_daily_energy(bmr, user["activity_level"])
        tdee = energy_info["tdee"]

        # Activated Profile Rules
        profile_rules = [
            {
                "rule_id": bmi_info["rule_id"],
                "category": "BMI Classification",
                "text": f"BMI {format_num(bmi)} -> {bmi_info['category']}. {bmi_info['guidance']}"
            }
        ]

        # Disease Rule (R07 - R10) - supports single or multiple conditions
        raw_dis = user.get("disease_types") or user.get("disease_type", "None")
        if isinstance(raw_dis, list):
            disease_list = [str(d).strip() for d in raw_dis if str(d).strip()]
        else:
            disease_list = [d.strip() for d in str(raw_dis).split(",") if d.strip()]
        if not disease_list:
            disease_list = ["None"]
        dis_display = ", ".join(disease_list)

        for d_item in disease_list:
            dis_meta = DISEASE_GUIDANCE.get(d_item, DISEASE_GUIDANCE["None"])
            if self.ds.is_rule_active(dis_meta["rule_id"]):
                profile_rules.append({
                    "rule_id": dis_meta["rule_id"],
                    "category": "Health Condition",
                    "text": f"Disease_Type = '{d_item}'. {dis_meta['guidance']}"
                })

        # Severe Warning Rule (R11)
        is_severe = user.get("severity") == "Severe"
        if is_severe and self.ds.is_rule_active("R11"):
            profile_rules.append({
                "rule_id": "R11",
                "category": "Health Condition",
                "text": "Severity = Severe -> consult a qualified healthcare professional or dietitian before personalised dietary changes."
            })

        # Activity factor Rule (R12 - R14)
        if self.ds.is_rule_active(energy_info["rule_id"]):
            profile_rules.append({
                "rule_id": energy_info["rule_id"],
                "category": "Calorie Estimation",
                "text": f"Activity = '{user['activity_level']}' -> factor {energy_info['factor']} (provisional, configurable). Estimated {format_num(tdee, 0)} kcal/day."
            })

        # B. Screening Pipeline
        all_foods = self.ds.get_foods()
        evaluated_foods = []
        for f in all_foods:
            tr = self.evaluate_food(f, user, tdee)
            evaluated_foods.append({**f, "trace": tr})

        # Filtering Funnel Calculation
        stages = [
            ("DS", "Dietary Tag"),
            ("cui", "Cuisine"),
            ("meal", "Meal Type"),
            ("alg", "Allergy Filter"),
            ("res", "Dietary Restriction"),
            ("cal", "Calorie Cap")
        ]

        funnel = [{"stage": "Food_Master", "label": "Food Master", "count": len(evaluated_foods)}]
        surviving = evaluated_foods
        for st_id, st_label in stages:
            surviving = [
                f for f in surviving
                if not any(step["stage"] == st_id and step["result"] == REJECTED for step in f["trace"])
            ]
            funnel.append({"stage": st_id, "label": st_label, "count": len(surviving)})

        # C. Allergy Safety Audit
        # Foods rejected solely because of the allergy hard filter
        allergy_audit = [
            f for f in evaluated_foods
            if any(step["result"] == REJECTED for step in f["trace"])
            and all(step["stage"] == "alg" for step in f["trace"] if step["result"] == REJECTED)
        ]

        # D. Ranking & Explanations
        if surviving:
            ranked_foods, why_ranked = rank_foods(surviving, disease_list)
            total_recs = len(ranked_foods)

            for item in ranked_foods:
                item_trace = item["trace"]
                # Add prioritisation rules to trace for transparency
                if "Obesity" in disease_list and self.ds.is_rule_active("R32"):
                    item_trace.append({
                        "rule_id": "R32",
                        "category": "Prioritisation",
                        "if_condition": "Disease_Type = 'Obesity' AND multiple foods pass all filters",
                        "actual_user_value": f"Disease_Type = {dis_display}",
                        "actual_food_value": f"Fiber = {item['fiber']}g, Calories = {item['calories']}kcal",
                        "result": PASSED,
                        "then_action": "Prioritise higher-fibre foods with suitable energy content.",
                        "stage": "rank"
                    })
                if self.ds.is_rule_active("R33"):
                    item_trace.append({
                        "rule_id": "R33",
                        "category": "Prioritisation",
                        "if_condition": "Multiple foods pass all required filters",
                        "actual_user_value": f"Disease_Type = {dis_display}",
                        "actual_food_value": f"Rank #{item['rank']} of {total_recs}",
                        "result": PASSED,
                        "then_action": f"Ranked by {why_ranked}. Lower calories is one consideration only.",
                        "stage": "rank"
                    })
                if self.ds.is_rule_active("R34"):
                    item_trace.append({
                        "rule_id": "R34",
                        "category": "Recommendation",
                        "if_condition": "Food passes allergy, restriction, cuisine, meal-type and calorie screening",
                        "actual_user_value": "All screening criteria fulfilled",
                        "actual_food_value": "All hard filters passed",
                        "result": PASSED,
                        "then_action": "Display as recommended food with nutrition details and explanation.",
                        "stage": "rec"
                    })

                item["explanation"] = generate_recommendation_sentence(
                    item, user, tdee, item["rank"], total_recs, why_ranked
                )
        else:
            ranked_foods = []
            why_ranked = "R35: No suitable food found"

        # E. Prepare evaluated trace map for all foods (for explanation lookups)
        food_explanations = {}
        for f in evaluated_foods:
            f_id = f["id"]
            rec_match = next((r for r in ranked_foods if r["id"] == f_id), None)
            if rec_match:
                food_explanations[f_id] = {
                    "is_recommended": True,
                    "rank": rec_match["rank"],
                    "explanation": rec_match["explanation"],
                    "trace": rec_match["trace"]
                }
            else:
                food_explanations[f_id] = {
                    "is_recommended": False,
                    "rank": None,
                    "explanation": generate_rejection_sentence(f, user, f["trace"]),
                    "trace": f["trace"]
                }

        return {
            "user": user,
            "calculated": {
                "bmi": bmi,
                "bmi_category": bmi_info["category"],
                "bmi_guidance": bmi_info["guidance"],
                "bmr": bmr,
                "tdee": tdee,
                "activity_factor": energy_info["factor"]
            },
            "profile_rules": profile_rules,
            "severe_warning": is_severe,
            "funnel": funnel,
            "recommendations": ranked_foods,
            "allergy_audit": [
                {
                    "id": f["id"],
                    "name": f["name"],
                    "allergen_tags": f["allergen_tags_raw"],
                    "trace": f["trace"]
                } for f in allergy_audit
            ],
            "food_explanations": food_explanations
        }
