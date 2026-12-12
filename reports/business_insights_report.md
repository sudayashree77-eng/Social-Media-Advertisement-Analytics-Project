# Executive Business Insights Report — Social Media Advertisement Analytics

**Prepared By:** Senior Data & Business Analytics Team  
**Dataset:** `dataset/Users/users.csv` (10,000 profiles; 9,950 unique `user_id`s)  
**Date:** December 10, 2026  

---

## 1. Executive Summary

An end-to-end audit, cleaning pipeline, exploratory analysis, and K-Means customer segmentation were executed across all **10,000 user records** in the Social Media Advertisement dataset. Key takeaways for marketing leadership:

1. **Core Addressable Demographic:** **72.53% (7,253 users)** are aged **18–34** (`25-34`: 4,137 / 41.37%; `18-24`: 3,116 / 31.16%), with a mean age of **27.65 years** (median **26**). Mature cohorts (`45-54`: 319 / 3.19%; `55-65`: 83 / 0.83%) represent only **4.02%** combined.
2. **Geographic Concentration:** The **United States (3,019 / 30.19%)** and **United Kingdom (1,510 / 15.10%)** together account for **45.29%** of the database, while **North America** (`4,019 / 40.19%`) and **Europe** (`2,710 / 27.10%`) drive **67.29%** of total reach.
3. **Under-18 Compliance Exposure:** **889 users (8.89%)** are aged **16–17** (`16-17` bracket), including **16.31%** (`~145` users) carrying `finance` interest tags. Compliance exclusion is mandatory for restricted financial and age-gated ad sets.
4. **Gender Distribution & Inclusivity:** The audience is **55.36% Male (5,536)**, **34.43% Female (3,443)**, and **10.21% Other (1,021)**. Over 1,000 non-binary/Other users require gender-neutral creative variants rather than binary-only ad sets.
5. **Interest Uniformity & Co-Occurrence Bundles:** All 13 interest categories appear at nearly uniform marginal penetration (**14.87% `finance`** to **15.79% `fitness`**), averaging **1.99 interests per user** (`1` tag: 3,365; `2` tags: 3,336; `3` tags: 3,299). Actionable differentiation emerges through **pairing** (`gaming + technology`: 198 users; `sports + technology`: 198 users; `fashion + lifestyle`: 188 users; `fitness + lifestyle`: 188 users; `health + news`: 188 users) and **K-Means customer personas**.

---

## 2. Verified Data Quality Assessment

| Audit Check | Verified Finding | Action Taken in Pipeline |
| :--- | :--- | :--- |
| **Missing / Null Values** | **0** missing cells across all 7 columns | Verified 100% completeness; automated assertions added |
| **Age vs. Age Group Consistency** | **0** mismatches across 10,000 rows (`16–65`) | Validated exact bracket bounds (`16-17` to `55-65`) |
| **Gender Labels & Whitespace** | **0** typos or leading/trailing whitespace | Standardized strictly to `Male`, `Female`, `Other` |
| **Duplicate `user_id` Collisions** | **50 `user_id` values** appear twice (9,950 unique IDs, 0 full-row duplicates) | Generated unique surrogate key `record_id` (`REC_00001`–`REC_10000`) & `is_duplicate_user_id` flag |
| **Scientific Notation Risk IDs** | **302 `user_id` values** match `\d+e\d+` (e.g., `141e5`) | Enforced `dtype={'user_id': str}` across all scripts & exports |
| **High-Cardinality `location`** | **7,706 unique cities** (top city `West Michael` = 15 users) | Aggregated geo targeting to 10 `country` and 4 `macro_region` tiers |

---

## 3. Demographic & Geographic Insights

### 3.1 Age Cohort Breakdown
- **`25-34` (4,137 | 41.37%):** Primary revenue-driving young professional tier; highest penetration in `health` (16.36%) and `technology` (16.07%).
- **`18-24` (3,116 | 31.16%):** High-volume Gen-Z / university cohort; strong in `lifestyle` (16.24%), `sports` (16.24%), and `fitness` (16.17%).
- **`35-44` (1,456 | 14.56%):** Mid-career segment; over-indexes in `food` (16.96%), `art` (16.76%), and `travel` (16.69%).
- **`16-17` (889 | 8.89%):** Teen cohort; high affinity for `technology` (17.55%), `fitness` (16.87%), and `travel` (16.65%). Must be gated via `is_minor` for restricted categories.
- **`45-54` (319 | 3.19%) & `55-65` (83 | 0.83%):** Niche mature segments; `55-65` shows elevated rates in `photography` (24.10%), `fitness` (19.28%), and `travel` (18.07%), while `45-54` leads in `fitness` (18.81%), `health` (18.81%), and `travel` (17.87%).

### 3.2 Country Market Tiers
| Tier | Markets | Combined Users | Share | Recommended Media Strategy |
| :--- | :--- | ---: | ---: | :--- |
| **Tier 1 (Scale Core)** | United States (3,019), United Kingdom (1,510) | 4,529 | 45.29% | Multi-persona full-funnel campaigns with segment-level creative split testing |
| **Tier 2 (Growth Markets)** | Canada (1,000), India (946), Germany (823), Australia (716) | 3,485 | 34.85% | Localized interest-bundle campaigns (`technology`, `fitness`, `health`, `fashion`) |
| **Tier 3 (Focused Niches)** | Brazil (607), Mexico (512), Japan (490), France (377) | 1,986 | 19.86% | Consolidate at macro-region or broad interest-pair level to avoid audience exhaustion |

---

## 4. Customer Segmentation & Persona Strategy (K = 7)

K-Means++ clustering on standardized age and 13 binary interest indicators achieved peak silhouette score at **K = 7 (`0.1556`)**, separating six crisp single-interest anchor personas (100% adoption, `6.39x–6.63x` lift) alongside one large multi-interest core lifestyle persona:

| Segment Persona | Size | Share | Avg Age | Anchor Interest(s) & Lift | Recommended Ad Creative & Offer |
| :--- | ---: | ---: | ---: | :--- | :--- |
| **Millennial Fitness & Lifestyle Enthusiasts** | 3,162 | 31.62% | 27.68 | Fitness (1.49x), Lifestyle (1.47x), Photography (1.45x), Travel (1.44x) | Aspirational short-form video combining wellness routines, travel gear, and lifestyle aesthetics |
| **Millennial Sports & Technology Enthusiasts** | 1,523 | 15.23% | 27.29 | Sports (100%, 6.57x), Technology (13.0%), Finance (11.6%) | Wearables, sports streaming, smart fitness gadgets, and fintech promotions (adult-only) |
| **Millennial News & Health Enthusiasts** | 1,346 | 13.46% | 27.72 | News (100%, 6.63x), Health (13.4%), Food (12.2%) | Editorial/native sponsored content on preventive health, nutrition, and trusted media |
| **Millennial Health & Photography Enthusiasts** | 1,180 | 11.80% | 28.06 | Health (100%, 6.54x), Lifestyle (12.9%), Photography (12.5%) | Clean-living, skincare, wellness supplements, and visual storytelling campaigns |
| **Millennial Food & Photography Enthusiasts** | 1,026 | 10.26% | 28.14 | Food (100%, 6.62x), Fashion (14.4%), Photography (14.2%) | High-visual culinary, meal-kit, dining, and creator-led recipe reels |
| **Millennial Technology & Gaming Enthusiasts** | 961 | 9.61% | 27.07 | Technology (100%, 6.39x), Gaming (15.5%), Fashion (14.3%) | Hardware launches, SaaS/app trials, peripheral bundles, and tech-lifestyle drops |
| **Millennial Gaming & Art Enthusiasts** | 802 | 8.02% | 27.57 | Gaming (100%, 6.44x), Art (15.2%), Fitness (15.1%) | Interactive playable ads, digital art/design tools, gaming communities, and esports merch |

---

## 5. Strategic Recommendations

1. **Adopt Compliance-First Audience Filtering:** Enable `is_minor = False` (`9,111` adult users) by default for finance, credit, and adult-lifestyle campaigns. Build separate age-appropriate creative tracks if targeting the `889` teen profiles (`16-17`).
2. **Replace Single-Interest Campaigns with Co-Occurrence Bundles:** Pair `gaming + technology` (198 users), `sports + technology` (198 users), `fashion + lifestyle` (188 users), and `fitness + lifestyle` (188 users) in dynamic carousel creatives to improve relevance over generic single-tag ads.
3. **Budget Allocation by Market Capacity:** Allocate ~45% of awareness/conversion budgets to **US + UK**, ~35% to **Canada, India, Germany, Australia**, and keep **France, Japan, Mexico, Brazil** on broader persona bundles to prevent high frequency/ad fatigue.
4. **Remediate Upstream `user_id` Generation:** Coordinate with engineering to migrate from 5-character hex IDs (which already produced **50 ID collisions** across 10,000 rows) to UUIDv4 and enforce string serialization in CSV exports.
5. **Phase 2 Telemetry Integration:** Join `record_id` / remediated `user_id` with campaign impression, click, and conversion logs (`CTR`, `CPC`, `ROAS`) so the dashboard evolves from reach & affinity planning into full closed-loop ROI optimization.
