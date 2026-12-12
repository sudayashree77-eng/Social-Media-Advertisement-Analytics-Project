# Business Requirement Document (BRD)

**Project Name:** Social Media Advertisement Analytics  
**Domain:** Marketing and Customer Segmentation  
**Dataset:** `dataset/Users/users.csv` (10,000 records, 7 columns)  
**Document Version:** 1.0  
**Date:** December 10, 2026  

---

## A. Project Documentation

### 1. Project Introduction
Social media advertising teams rely on accurate audience intelligence to allocate ad budgets, tailor creative messaging, and maximize return on ad spend (ROAS). Raw user profile exports, however, often contain structural bottlenecks—such as multi-valued interest strings, high-cardinality location fields, identifier collisions, and unsegmented demographic records—that make direct campaign targeting slow and error-prone.

The **Social Media Advertisement Analytics** project delivers an end-to-end data analytics, customer segmentation, and interactive visualization platform built on Python, Pandas, NumPy, Matplotlib, Seaborn, Flask, and Chart.js. It transforms the raw `users.csv` user profile dataset into cleaned analytical tables, actionable customer personas, statistical insights, and an interactive web dashboard for marketing decision-makers.

### 2. Project Overview
The project ingests the **Social Media Advertisement** CSV dataset (`dataset/Users/users.csv`, containing **10,000 rows** and **7 attributes**: `user_id`, `user_gender`, `user_age`, `age_group`, `country`, `location`, `interests`) and executes a structured analytics lifecycle:
1. **Business & Requirement Analysis** — Defining business problems, KPIs, and functional/non-functional specifications.
2. **Dataset Profiling & Quality Audit** — Quantifying schema integrity, uniqueness, formatting anomalies, and compliance flags prior to modeling.
3. **Data Cleaning & Feature Engineering** — Resolving identifier collisions with surrogate keys, protecting alphanumeric IDs from spreadsheet coercion, exploding multi-valued `interests`, and engineering demographic and behavioral features.
4. **Exploratory Data Analysis (EDA)** — Analyzing univariate distributions, cross-country demographics, interest frequencies, and co-occurrence patterns using Pandas, Matplotlib, and Seaborn.
5. **Customer Segmentation** — Applying K-Means clustering and rule-based persona profiling to group users into distinct, targetable marketing segments.
6. **Interactive Dashboard & Reporting** — Providing a Flask + HTML/CSS/JS + Chart.js web application for live audience filtering, segment exploration, target audience sizing, and CSV export, alongside formal technical and executive documentation.

### 3. Business Background
Digital marketing teams running multi-country social media campaigns face rising customer acquisition costs (CAC) when broad, unsegmented targeting is used. While the marketing organization maintains a 10,000-record user profile repository spanning 10 countries (`United States`, `United Kingdom`, `Canada`, `India`, `Germany`, `Australia`, `Brazil`, `Mexico`, `Japan`, `France`) and 13 core interest categories (`fitness`, `technology`, `lifestyle`, `gaming`, `art`, `travel`, `fashion`, `health`, `sports`, `food`, `news`, `photography`, `finance`), raw CSV spreadsheets cannot answer critical operational questions quickly:
- Which demographic cohorts dominate each country market?
- Which interests co-occur strongly enough to support bundled ad creatives?
- What proportion of the audience is underage (`16-17`, verified at 8.89% / 889 users) and must be excluded from restricted ad categories such as finance?
- How can 10,000 individual profiles be distilled into 5–6 clear audience personas for media buying?

### 4. Business Objectives
1. **Improve Audience Targeting Precision:** Replace broad demographic guesswork with data-driven audience segments combining age, gender, geography, and interest affinities.
2. **Standardize & Validate Audience Data:** Establish a reproducible Python/Pandas pipeline that audits data quality, handles `user_id` collisions (50 duplicate IDs verified in `users.csv`), and normalizes multi-label interests.
3. **Uncover Geographic & Demographic Insights:** Quantify market concentration across the 10 countries and 6 age groups (`16-17` through `55-65`) to guide regional budget allocation.
4. **Enable Self-Service Marketing Exploration:** Deliver an interactive web dashboard with multi-dimensional filtering, visual analytics, and CSV target-list export.
5. **Enforce Ad-Targeting Compliance:** Provide explicit filtering controls to isolate or exclude the `16-17` minor cohort (889 records) in sensitive campaigns.

### 5. Project Scope

**In Scope:**
- End-to-end requirement analysis, business problem identification, and project milestone planning.
- Automated data profiling, cleaning, validation, and feature engineering on `dataset/Users/users.csv`.
- Exploratory Data Analysis (univariate, bivariate, multivariate, and interest co-occurrence) with Matplotlib and Seaborn charts.
- Unsupervised customer segmentation (K-Means + PCA validation) and marketing persona profiling.
- Interactive web dashboard built with Flask (Python backend) and HTML/CSS/JavaScript/Chart.js (frontend), including an interactive Target Audience Builder and CSV export.
- Reproducible Jupyter Notebook (`notebooks/social_media_ad_analytics.ipynb`), technical documentation, and executive business insights report.

**Out of Scope:**
- Real-time integration with external ad-buying APIs (Meta Ads, Google Ads, TikTok Ads).
- Campaign spend, impression, click-through rate (CTR), or conversion attribution modeling (these metrics do not exist in the current `users.csv` schema).
- Production user authentication, role-based access control (RBAC), or cloud database deployment.

### 6. Proposed Solution
Build a modular Python analytics architecture paired with a lightweight Flask web application:
- **Ingestion & Audit Layer (`src/data_profiling.py`):** Profiles raw CSV columns, verifies age-to-group consistency, detects ID collisions and scientific-notation hazards, and outputs `data_audit_report.json`.
- **Cleaning & Transformation Layer (`src/data_cleaning.py`):** Assigns unique `record_id` surrogate keys alongside `user_id`, preserves string formatting, flags `is_minor` (`user_age < 18`), explodes comma-separated `interests` into a normalized table, and builds a 13-column binary interest matrix plus engineered features.
- **Analytics & Segmentation Layer (`src/eda_analysis.py`, `src/segmentation.py`):** Generates statistical summaries, static publication-grade Matplotlib/Seaborn figures, and K-Means customer segments labeled with marketing personas.
- **Presentation Layer (`app.py`, `templates/`, `static/`):** Serves REST API endpoints powered by Pandas/NumPy to a responsive Chart.js dashboard where marketers can filter audiences, inspect segment playbooks, simulate campaign reach, and download filtered audience CSVs.

### 7. Existing System and Limitations
Currently, audience records reside in a flat CSV file (`dataset/Users/users.csv`) inspected manually in spreadsheet software or ad-hoc scripts. Key limitations include:
- **Spreadsheet Corruption Risk:** Opening the CSV in Excel converts alphanumeric hex IDs matching scientific notation (e.g., `141e5` -> `1.41E+07`, verified across **302 records**) into floating-point numbers, corrupting identifiers.
- **Non-Atomic Interest Strings:** Interests are stored as comma-separated strings (e.g., `"health, photography, lifestyle"`), preventing direct pivot-table aggregation or multi-interest filtering.
- **Unresolved Key Collisions:** 50 `user_id` values appear twice with different demographic attributes, breaking one-to-one user joins if treated as a primary key.
- **No Visual Self-Service Interface:** Marketing managers must rely on analysts for basic demographic breakdowns or audience counts.

### 8. Stakeholders
| Stakeholder | Role | Primary Interest / Need |
| :--- | :--- | :--- |
| **Head of Digital Marketing** | Executive Sponsor | High-level audience composition, market prioritization, persona strategy, and ROI readiness |
| **Performance Marketing / Media Buyers** | Primary End Users | Targetable audience segments, demographic-interest combinations, audience sizing, and exportable target lists |
| **Creative & Content Strategy Team** | Secondary Users | Interest co-occurrence insights and persona traits to tailor ad copy and visuals |
| **Senior Data Analyst / Developer** | Technical Owner | Data quality integrity, reproducible ETL/segmentation pipelines, and maintainable codebase |
| **Legal & Compliance Officer** | Governance Reviewer | Under-18 (`16-17`) audience identification and compliance exclusion controls |

### 9. Functional Requirements
- **FR-01:** System shall ingest `dataset/Users/users.csv` with explicit string typing for `user_id` to prevent scientific-notation coercion.
- **FR-02:** System shall audit and report missing values, duplicate `user_id` collisions, age-to-`age_group` consistency, gender distributions, and cardinality across all columns.
- **FR-03:** System shall resolve `user_id` collisions by generating a unique surrogate `record_id` and flagging `is_duplicate_user_id` without silently discarding distinct user profiles.
- **FR-04:** System shall parse and explode the comma-separated `interests` field into normalized long-format rows and one-hot encoded binary indicators for all 13 interest categories.
- **FR-05:** System shall flag underage profiles (`user_age < 18`) via an `is_minor` boolean field for ad-compliance filtering.
- **FR-06:** System shall perform automated Exploratory Data Analysis and export high-resolution Matplotlib/Seaborn charts.
- **FR-07:** System shall execute customer segmentation (K-Means clustering) and assign interpretable marketing persona labels to every record.
- **FR-08:** Web dashboard shall display executive KPIs, interactive Chart.js charts (demographics, geography, interests, segments), and support multi-filter slicing (`country`, `gender`, `age_group`, `interest`, `segment`, `exclude_minors`).
- **FR-09:** Web dashboard shall provide an Audience Builder / Campaign Simulator showing reachable audience size, share of total database, and top co-occurring interests, with CSV export.

### 10. Non-Functional Requirements
- **NFR-01 (Performance):** Dashboard API endpoints shall respond in under 500 ms for 10,000-row filtering operations using in-memory Pandas DataFrames.
- **NFR-02 (Reproducibility):** All data cleaning, EDA, and segmentation scripts shall use deterministic seeds (`random_state=42`) and clear CLI execution steps.
- **NFR-03 (Usability):** The web interface shall feature a clean, responsive layout usable on desktop and tablet viewports without requiring coding knowledge.
- **NFR-04 (Data Integrity):** Raw data (`dataset/Users/users.csv`) shall remain strictly read-only; all transformed outputs shall be written to `data/processed/`.
- **NFR-05 (Maintainability):** Code shall be modularized into single-responsibility Python modules (`src/`) with docstrings, `requirement.txt` dependency pinning, and complete technical documentation.

### 11. Business Assumptions
- Each row in `users.csv` represents an active, addressable social media user profile available for campaign targeting.
- Where a 5-character hexadecimal `user_id` appears twice with different demographic attributes (verified 50 times in `users.csv`), the collision is assumed to result from a short-hash ID generator rather than a single person changing age, gender, and city simultaneously; therefore both profiles are retained under unique surrogate keys while flagged for upstream engineering remediation.
- All 13 interest labels represent standardized platform taxonomy tags of equal weight per user (no primary vs. secondary interest ranking is provided in the source data).

### 12. Project Constraints
- **Dataset Schema Constraint:** The dataset contains only static profile attributes (demographics, geography, interests) and lacks campaign performance columns (impressions, clicks, conversions, ad spend), limiting optimization to audience composition and affinity rather than direct CPA/ROAS calculation.
- **Location Granularity Constraint:** `location` contains 7,706 unique city-like strings across 10,000 rows (average 1.3 users per location), making hyper-local city targeting statistically sparse.
- **Sample vs. Production Distinction:** Initial sample tables (including illustrative rows `a826d` and `b731c` or Excel-corrupted `1.41E+07`) are reference examples only; all analytical metrics must derive strictly from `dataset/Users/users.csv`.

### 13. Expected Business Benefits
- **Higher Targeting Efficiency:** Marketing teams can isolate high-density demographic-interest niches in seconds instead of running untargeted broad campaigns.
- **Elimination of Data Prep Bottlenecks:** Automated Pandas preprocessing removes repetitive manual Excel cleanup and eliminates ID scientific-notation corruption.
- **Compliance Risk Mitigation:** Explicit isolation of the 889 under-18 users protects campaigns from policy violations in regulated verticals (e.g., finance).
- **Persona-Driven Creative Alignment:** Quantified interest co-occurrence enables ad creatives that speak to combined lifestyle traits (e.g., `fitness + health` or `technology + gaming`).

---

## B. Business Problem Identification (Verified Against `dataset/Users/users.csv`)

> **Verification Note:** Every problem below was explicitly evaluated against the actual 10,000-row dataset (`dataset/Users/users.csv`). Where a commonly expected data issue was found to be **absent** in the source file (e.g., missing values, age-group mismatches, gender typos), that clean status is explicitly documented rather than assumed.

### Problem 1: Poor Customer Segmentation (Flat, Unclustered User Profiles)
- **Business Problem:** The raw dataset treats all 10,000 users as undifferentiated rows without behavioral or demographic groupings.
- **Reason for the Problem:** Source exports only include raw demographic fields and a comma-separated interest string, with no clustering, persona tags, or lifecycle stages.
- **Impact on Marketing Activities:** Media buyers default to overly broad targeting (e.g., "All US users 18–44"), leading to generic ad creative, lower engagement, and wasted ad spend.
- **Proposed Solution:** Apply feature engineering (one-hot encoding of all 13 interests + scaled age + demographic indicators) and K-Means clustering to segment users into distinct, named marketing personas.
- **Expected Business Benefit:** Enables tailored ad copy, channel selection, and budget allocation across 5–6 actionable audience personas.

### Problem 2: Duplicate `user_id` Identifier Collisions
- **Business Problem:** `user_id` is not unique across the dataset—**50 `user_id` values appear twice** (9,950 unique IDs across 10,000 records; 0 full-row duplicates).
- **Reason for the Problem:** User IDs appear to be generated as 5-character hexadecimal strings (`16^5 = 1,048,576` combinations). By the birthday paradox, 10,000 random draws yield ~47.7 expected collisions; inspection confirms collided IDs such as `7332b` belong to completely different demographic profiles (e.g., Female 20 in East Sierrafort vs. Male 26 in Lake Michaelview, only 7 of 50 pairs share country and 20 share gender).
- **Impact on Marketing Activities:** Joining user profiles with ad-impression logs on `user_id` creates many-to-many join fan-outs, misattributing conversions and inflating audience reach counts.
- **Proposed Solution:** Generate a deterministic surrogate primary key (`record_id`) during cleaning, add an `is_duplicate_user_id` audit flag, and document the collision pattern for upstream ID-generation remediation (e.g., migrating to UUIDv4).
- **Expected Business Benefit:** Prevents join duplication errors and preserves accurate 10,000-profile reach accounting.

### Problem 3: Spreadsheet Scientific-Notation Corruption of Alphanumeric `user_id`s
- **Business Problem:** **302 `user_id` values** match numeric scientific-notation patterns (`\d+e\d+`, such as `141e5`, `9e830`, `0e025`).
- **Reason for the Problem:** When CSV files containing hex IDs with the letter `e` flanked by digits are opened in spreadsheet tools (e.g., Excel), auto-typing parses `141e5` as `1.41E+07` (as observed in the initial reference sample table) and strips leading zeros or truncates precision.
- **Impact on Marketing Activities:** Exported audience lists lose referential integrity when uploaded back to ad platforms or CRM systems, causing failed audience matching.
- **Proposed Solution:** Enforce explicit string schema (`dtype={'user_id': str}`) in all Python/Pandas readers and preserve text-safe ID formatting on export.
- **Expected Business Benefit:** Eliminates silent identifier corruption across analyst workflows and CRM uploads.

### Problem 4: Unorganized Multi-Valued Customer `interests` Column
- **Business Problem:** Every single record (10,000 / 10,000) stores 1 to 3 interests as a single comma-separated string (`3,365` users have 1 interest, `3,336` have 2, `3,299` have 3).
- **Reason for the Problem:** Upstream profile collection concatenates multi-select interest tags into a denormalized text column instead of a relational mapping table or binary indicator columns.
- **Impact on Marketing Activities:** Analysts cannot directly group by individual interest, filter multi-interest combinations cleanly in BI tools, or measure cross-interest affinity without custom string parsing.
- **Proposed Solution:** Parse, trim, and normalize all 13 unique interests into both a long-format exploded table (`user_interests_exploded.csv`) and 13 binary one-hot columns (`interest_fitness`, `interest_technology`, etc.), plus an `interest_count` feature.
- **Expected Business Benefit:** Enables instant single-interest, multi-interest, and co-occurrence queries in both Python and the interactive dashboard.

### Problem 5: Difficulty Differentiating Popular Customer Interests (Near-Uniform Marginal Distribution)
- **Business Problem:** At the aggregate level, all 13 interests appear with almost identical frequency—ranging narrowly from **`1,487` (`finance`, 14.87%)** to **`1,579` (`fitness`, 15.79%)**.
- **Reason for the Problem:** Because aggregate totals are nearly flat across all 13 categories, high-level bar charts alone fail to show which interests truly distinguish specific countries, genders, or age cohorts.
- **Impact on Marketing Activities:** Marketing teams looking only at overall top interests see little actionable signal and risk running generic creatives instead of interest-pair bundles tailored to demographic niches.
- **Proposed Solution:** Compute demographic lift/affinity indices (Interest share within Age Group / Gender / Country vs. overall baseline) and a 13×13 interest co-occurrence matrix in EDA and the dashboard.
- **Expected Business Benefit:** Surfaces hidden niche pockets and co-occurring interest bundles (e.g., pairing complementary tags) for higher-relevance ad creative.

### Problem 6: High-Cardinality `location` Field Limiting Local Geo-Targeting
- **Business Problem:** The `location` column contains **7,706 unique city/town names** across 10,000 records (the most frequent city, `West Michael`, appears only 15 times, or 0.15%).
- **Reason for the Problem:** Fine-grained synthetic/free-text city names lack regional hierarchy (state/province/metro tier), causing extreme sparsity at the city level.
- **Impact on Marketing Activities:** City-level ad-set creation is statistically unviable (most locations have 1–2 users), forcing teams to fall back without mid-level regional grouping.
- **Proposed Solution:** Standardize geographical analysis at the `country` level (10 markets), group countries into macro-regions (`North America`, `Europe`, `Asia-Pacific`, `Latin America`), and compute location concentration diagnostics.
- **Expected Business Benefit:** Shifts media buying to statistically reliable country and macro-region tiers while flagging high-cardinality noise.

### Problem 7: Severe Geographic & Age Skew Requiring Market Rebalancing
- **Business Problem:** Audience volume is heavily skewed toward the **`United States` (3,019 users, 30.19%)** and **`18-34` young adults (7,253 users, 72.53%)**, while **`France` (377, 3.77%)**, **`45-54` (319, 3.19%)**, and **`55-65` (83, 0.83%)** are sparsely represented.
- **Reason for the Problem:** Historical user acquisition and platform demographics skew young and US/UK-centric (`US + UK = 45.29%` of the entire dataset).
- **Impact on Marketing Activities:** Campaigns targeting mature demographics (`45+`) or smaller European/LATAM markets (`France`, `Japan`, `Mexico`) risk severe under-delivery or ad fatigue if budgets are split evenly without checking available pool sizes.
- **Proposed Solution:** Build market-capacity heatmaps (`Country × Age Group`) and an interactive Audience Size Estimator in the dashboard so planners see exact reachable pool sizes before launching campaigns.
- **Expected Business Benefit:** Prevents budget waste on undersized segments and guides realistic impression forecasting per country and age tier.

### Problem 8: Under-18 Minor Cohort (`16-17`) Compliance Exposure
- **Business Problem:** **889 users (8.89%)** are aged 16–17 (`age_group = 16-17`), and many carry adult-oriented tags such as `finance` or `news`.
- **Reason for the Problem:** The dataset mixes minor and adult social media users without a compliance segmentation flag.
- **Impact on Marketing Activities:** Serving restricted ads (financial services, age-gated products, personalized behavioral retargeting) to users under 18 violates platform policies and regional regulations (e.g., GDPR-K / regional youth ad codes).
- **Proposed Solution:** Engineer an `is_minor` (`user_age < 18`) compliance flag in the cleaned dataset and add a prominent **"Exclude Under-18 (Compliance Mode)"** toggle in the interactive dashboard and audience exporter.
- **Expected Business Benefit:** Reduces regulatory and platform-ban risk while enabling dedicated, policy-compliant teen campaigns when appropriate.

### Problem 9: Gender Distribution Skew & Unaddressed `"Other"` Segment Strategy
- **Business Problem:** Gender distribution is imbalanced—**`Male`: 5,536 (55.36%)**, **`Female`: 3,443 (34.43%)**, **`Other`: 1,021 (10.21%)**—while gender formatting itself was verified 100% consistent (no casing errors or typos).
- **Reason for the Problem:** User base skews male, and the 10.21% `Other` category is frequently ignored or lumped awkwardly into binary male/female campaign workflows.
- **Impact on Marketing Activities:** Binary-only creative planning leaves 10.21% of addressable users (1,021 profiles) underserved or mismatched with gendered messaging.
- **Proposed Solution:** Track gender-neutral and segment-specific interest profiles across all three verified categories (`Male`, `Female`, `Other`) in EDA and the dashboard.
- **Expected Business Benefit:** Improves campaign inclusivity and unlocks conversion potential across the 1,021-user `Other` cohort and 3,443-user `Female` cohort.

### Problem 10: Absence of Ad-Performance & Behavioral Engagement Metrics (Missing Schema Depth)
- **Business Problem:** While **0 null values** exist across the 7 available columns in `users.csv` (verified 100% populated), the dataset lacks essential advertising attribution details: campaign ID, ad impressions, clicks, conversions, device type, signup date, and revenue.
- **Reason for the Problem:** `users.csv` is an isolated CRM/profile snapshot rather than an integrated ad-telemetry warehouse table.
- **Impact on Marketing Activities:** Marketing teams can plan *who* to target based on demographics and interests, but cannot directly measure CTR, CPA, or ROAS from this file alone.
- **Proposed Solution:** Clearly separate *verified profile availability* from *schema gaps* in reporting, design the cleaned pipeline with a `record_id` / `user_id` bridge ready for future campaign-log joins, and provide proxy reach/affinity metrics in the dashboard.
- **Expected Business Benefit:** Sets realistic analytical expectations for stakeholders and establishes a schema blueprint for Phase 2 telemetry integration.

### Problem 11: Inefficient Manual Audience-Targeting Workflows
- **Business Problem:** Selecting multi-criteria audiences (e.g., "Females aged 25–34 in Canada or UK interested in fitness and health, excluding minors") currently requires manual filtering or ad-hoc code execution.
- **Reason for the Problem:** No interactive BI tool or self-service web dashboard sits on top of the CSV dataset.
- **Impact on Marketing Activities:** Slow campaign turnaround time, analyst bottlenecks, and inconsistent audience definitions across teams.
- **Proposed Solution:** Develop a Flask + Chart.js interactive Audience Analytics Dashboard with multi-dimensional filters, live reach metrics, segment playbooks, and one-click CSV audience export.
- **Expected Business Benefit:** Cuts audience-sizing turnaround from hours to seconds and empowers non-technical marketers.

### Problem 12: Verification Summary — Potential Problems Verified Clean in `users.csv`
To ensure analytical rigor, the following potential problems listed in initial project scoping were **tested and verified clean** in the actual 10,000-row dataset:
- **Missing Values (`Nulls`):** 0 missing/empty cells across all 7 columns (`user_id`, `user_gender`, `user_age`, `age_group`, `country`, `location`, `interests`).
- **Age-Group Classification Errors:** 0 mismatches between `user_age` (range 16–65, mean 27.65, median 26) and `age_group` (`16-17`, `18-24`, `25-34`, `35-44`, `45-54`, `55-65`).
- **Inconsistent Gender Labels / Whitespace:** 0 casing variations, typos, or leading/trailing whitespace across all 10,000 rows.
- **Monitoring Recommendation:** Automated validation checks (`src/data_cleaning.py`) will still enforce these assertions on future CSV drops so regressions are caught immediately.

---

## C. Business Requirements Table

| Requirement ID | Business Requirement | Description | Priority | Expected Outcome |
| :--- | :--- | :--- | :--- | :--- |
| **BR-01** | Automated Dataset Profiling & Quality Audit | Profile `users.csv` for row counts, nulls, duplicate IDs, scientific-notation risks, age-group consistency, and category distributions prior to analysis. | High | Verified `data_audit_report.json` preventing false assumptions and surfacing the 50 ID collisions and 302 hex-notation IDs. |
| **BR-02** | Safe Data Ingestion & Collision Resolution | Load `user_id` strictly as string, generate unique surrogate `record_id`, and flag `is_duplicate_user_id` without dropping valid demographic profiles. | High | Zero scientific-notation corruption and 100% referential integrity across 10,000 records. |
| **BR-03** | Interest Parsing & Multi-Label Feature Engineering | Split comma-separated `interests` into normalized rows and 13 binary columns (`interest_*`) plus `interest_count` and macro-region features. | High | Clean analytical tables (`users_cleaned.csv`, `user_interests_exploded.csv`, `users_features.csv`) ready for aggregation. |
| **BR-04** | Under-18 Compliance Flagging & Filtering | Flag `user_age < 18` (`is_minor`) across all 889 minor profiles and expose an exclusion toggle in all targeting views. | High | Policy-compliant audience exports for restricted verticals such as finance. |
| **BR-05** | Exploratory Data Analysis & Static Visualizations | Analyze demographic, geographic, and interest patterns (including co-occurrence and lift) and save publication-quality Matplotlib/Seaborn charts. | High | Comprehensive EDA notebook and visual asset library in `reports/figures/`. |
| **BR-06** | Unsupervised Customer Segmentation & Personas | Cluster users via K-Means on demographic and interest features, validate cluster quality, and assign named marketing personas. | High | `users_segmented.csv` and `segment_profiles.json` with 5–6 actionable target personas. |
| **BR-07** | Interactive Web Analytics Dashboard | Build a Flask + HTML/CSS/JS + Chart.js dashboard displaying KPIs, demographic/geo/interest/segment charts, and multi-filter slicing. | High | Self-service web application enabling real-time audience exploration under 500 ms. |
| **BR-08** | Interactive Audience Builder & CSV Export | Provide an audience-sizing simulator that calculates reachable users, % of base, and top co-occurring interests for selected filters and exports CSV. | Medium | Media buyers can size and download targeted audience lists in one click. |
| **BR-09** | Technical Documentation & Business Insights Report | Deliver full pipeline documentation, data dictionary, API reference, and an executive insights report with marketing recommendations. | Medium | Complete handoff package (`docs/technical_documentation.md`, `reports/business_insights_report.md`). |
