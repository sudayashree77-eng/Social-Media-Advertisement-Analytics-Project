# Business Requirement Document (BRD)

**Project Name:** Social Media Advertisement Analytics  
**Domain:** Marketing and Customer Segmentation  
**Dataset:** `data/original_dataset.csv` (sourced from `dataset/Users/users.csv`, 10,000 rows × 7 columns)  
**Version:** 1.0  
**Date:** December 10, 2026  

---

## 1. Project Introduction
Social media advertising teams rely on accurate audience intelligence to allocate budgets, tailor creative messaging, and improve campaign relevance. Raw user profile exports frequently contain multi-valued interest strings, high-cardinality location fields, identifier collisions, and unsegmented records that slow down audience selection.

The **Social Media Advertisement Analytics** project delivers an end-to-end analytics pipeline, customer segmentation workflow, interactive web dashboard, and reporting suite built with Python, Pandas, NumPy, HTML, CSS, JavaScript, and Chart.js.

## 2. Project Overview
The system ingests the **Social Media Advertisement** dataset (`10,000` user profiles; `7` attributes: `user_id`, `user_gender`, `user_age`, `age_group`, `country`, `location`, `interests`) and executes a phased lifecycle:
1. Business Understanding & Requirement Gathering (`business/`, `milestones/`)
2. Dataset Loading & Understanding (`backend/data_loading.py`, `backend/data_understanding.py`)
3. Data Cleaning, Standardization & Transformation (`backend/data_cleaning.py`, `data_standardization.py`, `data_transformation.py`)
4. Exploratory Data Analysis & Segmentation (`backend/data_analysis.py`)
5. Interactive Dashboard (`frontend/`)
6. Technical Documentation (`documentation/`) & Visual Insights Reporting (`reporting/`)

## 3. Business Background
Marketing teams targeting audiences across 10 countries and 13 interest categories need fast, verified answers regarding demographic skew, country market capacity, interest co-occurrence, and under-18 compliance exposure (`16-17` cohort). Flat CSV inspection cannot scale to multi-criteria audience sizing or persona profiling.

## 4. Business Objectives
1. Standardize and validate the 10,000-row profile dataset with zero identifier corruption.
2. Transform multi-valued `interests` strings into analyzable columns and derived customer segments.
3. Uncover demographic, geographic, and interest patterns using verified calculations only.
4. Provide an interactive self-service dashboard backed by the exact cleaned dataset.
5. Deliver complete technical documentation and business-insight reports without overclaiming unavailable campaign metrics (clicks, conversions, sales, or ROI).

## 5. Project Scope
- **In Scope:** Profile data profiling, cleaning, standardization, transformation, EDA, persona segmentation, interactive Chart.js dashboard, technical documentation, and visual insights reporting.
- **Out of Scope:** Ad click-through rate (CTR), conversions, revenue, ad spend, or ROI attribution (unavailable in the dataset), as well as live external ad-platform API integrations.

## 6. Proposed Solution
Modular Python preprocessing scripts (`backend/data_loading.py` through `backend/data_analysis.py`) exporting a unified cleaned dataset (`backend/output/cleaned_social_media_advertisement.csv`), served via a Flask API (`backend/app.py`) to a responsive Chart.js dashboard (`frontend/`), accompanied by complete documentation (`documentation/`) and visual insight reporting (`reporting/`).

## 7. Existing System and Limitations
- Spreadsheet tools coerce 302 alphanumeric `user_id` values matching `\d+e\d+` (e.g., `141e5` -> `1.41E+07`).
- Comma-separated `interests` block direct pivot-table filtering.
- 50 `user_id` collisions across distinct profiles break primary-key assumptions.
- No visual filtering or self-service segmentation interface exists in raw CSV workflows.

## 8. Stakeholders
- **Head of Digital Marketing:** Strategic market & segment oversight.
- **Media Buyers / Performance Marketers:** Target audience sizing, filtering, and CSV export.
- **Creative Strategists:** Interest-bundle and persona insights for ad messaging.
- **Data Analyst / Python & Frontend Developers:** Pipeline reliability, dashboard UX, and documentation.
- **Compliance Reviewer:** Under-18 (`16-17`) cohort identification and gating.

## 9. Functional Requirements
- **FR-01:** Load raw CSV with explicit string typing on `user_id`.
- **FR-02:** Profile missing values, duplicates, `user_id` collisions, age validity, and category distributions.
- **FR-03:** Generate surrogate primary key (`record_id`) and preserve original `user_id`.
- **FR-04:** Standardize text formatting and split `interests` into analyzable columns + 13 binary indicators.
- **FR-05:** Flag under-18 records (`is_minor`) and derive customer segments.
- **FR-06:** Serve cleaned data to an interactive Chart.js dashboard with dynamic KPIs, 7 charts, 5 filters, search, reset, and export.

## 10. Non-Functional Requirements
- **NFR-01:** Maintain consistent column names across backend, frontend, and documentation.
- **NFR-02:** Keep raw source data (`data/original_dataset.csv`) read-only.
- **NFR-03:** Validate all numeric outputs before reporting; never invent metrics or claim unavailable ad-click/ROI figures.
- **NFR-04:** Ensure responsive layout on desktop and mobile/tablet screens.

## 11. Business Assumptions
- Each row represents an addressable social media user profile.
- Collided 5-character hex `user_id`s belong to distinct individuals (birthday-paradox collisions) and are retained under unique `record_id` keys.
- All 13 interest tags carry equal priority unless ordered downstream.

## 12. Project Constraints
- **Profile-Only Schema:** No impression, click, conversion, or revenue columns exist in `users.csv`.
- **High-Cardinality Location:** 7,706 unique city strings across 10,000 rows constrain city-level targeting.

## 13. Expected Business Benefits
- Rapid audience sizing across countries, demographics, and interests.
- Elimination of spreadsheet ID corruption and manual CSV preparation.
- Compliance visibility for the 889 under-18 records (`8.89%`).
- Clear persona segmentation for tailored creative messaging.
