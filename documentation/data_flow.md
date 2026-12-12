# Data Flow Document — Social Media Advertisement Analytics

## 1. Level 0 Data Flow Diagram (Context Diagram)

```mermaid
flowchart LR
    RawCSV["Raw Dataset<br/>(dataset/Users/users.csv)"] -->|"User Profile Records"| System["Social Media Advertisement<br/>Analytics System (0)"]
    Marketer["Marketing Analyst /<br/>Media Buyer"] -->|"Filter Selections & Search"| System
    System -->|"Interactive KPIs, 7 Charts,<br/>Geo Map & Segments"| Marketer
    System -->|"Cleaned CSV & JSON Reports"| Reports["Analytics Outputs &<br/>Documentation"]
```

---

## 2. Level 1 Data Flow Diagram

```mermaid
flowchart TD
    D1[("D1: users.csv<br/>(Raw CSV, 10k rows)")] --> P1["1.0 Data Ingestion &<br/>Cleaning (preprocessing.py)"]
    P1 -->|"Cleaned 35-col CSV"| D2[("D2: cleaned_social_media_<br/>advertisement.csv")]
    P1 -->|"Quality Metrics"| D3[("D3: preprocessing_<br/>summary.json")]
    D2 --> P2["2.0 Exploratory Analysis<br/>(eda.py)"]
    P2 -->|"11 EDA Tables"| D4[("D4: eda_analysis_<br/>results.json")]
    D2 --> P3["3.0 Segmentation<br/>(src/segmentation.py)"]
    P3 -->|"Segmented 30-col CSV + Profiles"| D5[("D5: users_segmented.csv<br/>segment_profiles.json")]
    D5 --> P4["4.0 Root Flask API<br/>(app.py)"]
    User["Marketing User<br/>(Browser UI)"] -->|"Filter / Builder Query"| P5["5.0 Interactive Dashboard<br/>(templates/index.html + static/js/dashboard.js)"]
    P5 -->|"GET /api/filters<br/>GET /api/dashboard"| P4
    P5 -->|"POST /api/audience-builder"| P4
    P4 -->|"JSON KPIs & Chart Data"| P5
    User -->|"Click Export CSV"| P4
    P4 -->|"Filtered CSV Download"| User
```

---

## 3. Detailed Preprocessing Workflow (`backend/preprocessing.py`)

```mermaid
flowchart TD
    S1["Step 1: Load & Inspect<br/>dtype={'user_id': str}, head/tail 10, shape, dtypes"] --> S2["Step 2: Data Understanding<br/>describe(), unique counts, age vs age_group, interest tags"]
    S2 --> S3["Step 3: Data Cleaning<br/>Check nulls (0), full dups (0), 50 user_id collisions, age bounds"]
    S3 --> S4["Step 4: Standardization<br/>Trim spaces, canonical gender/country, title location, lowercase interests"]
    S4 --> S5["Step 5: Manipulation<br/>Surrogate record_id, sci-notation flag, split interests, 13 one-hot cols, segments"]
    S5 --> S6["Step 6: Validation<br/>Assert 0 nulls, unique record_id, one-hot sum == interest_count"]
    S6 --> S7["Step 7: Export<br/>cleaned_social_media_advertisement.csv + preprocessing_summary.json"]
```

---

## 4. Backend-to-Frontend Data Flow

1. **Server Startup:** `backend/app.py` calls `load_cleaned_dataframe()` to load `backend/output/cleaned_social_media_advertisement.csv` into an in-memory Pandas DataFrame (`DF_CLEAN`).
2. **Initial Page Load:** Browser requests `GET /`; Flask serves `frontend/index.html`, `css/styles.css`, and `js/dashboard.js`.
3. **Filter Hydration:** `initializeFilters()` requests `GET /api/filters`; Flask returns unique genders, ordered age groups, sorted countries, top 200 locations, and 13 interests.
4. **Live Query Execution:** `refreshDashboard()` builds query parameters (`gender`, `age_group`, `country`, `location`, `interest`, `search`) and calls `GET /api/dashboard`.
5. **Server-Side Aggregation:** `apply_dashboard_filters()` slices `DF_CLEAN`, computes the 6 KPIs, 7 chart datasets, segment counts, and top 30 records, and returns JSON.
6. **Export Flow:** Clicking **Export Filtered CSV** triggers `GET /api/export` with active filter parameters, streaming a filtered CSV download.

---

## 5. Dashboard Visualization Flow (`frontend/js/dashboard.js`)

```mermaid
flowchart LR
    API["JSON Response<br/>(/api/dashboard)"] --> KPI["updateHeaderAndKPIs()<br/>6 KPI Cards + Filter Summary"]
    API --> C1["genderPieChart<br/>(Pie)"]
    API --> C2["ageGroupBarChart<br/>(Bar)"]
    API --> C3["genderAgeStackedChart<br/>(Stacked Bar)"]
    API --> C4["interestsHorizontalBarChart<br/>(Horizontal Bar)"]
    API --> C5["interestsDoughnutChart<br/>(Doughnut)"]
    API --> C6["countryBarChart<br/>(Bar)"]
    API --> C7["renderGeographicMap()<br/>(Interactive SVG Geo Map)"]
    API --> SEG["updateSegments()<br/>5 Segment Cards"]
    API --> TBL["updateRecordsTable()<br/>Top 30 Records"]
    C1 & C4 & C6 & C7 -->|"Click Element to Filter"| Filter["Update Filter Control &<br/>Re-run refreshDashboard()"]
```
