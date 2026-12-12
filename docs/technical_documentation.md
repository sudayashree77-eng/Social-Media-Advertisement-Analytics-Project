# Technical Documentation — Social Media Advertisement Analytics

**Project:** Social Media Advertisement Analytics  
**Version:** 1.0  
**Stack:** Python 3.14, Pandas, NumPy, Matplotlib, Seaborn, Flask, HTML5/CSS3/JavaScript, Chart.js  

---

## 1. System Architecture

The platform separates batch analytical processing (`src/`) from interactive dashboard serving (`app.py`):

```text
dataset/Users/users.csv (Read-Only Raw Source, 10,000 rows)
        │
        ├──▶ src/data_profiling.py   ──▶ data/processed/data_audit_report.json
        │                            ──▶ docs/dataset_understanding.md
        │
        ├──▶ src/data_cleaning.py    ──▶ data/processed/users_cleaned.csv
        │                            ──▶ data/processed/user_interests_exploded.csv
        │                            ──▶ data/processed/users_features.csv
        │
        ├──▶ src/eda_analysis.py     ──▶ data/processed/eda_summary.json
        │                            ──▶ reports/figures/01..06_*.png
        │
        └──▶ src/segmentation.py     ──▶ data/processed/users_segmented.csv
                                     ──▶ data/processed/segment_profiles.json
                                     ──▶ reports/figures/07..08_*.png
                                              │
                                              ▼
                                       app.py (Flask REST API)
                                              │
                                              ▼
                          templates/index.html + static/js/dashboard.js (Chart.js)
```

---

## 2. Repository Structure

| Path | Purpose |
| :--- | :--- |
| `dataset/Users/users.csv` | Raw 10,000-row user profile dataset (kept strictly read-only) |
| `business/BRD.md` | Complete Business Requirement Document (13-part documentation, 12 verified problems, requirements table) |
| `business/project_milestones.md` | 8-milestone execution tracker with objectives, tasks, deliverables, and completion criteria |
| `src/config.py` | Shared paths, schema constants, age-group ordering, macro-region mapping, and `get_interest_columns` helper |
| `src/data_profiling.py` | Automated schema, data quality, duplicate ID, scientific-notation, and distribution audit |
| `src/data_cleaning.py` | Surrogate primary key generation, compliance flagging, interest normalization, and one-hot encoding |
| `src/eda_analysis.py` | Statistical summaries, interest co-occurrence/lift analysis, and 6 Matplotlib/Seaborn figures |
| `src/segmentation.py` | NumPy K-Means++ clustering, Elbow & Silhouette evaluation, SVD PCA projection, and persona playbooks |
| `src/run_pipeline.py` | Single entry point executing all four analytical stages sequentially |
| `data/processed/` | Cleaned, exploded, feature-engineered, and segmented CSV/JSON artifacts |
| `notebooks/social_media_ad_analytics.ipynb` | Reproducible Jupyter Notebook covering profiling, cleaning, EDA, and segmentation |
| `app.py` | Flask application serving the interactive dashboard and Pandas-backed REST API |
| `templates/index.html` | Responsive 6-tab HTML5 dashboard UI |
| `static/css/style.css` | Modern analytical theme styling |
| `static/js/dashboard.js` | Chart.js rendering, multi-filter state management, and Audience Builder simulator |
| `reports/figures/` | 8 high-resolution PNG visualizations (180 DPI) |
| `reports/business_insights_report.md` | Executive summary and data-backed marketing recommendations |
| `docs/dataset_understanding.md` | Raw schema dictionary and verified data quality audit |
| `docs/technical_documentation.md` | System architecture, data dictionary, API reference, and deployment guide |

---

## 3. Data Pipeline & Feature Dictionary

### 3.1 Ingestion & Key Protection
- All CSV reads enforce `dtype={"user_id": str}` so the 302 hex IDs matching `\d+e\d+` (e.g., `141e5`, `9e830`) are never coerced to floating-point scientific notation.
- Because 50 `user_id` values collide across distinct demographic profiles (9,950 unique `user_id`s across 10,000 rows), `data_cleaning.py` generates a unique surrogate primary key `record_id` (`REC_00001`–`REC_10000`) and preserves `is_duplicate_user_id` + `user_id_occurrence` audit flags.

### 3.2 Engineered Columns (`users_segmented.csv`)
| Column | Type | Description |
| :--- | :--- | :--- |
| `record_id` | String | Unique surrogate key (`REC_00001`–`REC_10000`) |
| `user_id` | String | Original 5-char hex user identifier preserved as text |
| `is_duplicate_user_id` | Boolean | `True` for the 100 rows sharing one of 50 collided `user_id`s |
| `user_id_occurrence` | Integer | Occurrence index (`1` or `2`) per `user_id` |
| `is_sci_notation_risk` | Boolean | `True` if `user_id` matches `^\d+e\d+$` (302 rows) |
| `is_minor` | Boolean | `True` when `user_age < 18` (889 rows in `16-17` cohort) |
| `life_stage` | Categorical | Human-readable age stage (`Teen (16-17)` through `Mature (55-65)`) |
| `macro_region` | Categorical | `North America`, `Europe`, `Asia-Pacific`, or `Latin America` |
| `interest_count` | Integer | Count of listed interests per user (`1`, `2`, or `3`) |
| `interests_normalized` | String | Lowercased, sorted, comma-separated canonical interest string |
| `interest_<tag>` | Integer (0/1) | 13 binary one-hot encoded indicators (`art` through `travel`) |
| `segment_id` | Integer | Zero-based K-Means cluster index |
| `segment_name` | String | Descriptive marketing persona assigned from cluster centroid & lift |

---

## 4. Segmentation Methodology

1. **Feature Matrix:** Standardized (`z-score`) `[user_age]` combined with the 13 binary `interest_*` columns (`14` total features across `10,000` profiles).
2. **Algorithm:** Custom vectorized NumPy **K-Means++** initialization with Lloyd's iterative refinement (`n_init=20`, `random_state=42`).
3. **Model Selection:** Evaluated $K \in \{3, 4, 5, 6, 7, 8, 9\}$ via Inertia (Elbow method) and Silhouette Score (computed on a deterministic 3,000-row sample), selecting the optimal $K \in [5, 7]$.
4. **Visualization:** 2D projection via SVD-based Principal Component Analysis (PCA) alongside a Segment-by-Interest Lift Heatmap (`cluster_rate / global_rate`).

---

## 5. Flask REST API Reference

| Method & Endpoint | Query / Body Parameters | Response Description |
| :--- | :--- | :--- |
| `GET /` | — | Renders `templates/index.html` |
| `GET /api/filters` | — | Lists countries, genders, age groups, interests, and segment names |
| `GET /api/dashboard` | `country`, `gender`, `age_group`, `interest`, `segment`, `exclude_minors` | Returns filtered KPIs, demographic breakdowns, country metrics, interest frequencies, top co-occurrences, segment distributions, and audit metadata |
| `POST /api/audience-builder` | JSON `{countries, genders, age_groups, interests, interest_mode, exclude_minors}` | Computes reachable user count, database share %, avg age, dominant segments, top co-occurring interests, and campaign recommendation |
| `GET /api/export` | Same query filters as `/api/dashboard` | Streams `filtered_target_audience.csv` |
| `GET /figures/<filename>` | — | Serves static PNG charts from `reports/figures/` |

---

## 6. Setup & Execution Guide

### 6.1 Environment Setup
```powershell
venv\Scripts\python.exe -m pip install -r requirement.txt
```

### 6.2 Run Full Analytics Pipeline
```powershell
venv\Scripts\python.exe -m src.run_pipeline
```

### 6.3 Launch Interactive Dashboard
```powershell
venv\Scripts\python.exe app.py
```
Then open `http://127.0.0.1:5000` in your browser.
