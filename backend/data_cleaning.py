"""
Step 3: Data Cleaning Module for Social Media Advertisement Analytics.

Provides reusable functions to audit missing values, full-row duplicates,
collided `user_id`s, null handling, and numeric age / invalid-record validation.
"""

from __future__ import annotations

from typing import Any

import pandas as pd

from backend.data_loading import DEFAULT_DATASET_PATH, load_dataset


def audit_missing_and_duplicates(df: pd.DataFrame) -> dict[str, Any]:
    """Identify missing/blank cells, full-row duplicates, and collided `user_id` values."""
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

    return {
        "missing_by_column": missing_by_col,
        "total_missing_cells": int(sum(missing_by_col.values())),
        "full_row_duplicates": full_row_dups,
        "duplicate_user_id_count": int(len(collided_ids)),
        "duplicate_user_id_extra_rows": int(collided_ids.sum() - len(collided_ids)),
        "sample_collision_id_rows": collision_samples,
    }


def handle_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    """Impute numeric nulls with median and categorical blanks with 'Unknown'."""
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
    """Validate `user_age` bounds (13-100) and flag invalid records."""
    out = df.copy()
    out["user_age"] = pd.to_numeric(out["user_age"], errors="coerce")
    invalid_age_mask = out["user_age"].isna() | (out["user_age"] < 13) | (out["user_age"] > 100)
    invalid_count = int(invalid_age_mask.sum())

    if invalid_count > 0:
        median_age = int(out.loc[~invalid_age_mask, "user_age"].median())
        out.loc[invalid_age_mask, "user_age"] = median_age

    out["user_age"] = out["user_age"].astype(int)
    out["is_invalid_record"] = invalid_age_mask
    return out, {"invalid_age_records": invalid_count}


def run_data_cleaning(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Execute full Step 3 cleaning workflow and return cleaned DataFrame plus audit report."""
    audit = audit_missing_and_duplicates(df)
    cleaned = handle_missing_values(df)
    cleaned, invalid_stats = validate_age_and_invalid_records(cleaned)
    audit.update(invalid_stats)

    print(
        f"[Data Cleaning] Missing cells: {audit['total_missing_cells']} | "
        f"Full-row duplicates: {audit['full_row_duplicates']} | "
        f"Collided user_ids: {audit['duplicate_user_id_count']} | "
        f"Invalid ages: {audit['invalid_age_records']}"
    )
    return cleaned, audit


def main() -> None:
    """Run Step 3 standalone against the staged original dataset."""
    df_raw = load_dataset(DEFAULT_DATASET_PATH)
    run_data_cleaning(df_raw)


if __name__ == "__main__":
    main()
