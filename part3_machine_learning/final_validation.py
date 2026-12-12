
"""
Milestone 12: Final capstone validation.

Validates data consistency, analytical evidence, trained models,
MLflow tracking, API integration and repository hygiene.
"""

import json
import math
import subprocess
from pathlib import Path

import mlflow
import numpy as np
import pandas as pd

from PIL import Image
from mlflow.tracking import MlflowClient
from fastapi.testclient import TestClient

from .config import (
    PROJECT_ROOT,
    FEATURE_DATA_FILE,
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
    MLFLOW_DIR,
)

from .recommendation_system.engine import (
    PredictionEngine,
)

from .deployment.api import create_app


ROOT = Path(PROJECT_ROOT)

DOCS = ROOT / "docs"

RESULTS = []


def require(condition, message):

    if not condition:
        raise ValueError(message)


def read_metadata(filename):

    with open(
        REPORTS_DIR / filename,
        encoding="utf-8",
    ) as file:

        return json.load(file)


def check(name, function):

    try:

        details = function()

        status = "PASS"

    except Exception as error:

        status = "FAIL"

        details = str(error)

    RESULTS.append({
        "validation_check": name,
        "status": status,
        "details": str(details),
    })

    print(
        f"{status:5} | {name}"
    )

    print(
        f"       {details}"
    )


def validate_source_code():

    files = []

    for directory in [
        ROOT / "part2_python",
        ROOT / "part3_machine_learning",
    ]:

        for path in directory.rglob("*.py"):

            if "tracking" in path.relative_to(
                directory
            ).parts:
                continue

            compile(
                path.read_bytes(),
                str(path),
                "exec",
            )

            files.append(path)

    require(
        bool(files),
        "No Python source files located.",
    )

    return (
        f"{len(files)} Python files compiled successfully."
    )


def validate_source_and_features():

    raw = pd.read_csv(
        ROOT / "data" / "raw" /
        "Metro_Interstate_Traffic_Volume.csv"
    )

    features = pd.read_csv(
        FEATURE_DATA_FILE
    )

    require(
        raw.shape == (48204, 9),
        "Unexpected source dataset dimensions.",
    )

    require(
        features.shape == (40575, 58),
        "Unexpected feature dataset dimensions.",
    )

    require(
        features["date_time"].is_unique,
        "Duplicate hourly observations detected.",
    )

    require(
        int(features["traffic_volume"].sum())
        == 133518143,
        "Total traffic volume mismatch.",
    )

    return (
        "48,204 source records; "
        "40,575 unique hourly observations; "
        "58 analytical columns."
    )


def validate_reconciliation():

    frame = pd.read_csv(
        DOCS / "10_sqlite_python_reconciliation.csv"
    )

    require(
        len(frame) == 16,
        "Unexpected reconciliation column count.",
    )

    require(
        frame["Validation_Status"].eq("PASS").all(),
        "SQLite-Python reconciliation failed.",
    )

    require(
        frame["Total_Accepted_Matches"]
        .eq(frame["Total_Rows"]).all(),
        "Unaccepted reconciliation values detected.",
    )

    total = int(
        frame["Total_Accepted_Matches"].sum()
    )

    require(
        total == 649200,
        "Unexpected reconciliation comparison count.",
    )

    return (
        f"All {total:,} comparisons accepted."
    )


def validate_ml_partitions():

    paths = [
        TRAIN_DATA_FILE,
        VALIDATION_DATA_FILE,
        TEST_DATA_FILE,
    ]

    expected_counts = [
        28402,
        6086,
        6087,
    ]

    partitions = []

    for path, expected in zip(
        paths,
        expected_counts,
    ):

        frame = pd.read_csv(path)

        frame["date_time"] = pd.to_datetime(
            frame["date_time"]
        )

        require(
            len(frame) == expected,
            f"Unexpected row count: {path.name}",
        )

        require(
            frame["date_time"].is_unique,
            f"Duplicate timestamps: {path.name}",
        )

        require(
            frame["date_time"].is_monotonic_increasing,
            f"Unsorted timestamps: {path.name}",
        )

        require(
            np.isfinite(
                frame[FEATURE_COLUMNS].to_numpy(
                    dtype=float
                )
            ).all(),
            f"Invalid predictors: {path.name}",
        )

        partitions.append(frame)

    train, validation, test = partitions

    require(
        train["date_time"].max()
        < validation["date_time"].min(),
        "Training-validation overlap.",
    )

    require(
        validation["date_time"].max()
        < test["date_time"].min(),
        "Validation-test overlap.",
    )

    require(
        len(FEATURE_COLUMNS) == 31,
        "Unexpected ML feature count.",
    )

    require(
        not set(FEATURE_COLUMNS).intersection([
            REGRESSION_TARGET,
            CONGESTION_TARGET,
            ACCIDENT_RISK_TARGET,
        ]),
        "Target leakage in predictor schema.",
    )

    return (
        "Chronological split verified: "
        "28,402 / 6,086 / 6,087; "
        "31 finite predictors."
    )


def validate_figures():

    groups = [
        (
            ROOT / "part2_python" / "figures",
            5,
        ),
        (
            FIGURES_DIR,
            27,
        ),
    ]

    for directory, expected in groups:

        numbers = set()

        for path in directory.glob("*.png"):

            prefix = path.name.split("_", 1)[0]

            if prefix.isdigit():

                numbers.add(int(prefix))

            with Image.open(path) as image:

                require(
                    image.width > 0
                    and image.height > 0,
                    f"Invalid image dimensions: {path.name}",
                )

                image.verify()

        require(
            set(range(1, expected + 1))
            .issubset(numbers),
            f"Missing numbered figures in {directory.name}",
        )

    return (
        "5 Part 2 and 27 Part 3 figures verified."
    )


def validate_reports():

    required = [
        "data_preparation_metadata.json",
        "regression_metrics.csv",
        "regression_metadata.json",
        "classification_metrics.csv",
        "classification_metadata.json",
        "congestion_classification_report.csv",
        "accident_risk_classification_report.csv",
        "clustering_evaluation.csv",
        "clustering_profiles.csv",
        "association_frequent_itemsets.csv",
        "association_rules.csv",
        "unsupervised_metadata.json",
        "deep_learning_metrics.csv",
        "deep_learning_training_history.csv",
        "deep_learning_model_comparison.csv",
        "deep_learning_metadata.json",
        "shap_feature_importance.csv",
        "lime_local_explanations.csv",
        "explainability_metadata.json",
        "mlflow_run_index.csv",
        "mlflow_tracking_metadata.json",
        "recommendation_scenarios.csv",
        "recommendation_backtest.csv",
        "recommendation_metadata.json",
        "api_validation_results.csv",
        "api_validation_metadata.json",
        "api_sample_responses.json",
        "api_openapi_schema.json",
        "monitoring_feature_drift.csv",
        "monitoring_monthly_performance.csv",
        "monitoring_subgroup_performance.csv",
        "monitoring_api_requests.csv",
        "monitoring_metadata.json",
    ]

    for filename in required:

        path = REPORTS_DIR / filename

        require(
            path.is_file()
            and path.stat().st_size > 0,
            f"Missing or empty report: {filename}",
        )

        if path.suffix == ".json":

            read_metadata(filename)

    for filename in [
        "explainability_metadata.json",
        "mlflow_tracking_metadata.json",
        "recommendation_metadata.json",
        "api_validation_metadata.json",
        "monitoring_metadata.json",
    ]:

        require(
            read_metadata(filename).get(
                "validation_status"
            ) == "PASS",
            f"Validation unsuccessful: {filename}",
        )

    return (
        f"{len(required)} required reports verified."
    )


def validate_model_inference():

    engine = PredictionEngine()

    test = pd.read_csv(TEST_DATA_FILE)

    predictions = engine.predict_preprocessed(
        test[FEATURE_COLUMNS],
        test["date_time"],
    )

    actual = test[
        REGRESSION_TARGET
    ].to_numpy(dtype=float)

    predicted = predictions[
        "predicted_traffic_volume"
    ].to_numpy(dtype=float)

    rmse = float(
        np.sqrt(
            np.mean((actual - predicted) ** 2)
        )
    )

    congestion_labels = np.asarray(
        CONGESTION_LABELS
    )[test[CONGESTION_TARGET].to_numpy(dtype=int)]

    risk_labels = np.asarray(
        ACCIDENT_RISK_LABELS
    )[test[ACCIDENT_RISK_TARGET].to_numpy(dtype=int)]

    congestion_accuracy = float(
        (
            predictions["predicted_congestion"].to_numpy()
            == congestion_labels
        ).mean()
    )

    risk_accuracy = float(
        (
            predictions["predicted_risk_proxy"].to_numpy()
            == risk_labels
        ).mean()
    )

    reference = read_metadata(
        "monitoring_metadata.json"
    )["independent_test_performance"]

    require(
        math.isclose(
            rmse,
            reference["rmse"],
            rel_tol=1e-5,
        ),
        "DNN regression result differs from recorded evidence.",
    )

    require(
        math.isclose(
            congestion_accuracy,
            reference["congestion_accuracy"],
            rel_tol=1e-8,
        ),
        "Congestion classification accuracy mismatch.",
    )

    require(
        math.isclose(
            risk_accuracy,
            reference["risk_proxy_accuracy"],
            rel_tol=1e-8,
        ),
        "Risk-proxy classification accuracy mismatch.",
    )

    return (
        f"DNN RMSE={rmse:.2f}; "
        f"Congestion accuracy={congestion_accuracy:.2%}; "
        f"Risk-proxy accuracy={risk_accuracy:.2%}."
    )


def validate_mlflow():

    database = (
        MLFLOW_DIR / "tracking" / "mlflow.db"
    )

    require(
        database.is_file(),
        "MLflow database missing.",
    )

    mlflow.set_tracking_uri(
        f"sqlite:///{database.resolve().as_posix()}"
    )

    index = pd.read_csv(
        REPORTS_DIR / "mlflow_run_index.csv"
    )

    require(
        len(index) == 20
        and index["run_id"].is_unique,
        "Expected 20 unique experiment runs.",
    )

    client = MlflowClient()

    for run_id in index["run_id"]:

        run = client.get_run(run_id)

        require(
            run.info.status == "FINISHED",
            f"MLflow run incomplete: {run_id}",
        )

    return (
        "20 unique completed MLflow runs verified."
    )


def validate_recommendations():

    metadata = read_metadata(
        "recommendation_metadata.json"
    )

    parity = metadata["feature_parity"]

    require(
        parity["status"] == "PASS"
        and parity["maximum_absolute_difference"] <= 1e-6,
        "Training-serving feature parity failed.",
    )

    scenarios = pd.read_csv(
        REPORTS_DIR / "recommendation_scenarios.csv"
    )

    replay = pd.read_csv(
        REPORTS_DIR / "recommendation_backtest.csv"
    )

    require(
        len(scenarios) == 45,
        "Unexpected scenario candidate count.",
    )

    require(
        len(replay) == 252,
        "Unexpected historical replay window count.",
    )

    require(
        scenarios["recommendation_score"]
        .between(0, 100).all(),
        "Invalid recommendation scores.",
    )

    return (
        "Feature parity confirmed; "
        "45 scenario candidates and "
        "252 historical replay windows verified."
    )


def validate_api():

    metadata = read_metadata(
        "api_validation_metadata.json"
    )

    require(
        metadata["total_tests"] == 18
        and metadata["passed_tests"] == 18
        and metadata["failed_tests"] == 0,
        "Recorded API integration tests did not all pass.",
    )

    samples = read_metadata(
        "api_sample_responses.json"
    )

    scenario = {
        "travel_date": "2018-07-18",
        "weather": "Clear",
        "temp_celsius": 22.0,
        "rain_1h": 0.0,
        "snow_1h": 0.0,
        "clouds_all": 5.0,
        "is_holiday": False,
    }

    app = create_app(
        environment="final_validation"
    )

    with TestClient(app) as client:

        health = client.get("/health")

        require(
            health.status_code == 200
            and health.json()["models_loaded"] == 3,
            "API readiness smoke test failed.",
        )

        response = client.post(
            "/predict",
            json={
                **scenario,
                "hour": 16,
            },
        )

        require(
            response.status_code == 200,
            "API prediction smoke test failed.",
        )

        volume = response.json()[
            "prediction"
        ]["predicted_traffic_volume"]

        expected_volume = samples[
            "prediction"
        ]["prediction"]["predicted_traffic_volume"]

        require(
            math.isclose(
                volume,
                expected_volume,
                rel_tol=1e-6,
            ),
            "API prediction differs from saved evidence.",
        )

        response = client.post(
            "/recommend",
            json={
                **scenario,
                "start_hour": 6,
                "end_hour": 10,
                "top_n": 3,
            },
        )

        require(
            response.status_code == 200,
            "API recommendation smoke test failed.",
        )

        best = response.json()["best_departure"]

        expected_best = samples[
            "recommendation"
        ]["best_departure"]

        require(
            best["date_time"] == expected_best["date_time"],
            "API recommendation differs from saved evidence.",
        )

        invalid = client.post(
            "/predict",
            json={
                **scenario,
                "hour": 24,
            },
        )

        require(
            invalid.status_code == 422,
            "API invalid input handling failed.",
        )

    return (
        "18 recorded integration tests passed; "
        "4 fresh API smoke tests passed."
    )


def validate_monitoring():

    data = read_metadata(
        "monitoring_metadata.json"
    )

    counts = data["feature_drift_counts"]

    require(
        sum(counts.values()) == 31,
        "Monitoring feature count mismatch.",
    )

    require(
        data["monthly_periods"] == 9,
        "Unexpected monitored month count.",
    )

    require(
        data["contextual_subgroups"] == 9,
        "Unexpected contextual subgroup count.",
    )

    return (
        f"31 features monitored; "
        f"{counts['SIGNIFICANT']} significant drift alerts; "
        f"{data['monthly_alerts']} monthly alerts; "
        f"{data['subgroup_alerts']} subgroup alerts retained."
    )


def validate_documentation():

    required = [
        ROOT / "README.md",
        ROOT / "requirements.txt",
        ROOT / "requirements_ml.txt",
        DOCS / "11_python_analytics_report.md",
        DOCS / "12_sample_pipeline.log",
        DOCS / "13_responsible_ai_and_monitoring.md",
        DOCS / "14_machine_learning_and_ai_report.md",
    ]

    for path in required:

        require(
            path.is_file()
            and path.stat().st_size > 0,
            f"Missing documentation: {path.name}",
        )

    readme = (ROOT / "README.md").read_text(
        encoding="utf-8-sig"
    )

    require(
        "part3_machine_learning.final_validation"
        in readme,
        "README reproduction instructions missing.",
    )

    return (
        "Technical reports, requirements and README verified."
    )


def validate_git_hygiene():

    ignored = [
        ".venv_ml/Scripts/python.exe",
        "part3_machine_learning/mlflow/tracking/mlflow.db",
        "part3_machine_learning/models/preprocessor.joblib",
        "part3_machine_learning/models/best_dnn_model.pt",
        "part3_machine_learning/logs/api_requests.jsonl",
    ]

    for path in ignored:

        result = subprocess.run(
            [
                "git",
                "check-ignore",
                "-q",
                path,
            ],
            cwd=ROOT,
            capture_output=True,
        )

        require(
            result.returncode == 0,
            f"Generated artifact is not ignored: {path}",
        )

    tracked = subprocess.check_output(
        ["git", "ls-files"],
        cwd=ROOT,
        text=True,
    ).splitlines()

    unexpected_models = [
        path
        for path in tracked
        if path.startswith(
            "part3_machine_learning/models/"
        )
        and Path(path).suffix.lower() in {
            ".joblib",
            ".pt",
            ".pth",
            ".pkl",
        }
    ]

    require(
        not unexpected_models,
        "Generated model binaries are tracked in Git.",
    )

    return (
        "Virtual environment, model binaries, "
        "runtime logs and MLflow database excluded."
    )


def main():

    RESULTS.clear()

    DOCS.mkdir(
        parents=True,
        exist_ok=True,
    )

    print("=" * 75)
    print("SMART CITY TRAFFIC INTELLIGENCE")
    print("FINAL CAPSTONE VALIDATION")
    print("=" * 75)

    checks = [
        ("Python source syntax", validate_source_code),
        ("Source data and analytical features", validate_source_and_features),
        ("SQLite-Python reconciliation", validate_reconciliation),
        ("Machine learning partitions", validate_ml_partitions),
        ("Analytical visualisations", validate_figures),
        ("Analytical report inventory", validate_reports),
        ("Independent test model inference", validate_model_inference),
        ("MLflow experiment tracking", validate_mlflow),
        ("Recommendation system", validate_recommendations),
        ("FastAPI integration", validate_api),
        ("Monitoring and retained alerts", validate_monitoring),
        ("Documentation and reproducibility instructions", validate_documentation),
        ("Git repository hygiene", validate_git_hygiene),
    ]

    for name, function in checks:

        check(
            name,
            function,
        )

    results = pd.DataFrame(RESULTS)

    results.to_csv(
        DOCS / "15_final_validation.csv",
        index=False,
    )

    passed = int(
        results["status"].eq("PASS").sum()
    )

    total = len(results)

    failed = total - passed

    summary = {
        "project": "Smart City Traffic Intelligence",
        "validation_scope": (
            "Cross-stage artifact verification, "
            "independent test inference and API smoke tests."
        ),
        "total_checks": total,
        "passed_checks": passed,
        "failed_checks": failed,
        "model_retraining_performed": False,
        "fresh_environment_reproduction_performed": False,
        "monitoring_alerts_retained": True,
        "validation_status": (
            "PASS" if failed == 0 else "FAIL"
        ),
        "checks": RESULTS,
    }

    with open(
        DOCS / "15_final_validation.json",
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            summary,
            file,
            indent=4,
        )

    print("\n" + "=" * 75)
    print("FINAL CAPSTONE VALIDATION SUMMARY")
    print("=" * 75)

    print(f"Total checks : {total}")
    print(f"Passed       : {passed}")
    print(f"Failed       : {failed}")

    print(
        f"Validation Status: "
        f"{summary['validation_status']}"
    )

    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
