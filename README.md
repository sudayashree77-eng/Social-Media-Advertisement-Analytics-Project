# Social Media Advertisement Analytics

An end-to-end **Marketing & Customer Segmentation Analytics** platform built with **Python, Pandas, NumPy, Matplotlib, Seaborn, Flask, HTML, CSS, JavaScript, and Chart.js** on the 10,000-record `dataset/Users/users.csv` audience dataset.

---

## Key Capabilities
- **Business Requirement Analysis & Milestones (`business/`):** Complete BRD, dataset-verified business problems, prioritized requirements table, and 13-milestone execution tracker.
- **Automated Dataset Profiling (`src/data_profiling.py`):** Audits schema integrity, missing values (0), age-group consistency (0 mismatches), 50 `user_id` hex collisions, 302 scientific-notation risk IDs, and 889 under-18 minor records.
- **Data Cleaning & Feature Engineering (`src/data_cleaning.py`):** Generates unique surrogate `record_id`s, preserves string `user_id`s, flags compliance (`is_minor`), maps 10 countries into 4 macro-regions, explodes multi-label `interests` (`19,934` rows), and one-hot encodes all 13 interest categories.
- **Exploratory Data Analysis (`src/eda_analysis.py`):** Computes demographic, geographic, and 13×13 interest co-occurrence analytics and saves 6 Matplotlib/Seaborn visualizations to `reports/figures/`.
- **Customer Segmentation (`src/segmentation.py`):** Evaluates K-Means++ clustering (`K=3..9`) with Elbow and Silhouette metrics, fits `K=7` actionable marketing personas, generates SVD PCA & lift visualizations, and exports playbooks.
- **Interactive Web Dashboard (`app.py`):** Flask + Chart.js dashboard featuring global multi-dimensional filters, Under-18 Compliance toggle, live Audience Builder simulator, static EDA figure gallery, and one-click CSV export.
- **Jupyter Notebook & Documentation (`notebooks/`, `docs/`, `reports/`):** Reproducible notebook, data dictionary, API reference, and executive insights report.

---

## Quick Start

### 1. Install Dependencies
```powershell
venv\Scripts\python.exe -m pip install -r requirement.txt
```

### 2. Run the Full Analytics Pipeline
```powershell
venv\Scripts\python.exe -m src.run_pipeline
```

### 3. Launch the Interactive Dashboard
```powershell
venv\Scripts\python.exe app.py
```
Open `http://127.0.0.1:5000` in your browser.
