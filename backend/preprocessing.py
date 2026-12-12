"""
Backend Data Preprocessing Pipeline (Steps 1-7) for Social Media Advertisement Analytics.

Provides separate, reusable Python/Pandas/NumPy functions for:
  Step 1: Data Loading & Inspection
  Step 2: Data Understanding
  Step 3: Data Cleaning
  Step 4: Data Standardization
  Step 5: Data Manipulation & Feature Engineering
  Step 6: Data Validation & Quality Comparison
  Step 7: Export to backend/output/cleaned_social_media_advertisement.csv
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_CSV_PATH = BASE_DIR / "dataset" / "Users" / "users.csv"
BACKEND_OUTPUT_DIR = Path(__file__).resolve().parent / "output"
CLEANED_CSV_PATH = BACKEND_OUTPUT_DIR / "cleaned_social_media_advertisement.csv"
PREPROCESSING_SUMMARY_PATH = BACKEND_OUTPUT_DIR / "preprocessing_summary.json"

SCI_NOTATION_RE = re.compile(r"^\d+e\d+$", re.IGNORECASE)

AGE_GROUP_BOUNDS: dict[str, tuple[int, int]] = {
    "16-17": (16, 17),
    "18-24": (18, 24),
    "25-34": (25, 34),
    "35-44": (35, 44),
    "45-54": (45, 54),
    "55-65": (55, 65),
}

GENDER_CANONICAL_MAP: dict[str, str] = {
    "male": "Male",
    "m": "Male",
    "female": "Female",
    "f": "Female",
    "other": "Other",
    "non-binary": "Other",
}

COUNTRY_CANONICAL_MAP: dict[str, str] = {
    "united states": "United States",
    "usa": "United States",
    "us": "United States",
    "united kingdom": "United Kingdom",
    "uk": "United Kingdom",
    "canada": "Canada",
    "india": "India",
    "germany": "Germany",
    "australia": "Australia",
    "brazil": "Brazil",
    "mexico": "Mexico",
    "japan": "Japan",
    "france": "France",
}

MACRO_REGION_MAP: dict[str, str] = {
    "United States": "North America",
    "Canada": "North America",
    "Mexico": "Latin America",
    "Brazil": "Latin America",
    "United Kingdom": "Europe",
    "Germany": "Europe",
    "France": "Europe",
    "India": "Asia-Pacific",
    "Australia": "Asia-Pacific",
    "Japan": "Asia-Pacific",
}

# Verified spelling corrections applied only where reliably established
INTEREST_SPELLING_MAP: dict[str, str] = {
    "fitnes": "fitness",
    "technolgy": "technology",
    "photograpy": "photography",
    "lifestlye": "lifestyle",
    "fasion": "fashion",
    "finace": "finance",
    "healt": "health",
}


# ---------------------------------------------------------------------------
# STEP 1: DATA LOADING
# ---------------------------------------------------------------------------
def load_dataset(filepath: Path | str = RAW_CSV_PATH) -> pd.DataFrame:
    """
    Load the raw CSV dataset with explicit string typing for `user_id`
    to prevent spreadsheet/parser scientific-notation coercion.
    """
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"Dataset file not found: {path}")

    df = pd.read_csv(path, dtype={"user_id": str}, keep_default_na=False)
    if df.empty:
        raise ValueError(f"Loaded dataset is empty: {path}")
    return df


def inspect_dataset(df: pd.DataFrame) -> dict[str, Any]:
    """
    Inspect first 10 records, last 10 records, shape, column names, and data types.
    """
    info = {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "column_names": list(df.columns),
        "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
        "head_10": df.head(10).to_dict(orient="records"),
        "tail_10": df.tail(10).to_dict(orient="records"),
    }
    print(f"[Step 1] Shape: {info['rows']} rows x {info['columns']} columns")
    print(f"[Step 1] Columns: {info['column_names']}")
    print("[Step 1] Data Types:\n", df.dtypes)
    print("\n[Step 1] First 10 Records:\n", df.head(10).to_string(index=False))
    print("\n[Step 1] Last 10 Records:\n", df.tail(10).to_string(index=False))
    return info


# ---------------------------------------------------------------------------
# STEP 2: DATA UNDERSTANDING
# ---------------------------------------------------------------------------
def understand_dataset(df: pd.DataFrame) -> dict[str, Any]:
    """
    Generate descriptive statistics, unique value counts, category distributions,
    age-to-age_group mapping verification, and interest tag inspection.
    """
    ages = pd.to_numeric(df["user_age"], errors="coerce")
    unique_counts = {col: int(df[col].nunique()) for col in df.columns}

    age_by_group = (
        df.assign(user_age_num=ages)
        .groupby("age_group", observed=False)["user_age_num"]
        .agg(["count", "min", "max", "mean"])
        .round(2)
        .to_dict(orient="index")
    )

    all_tags = [
        tag.strip().lower()
        for cell in df["interests"].astype(str)
        for tag in cell.split(",")
        if tag.strip()
    ]
    interest_series = pd.Series(all_tags)

    summary = {
        "numeric_age_stats": {
            "count": int(ages.count()),
            "mean": round(float(ages.mean()), 2),
            "std": round(float(ages.std()), 2),
            "min": int(ages.min()),
            "25%": float(ages.quantile(0.25)),
            "50%": float(ages.median()),
            "75%": float(ages.quantile(0.75)),
            "max": int(ages.max()),
        },
        "unique_counts": unique_counts,
        "gender_distribution": {k: int(v) for k, v in df["user_gender"].value_counts().items()},
        "age_group_distribution": {k: int(v) for k, v in df["age_group"].value_counts().items()},
        "country_distribution": {k: int(v) for k, v in df["country"].value_counts().items()},
        "age_vs_age_group_ranges": age_by_group,
        "unique_interest_categories": sorted(interest_series.unique().tolist()),
        "interest_tag_counts": {k: int(v) for k, v in interest_series.value_counts().items()},
    }
    print(f"\n[Step 2] Unique counts: {unique_counts}")
    print(f"[Step 2] Age summary: {summary['numeric_age_stats']}")
    print(f"[Step 2] Distinct interest tags ({len(summary['unique_interest_categories'])}): {summary['unique_interest_categories']}")
    return summary


# ---------------------------------------------------------------------------
# STEP 3: DATA CLEANING
# ---------------------------------------------------------------------------
def audit_missing_and_duplicates(df: pd.DataFrame) -> dict[str, Any]:
    """
    Identify missing/blank values, full-row duplicates, and duplicate `user_id` collisions.
    """
    missing_by_col = {
        col: int((df[col].isna() | (df[col].astype(str).str.strip() == "")).sum())
        for col in df.columns
    }
    full_row_dups = int(df.duplicated().sum())

    id_counts = df["user_id"].astype(str).value_counts()
    collided_ids = id_counts[id_counts > 1]
    collision_samples = []
    if not collided_ids.empty:
        sample_id = str(collided_ids.index[0])
        collision_samples = df[df["user_id"].astype(str) == sample_id].to_dict(orient="records")

    audit = {
        "missing_by_column": missing_by_col,
        "total_missing_cells": int(sum(missing_by_col.values())),
        "full_row_duplicates": full_row_dups,
        "duplicate_user_id_count": int(len(collided_ids)),
        "duplicate_user_id_extra_rows": int(collided_ids.sum() - len(collided_ids)),
        "sample_collision_id_rows": collision_samples,
    }
    print(f"\n[Step 3] Missing cells: {audit['total_missing_cells']} | Full-row duplicates: {full_row_dups}")
    print(f"[Step 3] Collided user_ids: {audit['duplicate_user_id_count']} (affecting {audit['duplicate_user_id_count'] * 2} rows)")
    return audit


def handle_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    """
    Handle null or empty string values safely without altering valid records.
    Numeric nulls are imputed with median; categorical nulls are filled with 'Unknown'.
    """
    out = df.copy()
    for col in out.columns:
        if col == "user_age":
            numeric = pd.to_numeric(out[col], errors="coerce")
            if numeric.isna().any():
                numeric = numeric.fillna(numeric.median())
            out[col] = numeric.astype(int)
        else:
            blank_mask = out[col].isna() | (out[col].astype(str).str.strip() == "")
            if blank_mask.any():
                out.loc[blank_mask, col] = "Unknown"
    return out


def validate_age_and_invalid_records(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
    """
    Validate `user_age` values (expected integer range 13-100) and flag any invalid records.
    """
    out = df.copy()
    out["user_age"] = pd.to_numeric(out["user_age"], errors="coerce")
    invalid_age_mask = out["user_age"].isna() | (out["user_age"] < 13) | (out["user_age"] > 100)
    invalid_count = int(invalid_age_mask.sum())

    if invalid_count > 0:
        median_age = int(out.loc[~invalid_age_mask, "user_age"].median())
        out.loc[invalid_age_mask, "user_age"] = median_age

    out["user_age"] = out["user_age"].astype(int)
    out["is_invalid_record"] = invalid_age_mask
    stats = {"invalid_age_records": invalid_count}
    print(f"[Step 3] Invalid age records detected: {invalid_count}")
    return out, stats


# ---------------------------------------------------------------------------
# STEP 4: DATA STANDARDIZATION
# ---------------------------------------------------------------------------
def _clean_whitespace(val: Any) -> str:
    """Trim outer whitespace and collapse internal multiple spaces."""
    return re.sub(r"\s+", " ", str(val).strip())


def standardize_text_fields(df: pd.DataFrame) -> pd.DataFrame:
    """
    Standardize gender labels, country names, location formatting, and interest tags.
    Applies spelling corrections only from the verified INTEREST_SPELLING_MAP.
    """
    out = df.copy()
    for col in ["user_id", "user_gender", "age_group", "country", "location", "interests"]:
        out[col] = out[col].apply(_clean_whitespace)

    # Gender standardization
    out["user_gender"] = out["user_gender"].apply(
        lambda g: GENDER_CANONICAL_MAP.get(g.lower(), g.title())
    )

    # Country standardization
    out["country"] = out["country"].apply(
        lambda c: COUNTRY_CANONICAL_MAP.get(c.lower(), c.title())
    )

    # Location title-casing
    out["location"] = out["location"].apply(lambda loc: loc.title())

    # Interest normalization & verified spelling cleanup
    def normalize_interests(raw: str) -> str:
        tags = []
        for token in raw.split(","):
            cleaned = _clean_whitespace(token).lower()
            if not cleaned:
                continue
            cleaned = INTEREST_SPELLING_MAP.get(cleaned, cleaned)
            if cleaned not in tags:
                tags.append(cleaned)
        return ", ".join(sorted(tags))

    out["interests_raw"] = out["interests"]
    out["interests"] = out["interests"].apply(normalize_interests)
    print("[Step 4] Standardized gender, country, location, and interest text fields.")
    return out


# ---------------------------------------------------------------------------
# STEP 5: DATA MANIPULATION
# ---------------------------------------------------------------------------
def validate_and_fix_age_groups(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """
    Verify `age_group` matches `user_age`; correct any mismatch based on AGE_GROUP_BOUNDS.
    """
    out = df.copy()
    mismatches = 0

    def expected_group(age: int) -> str:
        for group, (lo, hi) in AGE_GROUP_BOUNDS.items():
            if lo <= age <= hi:
                return group
        return "Other"

    corrected_groups = []
    for age, current_ag in zip(out["user_age"], out["age_group"]):
        bounds = AGE_GROUP_BOUNDS.get(current_ag)
        if bounds is None or not (bounds[0] <= age <= bounds[1]):
            mismatches += 1
            corrected_groups.append(expected_group(age))
        else:
            corrected_groups.append(current_ag)

    out["age_group"] = corrected_groups
    print(f"[Step 5] Age-group vs user_age mismatches found & fixed: {mismatches}")
    return out, mismatches


def _assign_rule_segment(row: pd.Series) -> str:
    """Assign an interpretable marketing persona based on age cohort and primary interest."""
    age = int(row["user_age"])
    primary = str(row["primary_interest"]).lower()

    if age < 18:
        return "Gen-Z Teen Audience (Compliance Gated)"
    if primary in {"fitness", "health", "sports"}:
        return "Active Health & Wellness"
    if primary in {"technology", "gaming", "finance"}:
        return "Digital Tech, Gaming & Finance"
    if primary in {"fashion", "beauty", "lifestyle", "art", "photography"}:
        return "Creative Lifestyle & Style"
    return "Global Food, Travel & News"


def engineer_features_and_split_interests(df: pd.DataFrame) -> pd.DataFrame:
    """
    Preserve original `user_id`, handle scientific-notation risks, resolve collisions with
    surrogate `record_id`, split `interests` into separate columns and 13 binary indicators,
    and build customer segmentation & compliance columns.
    """
    out = df.copy()

    # Preserve original user_id safely and flag scientific-notation hazards (e.g., 141e5)
    out.insert(0, "record_id", [f"REC_{i:05d}" for i in range(1, len(out) + 1)])
    out["is_sci_notation_risk"] = out["user_id"].apply(lambda x: bool(SCI_NOTATION_RE.match(x)))
    out["user_id_excel_safe"] = out["user_id"].apply(lambda x: f"ID_{x}")

    id_freq = out["user_id"].map(out["user_id"].value_counts())
    out["is_duplicate_user_id"] = id_freq > 1
    out["user_id_occurrence"] = out.groupby("user_id").cumcount() + 1

    # Demographic & compliance derivations
    out["is_minor"] = out["user_age"] < 18
    out["macro_region"] = out["country"].map(MACRO_REGION_MAP).fillna("Other")
    out["age_tier"] = pd.cut(
        out["user_age"],
        bins=[0, 17, 24, 34, 44, 54, 120],
        labels=["Under 18", "Young Adult", "Early Career", "Mid-Career", "Established", "Mature"],
    ).astype(str)

    # Split multi-valued interests into separate columns
    split_tags = out["interests"].apply(lambda s: [t.strip() for t in s.split(",") if t.strip()])
    out["interest_count"] = split_tags.apply(len)
    out["primary_interest"] = split_tags.apply(lambda t: t[0] if len(t) > 0 else "none")
    out["secondary_interest"] = split_tags.apply(lambda t: t[1] if len(t) > 1 else "none")
    out["tertiary_interest"] = split_tags.apply(lambda t: t[2] if len(t) > 2 else "none")

    all_interests = sorted({tag for tags in split_tags for tag in tags})
    for tag in all_interests:
        out[f"interest_{tag}"] = split_tags.apply(lambda tags, t=tag: int(t in tags))

    # Customer segmentation column
    out["customer_segment"] = out.apply(_assign_rule_segment, axis=1)
    print(f"[Step 5] Engineered {len(all_interests)} binary interest columns, split tags, and customer segments.")
    return out


# ---------------------------------------------------------------------------
# STEP 6: DATA VALIDATION
# ---------------------------------------------------------------------------
def validate_cleaned_dataset(df_raw: pd.DataFrame, df_clean: pd.DataFrame) -> dict[str, Any]:
    """
    Re-check nulls, duplicates, transformed column invariants, and compare raw vs. cleaned datasets.
    """
    null_counts = {col: int(df_clean[col].isna().sum()) for col in df_clean.columns}
    empty_str_counts = {
        col: int((df_clean[col].astype(str).str.strip() == "").sum())
        for col in df_clean.select_dtypes(include=["object", "string"]).columns
    }

    assert sum(null_counts.values()) == 0, "Validation failed: null values remain!"
    assert df_clean["record_id"].nunique() == len(df_clean), "Validation failed: record_id not unique!"
    assert (df_clean["user_age"] >= 16).all() and (df_clean["user_age"] <= 65).all()

    interest_cols = sorted(
        c for c in df_clean.columns
        if c.startswith("interest_") and c != "interest_count"
    )
    row_interest_sums = df_clean[interest_cols].sum(axis=1)
    assert (row_interest_sums == df_clean["interest_count"]).all(), "Interest one-hot sum mismatch!"

    summary = {
        "raw_shape": {"rows": int(df_raw.shape[0]), "columns": int(df_raw.shape[1])},
        "cleaned_shape": {"rows": int(df_clean.shape[0]), "columns": int(df_clean.shape[1])},
        "remaining_null_cells": int(sum(null_counts.values())),
        "remaining_empty_strings": int(sum(empty_str_counts.values())),
        "unique_record_ids": int(df_clean["record_id"].nunique()),
        "unique_original_user_ids": int(df_clean["user_id"].nunique()),
        "duplicate_user_id_rows_flagged": int(df_clean["is_duplicate_user_id"].sum()),
        "sci_notation_risk_ids_protected": int(df_clean["is_sci_notation_risk"].sum()),
        "under_18_minors_flagged": int(df_clean["is_minor"].sum()),
        "interest_categories": [c.replace("interest_", "") for c in interest_cols],
        "segment_distribution": {k: int(v) for k, v in df_clean["customer_segment"].value_counts().items()},
        "validation_passed": True,
    }
    print(f"[Step 6] Validation PASSED: {summary['cleaned_shape']['rows']} rows x {summary['cleaned_shape']['columns']} columns, 0 nulls.")
    return summary


# ---------------------------------------------------------------------------
# STEP 7: EXPORT
# ---------------------------------------------------------------------------
def export_cleaned_data(
    df_clean: pd.DataFrame,
    summary: dict[str, Any],
    csv_path: Path = CLEANED_CSV_PATH,
    summary_path: Path = PREPROCESSING_SUMMARY_PATH,
) -> None:
    """Save the cleaned dataset CSV and preprocessing quality summary JSON."""
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    df_clean.to_csv(csv_path, index=False)
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"[Step 7] Exported cleaned dataset -> {csv_path}")
    print(f"[Step 7] Exported quality summary -> {summary_path}")


def run_preprocessing_pipeline(filepath: Path | str = RAW_CSV_PATH) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Run all 7 preprocessing steps end-to-end and export outputs."""
    df_raw = load_dataset(filepath)
    inspect_info = inspect_dataset(df_raw)
    understanding_info = understand_dataset(df_raw)
    clean_audit = audit_missing_and_duplicates(df_raw)

    df_step = handle_missing_values(df_raw)
    df_step, invalid_stats = validate_age_and_invalid_records(df_step)
    df_step = standardize_text_fields(df_step)
    df_step, ag_mismatches = validate_and_fix_age_groups(df_step)
    df_clean = engineer_features_and_split_interests(df_step)

    validation_summary = validate_cleaned_dataset(df_raw, df_clean)
    full_summary = {
        "step_1_inspection": {k: v for k, v in inspect_info.items() if k not in ("head_10", "tail_10")},
        "step_2_understanding": understanding_info,
        "step_3_cleaning_audit": {**clean_audit, **invalid_stats},
        "step_5_age_group_mismatches_fixed": ag_mismatches,
        "step_6_validation": validation_summary,
    }
    export_cleaned_data(df_clean, full_summary)
    return df_clean, full_summary


if __name__ == "__main__":
    run_preprocessing_pipeline()
