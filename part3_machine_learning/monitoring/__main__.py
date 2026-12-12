
"""
Milestone 11: Model Monitoring and Responsible AI.

Historical data drift, contextual subgroup performance,
temporal performance and local API operational monitoring.
"""

import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    f1_score,
    mean_absolute_error,
    mean_squared_error,
    r2_score,
)

from ..config import (
    FEATURE_COLUMNS,
    TRAIN_DATA_FILE,
    VALIDATION_DATA_FILE,
    TEST_DATA_FILE,
    REGRESSION_TARGET,
    CONGESTION_TARGET,
    ACCIDENT_RISK_TARGET,
    CONGESTION_LABELS,
    ACCIDENT_RISK_LABELS,
    MODELS_DIR,
    PREPROCESSOR_FILE,
    REPORTS_DIR,
    FIGURES_DIR,
    LOG_DIR,
)

from ..recommendation_system.engine import PredictionEngine


PSI_MODERATE = 0.10
PSI_SIGNIFICANT = 0.25

RMSE_MULTIPLIER = 1.25
RECALL_DROP_THRESHOLD = 0.10

MIN_GROUP_SIZE = 100
MIN_POSITIVE_SUPPORT = 30

API_LATENCY_THRESHOLD_MS = 500
MIN_API_REQUESTS = 20

BLUE = "#175779"
ORANGE = "#F05B30"
GREEN = "#00A67D"
GREY = "#94A3B8"


# ============================================================
# 1. Dataset loading
# ============================================================

def load_partition(path):

    frame = pd.read_csv(path)

    frame["date_time"] = pd.to_datetime(
        frame["date_time"]
    )

    frame = frame.sort_values(
        "date_time"
    ).reset_index(drop=True)

    if not np.isfinite(
        frame[FEATURE_COLUMNS].to_numpy(dtype=float)
    ).all():

        raise ValueError(
            f"Non-finite feature values in {path.name}"
        )

    return frame


# ============================================================
# 2. Population Stability Index
# ============================================================

def calculate_psi(reference, current):
    """
    Measure distribution shifts with training-derived bins.

    Discrete features use training categories and an unseen
    category. Continuous features use training quantile bins.
    """

    reference = np.asarray(reference, dtype=float)

    current = np.asarray(current, dtype=float)

    reference_rounded = np.round(reference, 10)

    current_rounded = np.round(current, 10)

    categories = np.unique(
        reference_rounded
    )

    if len(categories) <= 32:

        reference_counts = [
            int((reference_rounded == value).sum())
            for value in categories
        ]

        current_counts = [
            int((current_rounded == value).sum())
            for value in categories
        ]

        reference_counts.append(0)

        current_counts.append(
            int(
                (~np.isin(
                    current_rounded,
                    categories,
                )).sum()
            )
        )

        method = "training_categories_plus_unseen"

    else:

        thresholds = np.unique(
            np.quantile(
                reference,
                np.arange(0.1, 1.0, 0.1),
            )
        )

        reference_bins = np.searchsorted(
            thresholds,
            reference,
            side="left",
        )

        current_bins = np.searchsorted(
            thresholds,
            current,
            side="left",
        )

        reference_counts = np.bincount(
            reference_bins,
            minlength=len(thresholds) + 1,
        )

        current_counts = np.bincount(
            current_bins,
            minlength=len(thresholds) + 1,
        )

        method = "training_quantile_bins"

    # Small pseudocount prevents division by zero.
    reference_counts = (
        np.asarray(reference_counts, dtype=float) + 0.5
    )

    current_counts = (
        np.asarray(current_counts, dtype=float) + 0.5
    )

    p = reference_counts / reference_counts.sum()

    q = current_counts / current_counts.sum()

    psi = float(
        np.sum((q - p) * np.log(q / p))
    )

    return max(0.0, psi), method, len(p)


def evaluate_drift(train, test):

    records = []

    for feature in FEATURE_COLUMNS:

        psi, method, bins = calculate_psi(
            train[feature],
            test[feature],
        )

        if psi >= PSI_SIGNIFICANT:
            status = "SIGNIFICANT"

        elif psi >= PSI_MODERATE:
            status = "MODERATE"

        else:
            status = "STABLE"

        records.append({
            "feature": feature,
            "psi": psi,
            "drift_status": status,
            "binning_method": method,
            "bin_count": bins,
            "training_mean": float(
                train[feature].mean()
            ),
            "test_mean": float(
                test[feature].mean()
            ),
        })

    result = (
        pd.DataFrame(records)
        .sort_values("psi", ascending=False)
        .reset_index(drop=True)
    )

    result.to_csv(
        REPORTS_DIR / "monitoring_feature_drift.csv",
        index=False,
    )

    return result


# ============================================================
# 3. Generate predictions for monitoring
# ============================================================

def evaluate_predictions(engine, partition):

    predictions = engine.predict_preprocessed(
        partition[FEATURE_COLUMNS],
        partition["date_time"],
    )

    frame = partition.copy()

    frame["predicted_volume"] = (
        predictions["predicted_traffic_volume"]
        .to_numpy()
    )

    congestion_lookup = {
        label: index
        for index, label in enumerate(
            CONGESTION_LABELS
        )
    }

    risk_lookup = {
        label: index
        for index, label in enumerate(
            ACCIDENT_RISK_LABELS
        )
    }

    frame["predicted_congestion_class"] = (
        predictions["predicted_congestion"]
        .map(congestion_lookup)
        .to_numpy()
    )

    frame["predicted_risk_class"] = (
        predictions["predicted_risk_proxy"]
        .map(risk_lookup)
        .to_numpy()
    )

    return frame


def class_recall(actual, predicted, positive):

    mask = actual == positive

    support = int(mask.sum())

    if support == 0:
        return None, 0

    recall = float(
        (predicted[mask] == positive).mean()
    )

    return recall, support


def calculate_performance(frame):

    y = frame[REGRESSION_TARGET].to_numpy()

    y_pred = frame["predicted_volume"].to_numpy()

    congestion = frame[
        CONGESTION_TARGET
    ].to_numpy(dtype=int)

    congestion_pred = frame[
        "predicted_congestion_class"
    ].to_numpy(dtype=int)

    risk = frame[
        ACCIDENT_RISK_TARGET
    ].to_numpy(dtype=int)

    risk_pred = frame[
        "predicted_risk_class"
    ].to_numpy(dtype=int)

    severe_recall, severe_support = class_recall(
        congestion,
        congestion_pred,
        3,
    )

    risk_recall, risk_support = class_recall(
        risk,
        risk_pred,
        1,
    )

    # Average over classes represented in this group.
    supported_labels = np.unique(congestion)

    return {
        "observations": len(frame),
        "mae": float(
            mean_absolute_error(y, y_pred)
        ),
        "rmse": float(
            np.sqrt(mean_squared_error(y, y_pred))
        ),
        "mean_prediction_error": float(
            (y_pred - y).mean()
        ),
        "r_squared": (
            float(r2_score(y, y_pred))
            if len(y) > 1 and np.var(y) > 0
            else None
        ),
        "congestion_accuracy": float(
            accuracy_score(
                congestion,
                congestion_pred,
            )
        ),
        "congestion_macro_f1": float(
            f1_score(
                congestion,
                congestion_pred,
                labels=supported_labels,
                average="macro",
                zero_division=0,
            )
        ),
        "congestion_classes_present": int(
            len(supported_labels)
        ),
        "severe_congestion_support": severe_support,
        "severe_congestion_recall": severe_recall,
        "risk_proxy_accuracy": float(
            accuracy_score(risk, risk_pred)
        ),
        "elevated_risk_support": risk_support,
        "elevated_risk_recall": risk_recall,
        "elevated_risk_f1": (
            float(
                f1_score(
                    risk,
                    risk_pred,
                    zero_division=0,
                )
            )
            if risk_support > 0
            or (risk_pred == 1).any()
            else None
        ),
    }


def performance_alert(metrics, baseline):

    if metrics["observations"] < MIN_GROUP_SIZE:

        return "LOW_SUPPORT", (
            "Fewer than 100 observations."
        )

    reasons = []

    if metrics["rmse"] > (
        baseline["rmse"] * RMSE_MULTIPLIER
    ):

        reasons.append(
            "RMSE exceeds 125% of validation baseline"
        )

    checks = [
        (
            "severe_congestion_recall",
            "severe_congestion_support",
            "Severe congestion recall decline",
        ),
        (
            "elevated_risk_recall",
            "elevated_risk_support",
            "Elevated risk-proxy recall decline",
        ),
    ]

    for metric, support, description in checks:

        value = metrics[metric]

        reference = baseline[metric]

        if (
            value is not None
            and reference is not None
            and metrics[support] >= MIN_POSITIVE_SUPPORT
            and reference - value > RECALL_DROP_THRESHOLD
        ):

            reasons.append(description)

    return (
        "REVIEW" if reasons else "OK",
        "; ".join(reasons),
    )


# ============================================================
# 4. Temporal performance monitoring
# ============================================================

def evaluate_monthly(frame, baseline):

    frame = frame.copy()

    frame["month_label"] = (
        frame["date_time"]
        .dt.to_period("M")
        .astype(str)
    )

    records = []

    for month, group in frame.groupby(
        "month_label",
        sort=True,
    ):

        metrics = calculate_performance(group)

        status, reasons = performance_alert(
            metrics,
            baseline,
        )

        records.append({
            "month": month,
            **metrics,
            "alert_status": status,
            "alert_reasons": reasons,
        })

    result = pd.DataFrame(records)

    result.to_csv(
        REPORTS_DIR / "monitoring_monthly_performance.csv",
        index=False,
    )

    return result


# ============================================================
# 5. Contextual subgroup performance
# ============================================================

def evaluate_subgroups(frame, baseline):

    frame = frame.copy()

    frame["day_type"] = np.where(
        frame["date_time"].dt.day_of_week >= 5,
        "Weekend",
        "Weekday",
    )

    hours = frame["date_time"].dt.hour

    frame["time_period"] = pd.cut(
        hours,
        bins=[-1, 5, 9, 15, 19, 23],
        labels=[
            "Overnight",
            "Morning",
            "Daytime",
            "Evening",
            "Late Evening",
        ],
    )

    missing = frame["weather_missing"].eq(1)

    adverse = (
        frame["adverse_weather"].eq(1)
        | frame["low_visibility_weather"].eq(1)
    )

    frame["weather_context"] = np.select(
        [missing, adverse],
        [
            "Missing Weather",
            "Adverse / Low Visibility Proxy",
        ],
        default="Other Weather",
    )

    records = []

    for dimension in [
        "day_type",
        "time_period",
        "weather_context",
    ]:

        for name, group in frame.groupby(
            dimension,
            observed=True,
            sort=False,
        ):

            if group.empty:
                continue

            metrics = calculate_performance(group)

            status, reasons = performance_alert(
                metrics,
                baseline,
            )

            records.append({
                "dimension": dimension,
                "group": str(name),
                **metrics,
                "alert_status": status,
                "alert_reasons": reasons,
            })

    result = pd.DataFrame(records)

    result.to_csv(
        REPORTS_DIR / "monitoring_subgroup_performance.csv",
        index=False,
    )

    return result


# ============================================================
# 6. API operational monitoring
# ============================================================

def evaluate_api_logs():

    log_path = LOG_DIR / "api_requests.jsonl"

    events = []

    malformed = 0

    if log_path.exists():

        with open(
            log_path,
            encoding="utf-8",
        ) as file:

            for line in file:

                if not line.strip():
                    continue

                try:

                    event = json.loads(line)

                    duration = float(
                        event["duration_ms"]
                    )

                    status = int(
                        event["status_code"]
                    )

                    if (
                        not math.isfinite(duration)
                        or duration < 0
                        or not 100 <= status <= 599
                    ):
                        raise ValueError(
                            "Invalid event values."
                        )

                    events.append({
                        "environment": event["environment"],
                        "endpoint": event["endpoint"],
                        "status_code": status,
                        "duration_ms": duration,
                    })

                except (
                    ValueError,
                    TypeError,
                    KeyError,
                    json.JSONDecodeError,
                ):

                    malformed += 1

    records = []

    if events:

        frame = pd.DataFrame(events)

        for (environment, endpoint), group in (
            frame.groupby(
                ["environment", "endpoint"],
                sort=True,
            )
        ):

            success = group[
                group["status_code"].between(200, 299)
            ]

            errors = int(
                group["status_code"]
                .between(500, 599)
                .sum()
            )

            inference = endpoint in [
                "/predict",
                "/recommend",
            ]

            p95_success = (
                float(
                    success["duration_ms"]
                    .quantile(0.95)
                )
                if inference and not success.empty
                else None
            )

            review = errors > 0

            if (
                p95_success is not None
                and len(success) >= MIN_API_REQUESTS
                and p95_success > API_LATENCY_THRESHOLD_MS
            ):

                review = True

            sample_status = (
                "SUFFICIENT"
                if len(group) >= MIN_API_REQUESTS
                else "LOW_SUPPORT"
            )

            records.append({
                "environment": environment,
                "endpoint": endpoint,
                "request_count": len(group),
                "successful_requests": len(success),
                "client_errors": int(
                    group["status_code"]
                    .between(400, 499)
                    .sum()
                ),
                "server_errors": errors,
                "median_latency_ms": float(
                    group["duration_ms"].median()
                ),
                "p95_latency_ms": float(
                    group["duration_ms"].quantile(0.95)
                ),
                "successful_inference_p95_ms": p95_success,
                "sample_size_status": sample_status,
                "alert_status": (
                    "REVIEW" if review else "OK"
                ),
            })

    columns = [
        "environment",
        "endpoint",
        "request_count",
        "successful_requests",
        "client_errors",
        "server_errors",
        "median_latency_ms",
        "p95_latency_ms",
        "successful_inference_p95_ms",
        "sample_size_status",
        "alert_status",
    ]

    result = pd.DataFrame(
        records,
        columns=columns,
    )

    result.to_csv(
        REPORTS_DIR / "monitoring_api_requests.csv",
        index=False,
    )

    summary = {
        "log_file_available": log_path.exists(),
        "valid_events": len(events),
        "malformed_events": malformed,
        "validation_events": sum(
            event["environment"] == "validation"
            for event in events
        ),
        "local_service_events": sum(
            event["environment"] == "local_service"
            for event in events
        ),
        "server_errors": sum(
            500 <= event["status_code"] <= 599
            for event in events
        ),
        "alert_groups": int(
            result["alert_status"]
            .eq("REVIEW")
            .sum()
        ),
        "scope": "local_service_and_validation_requests",
    }

    return result, summary


# ============================================================
# 7. Sustainability and resource inventory
# ============================================================

def evaluate_resources():

    paths = [
        Path(PREPROCESSOR_FILE),
        MODELS_DIR / "best_dnn_model.pt",
        MODELS_DIR / "best_congestion_model.joblib",
        MODELS_DIR / "best_accident_risk_model.joblib",
    ]

    sizes = {
        path.name: path.stat().st_size
        for path in paths
    }

    with open(
        REPORTS_DIR / "api_validation_metadata.json",
        encoding="utf-8",
    ) as file:

        api_metadata = json.load(file)

    return {
        "inference_device": "CPU",
        "torch_inference_threads": 4,
        "models_loaded_once_per_api_process": True,
        "deployment_artifact_sizes_bytes": sizes,
        "total_deployment_artifact_bytes": sum(
            sizes.values()
        ),
        "integration_test_median_latency_ms": (
            api_metadata.get(
                "prediction_latency_median_ms"
            )
        ),
        "electricity_consumption_measured": False,
        "carbon_emissions_measured": False,
        "retraining_performed": False,
    }


# ============================================================
# 8. Visualisations
# ============================================================

def plot_drift(drift):

    top = drift.head(12).iloc[::-1]

    colors = top["drift_status"].map({
        "STABLE": BLUE,
        "MODERATE": ORANGE,
        "SIGNIFICANT": "#C62828",
    })

    fig, ax = plt.subplots(
        figsize=(12, 7),
        constrained_layout=True,
    )

    ax.barh(
        top["feature"],
        top["psi"],
        color=colors,
    )

    ax.axvline(
        PSI_MODERATE,
        color=ORANGE,
        linestyle="--",
        label="Moderate threshold (0.10)",
    )

    ax.axvline(
        PSI_SIGNIFICANT,
        color="#C62828",
        linestyle="--",
        label="Significant threshold (0.25)",
    )

    ax.set_title(
        "Historical Feature Drift\n"
        "Training Reference vs Independent Test",
        fontweight="bold",
        fontsize=16,
    )

    ax.set_xlabel("Population Stability Index (PSI)")

    ax.grid(axis="x", alpha=0.2)

    ax.legend()

    fig.savefig(
        FIGURES_DIR / "25_monitoring_feature_drift.png",
        dpi=300,
        bbox_inches="tight",
    )

    plt.close(fig)


def plot_subgroups(subgroups, baseline):

    data = subgroups.iloc[::-1].reset_index(drop=True)

    labels = [
        f"{row.group} (n={row.observations:,})"
        for row in data.itertuples()
    ]

    positions = np.arange(len(data))

    severe = data[
        "severe_congestion_recall"
    ].where(
        data["severe_congestion_support"]
        >= MIN_POSITIVE_SUPPORT
    )

    risk = data[
        "elevated_risk_recall"
    ].where(
        data["elevated_risk_support"]
        >= MIN_POSITIVE_SUPPORT
    )

    fig, axes = plt.subplots(
        1,
        2,
        figsize=(16, 8),
        constrained_layout=True,
    )

    colors = [
        GREY if observations < MIN_GROUP_SIZE else BLUE
        for observations in data["observations"]
    ]

    axes[0].barh(
        positions,
        data["rmse"],
        color=colors,
    )

    axes[0].axvline(
        baseline["rmse"],
        color=ORANGE,
        linestyle="--",
        label="Validation baseline",
    )

    axes[0].set_title(
        "Traffic Regression RMSE",
        fontweight="bold",
    )

    axes[0].set_xlabel("Vehicles per Hour")

    axes[0].set_yticks(
        positions,
        labels,
    )

    axes[0].legend()

    axes[1].barh(
        positions - 0.18,
        severe,
        height=0.34,
        color=BLUE,
        label="Severe congestion",
    )

    axes[1].barh(
        positions + 0.18,
        risk,
        height=0.34,
        color=GREEN,
        label="Elevated risk proxy",
    )

    axes[1].set_yticks(
        positions,
        labels,
    )

    axes[1].set_xlim(0, 1.05)

    axes[1].set_xlabel("Recall")

    axes[1].set_title(
        "Positive-Class Recall\n"
        "Minimum 30 Positive Observations",
        fontweight="bold",
    )

    axes[1].legend(
        loc="lower right"
    )

    for ax in axes:

        ax.grid(
            axis="x",
            alpha=0.2,
        )

    fig.suptitle(
        "Contextual Subgroup Performance\n"
        "Independent Test Dataset",
        fontsize=16,
        fontweight="bold",
    )

    fig.savefig(
        FIGURES_DIR / "26_monitoring_subgroup_performance.png",
        dpi=300,
        bbox_inches="tight",
    )

    plt.close(fig)


def plot_monthly(monthly, baseline):

    fig, axes = plt.subplots(
        1,
        2,
        figsize=(15, 6),
        constrained_layout=True,
    )

    months = monthly["month"]

    axes[0].plot(
        months,
        monthly["rmse"],
        marker="o",
        color=BLUE,
        label="Monthly test RMSE",
    )

    axes[0].axhline(
        baseline["rmse"],
        color=GREEN,
        linestyle="--",
        label="Validation baseline",
    )

    axes[0].axhline(
        baseline["rmse"] * RMSE_MULTIPLIER,
        color=ORANGE,
        linestyle="--",
        label="Review threshold",
    )

    axes[0].set_title(
        "Traffic Regression Performance",
        fontweight="bold",
    )

    axes[0].set_ylabel("RMSE (Vehicles per Hour)")

    axes[1].plot(
        months,
        monthly["congestion_macro_f1"],
        marker="o",
        color=BLUE,
        label="Congestion macro F1",
    )

    axes[1].plot(
        months,
        monthly["elevated_risk_recall"].where(
            monthly["elevated_risk_support"]
            >= MIN_POSITIVE_SUPPORT
        ),
        marker="s",
        color=GREEN,
        label="Elevated risk-proxy recall",
    )

    axes[1].set_ylim(0, 1.05)

    axes[1].set_title(
        "Classification Performance",
        fontweight="bold",
    )

    axes[1].set_ylabel("Score")

    for ax in axes:

        ax.tick_params(
            axis="x",
            rotation=45,
        )

        ax.grid(alpha=0.2)

        ax.legend()

    fig.suptitle(
        "Monthly Model Performance Monitoring\n"
        "Historical Independent Test Period",
        fontsize=16,
        fontweight="bold",
    )

    fig.savefig(
        FIGURES_DIR / "27_monitoring_monthly_performance.png",
        dpi=300,
        bbox_inches="tight",
    )

    plt.close(fig)


# ============================================================
# 9. Main monitoring pipeline
# ============================================================

def main():

    REPORTS_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    FIGURES_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    print("=" * 75)
    print("MODEL MONITORING AND RESPONSIBLE AI")
    print("=" * 75)

    train = load_partition(TRAIN_DATA_FILE)

    validation = load_partition(
        VALIDATION_DATA_FILE
    )

    test = load_partition(TEST_DATA_FILE)

    assert (
        train["date_time"].max()
        < validation["date_time"].min()
    )

    assert (
        validation["date_time"].max()
        < test["date_time"].min()
    )

    print(
        f"Training reference: {len(train):,} observations"
    )

    print(
        f"Validation baseline: {len(validation):,} observations"
    )

    print(
        f"Test monitoring: {len(test):,} observations"
    )

    print("\nEvaluating feature drift...")

    drift = evaluate_drift(
        train,
        test,
    )

    print("\nLoading trained models...")

    engine = PredictionEngine()

    validation_predictions = evaluate_predictions(
        engine,
        validation,
    )

    test_predictions = evaluate_predictions(
        engine,
        test,
    )

    baseline = calculate_performance(
        validation_predictions
    )

    test_metrics = calculate_performance(
        test_predictions
    )

    print("\nEvaluating temporal performance...")

    monthly = evaluate_monthly(
        test_predictions,
        baseline,
    )

    print("\nEvaluating contextual subgroups...")

    subgroups = evaluate_subgroups(
        test_predictions,
        baseline,
    )

    print("\nEvaluating API request logs...")

    api_results, api_summary = evaluate_api_logs()

    resources = evaluate_resources()

    plot_drift(drift)

    plot_subgroups(
        subgroups,
        baseline,
    )

    plot_monthly(
        monthly,
        baseline,
    )

    drift_counts = {
        status: int(
            drift["drift_status"]
            .eq(status)
            .sum()
        )
        for status in [
            "STABLE",
            "MODERATE",
            "SIGNIFICANT",
        ]
    }

    assert len(drift) == len(FEATURE_COLUMNS)

    assert monthly["observations"].sum() == len(test)

    metadata = {
        "monitoring_scope": "historical_and_local_prototype",
        "training_reference_observations": len(train),
        "validation_baseline_observations": len(validation),
        "test_observations": len(test),
        "feature_count": len(drift),
        "feature_drift_counts": drift_counts,
        "maximum_feature_psi": float(
            drift["psi"].max()
        ),
        "most_shifted_feature": str(
            drift.iloc[0]["feature"]
        ),
        "validation_performance_baseline": baseline,
        "independent_test_performance": test_metrics,
        "monthly_periods": len(monthly),
        "monthly_alerts": int(
            monthly["alert_status"]
            .eq("REVIEW")
            .sum()
        ),
        "contextual_subgroups": len(subgroups),
        "subgroup_alerts": int(
            subgroups["alert_status"]
            .eq("REVIEW")
            .sum()
        ),
        "low_support_subgroups": int(
            subgroups["alert_status"]
            .eq("LOW_SUPPORT")
            .sum()
        ),
        "api_monitoring": api_summary,
        "sustainability_and_resources": resources,
        "thresholds": {
            "psi_moderate": PSI_MODERATE,
            "psi_significant": PSI_SIGNIFICANT,
            "rmse_multiplier": RMSE_MULTIPLIER,
            "recall_drop": RECALL_DROP_THRESHOLD,
            "minimum_group_size": MIN_GROUP_SIZE,
            "minimum_positive_support": MIN_POSITIVE_SUPPORT,
            "api_p95_threshold_ms": API_LATENCY_THRESHOLD_MS,
            "minimum_api_requests": MIN_API_REQUESTS,
        },
        "limitations": [
            "Historical drift analysis is not live production monitoring.",
            "Seasonal distribution differences may contribute to PSI.",
            "January 2018 represents a partial test month.",
            "Subgroup metrics may differ due to class composition.",
            "Contextual groups are not protected demographic groups.",
            "Risk classification uses a rule-derived proxy.",
            "Local API latency is not production load testing.",
            "Energy use and carbon emissions were not measured.",
            "Alerts require human investigation, not automatic retraining.",
        ],
        "validation_status": "PASS",
    }

    with open(
        REPORTS_DIR / "monitoring_metadata.json",
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            metadata,
            file,
            indent=4,
            allow_nan=False,
        )

    print("\n" + "=" * 75)
    print("MONITORING SUMMARY")
    print("=" * 75)

    print(
        f"Features monitored: {len(drift)}"
    )

    print(
        f"Stable features: {drift_counts['STABLE']}"
    )

    print(
        f"Moderate drift: {drift_counts['MODERATE']}"
    )

    print(
        f"Significant drift: {drift_counts['SIGNIFICANT']}"
    )

    print("\nTop five shifted features:")

    print(
        drift[
            ["feature", "psi", "drift_status"]
        ].head(5).to_string(index=False)
    )

    print(
        f"\nValidation RMSE: {baseline['rmse']:.2f}"
    )

    print(
        f"Independent test RMSE: {test_metrics['rmse']:.2f}"
    )

    print(
        f"Monthly periods: {len(monthly)}"
    )

    print(
        f"Monthly alerts: {metadata['monthly_alerts']}"
    )

    print(
        f"Contextual subgroups: {len(subgroups)}"
    )

    print(
        f"Subgroup alerts: {metadata['subgroup_alerts']}"
    )

    print(
        f"API events analysed: {api_summary['valid_events']}"
    )

    print(
        f"API server errors: {api_summary['server_errors']}"
    )

    print(
        "Deployment artifacts: "
        f"{resources['total_deployment_artifact_bytes'] / 1048576:.2f} MiB"
    )

    print("Visualisations generated: 3")

    print("\nValidation Status: PASS")
    print(
        "Monitoring alerts require separate human review."
    )


if __name__ == "__main__":
    main()
