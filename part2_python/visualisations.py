
"""
Smart City Traffic Intelligence Capstone
Part 2 - Python Data Analytics

Module: visualisations.py
Purpose: Automated generation of reproducible
         traffic analytics visualisations.

Milestone 7:
    1. Hourly traffic profiles
    2. Traffic distribution and congestion quartiles
    3. Weather condition comparisons
    4. Temperature and traffic correlation
    5. Temporal traffic heatmap
    6. Figure validation and export
"""

import logging
from pathlib import Path

import matplotlib

# Non-interactive backend for automated execution.
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .config import FIGURES_DIR
from .data_cleaning import validate_checks


logger = logging.getLogger(__name__)

# Suppress verbose third-party Matplotlib debug messages.
logging.getLogger("matplotlib").setLevel(logging.WARNING)


# ============================================================
# Visualisation configuration
# ============================================================

FIGURE_DPI = 300

PRIMARY_COLOUR = "#1F4E79"
SECONDARY_COLOUR = "#ED7D31"
GRID_COLOUR = "#E2E8F0"

CONGESTION_COLOURS = [
    "#2E8B57",
    "#EAB308",
    "#F97316",
    "#DC2626",
]


def configure_plot_style() -> None:

    plt.style.use("default")

    plt.rcParams.update(
        {
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "font.family": "DejaVu Sans",
            "font.size": 10,
            "axes.titlesize": 15,
            "axes.titleweight": "bold",
            "axes.labelsize": 11,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "grid.color": GRID_COLOUR,
            "grid.alpha": 0.8,
            "legend.frameon": False,
            "savefig.facecolor": "white",
        }
    )

    logger.info(
        "Matplotlib style configured. DPI=%s",
        FIGURE_DPI,
    )


# ============================================================
# Common figure export function
# ============================================================

def save_figure(
    figure,
    filename: str,
    output_directory: str | Path,
) -> Path:

    output_directory = Path(output_directory)

    output_directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path = output_directory / filename

    try:

        figure.savefig(
            output_path,
            dpi=FIGURE_DPI,
            bbox_inches="tight",
            facecolor="white",
        )

    finally:

        plt.close(figure)

    if not output_path.is_file():
        raise OSError(
            f"Figure file was not generated: {output_path}"
        )

    if output_path.stat().st_size == 0:
        raise OSError(
            f"Generated figure is empty: {output_path}"
        )

    logger.info(
        "Figure exported successfully. "
        "File=%s | Size=%s bytes",
        output_path,
        output_path.stat().st_size,
    )

    return output_path


# ============================================================
# Figure 01: Hourly traffic patterns
# ============================================================

def plot_hourly_traffic(
    dataframe: pd.DataFrame,
    output_directory: str | Path,
) -> Path:

    logger.info(
        "Generating Figure 01: Hourly traffic patterns."
    )

    summary = (
        dataframe.groupby(
            ["hour", "is_weekend"]
        )["traffic_volume"]
        .mean()
        .unstack("is_weekend")
        .reindex(range(24))
    )

    figure, axis = plt.subplots(
        figsize=(12, 6),
        constrained_layout=True,
    )

    axis.plot(
        summary.index,
        summary[0],
        color=PRIMARY_COLOUR,
        linewidth=2.5,
        marker="o",
        markersize=4,
        label="Weekday",
    )

    axis.plot(
        summary.index,
        summary[1],
        color=SECONDARY_COLOUR,
        linewidth=2.5,
        marker="o",
        markersize=4,
        label="Weekend",
    )

    axis.set_title(
        "Average Hourly Traffic Volume: "
        "Weekday vs Weekend",
        pad=18,
    )

    axis.set_xlabel("Hour of Day")
    axis.set_ylabel("Average Vehicles per Hour")

    axis.set_xticks(range(24))
    axis.set_xlim(0, 23)
    axis.set_ylim(bottom=0)

    axis.grid(
        axis="y",
        linestyle="--",
    )

    axis.legend(loc="upper left")

    for weekend_flag, label in [
        (0, "Weekday"),
        (1, "Weekend"),
    ]:

        peak_hour = int(
            summary[weekend_flag].idxmax()
        )

        peak_volume = float(
            summary[weekend_flag].max()
        )

        logger.info(
            "%s peak hour=%02d:00 | "
            "Average traffic=%.4f",
            label,
            peak_hour,
            peak_volume,
        )

    axis.set_xlabel(
    "Hour of Day\n\n"
    "Source: Metro Interstate Traffic Volume | "
    "All observed hours, 2012-2018"
)

    return save_figure(
        figure,
        "01_hourly_traffic_weekday_weekend.png",
        output_directory,
    )


# ============================================================
# Figure 02: Traffic volume distribution
# ============================================================

def plot_traffic_distribution(
    dataframe: pd.DataFrame,
    output_directory: str | Path,
) -> Path:

    logger.info(
        "Generating Figure 02: Traffic volume distribution."
    )

    volume = dataframe["traffic_volume"]

    quartiles = volume.quantile(
        [0.25, 0.50, 0.75]
    )

    q1 = float(quartiles.loc[0.25])
    q2 = float(quartiles.loc[0.50])
    q3 = float(quartiles.loc[0.75])

    figure, axis = plt.subplots(
        figsize=(12, 6),
        constrained_layout=True,
    )

    boundaries = [
        float(volume.min()),
        q1,
        q2,
        q3,
        float(volume.max()),
    ]

    categories = [
        "Low",
        "Moderate",
        "High",
        "Severe",
    ]

    for index, category in enumerate(categories):

        axis.axvspan(
            boundaries[index],
            boundaries[index + 1],
            color=CONGESTION_COLOURS[index],
            alpha=0.10,
            label=category,
        )

    axis.hist(
        volume,
        bins=45,
        color=PRIMARY_COLOUR,
        edgecolor="white",
        alpha=0.85,
    )

    for label, value in [
        ("Q1", q1),
        ("Median", q2),
        ("Q3", q3),
    ]:

        axis.axvline(
            value,
            color="#334155",
            linestyle="--",
            linewidth=1.6,
        )

        axis.text(
            value,
            0.97,
            f"{label}: {value:,.1f}",
            transform=axis.get_xaxis_transform(),
            rotation=90,
            verticalalignment="top",
            horizontalalignment="right",
            fontsize=9,
        )

    axis.set_title(
        "Traffic Volume Distribution "
        "and Congestion Quartiles"
    )

    axis.set_xlabel("Vehicles per Hour")
    axis.set_ylabel("Number of Observed Hours")

    axis.grid(
        axis="y",
        linestyle="--",
    )

    axis.legend(
    loc="upper center",
    bbox_to_anchor=(0.5, -0.13),
    ncol=4,
)

    logger.info(
        "Traffic distribution quartiles: "
        "Q1=%s | Median=%s | Q3=%s",
        q1,
        q2,
        q3,
    )

    return save_figure(
        figure,
        "02_traffic_volume_distribution.png",
        output_directory,
    )


# ============================================================
# Figure 03: Traffic by weather condition
# ============================================================

def plot_traffic_by_weather(
    dataframe: pd.DataFrame,
    output_directory: str | Path,
) -> Path:

    logger.info(
        "Generating Figure 03: Traffic by weather condition."
    )

    # Restrict primary comparison to single weather
    # conditions to avoid overlapping categories.
    single_weather = dataframe.loc[
        dataframe["weather_classification"]
        .eq("Single Weather Condition")
    ]

    summary = (
        single_weather.groupby("weather_main")
        .agg(
            average_traffic=(
                "traffic_volume",
                "mean",
            ),
            observed_hours=(
                "traffic_volume",
                "size",
            ),
        )
        .sort_values(
            "average_traffic",
            ascending=True,
        )
    )

    figure, axis = plt.subplots(
        figsize=(12, 7),
        constrained_layout=True,
    )

    # Grey indicates fewer than 100 observations.
    colours = [
        PRIMARY_COLOUR if count >= 100
        else "#94A3B8"
        for count in summary["observed_hours"]
    ]

    bars = axis.barh(
        summary.index,
        summary["average_traffic"],
        color=colours,
        height=0.65,
    )

    labels = [
        f"{average:,.0f} (n={count:,})"
        for average, count in zip(
            summary["average_traffic"],
            summary["observed_hours"],
        )
    ]

    axis.bar_label(
        bars,
        labels=labels,
        padding=5,
        fontsize=9,
    )

    axis.set_title(
        "Average Traffic Volume by Weather Condition"
    )

    axis.set_xlabel("Average Vehicles per Hour")
    axis.set_ylabel("Weather Condition")

    axis.set_xlim(
        0,
        summary["average_traffic"].max() * 1.37,
    )

    axis.grid(
        axis="x",
        linestyle="--",
    )

    axis.set_axisbelow(True)

    axis.set_xlabel(
        "Average Vehicles per Hour\n\n"
        "Single weather conditions only. "
        "Grey bars indicate fewer than 100 observed hours."
    )

    logger.info(
        "Weather summary:\n%s",
        summary.to_string(),
    )

    logger.info(
        "Single weather observations=%s",
        len(single_weather),
    )

    return save_figure(
        figure,
        "03_average_traffic_by_weather.png",
        output_directory,
    )


# ============================================================
# Figure 04: Temperature versus traffic volume
# ============================================================

def plot_temperature_relationship(
    dataframe: pd.DataFrame,
    output_directory: str | Path,
) -> Path:

    logger.info(
        "Generating Figure 04: Temperature relationship."
    )

    valid = dataframe[
        ["temp_celsius", "traffic_volume"]
    ].dropna()

    temperature = valid["temp_celsius"]
    volume = valid["traffic_volume"]

    correlation = float(
        temperature.corr(volume)
    )

    slope, intercept = np.polyfit(
        temperature,
        volume,
        1,
    )

    trend_temperature = np.linspace(
        temperature.min(),
        temperature.max(),
        100,
    )

    trend_volume = (
        slope * trend_temperature + intercept
    )

    figure, axis = plt.subplots(
        figsize=(12, 7),
        constrained_layout=True,
    )

    axis.scatter(
        temperature,
        volume,
        s=6,
        alpha=0.12,
        color=PRIMARY_COLOUR,
        edgecolors="none",
        rasterized=True,
        label="Observed hourly records",
    )

    axis.plot(
        trend_temperature,
        trend_volume,
        color="#DC2626",
        linewidth=2.5,
        label="Linear trend",
    )

    axis.set_title(
        "Relationship Between Temperature "
        "and Traffic Volume"
    )

    axis.set_xlabel("Temperature (°C)")
    axis.set_ylabel("Vehicles per Hour")

    axis.grid(
        linestyle="--",
    )

    axis.legend(loc="upper left")

    axis.text(
        0.98,
        0.95,
        (
            f"Pearson r = {correlation:.4f}\n"
            f"Valid observations = {len(valid):,}"
        ),
        transform=axis.transAxes,
        horizontalalignment="right",
        verticalalignment="top",
        bbox={
            "boxstyle": "round",
            "facecolor": "white",
            "edgecolor": GRID_COLOUR,
            "alpha": 0.95,
        },
    )

    logger.info(
        "Temperature correlation: "
        "Pearson r=%.6f | Valid observations=%s | "
        "Excluded missing observations=%s",
        correlation,
        len(valid),
        len(dataframe) - len(valid),
    )

    return save_figure(
        figure,
        "04_temperature_vs_traffic.png",
        output_directory,
    )


# ============================================================
# Figure 05: Traffic heatmap
# ============================================================

def plot_traffic_heatmap(
    dataframe: pd.DataFrame,
    output_directory: str | Path,
) -> Path:

    logger.info(
        "Generating Figure 05: Temporal traffic heatmap."
    )

    summary = dataframe.pivot_table(
        index="day_of_week",
        columns="hour",
        values="traffic_volume",
        aggfunc="mean",
    ).reindex(
        index=range(1, 8),
        columns=range(24),
    )

    days = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday",
    ]

    figure, axis = plt.subplots(
        figsize=(15, 6),
        constrained_layout=True,
    )

    image = axis.imshow(
        summary.to_numpy(dtype=float),
        cmap="YlOrRd",
        aspect="auto",
        interpolation="nearest",
        vmin=0,
    )

    axis.set_title(
        "Average Traffic Volume by Day of Week and Hour",
        pad=18,
    )

    axis.set_xlabel("Hour of Day")
    axis.set_ylabel("Day of Week")

    axis.set_xticks(range(24))
    axis.set_yticks(range(7))
    axis.set_yticklabels(days)

    for row_index in range(7):

        for column_index in range(24):

            value = summary.iloc[
                row_index,
                column_index,
            ]

            if pd.notna(value):

                red, green, blue, _ = image.cmap(
                    image.norm(value)
                )

                luminance = (
                    0.299 * red
                    + 0.587 * green
                    + 0.114 * blue
                )

                colour = (
                    "white"
                    if luminance < 0.5
                    else "#1E293B"
                )

                axis.text(
                    column_index,
                    row_index,
                    f"{value:.0f}",
                    ha="center",
                    va="center",
                    fontsize=7,
                    color=colour,
                )

    colourbar = figure.colorbar(
        image,
        ax=axis,
        shrink=0.85,
        pad=0.02,
    )

    colourbar.set_label(
        "Average Vehicles per Hour"
    )

    peak_day, peak_hour = (
        summary.stack().idxmax()
    )

    peak_value = summary.loc[
        peak_day,
        peak_hour,
    ]

    logger.info(
        "Heatmap peak: Day=%s | Hour=%02d:00 | "
        "Average traffic=%.4f",
        days[int(peak_day) - 1],
        int(peak_hour),
        peak_value,
    )

    logger.debug(
        "Heatmap dimensions: Rows=%s, Columns=%s",
        summary.shape[0],
        summary.shape[1],
    )

    return save_figure(
        figure,
        "05_traffic_day_hour_heatmap.png",
        output_directory,
    )

# ============================================================
# Visualisation orchestration
# ============================================================

def generate_visualisations(
    dataframe: pd.DataFrame,
    output_directory: str | Path = FIGURES_DIR,
) -> list[Path]:

    logger.info("=" * 60)
    logger.info("TRAFFIC VISUALISATIONS STARTED")
    logger.info("=" * 60)

    logger.info(
        "Visualisation input: Rows=%s, Columns=%s",
        len(dataframe),
        len(dataframe.columns),
    )

    configure_plot_style()

    plot_functions = [
        plot_hourly_traffic,
        plot_traffic_distribution,
        plot_traffic_by_weather,
        plot_temperature_relationship,
        plot_traffic_heatmap,
    ]

    generated_files = []

    for plot_function in plot_functions:

        output_path = plot_function(
            dataframe,
            output_directory,
        )

        generated_files.append(
            output_path
        )

    expected_count = 5

    checks = {
        "Generated figure count": (
            len(generated_files),
            expected_count,
        ),
        "Unique figure filenames": (
            len(
                {
                    path.name
                    for path in generated_files
                }
            ),
            expected_count,
        ),
        "Existing figure files": (
            sum(
                path.is_file()
                for path in generated_files
            ),
            expected_count,
        ),
        "Non-empty figure files": (
            sum(
                path.is_file()
                and path.stat().st_size > 0
                for path in generated_files
            ),
            expected_count,
        ),
        "PNG figure files": (
            sum(
                path.suffix.lower() == ".png"
                for path in generated_files
            ),
            expected_count,
        ),
        "Open figures remaining": (
            len(plt.get_fignums()),
            0,
        ),
    }

    validate_checks(
        checks,
        "Visualisation",
    )

    logger.info(
        "All %s visualisations generated successfully.",
        len(generated_files),
    )

    logger.info("=" * 60)
    logger.info("TRAFFIC VISUALISATIONS COMPLETED")
    logger.info("=" * 60)

    return generated_files
