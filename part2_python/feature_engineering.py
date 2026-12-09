
"""
Smart City Traffic Intelligence Capstone
Part 2 - Python Data Analytics

Module: feature_engineering.py
Purpose: Feature engineering, categorical encoding,
         numerical transformation and feature validation.

Milestone 6:
    1. Temporal feature engineering
    2. Cyclical encoding
    3. Weather classification and encoding
    4. Derived weather indicators
    5. Numerical normalisation and standardisation
    6. Traffic congestion classification
    7. Feature validation and export

Full-dataset statistical transformations are intended
for descriptive analytics only. Machine learning
transformations must be fitted on training data.
"""

import logging
from pathlib import Path

import numpy as np
import pandas as pd

from .config import (
    FEATURE_DATA_FILE,
    LOW_TRAFFIC_THRESHOLD,
    CONGESTION_THRESHOLD,
)

from .data_cleaning import validate_checks


logger = logging.getLogger(__name__)


WEATHER_CONDITIONS = (
    "Clear",
    "Clouds",
    "Rain",
    "Drizzle",
    "Mist",
    "Fog",
    "Haze",
    "Smoke",
    "Snow",
    "Thunderstorm",
    "Squall",
)


# ============================================================
# Stage 1: Temporal feature engineering
# ============================================================

def create_temporal_features(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:

    logger.info("Starting temporal feature engineering.")

    result = dataframe.copy()

    timestamp = pd.to_datetime(
        result["date_time"],
        errors="raise",
    )

    result["calendar_date"] = timestamp.dt.normalize()
    result["year"] = timestamp.dt.year
    result["quarter"] = timestamp.dt.quarter
    result["month"] = timestamp.dt.month
    result["month_name"] = timestamp.dt.month_name()

    result["year_month"] = timestamp.dt.strftime(
        "%Y-%m"
    )

    result["day_of_month"] = timestamp.dt.day

    # Monday = 1, Sunday = 7.
    result["day_of_week"] = (
        timestamp.dt.dayofweek + 1
    )

    result["day_name"] = timestamp.dt.day_name()
    result["hour"] = timestamp.dt.hour

    result["is_weekend"] = (
        timestamp.dt.dayofweek >= 5
    ).astype(int)

    logger.info(
        "Created 11 temporal features."
    )

    return result


# ============================================================
# Stage 2: Cyclical feature encoding
# ============================================================

def create_cyclical_features(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:

    logger.info("Starting cyclical feature encoding.")

    result = dataframe.copy()

    cyclical_variables = {
        "hour": (24, 0),
        "day_of_week": (7, 1),
        "month": (12, 1),
    }

    for column, (period, offset) in (
        cyclical_variables.items()
    ):

        angle = (
            2
            * np.pi
            * (result[column] - offset)
            / period
        )

        result[f"{column}_sin"] = np.sin(angle)
        result[f"{column}_cos"] = np.cos(angle)

        logger.debug(
            "Cyclical encoding: Column=%s, Period=%s",
            column,
            period,
        )

    logger.info(
        "Created 6 cyclical features."
    )

    return result


# ============================================================
# Stage 3: Weather classification and encoding
# ============================================================

def create_weather_features(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:

    logger.info("Starting weather feature engineering.")

    result = dataframe.copy()

    def parse_weather(value):

        if pd.isna(value):
            return set()

        return {
            condition.strip()
            for condition in str(value).split(",")
            if condition.strip()
        }

    weather_sets = result["weather_main"].map(
        parse_weather
    )

    known_conditions = set(WEATHER_CONDITIONS)

    unknown_conditions = {
        condition
        for conditions in weather_sets
        for condition in conditions
        if condition not in known_conditions
    }

    if unknown_conditions:
        raise ValueError(
            f"Unexpected weather conditions: "
            f"{sorted(unknown_conditions)}"
        )

    result["weather_condition_count"] = (
        weather_sets.map(len)
    )

    def classify_weather(count):

        if count == 0:
            return "Missing Weather"

        elif count == 1:
            return "Single Weather Condition"

        else:
            return "Multiple Weather Conditions"

    result["weather_classification"] = (
        result["weather_condition_count"].map(
            classify_weather
        )
    )

    # Multi-label encoding preserves combined weather.
    for condition in WEATHER_CONDITIONS:

        column_name = (
            f"weather_{condition.lower()}"
        )

        result[column_name] = weather_sets.map(
            lambda conditions: int(
                condition in conditions
            )
        )

        logger.debug(
            "Weather encoding: %s | Positive hours=%s",
            column_name,
            int(result[column_name].sum()),
        )

    result["weather_missing"] = (
        result["weather_condition_count"] == 0
    ).astype(int)

    logger.info(
        "Weather classification distribution:\n%s",
        result["weather_classification"]
        .value_counts()
        .to_string(),
    )

    logger.info(
        "Created 14 weather classification "
        "and encoding features."
    )

    return result


# ============================================================
# Stage 4: Derived weather indicators
# ============================================================

def create_derived_weather_features(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:

    logger.info("Creating derived weather indicators.")

    result = dataframe.copy()

    valid_weather = result["weather_missing"].eq(0)

    result["has_rainfall"] = (
        result["rain_1h"]
        .gt(0)
        .astype("Int64")
        .where(result["rain_1h"].notna(), pd.NA)
    )

    result["has_snowfall"] = (
        result["snow_1h"]
        .gt(0)
        .astype("Int64")
        .where(result["snow_1h"].notna(), pd.NA)
    )

    adverse_columns = [
        "weather_rain",
        "weather_drizzle",
        "weather_snow",
        "weather_thunderstorm",
        "weather_squall",
    ]

    visibility_columns = [
        "weather_fog",
        "weather_mist",
        "weather_haze",
        "weather_smoke",
    ]

    result["adverse_weather"] = (
        result[adverse_columns]
        .any(axis=1)
        .astype("Int64")
        .where(valid_weather, pd.NA)
    )

    # Proxy only: actual visibility is not measured
    # in the source dataset.
    result["low_visibility_weather"] = (
        result[visibility_columns]
        .any(axis=1)
        .astype("Int64")
        .where(valid_weather, pd.NA)
    )

    logger.info(
        "Created 4 derived weather indicators."
    )

    return result


# ============================================================
# Stage 5: Numerical transformations
# ============================================================

def transform_numerical_features(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:

    logger.info(
        "Starting numerical feature transformations."
    )

    result = dataframe.copy()

    continuous_variables = [
        "temp_celsius",
        "clouds_all",
    ]

    logger.warning(
        "Full-dataset scaling is for descriptive analytics "
        "only. Refit scaling on training data for Part 3."
    )

    for column in continuous_variables:

        values = result[column].astype(float)

        minimum = values.min()
        maximum = values.max()
        mean = values.mean()
        standard_deviation = values.std(ddof=0)

        if not np.isfinite(
            [minimum, maximum, mean, standard_deviation]
        ).all():
            raise ValueError(
                f"Invalid scaling statistics: {column}"
            )

        if maximum == minimum:
            raise ValueError(
                f"Cannot normalise constant column: {column}"
            )

        if standard_deviation == 0:
            raise ValueError(
                f"Cannot standardise constant column: {column}"
            )

        result[f"{column}_normalised"] = (
            (values - minimum) / (maximum - minimum)
        )

        result[f"{column}_standardised"] = (
            (values - mean) / standard_deviation
        )

        logger.debug(
            "Column=%s | Min=%.6f | Max=%.6f | "
            "Mean=%.6f | Std=%.6f",
            column,
            minimum,
            maximum,
            mean,
            standard_deviation,
        )

        logger.info(
            "Normalisation and standardisation completed: %s",
            column,
        )

    logger.info(
        "Created 4 numerical transformation features."
    )

    return result


# ============================================================
# Stage 6: Traffic congestion classification
# ============================================================

def create_traffic_features(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:

    logger.info("Starting traffic classification.")

    result = dataframe.copy()

    volume = result["traffic_volume"]

    # Preserve Part 1 business rules:
    # Low    < 4500
    # Medium 4500 - 5500 inclusive
    # High   > 5500

    result["traffic_category"] = np.select(
        [
            volume < LOW_TRAFFIC_THRESHOLD,
            volume <= CONGESTION_THRESHOLD,
        ],
        [
            "Low",
            "Medium",
        ],
        default="High",
    )

    # Full-dataset descriptive quartiles.
    quartiles = volume.quantile(
        [0.25, 0.50, 0.75]
    )

    q1 = float(quartiles.loc[0.25])
    q2 = float(quartiles.loc[0.50])
    q3 = float(quartiles.loc[0.75])

    if not q1 < q2 < q3:
        raise ValueError(
            "Traffic quartiles are not strictly increasing."
        )

    logger.info(
        "Traffic quartiles: Q1=%s, Q2=%s, Q3=%s",
        q1,
        q2,
        q3,
    )

    logger.debug(
        "Quartile calculation sample size=%s",
        len(volume),
    )

    def classify_congestion(value):

        if value <= q1:
            return "Low"

        elif value <= q2:
            return "Moderate"

        elif value <= q3:
            return "High"

        else:
            return "Severe"

    result["congestion_level"] = volume.map(
        classify_congestion
    )

    congestion_mapping = {
        "Low": 0,
        "Moderate": 1,
        "High": 2,
        "Severe": 3,
    }

    result["congestion_level_encoded"] = (
        result["congestion_level"]
        .map(congestion_mapping)
        .astype(int)
    )

    logger.info(
        "Part 1 traffic category distribution:\n%s",
        result["traffic_category"]
        .value_counts()
        .to_string(),
    )

    logger.info(
        "Quartile congestion distribution:\n%s",
        result["congestion_level"]
        .value_counts()
        .to_string(),
    )

    logger.warning(
        "Descriptive congestion thresholds must be "
        "recalculated using training data for Part 3."
    )

    logger.info(
        "Created 3 traffic classification features."
    )

    return result


# ============================================================
# Stage 7: Feature validation
# ============================================================

def validate_features(
    dataframe: pd.DataFrame,
    original_dataframe: pd.DataFrame,
) -> None:

    logger.info("Starting feature validation.")

    weather_counts = (
        dataframe["weather_classification"]
        .value_counts()
    )

    traffic_counts = (
        dataframe["traffic_category"]
        .value_counts()
    )

    original_columns = original_dataframe.columns.tolist()

    checks = {
        "Total rows": (
            len(dataframe),
            40575,
        ),
        "Total columns": (
            len(dataframe.columns),
            58,
        ),
        "Engineered feature count": (
            len(dataframe.columns)
            - len(original_columns),
            42,
        ),
        "Distinct timestamps": (
            dataframe["date_time"].nunique(),
            40575,
        ),
        "Duplicate timestamps": (
            int(
                dataframe["date_time"]
                .duplicated()
                .sum()
            ),
            0,
        ),
        "Original columns preserved": (
            dataframe[original_columns].equals(
                original_dataframe
            ),
            True,
        ),
        "Minimum year": (
            int(dataframe["year"].min()),
            2012,
        ),
        "Maximum year": (
            int(dataframe["year"].max()),
            2018,
        ),
        "Minimum hour": (
            int(dataframe["hour"].min()),
            0,
        ),
        "Maximum hour": (
            int(dataframe["hour"].max()),
            23,
        ),
        "Distinct hour categories": (
            dataframe["hour"].nunique(),
            24,
        ),
        "Weekend hours": (
            int(dataframe["is_weekend"].sum()),
            11596,
        ),
        "Weekday hours": (
            int(
                dataframe["is_weekend"].eq(0).sum()
            ),
            28979,
        ),
        "Single weather condition hours": (
            int(
                weather_counts.get(
                    "Single Weather Condition", 0
                )
            ),
            35153,
        ),
        "Multiple weather condition hours": (
            int(
                weather_counts.get(
                    "Multiple Weather Conditions", 0
                )
            ),
            5348,
        ),
        "Missing weather hours": (
            int(dataframe["weather_missing"].sum()),
            74,
        ),
        "Low traffic hours": (
            int(traffic_counts.get("Low", 0)),
            26060,
        ),
        "Medium traffic hours": (
            int(traffic_counts.get("Medium", 0)),
            8408,
        ),
        "High traffic hours": (
            int(traffic_counts.get("High", 0)),
            6107,
        ),
        "Quartile congestion categories": (
            dataframe["congestion_level"].nunique(),
            4,
        ),
        "Null congestion classifications": (
            int(
                dataframe["congestion_level"]
                .isna()
                .sum()
            ),
            0,
        ),
        "Valid encoded congestion values": (
            bool(
                dataframe["congestion_level_encoded"]
                .isin([0, 1, 2, 3])
                .all()
            ),
            True,
        ),
        "Missing rainfall indicators": (
            int(
                dataframe["has_rainfall"].isna().sum()
            ),
            75,
        ),
        "Missing snowfall indicators": (
            int(
                dataframe["has_snowfall"].isna().sum()
            ),
            74,
        ),
    }

    weather_columns = [
        f"weather_{condition.lower()}"
        for condition in WEATHER_CONDITIONS
    ]

    checks["Weather encoding consistency"] = (
        bool(
            dataframe[weather_columns]
            .sum(axis=1)
            .eq(dataframe["weather_condition_count"])
            .all()
        ),
        True,
    )

    for column in [
        "hour",
        "day_of_week",
        "month",
    ]:

        sine = dataframe[f"{column}_sin"]
        cosine = dataframe[f"{column}_cos"]

        checks[f"{column} cyclical identity"] = (
            bool(
                np.allclose(
                    sine ** 2 + cosine ** 2,
                    1.0,
                    atol=1e-8,
                )
            ),
            True,
        )

    for column in [
        "temp_celsius",
        "clouds_all",
    ]:

        normalised = dataframe[
            f"{column}_normalised"
        ]

        standardised = dataframe[
            f"{column}_standardised"
        ]

        checks[f"{column} normalised minimum"] = (
            round(float(normalised.min()), 6),
            0.0,
        )

        checks[f"{column} normalised maximum"] = (
            round(float(normalised.max()), 6),
            1.0,
        )

        checks[f"{column} standardised mean"] = (
            round(float(standardised.mean()), 6),
            0.0,
        )

        checks[f"{column} standardised deviation"] = (
            round(
                float(standardised.std(ddof=0)),
                6,
            ),
            1.0,
        )

        checks[f"{column} missing values preserved"] = (
            bool(
                dataframe[column].isna().equals(
                    normalised.isna()
                )
                and dataframe[column].isna().equals(
                    standardised.isna()
                )
            ),
            True,
        )

    validate_checks(
        checks,
        "Feature engineering validation",
    )

    logger.info(
        "Feature validation completed. Rows=%s, Columns=%s",
        len(dataframe),
        len(dataframe.columns),
    )


# ============================================================
# Feature engineering orchestration
# ============================================================

def engineer_features(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:

    logger.info("=" * 60)
    logger.info("FEATURE ENGINEERING STARTED")
    logger.info(
        "Input dimensions: Rows=%s, Columns=%s",
        len(dataframe),
        len(dataframe.columns),
    )

    result = create_temporal_features(dataframe)
    result = create_cyclical_features(result)
    result = create_weather_features(result)
    result = create_derived_weather_features(result)
    result = transform_numerical_features(result)
    result = create_traffic_features(result)

    validate_features(
        result,
        dataframe,
    )

    logger.info(
        "Feature engineering completed. "
        "Rows=%s, Columns=%s",
        len(result),
        len(result.columns),
    )

    logger.info("=" * 60)

    return result


# ============================================================
# Export engineered dataset
# ============================================================

def export_feature_data(
    dataframe: pd.DataFrame,
    output_path: str | Path = FEATURE_DATA_FILE,
) -> None:

    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    temporary_path = output_path.with_suffix(
        ".csv.tmp"
    )

    logger.info(
        "Exporting engineered dataset: %s",
        output_path,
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

    except Exception:

        temporary_path.unlink(missing_ok=True)

        logger.error(
            "Feature dataset export failed.",
            exc_info=True,
        )

        raise

    logger.info(
        "Feature dataset exported successfully. "
        "Rows=%s, Columns=%s, File=%s",
        len(dataframe),
        len(dataframe.columns),
        output_path,
    )
