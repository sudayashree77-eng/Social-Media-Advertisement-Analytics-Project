"""Shared configuration constants and paths for Social Media Advertisement Analytics."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DATA_PATH = BASE_DIR / "dataset" / "Users" / "users.csv"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
FIGURES_DIR = BASE_DIR / "reports" / "figures"
REPORTS_DIR = BASE_DIR / "reports"
DOCS_DIR = BASE_DIR / "docs"
NOTEBOOKS_DIR = BASE_DIR / "notebooks"

EXPECTED_COLUMNS = [
    "user_id",
    "user_gender",
    "user_age",
    "age_group",
    "country",
    "location",
    "interests",
]

AGE_GROUP_ORDER = ["16-17", "18-24", "25-34", "35-44", "45-54", "55-65"]

AGE_GROUP_BOUNDS = {
    "16-17": (16, 17),
    "18-24": (18, 24),
    "25-34": (25, 34),
    "35-44": (35, 44),
    "45-54": (45, 54),
    "55-65": (55, 65),
}

LIFE_STAGE_MAP = {
    "16-17": "Teen (16-17)",
    "18-24": "Young Adult (18-24)",
    "25-34": "Early Career (25-34)",
    "35-44": "Mid-Career (35-44)",
    "45-54": "Established (45-54)",
    "55-65": "Mature (55-65)",
}

COUNTRY_TO_REGION = {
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


def ensure_directories() -> None:
    """Create output directories if they do not exist."""
    for directory in (PROCESSED_DIR, FIGURES_DIR, REPORTS_DIR, DOCS_DIR, NOTEBOOKS_DIR):
        directory.mkdir(parents=True, exist_ok=True)


def get_interest_columns(df) -> list[str]:
    """Return sorted binary one-hot interest indicator columns, excluding metadata fields."""
    return sorted(
        c for c in df.columns
        if c.startswith("interest_") and c != "interest_count"
    )
