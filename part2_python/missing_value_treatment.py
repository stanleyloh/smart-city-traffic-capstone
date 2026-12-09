
"""
Smart City Traffic Intelligence Capstone
Part 2 - Python Data Analytics

Module: missing_value_treatment.py

Purpose:
    Reproduce the documented temperature imputation
    methodology from Part 1 while preserving missing
    weather observations and data quality indicators.
"""

import logging

import numpy as np
import pandas as pd

from .config import KELVIN_OFFSET

from .data_cleaning import validate_checks


logger = logging.getLogger(__name__)


# ============================================================
# Documented temperature imputation blocks
# ============================================================

TEMPERATURE_IMPUTATION_BLOCKS = [
    {
        "name": "Block 1",
        "start": "2014-01-31 03:00:00",
        "end": "2014-01-31 06:00:00",
        "expected_hours": 4,
        "previous_temperature": 255.930,
        "next_temperature": 255.930,
    },
    {
        "name": "Block 2",
        "start": "2014-02-02 03:00:00",
        "end": "2014-02-02 08:00:00",
        "expected_hours": 6,
        "previous_temperature": 255.370,
        "next_temperature": 255.620,
    },
]


# ============================================================
# Stage 1: Missing-value assessment
# ============================================================

def assess_missing_values(
    dataframe: pd.DataFrame,
) -> None:

    logger.info(
        "Starting hourly missing-value assessment."
    )

    missing_counts = dataframe.isna().sum()

    for column, missing_count in missing_counts.items():

        missing_count = int(missing_count)

        if missing_count > 0:

            missing_percentage = (
                missing_count / len(dataframe) * 100
            )

            logger.warning(
                "Column=%s | Missing=%s | Percentage=%.4f%%",
                column,
                missing_count,
                missing_percentage,
            )

        else:

            logger.debug(
                "Column=%s | Missing=0",
                column,
            )

    logger.info(
        "Missing-value assessment completed."
    )


# ============================================================
# Stage 2: Temperature imputation
# ============================================================

def impute_temperature(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:

    logger.info(
        "Starting documented temperature imputation."
    )

    df = dataframe.copy()

    original_missing_temp = int(
        df["temp"].isna().sum()
    )

    original_missing_celsius = int(
        df["temp_celsius"].isna().sum()
    )

    validate_checks(
        {
            "Original hourly records": (
                len(df),
                40575,
            ),
            "Original missing temperature hours": (
                original_missing_temp,
                84,
            ),
            "Original missing Celsius hours": (
                original_missing_celsius,
                84,
            ),
            "Duplicate timestamps": (
                int(df["date_time"].duplicated().sum()),
                0,
            ),
        },
        "Pre-imputation assessment",
    )

    df["temp_imputed"] = 0

    df = (
        df.sort_values("date_time")
        .set_index("date_time")
    )

    weather_columns = [
        "rain_1h",
        "snow_1h",
        "clouds_all",
        "weather_main",
        "weather_description",
    ]

    total_imputed = 0

    # --------------------------------------------------------
    # Process each documented missing temperature block
    # --------------------------------------------------------

    for block in TEMPERATURE_IMPUTATION_BLOCKS:

        block_name = block["name"]

        start_time = pd.Timestamp(
            block["start"]
        )

        end_time = pd.Timestamp(
            block["end"]
        )

        expected_hours = block["expected_hours"]

        previous_time = (
            start_time - pd.Timedelta(hours=1)
        )

        next_time = (
            end_time + pd.Timedelta(hours=1)
        )

        missing_timestamps = pd.date_range(
            start=start_time,
            end=end_time,
            freq="h",
        )

        if len(missing_timestamps) != expected_hours:

            raise ValueError(
                f"{block_name}: Incorrect block duration."
            )

        required_timestamps = (
            pd.DatetimeIndex([previous_time])
            .append(missing_timestamps)
            .append(pd.DatetimeIndex([next_time]))
        )

        if not required_timestamps.isin(df.index).all():

            raise ValueError(
                f"{block_name}: Required timestamps missing."
            )

        previous_temp = df.at[
            previous_time,
            "temp",
        ]

        next_temp = df.at[
            next_time,
            "temp",
        ]

        # Validate the surrounding observations.

        if pd.isna(previous_temp) or pd.isna(next_temp):

            raise ValueError(
                f"{block_name}: Invalid boundary temperature."
            )

        if not np.isclose(
            previous_temp,
            block["previous_temperature"],
            atol=0.0001,
            rtol=0,
        ):

            raise ValueError(
                f"{block_name}: Previous boundary mismatch."
            )

        if not np.isclose(
            next_temp,
            block["next_temperature"],
            atol=0.0001,
            rtol=0,
        ):

            raise ValueError(
                f"{block_name}: Next boundary mismatch."
            )

        boundary_rows = df.loc[
            [previous_time, next_time]
        ]

        if boundary_rows["weather_data_anomaly"].ne(0).any():

            raise ValueError(
                f"{block_name}: Flagged boundary weather."
            )

        logger.debug(
            "%s boundaries: Previous=%s (%.3f K), "
            "Next=%s (%.3f K)",
            block_name,
            previous_time,
            previous_temp,
            next_time,
            next_temp,
        )

        # Validate eligibility of the missing observations.

        target_rows = df.loc[
            missing_timestamps
        ]

        if not target_rows["temp"].isna().all():

            raise ValueError(
                f"{block_name}: Non-missing temperature "
                "would be overwritten."
            )

        if not target_rows["temp_celsius"].isna().all():

            raise ValueError(
                f"{block_name}: Non-missing Celsius value "
                "would be overwritten."
            )

        if target_rows["weather_data_anomaly"].ne(0).any():

            raise ValueError(
                f"{block_name}: Flagged weather observation."
            )

        if target_rows[
            "eligible_weather_record_count"
        ].le(0).any():

            raise ValueError(
                f"{block_name}: No eligible weather records."
            )

        if target_rows[weather_columns].isna().any().any():

            raise ValueError(
                f"{block_name}: Other weather attributes missing."
            )

        # ----------------------------------------------------
        # Calculate endpoint-based linear interpolation
        # ----------------------------------------------------

        interpolated_values = np.linspace(
            previous_temp,
            next_temp,
            expected_hours + 2,
        )[1:-1]

        interpolated_values = np.round(
            interpolated_values,
            3,
        )

        # Update only the documented missing observations.

        for timestamp, temperature in zip(
            missing_timestamps,
            interpolated_values,
        ):

            df.at[
                timestamp,
                "temp",
            ] = temperature

            df.at[
                timestamp,
                "temp_celsius",
            ] = round(
                float(temperature) - KELVIN_OFFSET,
                3,
            )

            df.at[
                timestamp,
                "temp_imputed",
            ] = 1

            logger.debug(
                "%s | Timestamp=%s | "
                "Imputed Kelvin=%.3f | Celsius=%.3f",
                block_name,
                timestamp,
                temperature,
                temperature - KELVIN_OFFSET,
            )

        total_imputed += expected_hours

        logger.warning(
            "%s: Imputed %s missing temperatures "
            "using linear interpolation.",
            block_name,
            expected_hours,
        )

    df = df.reset_index()

    remaining_missing = int(
        df["temp"].isna().sum()
    )

    logger.warning(
        "Retained %s missing temperature hours. "
        "No eligible weather records available.",
        remaining_missing,
    )

    logger.info(
        "Temperature imputation completed. "
        "Original missing=%s, Imputed=%s, Remaining=%s",
        original_missing_temp,
        total_imputed,
        remaining_missing,
    )

    return df


# ============================================================
# Stage 3: Final imputation validation
# ============================================================

def validate_imputation(
    dataframe: pd.DataFrame,
) -> None:

    logger.info(
        "Starting temperature imputation validation."
    )

    df = dataframe

    imputed = df["temp_imputed"].eq(1)

    block_1 = df["date_time"].between(
        pd.Timestamp("2014-01-31 03:00:00"),
        pd.Timestamp("2014-01-31 06:00:00"),
    )

    block_2 = df["date_time"].between(
        pd.Timestamp("2014-02-02 03:00:00"),
        pd.Timestamp("2014-02-02 08:00:00"),
    )

    expected_imputed = np.array([
        255.930,
        255.930,
        255.930,
        255.930,
        255.406,
        255.441,
        255.477,
        255.513,
        255.549,
        255.584,
    ])

    actual_imputed = (
        df.loc[imputed]
        .sort_values("date_time")["temp"]
        .to_numpy()
    )

    values_match = (
        len(actual_imputed) == len(expected_imputed)
        and np.allclose(
            actual_imputed,
            expected_imputed,
            atol=0.0001,
            rtol=0,
        )
    )

    checks = {
        "Total hourly records": (
            len(df),
            40575,
        ),
        "Total columns": (
            len(df.columns),
            16,
        ),
        "Imputed temperature hours": (
            int(imputed.sum()),
            10,
        ),
        "Non-imputed hours": (
            int(df["temp_imputed"].eq(0).sum()),
            40565,
        ),
        "Block 1 imputed hours": (
            int((imputed & block_1).sum()),
            4,
        ),
        "Block 2 imputed hours": (
            int((imputed & block_2).sum()),
            6,
        ),
        "Remaining missing temperature hours": (
            int(df["temp"].isna().sum()),
            74,
        ),
        "Remaining missing Celsius hours": (
            int(df["temp_celsius"].isna().sum()),
            74,
        ),
        "Valid temperature hours": (
            int(df["temp"].notna().sum()),
            40501,
        ),
        "Imputed weather anomaly hours": (
            int(
                (
                    imputed
                    & df["weather_data_anomaly"].eq(1)
                ).sum()
            ),
            0,
        ),
        "Imputed hours with null temperature": (
            int(
                (
                    imputed
                    & df["temp"].isna()
                ).sum()
            ),
            0,
        ),
        "Remaining missing with no eligible weather": (
            int(
                (
                    df["temp"].isna()
                    & df[
                        "eligible_weather_record_count"
                    ].eq(0)
                ).sum()
            ),
            74,
        ),
        "Null imputation flags": (
            int(df["temp_imputed"].isna().sum()),
            0,
        ),
        "Invalid imputation flags": (
            int(
                (~df["temp_imputed"].isin([0, 1])).sum()
            ),
            0,
        ),
        "Documented imputation values match": (
            bool(values_match),
            True,
        ),
        "Temperature completeness percentage": (
            round(
                df["temp"].notna().mean() * 100,
                4,
            ),
            99.8176,
        ),
    }

    validate_checks(
        checks,
        "Temperature imputation",
    )

    logger.info(
        "Temperature imputation validation completed."
    )
