# Business Problem Analysis (Verified Against `users.csv`)

> **Verification Standard:** All observations below were verified against the 10,000-row dataset (`dataset/Users/users.csv`). Checks that passed cleanly (missing values, age-to-age-group consistency, gender formatting) are explicitly reported as clean rather than claimed as defects.

---

## 1. Poor Customer Segmentation
- **Business Problem:** Raw records are flat, ungrouped user rows without behavioral or demographic segments.
- **Reason:** Source data captures individual attributes only, with no persona or segment tags.
- **Impact on Marketing:** Generic, broad targeting lowers creative relevance and wastes impressions.
- **Proposed Solution:** Engineer demographic/interest segments combining age cohort and interest affinity.
- **Expected Benefit:** Enables targeted ad messaging across clear customer personas.

## 2. Duplicate `user_id` Collisions
- **Business Problem:** 50 `user_id` values appear twice (`9,950` unique `user_id`s across `10,000` rows; `0` full-row duplicates).
- **Reason:** Random 5-character hexadecimal IDs (`16^5` space) incur birthday-paradox collisions across distinct user profiles (e.g., `7332b` belongs to two different people in France).
- **Impact on Marketing:** Joining on `user_id` creates duplicate fan-out and distorts audience reach counts.
- **Proposed Solution:** Generate a unique surrogate primary key (`record_id`) while preserving `user_id` and flagging `is_duplicate_user_id`.
- **Expected Benefit:** Guarantees accurate 10,000-profile reach accounting.

## 3. Spreadsheet Scientific-Notation ID Corruption
- **Business Problem:** 302 `user_id` values match `\d+e\d+` (e.g., `141e5`, `9e830`).
- **Reason:** Spreadsheet software silently parses `141e5` as `1.41E+07` (as seen in the initial sample reference table).
- **Impact on Marketing:** Corrupts CRM/ad-platform audience list uploads and breaks ID matching.
- **Proposed Solution:** Enforce `dtype={"user_id": str}` on CSV ingestion and add an Excel-safe identifier column (`user_id_excel_safe`).
- **Expected Benefit:** Eliminates silent identifier corruption.

## 4. Unorganized Multi-Valued `interests` Strings
- **Business Problem:** Every row stores 1 to 3 comma-separated tags in a single text string (`1` tag: 3,365; `2` tags: 3,336; `3` tags: 3,299).
- **Reason:** Denormalized upstream collection concatenates multiple interests into one field.
- **Impact on Marketing:** Prevents direct filtering, counting, or co-occurrence analysis in standard BI tools.
- **Proposed Solution:** Split into `primary_interest`, `secondary_interest`, `tertiary_interest`, plus 13 binary one-hot `interest_*` columns.
- **Expected Benefit:** Enables instant single- and multi-interest audience slicing.

## 5. Difficulty Differentiating Popular Customer Interests
- **Business Problem:** Aggregate totals across all 13 interests are nearly uniform, spanning `1,487` (`finance`, 14.87%) to `1,579` (`fitness`, 15.79%).
- **Reason:** Balanced multi-label assignment yields flat top-line totals.
- **Impact on Marketing:** Top-level rankings alone do not reveal demographic or regional winners.
- **Proposed Solution:** Cross-tabulate interests by country, age group, gender, and pairwise co-occurrence.
- **Expected Benefit:** Reveals localized and demographic interest leaders for ad creative selection.

## 6. High-Cardinality `location` Field
- **Business Problem:** 7,706 unique city/town strings exist across 10,000 rows (average 1.30 users per location; top location `West Michael` has 15 users).
- **Reason:** Fine-grained city strings lack mid-level state/province/metro rollups.
- **Impact on Marketing:** City-level ad sets are too sparse to scale.
- **Proposed Solution:** Roll up geography to 10 `country` markets and 4 `macro_region` tiers while retaining `location` for search filtering.
- **Expected Benefit:** Focuses media buying on viable country/regional pools.

## 7. Geographic & Age-Bracket Skew
- **Business Problem:** Reach concentrates in `United States` (30.19%) + `United Kingdom` (15.10%) and ages `18-34` (72.53%), while `France` (3.77%), `45-54` (3.19%), and `55-65` (0.83%) are small.
- **Reason:** Underlying platform user acquisition skews young and US/UK-heavy.
- **Impact on Marketing:** Evenly splitting budgets across all markets/ages risks under-delivery and ad fatigue in smaller cohorts.
- **Proposed Solution:** Expose exact filtered pool sizes in the dashboard and EDA capacity tables.
- **Expected Benefit:** Aligns budget allocation with realistic addressable reach.

## 8. Under-18 Compliance Exposure (`16-17` Cohort)
- **Business Problem:** 889 users (8.89%) are aged 16–17, including users tagged with `finance` (16.31% of teens).
- **Reason:** Minor profiles are mixed with adult users without a compliance indicator.
- **Impact on Marketing:** Serving restricted financial or adult ads to minors creates regulatory and platform-policy risk.
- **Proposed Solution:** Derive an explicit `is_minor` (`user_age < 18`) flag and separate teen segment (`Gen-Z Teen Audience (Compliance Gated)`).
- **Expected Benefit:** Protects campaign compliance while supporting age-appropriate teen targeting.

## 9. Gender Distribution Imbalance (`Male` / `Female` / `Other`)
- **Business Problem:** Audience gender is 55.36% `Male` (5,536), 34.43% `Female` (3,443), and 10.21% `Other` (1,021).
- **Reason:** Male skew plus a substantial non-binary/Other segment (`1,021` users).
- **Impact on Marketing:** Binary-only creative planning leaves 10.21% of addressable users underserved.
- **Proposed Solution:** Track all three standardized gender categories cleanly across EDA and dashboard filters.
- **Expected Benefit:** Supports inclusive creative planning across all gender cohorts.

## 10. Missing Ad-Performance & Engagement Metrics (Schema Depth Gap)
- **Business Problem:** While all 7 existing columns are 100% populated (0 nulls), the dataset lacks campaign clicks, impressions, conversions, sales, and ad spend.
- **Reason:** Source file is a static user profile snapshot rather than campaign telemetry.
- **Impact on Marketing:** Teams cannot compute CTR, CPA, or ROAS from this dataset alone.
- **Proposed Solution:** Explicitly document this limitation across all reports and design `record_id`/`user_id` keys ready for future telemetry joins.
- **Expected Benefit:** Prevents misleading ROI claims and establishes a clear Phase 2 telemetry roadmap.

## 11. Inefficient Manual Audience-Targeting Workflows
- **Business Problem:** Answering ad-hoc multi-filter sizing questions manually in CSV spreadsheets is slow and error-prone.
- **Reason:** No interactive frontend analytics tool sits over the cleaned dataset.
- **Impact on Marketing:** Delays campaign launches and causes inconsistent targeting definitions.
- **Proposed Solution:** Build an interactive HTML/CSS/JS/Chart.js dashboard connected to the cleaned backend dataset.
- **Expected Benefit:** Instant self-service filtering, KPI calculation, and CSV export.

## 12. Verification Summary — Checks Verified Clean in `users.csv`
- **Missing / Null Values:** Verified **0** missing cells across all 70,000 data cells.
- **Age vs. Age-Group Classification:** Verified **0** mismatches across all 10,000 rows (`16`–`65`).
- **Gender Casing / Whitespace:** Verified **0** casing typos or leading/trailing whitespace errors.
- **Action:** Automated validation checks remain in `backend/data_cleaning.py` to catch any future regressions.
