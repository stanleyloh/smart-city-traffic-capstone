
"""
Smart City Traffic Intelligence Capstone
Part 2 - Python Data Analytics

Module: data_cleaning.py

Purpose:
    Reproduce the validated SQLite data cleaning
    and hourly consolidation methodology from Part 1.
"""

import logging

import numpy as np
import pandas as pd

from .config import (
    KELVIN_OFFSET,
    TRAFFIC_ANOMALY_THRESHOLD,
)


logger = logging.getLogger(__name__)


# ============================================================
# Stage 1: Source data cleaning
# ============================================================

def clean_source_data(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:

    logger.info("Starting source data cleaning.")

    df = dataframe.copy()

    # --------------------------------------------------------
    # 1. Remove exact duplicates
    # --------------------------------------------------------

    original_rows = len(df)

    df = df.drop_duplicates().reset_index(drop=True)

    removed_rows = original_rows - len(df)

    logger.warning(
        "Removed %s exact duplicate records. Remaining rows=%s",
        removed_rows,
        len(df),
    )

    # --------------------------------------------------------
    # 2. Standardise categorical columns
    # --------------------------------------------------------

    categorical_columns = [
        "holiday",
        "weather_main",
        "weather_description",
    ]

    for column in categorical_columns:

        original = df[column].copy()

        df[column] = df[column].astype("string").str.strip()

        modified_rows = int(
            original.ne(df[column]).fillna(False).sum()
        )

        if modified_rows > 0:
            logger.warning(
                "Standardised %s records in column '%s'.",
                modified_rows,
                column,
            )
        else:
            logger.info(
                "Categorical validation: %s. No changes required.",
                column,
            )

    # --------------------------------------------------------
    # 3. Parse timestamps
    # --------------------------------------------------------

    df["date_time"] = pd.to_datetime(
        df["date_time"],
        format="%Y-%m-%d %H:%M:%S",
        errors="coerce",
    )

    invalid_timestamps = int(
        df["date_time"].isna().sum()
    )

    if invalid_timestamps > 0:
        raise ValueError(
            f"Detected {invalid_timestamps} invalid timestamps."
        )

    if not df["date_time"].eq(
        df["date_time"].dt.floor("h")
    ).all():
        raise ValueError(
            "Non-hourly timestamps detected."
        )

    logger.info(
        "Timestamp parsing completed. Invalid timestamps=%s",
        invalid_timestamps,
    )

    # --------------------------------------------------------
    # 4. Validate numerical columns
    # --------------------------------------------------------

    numerical_columns = [
        "temp",
        "rain_1h",
        "snow_1h",
        "clouds_all",
        "traffic_volume",
    ]

    for column in numerical_columns:

        converted = pd.to_numeric(
            df[column],
            errors="coerce",
        )

        invalid_count = int(
            (
                converted.isna()
                & df[column].notna()
            ).sum()
        )

        if invalid_count > 0:
            raise ValueError(
                f"Column '{column}' contains "
                f"{invalid_count} invalid numerical values."
            )

        if not np.isfinite(converted.dropna()).all():
            raise ValueError(
                f"Column '{column}' contains infinite values."
            )

        df[column] = converted

        logger.debug(
            "Numerical validation passed: %s",
            column,
        )

    # --------------------------------------------------------
    # 5. Treat invalid zero Kelvin temperatures
    # --------------------------------------------------------

    invalid_temp = df["temp"].eq(0)

    invalid_temp_count = int(
        invalid_temp.sum()
    )

    df.loc[invalid_temp, "temp"] = np.nan

    logger.warning(
        "Converted %s invalid zero Kelvin temperatures to null.",
        invalid_temp_count,
    )

    # --------------------------------------------------------
    # 6. Treat documented invalid rainfall reading
    # --------------------------------------------------------

    invalid_rain = (
        df["date_time"].eq(
            pd.Timestamp("2016-07-11 17:00:00")
        )
        & df["rain_1h"].sub(9831.3).abs().lt(0.0001)
    )

    invalid_rain_count = int(
        invalid_rain.sum()
    )

    df.loc[invalid_rain, "rain_1h"] = np.nan

    logger.warning(
        "Converted %s documented anomalous rainfall records to null.",
        invalid_rain_count,
    )

    # --------------------------------------------------------
    # 7. Flag traffic anomalies
    # --------------------------------------------------------

    df["traffic_volume_anomaly"] = (
        df["traffic_volume"] < TRAFFIC_ANOMALY_THRESHOLD
    ).astype("int64")

    flagged_traffic_records = int(
        df["traffic_volume_anomaly"].sum()
    )

    flagged_traffic_hours = int(
        df.loc[
            df["traffic_volume_anomaly"].eq(1),
            "date_time",
        ].nunique()
    )

    logger.warning(
        "Flagged %s traffic records across %s distinct hours. "
        "Records retained for transparency.",
        flagged_traffic_records,
        flagged_traffic_hours,
    )

    # --------------------------------------------------------
    # 8. Correct holiday labels
    # --------------------------------------------------------

    calendar_dates = df["date_time"].dt.normalize()

    holiday_records = df.loc[
        df["holiday"].ne("None"),
        ["date_time", "holiday"],
    ].copy()

    holiday_records["calendar_date"] = (
        holiday_records["date_time"].dt.normalize()
    )

    conflicting_labels = (
        holiday_records
        .groupby("calendar_date")["holiday"]
        .nunique()
    )

    if conflicting_labels.gt(1).any():
        raise ValueError(
            "Conflicting holiday labels detected."
        )

    holiday_mapping = (
        holiday_records
        .groupby("calendar_date")["holiday"]
        .first()
    )

    df["holiday_corrected"] = (
        calendar_dates
        .map(holiday_mapping)
        .fillna("None")
    )

    df["is_holiday"] = (
        df["holiday_corrected"].ne("None")
    ).astype("int64")

    corrected_records = int(
        df["holiday"]
        .ne(df["holiday_corrected"])
        .sum()
    )

    logger.warning(
        "Corrected holiday labels for %s records "
        "across %s identified holiday dates.",
        corrected_records,
        len(holiday_mapping),
    )

    # --------------------------------------------------------
    # 9. Flag documented weather anomaly signature
    # --------------------------------------------------------

    weather_anomaly = (
        df["temp"].sub(276.793).abs().lt(0.0001)
        & df["rain_1h"].eq(0)
        & df["snow_1h"].eq(0)
        & df["clouds_all"].eq(64)
        & df["weather_main"].eq("Clouds")
        & df["weather_description"].eq("broken clouds")
    )

    df["weather_data_anomaly"] = (
        weather_anomaly.astype("int64")
    )

    flagged_weather_records = int(
        df["weather_data_anomaly"].sum()
    )

    logger.warning(
        "Flagged %s anomalous weather records. "
        "These records will be excluded from weather aggregation.",
        flagged_weather_records,
    )

    # --------------------------------------------------------
    # 10. Convert Kelvin to Celsius
    # --------------------------------------------------------

    df["temp_celsius"] = (
        df["temp"] - KELVIN_OFFSET
    ).round(3)

    logger.info(
        "Temperature conversion completed."
    )

    # --------------------------------------------------------
    # 11. Validate cleaned source baseline
    # --------------------------------------------------------

    checks = {
        "Cleaned source rows": (
            len(df),
            48187,
        ),
        "Distinct timestamps": (
            df["date_time"].nunique(),
            40575,
        ),
        "Removed duplicates": (
            removed_rows,
            17,
        ),
        "Null temperature records": (
            int(df["temp"].isna().sum()),
            10,
        ),
        "Null rainfall records": (
            int(df["rain_1h"].isna().sum()),
            1,
        ),
        "Flagged traffic records": (
            flagged_traffic_records,
            60,
        ),
        "Flagged traffic hours": (
            flagged_traffic_hours,
            46,
        ),
        "Identified holiday dates": (
            len(holiday_mapping),
            53,
        ),
        "Corrected holiday records": (
            corrected_records,
            1348,
        ),
        "Flagged weather records": (
            flagged_weather_records,
            78,
        ),
    }

    validate_checks(
        checks,
        "Source data cleaning",
    )

    logger.info(
        "Source data cleaning completed. Rows=%s, Columns=%s",
        len(df),
        len(df.columns),
    )

    return df


# ============================================================
# Shared validation helper
# ============================================================

def validate_checks(
    checks: dict,
    stage_name: str,
) -> None:

    failed_checks = []

    for check_name, (actual, expected) in checks.items():

        if actual == expected:

            logger.info(
                "%s | Actual=%s | Expected=%s | PASS",
                check_name,
                actual,
                expected,
            )

        else:

            logger.error(
                "%s | Actual=%s | Expected=%s | FAIL",
                check_name,
                actual,
                expected,
            )

            failed_checks.append(check_name)

    if failed_checks:

        raise ValueError(
            f"{stage_name} validation failed: "
            f"{failed_checks}"
        )

    logger.info(
        "%s validation PASSED. Checks=%s",
        stage_name,
        len(checks),
    )


# ============================================================
# Weather label aggregation
# ============================================================

def combine_distinct_labels(
    values: pd.Series,
):

    unique_values = pd.unique(
        values.dropna()
    )

    if len(unique_values) == 0:
        return None

    return ",".join(
        str(value)
        for value in unique_values
    )


# ============================================================
# Stage 2: Hourly consolidation
# ============================================================

def consolidate_hourly(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:

    logger.info(
        "Starting hourly consolidation. Source rows=%s",
        len(dataframe),
    )

    df = dataframe.copy()

    # --------------------------------------------------------
    # 1. Validate repeated timestamp consistency
    # --------------------------------------------------------

    grouped = df.groupby(
        "date_time",
        sort=True,
    )

    if grouped["traffic_volume"].nunique().gt(1).any():
        raise ValueError(
            "Conflicting traffic volumes detected "
            "within the same timestamp."
        )

    if df["traffic_volume"].isna().any():
        raise ValueError(
            "Unexpected null traffic volume detected."
        )

    if grouped["holiday_corrected"].nunique().gt(1).any():
        raise ValueError(
            "Conflicting corrected holiday labels detected."
        )

    logger.info(
        "Repeated timestamp consistency validation passed."
    )

    # --------------------------------------------------------
    # 2. Consolidate traffic and holiday information
    # --------------------------------------------------------

    hourly = grouped.agg(
        traffic_volume=("traffic_volume", "max"),
        holiday_corrected=("holiday_corrected", "max"),
        is_holiday=("is_holiday", "max"),
        traffic_volume_anomaly=("traffic_volume_anomaly", "max"),
        weather_data_anomaly=("weather_data_anomaly", "max"),
        source_record_count=("traffic_volume", "size"),
    )

    # --------------------------------------------------------
    # 3. Exclude flagged weather observations
    # --------------------------------------------------------

    eligible_weather = df.loc[
        df["weather_data_anomaly"].eq(0)
    ].copy()

    logger.warning(
        "Excluded %s flagged source records from weather aggregation.",
        len(df) - len(eligible_weather),
    )

    # --------------------------------------------------------
    # 4. Aggregate eligible weather measurements
    # --------------------------------------------------------

    weather_hourly = (
        eligible_weather
        .groupby("date_time", sort=True)
        .agg(
            temp=("temp", "mean"),
            rain_1h=("rain_1h", "mean"),
            snow_1h=("snow_1h", "max"),
            clouds_all=("clouds_all", "mean"),
            weather_main=(
                "weather_main",
                combine_distinct_labels,
            ),
            weather_description=(
                "weather_description",
                combine_distinct_labels,
            ),
            eligible_weather_record_count=(
                "date_time",
                "size",
            ),
        )
    )

    # --------------------------------------------------------
    # 5. Join independent traffic and weather aggregates
    # --------------------------------------------------------

    hourly = hourly.join(
        weather_hourly,
        how="left",
    )

    hourly["eligible_weather_record_count"] = (
        hourly["eligible_weather_record_count"]
        .fillna(0)
        .astype("int64")
    )

    hourly["temp_celsius"] = (
        hourly["temp"] - KELVIN_OFFSET
    ).round(3)

    hourly = hourly.reset_index()

    # Preserve the Part 1 hourly schema and column order.

    hourly = hourly[
        [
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
        ]
    ]

    hourly = (
        hourly.sort_values("date_time")
        .reset_index(drop=True)
    )

    logger.warning(
        "Consolidated %s excess source records. "
        "Final hourly rows=%s",
        len(df) - len(hourly),
        len(hourly),
    )

    # --------------------------------------------------------
    # 6. Validate hourly baseline before imputation
    # --------------------------------------------------------

    checks = {
        "Total hourly rows": (
            len(hourly),
            40575,
        ),
        "Hourly columns": (
            len(hourly.columns),
            15,
        ),
        "Distinct timestamps": (
            hourly["date_time"].nunique(),
            40575,
        ),
        "Duplicate timestamps": (
            int(hourly["date_time"].duplicated().sum()),
            0,
        ),
        "Total source records": (
            int(hourly["source_record_count"].sum()),
            48187,
        ),
        "Eligible weather records": (
            int(hourly["eligible_weather_record_count"].sum()),
            48109,
        ),
        "Consolidated excess records": (
            len(df) - len(hourly),
            7612,
        ),
        "Null traffic hours": (
            int(hourly["traffic_volume"].isna().sum()),
            0,
        ),
        "Flagged traffic hours": (
            int(hourly["traffic_volume_anomaly"].sum()),
            46,
        ),
        "Flagged weather hours": (
            int(hourly["weather_data_anomaly"].sum()),
            78,
        ),
        "Holiday hours": (
            int(hourly["is_holiday"].sum()),
            1203,
        ),
        "Non-holiday hours": (
            int(hourly["is_holiday"].eq(0).sum()),
            39372,
        ),
        "Null temperature hours": (
            int(hourly["temp"].isna().sum()),
            84,
        ),
        "Null Celsius temperature hours": (
            int(hourly["temp_celsius"].isna().sum()),
            84,
        ),
        "Null rainfall hours": (
            int(hourly["rain_1h"].isna().sum()),
            75,
        ),
        "Null snowfall hours": (
            int(hourly["snow_1h"].isna().sum()),
            74,
        ),
        "Null cloud coverage hours": (
            int(hourly["clouds_all"].isna().sum()),
            74,
        ),
        "Null weather main hours": (
            int(hourly["weather_main"].isna().sum()),
            74,
        ),
        "Null weather description hours": (
            int(hourly["weather_description"].isna().sum()),
            74,
        ),
        "Hours without eligible weather": (
            int(
                hourly["eligible_weather_record_count"]
                .eq(0)
                .sum()
            ),
            74,
        ),
    }

    validate_checks(
        checks,
        "Hourly consolidation",
    )

    logger.info(
        "Hourly consolidation completed. Rows=%s, Columns=%s",
        len(hourly),
        len(hourly.columns),
    )

    return hourly
