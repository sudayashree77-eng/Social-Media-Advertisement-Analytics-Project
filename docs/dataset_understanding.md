# Dataset Understanding & Data Quality Audit

**Source File:** `dataset/Users/users.csv`  
**Total Records:** 10,000  
**Total Columns:** 7  
**Schema Valid:** Yes  

---

## 1. Data Dictionary (Raw Schema)

| Column | Data Type | Unique Values | Missing / Empty | Description & Verified Observations |
| :--- | :--- | ---: | ---: | :--- |
| `user_id` | String (5-char hex) | 9,950 | 0 | Alphanumeric identifier; 50 collided IDs across 100 rows; 302 IDs resemble scientific notation (e.g., `141e5`). |
| `user_gender` | Categorical | 3 | 0 | Standardized labels: Male (5,536), Female (3,443), Other (1,021). |
| `user_age` | Integer | 50 | 0 | Range 16–65; mean 27.65, median 26.0. Includes 889 minors (<18). |
| `age_group` | Ordinal Categorical | 6 | 0 | 6 brackets (`16-17` to `55-65`). Verified 0 mismatches against `user_age`. |
| `country` | Categorical | 10 | 0 | 10 countries led by United States (3,019) and United Kingdom (1,510). |
| `location` | High-Card. String | 7,706 | 0 | Synthetic/city-level strings (avg ~1.3 users/location; top city appears 15 times). |
| `interests` | Multi-Valued String | — | 0 | Comma-separated list of 1–3 tags drawn from 13 distinct interest categories. |

---

## 2. Verified Data Quality Findings

### Confirmed Clean Areas
- **Zero Missing Values:** 0 empty or null cells across all 70,000 values.
- **Zero Age-Group Mismatches:** All 10,000 `user_age` values map accurately to their `age_group`.
- **Consistent Casing & Whitespace:** 0 leading/trailing whitespace errors and 0 inconsistent gender labels.
- **Zero Exact Full-Row Duplicates:** 0 identical duplicate rows.

### Confirmed Structural & Compliance Issues
1. **Identifier Collisions (`user_id`):** 50 `user_id` strings appear twice (9,950 unique IDs across 10,000 rows). Inspection shows only 7/50 pairs share the same country and 20/50 share gender—confirming birthday-paradox hex collisions across distinct user profiles.
2. **Spreadsheet Scientific-Notation Hazard:** 302 `user_id` values match `\d+e\d+` (e.g., 141e5, 9e830, 0e025, 5e657, 3e340), causing Excel to coerce `141e5` into `1.41E+07` unless explicitly read as strings.
3. **Multi-Valued `interests` Field:** 100% of records store 1–3 comma-separated tags (`1` tag: 3,365, `2` tags: 3,336, `3` tags: 3,299), requiring normalization before aggregation.
4. **Under-18 Compliance Cohort:** 889 users (8.89%) are aged 16–17 and must be explicitly gated in adult/restricted ad campaigns.
5. **High-Cardinality `location`:** 7,706 unique cities across 10,000 rows make city-level targeting sparse; country and macro-region tiers are more reliable.
