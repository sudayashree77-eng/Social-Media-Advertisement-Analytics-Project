"""
Exploratory Data Analysis (Section 8) on cleaned_social_media_advertisement.csv.

Computes all 11 required analyses:
  1. Total number of users
  2. Gender distribution
  3. Age distribution
  4. Age-group distribution
  5. Country-wise user distribution
  6. Location-wise user distribution
  7. Popular customer interests
  8. Gender versus age group
  9. Country versus interests
 10. Age group versus interests
 11. Customer segments identification
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from backend.preprocessing import BACKEND_OUTPUT_DIR, CLEANED_CSV_PATH

AGE_GROUP_ORDER = ["16-17", "18-24", "25-34", "35-44", "45-54", "55-65"]
EDA_RESULTS_PATH = BACKEND_OUTPUT_DIR / "eda_analysis_results.json"


def get_interest_columns(df: pd.DataFrame) -> list[str]:
    """Return the 13 binary one-hot interest columns, excluding metadata."""
    return sorted(
        c for c in df.columns
        if c.startswith("interest_") and c != "interest_count"
    )


def analyze_total_users(df: pd.DataFrame) -> dict[str, Any]:
    """1. Total number of users (records vs. unique user_ids)."""
    return {
        "total_records": int(len(df)),
        "unique_record_ids": int(df["record_id"].nunique()),
        "unique_original_user_ids": int(df["user_id"].nunique()),
        "collided_user_id_rows": int(df["is_duplicate_user_id"].sum()),
        "adult_users_18_plus": int((~df["is_minor"]).sum()),
        "minor_users_16_17": int(df["is_minor"].sum()),
    }


def analyze_gender_distribution(df: pd.DataFrame) -> list[dict[str, Any]]:
    """2. Gender distribution counts and percentages."""
    total = len(df)
    counts = df["user_gender"].value_counts()
    return [
        {"gender": str(g), "count": int(c), "share_pct": round(int(c) / total * 100, 2)}
        for g, c in counts.items()
    ]


def analyze_age_distribution(df: pd.DataFrame) -> dict[str, Any]:
    """3. Age distribution descriptive stats and top single ages."""
    ages = df["user_age"]
    top_ages = ages.value_counts().head(5)
    return {
        "mean": round(float(ages.mean()), 2),
        "median": float(ages.median()),
        "std": round(float(ages.std()), 2),
        "min": int(ages.min()),
        "max": int(ages.max()),
        "q25": float(ages.quantile(0.25)),
        "q75": float(ages.quantile(0.75)),
        "top_5_ages": {str(int(k)): int(v) for k, v in top_ages.items()},
    }


def analyze_age_group_distribution(df: pd.DataFrame) -> list[dict[str, Any]]:
    """4. Age-group distribution ordered from 16-17 to 55-65."""
    total = len(df)
    counts = df["age_group"].value_counts()
    return [
        {
            "age_group": ag,
            "count": int(counts.get(ag, 0)),
            "share_pct": round(int(counts.get(ag, 0)) / total * 100, 2),
        }
        for ag in AGE_GROUP_ORDER
    ]


def analyze_country_distribution(df: pd.DataFrame) -> list[dict[str, Any]]:
    """5. Country-wise user distribution with macro-region and avg age."""
    total = len(df)
    grp = (
        df.groupby("country")
        .agg(
            count=("record_id", "count"),
            avg_age=("user_age", "mean"),
            minor_pct=("is_minor", "mean"),
            macro_region=("macro_region", "first"),
        )
        .sort_values("count", ascending=False)
    )
    return [
        {
            "country": str(country),
            "macro_region": str(row["macro_region"]),
            "count": int(row["count"]),
            "share_pct": round(int(row["count"]) / total * 100, 2),
            "avg_age": round(float(row["avg_age"]), 2),
            "minor_pct": round(float(row["minor_pct"]) * 100, 2),
        }
        for country, row in grp.iterrows()
    ]


def analyze_location_distribution(df: pd.DataFrame) -> dict[str, Any]:
    """6. Location-wise user distribution and cardinality concentration."""
    loc_counts = df["location"].value_counts()
    return {
        "unique_locations": int(df["location"].nunique()),
        "avg_users_per_location": round(len(df) / df["location"].nunique(), 2),
        "single_user_locations_count": int((loc_counts == 1).sum()),
        "top_10_locations": [
            {"location": str(loc), "count": int(cnt)}
            for loc, cnt in loc_counts.head(10).items()
        ],
    }


def analyze_popular_interests(df: pd.DataFrame) -> dict[str, Any]:
    """7. Popular customer interests, depth per user, and top co-occurring pairs."""
    interest_cols = get_interest_columns(df)
    names = [c.replace("interest_", "") for c in interest_cols]
    total = len(df)

    totals = sorted(
        [
            {
                "interest": n,
                "count": int(df[f"interest_{n}"].sum()),
                "penetration_pct": round(float(df[f"interest_{n}"].mean() * 100), 2),
            }
            for n in names
        ],
        key=lambda x: x["count"],
        reverse=True,
    )

    ic_counts = df["interest_count"].value_counts().sort_index()
    depth = [
        {"interest_count": int(k), "users": int(v), "share_pct": round(int(v) / total * 100, 2)}
        for k, v in ic_counts.items()
    ]

    mat = df[interest_cols].to_numpy(dtype=int)
    cooc = mat.T @ mat
    pairs = []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            cnt = int(cooc[i, j])
            pairs.append({"pair": f"{names[i]} + {names[j]}", "count": cnt, "share_pct": round(cnt / total * 100, 2)})
    pairs.sort(key=lambda x: x["count"], reverse=True)

    return {"ranking": totals, "interests_per_user": depth, "top_5_pairs": pairs[:5]}


def analyze_gender_vs_age_group(df: pd.DataFrame) -> list[dict[str, Any]]:
    """8. Gender versus age-group crosstab."""
    ct = pd.crosstab(df["age_group"], df["user_gender"]).reindex(AGE_GROUP_ORDER, fill_value=0)
    rows = []
    for ag in AGE_GROUP_ORDER:
        male = int(ct.loc[ag].get("Male", 0))
        female = int(ct.loc[ag].get("Female", 0))
        other = int(ct.loc[ag].get("Other", 0))
        tot = male + female + other
        rows.append(
            {
                "age_group": ag,
                "Male": male,
                "Female": female,
                "Other": other,
                "total": tot,
                "male_pct": round(male / tot * 100, 2) if tot else 0.0,
                "female_pct": round(female / tot * 100, 2) if tot else 0.0,
                "other_pct": round(other / tot * 100, 2) if tot else 0.0,
            }
        )
    return rows


def analyze_country_vs_interests(df: pd.DataFrame) -> list[dict[str, Any]]:
    """9. Country versus interests penetration and top 3 interests per country."""
    interest_cols = get_interest_columns(df)
    rates = df.groupby("country")[interest_cols].mean() * 100
    counts = df.groupby("country")["record_id"].count()
    results = []
    for country in counts.sort_values(ascending=False).index:
        row_rates = rates.loc[country].sort_values(ascending=False)
        top_3 = [
            {"interest": col.replace("interest_", ""), "pct": round(float(val), 2)}
            for col, val in row_rates.head(3).items()
        ]
        results.append({"country": str(country), "users": int(counts[country]), "top_3_interests": top_3})
    return results


def analyze_age_group_vs_interests(df: pd.DataFrame) -> list[dict[str, Any]]:
    """10. Age group versus interests penetration and top 3 interests per age cohort."""
    interest_cols = get_interest_columns(df)
    rates = df.groupby("age_group")[interest_cols].mean() * 100
    counts = df.groupby("age_group")["record_id"].count()
    results = []
    for ag in AGE_GROUP_ORDER:
        if ag not in rates.index:
            continue
        row_rates = rates.loc[ag].sort_values(ascending=False)
        top_3 = [
            {"interest": col.replace("interest_", ""), "pct": round(float(val), 2)}
            for col, val in row_rates.head(3).items()
        ]
        results.append({"age_group": ag, "users": int(counts[ag]), "top_3_interests": top_3})
    return results


def analyze_customer_segments(df: pd.DataFrame) -> list[dict[str, Any]]:
    """11. Customer segments summary based on derived persona groups."""
    total = len(df)
    interest_cols = get_interest_columns(df)
    grp = df.groupby("customer_segment")
    segments = []
    for seg_name, sub in grp:
        rates = (sub[interest_cols].mean() * 100).sort_values(ascending=False)
        segments.append(
            {
                "segment_name": str(seg_name),
                "users": int(len(sub)),
                "share_pct": round(len(sub) / total * 100, 2),
                "avg_age": round(float(sub["user_age"].mean()), 2),
                "top_country": str(sub["country"].value_counts().idxmax()),
                "top_3_interests": [
                    {"interest": c.replace("interest_", ""), "pct": round(float(v), 1)}
                    for c, v in rates.head(3).items()
                ],
            }
        )
    segments.sort(key=lambda x: x["users"], reverse=True)
    return segments


def run_eda_analysis(csv_path: Path | str = CLEANED_CSV_PATH) -> dict[str, Any]:
    """Execute all 11 EDA analyses and save JSON results."""
    df = pd.read_csv(csv_path, dtype={"user_id": str, "record_id": str})
    df["is_minor"] = df["is_minor"].astype(bool)
    df["is_duplicate_user_id"] = df["is_duplicate_user_id"].astype(bool)

    results = {
        "1_total_users": analyze_total_users(df),
        "2_gender_distribution": analyze_gender_distribution(df),
        "3_age_distribution": analyze_age_distribution(df),
        "4_age_group_distribution": analyze_age_group_distribution(df),
        "5_country_distribution": analyze_country_distribution(df),
        "6_location_distribution": analyze_location_distribution(df),
        "7_popular_interests": analyze_popular_interests(df),
        "8_gender_vs_age_group": analyze_gender_vs_age_group(df),
        "9_country_vs_interests": analyze_country_vs_interests(df),
        "10_age_group_vs_interests": analyze_age_group_vs_interests(df),
        "11_customer_segments": analyze_customer_segments(df),
    }

    EDA_RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    EDA_RESULTS_PATH.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"Saved 11-part EDA results -> {EDA_RESULTS_PATH}")
    return results


if __name__ == "__main__":
    run_eda_analysis()
