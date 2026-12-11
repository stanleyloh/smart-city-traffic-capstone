"""
Smart City Traffic Intelligence Capstone
Part 3 - Machine Learning and Artificial Intelligence.

Milestone 2:
Machine learning dataset preparation and leakage prevention.
"""

import argparse
import json
import logging

import joblib
import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from .config import (
    FEATURE_DATA_FILE,
    ML_DATA_DIR,
    MODELS_DIR,
    REPORTS_DIR,
    LOG_DIR,
    ML_PREPARATION_LOG_FILE,
    TRAIN_DATA_FILE,
    VALIDATION_DATA_FILE,
    TEST_DATA_FILE,
    PREPROCESSOR_FILE,
    PREPARATION_METADATA_FILE,
    RANDOM_STATE,
    TRAIN_RATIO,
    VALIDATION_RATIO,
    EXPECTED_SOURCE_ROWS,
    EXPECTED_SOURCE_COLUMNS,
    DEFAULT_LOG_LEVEL,
    REGRESSION_TARGET,
    CONGESTION_TARGET,
    ACCIDENT_RISK_TARGET,
    CONGESTION_LABELS,
    FEATURE_COLUMNS,
    TARGET_COLUMNS,
    TEMPORAL_FEATURES,
    NUMERIC_WEATHER_FEATURES,
    WEATHER_INDICATOR_FEATURES,
    EXCLUDED_LEAKAGE_FEATURES,
)

from part2_python.logging_config import configure_logging


logger = logging.getLogger(__name__)


# ============================================================
# Validation helper
# ============================================================

def validate(condition, description):

    if not condition:

        logger.error(
            "Validation FAILED: %s",
            description,
        )

        raise ValueError(description)

    logger.info(
        "Validation PASSED: %s",
        description,
    )


# ============================================================
# Directory preparation
# ============================================================

def prepare_directories():

    for directory in (
        ML_DATA_DIR,
        MODELS_DIR,
        REPORTS_DIR,
        LOG_DIR,
    ):

        directory.mkdir(
            parents=True,
            exist_ok=True,
        )


# ============================================================
# Dataset loading and schema validation
# ============================================================

def load_source_data():

    logger.info(
        "Loading feature dataset: %s",
        FEATURE_DATA_FILE,
    )

    if not FEATURE_DATA_FILE.exists():

        raise FileNotFoundError(
            f"Feature dataset not found: {FEATURE_DATA_FILE}"
        )

    dataframe = pd.read_csv(
        FEATURE_DATA_FILE,
        keep_default_na=False,
        na_values=[""],
        low_memory=False,
    )

    validate(
        len(dataframe) == EXPECTED_SOURCE_ROWS,
        "Expected source row count",
    )

    validate(
        len(dataframe.columns) == EXPECTED_SOURCE_COLUMNS,
        "Expected source column count",
    )

    required_columns = set(
        FEATURE_COLUMNS
        + [REGRESSION_TARGET, "date_time"]
    )

    missing_columns = (
        required_columns - set(dataframe.columns)
    )

    validate(
        not missing_columns,
        f"Required columns present. Missing={missing_columns}",
    )

    dataframe["date_time"] = pd.to_datetime(
        dataframe["date_time"],
        errors="raise",
    )

    validate(
        not dataframe["date_time"].isna().any(),
        "No missing timestamps",
    )

    validate(
        not dataframe["date_time"].duplicated().any(),
        "No duplicate timestamps",
    )

    dataframe = (
        dataframe.sort_values("date_time")
        .reset_index(drop=True)
    )

    validate(
        dataframe["date_time"].is_monotonic_increasing,
        "Chronological ordering",
    )

    logger.info(
        "Source dataset loaded. Rows=%s, Columns=%s",
        len(dataframe),
        len(dataframe.columns),
    )

    return dataframe


# ============================================================
# Numerical predictor conversion
# ============================================================

def convert_numeric_features(dataframe):

    dataframe = dataframe.copy()

    mapping = {
        "true": "1",
        "false": "0",
    }

    for column in FEATURE_COLUMNS:

        series = (
            dataframe[column]
            .astype("string")
            .str.strip()
            .str.lower()
            .replace(mapping)
        )

        dataframe[column] = pd.to_numeric(
            series,
            errors="raise",
        ).astype(float)

        logger.debug(
            "Feature=%s | Missing=%s | Distinct=%s",
            column,
            dataframe[column].isna().sum(),
            dataframe[column].nunique(),
        )

    dataframe[REGRESSION_TARGET] = pd.to_numeric(
        dataframe[REGRESSION_TARGET],
        errors="raise",
    )

    validate(
        not dataframe[REGRESSION_TARGET].isna().any(),
        "No missing regression targets",
    )

    validate(
        np.isfinite(
            dataframe[REGRESSION_TARGET].to_numpy()
        ).all(),
        "Regression targets are finite",
    )

    validate(
        (dataframe[REGRESSION_TARGET] >= 0).all(),
        "Traffic volumes are non-negative",
    )

    # Part 2 used two-sided interpolation for ten historical
    # temperatures. Remove these imputed values from the ML
    # input and let training-only imputation handle them.

    imputed_mask = (
        dataframe["temp_imputed"]
        .astype(str)
        .str.lower()
        .isin(["1", "1.0", "true"])
    )

    dataframe.loc[
        imputed_mask,
        "temp_celsius"
    ] = np.nan

    logger.info(
        "Reverted %s historically imputed temperatures "
        "for leakage-safe ML preprocessing.",
        int(imputed_mask.sum()),
    )

    return dataframe


# ============================================================
# Chronological data partitioning
# ============================================================

def split_dataset(dataframe):

    total_rows = len(dataframe)

    train_end = int(
        total_rows * TRAIN_RATIO
    )

    validation_end = (
        train_end
        + int(total_rows * VALIDATION_RATIO)
    )

    train = dataframe.iloc[:train_end].copy()

    validation = dataframe.iloc[
        train_end:validation_end
    ].copy()

    test = dataframe.iloc[
        validation_end:
    ].copy()

    validate(
        len(train) + len(validation) + len(test)
        == total_rows,
        "All observations allocated",
    )

    validate(
        len(train) == 28402,
        "Training row count",
    )

    validate(
        len(validation) == 6086,
        "Validation row count",
    )

    validate(
        len(test) == 6087,
        "Testing row count",
    )

    validate(
        train["date_time"].max()
        < validation["date_time"].min(),
        "Training precedes validation",
    )

    validate(
        validation["date_time"].max()
        < test["date_time"].min(),
        "Validation precedes test",
    )

    for name, partition in (
        ("Training", train),
        ("Validation", validation),
        ("Testing", test),
    ):

        logger.info(
            "%s | Rows=%s | Start=%s | End=%s",
            name,
            len(partition),
            partition["date_time"].min(),
            partition["date_time"].max(),
        )

    return train, validation, test


# ============================================================
# Training-specific congestion thresholds
# ============================================================

def calculate_training_quartiles(train):

    quartiles = train[
        REGRESSION_TARGET
    ].quantile(
        [0.25, 0.50, 0.75]
    )

    thresholds = {
        "q1": float(quartiles.loc[0.25]),
        "median": float(quartiles.loc[0.50]),
        "q3": float(quartiles.loc[0.75]),
    }

    validate(
        thresholds["q1"]
        < thresholds["median"]
        < thresholds["q3"],
        "Congestion thresholds strictly increasing",
    )

    logger.info(
        "Training-only congestion thresholds: %s",
        thresholds,
    )

    return thresholds


# ============================================================
# Supervised learning targets
# ============================================================

def create_targets(dataframe, thresholds):

    dataframe = dataframe.copy()

    traffic = dataframe[REGRESSION_TARGET]

    dataframe[CONGESTION_TARGET] = np.select(
        [
            traffic <= thresholds["q1"],
            traffic <= thresholds["median"],
            traffic <= thresholds["q3"],
        ],
        [0, 1, 2],
        default=3,
    ).astype(int)

    # A proxy risk event requires both elevated traffic
    # and adverse or low-visibility weather.

    elevated_congestion = (
        dataframe[CONGESTION_TARGET] >= 2
    )

    adverse_weather = (
        dataframe["adverse_weather"] == 1
    )

    low_visibility = (
        dataframe["low_visibility_weather"] == 1
    )

    weather_risk = (
        adverse_weather | low_visibility
    )

    # Missing weather is not automatically safe weather.
    # When congestion is elevated and weather risk cannot
    # be determined, leave the proxy label unknown.

    unknown_weather_risk = (
        ~weather_risk
        & (
            dataframe["adverse_weather"].isna()
            | dataframe["low_visibility_weather"].isna()
        )
    )

    risk_target = pd.Series(
        (
            elevated_congestion & weather_risk
        ).astype(int),
        index=dataframe.index,
        dtype="Int64",
    )

    risk_target.loc[
        elevated_congestion & unknown_weather_risk
    ] = pd.NA

    dataframe[ACCIDENT_RISK_TARGET] = risk_target

    validate(
        dataframe[CONGESTION_TARGET]
        .isin([0, 1, 2, 3]).all(),
        "Valid congestion targets",
    )

    validate(
        dataframe[ACCIDENT_RISK_TARGET]
        .dropna().isin([0, 1]).all(),
        "Valid proxy accident-risk targets",
    )

    return dataframe


# ============================================================
# Training-only preprocessing
# ============================================================

def build_preprocessor():

    numeric_pipeline = Pipeline(
        steps=[
            (
                "imputer",
                SimpleImputer(strategy="median"),
            ),
            (
                "scaler",
                StandardScaler(),
            ),
        ]
    )

    binary_pipeline = Pipeline(
        steps=[
            (
                "imputer",
                SimpleImputer(strategy="most_frequent"),
            ),
        ]
    )

    temporal_pipeline = Pipeline(
        steps=[
            (
                "imputer",
                SimpleImputer(strategy="median"),
            ),
            (
                "scaler",
                StandardScaler(),
            ),
        ]
    )

    preprocessor = ColumnTransformer(
        transformers=[
            (
                "temporal",
                temporal_pipeline,
                TEMPORAL_FEATURES,
            ),
            (
                "numeric_weather",
                numeric_pipeline,
                NUMERIC_WEATHER_FEATURES,
            ),
            (
                "weather_indicators",
                binary_pipeline,
                WEATHER_INDICATOR_FEATURES,
            ),
        ],
        remainder="drop",
        verbose_feature_names_out=False,
    )

    return preprocessor


# ============================================================
# Transform dataset partitions
# ============================================================

def transform_partition(
    dataframe,
    preprocessor,
    partition_name,
):

    transformed = preprocessor.transform(
        dataframe[FEATURE_COLUMNS]
    )

    feature_names = (
        preprocessor.get_feature_names_out()
    )

    transformed_dataframe = pd.DataFrame(
        transformed,
        columns=feature_names,
        index=dataframe.index,
    )

    validate(
        len(transformed_dataframe) == len(dataframe),
        f"{partition_name}: row count preserved",
    )

    validate(
        len(transformed_dataframe.columns)
        == len(FEATURE_COLUMNS),
        f"{partition_name}: expected predictor count",
    )

    validate(
        np.isfinite(transformed).all(),
        f"{partition_name}: predictors finite and non-null",
    )

    transformed_dataframe.insert(
        0,
        "date_time",
        dataframe["date_time"],
    )

    for target in TARGET_COLUMNS:

        transformed_dataframe[target] = (
            dataframe[target]
        )

    return transformed_dataframe


# ============================================================
# Target distribution reporting
# ============================================================

def report_target_distribution(dataframe, name):

    congestion_counts = {}

    for index, label in enumerate(CONGESTION_LABELS):

        count = int(
            (dataframe[CONGESTION_TARGET] == index).sum()
        )

        congestion_counts[label] = count

    risk_counts = {
        "lower_risk": int(
            (dataframe[ACCIDENT_RISK_TARGET] == 0).sum()
        ),
        "elevated_risk": int(
            (dataframe[ACCIDENT_RISK_TARGET] == 1).sum()
        ),
        "unknown_risk": int(
            dataframe[ACCIDENT_RISK_TARGET].isna().sum()
        ),
    }

    logger.info(
        "%s congestion distribution: %s",
        name,
        congestion_counts,
    )

    logger.info(
        "%s proxy risk distribution: %s",
        name,
        risk_counts,
    )

    print()
    print(name.upper())
    print("-" * 45)

    print(f"Observations: {len(dataframe):,}")

    for label, count in congestion_counts.items():

        print(
            f"Congestion - {label}: {count:,}"
        )

    for label, count in risk_counts.items():

        print(
            f"Proxy risk - {label}: {count:,}"
        )

    return {
        "congestion": congestion_counts,
        "accident_risk_proxy": risk_counts,
    }


# ============================================================
# Export prepared datasets
# ============================================================

def export_dataframe(dataframe, file_path):

    dataframe.to_csv(
        file_path,
        index=False,
        encoding="utf-8",
        date_format="%Y-%m-%d %H:%M:%S",
        na_rep="",
    )

    logger.info(
        "Dataset exported. File=%s | Rows=%s | Columns=%s",
        file_path,
        len(dataframe),
        len(dataframe.columns),
    )


# ============================================================
# Main data preparation workflow
# ============================================================

def run_data_preparation():

    logger.info("=" * 65)
    logger.info("ML DATA PREPARATION STARTED")
    logger.info("=" * 65)

    prepare_directories()

    dataframe = load_source_data()

    dataframe = convert_numeric_features(
        dataframe
    )

    validate(
        len(FEATURE_COLUMNS)
        == len(set(FEATURE_COLUMNS)),
        "Unique predictor definitions",
    )

    validate(
        not (
            set(FEATURE_COLUMNS)
            & set(EXCLUDED_LEAKAGE_FEATURES)
        ),
        "No excluded leakage features used as predictors",
    )

    validate(
        not (
            set(FEATURE_COLUMNS)
            & set(TARGET_COLUMNS)
        ),
        "No target variables used as predictors",
    )

    train, validation, test = split_dataset(
        dataframe
    )

    thresholds = calculate_training_quartiles(
        train
    )

    train = create_targets(
        train,
        thresholds,
    )

    validation = create_targets(
        validation,
        thresholds,
    )

    test = create_targets(
        test,
        thresholds,
    )

    preprocessor = build_preprocessor()

    # Only training observations are used to fit
    # imputation and scaling parameters.

    preprocessor.fit(
        train[FEATURE_COLUMNS]
    )

    logger.info(
        "Preprocessor fitted using training data only."
    )

    train_processed = transform_partition(
        train,
        preprocessor,
        "Training",
    )

    validation_processed = transform_partition(
        validation,
        preprocessor,
        "Validation",
    )

    test_processed = transform_partition(
        test,
        preprocessor,
        "Testing",
    )

    # Validate training numerical standardisation.

    scaled_columns = (
        TEMPORAL_FEATURES
        + NUMERIC_WEATHER_FEATURES
    )

    for column in scaled_columns:

        values = train_processed[column]

        validate(
            abs(values.mean()) < 1e-8,
            f"Training standardised mean: {column}",
        )

        if values.nunique() > 1:

            validate(
                abs(values.std(ddof=0) - 1) < 1e-8,
                f"Training standardised deviation: {column}",
            )

    print()
    print("=" * 65)
    print("ML DATA PREPARATION SUMMARY")
    print("=" * 65)

    print(
        f"Source observations : {len(dataframe):,}"
    )

    print(
        f"Source columns      : {EXPECTED_SOURCE_COLUMNS}"
    )

    print(
        f"Selected predictors : {len(FEATURE_COLUMNS)}"
    )

    print(
        f"Training rows       : {len(train_processed):,}"
    )

    print(
        f"Validation rows     : {len(validation_processed):,}"
    )

    print(
        f"Testing rows        : {len(test_processed):,}"
    )

    print()
    print("Training congestion thresholds:")

    for name, value in thresholds.items():

        print(f"{name}: {value:,.2f}")

    distributions = {}

    for name, partition in (
        ("training", train_processed),
        ("validation", validation_processed),
        ("testing", test_processed),
    ):

        distributions[name] = (
            report_target_distribution(
                partition,
                name,
            )
        )

    export_dataframe(
        train_processed,
        TRAIN_DATA_FILE,
    )

    export_dataframe(
        validation_processed,
        VALIDATION_DATA_FILE,
    )

    export_dataframe(
        test_processed,
        TEST_DATA_FILE,
    )

    joblib.dump(
        preprocessor,
        PREPROCESSOR_FILE,
    )

    logger.info(
        "Preprocessor saved: %s",
        PREPROCESSOR_FILE,
    )

    metadata = {
        "random_state": RANDOM_STATE,
        "source_rows": len(dataframe),
        "source_columns": EXPECTED_SOURCE_COLUMNS,
        "predictor_count": len(FEATURE_COLUMNS),
        "feature_columns": FEATURE_COLUMNS,
        "target_columns": TARGET_COLUMNS,
        "excluded_leakage_features": (
            EXCLUDED_LEAKAGE_FEATURES
        ),
        "congestion_thresholds": thresholds,
        "historical_imputation_reverted": True,
        "preprocessor_fit_scope": "training_only",
        "weather_availability_assumption": (
            "Contemporaneous or forecast weather inputs"
        ),
        "accident_risk_definition": (
            "High or severe congestion combined with "
            "adverse or low-visibility weather. "
            "Educational proxy, not actual accident risk."
        ),
        "partitions": {},
        "target_distributions": distributions,
    }

    for name, partition in (
        ("training", train),
        ("validation", validation),
        ("testing", test),
    ):

        metadata["partitions"][name] = {
            "rows": len(partition),
            "start": str(
                partition["date_time"].min()
            ),
            "end": str(
                partition["date_time"].max()
            ),
        }

    with open(
        PREPARATION_METADATA_FILE,
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            metadata,
            file,
            indent=4,
        )

    logger.info(
        "Preparation metadata saved: %s",
        PREPARATION_METADATA_FILE,
    )

    logger.info("=" * 65)
    logger.info("ML DATA PREPARATION PASSED")
    logger.info("=" * 65)


# ============================================================
# Application entry point
# ============================================================

def main():

    parser = argparse.ArgumentParser(
        description="Traffic ML Dataset Preparation"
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
            ML_PREPARATION_LOG_FILE,
            args.log_level,
        )

        run_data_preparation()

        return 0

    except Exception:

        logger.error(
            "ML data preparation failed.",
            exc_info=True,
        )

        return 1


if __name__ == "__main__":
    raise SystemExit(main())