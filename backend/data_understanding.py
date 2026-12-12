"""
Step 2: Data Understanding Module for Social Media Advertisement Analytics.

Performs descriptive statistics, unique value auditing, category distribution checks,
age vs. age_group relationship verification, and customer interest inspection.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

try:
    from backend.data_loading import DEFAULT_DATASET_PATH, load_dataset
except ModuleNotFoundError:
    from data_loading import DEFAULT_DATASET_PATH, load_dataset

OUTPUT_DIR = Path(__file__).resolve().parent / "output"
UNDERSTANDING_REPORT_PATH = OUTPUT_DIR / "data_understanding_summary.json"
AGE_GROUP_ORDER = ["16-17", "18-24", "25-34", "35-44", "45-54", "55-65"]


def generate_descriptive_statistics(df: pd.DataFrame) -> dict[str, Any]:
    """Compute numeric and categorical descriptive statistics."""
    ages = pd.to_numeric(df["user_age"], errors="coerce")
    numeric_stats = {
        "count": int(ages.count()),
        "mean": round(float(ages.mean()), 2),
        "std": round(float(ages.std()), 2),
        "min": int(ages.min()),
        "q25": float(ages.quantile(0.25)),
        "median": float(ages.median()),
        "q75": float(ages.quantile(0.75)),
        "max": int(ages.max()),
    }
    categorical_desc = df.drop(columns=["user_age"]).describe().to_dict()
    return {"numeric_age": numeric_stats, "categorical": categorical_desc}


def get_unique_value_summary(df: pd.DataFrame) -> dict[str, int]:
    """Return count of distinct values per column."""
    return {col: int(df[col].nunique()) for col in df.columns}


def get_category_distributions(df: pd.DataFrame) -> dict[str, dict[str, int]]:
    """Compute value counts for gender, age_group, and country."""
    ag_counts = df["age_group"].value_counts()
    ordered_ag = {ag: int(ag_counts.get(ag, 0)) for ag in AGE_GROUP_ORDER if ag in ag_counts.index}
    return {
        "user_gender": {str(k): int(v) for k, v in df["user_gender"].value_counts().items()},
        "age_group": ordered_ag,
        "country": {str(k): int(v) for k, v in df["country"].value_counts().items()},
    }


def analyze_age_and_age_group(df: pd.DataFrame) -> dict[str, Any]:
    """Verify exact min/max/mean age bounds inside each age_group bracket."""
    ages = pd.to_numeric(df["user_age"], errors="coerce")
    grouped = (
        df.assign(age_num=ages)
        .groupby("age_group", observed=False)["age_num"]
        .agg(["count", "min", "max", "mean"])
        .round(2)
    )
    summary = {}
    for ag in AGE_GROUP_ORDER:
        if ag in grouped.index:
            row = grouped.loc[ag]
            summary[ag] = {
                "count": int(row["count"]),
                "min_age": int(row["min"]),
                "max_age": int(row["max"]),
                "mean_age": float(row["mean"]),
            }
    return summary


def inspect_customer_interests(df: pd.DataFrame) -> dict[str, Any]:
    """Split comma-separated `interests` to inspect unique categories and counts per user."""
    parsed = df["interests"].astype(str).apply(
        lambda s: [tag.strip().lower() for tag in s.split(",") if tag.strip()]
    )
    per_user_dist = parsed.apply(len).value_counts().sort_index()
    all_tags = pd.Series([tag for tags in parsed for tag in tags])
    tag_counts = all_tags.value_counts()

    return {
        "unique_interest_count": int(all_tags.nunique()),
        "unique_interests": sorted(all_tags.unique().tolist()),
        "interests_per_user_distribution": {str(int(k)): int(v) for k, v in per_user_dist.items()},
        "interest_tag_frequencies": {str(k): int(v) for k, v in tag_counts.items()},
    }


def run_data_understanding(filepath: Path | str = DEFAULT_DATASET_PATH) -> dict[str, Any]:
    """Execute full Step 2 Data Understanding workflow and save JSON summary."""
    df = load_dataset(filepath)
    summary = {
        "dataset_path": str(filepath),
        "rows": int(len(df)),
        "columns": int(df.shape[1]),
        "descriptive_statistics": generate_descriptive_statistics(df),
        "unique_values": get_unique_value_summary(df),
        "category_distributions": get_category_distributions(df),
        "age_vs_age_group": analyze_age_and_age_group(df),
        "interests_inspection": inspect_customer_interests(df),
    }

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    UNDERSTANDING_REPORT_PATH.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print("=== Step 2: Data Understanding Summary ===")
    print("Unique counts:", summary["unique_values"])
    print("Age statistics:", summary["descriptive_statistics"]["numeric_age"])
    print("Age vs Age Group bounds:", summary["age_vs_age_group"])
    print(f"Distinct interests ({summary['interests_inspection']['unique_interest_count']}):",
          summary["interests_inspection"]["unique_interests"])
    print(f"Saved understanding summary -> {UNDERSTANDING_REPORT_PATH}")
    return summary


if __name__ == "__main__":
    run_data_understanding()
