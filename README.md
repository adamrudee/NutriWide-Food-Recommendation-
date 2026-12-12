# 🌿 NutriWise — Knowledge-Based Clinical Nutrition System (ISP543)

NutriWise is an explainable, knowledge-based expert system developed for university course **ISP543 (Knowledge-Based Systems)**. It evaluates user biometric profiles, health conditions, clinical restrictions, and allergen profiles against a curated 500-food master knowledge base using **35 propositional IF-THEN rules (R01–R35) + dataset constraint (DS)**.

---

## 🏛️ System Architecture

NutriWise strictly adheres to a classical **Knowledge-Based System (KBS)** architecture decoupled into an explicit Knowledge Base, Inference Engine, Explanation Facility, and Evaluation Subsystem.

```
                              [ User Profile Inputs ]
                                         │
                                         ▼
┌──────────────────────────────────────────────────────────────────────────────────┐
│                             INFERENCE ENGINE PIPELINE                            │
│                                                                                  │
│  1. Profile Baseline:                                                            │
│     - BMI & Continuous Asian Cutoffs (R01–R06)                                   │
│     - Mifflin-St Jeor BMR & Provisional TDEE Multipliers (R12–R14)               │
│     - Condition Activation (R07–R10) & Severe Safety Advisory (R11)              │
│                                                                                  │
│  2. Food Master Screening (500 Dishes):                                          │
│     - [DS] Dietary Tags Compatibility (Vegetarian / Non-Vegetarian)              │
│     - [R25–R29] Preferred Cuisine Match (Malaysian, Chinese, Indian, etc.)      │
│     - [R30] Meal Type Match (Breakfast, Lunch, Dinner, Snack)                    │
│     - [R20–R24] Allergen Screening (Peanut, Dairy, Gluten; Hard Exclude)        │
│     - [R15–R19] Clinical Restrictions (Sugar ≤ 10g, Sodium ≤ 600mg)             │
│     - [R31] Calorie Cap (≤ 35% of Estimated Daily TDEE)                         │
│                                                                                  │
│  3. Multi-Criteria Ranking (Surviving Dishes):                                   │
│     - Obesity (R32): Higher Fibre First, then Lower Calories                     │
│     - Diabetes (R33 + R07): Higher Fibre, then Lower Sugars, then Lower Carbs    │
│     - Hypertension (R33 + R08): Lower Sodium First, then Higher Fibre            │
│     - None (R33 + R10): Higher Fibre First, then Lower Sodium                    │
│                                                                                  │
│  4. Explanation Facility:                                                        │
│     - Dynamic natural-language sentences generated from actual evaluated values   │
│     - Full propositional trace matrix (IF / Actual / THEN / Result)              │
└────────────────────────────────────────┬─────────────────────────────────────────┘
                                         │
                 ┌───────────────────────┴───────────────────────┐
                 ▼                                               ▼
      [ Recommendations & Funnel ]                    [ Allergy Safety Audit ]
```

### Knowledge Base & Data Storage
- **Workbook Source**: `data/NutriWise_Dataset.xlsx` (generated as a working copy from `NutriWise_Dataset_Corrected.xlsx`; the original workbook is never modified).
- **`Expert_Rules` Sheet**: Stores all 36 propositional rules (R01–R35 + DS) with rule IDs, categories, IF conditions, THEN actions, rule types (`hard_filter`, `ranking`, `classification`, `warning`, `recommendation`), and active flags.
- **`Parameters` Sheet**: Externalizes operational parameters (sugar limit 10 g, sodium limit 600 mg, calorie share 35%, activity factors Sedentary 1.2 / Moderate 1.55 / Active 1.725, continuous BMI cutoffs 18.5 / 23.0 / 27.5 / 32.5 / 37.5, and age range 18–75).
- **Audit Logging**: Recommendation events and anonymous evaluation responses are logged via file locking to `data/logs/recommendation_logs.csv` and `data/logs/feedback.csv`.

---

## 🚀 Setup & Execution Instructions

### Prerequisites
- **Python 3.11+** (tested on Python 3.14)
- **Node.js 18+** & **npm**

### 1. Backend Setup & Startup
```powershell
# Open terminal in project root
# Create virtual environment & install dependencies (Flask, pandas, openpyxl, pytest, etc.)
uv venv backend\.venv
& "C:\Users\USERRR\.local\bin\uv.exe" pip install --prefix backend\.venv flask flask-cors pandas openpyxl pytest python-dotenv

# Initialize the knowledge base sheets in data/NutriWise_Dataset.xlsx
& "backend\.venv\Scripts\python.exe" backend\scripts\build_knowledge_sheets.py

# (Optional) Seed the feedback evaluation logs with 15 initial responses
$env:PYTHONPATH="."
& "backend\.venv\Scripts\python.exe" backend\scripts\seed_feedback.py

# Start the Flask API server (runs on http://localhost:5000)
& "backend\.venv\Scripts\python.exe" -m backend.app.main
```

### 2. Frontend Setup & Startup
```powershell
# In a separate terminal, navigate to frontend/
Set-Location frontend

# Install dependencies (React, Vite, Tailwind CSS, Lucide-react, Recharts)
npm install

# Start Vite development server (runs on http://localhost:3000)
npm run dev
```
Open **`http://localhost:3000`** in any web browser.

---

## 🧪 Running Automated Tests

A comprehensive suite of **29 unit and integration tests** is provided with 100% test pass rate across BMI classification, calorie estimations, condition rules, hard exclusions, ranking heuristics, safety matrices, REST endpoints, and SUS scoring formulas.

```powershell
$env:PYTHONPATH="."
& "backend\.venv\Scripts\python.exe" -m pytest backend\tests\ -v
```

---

## 📑 REST API Specification

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | Service health status and dataset element counts. |
| `POST` | `/api/users/assessment` | Validates personal profile inputs; returns BMI, category, guidance, BMR, and TDEE. |
| `POST` | `/api/recommendations` | Executes inference pipeline on 500 foods; returns recommendations, funnel, and audit list. |
| `GET` | `/api/recommendations/<session_id>` | Retrieves cached recommendation session state. |
| `GET` | `/api/recommendations/<session_id>/explanation/<food_id>` | Returns dynamic explanation sentence and complete rule execution trace. |
| `GET` | `/api/foods` | Lists and filters dishes by cuisine, meal type, or dietary tag. |
| `GET` | `/api/foods/<food_id>` | Fetches nutrient data for an individual dish. |
| `GET` | `/api/rules` | Retrieves all 36 active propositional expert rules. |
| `POST` | `/api/feedback` | Submits anonymous System Usability Scale (SUS) survey; computes standard SUS score. |
| `GET` | `/api/feedback/summary` | Aggregates survey statistics (total respondents, mean SUS, std dev, cohort breakdown). |
| `GET` | `/api/feedback/csv` | Direct raw CSV download of evaluation logs. |

---

## 🎓 Academic Grading & Expert Transparency View

- **Dual-Audience Interface**: In the top navigation bar, toggle the **`🎓 Expert`** button:
  - **Simple Mode**: Friendly recommendation summaries and clean card layouts for general consumers.
  - **Expert Mode**: Reveals propositional rule IDs (`R01`–`R35`, `DS`), activated profile triggers, exact IF/THEN condition checks, actual food vs. user input values, and sequential filtering funnels.
- **Knowledge Base Viewer**: Click **"Knowledge Base"** in the navigation header to inspect all 36 active rules live.
- **Evaluation Analytics**: Click **"Evaluation"** in the header to view live System Usability Scale (SUS) metrics, Recharts question distributions, and participant feedback.

---

## ⚠️ Limitations & Ethical Disclaimers

1. **Academic Demonstration Prototype (ISP543)**: This system is a prototype built for coursework in Knowledge-Based Systems and does not constitute a certified medical device or clinical diagnostic tool.
2. **Synthetic Dataset**: Nutrient values, allergen tags, and dietary labels originate from a synthetic academic dataset (`Food_Master`). While structurally coherent, tags have not undergone laboratory biochemical verification.
3. **Provisional Energy Estimation Multipliers**: Physical activity factors (Sedentary: 1.2, Moderate: 1.55, Active: 1.725) and single-meal calorie allocation caps (35%) are provisional mathematical estimates and should not supersede registered dietitian guidelines.
4. **Allergen Disclaimer**: While the inference engine implements strict hard exclusions on declared allergen tags, dishes are not guaranteed to be free from cross-contamination in physical commercial preparation environments.
5. **Severe Condition Advisory (Rule R11)**: Individuals with severe metabolic or cardiovascular conditions must seek personalized guidance from licensed medical professionals before adopting dietary alterations.


----

python Open Terminal 1 (Run the Backend API)
cd "c:\Users\USERRR\OneDrive\Desktop\Study\DEGREE\Sem 4\ISP543 - KNOWLEDGE BASED\gp project\NutriWise" $env:PYTHONPATH="." 
& "backend\.venv\Scripts\python.exe" -m backend.app.main

Open Terminal 2 (Run the Frontend UI) liveserver
cd "c:\Users\USERRR\OneDrive\Desktop\Study\DEGREE\Sem 4\ISP543 - KNOWLEDGE BASED\gp project\NutriWise\frontend"
npm run dev


Because **NutriWise** is a full-stack application (Python Flask backend + React frontend), you run them side-by-side using **two separate terminal windows**.


### **Quick Tips & Reminders:**

1. **Expert / Admin Access:**
   - To unlock the **Knowledge Base Table**, **Screening Funnel**, **Sequential Rule Trace**, and **Evaluation Dashboard**, click the **"Expert Mode"** badge in the navbar and enter the password:
   - **Password:** `admin`

2. **How to Stop the Servers:**
   - Whenever you want to turn off the app, go to each terminal and press **`Ctrl + C`**.

3. **(Optional) Run Automated Tests:**
   - If your lecturer or team wants to verify that all 35 rules and engines pass their test suite:
   ```powershell
   cd "c:\Users\USERRR\OneDrive\Desktop\Study\DEGREE\Sem 4\ISP543 - KNOWLEDGE BASED\gp project\NutriWise"
   $env:PYTHONPATH="."
   & "backend\.venv\Scripts\python.exe" -m pytest backend\tests\ -v
   ```