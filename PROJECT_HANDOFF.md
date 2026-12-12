# NutriWise — Project Progress & Technical Handoff

**Course:** ISP543 — Knowledge-Based Systems (KBS)  
**Project:** NutriWise Clinical Nutrition Decision Support System  
**Workspace:** `NutriWise/`  
**Last Updated:** 2026-12-12  

---

## 1. System Overview & Architecture

NutriWise is a full-stack Knowledge-Based System (KBS) that recommends safe, condition-aware meals from a 500-item Excel food dataset using 35 propositional clinical rules (`R01`–`R35`) plus a dataset constraint (`DS`).

```text
[ Excel Knowledge Base & Dataset ]
  data/NutriWise_Dataset.xlsx (Food_Master: F001–F500, Expert_Rules: R01–R35 + DS, Parameters)
          │
          ▼
[ Python / Flask Backend (Port 5000) ]
  dataset_service.py (Singleton in-memory cache, keep_default_na=False)
  └── inference_engine.py
        ├── bmi_engine.py (Continuous Asian BMI: <18.5, <23.0, <27.5, <32.5, <37.5, >=37.5)
        ├── calorie_engine.py (Mifflin-St Jeor BMR + Sedentary 1.2 / Moderate 1.55 / Active 1.725)
        ├── rule_base.py (Disease guidance R07–R10, cuisine R25–R29, allergy R20–R22)
        ├── ranking_engine.py (Multi-condition prioritisation R32–R33)
        └── explanation_engine.py (Dynamic XAI sentence & rejection trace generator R34–R35)
          ▲
          │ REST API (JSON, proxied via Vite /api -> http://localhost:5000)
          ▼
[ React + Tailwind + Vite Frontend (Port 3000) ]
  App.jsx (Normal User Mode vs. Password-Protected Expert Mode: password "admin")
  ├── Home.jsx
  ├── Assessment.jsx (5-step intake form with multi-select conditions, restrictions, allergies)
  ├── Results.jsx (Ranked meals, macros, clinical summary, Allergy Audit)
  ├── Explanation.jsx (Per-food nutritional breakdown & XAI explanation)
  ├── RulesViewer.jsx (Expert Mode only: searchable 35-rule Knowledge Base table)
  └── FeedbackSurvey.jsx (SUS 10-item + 5-item Quality survey; Expert Mode Analytics Dashboard)
```

---

## 2. Key Files & Responsibilities

### Data Layer (`data/`)
- `data/NutriWise_Dataset.xlsx`: Single source of truth containing `Food_Master` (500 foods, `F001`–`F500`), `Expert_Rules` (`R01`–`R35` + `DS`), `Parameters` (`sugar_limit = 10.0`, `sodium_limit = 600.0`, `calorie_share_limit = 0.35`), and `User_Profiles`.
- `data/logs/feedback.csv`: SUS evaluation survey responses (seeded with 15 respondents across Student, General User, and Healthcare/Nutrition cohorts).
- `data/logs/recommendation_logs.csv`: Audit log of recommendation sessions.

### Backend (`backend/app/`)
- `main.py`: Flask REST API entry point (`POST /api/users/assessment`, `POST /api/recommendations`, `GET /api/recommendations/<id>/explanation/<food_id>`, `GET /api/foods`, `GET /api/rules`, `POST /api/feedback`, `GET /api/feedback/summary`, `GET /api/feedback/csv`).
- `dataset_service.py`: Singleton loader parsing Excel into memory at startup (`keep_default_na=False` so `"None"` is preserved as a string).
- `bmi_engine.py`: Continuous Asian BMI classification (`R01`–`R06`).
- `calorie_engine.py`: Mifflin-St Jeor BMR & TDEE calculation (`R12`–`R14`).
- `rule_base.py`: Metadata mappings for `DISEASE_GUIDANCE` (`R07`–`R10`), `CUISINE_RULES` (`R25`–`R29`), and `ALLERGY_RULES` (`R20`–`R22`).
- `inference_engine.py`: Executes forward-chaining screening funnel (`DS` dietary tag -> cuisine -> meal type -> allergy hard filter -> dietary restriction hard filter -> 35% TDEE calorie cap `R31`), allergy safety audit, ranking, and explanation generation.
- `ranking_engine.py`: Ranks surviving foods for single or combined conditions (`Diabetes`, `Hypertension`, `Obesity`, `None`).
- `explanation_engine.py`: Generates dynamic evidence-based recommendation and rejection explanations from actual trace values.
- `recommendation_service.py`: Validates inputs (backward-compatible with both single strings and lists/comma-separated values), caches sessions in memory, and logs to CSV.
- `feedback_service.py`: Computes Brooke (1996) SUS scores and aggregates cohort analytics.

### Frontend (`frontend/src/`)
- `App.jsx`: Navigation, dark/light theme, and **Expert Mode** modal gate (passcode: `admin`). Knowledge Base (`RulesViewer`), Screening Funnel, Sequential Rule Trace, and SUS Analytics Summary are restricted to Expert Mode.
- `pages/Assessment.jsx`: 5-step assessment wizard (`Personal Information`, `Health Profile`, `Lifestyle & Diet`, `Restrictions & Allergies`, `Meal Preferences`) with live BMI/BMR/TDEE preview and sample test profile presets (`src/services/api.js`).
- `pages/Results.jsx`: Displays clinical recommendations, macros, severe advisory alert (`R11`), and print support.
- `pages/FeedbackSurvey.jsx`: Anonymous 10-item SUS + 5-item decision quality survey + Expert Mode Recharts analytics summary.

---

## 3. Recent Features & Fixes Implemented

1. **Multi-Select Primary Condition(s) & Severity Locking:**
   - Users can select multiple conditions (`Diabetes`, `Hypertension`, `Obesity`) or `None`.
   - Selecting `None` clears other conditions and locks **Condition Severity** to `None` only; selecting any condition unlocks `Mild`, `Moderate`, `Severe`.
   - Backend (`inference_engine.py`, `ranking_engine.py`) fires all matching condition rules (`R07`–`R09`) and combines sorting priorities (`R32`, `R33`).

2. **Multi-Select Clinical Restriction(s) with Clear "Avoid" Labels:**
   - Options in `Assessment.jsx`: `None`, `Low Sugar (<= 10g)`, `Low Sodium (<= 600mg)`, `Avoid High Sugar (> 10g)` (`High_Sugar`), `Avoid High Sodium (> 600mg)` (`High_Sodium`).
   - Backend applies sugar (`<= 10 g`, `R15`/`R18`) and sodium (`<= 600 mg`, `R16`/`R19`) filters independently so multiple restrictions can be enforced simultaneously.
   - `Results.jsx` formats `High_Sugar` / `High_Sodium` cleanly as `Avoid High Sugar` / `Avoid High Sodium`.

3. **Multi-Select Known Allergen(s) (`R20`–`R24`):**
   - Converted `allergies` in `Assessment.jsx` from a single dropdown to multi-select toggle buttons (`None`, `Dairy`, `Gluten`, `Peanut`).
   - Backend (`recommendation_service.py`, `inference_engine.py`, `explanation_engine.py`) evaluates each declared allergen (`R20`–`R22`) plus multi-tag matching (`R24`), while remaining backward-compatible with single-string API payloads.

4. **Respondent Background Buttons in Survey:**
   - Replaced the `Respondent Background` dropdown in `FeedbackSurvey.jsx` with three clickable selection buttons (`Student`, `General User`, `Health Specialist`).

5. **Environment Repair (Windows + OneDrive):**
   - Recreated `backend/.venv` using `uv` with `--link-mode=copy` (resolving OneDrive hardlink `os error 396` and `numpy` DLL issues).
   - Installed missing `@rolldown/binding-win32-x64-msvc` in `frontend/` so Vite builds cleanly.

---

## 4. Verification Status

- **Backend Test Suite:** `32 passed in 19.66s` via:
  ```powershell
  $env:PYTHONPATH="."
  & "backend\.venv\Scripts\python.exe" -m pytest backend\tests\ -v
  ```
  Test files: `test_phase2.py`, `test_phase3.py`, `test_phase4.py`, `test_comprehensive_final.py`, `test_multi_condition.py`.
- **Frontend Production Build:** Passed (`✓ built in 5.92s`) via:
  ```powershell
  cd frontend
  npm run build
  ```

---

## 5. How to Run Locally (2 Terminals)

- **Terminal 1 (Backend — `http://localhost:5000`):**
  ```powershell
  cd "c:\Users\USERRR\OneDrive\Desktop\Study\DEGREE\Sem 4\ISP543 - KNOWLEDGE BASED\gp project\NutriWise"
  $env:PYTHONPATH="."
  & "backend\.venv\Scripts\python.exe" -m backend.app.main
  ```
- **Terminal 2 (Frontend — `http://localhost:3000`):**
  ```powershell
  cd "c:\Users\USERRR\OneDrive\Desktop\Study\DEGREE\Sem 4\ISP543 - KNOWLEDGE BASED\gp project\NutriWise\frontend"
  npm run dev
  ```
- **Expert Mode Passcode:** `admin`

---

## 6. Known Notes / Scope Boundaries

- `Expert_Rules` in `data/NutriWise_Dataset.xlsx` still defines the original 35 rules (`R01`–`R35` + `DS`); `High_Sugar` and `High_Sodium` reuse `R15`/`R18` (`<= 10 g`) and `R16`/`R19` (`<= 600 mg`) in the inference engine rather than adding new rule IDs to the Excel sheet.
- Expert Mode (`admin`) is a UI gate in `App.jsx` (`localStorage`); Flask API routes do not enforce server-side authentication tokens (intended for academic demo).
