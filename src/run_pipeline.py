"""End-to-end analytics pipeline runner (Profiling -> Cleaning -> EDA -> Segmentation)."""

from src.data_cleaning import main as run_cleaning
from src.data_profiling import main as run_profiling
from src.eda_analysis import main as run_eda
from src.segmentation import main as run_segmentation


def main() -> None:
    """Execute the full Social Media Advertisement Analytics pipeline."""
    print("Step 1/4: Running Dataset Profiling & Quality Audit...")
    run_profiling()
    print("\nStep 2/4: Running Data Cleaning & Feature Engineering...")
    run_cleaning()
    print("\nStep 3/4: Running Exploratory Data Analysis & Chart Generation...")
    run_eda()
    print("\nStep 4/4: Running Customer Segmentation & Persona Modeling...")
    run_segmentation()
    print("\nAll pipeline stages completed successfully.")


if __name__ == "__main__":
    main()
