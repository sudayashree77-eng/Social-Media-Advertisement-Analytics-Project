# Function-Level Documentation (Python & JavaScript)

This document details every key Python function (`backend/preprocessing.py`, `backend/eda.py`, `backend/app.py`) and JavaScript function (`frontend/js/dashboard.js`).

---

## Part A: Python Backend Functions (`backend/preprocessing.py`)

### 1. `load_dataset`
- **Purpose:** Safely load the raw CSV file from disk into a Pandas DataFrame.
- **Description:** Reads `dataset/Users/users.csv` with explicit `str` typing on `user_id` and disables default NA coercion (`keep_default_na=False`) so hex IDs like `141e5` are not converted into floats.
- **Input Parameters:** `filepath: Path | str = RAW_CSV_PATH`
- **Return Value:** `pd.DataFrame` containing the loaded dataset.
- **Processing Logic:** Verifies file existence, executes `pd.read_csv(path, dtype={"user_id": str}, keep_default_na=False)`, and verifies the resulting DataFrame is non-empty.
- **Error Handling:** Raises `FileNotFoundError` if `filepath` does not exist; raises `ValueError` if the DataFrame is empty.
- **Example Usage:**
  ```python
  df_raw = load_dataset("dataset/Users/users.csv")
  ```

### 2. `inspect_dataset`
- **Purpose:** Perform Step 1 initial structural inspection of the raw dataset.
- **Description:** Captures row/column shape, column names, dtypes, first 10 records, and last 10 records, printing a structured summary.
- **Input Parameters:** `df: pd.DataFrame`
- **Return Value:** `dict[str, Any]` containing `rows`, `columns`, `column_names`, `dtypes`, `head_10`, and `tail_10`.
- **Processing Logic:** Reads `df.shape`, `df.columns`, `df.dtypes`, `df.head(10)`, and `df.tail(10)`.
- **Error Handling:** Assumes a valid DataFrame from `load_dataset`; casts NumPy integers to native Python `int` for JSON safety.
- **Example Usage:**
  ```python
  inspection = inspect_dataset(df_raw)
  ```

### 3. `understand_dataset`
- **Purpose:** Execute Step 2 exploratory data understanding on raw fields.
- **Description:** Computes numeric age summary statistics, unique counts, category frequencies, age-to-`age_group` min/max/mean verification, and distinct interest tag counts.
- **Input Parameters:** `df: pd.DataFrame`
- **Return Value:** `dict[str, Any]` containing descriptive stats and distributions.
- **Processing Logic:** Coerces `user_age` numerically, runs `.groupby("age_group")`, and splits comma-separated `interests` strings into a flat tag Series.
- **Error Handling:** Uses `errors="coerce"` on `user_age` to prevent crashes on malformed strings.
- **Example Usage:**
  ```python
  understanding = understand_dataset(df_raw)
  ```

### 4. `audit_missing_and_duplicates`
- **Purpose:** Quantify missing/blank values, full-row duplicates, and `user_id` collisions.
- **Description:** Scans every column for nulls or whitespace-only strings, checks `df.duplicated()`, and inspects collided `user_id` rows.
- **Input Parameters:** `df: pd.DataFrame`
- **Return Value:** `dict[str, Any]` with missing cell counts, duplicate counts, and sample collided `user_id` records.
- **Processing Logic:** Evaluates `df[col].isna() | (df[col].astype(str).str.strip() == "")` and `value_counts()` on `user_id`.
- **Error Handling:** Guards against empty collision lists before indexing `collided_ids.index[0]`.
- **Example Usage:**
  ```python
  audit = audit_missing_and_duplicates(df_raw)
  ```

### 5. `handle_missing_values`
- **Purpose:** Impute or normalize any null/blank values safely.
- **Description:** Returns a copy of the DataFrame where numeric `user_age` nulls are median-imputed and categorical blanks are filled with `"Unknown"`.
- **Input Parameters:** `df: pd.DataFrame`
- **Return Value:** `pd.DataFrame` without null or blank cells.
- **Processing Logic:** Iterates columns; handles `user_age` numerically and string columns via boolean blank masks.
- **Error Handling:** Uses `.copy()` to avoid mutating the caller's DataFrame; safely coerces age via `errors="coerce"`.
- **Example Usage:**
  ```python
  df_no_nulls = handle_missing_values(df_raw)
  ```

### 6. `validate_age_and_invalid_records`
- **Purpose:** Enforce valid numeric age bounds (`13 <= user_age <= 100`).
- **Description:** Flags out-of-range or non-numeric age entries via `is_invalid_record` and replaces invalid ages with the valid median.
- **Input Parameters:** `df: pd.DataFrame`
- **Return Value:** `tuple[pd.DataFrame, dict[str, int]]` (updated DataFrame and invalid count dictionary).
- **Processing Logic:** Converts `user_age` with `pd.to_numeric`, builds a boolean mask for `< 13` or `> 100` or `NaN`, and casts clean ages to `int`.
- **Error Handling:** Computes median strictly from `~invalid_age_mask` so invalid values do not skew imputation.
- **Example Usage:**
  ```python
  df_valid, age_stats = validate_age_and_invalid_records(df_no_nulls)
  ```

### 7. `standardize_text_fields`
- **Purpose:** Normalize spacing, casing, country/gender labels, and interest tags.
- **Description:** Strips extra whitespace across text columns, maps `user_gender` and `country` via canonical dictionaries, title-cases `location`, and lowercases/sorts/deduplicates `interests` (applying verified spelling corrections only).
- **Input Parameters:** `df: pd.DataFrame`
- **Return Value:** `pd.DataFrame` with standardized string columns and `interests_raw` backup.
- **Processing Logic:** Applies `_clean_whitespace`, `GENDER_CANONICAL_MAP`, `COUNTRY_CANONICAL_MAP`, and `INTEREST_SPELLING_MAP`.
- **Error Handling:** Falls back to `.title()` for unmapped countries/genders and preserves unrecognized interest tokens rather than dropping data.
- **Example Usage:**
  ```python
  df_std = standardize_text_fields(df_valid)
  ```

### 8. `validate_and_fix_age_groups`
- **Purpose:** Verify and repair `age_group` consistency against `user_age`.
- **Description:** Checks each record's `user_age` against `AGE_GROUP_BOUNDS`; counts and corrects any out-of-bracket labels.
- **Input Parameters:** `df: pd.DataFrame`
- **Return Value:** `tuple[pd.DataFrame, int]` (updated DataFrame and mismatch count).
- **Processing Logic:** Iterates `(user_age, age_group)` pairs and recalculates bracket when mismatched.
- **Error Handling:** Returns `"Other"` if an age ever falls outside defined bounds.
- **Example Usage:**
  ```python
  df_ag, mismatches = validate_and_fix_age_groups(df_std)
  ```

### 9. `engineer_features_and_split_interests`
- **Purpose:** Execute Step 5 manipulation, key preservation, interest splitting, and segmentation.
- **Description:** Generates surrogate `record_id`, preserves `user_id` alongside `user_id_excel_safe` and `is_sci_notation_risk`, flags `is_duplicate_user_id` and `is_minor`, maps `macro_region` and `age_tier`, splits `interests` into `primary_interest`/`secondary_interest`/`tertiary_interest` plus 13 one-hot `interest_*` columns, and assigns `customer_segment`.
- **Input Parameters:** `df: pd.DataFrame`
- **Return Value:** `pd.DataFrame` (35-column analytical table).
- **Processing Logic:** Vectorized regex matching, `groupby("user_id").cumcount()`, `pd.cut`, and multi-label one-hot encoding.
- **Error Handling:** Uses safe list-length checks (`if len(t) > 1 else "none"`) for users with fewer than 3 interests.
- **Example Usage:**
  ```python
  df_clean = engineer_features_and_split_interests(df_ag)
  ```

### 10. `validate_cleaned_dataset`
- **Purpose:** Execute Step 6 post-cleaning assertions and quality comparison.
- **Description:** Confirms zero nulls, zero blank strings, unique `record_id`, valid age bounds, and exact parity between `interest_count` and the sum of the 13 binary `interest_*` columns.
- **Input Parameters:** `df_raw: pd.DataFrame, df_clean: pd.DataFrame`
- **Return Value:** `dict[str, Any]` containing shape comparisons and quality metrics.
- **Processing Logic:** Runs assertions across structural and mathematical invariants.
- **Error Handling:** Raises `AssertionError` with descriptive failure messages if any invariant breaks.
- **Example Usage:**
  ```python
  quality_summary = validate_cleaned_dataset(df_raw, df_clean)
  ```

### 11. `export_cleaned_data` & `run_preprocessing_pipeline`
- **Purpose:** Execute Step 7 export and orchestrate all 7 preprocessing steps.
- **Description:** Writes `cleaned_social_media_advertisement.csv` and `preprocessing_summary.json` to `backend/output/`.
- **Input Parameters:** `df_clean: pd.DataFrame`, `summary: dict[str, Any]`, `csv_path: Path`, `summary_path: Path`
- **Return Value:** `None` (`export_cleaned_data`) / `tuple[pd.DataFrame, dict[str, Any]]` (`run_preprocessing_pipeline`).
- **Processing Logic:** Creates output directories via `mkdir(parents=True, exist_ok=True)` and serializes CSV/JSON.
- **Error Handling:** Propagates filesystem/permission errors cleanly.
- **Example Usage:**
  ```python
  df_clean, summary = run_preprocessing_pipeline()
  ```

---

## Part B: Python EDA & API Functions (`backend/eda.py`, `backend/app.py`)

### 12. `run_eda_analysis` (`backend/eda.py`)
- **Purpose:** Compute all 11 required exploratory data analyses and save `eda_analysis_results.json`.
- **Description:** Calls modular analyzers (`analyze_total_users`, `analyze_gender_distribution`, `analyze_age_distribution`, `analyze_age_group_distribution`, `analyze_country_distribution`, `analyze_location_distribution`, `analyze_popular_interests`, `analyze_gender_vs_age_group`, `analyze_country_vs_interests`, `analyze_age_group_vs_interests`, `analyze_customer_segments`).
- **Input Parameters:** `csv_path: Path | str = CLEANED_CSV_PATH`
- **Return Value:** `dict[str, Any]` containing all 11 structured analysis payloads.
- **Processing Logic:** Reads cleaned CSV with string ID typing and invokes each analytical helper.
- **Error Handling:** Converts boolean strings reliably and ensures output directory creation.
- **Example Usage:**
  ```python
  results = run_eda_analysis()
  ```

### 13. `load_cleaned_dataframe` & `apply_dashboard_filters` (`backend/app.py`)
- **Purpose:** Load the cleaned dataset at server startup and dynamically filter rows per API request.
- **Description:** Filters `DF_CLEAN` by `gender`, `age_group`, `country`, `location` (substring), `interest` (binary flag), and full-text `search`.
- **Input Parameters:** `df: pd.DataFrame`, `args: Any` (Flask `request.args`).
- **Return Value:** Filtered `pd.DataFrame`.
- **Processing Logic:** Chains boolean masks incrementally; treats `"all"` or empty strings as no-op filters.
- **Error Handling:** `load_cleaned_dataframe` raises `FileNotFoundError` with remediation instructions if the cleaned CSV is missing.
- **Example Usage:**
  ```python
  sub = apply_dashboard_filters(DF_CLEAN, request.args)
  ```

### 14. `api_filters`, `api_dashboard`, `api_export` (`backend/app.py`)
- **Purpose:** Serve filter options, dynamic KPI + 7-chart JSON payloads, and downloadable CSV exports.
- **Description:** Flask route handlers powering `frontend/index.html`.
- **Input Parameters:** HTTP `GET` query parameters (`gender`, `age_group`, `country`, `location`, `interest`, `search`).
- **Return Value:** Flask JSON `Response` (`/api/filters`, `/api/dashboard`) or `text/csv` attachment (`/api/export`).
- **Processing Logic:** Applies `apply_dashboard_filters`, aggregates KPIs, `crosstab`, country/geo coordinates, interest rankings, segment counts, and top 30 preview records.
- **Error Handling:** Returns a clean zeroed JSON structure when `len(sub) == 0` so frontend charts never crash on empty filter intersections.
- **Example Usage:** `GET /api/dashboard?country=United%20States&gender=Female`

---

## Part C: JavaScript Frontend Functions (`frontend/js/dashboard.js`)

### 15. `buildFilterQueryParams`
- **Purpose:** Serialize current UI filter dropdowns and search inputs into a `URLSearchParams` object.
- **Description:** Reads `#filterGender`, `#filterAgeGroup`, `#filterCountry`, `#filterLocation`, `#filterInterest`, and `#searchInput`.
- **Input Parameters:** None (reads DOM state).
- **Return Value:** `URLSearchParams` instance.
- **Processing Logic:** Trims text inputs (`location`, `search`) and appends key-value pairs.
- **Error Handling:** Relies on consistent element IDs defined in `frontend/index.html`.
- **Example Usage:**
  ```javascript
  const params = buildFilterQueryParams();
  ```

### 16. `initializeFilters`
- **Purpose:** Populate dashboard dropdowns and location autocomplete datalist on startup.
- **Description:** Fetches `/api/filters` and builds `<option>` elements for Gender, Age Group, Country, Interest, and `#locationOptions`.
- **Input Parameters:** None (`async`).
- **Return Value:** `Promise<void>`.
- **Processing Logic:** Awaits JSON response and appends DOM `<option>` nodes.
- **Error Handling:** Throws an `Error` if `!response.ok`.
- **Example Usage:**
  ```javascript
  await initializeFilters();
  ```

### 17. `renderChart`
- **Purpose:** Safely create or re-render a Chart.js instance on a target `<canvas>`.
- **Description:** Destroys any existing chart registered under `canvasId` before instantiating a new `Chart`.
- **Input Parameters:** `canvasId: string`, `config: object` (Chart.js configuration).
- **Return Value:** `void` (updates `chartRegistry`).
- **Processing Logic:** Calls `chartRegistry[canvasId].destroy()` if present, then `new Chart(ctx, config)`.
- **Error Handling:** Prevents Chart.js "Canvas is already in use" exceptions on dynamic re-filtering.
- **Example Usage:**
  ```javascript
  renderChart("genderPieChart", { type: "pie", data: ..., options: ... });
  ```

### 18. `updateHeaderAndKPIs` & `updateAllCharts`
- **Purpose:** Bind API metrics to the 6 KPI cards and update all 6 Chart.js charts + geographic map.
- **Description:** Updates numeric KPI totals/shares, dataset status text, active filter summary, Pie, Bar, Stacked Bar, Horizontal Bar, Doughnut, and SVG Geo Map.
- **Input Parameters:** `data: object` (`updateHeaderAndKPIs`), `charts: object` (`updateAllCharts`).
- **Return Value:** `void`.
- **Processing Logic:** Formats numbers via `formatNumber`, calculates gender share %, and binds click-to-filter callbacks on Pie, Country Bar, and Interest Bar charts.
- **Error Handling:** Guards against division-by-zero when `kpis.total_users === 0`.
- **Example Usage:**
  ```javascript
  updateHeaderAndKPIs(data);
  updateAllCharts(data.charts);
  ```

### 19. `renderGeographicMap`
- **Purpose:** Render an interactive SVG World Map showing country-wise user distribution.
- **Description:** Projects each country's `(lat, lon)` onto an equirectangular SVG canvas with proportional bubbles, ISO labels, floating hover tooltips, and click-to-filter support.
- **Input Parameters:** `countryGeo: Array<object>` (`country`, `iso`, `lat`, `lon`, `count`, `pct`).
- **Return Value:** `void`.
- **Processing Logic:** Scales bubble radii by `Math.sqrt(c.count / maxCount)` and attaches `mouseenter`, `mousemove`, `mouseleave`, and `click` handlers.
- **Error Handling:** Uses `Math.max(..., 1)` to prevent `NaN` radii when `countryGeo` is empty.
- **Example Usage:**
  ```javascript
  renderGeographicMap(data.charts.country_geo);
  ```

### 20. `refreshDashboard`, `debounce`, & `setupEventListeners`
- **Purpose:** Orchestrate reactive dashboard updates, debounced search, filter reset, and CSV/JSON exports.
- **Description:** Attaches event listeners to all 5 filters, search input (250 ms debounce), Reset button, Export CSV button, and Download Report button.
- **Input Parameters:** Event callbacks; `debounce(fn, delayMs)`.
- **Return Value:** `Promise<void>` (`refreshDashboard`) / wrapped function (`debounce`).
- **Processing Logic:** Calls `/api/dashboard?${params}` and updates KPIs, charts, segment tiles, and records table.
- **Error Handling:** Throws on HTTP errors in `refreshDashboard`; guards `downloadReportBtn` when `latestDashboardData` is null.
- **Example Usage:**
  ```javascript
  document.addEventListener("DOMContentLoaded", async () => { ... });
  ```
