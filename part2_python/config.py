
"""
Smart City Traffic Intelligence Capstone
Part 2 - Python Data Analytics

Module: config.py
Purpose: Centralised project configuration and file paths.
"""

import logging
from pathlib import Path


logger = logging.getLogger(__name__)


# ============================================================
# Project directories
# ============================================================

PART2_DIR = Path(__file__).resolve().parent

PROJECT_ROOT = PART2_DIR.parent

DATA_DIR = PROJECT_ROOT / "data"

RAW_DATA_DIR = DATA_DIR / "raw"

PROCESSED_DATA_DIR = DATA_DIR / "processed"

FIGURES_DIR = PART2_DIR / "figures"

LOG_DIR = PART2_DIR / "logs"


# ============================================================
# Input files
# ============================================================

RAW_DATA_FILE = (
    RAW_DATA_DIR
    / "Metro_Interstate_Traffic_Volume.csv"
)

SQLITE_REFERENCE_FILE = (
    PROCESSED_DATA_DIR
    / "traffic_hourly_sqlite_reference.csv"
)


# ============================================================
# Output files
# ============================================================

CLEANED_DATA_FILE = (
    PROCESSED_DATA_DIR
    / "traffic_hourly_python.csv"
)

FEATURE_DATA_FILE = (
    PROCESSED_DATA_DIR
    / "traffic_features_python.csv"
)

PIPELINE_LOG_FILE = LOG_DIR / "pipeline.log"

CLI_LOG_FILE = LOG_DIR / "traffic_cli.log"


# ============================================================
# Expected source schema
# ============================================================

EXPECTED_COLUMNS = [
    "holiday",
    "temp",
    "rain_1h",
    "snow_1h",
    "clouds_all",
    "weather_main",
    "weather_description",
    "date_time",
    "traffic_volume"
]


# ============================================================
# Data quality and analytical thresholds
# ============================================================

KELVIN_OFFSET = 273.15

TRAFFIC_ANOMALY_THRESHOLD = 100

INVALID_RAINFALL_THRESHOLD = 9000

LOW_TRAFFIC_THRESHOLD = 4500

CONGESTION_THRESHOLD = 5500

HIGH_TEMPERATURE_KELVIN = 292

NUMERIC_TOLERANCE = 0.000001

DEFAULT_LOG_LEVEL = "INFO"
