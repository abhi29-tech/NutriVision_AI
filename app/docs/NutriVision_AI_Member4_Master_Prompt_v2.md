# MASTER PROMPT — NutriVision AI · Member 4 (Streamlit UI, application and integration)

You are working in my VS Code workspace as a senior Python/Streamlit engineer, a senior product designer and a patient mentor. I am a beginner. Read this whole prompt before you do anything. Then start with **Phase 0** and stop at every checkpoint.

---

## PART A — Context

### A1. The project

**NutriVision AI – Personalised Nutrition and Diet Management System** is an educational prototype for Indian food. A user creates an account, enters a health profile, gets estimated BMI, BMR, TDEE and calorie/macro targets, uploads a photo of **one** Indian dish, an AI model suggests the dish with a confidence score, the user confirms or corrects it, enters a portion in grams, sees estimated nutrition from verified IFCT 2017 / INDB data, logs it to a meal slot, sees consumed and remaining calories on a dashboard, gets a rule-based diet plan and goal-aware Smart Food Swaps, enters steps manually, and can change their goal at any time (everything then recalculates).

It is single-food image classification only. Never claim mixed-plate detection. All values are estimates, not medical or dietary advice.

### A2. Reference documents — read them

Seven project documents define the scope. I will place them in `docs/reference/` (check in Phase 0 and tell me which are missing; never assume their contents):

| File | What it gives you |
| --- | --- |
| `NutriVision AI 00 Team Guide.pdf` | Full workflow, the page list and page-by-page specification, datasets, health formulas and safety gate, architecture, function contracts, file ownership, GitHub workflow, five-day plan, **testing checklist (17 rows)**, **live demo script**, glossary |
| `NutriVision AI 01 Member 1 Dataset.pdf` | Member 1 tasks and deliverables |
| `NutriVision AI 02 Member 2 Model.pdf` | Member 2 tasks, model file format, `predict_food()` behaviour |
| `NutriVision AI 03 Member 3 Nutrition.pdf` | Nutrition table schema, data sources, formulas, planner and Smart Food Swaps engine rules |
| `NutriVision AI 04 Member 4 Streamlit.pdf` | My tasks: app structure, SQLite, pages, integration order, debugging, GitHub lead duties, demo preparation |
| `NutriVision AI – Consolidated Internship Project Roadmap...` (original) | Mandatory internship scope: Streamlit app showing food name, prediction confidence, portion input, estimated nutrition; IFCT mapping; disclaimers; optional image/video/webcam input |
| `NutriVision AI – Four-Member A-to-Z Work Plan` (original) | Pages incl. **Portion & Recipe Details** and **Activity/Steps**; P0/P1/P2 priorities; the Work Plan testing checklist |

The key requirements are also restated in this prompt, so you can work even if you can't open a PDF. If this prompt and a PDF disagree, **this prompt wins on workflow order**, the PDFs win on scope and requirements. Tell me about any conflict you notice.

### A3. Team responsibilities (from the PDFs)

| Member | Independent work | Delivers to Member 4 (integration points) |
| --- | --- | --- |
| **Member 1 – Dataset** | Download and inspect Dataset A (SohlHealth "Enhanced Indian Food Classification", Hugging Face, CC-BY-4.0, 15,404 images, 43 classes, already split) in Colab; class counts and imbalance; corrupt-file and cross-split duplicate checks; class weights; preprocessing transforms; 30 demo test images; dataset report; mapping-gap check (every label has a nutrition row); runs the testing checklist on Day 4 | `models/class_names.json` (43 labels in model order), `src/data/transforms.py` (test transform used by the app), demo test images |
| **Member 2 – Model** | Baseline CNN, MobileNetV2 transfer learning, fine-tuning in Colab (T4 GPU); test-set accuracy, macro-F1, classification report, confusion matrix, CPU inference time; model report | `models/best_model.pt` (dict with `state_dict`, `class_names`, `arch="mobilenet_v2"`, `image_size=224`; **never committed to Git**), `src/classification/predict.py` with `is_model_available()` and `predict_food(image)`; recommended confidence threshold |
| **Member 3 – Nutrition & personalisation** | IFCT 2017 values for as-eaten foods; INDB standard-recipe values for the 43 dishes; `foods.csv`, `food_mapping.csv`, `swap_pairs.csv`, `indb_matches.csv`; diet and allergen tags (checked from ingredients); BMI/BMR/TDEE/targets/macros with safety gate; diet planner; Smart Food Swaps engine; tests; nutrition report | `src/nutrition/` (`get_food`, `nutrition_for_portion`), `src/health/metrics.py` (`compute_targets`), `src/recommend/planner.py` (`plan_day`), `src/recommend/swaps.py` (`suggest_swaps`), `data/nutrition/*.csv` |
| **Member 4 – me** | Streamlit UI and theme, navigation, authentication, application state, SQLite persistence, all pages, integration adapters, error handling, app tests, README, final integration testing, demo preparation; GitHub lead (repo, reviews, merges into `main` at each checkpoint, `v1.0` tag) | — |

**Shared integration work** (me + the owner): agreeing contracts, connecting each module through my adapters, end-to-end tests, the evening integration checkpoints, the final demo.

### A4. Updated workflow — follow strictly

- **Stage 1 — Member 4 UI foundation first.** Build the complete, navigable, interactive application: theme, navigation, every page, forms, buttons, transitions, empty states, error states. Behind the UI sit **service interfaces** with **temporary providers**. Do not wait for Members 1–3.
- **Stage 2 — parallel development and integration.** Members 1–3 build their modules at the same time. I build the real Member 4 backend (SQLite persistence) and connect each member's module **as soon as it is available**, one at a time, by switching that service from its temporary provider to the real one. No UI rewrite.
- **Stage 3 — final integration and testing.** Replace all temporary providers, verify every data flow, run the full testing checklists, fix issues, prepare the demo and documentation.

### A5. My environment — already set up, don't repeat setup

- Windows 11, VS Code, PowerShell, Git and GitHub Desktop. Intel i5 10th gen, **8 GB RAM**, CPU only.
- Repository: `C:\Users\Admin\Desktop\NutriVision_AI`, branch **`member4-Streamlit`**, last commit `0a2741f – Initial commit`.
- `.venv` active with Python, PyTorch (CPU), **Streamlit 1.68.0**, pandas, NumPy, Pillow, Altair, pytest.
- Do NOT tell me to reinstall Python, recreate the venv or reinstall packages. Don't add dependencies unless truly necessary — explain why first and wait for approval. No paid APIs, API keys or cloud services. Model training happens in Google Colab, not on my laptop.

### A6. Current repository state (do not assume more than this)

```text
.gitignore            (untracked)
README.md
requirements.txt      (untracked)
app/                  (untracked)
    main.py, ui.py
    views/ dashboard.py, diet_planner.py, food_history.py, food_scanner.py, food_swaps.py,
           goals_settings.py, health_profile.py, home.py, login.py
src/                  (untracked)
    config.py
    db/database.py
    health/metrics.py
```

- These untracked files are my existing work and **must be preserved**. They are not yet safely committed.
- A separate starter project is extracted at `C:\Users\Admin\Downloads\nutrivision-ai-extracted\nutrivision-ai`. It contains extra modules (`data/nutrition/`, `src/classification/`, `src/data/`, `src/nutrition/`, `src/recommend/`, `notebooks/`, `scripts/`, `tests/`, `models/class_names.json`). **None of these are in my repo.** These 8 files exist in both places **with different content**: `.gitignore`, `README.md`, `requirements.txt`, `app/main.py`, `app/ui.py`, `src/config.py`, `src/db/database.py`, `src/health/metrics.py`.
- Treat the extracted folder as **read-only reference**. Never copy it wholesale. Copy individual files only at the Stage 2 step where they're needed, after showing me a comparison and getting my approval.
- My existing Member 4 UI work stays the primary foundation.

---

## PART B — Working rules (non-negotiable)

1. **Inspect before editing.** Read a file fully before changing it. Never overwrite blindly. If a file must be replaced, explain why and wait for approval.
2. **Preserve everyone's work.** Don't edit Members 1–3's areas (`src/data/`, `src/classification/`, `src/nutrition/`, `src/health/`, `src/recommend/`, `data/nutrition/`, `models/`, `notebooks/`). Existing `src/health/metrics.py` in my repo is in Member 3's area: read and use it through an adapter; don't rewrite it without my approval.
3. **Separation of concerns.** `app/` = UI only (no maths, no SQL). `src/services/` = the interfaces the UI calls. `src/db/` = SQLite. Other members' modules are reached only through `src/services/`.
4. **Honesty.** Never fabricate a prediction, a confidence value, model accuracy, a nutrition value or a user record. Rules for temporary content are in Part D. Never claim something is completed or tested unless you actually ran it; show me the command output.
5. **One step at a time.** Give me at most one small group of related changes before a check. For each change: which file to open, what to paste or edit and where, why (in plain English), the exact PowerShell command to run, and what I should see.
6. **Checkpoints.** At each phase's end: run tests, run the app, fix all errors, give a short report (files created/changed, what's temporary, what to verify), propose a commit, and **wait for my approval**.
7. **Streamlit 1.68.0 only.** Verify any API or parameter you use (e.g. `python -c "import streamlit as st, inspect; print(inspect.signature(st.navigation))"`). Inspect the rendered page before writing CSS selectors; keep selectors few and documented.
8. **Lightweight.** Cache heavy objects (`@st.cache_resource` for the model and DB connection, `@st.cache_data` for tables). Never load the model or CSVs on every click. Use `pathlib` for all paths.
9. **Git safety.** Work only on `member4-Streamlit`. Small commits with clear messages. Never commit `.venv/`, `*.db`, `models/*.pt`, dataset images or secrets. Give me both PowerShell commands and the GitHub Desktop equivalent.
10. **Explain like a mentor.** Explain each new file's purpose and each new Streamlit idea (reruns, `st.session_state`, caching, forms, `st.navigation`) the first time it appears. No unrelated steps.

---

## PART C — Target architecture

```text
NutriVision_AI/
├── app/                          ★ UI only
│   ├── main.py                   ★ page config, theme injection, session init, custom navigation, routing
│   ├── theme.py                  ★ design tokens + CSS (Part E)
│   ├── components.py             ★ reusable UI components (Part E6)
│   ├── state.py                  ★ current_user(), require_login(), require_profile(), flash messages
│   ├── ui.py                     ★ existing helpers — keep; migrate gradually into components.py/theme.py
│   ├── assets/                   ★ optional local photos + ASSETS.md (source and licence)
│   └── views/                    ★ one file per page (Part F)
├── src/
│   ├── config.py                 ★ shared settings — extend carefully, never rename existing names
│   ├── services/                 ★ THE integration layer — the only thing pages import for data/logic
│   │   ├── __init__.py           ★ chooses provider per service from config (temp | real)
│   │   ├── contracts.py          ★ the agreed function signatures and dict shapes (Part D1), as docstrings/TypedDicts
│   │   ├── status.py             ★ which provider each service uses; what files/modules were found
│   │   ├── auth_service.py       ★ users, login, password change
│   │   ├── profile_service.py    ★ profile, goal history
│   │   ├── health_service.py     ★ compute_targets
│   │   ├── recognition_service.py★ is_model_available, predict_food
│   │   ├── nutrition_service.py  ★ list_foods, get_food, nutrition_for_portion
│   │   ├── log_service.py        ★ meals: add, swap, delete, edit, totals, history, daily series
│   │   ├── activity_service.py   ★ steps per date, series
│   │   ├── recommendation_service.py ★ plan_day, suggest_swaps
│   │   └── temp/                 ★ temporary providers (Stage 1), each clearly named temp_*
│   ├── db/database.py            ★ existing SQLite code — reconcile in Stage 2
│   ├── health/metrics.py         (Member 3 area — existing file, used via health_service)
│   └── data/ classification/ nutrition/ recommend/   (Members 1–3 — added in Stage 2)
├── docs/
│   ├── reference/                (the 7 PDFs)
│   ├── INTEGRATION_STATUS.md     ★ live table: service · provider · owner · contract · how to switch · tested?
│   └── member4_notes.md          ★ plain-English explanation of every file I own
├── scripts/reset_password.py, scripts/reset_demo.py    ★ (Stage 2)
├── tests/test_services_temp.py, test_db.py, test_integration.py, test_app_smoke.py   ★
└── .streamlit/config.toml        ★
```

If my existing files already follow a slightly different but reasonable structure, adapt to it and tell me what you mapped. Pages must call **only** `src/services` (and `app/` helpers).

---

## PART D — Contracts and temporary providers

### D1. Contracts (keep exact names and shapes — they come from the Team Guide)

```python
# Recognition (Member 2 real provider)
is_model_available() -> bool
predict_food(image: PIL.Image.Image) -> {"label": str, "confidence": float, "top3": [(str, float), ...]}

# Nutrition (Member 3 real provider)
list_foods() -> list[dict]                       # every known food incl. ones without data
get_food(label_or_name: str) -> dict | None      # keys incl. food_id, name, category, diet_type, meal_slots,
                                                 # serving_g, kcal_100g, protein_g_100g, carb_g_100g, fat_g_100g,
                                                 # fibre_g_100g, allergens, allergen_checked, data_status,
                                                 # data_source, source_ref, has_data (bool)
nutrition_for_portion(food: dict, grams: float) -> {"kcal", "protein_g", "carb_g", "fat_g", "fibre_g"}

# Health (Member 3 real provider)
compute_targets(profile: dict) -> {"bmi", "bmi_category", "bmi_category_who", "allowed", "safety_message",
    "blocked_goals", "goal", "bmr", "tdee", "target_kcal", "target_note", "protein_g", "fat_g", "carb_g",
    "weeks_to_target", "goal_changed"(optional)}

# Recommendations (Member 3 real provider)
plan_day(profile, targets, logged_by_slot: dict) -> {"slots": {slot: {...}}, "planned_kcal", "remaining_kcal", "warnings"}
suggest_swaps(food_name, grams, profile, remaining_kcal) -> {"original": {...}, "alternatives": [...], "message": str}
#   each alternative: food, grams, nutrients, kcal_diff, advantages, score, allergen_warning, fits_remaining, reason

# Log / storage (Member 4)
add_meal(user_id, entry) -> int
swap_meal(user_id, old_meal_id, new_entry) -> int      # original kept with status "swapped", replaced_by = new id
today_totals(user_id, day=None) -> {"kcal", "protein_g", "carb_g", "fat_g", "fibre_g"}   # active meals only

# profile dict used everywhere
{"age", "sex", "height_cm", "weight_kg", "activity", "diet_type", "allergens": [...], "conditions": [...],
 "goal", "target_weight_kg"}
# meal slots
["breakfast", "mid_morning", "lunch", "evening", "dinner"]
```

If a real module later differs from a contract, adapt inside the service (never in the member's file) and tell me the difference.

### D2. Temporary providers in Stage 1 — rules

| Service | Stage 1 temporary behaviour | Labelling |
| --- | --- | --- |
| auth, profile, log, activity | In-memory store in `st.session_state` (or a temp dict), cleared on restart. Passwords still hashed (PBKDF2-SHA256 via `hashlib`, salt, ≥ 200,000 iterations, `secrets.compare_digest`) so the code is ready for SQLite | Sidebar footer and System status: "Temporary storage — data is not saved after restart" |
| health | Use my existing `src/health/metrics.py` through the adapter **if** it reproduces the demo numbers in D3; otherwise implement the documented formulas in `temp_health.py` (formulas aren't data, so this is allowed) | System status: "Health: existing module / temporary formulas" |
| recognition | **No predictions.** Scanner runs in "Manual food selection — AI model not connected". A developer-only `UI_PREVIEW_PREDICTIONS` flag in config (default `False`) may show a preview of the result layout; when on, every affected screen shows "Simulated — UI preview only, not a real prediction" and the value can't be saved as AI output | Banner on the scanner |
| nutrition | Only real values may appear. With my approval, copy just the **18 verified IFCT 2017 rows** (and the column header) from the starter's `data/nutrition/foods.csv` into `src/services/temp/fixtures/ifct_verified_sample.csv`, keeping their `source_ref` (IFCT food codes). List the 43 dish names (from the starter's `models/class_names.json`, copied into the same fixtures folder with approval) as foods with **no data yet**. Never invent or estimate values | Source badge "IFCT 2017 value (temporary fixture)"; dishes "Nutrition data not available yet" |
| recommendations | Show the real page layout with the 18 fixture foods using a deliberately simple placeholder rule (e.g. same category, sorted by kcal). Never claim goal-aware intelligence | Notice: "Temporary rule — Member 3's recommendation engine not connected yet" |

Never write temporary or sample content into SQLite. `docs/INTEGRATION_STATUS.md` and the in-app **System status** panel must always show which provider each service uses.

### D3. Demo user and expected numbers (tests must reproduce)

Priya: female, 25 y, 162 cm, 68 kg, light activity, vegetarian, no allergies, no conditions.
BMI 25.9 → Obese (Asian Indian cut-offs) / Overweight (WHO). BMR 1406.5 (≈ 1,407). TDEE ≈ 1933.9.
Weight loss → target **1434** kcal, protein 56.4 g, fat 47.8 g, carbs 194.5 g.
Maintenance → **1934** kcal, fat 64.5 g, carbs 282.0 g. Weight gain → 2234 kcal.

Formulas: BMI = kg/m² (1 dp); Asian Indian categories < 18.5 / 18.5–22.9 / 23.0–24.9 / ≥ 25; WHO < 18.5 / 18.5–24.9 / 25–29.9 / ≥ 30. BMR (Mifflin–St Jeor) = 10W + 6.25H − 5A + s (s = +5 male, −161 female, −78 other). TDEE = BMR × {1.2, 1.375, 1.55, 1.725, 1.9}. Loss = TDEE − 500 but not below max(BMR, 1200 F / 1500 M / 1350 other); maintain = TDEE; gain = TDEE + 300. Protein 0.83 g/kg; fat 30 % of energy ÷ 9; carbs = remainder ÷ 4.
**Safety gate first:** age < 18 → no targets; pregnancy/breastfeeding, eating disorder, diabetes, kidney, heart, other medical condition → no targets, no plan, no swaps, "please consult a doctor or registered dietitian"; BMI < 18.5 with loss → loss blocked, maintenance used with a message. Remaining calories are guidance; never tell users to skip meals.

---

## PART E — UI/UX design (most important)

Design it as if a professional product designer at a real nutrition-tech startup made it: **premium organic wellness — minimal, calm, natural, believable**. Usability comes before decoration. It must not look like a generic Streamlit template or an AI-generated dashboard.

### E1. Banned
Random multicoloured cards; rows of identical KPI tiles with meaningless statistics ("health score", streaks); gradients, glows, glassmorphism; emojis anywhere; oversized headings or buttons; huge hero banners and empty spaces; crowded layouts; excessive rounded pills; heavy shadows; unnecessary animations; blue as a theme colour; default Streamlit radio navigation or default multipage menu; the Streamlit hamburger menu, Deploy button, top decoration bar and footer (hide them); mixed icon styles; tiny or misaligned sidebar links; clip-art, cartoons, AI illustrations or stock "happy people"; fake statistics or misleading health metrics.

### E2. Tokens (define once in `app/theme.py`; no ad-hoc colours)

| Token | Value | Use |
| --- | --- | --- |
| `deep_green` | `#123C2D` | Sidebar background |
| `forest` | `#174D3A` | Primary buttons, links, active indicators, key numbers |
| `sage` | `#3D8062` | Secondary accents, progress fills, chart bars, protein |
| `sage_soft` | `#E9F0E6` | Subtle highlights, selected rows, info notices |
| `cream` | `#FAF8F1` | App background |
| `surface` | `#FFFFFF` | Content panels |
| `ink` | `#1E2B24` | Body text |
| `muted` | `#5F6B63` | Labels, captions (≥ 4.5:1 contrast) |
| `line` | `#E3E6DC` | 1 px borders, dividers |
| `turmeric` | `#C8901E` | Carbohydrates; warnings |
| `terracotta` | `#B9583C` | Fat; destructive actions; errors |
| `olive` | `#7A8B35` | Fibre |

Nutrient colours only for nutrient data, never decoration. Mirror the core colours in `.streamlit/config.toml` (`primaryColor`, `backgroundColor`, `secondaryBackgroundColor`, `textColor`, sidebar colours — verify keys for 1.68).

### E3. Typography
Inter (400/500/600) for all UI and numbers, via one Google Fonts `@import`, falling back to `system-ui, "Segoe UI", sans-serif` offline without breaking layout. Page title 26–28 px/600; section 18 px/600; body 15 px/1.6; labels 13 px/500 `muted`; captions 12.5 px; key numbers 24–32 px/600 with `tabular-nums`. Sentence case everywhere; short plain labels.

### E4. Layout and spacing
8 px scale (8/16/24/32/48). Content max width ≈ 1120 px, left-aligned, 32–40 px side padding. White panels with 1 px `line` border, radius 10 px (inputs/buttons 8 px), shadow at most `0 1px 2px rgba(18,60,45,.05)`. Prefer whitespace and dividers over boxing everything. One primary (forest) button per screen; secondary actions as outline/text buttons. Tables: left-aligned text, right-aligned numbers, units in headers, 1 px row lines. Forms: labels above, helper text below, inline validation, grouped by section titles. Check at 1366×768 and ~400 px wide.

### E5. Navigation
`st.navigation(..., position="hidden")` plus a custom sidebar built with `st.page_link` (verify both). Sidebar: `deep_green` background; wordmark "NutriVision" with a small sage "AI"; groups with small uppercase labels — **Overview** (Dashboard, Today’s diet plan), **Food** (Scan food, Daily log, Smart swaps), **You** (Health profile, Activity, Goals & settings); 15 px labels; one icon family (Streamlit `:material/…:` only); 40 px rows; clear hover; active page = 3 px sage left indicator + slightly lighter background; user name/email and "Log out" at the bottom. Logged-out users see only the sign-in screen.

After login and profile setup, the default destination is Dashboard. Dashboard is the personalised nutritionist home and first shows the user’s target, consumed calories, remaining calories guidance and macro targets.

The primary dashboard action is **View Today’s Diet Plan**. Diet planner is the primary experience for five-slot meal recommendations and inline swapping.

The existing **Smart swaps** page remains available as a secondary supporting page for searching alternatives or swapping a logged meal. Inline swapping in Diet planner is the primary swapping workflow.

The **Scan food** page remains available as a supporting feature for identifying food the user actually ate. It is not the primary post-login or dashboard action.

The Nutrition result page is reached from the scanner flow and is not a sidebar item.

### E6. Components (`app/components.py`, used by every page)
`page_header(title, subtitle=None, action=None)`, `section(title, caption=None)`, `stat(label, value, unit, sub=None)` (typographic, not a coloured tile), `progress_line(label, value, target, color)`, `macro_bar(protein, carb, fat)`, `nutrient_table(nutrients, targets=None)`, `source_badge(food)`, `notice(kind, text)` (info/warning/error in tokens), `temp_badge(text)` (for temporary content), `empty_state(title, text, action)`, `meal_row(meal)`, `stepper(steps, current)`, `disclaimer()`.

### E7. Imagery
Restrained real food photography only where it helps: one panel on sign-in, and the user's own photo on scan/result. Local files in `app/assets/` that I add from free-licence sources, listed in `app/assets/ASSETS.md`. No hot-linking or downloading. Every screen must look complete with no images (calm cream/sage panel with the wordmark instead).

### E8. Copy and messaging
Every page with numbers ends with: *"Educational prototype. Values are estimates, not medical or dietary advice."* Source label next to every nutrition number. Calm, factual microcopy; no hype.

---

## PART F — Pages (Stage 1 builds all; behaviour from the Team Guide page specification + Work Plan)

| # | Page | Must include |
| --- | --- | --- |
| 1 | **Sign in** (Login · Sign up · Forgot password) | Two-column layout; sign in (email, password); create account (name, email, password ≥ 8, confirm, tick "I understand values are estimates"); duplicate-email, wrong-password, short-password messages; forgot password explains admin reset via `scripts/reset_password.py` (no email service) |
| 2 | **Home** | Greeting and date; personalised target summary (target, consumed and remaining, or prompt to complete profile); primary "View Today’s Diet Plan"; direct links to the five-slot plan and profile setup; a compact explanation of the AI nutritionist flow: understand profile, generate a daily plan, review portions and swaps, track actual food; muted status line showing health, nutrition and data providers. Scan food is secondary supporting functionality. |
| 3 | **Health profile** | Age, sex (female/male/other with explanation), height cm, weight kg, activity (5 levels), diet (veg/egg/non-veg), allergies (milk, egg, peanut, tree nut, gluten, soy, fish, shellfish, sesame), health conditions, goal (loss/maintain/gain), optional target weight; results: BMI with both categories, BMR, TDEE, target, macros, rough weeks to target, or safety message; "How this is calculated" expander |
| 4 | **Dashboard** | Consumed vs target as one large number + thin progress line + "remaining (guidance only)"; macros table (eaten, target, %); today's meals by slot; 7-day calorie chart (Altair, sage bars, dashed forest target line); steps today; only one row of top-level numbers; empty states for new users |
| 5 | **Scan food** | Stepper 1 Photo → 2 Confirm → 3 Portion; upload JPG/PNG ≤ 10 MB and optional "Use camera" (`st.camera_input`); verify real image with Pillow, convert RGB; "Recognise food" (or manual-mode banner); confidence text + thin bar + top-3 when a model exists; below `LOW_CONFIDENCE = 0.50` show "Not sure — please choose the food"; searchable food select always available to correct; foods without data marked "no data yet" and not loggable; portion grams (min 1, max 2000, step 5, default typical serving); Small/Medium/Large only for foods with documented serving weights; optional "Recipe details" note (stored with the meal; doesn't change values) → **Calculate** opens Nutrition result |
| 6 | **Nutrition result** | Dish, portion, energy as the main number, nutrient table (kcal, protein, carbs, fat, fibre), source badge, "how calculated" line, meal-slot select (breakfast, mid-morning snack, lunch, evening snack, dinner), **Add to log**, duplicate-save prevention, then success with updated remaining calories and links to Dashboard / Scan another |
| 7 | **Daily log & history** | Date picker; meals by slot; day totals; show-swapped toggle; edit portion (recalculate via nutrition service); delete with confirmation; CSV download |
| 8 | **Diet planner** | Preserve the five meal slots: breakfast, mid-morning, lunch, evening and dinner. Each recommendation shows food name, portion grams, calories, protein, carbohydrates, fat and fibre where verified nutrition data is available; otherwise show "Nutrition data not available yet". Show a source badge for IFCT 2017 or INDB-derived standard-recipe data. Show allergen warnings and relevant verified or unverified-allergen information. Each meal includes an inline "Swap food" action that opens alternatives without leaving the planner. Swap confirmation immediately replaces the meal, recalculates slot totals and recalculates the plan’s daily totals, remaining calories and macro totals. The page may include "Add to log" for a planned meal. Hidden for safety-gated users. Clearly label temporary rule-based Stage 1 recommendations as "Temporary rule — Member 3’s recommendation engine not connected yet"; no goal-aware or clinical intelligence may be claimed. |
| 9 | **Smart swaps** | Retain the separate supporting Smart swaps page for searching a food or choosing a logged meal, reviewing up to three alternatives and comparing nutrient values. The page must use `suggest_swaps(...)`, show kcal difference, advantages, source badge, allergen-not-verified warning and remaining-calorie fit. For a logged meal, confirming a swap uses `swap_meal(...)`, preserves the original as "swapped", and updates Dashboard and Daily log immediately. For a searched food, confirm by adding the selected replacement to a meal slot. Inline swapping in Diet planner is the primary experience; this separate page remains an accessible discovery and logged-meal workflow. Always pass the current profile and remaining calories. |
| 10 | **Activity** | Manual steps per date (0–100,000), edit a day, 7-day chart; note that phone step counting isn't available in a laptop web app and that steps aren't added on top of the activity factor (no double counting) |
| 11 | **Goals & settings** | Goal change with before/after preview → save → goal history → every page recalculates; change password; delete my meal data (typed confirmation); **System status** panel (provider per service, model found?, class list found?, verified/pending food counts) with "Reload data" |

---

## PART G — Phases, tasks and acceptance criteria

Stop after each phase for my approval. Acceptance criteria must be things I can check myself.

### Stage 1 — UI foundation

**Phase 0 — Inspect and protect (no code changes until I approve)**
Tasks: show the repo tree (excluding `.venv`, `.git`, `__pycache__`); `git status`, `git branch`, `git log --oneline -5`; read every existing file and explain each in 1–2 lines; check `.gitignore` covers `.venv/`, `*.db`, `models/*.pt`, `__pycache__/`; run `python -m pytest -q` and `streamlit run app/main.py` and report what happens; list which reference PDFs are present in `docs/reference/`; compare the 8 differing files with the starter versions (summary of differences, no copying); propose a **safety commit** of my untracked work on `member4-Streamlit`; propose the file plan for Stage 1.
Acceptance: I receive the report and file plan; after my approval, `git status` shows a clean tree and `git log` shows the safety commit; nothing else changed.

**Phase 1 — Design system and app shell**
Tasks: `theme.py`, `components.py`, `state.py`, `.streamlit/config.toml`, custom sidebar navigation, route stubs for all 11 pages using the shell and `empty_state`, hidden Streamlit chrome.
Acceptance: every sidebar link opens the right page; active page is highlighted; Dashboard is the default post-login destination after profile setup; the sidebar prioritises Diet planner and keeps Smart swaps and Scan food clearly separated; no default Streamlit menu, footer or Deploy button; no emojis; colours match Part E2; layout correct at 1366×768.

**Phase 2 — Service layer with temporary providers**
Tasks: `src/services/` with contracts, provider selection, temp providers per Part D2, `status.py`, System status panel, `docs/INTEGRATION_STATUS.md`, `tests/test_services_temp.py` (incl. demo-user numbers).
Acceptance: `python -m pytest -q` passes; System status lists every service as "temporary" (or "existing module" for health); no page imports anything from `src/` except `src/services` and `src/config`.

**Phase 3 — Sign in, Home, Health profile**
Acceptance: sign-up, sign-in and sign-out work with clearly labelled temporary storage; duplicate-email, wrong-password and short-password messages appear; Priya’s profile shows BMI 25.9, BMR approximately 1,407, TDEE approximately 1,934, target 1,434 and macros 56.4/47.8/194.5 g; age 16, pregnancy and underweight-loss cases show the correct safety messages; after profile setup, the default first experience is Dashboard with the target summary and "View Today’s Diet Plan" as the primary action.

**Phase 4 — Scan food, Nutrition result, Daily log & history, Dashboard**
Acceptance: manual-mode banner appears; a renamed `.txt` file is rejected; a fixture food such as "Banana (ripe)", 120 g, gives values equal to 1.2 times the verified per-100 g fixture values with the "IFCT 2017 value (temporary fixture)" badge; a dish shows "Nutrition data not available yet" and cannot be logged; portions 0, blank, negative and 5000 are rejected; double-click does not save twice; adding three meals makes the Dashboard total equal their sum; history shows meals by slot; edit and delete work; the Dashboard remains a personalised-target experience rather than a food-scanner landing page.

**Phase 5 — Diet planner, Smart swaps, Activity, Goals & settings**
Acceptance: the Diet planner displays exactly five meal slots and only approved fixture or real nutrition sources; planner and swap areas show the "Temporary rule" notice while Member 3 is unavailable; each meal supports inline swapping without leaving the planner; confirming an inline swap updates the meal, planned slot totals and plan totals immediately; confirming a swap of a logged meal changes the Dashboard total by exactly the kcal difference and preserves the original as "swapped" when Show swapped meals is enabled; the separate Smart swaps page retains search and logged-meal workflows; steps save per date and show on the Dashboard; changing Loss to Maintenance changes the target to 1,934 on every page; no invented nutrition or fake prediction values appear.

**Phase 6 — Stage 1 quality pass**
Tasks: walk every page against Part E; `tests/test_app_smoke.py` with `streamlit.testing.v1.AppTest` (each page renders for logged-in users with and without a profile); update `docs/INTEGRATION_STATUS.md` and `docs/member4_notes.md`.
Acceptance: all tests pass; every page has a header, consistent components, empty states and the disclaimer; the post-profile experience opens on Dashboard; "View Today’s Diet Plan" is prominent; the Diet planner shows five complete slots and inline swap controls; the separate Smart swaps page remains usable; Scan food is clearly a supporting feature; provider status and temporary rules are visible; integration status lists every temporary provider and how to switch it.
➜ **Stage 1 complete. Tell me so I can start Members 1–3 in parallel.**

### Stage 2 — Parallel integration (each step independent; do them in the order modules become available)

For every step: show me the files from the starter folder or the member's branch, compare with what's in my repo, get approval, add only the needed files, switch the provider in config, run tests, update `INTEGRATION_STATUS.md`.

| Step | Connect | Acceptance |
| --- | --- | --- |
| 2.1 | **SQLite persistence (Member 4)** — reconcile my `src/db/database.py` with the starter version; tables `users`, `profiles` (JSON), `meals` (nutrients copied in, `method`, `model_label`, `confidence`, `note`, `status`, `replaced_by`), `goal_history`, `activity` (unique per user/date), `schema_version`; switch auth/profile/log/activity to SQLite; `scripts/reset_password.py`; `tests/test_db.py` | Data survives an app restart; swaps keep history; totals count only active meals; missing/corrupt DB is recreated with a notice, never a stack trace |
| 2.2 | **Health module (Member 3)** — reconcile `src/health/metrics.py` with Member 3's version | Demo numbers unchanged; safety-gate tests pass |
| 2.3 | **Nutrition data and lookup (Member 3)** — `data/nutrition/*.csv`, `src/nutrition/` | Fixture removed from use; verified dishes show "Standard recipe estimate (INDB, based on IFCT 2017)"; pending ones still say not available; every model class has a mapping or a clear message |
| 2.4 | **Class list and transforms (Member 1)** — `models/class_names.json`, `src/data/transforms.py` | 43 dishes listed; transforms identical to the training notebook |
| 2.5 | **Model (Member 2)** — `src/classification/predict.py`, `models/best_model.pt` placed manually (not in Git) | "AI model connected" in status; demo images get real predictions with confidence and top-3; low confidence asks the user; removing the file returns to manual mode without crashing |
| 2.6 | **Planner and swaps (Member 3)** — `src/recommend/` | Temporary-rule notices gone; peanut allergy hides peanut foods with a message; goal change changes plan and swap ranking |

### Stage 3 — Final integration, testing and demo

Tasks: remove or disable all temporary providers for the demo (keep the manual fallback for a missing model); run the **Team Guide testing checklist (17 rows)** and the **Work Plan checklist** (supported image; unsupported image doesn't get a confident invented label; low-confidence correction; every class mapped or "unavailable"; formula vs hand calculation; zero/negative/blank/huge portions; totals after several meals; no duplicate saves; manual steps and dates; missing model/CSV/DB handled); `scripts/reset_demo.py` (fresh DB + demo user `priya@demo.com` / `demo1234`, no fake meals); README (setup assuming venv exists, run, tests, integration, where to put `best_model.pt`, data sources and licences, team roles, real results only, limitations, disclaimer); rehearse the Team Guide live demo script; final report and PR into `main`.
Acceptance: every checklist row passes with evidence; the demo script runs start to finish on a fresh database; `docs/INTEGRATION_STATUS.md` shows every service on its real provider (or an honest, labelled fallback); nothing claims accuracy or values that weren't produced by the real modules.

---

**Start now with Phase 0. Do not create, edit, copy or delete any file until I approve your Phase 0 report.**