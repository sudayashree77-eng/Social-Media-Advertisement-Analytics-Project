"""
Step 1: Data Loading Module for Social Media Advertisement Analytics.

Loads the CSV dataset safely with explicit string typing for `user_id`
and inspects initial structural properties (head 10, tail 10, shape, columns, dtypes).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DATASET_PATH = BASE_DIR / "data" / "original_dataset.csv"


def load_dataset(filepath: Path | str = DEFAULT_DATASET_PATH) -> pd.DataFrame:
    """
    Load a CSV dataset into a Pandas DataFrame while preserving `user_id` as string.

    Args:
        filepath: Path to the CSV file.

    Returns:
        Loaded Pandas DataFrame.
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
    Display and return structural details: first 10 rows, last 10 rows,
    shape (rows, columns), column names, and column data types.
    """
    rows, cols = df.shape
    col_names = list(df.columns)
    dtypes = {col: str(dtype) for col, dtype in df.dtypes.items()}

    print(f"Dataset Shape: {rows:,} rows x {cols} columns")
    print(f"Column Names: {col_names}")
    print("\nData Types:")
    print(df.dtypes)
    print("\nFirst 10 Records:")
    print(df.head(10).to_string(index=False))
    print("\nLast 10 Records:")
    print(df.tail(10).to_string(index=False))

    return {
        "rows": int(rows),
        "columns": int(cols),
        "column_names": col_names,
        "dtypes": dtypes,
        "head_10": df.head(10).to_dict(orient="records"),
        "tail_10": df.tail(10).to_dict(orient="records"),
    }


def main() -> None:
    """Run Step 1 Data Loading & Inspection."""
    df = load_dataset()
    inspect_dataset(df)


if __name__ == "__main__":
    main()
