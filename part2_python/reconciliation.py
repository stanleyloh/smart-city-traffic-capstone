"""
Smart City Traffic Intelligence Capstone
Part 2 - Python Data Analytics

Milestone 9:
SQLite and Python dataset reconciliation.

Purpose:
    Validate the independently processed Python dataset
    against the Part 1 SQLite reference dataset.

Validation includes:
    1. Dataset dimensions
    2. Schema consistency
    3. Timestamp alignment
    4. Exact value comparisons
    5. Numeric tolerance comparisons
    6. Weather label ordering differences
    7. Null consistency
    8. Reconciliation report export
"""

import argparse
import logging

import numpy as np
import pandas as pd

from .config import (
    SQLITE_REFERENCE_FILE,
    CLEANED_DATA_FILE,
    PROCESSED_DATA_DIR,
    LOG_DIR,
    DEFAULT_LOG_LEVEL,
    NUMERIC_TOLERANCE,
)

from .logging_config import configure_logging


logger = logging.getLogger(__name__)


RECONCILIATION_LOG_FILE = (
    LOG_DIR / "reconciliation.log"
)

RECONCILIATION_REPORT_FILE = (
    PROCESSED_DATA_DIR / "sqlite_python_reconciliation.csv"
)

EXPECTED_ROWS = 40575


EXPECTED_COLUMNS = (
    "date_time",
    "traffic_volume",
    "holiday_corrected",
    "is_holiday",
    "temp",
    "temp_celsius",
    "rain_1h",
    "snow_1h",
    "clouds_all",
    "weather_main",
    "weather_description",
    "traffic_volume_anomaly",
    "weather_data_anomaly",
    "source_record_count",
    "eligible_weather_record_count",
    "temp_imputed",
)


INTEGER_COLUMNS = {
    "traffic_volume",
    "is_holiday",
    "traffic_volume_anomaly",
    "weather_data_anomaly",
    "source_record_count",
    "eligible_weather_record_count",
    "temp_imputed",
}


BOOLEAN_COLUMNS = {
    "is_holiday",
    "traffic_volume_anomaly",
    "weather_data_anomaly",
    "temp_imputed",
}


CONTINUOUS_COLUMNS = {
    "temp",
    "temp_celsius",
    "rain_1h",
    "snow_1h",
    "clouds_all",
}


WEATHER_COLUMNS = {
    "weather_main",
    "weather_description",
}


# ============================================================
# Load reconciliation datasets
# ============================================================

def load_dataset(file_path, dataset_name):

    logger.info(
        "Loading %s dataset: %s",
        dataset_name,
        file_path,
    )

    if not file_path.exists():

        raise FileNotFoundError(
            f"Dataset not found: {file_path}"
        )

    dataframe = pd.read_csv(
        file_path,
        keep_default_na=False,
        na_values=[""],
        low_memory=False,
    )

    logger.info(
        "%s dataset loaded. Rows=%s, Columns=%s",
        dataset_name,
        len(dataframe),
        len(dataframe.columns),
    )

    return dataframe


# ============================================================
# Structural validation
# ============================================================

def validate_structure(dataframe, dataset_name):

    logger.info(
        "Validating %s dataset structure.",
        dataset_name,
    )

    if len(dataframe) != EXPECTED_ROWS:

        raise ValueError(
            f"{dataset_name}: unexpected row count. "
            f"Actual={len(dataframe)}, "
            f"Expected={EXPECTED_ROWS}"
        )

    missing_columns = (
        set(EXPECTED_COLUMNS)
        - set(dataframe.columns)
    )

    unexpected_columns = (
        set(dataframe.columns)
        - set(EXPECTED_COLUMNS)
    )

    if missing_columns or unexpected_columns:

        raise ValueError(
            f"{dataset_name}: schema mismatch. "
            f"Missing={sorted(missing_columns)}, "
            f"Unexpected={sorted(unexpected_columns)}"
        )

    dataframe = dataframe.copy()

    dataframe["date_time"] = pd.to_datetime(
        dataframe["date_time"],
        errors="raise",
    )

    if dataframe["date_time"].isna().any():

        raise ValueError(
            f"{dataset_name}: missing timestamps detected."
        )

    if dataframe["date_time"].duplicated().any():

        raise ValueError(
            f"{dataset_name}: duplicate timestamps detected."
        )

    logger.info(
        "%s structural validation PASSED.",
        dataset_name,
    )

    return dataframe


# ============================================================
# Numeric and Boolean conversion
# ============================================================

def convert_numeric(series, column):

    if column in BOOLEAN_COLUMNS:

        boolean_mapping = {
            "true": "1",
            "false": "0",
        }

        series = (
            series.astype("string")
            .str.strip()
            .str.lower()
            .replace(boolean_mapping)
        )

    return pd.to_numeric(
        series,
        errors="raise",
    ).to_numpy(
        dtype=float,
        na_value=np.nan,
    )


# ============================================================
# Normalise combined weather labels
# ============================================================

def normalise_weather(value):

    if pd.isna(value):
        return None

    return tuple(
        sorted(
            item.strip()
            for item in str(value).split(",")
            if item.strip()
        )
    )


# ============================================================
# Individual column reconciliation
# ============================================================

def compare_column(
    reference_series,
    python_series,
    column,
):

    total_rows = len(reference_series)

    reference_nulls = (
        reference_series.isna().to_numpy()
    )

    python_nulls = (
        python_series.isna().to_numpy()
    )

    both_null = (
        reference_nulls & python_nulls
    )

    null_mismatch = (
        reference_nulls ^ python_nulls
    )

    both_valid = (
        ~reference_nulls & ~python_nulls
    )

    exact_matches = int(both_null.sum())

    numeric_tolerance_matches = 0
    order_only_matches = 0
    value_mismatches = 0

    if column in (
        INTEGER_COLUMNS | CONTINUOUS_COLUMNS
    ):

        reference_values = convert_numeric(
            reference_series,
            column,
        )

        python_values = convert_numeric(
            python_series,
            column,
        )

        exact_mask = (
            both_valid
            & (reference_values == python_values)
        )

        exact_matches += int(exact_mask.sum())

        tolerance_mask = np.zeros(
            total_rows,
            dtype=bool,
        )

        if column in CONTINUOUS_COLUMNS:

            tolerance_mask = (
                both_valid
                & ~exact_mask
                & np.isclose(
                    reference_values,
                    python_values,
                    atol=NUMERIC_TOLERANCE,
                    rtol=0,
                    equal_nan=False,
                )
            )

            numeric_tolerance_matches = int(
                tolerance_mask.sum()
            )

        mismatch_mask = (
            both_valid
            & ~exact_mask
            & ~tolerance_mask
        )

        value_mismatches = int(
            mismatch_mask.sum()
        )

    else:

        for index in np.flatnonzero(both_valid):

            reference_value = reference_series.iloc[index]
            python_value = python_series.iloc[index]

            if reference_value == python_value:

                exact_matches += 1

            elif (
                column in WEATHER_COLUMNS
                and normalise_weather(reference_value)
                == normalise_weather(python_value)
            ):

                order_only_matches += 1

            else:

                value_mismatches += 1

                if value_mismatches <= 5:

                    logger.debug(
                        "Value mismatch. Column=%s, "
                        "Timestamp=%s, SQLite=%s, Python=%s",
                        column,
                        reference_series.index[index],
                        reference_value,
                        python_value,
                    )

    null_mismatches = int(
        null_mismatch.sum()
    )

    accepted_matches = (
        exact_matches
        + numeric_tolerance_matches
        + order_only_matches
    )

    uncompared_rows = (
        total_rows
        - accepted_matches
        - null_mismatches
        - value_mismatches
    )

    validation_status = (
        "PASS"
        if (
            accepted_matches == total_rows
            and null_mismatches == 0
            and value_mismatches == 0
            and uncompared_rows == 0
        )
        else "FAIL"
    )

    logger.info(
        "Column=%s | Exact=%s | Numeric tolerance=%s | "
        "Order only=%s | Null mismatches=%s | "
        "Value mismatches=%s | Status=%s",
        column,
        exact_matches,
        numeric_tolerance_matches,
        order_only_matches,
        null_mismatches,
        value_mismatches,
        validation_status,
    )

    return {
        "Column_Name": column,
        "Total_Rows": total_rows,
        "Exact_Matches": exact_matches,
        "Numeric_Tolerance_Matches": (
            numeric_tolerance_matches
        ),
        "Order_Only_Matches": order_only_matches,
        "Null_Mismatches": null_mismatches,
        "Value_Mismatches": value_mismatches,
        "Uncompared_Rows": uncompared_rows,
        "Total_Accepted_Matches": accepted_matches,
        "Validation_Status": validation_status,
    }


# ============================================================
# Reconciliation orchestration
# ============================================================

def run_reconciliation():

    logger.info("=" * 65)
    logger.info("SQLITE-PYTHON RECONCILIATION STARTED")
    logger.info("=" * 65)

    reference_dataframe = load_dataset(
        SQLITE_REFERENCE_FILE,
        "SQLite reference",
    )

    python_dataframe = load_dataset(
        CLEANED_DATA_FILE,
        "Python processed",
    )

    reference_dataframe = validate_structure(
        reference_dataframe,
        "SQLite reference",
    )

    python_dataframe = validate_structure(
        python_dataframe,
        "Python processed",
    )

    # Compare timestamp sets before aligning rows.

    reference_timestamps = set(
        reference_dataframe["date_time"]
    )

    python_timestamps = set(
        python_dataframe["date_time"]
    )

    missing_in_python = (
        reference_timestamps - python_timestamps
    )

    unexpected_in_python = (
        python_timestamps - reference_timestamps
    )

    logger.info(
        "Timestamp reconciliation | "
        "Missing in Python=%s | Unexpected in Python=%s",
        len(missing_in_python),
        len(unexpected_in_python),
    )

    if missing_in_python or unexpected_in_python:

        raise ValueError(
            "Timestamp reconciliation failed."
        )

    # Align observations by timestamp rather than row order.

    reference_dataframe = (
        reference_dataframe
        .set_index("date_time", drop=False)
        .sort_index()
    )

    python_dataframe = (
        python_dataframe
        .set_index("date_time", drop=False)
        .sort_index()
    )

    logger.info(
        "Timestamp alignment PASSED. "
        "Matched observations=%s",
        len(reference_dataframe),
    )

    results = []

    for column in EXPECTED_COLUMNS:

        result = compare_column(
            reference_dataframe[column],
            python_dataframe[column],
            column,
        )

        results.append(result)

    report_dataframe = pd.DataFrame(results)

    total_cells = int(
        report_dataframe["Total_Rows"].sum()
    )

    total_exact = int(
        report_dataframe["Exact_Matches"].sum()
    )

    total_numeric_tolerance = int(
        report_dataframe[
            "Numeric_Tolerance_Matches"
        ].sum()
    )

    total_order_only = int(
        report_dataframe["Order_Only_Matches"].sum()
    )

    total_accepted = int(
        report_dataframe[
            "Total_Accepted_Matches"
        ].sum()
    )

    total_null_mismatches = int(
        report_dataframe["Null_Mismatches"].sum()
    )

    total_value_mismatches = int(
        report_dataframe["Value_Mismatches"].sum()
    )

    total_uncompared = int(
        report_dataframe["Uncompared_Rows"].sum()
    )

    passed_columns = int(
        (
            report_dataframe["Validation_Status"]
            == "PASS"
        ).sum()
    )

    failed_columns = (
        len(report_dataframe) - passed_columns
    )

    match_rate = (
        total_accepted / total_cells * 100
    )

    # Export validation evidence.

    RECONCILIATION_REPORT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    report_dataframe.to_csv(
        RECONCILIATION_REPORT_FILE,
        index=False,
        encoding="utf-8",
    )

    print()
    print("=" * 65)
    print("SQLITE-PYTHON RECONCILIATION SUMMARY")
    print("=" * 65)

    print(f"Matched timestamps       : {EXPECTED_ROWS:,}")
    print(f"Compared columns         : {len(results)}")
    print(f"Total compared cells     : {total_cells:,}")
    print(f"Exact matches            : {total_exact:,}")
    print(
        f"Numeric tolerance matches: "
        f"{total_numeric_tolerance:,}"
    )
    print(f"Order-only matches       : {total_order_only:,}")
    print(f"Total accepted matches   : {total_accepted:,}")
    print(f"Null mismatches          : {total_null_mismatches:,}")
    print(f"Value mismatches         : {total_value_mismatches:,}")
    print(f"Uncompared cells         : {total_uncompared:,}")
    print(f"Accepted match rate      : {match_rate:.6f}%")
    print(f"Passed columns           : {passed_columns}")
    print(f"Failed columns           : {failed_columns}")

    print()
    print(
        report_dataframe.to_string(
            index=False
        )
    )

    print()
    print(
        "Reconciliation report:",
        RECONCILIATION_REPORT_FILE,
    )

    logger.info(
        "Reconciliation summary | Cells=%s | "
        "Accepted=%s | Match rate=%.6f%% | "
        "Passed columns=%s | Failed columns=%s",
        total_cells,
        total_accepted,
        match_rate,
        passed_columns,
        failed_columns,
    )

    if (
        failed_columns > 0
        or total_accepted != total_cells
    ):

        raise ValueError(
            "SQLite-Python reconciliation FAILED. "
            "Review the exported reconciliation report."
        )

    logger.info("=" * 65)
    logger.info("SQLITE-PYTHON RECONCILIATION PASSED")
    logger.info("=" * 65)

    return report_dataframe


# ============================================================
# Application entry point
# ============================================================

def main():

    parser = argparse.ArgumentParser(
        description="SQLite-Python Dataset Reconciliation"
    )

    parser.add_argument(
        "--log-level",
        choices=[
            "DEBUG",
            "INFO",
            "WARNING",
            "ERROR",
        ],
        default=DEFAULT_LOG_LEVEL,
    )

    args = parser.parse_args()

    try:

        configure_logging(
            RECONCILIATION_LOG_FILE,
            args.log_level,
        )

        run_reconciliation()

        return 0

    except Exception:

        logger.error(
            "Reconciliation terminated unsuccessfully.",
            exc_info=True,
        )

        return 1


if __name__ == "__main__":
    raise SystemExit(main())