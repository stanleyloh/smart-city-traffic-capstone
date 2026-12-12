
"""
Milestone 9: Recommendation system CLI and validation.
"""

import argparse
import json
import logging

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from ..config import (
    FEATURE_COLUMNS,
    FEATURE_DATA_FILE,
    TRAIN_DATA_FILE,
    TEST_DATA_FILE,
    REGRESSION_TARGET,
    REPORTS_DIR,
    FIGURES_DIR,
    RANDOM_STATE,
)

from .engine import (
    PredictionEngine,
    recommend_departures,
    rank_predictions,
    RANKING_WEIGHTS,
    TRAINING_VOLUME_REFERENCE,
)


LOGGER = logging.getLogger(__name__)


def validate_feature_parity(engine):
    """Compare inference preprocessing with stored test features."""

    raw = pd.read_csv(
        FEATURE_DATA_FILE,
        keep_default_na=False,
        na_values=[""],
    )

    test = pd.read_csv(TEST_DATA_FILE)

    raw["date_time"] = pd.to_datetime(
        raw["date_time"]
    )

    test["date_time"] = pd.to_datetime(
        test["date_time"]
    )

    raw = raw[
        raw["date_time"].isin(test["date_time"])
    ].copy()

    # Exclude records requiring special cleaning or imputation
    # when testing ordinary inference feature parity.
    for column in [
        "temp_imputed",
        "weather_missing",
        "weather_data_anomaly",
    ]:

        if column in raw.columns:

            raw = raw[
                pd.to_numeric(
                    raw[column],
                    errors="coerce",
                ).eq(0)
            ]

    numeric_columns = [
        "temp_celsius",
        "rain_1h",
        "snow_1h",
        "clouds_all",
        "is_holiday",
    ]

    raw = raw.dropna(
        subset=numeric_columns + ["weather_main"]
    )

    sample = raw.sample(
        n=min(64, len(raw)),
        random_state=RANDOM_STATE,
    ).reset_index(drop=True)

    if sample.empty:
        raise ValueError(
            "No observations available for parity validation."
        )

    input_columns = [
        "date_time",
        "weather_main",
        *numeric_columns,
    ]

    actual = engine.transform(
        sample[input_columns].copy()
    )

    expected = (
        test.set_index("date_time")
        .loc[
            sample["date_time"].tolist(),
            FEATURE_COLUMNS,
        ]
        .reset_index(drop=True)
    )

    actual_values = actual.to_numpy(dtype=float)

    expected_values = expected.to_numpy(dtype=float)

    difference = np.abs(
        actual_values - expected_values
    )

    maximum_error = float(
        difference.max()
    )

    passed = np.allclose(
        actual_values,
        expected_values,
        atol=1e-6,
        rtol=1e-6,
    )

    if not passed:

        feature_errors = pd.Series(
            difference.max(axis=0),
            index=FEATURE_COLUMNS,
        ).sort_values(ascending=False)

        print(feature_errors.head(10))

        raise ValueError(
            "Training-serving feature parity failed."
        )

    LOGGER.info(
        "Feature parity PASSED. "
        "Observations=%s, Maximum error=%.12f",
        len(sample),
        maximum_error,
    )

    return {
        "observations_compared": len(sample),
        "feature_count": len(FEATURE_COLUMNS),
        "maximum_absolute_difference": maximum_error,
        "status": "PASS",
    }


def generate_scenarios(engine):
    """Evaluate illustrative departure-time scenarios."""

    scenarios = [
        {
            "name": "Weekday Clear",
            "travel_date": "2018-07-18",
            "weather": "Clear",
            "temp_celsius": 22.0,
            "rain_1h": 0.0,
            "clouds_all": 5.0,
        },
        {
            "name": "Weekend Clear",
            "travel_date": "2018-07-21",
            "weather": "Clear",
            "temp_celsius": 22.0,
            "rain_1h": 0.0,
            "clouds_all": 5.0,
        },
        {
            "name": "Weekday Rain",
            "travel_date": "2018-07-18",
            "weather": "Rain",
            "temp_celsius": 18.0,
            "rain_1h": 4.0,
            "clouds_all": 90.0,
        },
    ]

    reports = []

    for scenario in scenarios:

        parameters = scenario.copy()

        name = parameters.pop("name")

        ranked = recommend_departures(
            engine,
            start_hour=6,
            end_hour=20,
            **parameters,
        )

        if len(ranked) != 15:
            raise ValueError(
                "Unexpected candidate count."
            )

        ranked.insert(0, "scenario", name)

        ranked.insert(
            1,
            "weather_assumption",
            parameters["weather"],
        )

        reports.append(ranked)

        LOGGER.info(
            "Scenario completed: %s",
            name,
        )

    result = pd.concat(
        reports,
        ignore_index=True,
    )

    result.to_csv(
        REPORTS_DIR / "recommendation_scenarios.csv",
        index=False,
    )

    return result


def historical_replay(engine):
    """
    Retrospective ranking on observed independent test hours.

    Realised weather is used in this replay. This is not a
    prospective forecast or causal travel-impact evaluation.
    """

    test = pd.read_csv(TEST_DATA_FILE)

    test["date_time"] = pd.to_datetime(
        test["date_time"]
    )

    test = test.sort_values(
        "date_time"
    ).reset_index(drop=True)

    test["hour"] = test["hour"]

    # Use timestamps rather than the standardised hour feature.
    actual_hour = test["date_time"].dt.hour

    eligible = test[
        actual_hour.between(6, 20)
    ].copy().reset_index(drop=True)

    predictions = engine.predict_preprocessed(
        eligible[FEATURE_COLUMNS],
        eligible["date_time"],
    )

    predictions["actual_traffic_volume"] = (
        eligible[REGRESSION_TARGET].to_numpy()
    )

    predictions["calendar_date"] = (
        predictions["date_time"].dt.date
    )

    records = []

    expected_hours = set(range(6, 21))

    for day, group in predictions.groupby(
        "calendar_date",
        sort=True,
    ):

        observed_hours = set(
            group["date_time"].dt.hour
        )

        if (
            observed_hours != expected_hours
            or len(group) != 15
        ):
            continue

        ranked = rank_predictions(group)

        recommended = ranked.iloc[0]

        earliest = group.sort_values(
            "date_time"
        ).iloc[0]

        oracle = group.loc[
            group["actual_traffic_volume"].idxmin()
        ]

        actual_recommended = float(
            recommended["actual_traffic_volume"]
        )

        actual_earliest = float(
            earliest["actual_traffic_volume"]
        )

        actual_oracle = float(
            oracle["actual_traffic_volume"]
        )

        records.append({
            "calendar_date": str(day),
            "recommended_hour": int(
                recommended["date_time"].hour
            ),
            "recommended_score": float(
                recommended["recommendation_score"]
            ),
            "predicted_traffic_volume": float(
                recommended["predicted_traffic_volume"]
            ),
            "actual_recommended_volume": actual_recommended,
            "actual_earliest_volume": actual_earliest,
            "actual_oracle_minimum_volume": actual_oracle,
            "volume_difference_vs_earliest": (
                actual_earliest - actual_recommended
            ),
            "regret_vs_oracle": (
                actual_recommended - actual_oracle
            ),
        })

    replay = pd.DataFrame(records)

    if replay.empty:
        raise ValueError(
            "No complete historical departure windows."
        )

    replay.to_csv(
        REPORTS_DIR / "recommendation_backtest.csv",
        index=False,
    )

    return replay


def generate_figures(scenarios, replay):
    """Generate recommendation evaluation visualisations."""

    colors = [
        "#175779",
        "#F05B30",
        "#00A67D",
    ]

    fig, axes = plt.subplots(
        1,
        2,
        figsize=(15, 6),
        constrained_layout=True,
    )

    for color, (name, group) in zip(
        colors,
        scenarios.groupby("scenario", sort=False),
    ):

        ordered = group.sort_values(
            "date_time"
        )

        hours = ordered["date_time"].dt.hour

        axes[0].plot(
            hours,
            ordered["predicted_traffic_volume"],
            marker="o",
            markersize=4,
            color=color,
            label=name,
        )

        axes[1].plot(
            hours,
            ordered["recommendation_score"],
            marker="o",
            markersize=4,
            color=color,
            label=name,
        )

        best = group.loc[
            group["rank"].idxmin()
        ]

        axes[1].scatter(
            best["date_time"].hour,
            best["recommendation_score"],
            color=color,
            edgecolor="black",
            marker="*",
            s=220,
            zorder=5,
        )

    axes[0].set_title(
        "Predicted Traffic Volume",
        fontweight="bold",
    )

    axes[0].set_ylabel("Vehicles per Hour")

    axes[1].set_title(
        "Departure Recommendation Score",
        fontweight="bold",
    )

    axes[1].set_ylabel(
        "Composite Score (Lower Is Better)"
    )

    for ax in axes:

        ax.set_xlabel("Departure Hour")

        ax.set_xticks(range(6, 21, 2))

        ax.grid(alpha=0.2)

        ax.legend()

    fig.suptitle(
        "Intelligent Departure-Time Recommendations\n"
        "Illustrative Weather Scenarios",
        fontsize=16,
        fontweight="bold",
    )

    fig.savefig(
        FIGURES_DIR / "23_recommendation_scenario_rankings.png",
        dpi=300,
        bbox_inches="tight",
    )

    plt.close(fig)

    means = [
        replay["actual_earliest_volume"].mean(),
        replay["actual_recommended_volume"].mean(),
        replay["actual_oracle_minimum_volume"].mean(),
    ]

    fig, ax = plt.subplots(
        figsize=(10, 6),
        constrained_layout=True,
    )

    bars = ax.bar(
        [
            "Earliest Departure\n06:00",
            "Recommended\nDeparture",
            "Oracle Minimum\n(Hindsight)",
        ],
        means,
        color=[
            "#94A3B8",
            "#175779",
            "#00A67D",
        ],
    )

    ax.bar_label(
        bars,
        labels=[
            f"{value:,.0f}" for value in means
        ],
        padding=5,
    )

    ax.set_ylabel(
        "Mean Actual Vehicles per Hour"
    )

    ax.set_title(
        "Historical Recommendation Replay\n"
        f"{len(replay)} Complete Test-Day Windows",
        fontweight="bold",
    )

    ax.set_ylim(
        0,
        max(means) * 1.18,
    )

    ax.grid(
        axis="y",
        alpha=0.2,
    )

    fig.savefig(
        FIGURES_DIR / "24_recommendation_historical_replay.png",
        dpi=300,
        bbox_inches="tight",
    )

    plt.close(fig)


def validate_system(engine):

    REPORTS_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    FIGURES_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    train = pd.read_csv(
        TRAIN_DATA_FILE,
        usecols=[REGRESSION_TARGET],
    )

    q3 = float(
        train[REGRESSION_TARGET].quantile(0.75)
    )

    if not np.isclose(
        q3,
        TRAINING_VOLUME_REFERENCE,
    ):

        raise ValueError(
            "Ranking reference does not match training Q3."
        )

    parity = validate_feature_parity(engine)

    scenarios = generate_scenarios(engine)

    replay = historical_replay(engine)

    generate_figures(scenarios, replay)

    earliest_mean = float(
        replay["actual_earliest_volume"].mean()
    )

    recommended_mean = float(
        replay["actual_recommended_volume"].mean()
    )

    oracle_mean = float(
        replay["actual_oracle_minimum_volume"].mean()
    )

    improvement = (
        100
        * (earliest_mean - recommended_mean)
        / earliest_mean
    )

    metadata = {
        "recommendation_type": "departure_time_ranking",
        "traffic_volume_model": "Deep Neural Network",
        "congestion_model": "Random Forest",
        "accident_risk_proxy_model": "Random Forest",
        "training_volume_reference": q3,
        "ranking_weights": RANKING_WEIGHTS,
        "feature_parity": parity,
        "scenario_count": int(
            scenarios["scenario"].nunique()
        ),
        "scenario_candidates": len(scenarios),
        "historical_replay": {
            "complete_test_day_windows": len(replay),
            "candidate_window": "06:00-20:00",
            "average_actual_earliest_volume": earliest_mean,
            "average_actual_recommended_volume": recommended_mean,
            "average_actual_oracle_minimum": oracle_mean,
            "average_difference_vs_earliest_pct": improvement,
            "share_with_lower_actual_volume": float(
                (
                    replay["volume_difference_vs_earliest"] > 0
                ).mean()
            ),
            "average_regret_vs_oracle": float(
                replay["regret_vs_oracle"].mean()
            ),
        },
        "limitations": [
            "Dataset represents one highway corridor.",
            "No geographical route optimisation is performed.",
            "Weather inputs are hypothetical scenarios.",
            "Historical replay uses realised weather.",
            "Ranking weights are manually specified.",
            "Risk proxy is not observed accident probability.",
            "Traffic volume is not a direct measure of travel time.",
            "Recommendations are not validated for present-day traffic.",
        ],
        "validation_status": "PASS",
    }

    with open(
        REPORTS_DIR / "recommendation_metadata.json",
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            metadata,
            file,
            indent=4,
            allow_nan=False,
        )

    print("\n" + "=" * 65)
    print("RECOMMENDATION SYSTEM VALIDATION")
    print("=" * 65)

    best = scenarios[
        scenarios["rank"] == 1
    ]

    print(
        best[
            [
                "scenario",
                "date_time",
                "predicted_traffic_volume",
                "predicted_congestion",
                "recommendation_score",
            ]
        ].to_string(index=False)
    )

    print(
        f"\nFeature parity: {parity['status']}"
    )

    print(
        f"Complete test windows: {len(replay)}"
    )

    print(
        f"Mean earliest departure volume: {earliest_mean:,.2f}"
    )

    print(
        f"Mean recommended volume: {recommended_mean:,.2f}"
    )

    print(
        f"Difference vs earliest: {improvement:.2f}%"
    )

    print("Visualisations generated: 2")

    print("Validation Status: PASS")


def main():

    logging.basicConfig(
        level=logging.WARNING,
        format="%(asctime)s | %(levelname)s | %(message)s",
    )

    parser = argparse.ArgumentParser(
        description=(
            "Smart City Traffic Intelligence "
            "Departure Recommendation System"
        ),
    )

    commands = parser.add_subparsers(
        dest="command",
        required=True,
    )

    commands.add_parser(
        "validate",
        help="Run validation and export analytical evidence.",
    )

    recommend = commands.add_parser(
        "recommend",
        help="Rank hypothetical hourly departure options.",
    )

    recommend.add_argument(
        "--date",
        required=True,
    )

    recommend.add_argument(
        "--start-hour",
        required=True,
        type=int,
    )

    recommend.add_argument(
        "--end-hour",
        required=True,
        type=int,
    )

    recommend.add_argument(
        "--weather",
        default="Clear",
    )

    recommend.add_argument(
        "--temp",
        type=float,
        default=20.0,
    )

    recommend.add_argument(
        "--rain",
        type=float,
        default=0.0,
    )

    recommend.add_argument(
        "--snow",
        type=float,
        default=0.0,
    )

    recommend.add_argument(
        "--clouds",
        type=float,
        default=0.0,
    )

    recommend.add_argument(
        "--holiday",
        action="store_true",
    )

    recommend.add_argument(
        "--top",
        type=int,
        default=5,
    )

    args = parser.parse_args()

    engine = PredictionEngine()

    if args.command == "validate":

        validate_system(engine)

    else:

        if args.top < 1:
            parser.error("--top must be positive.")

        try:

            ranked = recommend_departures(
                engine,
                travel_date=args.date,
                start_hour=args.start_hour,
                end_hour=args.end_hour,
                weather=args.weather,
                temp_celsius=args.temp,
                rain_1h=args.rain,
                snow_1h=args.snow,
                clouds_all=args.clouds,
                is_holiday=args.holiday,
            )

        except ValueError as error:

            parser.error(str(error))

        display = ranked.head(args.top).copy()

        display["predicted_traffic_volume"] = (
            display["predicted_traffic_volume"].round(0)
        )

        display["recommendation_score"] = (
            display["recommendation_score"].round(2)
        )

        print("\n" + "=" * 65)
        print("RECOMMENDED DEPARTURE TIMES")
        print("=" * 65)

        print(
            display[
                [
                    "rank",
                    "date_time",
                    "predicted_traffic_volume",
                    "predicted_congestion",
                    "predicted_risk_proxy",
                    "recommendation_score",
                ]
            ].to_string(index=False)
        )

        best = ranked.iloc[0]
        departure = pd.Timestamp(best["date_time"])

        print(
            "\nRecommendation: For the supplied "
            f"{args.weather} weather scenario on "
            f"{departure:%Y-%m-%d}, consider departing at "
            f"{departure:%H:%M}. This hour has the lowest "
            "combined recommendation score within your selected "
            "departure window."
        )

        print(
            "The model estimates "
            f"{best['predicted_traffic_volume']:,.0f} vehicles per hour "
            f"with {best['predicted_congestion']} congestion "
            f"and {best['predicted_risk_proxy']}. "
            f"Combined score: {best['recommendation_score']:.2f}."
        )

        print(
            "\nHypothetical scenario based on historical models."
        )

        print(
            "Lower scores are preferred. "
            "Risk proxy is not actual accident probability."
        )


if __name__ == "__main__":
    main()
