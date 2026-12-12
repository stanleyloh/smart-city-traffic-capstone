
"""
Milestone 8: MLflow Experiment Tracking.

Retrospective registration of completed machine learning
experiments, evaluation metrics and model artifacts.
"""

import hashlib
import json
import logging
import math
import re

import joblib
import mlflow
import pandas as pd
import torch

from mlflow.tracking import MlflowClient

from .config import (
    MODELS_DIR,
    REPORTS_DIR,
    FIGURES_DIR,
    MLFLOW_DIR,
    TRAIN_DATA_FILE,
    VALIDATION_DATA_FILE,
    TEST_DATA_FILE,
    FEATURE_COLUMNS,
    RANDOM_STATE,
)


LOGGER = logging.getLogger(__name__)

EXPERIMENT_NAME = "Smart City Traffic Intelligence - Part 3"

TRACKING_DIR = MLFLOW_DIR / "tracking"
DATABASE_FILE = TRACKING_DIR / "mlflow.db"
ARTIFACT_DIR = TRACKING_DIR / "artifacts"

RUN_INDEX_FILE = REPORTS_DIR / "mlflow_run_index.csv"
METADATA_FILE = REPORTS_DIR / "mlflow_tracking_metadata.json"

RUN_INDEX = []


def normalise_name(value):
    """Convert names into consistent metric identifiers."""

    return re.sub(
        r"[^a-z0-9]+",
        "_",
        str(value).lower(),
    ).strip("_")


def read_report(filename):
    """Load an existing analytical report."""

    path = REPORTS_DIR / filename

    if not path.exists():
        raise FileNotFoundError(path)

    frame = pd.read_csv(path)

    frame.columns = [
        normalise_name(column)
        for column in frame.columns
    ]

    return frame


def read_metadata(filename):
    """Load an existing JSON metadata report."""

    with open(
        REPORTS_DIR / filename,
        encoding="utf-8",
    ) as file:
        return json.load(file)


def find_column(frame, aliases, required=False):
    """Identify a column using supported naming conventions."""

    for alias in aliases:
        if alias in frame.columns:
            return alias

    if required:
        raise ValueError(
            f"Expected one of {aliases}. "
            f"Available columns: {list(frame.columns)}"
        )

    return None


def file_hash(path):
    """Calculate a reproducible artifact fingerprint."""

    digest = hashlib.sha256()

    with open(path, "rb") as file:
        for chunk in iter(
            lambda: file.read(1024 * 1024),
            b"",
        ):
            digest.update(chunk)

    return digest.hexdigest()


def report_paths(*filenames):
    return [
        REPORTS_DIR / filename
        for filename in filenames
    ]


def figure_paths(start, end):
    """Select figures by their numbered prefixes."""

    paths = []

    for path in sorted(FIGURES_DIR.glob("*.png")):

        prefix = path.name.split("_", 1)[0]

        if prefix.isdigit():
            if start <= int(prefix) <= end:
                paths.append(path)

    return paths


def serialise_params(params):
    """Convert model parameters into MLflow-compatible values."""

    result = {}

    for key, value in params.items():

        if isinstance(value, (dict, list, tuple)):
            result[key] = json.dumps(
                value,
                default=str,
                sort_keys=True,
            )

        else:
            result[key] = str(value)

    return result


def extract_metrics(frame, excluded_columns=None):
    """Extract numeric metrics from evaluation report rows."""

    excluded = set(excluded_columns or [])

    split_column = find_column(
        frame,
        [
            "split",
            "dataset",
            "dataset_split",
            "data_split",
            "evaluation_split",
            "partition",
            "subset",
            "set",
            "evaluation_set",
        ],
    )

    if split_column:
        excluded.add(split_column)

    metrics = {}

    for row_number, (_, row) in enumerate(frame.iterrows()):

        if split_column:

            prefix = normalise_name(row[split_column])

            prefix = {
                "train": "training",
                "val": "validation",
                "valid": "validation",
                "testing": "test",
            }.get(prefix, prefix)

        elif len(frame) > 1:
            prefix = f"row_{row_number + 1}"

        else:
            prefix = ""

        for column, value in row.items():

            if column in excluded:
                continue

            if isinstance(value, bool) or pd.isna(value):
                continue

            try:
                numeric_value = float(value)

            except (TypeError, ValueError):
                continue

            if not math.isfinite(numeric_value):
                continue

            key = (
                f"{prefix}_{column}"
                if prefix
                else column
            )

            if key in metrics:
                if metrics[key] != numeric_value:
                    raise ValueError(
                        f"Conflicting metric values: {key}"
                    )

            metrics[key] = numeric_value

    return metrics


def configure_tracking():
    """Initialise the local SQLite tracking backend."""

    TRACKING_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    ARTIFACT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    database_path = DATABASE_FILE.resolve().as_posix()

    tracking_uri = f"sqlite:///{database_path}"

    mlflow.set_tracking_uri(tracking_uri)

    experiment = mlflow.get_experiment_by_name(
        EXPERIMENT_NAME
    )

    if experiment is None:

        experiment_id = mlflow.create_experiment(
            EXPERIMENT_NAME,
            artifact_location=ARTIFACT_DIR.resolve().as_uri(),
        )

    else:
        experiment_id = experiment.experiment_id

    mlflow.set_experiment(EXPERIMENT_NAME)

    LOGGER.info(
        "MLflow experiment configured. ID=%s",
        experiment_id,
    )

    return experiment_id


def register_run(
    name,
    category,
    params,
    metrics,
    artifacts,
):
    """Register an experiment using existing execution evidence."""

    params = serialise_params(params)

    metrics = {
        key: float(value)
        for key, value in metrics.items()
        if math.isfinite(float(value))
    }

    artifact_paths = sorted(
        set(artifacts),
        key=lambda path: str(path),
    )

    fingerprints = {}

    for path in artifact_paths:

        if not path.is_file():
            raise FileNotFoundError(path)

        fingerprints[path.name] = file_hash(path)

    fingerprint_data = {
        "name": name,
        "category": category,
        "params": params,
        "metrics": metrics,
        "artifacts": fingerprints,
    }

    fingerprint = hashlib.sha256(
        json.dumps(
            fingerprint_data,
            sort_keys=True,
            default=str,
        ).encode("utf-8")
    ).hexdigest()

    client = MlflowClient()

    experiment = mlflow.get_experiment_by_name(
        EXPERIMENT_NAME
    )

    existing_runs = client.search_runs(
        experiment_ids=[experiment.experiment_id],
        filter_string=(
            f"tags.capstone_fingerprint = '{fingerprint}'"
        ),
    )

    completed = [
        run for run in existing_runs
        if run.info.status == "FINISHED"
    ]

    if completed:

        run_id = completed[0].info.run_id
        action = "REUSED"

        LOGGER.info("Existing run reused: %s", name)

    else:

        with mlflow.start_run(run_name=name) as run:

            run_id = run.info.run_id

            mlflow.set_tags({
                "category": category,
                "tracking_mode": "retrospective_import",
                "source": "completed_capstone_pipeline",
                "capstone_fingerprint": fingerprint,
                "random_state": str(RANDOM_STATE),
            })

            if params:
                mlflow.log_params(params)

            if metrics:
                mlflow.log_metrics(metrics)

            for path in artifact_paths:

                if path.suffix.lower() == ".png":
                    folder = "figures"

                elif path.suffix.lower() in {
                    ".joblib", ".pt", ".pkl", ".pth"
                }:
                    folder = "models"

                else:
                    folder = "reports"

                mlflow.log_artifact(
                    str(path.resolve()),
                    artifact_path=folder,
                )

        action = "CREATED"

        LOGGER.info("Experiment run registered: %s", name)

    RUN_INDEX.append({
        "run_name": name,
        "category": category,
        "run_id": run_id,
        "parameter_count": len(params),
        "metric_count": len(metrics),
        "artifact_count": len(artifact_paths),
        "action": action,
        "status": "FINISHED",
    })


def model_parameters(path):
    """Read hyperparameters from an existing model artifact."""

    model = joblib.load(path)

    if hasattr(model, "get_params"):
        return model.get_params(deep=False)

    return {}


def register_data_preparation():
    """Track dataset preparation and preprocessing evidence."""

    train_count = len(
        pd.read_csv(
            TRAIN_DATA_FILE,
            usecols=["date_time"],
        )
    )

    validation_count = len(
        pd.read_csv(
            VALIDATION_DATA_FILE,
            usecols=["date_time"],
        )
    )

    test_count = len(
        pd.read_csv(
            TEST_DATA_FILE,
            usecols=["date_time"],
        )
    )

    register_run(
        name="Data Preparation",
        category="Data Preparation",
        params={
            "split_strategy": "chronological",
            "preprocessing_fit": "training_only",
            "feature_count": len(FEATURE_COLUMNS),
            "random_state": RANDOM_STATE,
        },
        metrics={
            "training_observations": train_count,
            "validation_observations": validation_count,
            "test_observations": test_count,
            "total_observations": (
                train_count + validation_count + test_count
            ),
        },
        artifacts=report_paths(
            "data_preparation_metadata.json",
        ) + [
            MODELS_DIR / "preprocessor.joblib",
        ],
    )


def register_regression():
    """Register classical regression model evaluations."""

    frame = read_report("regression_metrics.csv")

    model_column = find_column(
        frame,
        [
            "model",
            "model_name",
            "algorithm",
            "estimator",
            "regressor",
        ],
        required=True,
    )

    for model_name, subset in frame.groupby(
        model_column,
        sort=False,
    ):

        params = {
            "algorithm": model_name,
            "random_state": RANDOM_STATE,
        }

        artifacts = report_paths(
            "regression_metrics.csv",
            "regression_metadata.json",
        )

        model_key = normalise_name(model_name)

        if "randomforest" in model_key.replace("_", ""):

            path = MODELS_DIR / "best_regression_model.joblib"

            params.update(model_parameters(path))
            params["selected_classical_model"] = True

            artifacts += [
                path,
                REPORTS_DIR / "regression_feature_importance.csv",
            ]

            artifacts += figure_paths(1, 5)

        register_run(
            name=f"Regression - {model_name}",
            category="Regression",
            params=params,
            metrics=extract_metrics(
                subset,
                [model_column],
            ),
            artifacts=artifacts,
        )


def register_classification():
    """Register congestion and accident-risk proxy classifiers."""

    frame = read_report("classification_metrics.csv")

    model_column = find_column(
        frame,
        [
            "model",
            "model_name",
            "classifier",
            "algorithm",
            "estimator",
        ],
        required=True,
    )

    task_column = find_column(
        frame,
        [
            "task",
            "task_name",
            "classification_task",
            "classification_type",
            "target",
            "target_name",
            "problem",
        ],
        required=True,
    )

    for (task, model_name), subset in frame.groupby(
        [task_column, model_column],
        sort=False,
    ):

        params = {
            "algorithm": model_name,
            "classification_task": task,
            "random_state": RANDOM_STATE,
        }

        artifacts = report_paths(
            "classification_metrics.csv",
            "classification_metadata.json",
        )

        task_key = normalise_name(task)
        model_key = normalise_name(model_name)

        if "risk" in task_key or "accident" in task_key:

            params["target_type"] = "rule_derived_proxy"

            selected_path = (
                MODELS_DIR / "best_accident_risk_model.joblib"
            )

            selected_report = (
                "accident_risk_classification_report.csv"
            )

            selected_figures = figure_paths(8, 9)

        elif "congestion" in task_key:

            params["target_type"] = "quartile_based_congestion"

            selected_path = (
                MODELS_DIR / "best_congestion_model.joblib"
            )

            selected_report = (
                "congestion_classification_report.csv"
            )

            selected_figures = figure_paths(7, 7)

        else:

            raise ValueError(
                f"Unrecognised classification task: {task}"
            )

        if "randomforest" in model_key.replace("_", ""):

            params.update(
                model_parameters(selected_path)
            )

            params["selected_model"] = True

            artifacts += [
                selected_path,
                REPORTS_DIR / selected_report,
            ]

            artifacts += selected_figures
            artifacts += figure_paths(6, 6)

        register_run(
            name=f"Classification - {task} - {model_name}",
            category="Classification",
            params=params,
            metrics=extract_metrics(
                subset,
                [task_column, model_column],
            ),
            artifacts=artifacts,
        )


def register_clustering():
    """Register evaluated K-Means cluster counts."""

    frame = read_report("clustering_evaluation.csv")

    k_column = find_column(
        frame,
        [
            "k",
            "n_clusters",
            "cluster_count",
            "number_of_clusters",
        ],
        required=True,
    )

    for k, subset in frame.groupby(
        k_column,
        sort=True,
    ):

        k = int(k)

        params = {
            "algorithm": "K-Means",
            "n_clusters": k,
            "random_state": RANDOM_STATE,
            "selected_model": k == 3,
        }

        artifacts = report_paths(
            "clustering_evaluation.csv",
            "unsupervised_metadata.json",
        )

        if k == 3:

            path = MODELS_DIR / "traffic_clustering_model.joblib"

            params.update(model_parameters(path))

            artifacts += [
                path,
                REPORTS_DIR / "clustering_profiles.csv",
            ]

            artifacts += figure_paths(10, 12)

        register_run(
            name=f"K-Means - K={k}",
            category="Clustering",
            params=params,
            metrics=extract_metrics(
                subset,
                [k_column],
            ),
            artifacts=artifacts,
        )


def register_association_rules():
    """Track Apriori association rule mining."""

    rules = read_report("association_rules.csv")

    itemsets = read_report(
        "association_frequent_itemsets.csv"
    )

    register_run(
        name="Apriori Association Rules",
        category="Association Rule Mining",
        params={
            "algorithm": "Apriori",
            "minimum_support": 0.02,
            "minimum_confidence": 0.60,
            "minimum_lift": 1.20,
            "rule_discovery_dataset": "training",
        },
        metrics={
            "frequent_itemset_count": len(itemsets),
            "association_rule_count": len(rules),
        },
        artifacts=report_paths(
            "association_rules.csv",
            "association_frequent_itemsets.csv",
            "unsupervised_metadata.json",
        ) + figure_paths(13, 14),
    )


def register_deep_learning():
    """Register the selected PyTorch deep neural network."""

    checkpoint_path = MODELS_DIR / "best_dnn_model.pt"

    checkpoint = torch.load(
        checkpoint_path,
        map_location="cpu",
        weights_only=True,
    )

    frame = read_report("deep_learning_metrics.csv")

    model_column = find_column(
        frame,
        ["model", "model_name", "algorithm"],
    )

    excluded = (
        [model_column]
        if model_column
        else []
    )

    params = {
        "framework": "PyTorch",
        "algorithm": "Deep Neural Network",
        "input_size": checkpoint["input_size"],
        "hidden_layers": checkpoint["hidden_layers"],
        "dropout_rate": checkpoint["dropout_rate"],
        "best_epoch": checkpoint["best_epoch"],
        "random_state": RANDOM_STATE,
        "preferred_regression_model": True,
        "selection_metric": "validation_rmse",
    }

    metadata = read_metadata(
        "deep_learning_metadata.json"
    )

    for key in [
        "hyperparameters",
        "training_config",
        "training_configuration",
        "model_config",
    ]:

        section = metadata.get(key)

        if isinstance(section, dict):

            for parameter, value in section.items():

                params[
                    f"{key}_{parameter}"
                ] = value

    register_run(
        name="Deep Neural Network",
        category="Deep Learning",
        params=params,
        metrics=extract_metrics(
            frame,
            excluded,
        ),
        artifacts=report_paths(
            "deep_learning_metrics.csv",
            "deep_learning_metadata.json",
            "deep_learning_training_history.csv",
            "deep_learning_model_comparison.csv",
        ) + [
            checkpoint_path,
        ] + figure_paths(15, 18),
    )


def register_explainability():
    """Track explainability results and validation diagnostics."""

    metadata = read_metadata(
        "explainability_metadata.json"
    )

    shap_metadata = metadata["shap"]
    lime_metadata = metadata["lime"]

    metrics = {
        "shap_test_observations": shap_metadata[
            "test_observations_explained"
        ],
        "shap_background_observations": shap_metadata[
            "dnn_background_observations"
        ],
    }

    for model, details in shap_metadata[
        "tree_shap_diagnostics"
    ].items():

        key = normalise_name(model)

        metrics[
            f"{key}_maximum_additivity_error"
        ] = details["maximum_additivity_error"]

    for model, details in lime_metadata[
        "local_explanation_diagnostics"
    ].items():

        key = normalise_name(model)

        score = details.get(
            "local_surrogate_r_squared"
        )

        if score is not None:

            metrics[
                f"{key}_lime_surrogate_r_squared"
            ] = score

    register_run(
        name="SHAP and LIME Explainability",
        category="Explainable AI",
        params={
            "shap_methods": "GradientExplainer, TreeExplainer",
            "lime_method": "LimeTabularExplainer",
            "lime_observation": lime_metadata[
                "explained_timestamp"
            ],
            "lime_synthetic_samples": lime_metadata[
                "synthetic_samples_per_explanation"
            ],
            "evaluation_dataset": "independent_test",
            "causal_interpretation": False,
        },
        metrics=metrics,
        artifacts=report_paths(
            "shap_feature_importance.csv",
            "lime_local_explanations.csv",
            "explainability_metadata.json",
        ) + figure_paths(19, 22),
    )


def export_tracking_evidence(experiment_id):
    """Export version-controlled experiment tracking evidence."""

    index = pd.DataFrame(RUN_INDEX)

    index.to_csv(
        RUN_INDEX_FILE,
        index=False,
    )

    created = int(
        (index["action"] == "CREATED").sum()
    )

    reused = int(
        (index["action"] == "REUSED").sum()
    )

    metadata = {
        "experiment_name": EXPERIMENT_NAME,
        "experiment_id": experiment_id,
        "mlflow_version": mlflow.__version__,
        "backend": "SQLite",
        "database": (
            "part3_machine_learning/mlflow/tracking/mlflow.db"
        ),
        "artifact_storage": "local_filesystem",
        "tracking_mode": "retrospective_import",
        "model_retraining_performed": False,
        "duplicate_run_prevention": "SHA-256 fingerprints",
        "experiment_runs": len(index),
        "new_runs_created": created,
        "existing_runs_reused": reused,
        "categories": index.groupby(
            "category"
        ).size().to_dict(),
        "total_metrics_registered": int(
            index["metric_count"].sum()
        ),
        "total_artifact_references": int(
            index["artifact_count"].sum()
        ),
        "validation_status": "PASS",
    }

    with open(
        METADATA_FILE,
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            metadata,
            file,
            indent=4,
            default=str,
        )

    print("\n" + "=" * 65)
    print("MLFLOW EXPERIMENT TRACKING SUMMARY")
    print("=" * 65)

    print(f"Experiment            : {EXPERIMENT_NAME}")
    print(f"Experiment ID         : {experiment_id}")
    print(f"MLflow version        : {mlflow.__version__}")
    print(f"Registered runs       : {len(index)}")
    print(f"New runs created      : {created}")
    print(f"Existing runs reused  : {reused}")
    print(f"Metrics registered    : {metadata['total_metrics_registered']}")
    print(f"Artifact references   : {metadata['total_artifact_references']}")

    print("\nExperiment categories:")

    print(
        index.groupby("category")
        .size()
        .to_string()
    )

    print("\nValidation Status: PASS")


def main():
    """Execute the experiment registration pipeline."""

    logging.basicConfig(
        level=logging.INFO,
        format=(
            "%(asctime)s | %(levelname)-8s | "
            "%(name)s | %(message)s"
        ),
    )

    RUN_INDEX.clear()

    REPORTS_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    LOGGER.info("=" * 65)
    LOGGER.info("MLFLOW EXPERIMENT TRACKING STARTED")
    LOGGER.info("=" * 65)

    experiment_id = configure_tracking()

    register_data_preparation()
    register_regression()
    register_classification()
    register_clustering()
    register_association_rules()
    register_deep_learning()
    register_explainability()

    export_tracking_evidence(experiment_id)

    LOGGER.info(
        "MLFLOW EXPERIMENT TRACKING COMPLETED"
    )


if __name__ == "__main__":
    main()
