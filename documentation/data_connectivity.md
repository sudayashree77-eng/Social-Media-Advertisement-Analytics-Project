# Data Connectivity Document — Social Media Advertisement Analytics

## 1. Dataset Source
- **Raw Source File:** `dataset/Users/users.csv`
- **Format:** UTF-8 Comma-Separated Values (CSV), 10,000 user records × 7 columns (`user_id`, `user_gender`, `user_age`, `age_group`, `country`, `location`, `interests`).
- **Access Policy:** Strictly read-only. No preprocessing script modifies `users.csv` in place.

---

## 2. CSV Loading & Safe Ingestion
- **Module:** `backend/preprocessing.py` (`load_dataset`)
- **Ingestion Rules:**
  - `dtype={"user_id": str}` enforces string parsing on `user_id` so the 302 hex identifiers matching `\d+e\d+` (e.g., `141e5`, `9e830`) are never coerced to IEEE-754 floats.
  - `keep_default_na=False` prevents legitimate string literals from silently becoming `NaN` before explicit blank checks.

---

## 3. Backend Processing
1. **Batch Preprocessing (`backend/preprocessing.py`):**
   - Executes Steps 1–7 (Loading, Understanding, Cleaning, Standardization, Manipulation, Validation, Export).
   - Resolves 50 `user_id` collisions by generating surrogate `record_id` (`REC_00001`–`REC_10000`) while retaining original `user_id`, `is_duplicate_user_id`, and `user_id_excel_safe`.
   - Splits multi-valued `interests` into `primary_interest`, `secondary_interest`, `tertiary_interest`, and 13 binary `interest_*` columns, and assigns `customer_segment`.
2. **Exploratory Analysis (`backend/eda.py`):**
   - Reads the cleaned CSV and calculates all 11 EDA metrics (demographics, geo distributions, cross-tabs, interest co-occurrence, and segments).

---

## 4. Processed Dataset Storage
| Artifact | Location | Purpose |
| :--- | :--- | :--- |
| Cleaned Analytical Dataset | `backend/output/cleaned_social_media_advertisement.csv` | Primary data source for EDA and the live Flask API (`10,000` rows × `35` cols) |
| Preprocessing Audit Summary | `backend/output/preprocessing_summary.json` | Step-by-step data quality metrics and validation assertions |
| EDA Results | `backend/output/eda_analysis_results.json` | Structured JSON output of all 11 exploratory analyses |
| Segmented Dataset | `data/processed/users_segmented.csv` | Primary live-dashboard source after M8 segmentation |
| Segment Profiles | `data/processed/segment_profiles.json` | Selected K, evaluation metrics, persona names, summaries, and playbooks |
| EDA Summary | `data/processed/eda_summary.json` | Precomputed summary used by the root Flask dashboard |
| Data Audit | `data/processed/data_audit_report.json` | Raw data-quality and compliance audit |

---

## 5. Frontend Data Access & Connectivity Approach
- **Selected Approach:** **Dynamic REST API via the root Flask application (`app.py`)** serving `templates/index.html` and `static/` assets on the same origin (`http://127.0.0.1:5000`).
- **Why API over Static-Only JSON:** With 7,706 unique `location` values and 6 simultaneous filters + free-text search, computing dynamic cross-tabs, KPIs, and CSV exports server-side in Pandas avoids shipping multi-megabyte raw JSON arrays to the browser and ensures every metric matches the cleaned CSV identically.
- **API Endpoints:**
  - `GET /` — Serves `templates/index.html`
  - `GET /api/filters` — Supplies dropdown options and top 200 location autocomplete entries
  - `GET /api/dashboard` — Accepts `country`, `gender`, `age_group`, `interest`, `segment`, and `exclude_minors`; returns KPIs, demographic, geography, interest, and segment datasets
  - `POST /api/audience-builder` — Accepts country, gender, age-group, interest, interest-mode, and minor-exclusion selections; returns reachable audience estimates
  - `GET /api/export` — Streams filtered records as `filtered_social_media_advertisement.csv`
  - `GET /figures/<filename>` — Serves static EDA and segmentation images

---

## 6. Data Exchange Format
- **API Payloads:** `application/json` (UTF-8), structured into `dataset_info`, `kpis`, `charts`, `segments`, and `records`.
- **File Downloads:**
  - Filtered dataset export: `text/csv` (`Content-Disposition: attachment`)
  - Analytical snapshot export (client-side): `application/json` (`social_media_ad_analytics_report.json`)

---

## 7. Error Handling
- **Missing Cleaned File:** `load_cleaned_dataframe()` in `backend/app.py` raises `FileNotFoundError` instructing the operator to run `python -m backend.preprocessing`.
- **Zero-Match Filter Intersections:** `/api/dashboard` detects `len(sub) == 0` and returns valid zeroed KPI objects and empty arrays so Chart.js updates cleanly without `NaN` or runtime exceptions.
- **Frontend Network Failures:** `initializeFilters()` and `refreshDashboard()` check `response.ok` and throw descriptive errors; `renderChart()` destroys prior `Chart` instances before re-rendering.

---

## 8. Data Refresh Process
When a new version of `dataset/Users/users.csv` arrives:
1. Run `venv\Scripts\python.exe -m backend.preprocessing` to regenerate `cleaned_social_media_advertisement.csv`.
2. Run `venv\Scripts\python.exe -m backend.eda` to update `eda_analysis_results.json`.
3. Re-run `venv\Scripts\python.exe -m src.segmentation` and regenerate `data/processed/users_segmented.csv` and `data/processed/segment_profiles.json`.
4. Restart `venv\Scripts\python.exe app.py` to reload the processed datasets and segmented profiles into memory.
