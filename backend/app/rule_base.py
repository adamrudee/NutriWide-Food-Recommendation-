"""
Rule Base definitions and execution logic.
Stores rule metadata loaded from Expert_Rules and connects executable logic.
"""
from typing import Dict, Any, List, Optional

DISEASE_GUIDANCE = {
    "Diabetes": {
        "rule_id": "R07",
        "guidance": "Prioritise appropriate carbohydrate portions, fibre-rich carbohydrate sources and limited added sugar (total carbohydrates, not sugar alone)."
    },
    "Hypertension": {
        "rule_id": "R08",
        "guidance": "Prioritise lower-sodium foods; limit salt, salty sauces and high-sodium processed foods."
    },
    "Obesity": {
        "rule_id": "R09",
        "guidance": "Prioritise balanced meals with vegetables, fruit, whole grains and fibre-rich foods; consider portion size and energy."
    },
    "None": {
        "rule_id": "R10",
        "guidance": "Recommend balanced eating with a variety of food groups."
    }
}

CUISINE_RULES = {
    "Malaysian": "R25",
    "Chinese": "R26",
    "Indian": "R27",
    "Italian": "R28",
    "Mexican": "R29"
}

ALLERGY_RULES = {
    "Peanut": "R20",
    "Dairy": "R21",
    "Gluten": "R22"
}
