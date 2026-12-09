
"""
Smart City Traffic Intelligence Capstone
Part 2 - Python Data Analytics

Module: data_validation.py

Purpose:
    Validate the final hourly dataset against the
    Part 1 analytical baseline and export the results.
"""

import logging
from pathlib import Path

import pandas as pd

from .config import CLEANED_DATA_FILE

from .data_cleaning import validate_checks


logger = logging.getLogger(__name__)


# ============================================================
# Final hourly dataset validation
# ============================================================

def validate_final_dataset(
    dataframe: pd.DataFrame,
) -> None:

    logger.info(
        "Starting final hourly dataset validation."
    )

    df = dataframe

    earliest_timestamp = df["date_time"].min()

    latest_timestamp = df["date_time"].max()

    expected_timeline_hours = int(
        (
            latest_timestamp - earliest_timestamp
        ).total_seconds() / 3600
    ) + 1

    observed_hours = df["date_time"].nunique()

    missing_timeline_hours = (
        expected_timeline_hours - observed_hours
    )

    temporal_completeness = round(
        observed_hours
        / expected_timeline_hours
        * 100,
        4,
    )

    logger.warning(
        "Temporal coverage: %s observed hours, "
        "%s expected hours, %s missing hours. "
        "Completeness=%.4f%%. "
        "No artificial hourly records created.",
        observed_hours,
        expected_timeline_hours,
        missing_timeline_hours,
        temporal_completeness,
    )

    weather_columns = [
        "temp",
        "temp_celsius",
        "rain_1h",
        "snow_1h",
        "clouds_all",
        "weather_main",
        "weather_description",
    ]

    complete_weather_hours = int(
        df[weather_columns].notna().all(axis=1).sum()
    )

    complete_weather_percentage = round(
        complete_weather_hours / len(df) * 100,
        4,
    )

    def invalid_flags(column: str) -> int:

        return int(
            (~df[column].isin([0, 1])).sum()
        )

    # --------------------------------------------------------
    # Reproduce the 40 final Part 1 validation checks
    # --------------------------------------------------------

    checks = {
        "Total rows": (
            len(df),
            40575,
        ),
        "Total columns": (
            len(df.columns),
            16,
        ),
        "Distinct timestamps": (
            observed_hours,
            40575,
        ),
        "Duplicate timestamps": (
            int(df["date_time"].duplicated().sum()),
            0,
        ),
        "Null timestamps": (
            int(df["date_time"].isna().sum()),
            0,
        ),
        "Earliest timestamp": (
            earliest_timestamp,
            pd.Timestamp("2012-10-02 09:00:00"),
        ),
        "Latest timestamp": (
            latest_timestamp,
            pd.Timestamp("2018-09-30 23:00:00"),
        ),
        "Expected timeline hours": (
            expected_timeline_hours,
            52551,
        ),
        "Missing timeline hours": (
            missing_timeline_hours,
            11976,
        ),
        "Temporal completeness percentage": (
            temporal_completeness,
            77.2107,
        ),
        "Total source records": (
            int(df["source_record_count"].sum()),
            48187,
        ),
        "Total eligible weather records": (
            int(df["eligible_weather_record_count"].sum()),
            48109,
        ),
        "Null traffic volume": (
            int(df["traffic_volume"].isna().sum()),
            0,
        ),
        "Flagged traffic hours": (
            int(df["traffic_volume_anomaly"].sum()),
            46,
        ),
        "Flagged weather hours": (
            int(df["weather_data_anomaly"].sum()),
            78,
        ),
        "Holiday hours": (
            int(df["is_holiday"].eq(1).sum()),
            1203,
        ),
        "Non-holiday hours": (
            int(df["is_holiday"].eq(0).sum()),
            39372,
        ),
        "Null holiday labels": (
            int(df["holiday_corrected"].isna().sum()),
            0,
        ),
        "Null temperature": (
            int(df["temp"].isna().sum()),
            74,
        ),
        "Null Celsius temperature": (
            int(df["temp_celsius"].isna().sum()),
            74,
        ),
        "Null rainfall": (
            int(df["rain_1h"].isna().sum()),
            75,
        ),
        "Null snowfall": (
            int(df["snow_1h"].isna().sum()),
            74,
        ),
        "Null cloud coverage": (
            int(df["clouds_all"].isna().sum()),
            74,
        ),
        "Null weather main": (
            int(df["weather_main"].isna().sum()),
            74,
        ),
        "Null weather description": (
            int(df["weather_description"].isna().sum()),
            74,
        ),
        "Imputed temperature hours": (
            int(df["temp_imputed"].eq(1).sum()),
            10,
        ),
        "Hours without eligible weather": (
            int(
                df["eligible_weather_record_count"]
                .eq(0)
                .sum()
            ),
            74,
        ),
        "Complete weather hours": (
            complete_weather_hours,
            40500,
        ),
        "Complete weather percentage": (
            complete_weather_percentage,
            99.8152,
        ),
        "Invalid traffic anomaly flags": (
            invalid_flags("traffic_volume_anomaly"),
            0,
        ),
        "Invalid weather anomaly flags": (
            invalid_flags("weather_data_anomaly"),
            0,
        ),
        "Invalid holiday flags": (
            invalid_flags("is_holiday"),
            0,
        ),
        "Invalid temperature imputation flags": (
            invalid_flags("temp_imputed"),
            0,
        ),
        "Average traffic volume": (
            round(df["traffic_volume"].mean(), 4),
            3290.6505,
        ),
        "Minimum traffic volume": (
            int(df["traffic_volume"].min()),
            0,
        ),
        "Maximum traffic volume": (
            int(df["traffic_volume"].max()),
            7280,
        ),
        "Median traffic volume": (
            df["traffic_volume"].median(),
            3427,
        ),
        "Average temperature Kelvin": (
            round(df["temp"].mean(), 4),
            281.3864,
        ),
        "Minimum temperature Kelvin": (
            round(df["temp"].min(), 4),
            243.39,
        ),
        "Maximum temperature Kelvin": (
            round(df["temp"].max(), 4),
            310.07,
        ),
    }

    validate_checks(
        checks,
        "Final hourly dataset",
    )

    logger.info(
        "Final hourly dataset validation completed. "
        "Rows=%s, Columns=%s",
        len(df),
        len(df.columns),
    )


# ============================================================
# Export validated processed dataset
# ============================================================

def export_processed_data(
    dataframe: pd.DataFrame,
    output_path: str | Path = CLEANED_DATA_FILE,
) -> Path:

    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    logger.info(
        "Exporting validated hourly dataset: %s",
        output_path,
    )

    temporary_path = output_path.with_suffix(
        ".csv.tmp"
    )

    try:

        dataframe.to_csv(
            temporary_path,
            index=False,
            encoding="utf-8",
            date_format="%Y-%m-%d %H:%M:%S",
            na_rep="",
        )

        temporary_path.replace(output_path)

    except OSError:

        logger.error(
            "Unable to export processed dataset: %s",
            output_path,
            exc_info=True,
        )

        raise

    logger.info(
        "Processed dataset exported successfully. "
        "Rows=%s, Columns=%s, File=%s",
        len(dataframe),
        len(dataframe.columns),
        output_path,
    )

    return output_path
