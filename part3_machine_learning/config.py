"""
Smart City Traffic Intelligence Capstone
Part 3 - Machine Learning and Artificial Intelligence.

Centralised machine learning configuration.
"""

from pathlib import Path


# ============================================================
# Project paths
# ============================================================

PART3_DIR = Path(__file__).resolve().parent

PROJECT_ROOT = PART3_DIR.parent

DATA_DIR = PROJECT_ROOT / "data"

PROCESSED_DATA_DIR = DATA_DIR / "processed"

FEATURE_DATA_FILE = (
    PROCESSED_DATA_DIR / "traffic_features_python.csv"
)

ML_DATA_DIR = PROCESSED_DATA_DIR / "ml"

MODELS_DIR = PART3_DIR / "models"

FIGURES_DIR = PART3_DIR / "figures"

REPORTS_DIR = PART3_DIR / "reports"

LOG_DIR = PART3_DIR / "logs"

MLFLOW_DIR = PART3_DIR / "mlflow"

ML_PREPARATION_LOG_FILE = (
    LOG_DIR / "data_preparation.log"
)

TRAIN_DATA_FILE = ML_DATA_DIR / "train.csv"

VALIDATION_DATA_FILE = ML_DATA_DIR / "validation.csv"

TEST_DATA_FILE = ML_DATA_DIR / "test.csv"

PREPROCESSOR_FILE = (
    MODELS_DIR / "preprocessor.joblib"
)

PREPARATION_METADATA_FILE = (
    REPORTS_DIR / "data_preparation_metadata.json"
)


# ============================================================
# Reproducibility configuration
# ============================================================

RANDOM_STATE = 42

TRAIN_RATIO = 0.70

VALIDATION_RATIO = 0.15

TEST_RATIO = 0.15

EXPECTED_SOURCE_ROWS = 40575

EXPECTED_SOURCE_COLUMNS = 58

DEFAULT_LOG_LEVEL = "INFO"


# ============================================================
# Target variables
# ============================================================

REGRESSION_TARGET = "traffic_volume"

CONGESTION_TARGET = "congestion_target"

ACCIDENT_RISK_TARGET = "accident_risk_target"

CONGESTION_LABELS = (
    "Low",
    "Moderate",
    "High",
    "Severe",
)

ACCIDENT_RISK_LABELS = (
    "Lower Proxy Risk",
    "Elevated Proxy Risk",
)


# ============================================================
# Predictor definitions
# ============================================================

TEMPORAL_FEATURES = [
    "hour",
    "day_of_week",
    "month",
    "is_weekend",
    "is_holiday",
    "hour_sin",
    "hour_cos",
    "day_of_week_sin",
    "day_of_week_cos",
    "month_sin",
    "month_cos",
]

NUMERIC_WEATHER_FEATURES = [
    "temp_celsius",
    "rain_1h",
    "snow_1h",
    "clouds_all",
]

WEATHER_INDICATOR_FEATURES = [
    "weather_clear",
    "weather_clouds",
    "weather_rain",
    "weather_drizzle",
    "weather_mist",
    "weather_fog",
    "weather_haze",
    "weather_smoke",
    "weather_snow",
    "weather_thunderstorm",
    "weather_squall",
    "weather_missing",
    "has_rainfall",
    "has_snowfall",
    "adverse_weather",
    "low_visibility_weather",
]

FEATURE_COLUMNS = (
    TEMPORAL_FEATURES
    + NUMERIC_WEATHER_FEATURES
    + WEATHER_INDICATOR_FEATURES
)

TARGET_COLUMNS = [
    REGRESSION_TARGET,
    CONGESTION_TARGET,
    ACCIDENT_RISK_TARGET,
]

EXCLUDED_LEAKAGE_FEATURES = [
    "traffic_volume",
    "traffic_category",
    "congestion_level",
    "congestion_level_encoded",
    "traffic_volume_anomaly",
    "temp_celsius_normalised",
    "temp_celsius_standardised",
    "clouds_all_normalised",
    "clouds_all_standardised",
    "source_record_count",
    "eligible_weather_record_count",
    "weather_data_anomaly",
    "temp_imputed",
]