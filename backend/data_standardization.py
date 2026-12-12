"""
Step 4: Data Standardization Module for Social Media Advertisement Analytics.

Normalizes whitespace, gender categories, country names, location text,
and comma-separated interests (applying spelling corrections only where verified).
"""

from __future__ import annotations

import re
from typing import Any

import pandas as pd

from backend.data_cleaning import run_data_cleaning
from backend.data_loading import DEFAULT_DATASET_PATH, load_dataset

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

INTEREST_SPELLING_MAP: dict[str, str] = {
    "fitnes": "fitness",
    "technolgy": "technology",
    "photograpy": "photography",
    "lifestlye": "lifestyle",
    "fasion": "fashion",
    "finace": "finance",
    "healt": "health",
}


def clean_whitespace(val: Any) -> str:
    """Trim leading/trailing whitespace and collapse internal multiple spaces."""
    return re.sub(r"\s+", " ", str(val).strip())


def standardize_gender(series: pd.Series) -> pd.Series:
    """Map gender strings to canonical 'Male', 'Female', or 'Other'."""
    return series.apply(lambda g: GENDER_CANONICAL_MAP.get(clean_whitespace(g).lower(), clean_whitespace(g).title()))


def standardize_country(series: pd.Series) -> pd.Series:
    """Map country labels to standardized canonical country names."""
    return series.apply(lambda c: COUNTRY_CANONICAL_MAP.get(clean_whitespace(c).lower(), clean_whitespace(c).title()))


def standardize_location(series: pd.Series) -> pd.Series:
    """Normalize location spacing and apply title casing."""
    return series.apply(lambda loc: clean_whitespace(loc).title())


def standardize_interests(series: pd.Series) -> pd.Series:
    """Lowercase, trim, deduplicate, sort, and fix verified typos in interest lists."""
    def _normalize_cell(raw: Any) -> str:
        tags: list[str] = []
        for token in str(raw).split(","):
            cleaned = clean_whitespace(token).lower()
            if not cleaned:
                continue
            cleaned = INTEREST_SPELLING_MAP.get(cleaned, cleaned)
            if cleaned not in tags:
                tags.append(cleaned)
        return ", ".join(sorted(tags))

    return series.apply(_normalize_cell)


def run_data_standardization(df: pd.DataFrame) -> pd.DataFrame:
    """Execute full Step 4 standardization across all text columns."""
    out = df.copy()
    for col in ["user_id", "age_group"]:
        out[col] = out[col].apply(clean_whitespace)

    out["user_gender"] = standardize_gender(out["user_gender"])
    out["country"] = standardize_country(out["country"])
    out["location"] = standardize_location(out["location"])
    out["interests_raw"] = out["interests"].apply(clean_whitespace)
    out["interests"] = standardize_interests(out["interests"])

    print("[Data Standardization] Standardized gender, country, location, and interest fields.")
    return out


def main() -> None:
    """Run Step 4 standalone after Step 3 cleaning."""
    df_raw = load_dataset(DEFAULT_DATASET_PATH)
    df_clean, _ = run_data_cleaning(df_raw)
    run_data_standardization(df_clean)


if __name__ == "__main__":
    main()
