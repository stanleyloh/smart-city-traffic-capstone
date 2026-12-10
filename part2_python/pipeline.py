
"""
Smart City Traffic Intelligence Capstone
Part 2 - Python Data Analytics

Module: pipeline.py
Purpose: Reproducible traffic data processing pipeline.

Milestone 7:
    1. Raw dataset loading
    2. Schema validation
    3. Initial data quality assessment
    4. Source data cleaning
    5. Hourly consolidation
    6. Missing value assessment
    7. Temperature imputation
    8. Imputation validation
    9. Final dataset validation
    10. Processed dataset export
    11. Feature engineering
    12. Engineered dataset export
    13. Automated visualisation generation
"""

import argparse
import logging
from pathlib import Path

import pandas as pd

from .config import (
    RAW_DATA_FILE,
    PIPELINE_LOG_FILE,
    EXPECTED_COLUMNS,
    DEFAULT_LOG_LEVEL,
)

from .logging_config import configure_logging

from .data_cleaning import (
    clean_source_data,
    consolidate_hourly,
)

from .missing_value_treatment import (
    assess_missing_values,
    impute_temperature,
    validate_imputation,
)

from .data_validation import (
    validate_final_dataset,
    export_processed_data,
)

from .feature_engineering import (
    engineer_features,
    export_feature_data,
)

from .visualisations import generate_visualisations

logger = logging.getLogger(__name__)


# ============================================================
# Stage 1: Raw dataset loading
# ============================================================

def load_raw_data(file_path: str | Path) -> pd.DataFrame:
    """
    Load the original traffic CSV dataset.

    Preserve literal 'None' holiday labels rather than
    interpreting them as missing values.
    """

    file_path = Path(file_path)

    logger.info("Loading raw traffic dataset: %s", file_path)

    try:
        dataframe = pd.read_csv(
            file_path,
            encoding="utf-8",
            keep_default_na=False,
            na_values=[""],
            low_memory=False,
            on_bad_lines="error",
        )

    except FileNotFoundError:
        logger.error(
            "Raw dataset not found: %s",
            file_path,
            exc_info=True,
        )
        raise

    except (
        OSError,
        UnicodeError,
        pd.errors.ParserError,
        pd.errors.EmptyDataError,
    ):
        logger.error(
            "Unable to load raw dataset: %s",
            file_path,
            exc_info=True,
        )
        raise

    logger.info(
        "Raw dataset loaded successfully. Rows=%s, Columns=%s",
        len(dataframe),
        len(dataframe.columns),
    )

    return dataframe


# ============================================================
# Stage 2: Schema validation
# ============================================================

def validate_schema(dataframe: pd.DataFrame) -> None:
    """
    Validate the expected source dataset schema.

    Raise an exception when required columns are missing
    or unexpected columns are present.
    """

    logger.info("Starting source schema validation.")

    actual_columns = dataframe.columns.tolist()

    missing_columns = [
        column
        for column in EXPECTED_COLUMNS
        if column not in actual_columns
    ]

    unexpected_columns = [
        column
        for column in actual_columns
        if column not in EXPECTED_COLUMNS
    ]

    logger.debug(
        "Expected columns: %s",
        EXPECTED_COLUMNS,
    )

    logger.debug(
        "Actual columns: %s",
        actual_columns,
    )

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    if unexpected_columns:
        raise ValueError(
            f"Unexpected source columns: {unexpected_columns}"
        )

    if len(actual_columns) != len(EXPECTED_COLUMNS):
        raise ValueError(
            "Source column count does not match expected schema."
        )

    if dataframe.empty:
        raise ValueError("Source dataset contains no records.")

    logger.info(
        "Schema validation PASSED. All %s expected columns present.",
        len(EXPECTED_COLUMNS),
    )


# ============================================================
# Stage 3: Initial data quality assessment
# ============================================================

def assess_raw_data(dataframe: pd.DataFrame) -> None:
    """
    Profile the raw dataset without modifying source records.
    """

    logger.info("Starting initial data quality assessment.")

    total_rows = len(dataframe)
    total_columns = len(dataframe.columns)

    null_counts = dataframe.isna().sum()

    duplicate_count = int(
        dataframe.duplicated().sum()
    )

    distinct_timestamps = int(
        dataframe["date_time"].nunique()
    )

    logger.info(
        "Dataset dimensions: %s rows x %s columns",
        total_rows,
        total_columns,
    )

    logger.info(
        "Total null values: %s",
        int(null_counts.sum()),
    )

    logger.info(
        "Distinct timestamps: %s",
        distinct_timestamps,
    )

    if duplicate_count > 0:
        logger.warning(
            "Detected %s exact duplicate records. "
            "No records removed during assessment.",
            duplicate_count,
        )

    for column in EXPECTED_COLUMNS:

        null_count = int(null_counts[column])

        distinct_count = int(
            dataframe[column].nunique(dropna=True)
        )

        logger.info(
            "Column=%s | Data type=%s | Nulls=%s | Distinct=%s",
            column,
            dataframe[column].dtype,
            null_count,
            distinct_count,
        )

        if null_count > 0:
            logger.warning(
                "Column '%s' contains %s missing values.",
                column,
                null_count,
            )

    # Validate against the known Part 1 source baseline.
    expected_rows = 48204
    expected_columns = 9
    expected_timestamps = 40575
    expected_duplicates = 17

    checks = {
        "Source row count": (
            total_rows,
            expected_rows,
        ),
        "Source column count": (
            total_columns,
            expected_columns,
        ),
        "Distinct timestamps": (
            distinct_timestamps,
            expected_timestamps,
        ),
        "Exact duplicate records": (
            duplicate_count,
            expected_duplicates,
        ),
        "Original null values": (
            int(null_counts.sum()),
            0,
        ),
    }

    failed_checks = 0

    for check_name, (actual, expected) in checks.items():

        if actual == expected:
            logger.info(
                "%s | Actual=%s | Expected=%s | PASS",
                check_name,
                actual,
                expected,
            )

        else:
            failed_checks += 1

            logger.warning(
                "%s | Actual=%s | Expected=%s | FAIL",
                check_name,
                actual,
                expected,
            )

    if failed_checks == 0:
        logger.info(
            "Raw data assessment PASSED. "
            "All Part 1 baseline checks matched."
        )
    else:
        raise ValueError(
            f"Raw data assessment failed: "
            f"{failed_checks} baseline checks did not match."
        )


# ============================================================
# Pipeline orchestration
# ============================================================

def run_pipeline(
    file_path: str | Path = RAW_DATA_FILE,
) -> pd.DataFrame:
    """
    Execute the reproducible traffic data pipeline.
    """

    logger.info("=" * 60)
    logger.info("TRAFFIC DATA PIPELINE STARTED")
    logger.info("=" * 60)

    # Stage 1: Load source data
    dataframe = load_raw_data(file_path)

    # Stage 2: Validate source schema
    validate_schema(dataframe)

    # Stage 3: Assess raw data
    assess_raw_data(dataframe)

    # Stage 4: Clean source data
    cleaned_dataframe = clean_source_data(dataframe)

    # Stage 5: Consolidate hourly observations
    hourly_dataframe = consolidate_hourly(
        cleaned_dataframe
    )

    # Stage 6: Assess missing values
    assess_missing_values(
        hourly_dataframe
    )

    # Stage 7: Impute documented missing temperatures
    final_dataframe = impute_temperature(
        hourly_dataframe
    )

    # Stage 8: Validate temperature imputation
    validate_imputation(
        final_dataframe
    )

    # Stage 9: Validate the final hourly dataset
    validate_final_dataset(
        final_dataframe
    )

    # Stage 10: Export validated dataset
    export_processed_data(
        final_dataframe
    )

    # Stage 11: Engineer analytical features
    feature_dataframe = engineer_features(
        final_dataframe
    )

    # Stage 12: Export engineered dataset
    export_feature_data(
        feature_dataframe
    )

    # Stage 13: Generate analytical visualisations
    generated_figures = generate_visualisations(
        feature_dataframe
    )

    logger.info(
        "Generated %s analytical figures.",
        len(generated_figures),
    )

    logger.info("=" * 60)
    logger.info("TRAFFIC DATA PIPELINE COMPLETED SUCCESSFULLY")
    logger.info("Milestone 7: Visualisation generation completed")
    logger.info("=" * 60)

    return feature_dataframe

# ============================================================
# Application entry point
# ============================================================

def main() -> int:

    parser = argparse.ArgumentParser(
        description="Smart City Traffic Data Pipeline"
    )

    parser.add_argument(
        "--input",
        type=Path,
        default=RAW_DATA_FILE,
        help="Path to the raw traffic CSV dataset.",
    )

    parser.add_argument(
        "--log-level",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        default=DEFAULT_LOG_LEVEL,
        help="Application logging level.",
    )

    args = parser.parse_args()

    try:
        configure_logging(
            PIPELINE_LOG_FILE,
            args.log_level,
        )

        run_pipeline(args.input)

        return 0

    except Exception:
        logger.error(
            "Traffic data pipeline terminated unsuccessfully.",
            exc_info=True,
        )

        return 1


if __name__ == "__main__":
    raise SystemExit(main())
