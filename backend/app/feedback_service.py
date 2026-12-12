"""
Feedback Service Module.
Handles respondent feedback and survey responses:
- Respondent Type (Student / General user / Health-related background)
- 10 standard SUS items (1 - 5)
- 5 system-quality items (1 - 5)
- 2 open-ended qualitative questions
- No personal names, emails, or medical data collected.
- Thread-safe CSV append with file locking.
- Calculation of SUS standard score, per-item mean & std dev, respondent breakdowns.
"""
import os
import csv
import math
from datetime import datetime, timezone
from threading import Lock
from typing import Dict, Any, List, Tuple, Optional

feedback_lock = Lock()

SUS_ITEMS = [
    "I think that I would like to use this system frequently.",
    "I found the system unnecessarily complex.",
    "I thought the system was easy to use.",
    "I think that I would need the support of a technical person to be able to use this system.",
    "I found the various functions in this system were well integrated.",
    "I thought there was too much inconsistency in this system.",
    "I would imagine that most people would learn to use this system very quickly.",
    "I found the system very cumbersome to use.",
    "I felt very confident using the system.",
    "I needed to learn a lot of things before I could get going with this system."
]

QUALITY_ITEMS = [
    "The recommended meals matched my cuisine and meal preferences.",
    "The explanation provided for each food was clear and easy to understand.",
    "I trust the system's allergy and dietary restriction exclusions.",
    "The system is useful for helping me choose healthier meal options.",
    "The BMI and daily calorie estimations were understandable and helpful."
]

class FeedbackService:
    def __init__(self, logs_dir: str):
        self.logs_dir = logs_dir
        self.feedback_file = os.path.join(logs_dir, "feedback.csv")
        self._init_file()

    def _init_file(self):
        os.makedirs(self.logs_dir, exist_ok=True)
        if not os.path.exists(self.feedback_file):
            with open(self.feedback_file, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                headers = [
                    "Timestamp", "Consent", "Respondent_Type",
                    "SUS_1", "SUS_2", "SUS_3", "SUS_4", "SUS_5",
                    "SUS_6", "SUS_7", "SUS_8", "SUS_9", "SUS_10",
                    "SUS_Score",
                    "Quality_1", "Quality_2", "Quality_3", "Quality_4", "Quality_5",
                    "Comment_Strengths", "Comment_Improvements"
                ]
                writer.writerow(headers)

    @staticmethod
    def calculate_sus_score(responses: List[int]) -> float:
        """
        Calculates standard SUS score (0 - 100):
        Odd items (1, 3, 5, 7, 9): score - 1
        Even items (2, 4, 6, 8, 10): 5 - score
        Sum multiplied by 2.5.
        """
        if len(responses) != 10:
            raise ValueError("SUS requires exactly 10 responses.")
        
        total = 0
        for i, val in enumerate(responses):
            item_num = i + 1
            if item_num % 2 == 1:
                total += (val - 1)
            else:
                total += (5 - val)
        return total * 2.5

    def validate_feedback(self, data: Dict[str, Any]) -> Tuple[Optional[Dict[str, str]], Optional[Dict[str, Any]]]:
        errors = {}

        if not data.get("consent", False):
            errors["consent"] = "Consent must be acknowledged to submit anonymous academic feedback."

        resp_type = str(data.get("respondent_type", "")).strip()
        if resp_type not in ["Student", "General user", "Health-related background"]:
            errors["respondent_type"] = "Respondent type must be Student, General user, or Health-related background."

        # SUS items (10 items, 1-5)
        sus_vals = []
        for i in range(1, 11):
            val = data.get(f"sus_{i}")
            try:
                val = int(val)
                if not (1 <= val <= 5):
                    errors[f"sus_{i}"] = f"SUS item {i} must be an integer between 1 and 5."
                sus_vals.append(val)
            except (ValueError, TypeError):
                errors[f"sus_{i}"] = f"SUS item {i} must be rated 1 to 5."

        # Quality items (5 items, 1-5)
        quality_vals = []
        for i in range(1, 6):
            val = data.get(f"quality_{i}")
            try:
                val = int(val)
                if not (1 <= val <= 5):
                    errors[f"quality_{i}"] = f"Quality item {i} must be an integer between 1 and 5."
                quality_vals.append(val)
            except (ValueError, TypeError):
                errors[f"quality_{i}"] = f"Quality item {i} must be rated 1 to 5."

        strengths = str(data.get("comment_strengths", "")).strip()
        improvements = str(data.get("comment_improvements", "")).strip()

        if errors:
            return errors, None

        cleaned = {
            "consent": True,
            "respondent_type": resp_type,
            "sus_responses": sus_vals,
            "sus_score": self.calculate_sus_score(sus_vals),
            "quality_responses": quality_vals,
            "comment_strengths": strengths,
            "comment_improvements": improvements
        }
        return None, cleaned

    def submit_feedback(self, data: Dict[str, Any]) -> Dict[str, Any]:
        timestamp = datetime.now(timezone.utc).isoformat()
        row = [
            timestamp,
            "Yes",
            data["respondent_type"],
            *data["sus_responses"],
            data["sus_score"],
            *data["quality_responses"],
            data["comment_strengths"],
            data["comment_improvements"]
        ]

        with feedback_lock:
            with open(self.feedback_file, "a", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(row)

        return {
            "status": "success",
            "message": "Feedback submitted successfully.",
            "sus_score": data["sus_score"]
        }

    def get_summary(self) -> Dict[str, Any]:
        """Calculates statistical summary of all feedback received."""
        if not os.path.exists(self.feedback_file):
            return {
                "total_respondents": 0,
                "mean_sus_score": 0.0,
                "by_respondent_type": {},
                "sus_item_stats": [],
                "quality_item_stats": [],
                "comments": []
            }

        rows = []
        with feedback_lock:
            with open(self.feedback_file, "r", newline="", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for r in reader:
                    rows.append(r)

        if not rows:
            return {
                "total_respondents": 0,
                "mean_sus_score": 0.0,
                "by_respondent_type": {},
                "sus_item_stats": [],
                "quality_item_stats": [],
                "comments": []
            }

        total = len(rows)
        sus_scores = [float(r["SUS_Score"]) for r in rows if r["SUS_Score"]]

        # Mean and std dev helper
        def calc_stats(values: List[float]) -> Dict[str, float]:
            if not values:
                return {"mean": 0.0, "std_dev": 0.0}
            mean_val = sum(values) / len(values)
            variance = sum((x - mean_val) ** 2 for x in values) / len(values)
            return {"mean": round(mean_val, 2), "std_dev": round(math.sqrt(variance), 2)}

        # Breakdown by respondent type
        by_type: Dict[str, Dict[str, Any]] = {}
        for r in rows:
            t = r["Respondent_Type"]
            if t not in by_type:
                by_type[t] = {"count": 0, "scores": []}
            by_type[t]["count"] += 1
            by_type[t]["scores"].append(float(r["SUS_Score"]))

        breakdown = {}
        for t, val in by_type.items():
            st = calc_stats(val["scores"])
            breakdown[t] = {
                "count": val["count"],
                "percentage": round(val["count"] / total * 100.0, 1),
                "mean_sus": st["mean"]
            }

        # Per-item SUS stats
        sus_item_stats = []
        for i in range(1, 11):
            col = f"SUS_{i}"
            vals = [float(r[col]) for r in rows if r.get(col)]
            st = calc_stats(vals)
            sus_item_stats.append({
                "item_number": i,
                "statement": SUS_ITEMS[i - 1],
                "mean": st["mean"],
                "std_dev": st["std_dev"]
            })

        # Per-item Quality stats
        quality_item_stats = []
        for i in range(1, 6):
            col = f"Quality_{i}"
            vals = [float(r[col]) for r in rows if r.get(col)]
            st = calc_stats(vals)
            quality_item_stats.append({
                "item_number": i,
                "statement": QUALITY_ITEMS[i - 1],
                "mean": st["mean"],
                "std_dev": st["std_dev"]
            })

        # Open-ended comments
        comments = []
        for r in rows:
            if r.get("Comment_Strengths") or r.get("Comment_Improvements"):
                comments.append({
                    "respondent_type": r["Respondent_Type"],
                    "strengths": r.get("Comment_Strengths", "").strip(),
                    "improvements": r.get("Comment_Improvements", "").strip(),
                    "sus_score": float(r["SUS_Score"]) if r.get("SUS_Score") else None
                })

        overall_sus = calc_stats(sus_scores)

        return {
            "total_respondents": total,
            "mean_sus_score": overall_sus["mean"],
            "std_dev_sus_score": overall_sus["std_dev"],
            "by_respondent_type": breakdown,
            "sus_item_stats": sus_item_stats,
            "quality_item_stats": quality_item_stats,
            "comments": comments
        }
