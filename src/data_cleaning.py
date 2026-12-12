"""Data cleaning, preprocessing, normalization, and feature engineering pipeline."""

import re
from pathlib import Path

import pandas as pd

from src.config import (
    AGE_GROUP_ORDER,
    COUNTRY_TO_REGION,
    LIFE_STAGE_MAP,
    PROCESSED_DIR,
    RAW_DATA_PATH,
    ensure_directories,
)

SCI_NOTATION_PATTERN = re.compile(r"^\d+e\d+$", re.IGNORECASE)


def clean_and_engineer_features(csv_path: Path = RAW_DATA_PATH) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Load raw users.csv safely, clean records, and generate normalized & feature-engineered datasets.

    Returns:
        users_cleaned: Clean profile table with surrogate keys, audit flags, and derived demographics.
        interests_exploded: Long-format table with one row per (record_id, interest).
        users_features: Profile table joined with 13 binary one-hot interest columns.
    """
    df = pd.read_csv(csv_path, dtype={"user_id": str}, keep_default_na=False)

    # Strip whitespace safely across string columns
    for col in ["user_id", "user_gender", "age_group", "country", "location", "interests"]:
        df[col] = df[col].astype(str).str.strip()

    df["user_age"] = pd.to_numeric(df["user_age"], errors="raise").astype(int)

    # Surrogate primary key to resolve 50 hex user_id collisions without losing distinct profiles
    df.insert(0, "record_id", [f"REC_{i:05d}" for i in range(1, len(df) + 1)])

    id_freq = df["user_id"].map(df["user_id"].value_counts())
    df["is_duplicate_user_id"] = id_freq > 1
    df["user_id_occurrence"] = df.groupby("user_id").cumcount() + 1
    df["is_sci_notation_risk"] = df["user_id"].apply(lambda x: bool(SCI_NOTATION_PATTERN.match(x)))

    # Compliance & demographic enrichment
    df["is_minor"] = df["user_age"] < 18
    df["life_stage"] = df["age_group"].map(LIFE_STAGE_MAP).fillna("Other")
    df["macro_region"] = df["country"].map(COUNTRY_TO_REGION).fillna("Other")

    # Enforce ordered categorical typing where useful before saving
    df["age_group"] = pd.Categorical(df["age_group"], categories=AGE_GROUP_ORDER, ordered=True)

    # Parse and normalize interests
    parsed_lists = df["interests"].apply(
        lambda s: sorted({tag.strip().lower() for tag in s.split(",") if tag.strip()})
    )
    df["interest_count"] = parsed_lists.apply(len)
    df["interests_normalized"] = parsed_lists.apply(lambda tags: ", ".join(tags))

    # Build long-format exploded interests table
    exploded_rows = []
    for rec_id, uid, gender, age, ag, country, region, is_minor, tags in zip(
        df["record_id"],
        df["user_id"],
        df["user_gender"],
        df["user_age"],
        df["age_group"],
        df["country"],
        df["macro_region"],
        df["is_minor"],
        parsed_lists,
    ):
        for tag in tags:
            exploded_rows.append(
                {
                    "record_id": rec_id,
                    "user_id": uid,
                    "user_gender": gender,
                    "user_age": age,
                    "age_group": ag,
                    "country": country,
                    "macro_region": region,
                    "is_minor": is_minor,
                    "interest": tag,
                }
            )
    interests_exploded = pd.DataFrame(exploded_rows)

    # One-hot encode all 13 unique interests
    all_interests = sorted({tag for tags in parsed_lists for tag in tags})
    interest_matrix = pd.DataFrame(
        {
            f"interest_{tag}": parsed_lists.apply(lambda tags, t=tag: int(t in tags))
            for tag in all_interests
        }
    )

    users_features = pd.concat([df, interest_matrix], axis=1)
    users_cleaned = df.copy()

    return users_cleaned, interests_exploded, users_features


def main() -> None:
    """Execute cleaning pipeline and write CSV outputs to data/processed/."""
    ensure_directories()
    users_cleaned, interests_exploded, users_features = clean_and_engineer_features()

    cleaned_path = PROCESSED_DIR / "users_cleaned.csv"
    exploded_path = PROCESSED_DIR / "user_interests_exploded.csv"
    features_path = PROCESSED_DIR / "users_features.csv"

    users_cleaned.to_csv(cleaned_path, index=False)
    interests_exploded.to_csv(exploded_path, index=False)
    users_features.to_csv(features_path, index=False)

    print(f"Saved {len(users_cleaned):,} cleaned records -> {cleaned_path}")
    print(f"Saved {len(interests_exploded):,} exploded interest rows -> {exploded_path}")
    print(f"Saved {len(users_features):,} feature-engineered records ({users_features.shape[1]} cols) -> {features_path}")


if __name__ == "__main__":
    main()
