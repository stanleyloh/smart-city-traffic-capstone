"""
Smart City Traffic Intelligence Capstone
Part 2 - Python Data Analytics

Milestone 8: Interactive Command-Line Application

Supported commands:
    summary
    hourly
    weather
    congestion
    date
"""

import argparse
import logging
from datetime import datetime

import pandas as pd

from ..config import (
    FEATURE_DATA_FILE,
    CLI_LOG_FILE,
    DEFAULT_LOG_LEVEL,
)

from ..logging_config import configure_logging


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


CONGESTION_LEVELS = (
    "Low",
    "Moderate",
    "High",
    "Severe",
)


REQUIRED_COLUMNS = (
    "date_time",
    "traffic_volume",
    "temp_celsius",
    "hour",
    "is_weekend",
    "weather_main",
    "weather_classification",
    "congestion_level",
)


# ============================================================
# Argument validation
# ============================================================

class TrafficArgumentParser(argparse.ArgumentParser):

    def error(self, message):

        logger.error(
            "Invalid command-line arguments: %s",
            message,
        )

        super().error(message)


def validate_hour(value):

    try:
        hour = int(value)

    except ValueError:
        raise argparse.ArgumentTypeError(
            "Hour must be an integer between 0 and 23."
        )

    if not 0 <= hour <= 23:

        raise argparse.ArgumentTypeError(
            "Hour must be between 0 and 23."
        )

    return hour


def validate_weather(value):

    for condition in WEATHER_CONDITIONS:

        if value.strip().casefold() == condition.casefold():
            return condition

    raise argparse.ArgumentTypeError(
        "Unsupported weather condition. Available conditions: "
        + ", ".join(WEATHER_CONDITIONS)
    )


def validate_date(value):

    try:
        parsed_date = datetime.strptime(
            value,
            "%Y-%m-%d",
        )

        if parsed_date.strftime("%Y-%m-%d") != value:
            raise ValueError

        return value

    except ValueError:

        raise argparse.ArgumentTypeError(
            "Date must use the YYYY-MM-DD format."
        )


# ============================================================
# Dataset loading
# ============================================================

def load_feature_data():

    logger.info(
        "Loading processed feature dataset: %s",
        FEATURE_DATA_FILE,
    )

    if not FEATURE_DATA_FILE.exists():

        raise FileNotFoundError(
            "Processed feature dataset not found. "
            "Run python -m part2_python.pipeline first."
        )

    dataframe = pd.read_csv(
        FEATURE_DATA_FILE,
        keep_default_na=False,
        na_values=[""],
        low_memory=False,
    )

    missing_columns = [
        column
        for column in REQUIRED_COLUMNS
        if column not in dataframe.columns
    ]

    if missing_columns:

        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    if dataframe.empty:

        raise ValueError(
            "Processed dataset contains no observations."
        )

    dataframe["date_time"] = pd.to_datetime(
        dataframe["date_time"],
        errors="raise",
    )

    if dataframe["date_time"].isna().any():

        raise ValueError(
            "Processed dataset contains missing timestamps."
        )

    if dataframe["date_time"].duplicated().any():

        raise ValueError(
            "Processed dataset contains duplicate timestamps."
        )

    dataframe["traffic_volume"] = pd.to_numeric(
        dataframe["traffic_volume"],
        errors="raise",
    )

    if dataframe["traffic_volume"].isna().any():

        raise ValueError(
            "Processed dataset contains missing traffic values."
        )

    logger.info(
        "Dataset loaded successfully. Rows=%s, Columns=%s",
        len(dataframe),
        len(dataframe.columns),
    )

    return dataframe


# ============================================================
# Shared display functions
# ============================================================

def print_heading(title):

    print()
    print("=" * 65)
    print(title)
    print("=" * 65)


def print_statistics(dataframe):

    if dataframe.empty:

        print("No observations found for the selected criteria.")

        logger.warning(
            "Query returned no observations."
        )

        return

    traffic = dataframe["traffic_volume"]

    print(f"Observed hours         : {len(dataframe):,}")
    print(f"Total traffic volume   : {traffic.sum():,.0f}")
    print(f"Average traffic volume : {traffic.mean():,.2f}")
    print(f"Median traffic volume  : {traffic.median():,.2f}")
    print(f"Minimum traffic volume : {traffic.min():,.0f}")
    print(f"Maximum traffic volume : {traffic.max():,.0f}")

    valid_temperature = dataframe["temp_celsius"].dropna()

    if not valid_temperature.empty:

        print(
            f"Average temperature    : "
            f"{valid_temperature.mean():,.2f} °C"
        )

    else:

        print("Average temperature    : Not available")

    logger.info(
        "Query statistics generated. Observations=%s",
        len(dataframe),
    )


# ============================================================
# Command 1: Overall summary
# ============================================================

def command_summary(dataframe, args):

    print_heading("OVERALL TRAFFIC SUMMARY")

    print(
        "Start timestamp        :",
        dataframe["date_time"].min(),
    )

    print(
        "End timestamp          :",
        dataframe["date_time"].max(),
    )

    print_statistics(dataframe)


# ============================================================
# Command 2: Hourly traffic
# ============================================================

def command_hourly(dataframe, args):

    selected = dataframe.loc[
        dataframe["hour"] == args.hour
    ]

    print_heading(
        f"TRAFFIC SUMMARY: {args.hour:02d}:00"
    )

    print_statistics(selected)

    if selected.empty:
        return

    print()
    print("Weekday versus weekend:")

    weekend_mask = (
        selected["is_weekend"]
        .astype(str)
        .str.lower()
        .isin(["true", "1", "1.0"])
    )

    groups = {
        "Weekday": selected.loc[~weekend_mask],
        "Weekend": selected.loc[weekend_mask],
    }

    for label, group in groups.items():

        if group.empty:

            print(f"{label:<10}: No observations")

        else:

            print(
                f"{label:<10}: "
                f"{group['traffic_volume'].mean():,.2f} "
                f"vehicles/hour "
                f"(n={len(group):,})"
            )


# ============================================================
# Command 3: Weather condition
# ============================================================

def command_weather(dataframe, args):

    condition = args.condition

    if args.mode == "single":

        selected = dataframe.loc[
            (
                dataframe["weather_classification"]
                == "Single Weather Condition"
            )
            & (dataframe["weather_main"] == condition)
        ]

    else:

        weather_column = f"weather_{condition.lower()}"

        if weather_column not in dataframe.columns:

            raise ValueError(
                f"Missing weather feature: {weather_column}"
            )

        condition_mask = (
            dataframe[weather_column]
            .astype(str)
            .str.lower()
            .isin(["true", "1", "1.0"])
        )

        selected = dataframe.loc[condition_mask]

    print_heading(
        f"TRAFFIC BY WEATHER: {condition.upper()}"
    )

    print(f"Weather selection mode : {args.mode}")

    print_statistics(selected)

    if 0 < len(selected) < 100:

        print()
        print(
            "CAUTION: Fewer than 100 observed hours. "
            "Interpret results carefully."
        )

        logger.warning(
            "Small weather sample. Condition=%s, Observations=%s",
            condition,
            len(selected),
        )


# ============================================================
# Command 4: Congestion distribution
# ============================================================

def command_congestion(dataframe, args):

    print_heading("QUARTILE-BASED CONGESTION DISTRIBUTION")

    total_rows = len(dataframe)

    print(
        f"{'Level':<12}"
        f"{'Hours':>12}"
        f"{'Share (%)':>12}"
        f"{'Avg Volume':>16}"
    )

    print("-" * 65)

    for level in CONGESTION_LEVELS:

        selected = dataframe.loc[
            dataframe["congestion_level"] == level
        ]

        count = len(selected)
        percentage = count / total_rows * 100

        average = (
            selected["traffic_volume"].mean()
            if count > 0
            else 0
        )

        print(
            f"{level:<12}"
            f"{count:>12,}"
            f"{percentage:>12.2f}"
            f"{average:>16,.2f}"
        )

    print("-" * 65)
    print(f"Total observed hours: {total_rows:,}")

    severe_count = int(
        (dataframe["congestion_level"] == "Severe").sum()
    )

    print(
        f"Severe congestion share: "
        f"{severe_count / total_rows * 100:.2f}%"
    )

    print()
    print(
        "Congestion levels are descriptive, "
        "dataset-derived quartile classifications."
    )

    logger.info(
        "Congestion distribution generated."
    )


# ============================================================
# Command 5: Daily traffic
# ============================================================

def command_date(dataframe, args):

    selected_date = pd.Timestamp(args.date)

    selected = dataframe.loc[
        dataframe["date_time"].dt.normalize()
        == selected_date
    ].sort_values("date_time")

    print_heading(
        f"DAILY TRAFFIC SUMMARY: {args.date}"
    )

    print_statistics(selected)

    if selected.empty:
        return

    observed_hours = selected["date_time"].nunique()

    print(f"Missing hours          : {24 - observed_hours}")
    print(f"Hourly coverage        : {observed_hours / 24 * 100:.2f}%")

    print(
        "Daily coverage status  :",
        "Complete Day"
        if observed_hours == 24
        else "Partial Day",
    )

    print()
    print(f"{'Hour':<12}{'Traffic Volume':>18}")
    print("-" * 30)

    for row in selected.itertuples(index=False):

        print(
            f"{row.date_time.strftime('%H:%M'):<12}"
            f"{row.traffic_volume:>18,.0f}"
        )


# ============================================================
# Argument parser configuration
# ============================================================

def build_parser():

    parser = TrafficArgumentParser(
        description="Smart City Traffic Intelligence CLI"
    )

    parser.add_argument(
        "--log-level",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        default=DEFAULT_LOG_LEVEL,
        help="Application logging level.",
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True,
    )

    # Summary
    summary_parser = subparsers.add_parser(
        "summary",
        help="Display overall traffic statistics.",
    )

    summary_parser.set_defaults(
        handler=command_summary
    )

    # Hourly
    hourly_parser = subparsers.add_parser(
        "hourly",
        help="Query traffic statistics by hour.",
    )

    hourly_parser.add_argument(
        "--hour",
        required=True,
        type=validate_hour,
    )

    hourly_parser.set_defaults(
        handler=command_hourly
    )

    # Weather
    weather_parser = subparsers.add_parser(
        "weather",
        help="Query traffic statistics by weather.",
    )

    weather_parser.add_argument(
        "--condition",
        required=True,
        type=validate_weather,
        help="Weather condition (case-insensitive).",
    )

    weather_parser.add_argument(
        "--mode",
        choices=["single", "inclusive"],
        default="single",
        help=(
            "Single weather conditions only, "
            "or include combined weather conditions."
        ),
    )

    weather_parser.set_defaults(
        handler=command_weather
    )

    # Congestion
    congestion_parser = subparsers.add_parser(
        "congestion",
        help="Display congestion level distribution.",
    )

    congestion_parser.set_defaults(
        handler=command_congestion
    )

    # Date
    date_parser = subparsers.add_parser(
        "date",
        help="Query traffic observations by date.",
    )

    date_parser.add_argument(
        "--date",
        required=True,
        type=validate_date,
    )

    date_parser.set_defaults(
        handler=command_date
    )

    return parser


# ============================================================
# Application entry point
# ============================================================

def main():

    try:

        # Configure logging before parsing so that
        # invalid arguments are also recorded.
        configure_logging(
            CLI_LOG_FILE,
            DEFAULT_LOG_LEVEL,
        )

        parser = build_parser()

        args = parser.parse_args()

        logging.getLogger().setLevel(
            args.log_level
        )

        arguments = {
            key: value
            for key, value in vars(args).items()
            if key != "handler"
        }

        logger.info(
            "CLI command invoked. Arguments=%s",
            arguments,
        )

        dataframe = load_feature_data()

        args.handler(dataframe, args)

        logger.info(
            "CLI command completed successfully. Command=%s",
            args.command,
        )

        return 0

    except Exception:

        logger.error(
            "CLI command terminated unsuccessfully.",
            exc_info=True,
        )

        return 1


if __name__ == "__main__":
    raise SystemExit(main())