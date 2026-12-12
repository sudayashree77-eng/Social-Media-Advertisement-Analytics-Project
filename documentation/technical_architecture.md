# Technical Architecture Document — Social Media Advertisement Analytics

## 1. Overall System Architecture
The application uses a **two-tier analytical web architecture** combining an offline Python/Pandas ETL, EDA, and segmentation pipeline with a lightweight Flask REST API (`app.py`) serving a responsive Chart.js dashboard (`templates/` and `static/`).

```text
+-------------------------------------------------------------------------+
|                  PRESENTATION LAYER (templates/ + static/)              |
|  index.html  |  css/style.css  |  js/dashboard.js (Chart.js)               |
+-------------------------------------------------------------------------+
                                   ▲  HTTP / JSON & CSV
                                   ▼
+-------------------------------------------------------------------------+
|                       API & SERVING LAYER (app.py)                      |
|  Flask Server  |  In-Memory Pandas Filter Engine  |  /api/* & /export   |
+-------------------------------------------------------------------------+
                                   ▲  Reads Cleaned CSV
                                   ▼
+-------------------------------------------------------------------------+
|                    DATA PROCESSING & STORAGE (src/ + data/)            |
|  profiling | cleaning | EDA | segmentation | processed/*.csv & json      |
+-------------------------------------------------------------------------+
                                   ▲  Read-Only Raw CSV
                                   ▼
+-------------------------------------------------------------------------+
|                       RAW DATA SOURCE (dataset/Users/)                  |
|                              users.csv                                  |
+-------------------------------------------------------------------------+
```

---

## 2. Technology Stack

| Layer | Technologies Used | Purpose |
| :--- | :--- | :--- |
| **Data Processing & Manipulation** | Python 3.14, Pandas 3.1.2, NumPy 2.5.5 | Ingestion, cleaning, standardization, one-hot encoding, segmentation, and aggregation |
| **Backend Web Framework** | Flask 3.1.3, Werkzeug 3.1.9 | Serving frontend files, REST API endpoints, and dynamic CSV streaming |
| **Frontend UI** | HTML5, CSS3 (Grid/Flexbox), Vanilla ES6 JavaScript | Responsive multi-filter layout, live search, and interactive SVG map |
| **Data Visualization** | Chart.js 4.4.3 (plus Matplotlib 3.11 & Seaborn 0.13 in `src/`) | Pie, Bar, Stacked Bar, Horizontal Bar, Doughnut, and Geographic visualizations |
| **Documentation & Notebooks** | Markdown, Mermaid, Jupyter (`nbformat`) | BRD, Milestones, EDA Report, Function/Connectivity/DFD Docs, and Notebook |

---

## 3. Module Breakdown

### 3.1 `backend/` Modules
- **`backend/preprocessing.py`:** Modular 7-step preprocessing pipeline with reusable functions (`load_dataset`, `inspect_dataset`, `understand_dataset`, `audit_missing_and_duplicates`, `handle_missing_values`, `validate_age_and_invalid_records`, `standardize_text_fields`, `validate_and_fix_age_groups`, `engineer_features_and_split_interests`, `validate_cleaned_dataset`, `export_cleaned_data`).
- **`backend/eda.py`:** Implements the 11 required marketing analyses and exports structured JSON (`backend/output/eda_analysis_results.json`).
- **`backend/app.py`:** Secondary Flask implementation for the cleaned dataset. The active root dashboard server is `app.py`.

### 3.2 Active Root Dashboard Modules
- **`app.py`:** Loads `users_segmented.csv`, audit JSON, EDA summary, and segment profiles; serves HTML and `/api/*` JSON/CSV endpoints.
- **`templates/index.html`:** Semantic dashboard structure with header, filters, KPIs, tabs, charts, audience builder, and audit gallery.
- **`static/css/style.css`:** Responsive CSS variables, card layouts, grid breakpoints, and mobile styling.
- **`static/js/dashboard.js`:** Fetches `/api/filters`, `/api/dashboard`, `/api/audience-builder`, renders Chart.js instances, and triggers CSV export.

### 3.3 `documentation/` & `business/`
- **`business/`:** `BRD.md`, `project_milestones.md`
- **`documentation/`:** `data_analysis_report.md`, `function_level_documentation.md`, `data_connectivity.md`, `data_flow.md`, `technical_architecture.md`

---

## 4. Data Storage Design
- **Raw Layer (`dataset/Users/users.csv`):** 10,000 rows × 7 columns; untouched source of truth.
- **Processed Layer (`backend/output/cleaned_social_media_advertisement.csv`):** 10,000 rows × 35 columns including `record_id`, `user_id_excel_safe`, `is_sci_notation_risk`, `is_duplicate_user_id`, `is_minor`, `macro_region`, `age_tier`, `interest_count`, `primary_interest`, `secondary_interest`, `tertiary_interest`, 13 binary `interest_*` columns, and `customer_segment`.
- **Analytics Layer (`backend/output/*.json`):** Precomputed quality validation and EDA summaries for auditing and reporting.

---

## 5. Execution Commands

```powershell
# 1. Run backend preprocessing (exports cleaned CSV + quality JSON)
venv\Scripts\python.exe -m backend.preprocessing

# 2. Run exploratory data analysis (11 analyses)
venv\Scripts\python.exe -m backend.eda

# 3. Start the active interactive dashboard server
venv\Scripts\python.exe app.py
```
Open `http://127.0.0.1:5000` in a browser.
