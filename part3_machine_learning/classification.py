
"""
Smart City Traffic Intelligence Capstone
Part 3 - Machine Learning

Module: classification.py

Purpose:
    Multiclass traffic congestion classification and
    binary accident-risk proxy classification.

Methodology:
    - Chronological training, validation and testing
    - Training-only preprocessing
    - Dummy classification baselines
    - Logistic Regression
    - Random Forest Classification
    - Validation-based model selection
    - Independent test evaluation
    - Classification metric and visualisation exports
"""

import argparse
import json
import logging
import time
from pathlib import Path

import joblib
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression

from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay,
    roc_auc_score,
    average_precision_score,
    roc_curve,
    precision_recall_curve,
)

from .config import (
    TRAIN_DATA_FILE,
    VALIDATION_DATA_FILE,
    TEST_DATA_FILE,
    MODELS_DIR,
    FIGURES_DIR,
    REPORTS_DIR,
    LOG_DIR,
    FEATURE_COLUMNS,
    RANDOM_STATE,
    CONGESTION_TARGET,
    ACCIDENT_RISK_TARGET,
    CONGESTION_LABELS,
    ACCIDENT_RISK_LABELS,
)

from part2_python.logging_config import configure_logging


logger = logging.getLogger(__name__)

CLASSIFICATION_LOG_FILE = (
    LOG_DIR / "classification.log"
)

PRIMARY_COLOUR = "#194F75"
SECONDARY_COLOUR = "#E87532"
BASELINE_COLOUR = "#95A4B7"


# ============================================================
# Validation utilities
# ============================================================

def validate(condition, message):

    if not condition:
        raise ValueError(
            f"Validation FAILED: {message}"
        )

    logger.info(
        "Validation PASSED: %s",
        message,
    )


# ============================================================
# Dataset loading
# ============================================================

def load_dataset(file_path, dataset_name):

    logger.info(
        "Loading %s dataset: %s",
        dataset_name,
        file_path,
    )

    dataframe = pd.read_csv(file_path)

    required_columns = [
        "date_time",
        *FEATURE_COLUMNS,
        CONGESTION_TARGET,
        ACCIDENT_RISK_TARGET,
    ]

    validate(
        set(required_columns).issubset(
            dataframe.columns
        ),
        f"{dataset_name}: required columns present",
    )

    dataframe["date_time"] = pd.to_datetime(
        dataframe["date_time"],
        errors="raise",
    )

    validate(
        dataframe["date_time"].notna().all(),
        f"{dataset_name}: valid timestamps",
    )

    validate(
        dataframe["date_time"].is_monotonic_increasing,
        f"{dataset_name}: chronological ordering",
    )

    validate(
        dataframe["date_time"].is_unique,
        f"{dataset_name}: unique timestamps",
    )

    predictors = dataframe[
        FEATURE_COLUMNS
    ].to_numpy(dtype=float)

    validate(
        np.isfinite(predictors).all(),
        f"{dataset_name}: finite predictors",
    )

    logger.info(
        "%s dataset loaded. Rows=%s, Predictors=%s",
        dataset_name,
        len(dataframe),
        len(FEATURE_COLUMNS),
    )

    return dataframe


# ============================================================
# Classification task definitions
# ============================================================

def get_task_configurations():

    return {
        "congestion": {
            "title": "Traffic Congestion",
            "target": CONGESTION_TARGET,
            "labels": [0, 1, 2, 3],
            "class_names": list(CONGESTION_LABELS),
            "selection_metric": "F1_Macro",
            "class_weight": None,
        },
        "accident_risk": {
            "title": "Accident-Risk Proxy",
            "target": ACCIDENT_RISK_TARGET,
            "labels": [0, 1],
            "class_names": list(ACCIDENT_RISK_LABELS),
            "selection_metric": "F1_Positive",
            "class_weight": "balanced",
        },
    }


def prepare_task_data(
    dataframe,
    task_name,
    task_config,
    dataset_name,
):

    target = task_config["target"]

    target_values = pd.to_numeric(
        dataframe[target],
        errors="raise",
    )

    valid_labels = target_values.isin(
        task_config["labels"]
    )

    excluded_rows = int(
        (~valid_labels).sum()
    )

    if task_name == "congestion":

        validate(
            excluded_rows == 0,
            f"{dataset_name}: valid congestion labels",
        )

    elif excluded_rows:

        # Unknown proxy labels may be represented
        # by null values or the sentinel -1.
        unknown_values = target_values[
            ~valid_labels
        ]

        validate(
            (
                unknown_values.isna()
                | unknown_values.eq(-1)
            ).all(),
            f"{dataset_name}: excluded risk labels are unknown",
        )

        logger.warning(
            "%s | %s | Excluded unknown labels=%s",
            task_name,
            dataset_name,
            excluded_rows,
        )

    selected = dataframe.loc[
        valid_labels
    ].copy()

    X = selected[FEATURE_COLUMNS]

    y = target_values.loc[
        valid_labels
    ].astype(int)

    timestamps = selected[
        "date_time"
    ].reset_index(drop=True)

    validate(
        set(y.unique()) == set(
            task_config["labels"]
        ),
        f"{task_name}: {dataset_name} contains all classes",
    )

    logger.info(
        "%s | %s | Class distribution=%s",
        task_name,
        dataset_name,
        y.value_counts().sort_index().to_dict(),
    )

    return X, y, timestamps


# ============================================================
# Model definitions
# ============================================================

def build_models(task_config):

    class_weight = task_config[
        "class_weight"
    ]

    return {
        "Dummy Classifier": DummyClassifier(
            strategy="most_frequent",
            random_state=RANDOM_STATE,
        ),

        "Logistic Regression": LogisticRegression(
            max_iter=2000,
            class_weight=class_weight,
            random_state=RANDOM_STATE,
        ),

        "Random Forest": RandomForestClassifier(
            n_estimators=100,
            max_depth=16,
            min_samples_leaf=5,
            max_features="sqrt",
            class_weight=class_weight,
            random_state=RANDOM_STATE,
            n_jobs=4,
        ),
    }


# ============================================================
# Classification evaluation
# ============================================================

def evaluate_model(
    model,
    model_name,
    task_name,
    dataset_name,
    X,
    y,
    task_config,
    training_time,
):

    start_time = time.perf_counter()

    predictions = model.predict(X)

    probabilities = model.predict_proba(X)

    inference_time = (
        time.perf_counter() - start_time
    )

    validate(
        len(predictions) == len(y),
        f"{task_name}: {dataset_name} prediction count",
    )

    validate(
        np.isfinite(probabilities).all(),
        f"{task_name}: finite class probabilities",
    )

    validate(
        np.allclose(
            probabilities.sum(axis=1),
            1.0,
        ),
        f"{task_name}: probabilities sum to one",
    )

    labels = task_config["labels"]

    metrics = {
        "Task": task_name,
        "Model": model_name,
        "Dataset": dataset_name,
        "Observations": len(y),

        "Accuracy": float(
            accuracy_score(y, predictions)
        ),

        "Balanced_Accuracy": float(
            balanced_accuracy_score(
                y,
                predictions,
            )
        ),

        "Precision_Macro": float(
            precision_score(
                y,
                predictions,
                labels=labels,
                average="macro",
                zero_division=0,
            )
        ),

        "Recall_Macro": float(
            recall_score(
                y,
                predictions,
                labels=labels,
                average="macro",
                zero_division=0,
            )
        ),

        "F1_Macro": float(
            f1_score(
                y,
                predictions,
                labels=labels,
                average="macro",
                zero_division=0,
            )
        ),

        "F1_Weighted": float(
            f1_score(
                y,
                predictions,
                labels=labels,
                average="weighted",
                zero_division=0,
            )
        ),

        "Training_Time_Seconds": float(
            training_time
        ),

        "Inference_Time_Seconds": float(
            inference_time
        ),
    }

    if task_name == "accident_risk":

        positive_index = list(
            model.classes_
        ).index(1)

        positive_probabilities = probabilities[
            :, positive_index
        ]

        metrics.update({
            "Precision_Positive": float(
                precision_score(
                    y,
                    predictions,
                    zero_division=0,
                )
            ),

            "Recall_Positive": float(
                recall_score(
                    y,
                    predictions,
                    zero_division=0,
                )
            ),

            "F1_Positive": float(
                f1_score(
                    y,
                    predictions,
                    zero_division=0,
                )
            ),

            "ROC_AUC": float(
                roc_auc_score(
                    y,
                    positive_probabilities,
                )
            ),

            "Average_Precision": float(
                average_precision_score(
                    y,
                    positive_probabilities,
                )
            ),
        })

    logger.info(
        "%s | %s | %s | "
        "Accuracy=%.4f | "
        "Balanced Accuracy=%.4f | "
        "Macro F1=%.4f",
        task_name,
        model_name,
        dataset_name,
        metrics["Accuracy"],
        metrics["Balanced_Accuracy"],
        metrics["F1_Macro"],
    )

    if task_name == "accident_risk":

        logger.info(
            "Risk proxy | Precision=%.4f | "
            "Recall=%.4f | F1=%.4f | "
            "ROC-AUC=%.4f | AP=%.4f",
            metrics["Precision_Positive"],
            metrics["Recall_Positive"],
            metrics["F1_Positive"],
            metrics["ROC_AUC"],
            metrics["Average_Precision"],
        )

    return metrics, predictions, probabilities


# ============================================================
# Model training and validation-based selection
# ============================================================

def train_and_select(
    task_name,
    task_config,
    train_dataframe,
    validation_dataframe,
):

    X_train, y_train, _ = prepare_task_data(
        train_dataframe,
        task_name,
        task_config,
        "Training",
    )

    X_val, y_val, _ = prepare_task_data(
        validation_dataframe,
        task_name,
        task_config,
        "Validation",
    )

    models = build_models(task_config)

    selection_metric = task_config[
        "selection_metric"
    ]

    results = []
    training_times = {}
    validation_scores = {}

    for model_name, model in models.items():

        logger.info("=" * 65)

        logger.info(
            "Training %s model: %s",
            task_name,
            model_name,
        )

        start_time = time.perf_counter()

        model.fit(X_train, y_train)

        training_time = (
            time.perf_counter() - start_time
        )

        training_times[
            model_name
        ] = training_time

        training_metrics, _, _ = evaluate_model(
            model,
            model_name,
            task_name,
            "Training",
            X_train,
            y_train,
            task_config,
            training_time,
        )

        validation_metrics, _, _ = evaluate_model(
            model,
            model_name,
            task_name,
            "Validation",
            X_val,
            y_val,
            task_config,
            training_time,
        )

        results.extend([
            training_metrics,
            validation_metrics,
        ])

        validation_scores[model_name] = (
            validation_metrics[selection_metric]
        )

        model_slug = (
            model_name.lower().replace(" ", "_")
        )

        model_path = MODELS_DIR / (
            f"{task_name}_{model_slug}.joblib"
        )

        joblib.dump(model, model_path)

        logger.info(
            "Model saved: %s",
            model_path,
        )

    best_model_name = max(
        validation_scores,
        key=validation_scores.get,
    )

    best_model = models[
        best_model_name
    ]

    best_model_path = MODELS_DIR / (
        f"best_{task_name}_model.joblib"
    )

    joblib.dump(
        best_model,
        best_model_path,
    )

    logger.info(
        "Best %s model: %s | %s=%.6f",
        task_name,
        best_model_name,
        selection_metric,
        validation_scores[best_model_name],
    )

    return {
        "task_name": task_name,
        "task_config": task_config,
        "best_model_name": best_model_name,
        "best_model": best_model,
        "best_model_path": best_model_path,
        "training_time": training_times[
            best_model_name
        ],
        "validation_scores": validation_scores,
        "results": results,
        "training_observations": len(y_train),
        "validation_observations": len(y_val),
        "model_parameters": {
            name: model.get_params()
            for name, model in models.items()
        },
    }


# ============================================================
# Independent test evaluation
# ============================================================

def evaluate_independent_test(
    selection,
    test_dataframe,
):

    task_name = selection["task_name"]

    task_config = selection["task_config"]

    X_test, y_test, timestamps = (
        prepare_task_data(
            test_dataframe,
            task_name,
            task_config,
            "Testing",
        )
    )

    metrics, predictions, probabilities = (
        evaluate_model(
            selection["best_model"],
            selection["best_model_name"],
            task_name,
            "Testing",
            X_test,
            y_test,
            task_config,
            selection["training_time"],
        )
    )

    selection["results"].append(metrics)

    labels = task_config["labels"]

    class_names = task_config[
        "class_names"
    ]

    report = classification_report(
        y_test,
        predictions,
        labels=labels,
        target_names=class_names,
        output_dict=True,
        zero_division=0,
    )

    report_dataframe = (
        pd.DataFrame(report)
        .transpose()
        .rename_axis("Class")
        .reset_index()
    )

    # Accuracy is a global scalar rather than
    # a separate per-class precision/recall row.
    report_dataframe = report_dataframe.loc[
        report_dataframe["Class"] != "accuracy"
    ]

    report_path = REPORTS_DIR / (
        f"{task_name}_classification_report.csv"
    )

    report_dataframe.to_csv(
        report_path,
        index=False,
    )

    prediction_dataframe = pd.DataFrame({
        "date_time": timestamps,
        "actual_class": y_test.to_numpy(),
        "predicted_class": predictions,
    })

    for index, class_value in enumerate(
        selection["best_model"].classes_
    ):

        prediction_dataframe[
            f"probability_class_{class_value}"
        ] = probabilities[:, index]

    prediction_path = REPORTS_DIR / (
        f"{task_name}_test_predictions.csv"
    )

    prediction_dataframe.to_csv(
        prediction_path,
        index=False,
    )

    matrix = confusion_matrix(
        y_test,
        predictions,
        labels=labels,
    )

    validate(
        int(matrix.sum()) == len(y_test),
        f"{task_name}: confusion matrix totals",
    )

    selection.update({
        "test_metrics": metrics,
        "test_observations": len(y_test),
        "y_test": y_test.to_numpy(),
        "predictions": predictions,
        "probabilities": probabilities,
        "confusion_matrix": matrix,
    })

    logger.info(
        "Classification report saved: %s",
        report_path,
    )

    logger.info(
        "Test predictions saved: %s",
        prediction_path,
    )

    return selection


# ============================================================
# Visualisation configuration
# ============================================================

def configure_plot_style():

    plt.style.use("default")

    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 11,
        "axes.titlesize": 13,
        "axes.labelsize": 11,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
    })


def save_figure(figure, filename):

    file_path = FIGURES_DIR / filename

    figure.savefig(
        file_path,
        dpi=300,
        bbox_inches="tight",
        facecolor="white",
    )

    plt.close(figure)

    validate(
        file_path.exists()
        and file_path.stat().st_size > 0,
        f"Figure generated: {filename}",
    )

    return file_path


# ============================================================
# Figure 06: Validation model comparison
# ============================================================

def plot_model_comparison(metrics_dataframe):

    figure, axes = plt.subplots(
        1,
        2,
        figsize=(15, 6),
        layout="constrained",
    )

    figure.suptitle(
        "Classification: Validation Model Comparison",
        fontsize=17,
        fontweight="bold",
    )

    tasks = [
        (
            "congestion",
            "Congestion Classification",
            "F1_Macro",
            "Macro F1-score",
        ),
        (
            "accident_risk",
            "Accident-Risk Proxy Classification",
            "F1_Positive",
            "Elevated-risk F1-score",
        ),
    ]

    for axis, task_info in zip(axes, tasks):

        task, title, metric, ylabel = task_info

        subset = metrics_dataframe.loc[
            (
                metrics_dataframe["Task"]
                == task
            )
            & (
                metrics_dataframe["Dataset"]
                == "Validation"
            )
        ].sort_values(
            metric,
            ascending=False,
        )

        colours = [
            PRIMARY_COLOUR,
            SECONDARY_COLOUR,
            BASELINE_COLOUR,
        ]

        bars = axis.bar(
            subset["Model"],
            subset[metric],
            color=colours,
            width=0.65,
        )

        axis.bar_label(
            bars,
            fmt="%.4f",
            padding=5,
        )

        axis.set_title(
            title,
            fontweight="bold",
        )

        axis.set_ylabel(ylabel)

        axis.set_ylim(0, 1.10)

        axis.tick_params(
            axis="x",
            labelrotation=15,
        )

        axis.grid(
            axis="y",
            alpha=0.18,
            linestyle="--",
        )

        axis.set_axisbelow(True)

    return save_figure(
        figure,
        "06_classification_model_comparison.png",
    )


# ============================================================
# Figures 07 and 08: Confusion matrices
# ============================================================

def plot_confusion_matrix(selection):

    task_name = selection["task_name"]

    task_config = selection["task_config"]

    figure, axes = plt.subplots(
        1,
        2,
        figsize=(13, 6),
        layout="constrained",
    )

    figure.suptitle(
        f"{task_config['title']} Classification\n"
        f"{selection['best_model_name']} - "
        "Independent Test Dataset",
        fontsize=16,
        fontweight="bold",
    )

    matrix = selection["confusion_matrix"]

    row_totals = matrix.sum(
        axis=1,
        keepdims=True,
    )

    normalised_matrix = np.divide(
        matrix,
        row_totals,
        out=np.zeros_like(
            matrix,
            dtype=float,
        ),
        where=row_totals != 0,
    )

    display_labels = (
        task_config["class_names"]
    )

    if task_name == "accident_risk":

        display_labels = [
            "Lower Risk",
            "Elevated Risk",
        ]

    raw_display = ConfusionMatrixDisplay(
        confusion_matrix=matrix,
        display_labels=display_labels,
    )

    raw_display.plot(
        ax=axes[0],
        cmap="Blues",
        values_format=",d",
        colorbar=False,
    )

    axes[0].set_title(
        "Observation Counts",
        fontweight="bold",
    )

    normalised_display = (
        ConfusionMatrixDisplay(
            confusion_matrix=normalised_matrix,
            display_labels=display_labels,
        )
    )

    normalised_display.plot(
        ax=axes[1],
        cmap="Blues",
        values_format=".1%",
        colorbar=False,
        im_kw={
            "vmin": 0,
            "vmax": 1,
        },
    )

    axes[1].set_title(
        "Row-Normalised Percentages",
        fontweight="bold",
    )

    for axis in axes:

        axis.set_xlabel("Predicted Class")
        axis.set_ylabel("Actual Class")

        axis.tick_params(
            axis="x",
            labelrotation=20,
        )

    filename = (
        "07_congestion_confusion_matrix.png"
        if task_name == "congestion"
        else "08_accident_risk_confusion_matrix.png"
    )

    return save_figure(
        figure,
        filename,
    )


# ============================================================
# Figure 09: Binary ROC and precision-recall curves
# ============================================================

def plot_risk_curves(selection):

    y_test = selection["y_test"]

    positive_index = list(
        selection["best_model"].classes_
    ).index(1)

    probabilities = selection[
        "probabilities"
    ][:, positive_index]

    false_positive_rate, true_positive_rate, _ = (
        roc_curve(
            y_test,
            probabilities,
        )
    )

    precision, recall, _ = (
        precision_recall_curve(
            y_test,
            probabilities,
        )
    )

    roc_auc = roc_auc_score(
        y_test,
        probabilities,
    )

    average_precision = (
        average_precision_score(
            y_test,
            probabilities,
        )
    )

    prevalence = float(
        np.mean(y_test == 1)
    )

    figure, axes = plt.subplots(
        1,
        2,
        figsize=(13, 6),
        layout="constrained",
    )

    figure.suptitle(
        "Accident-Risk Proxy Classification\n"
        f"{selection['best_model_name']} - "
        "Independent Test Dataset",
        fontsize=16,
        fontweight="bold",
    )

    axes[0].plot(
        false_positive_rate,
        true_positive_rate,
        color=PRIMARY_COLOUR,
        linewidth=2.5,
        label=f"ROC-AUC = {roc_auc:.4f}",
    )

    axes[0].plot(
        [0, 1],
        [0, 1],
        color=BASELINE_COLOUR,
        linestyle="--",
        label="Random ranking",
    )

    axes[0].set_title(
        "Receiver Operating Characteristic",
        fontweight="bold",
    )

    axes[0].set_xlabel(
        "False Positive Rate"
    )

    axes[0].set_ylabel(
        "True Positive Rate"
    )

    axes[0].legend(
        loc="lower right"
    )

    axes[1].plot(
        recall,
        precision,
        color=PRIMARY_COLOUR,
        linewidth=2.5,
        label=(
            f"Average precision = "
            f"{average_precision:.4f}"
        ),
    )

    axes[1].axhline(
        prevalence,
        color=BASELINE_COLOUR,
        linestyle="--",
        label=(
            f"Class prevalence = "
            f"{prevalence:.4f}"
        ),
    )

    axes[1].set_title(
        "Precision-Recall Curve",
        fontweight="bold",
    )

    axes[1].set_xlabel("Recall")

    axes[1].set_ylabel("Precision")

    axes[1].legend(
        loc="lower left"
    )

    for axis in axes:

        axis.set_xlim(0, 1.02)
        axis.set_ylim(0, 1.02)

        axis.grid(
            alpha=0.18,
            linestyle="--",
        )

    return save_figure(
        figure,
        "09_accident_risk_roc_pr_curves.png",
    )


# ============================================================
# Metadata export
# ============================================================

def export_metadata(selections):

    metadata = {
        "random_state": RANDOM_STATE,
        "predictor_count": len(FEATURE_COLUMNS),
        "feature_columns": list(FEATURE_COLUMNS),
        "test_used_for_model_selection": False,
        "classification_threshold_selection": (
            "Default estimator decision rules"
        ),
        "accident_risk_definition": (
            "High or Severe congestion combined with "
            "adverse weather or low visibility."
        ),
        "accident_risk_limitation": (
            "Rule-derived proxy target only. "
            "No observed accident outcomes are available. "
            "Weather predictors overlap with the proxy "
            "definition. Results do not establish actual "
            "accident prediction performance."
        ),
        "tasks": {},
    }

    for task_name, selection in selections.items():

        task_config = selection[
            "task_config"
        ]

        metadata["tasks"][task_name] = {
            "target": task_config["target"],

            "class_labels": task_config["labels"],

            "class_names": task_config["class_names"],

            "class_weight": task_config["class_weight"],

            "selection_metric": task_config[
                "selection_metric"
            ],

            "best_model": selection[
                "best_model_name"
            ],

            "training_observations": selection[
                "training_observations"
            ],

            "validation_observations": selection[
                "validation_observations"
            ],

            "test_observations": selection[
                "test_observations"
            ],

            "validation_scores": selection[
                "validation_scores"
            ],

            "test_metrics": selection[
                "test_metrics"
            ],

            "confusion_matrix": selection[
                "confusion_matrix"
            ].tolist(),

            "model_parameters": selection[
                "model_parameters"
            ],

            "model_artifact": selection[
                "best_model_path"
            ].name,
        }

    metadata_path = (
        REPORTS_DIR
        / "classification_metadata.json"
    )

    with metadata_path.open(
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            metadata,
            file,
            indent=4,
            allow_nan=False,
        )

    logger.info(
        "Classification metadata saved: %s",
        metadata_path,
    )

    return metadata_path


# ============================================================
# Results summary
# ============================================================

def print_results(
    metrics_dataframe,
    selections,
):

    print("\n" + "=" * 75)
    print("CLASSIFICATION MODEL RESULTS")
    print("=" * 75)

    columns = [
        "Task",
        "Model",
        "Dataset",
        "Accuracy",
        "Balanced_Accuracy",
        "F1_Macro",
        "F1_Positive",
        "ROC_AUC",
        "Average_Precision",
    ]

    print(
    metrics_dataframe[columns]
    .round(4)
    .to_string(
        index=False,
        na_rep="-",
    )
)

    for task_name, selection in selections.items():

        task_config = selection[
            "task_config"
        ]

        metrics = selection["test_metrics"]

        print("\n" + "=" * 75)

        print(
            f"{task_config['title'].upper()} "
            "CLASSIFICATION SUMMARY"
        )

        print("=" * 75)

        print(
            "Best model             : "
            f"{selection['best_model_name']}"
        )

        print(
            "Selection metric       : "
            f"{task_config['selection_metric']}"
        )

        print(
            "Test observations      : "
            f"{selection['test_observations']:,}"
        )

        print(
            "Accuracy               : "
            f"{metrics['Accuracy']:.4f}"
        )

        print(
            "Balanced accuracy      : "
            f"{metrics['Balanced_Accuracy']:.4f}"
        )

        print(
            "Macro F1               : "
            f"{metrics['F1_Macro']:.4f}"
        )

        if task_name == "accident_risk":

            print(
                "Elevated-risk precision: "
                f"{metrics['Precision_Positive']:.4f}"
            )

            print(
                "Elevated-risk recall   : "
                f"{metrics['Recall_Positive']:.4f}"
            )

            print(
                "Elevated-risk F1       : "
                f"{metrics['F1_Positive']:.4f}"
            )

            print(
                "ROC-AUC                : "
                f"{metrics['ROC_AUC']:.4f}"
            )

            print(
                "Average precision      : "
                f"{metrics['Average_Precision']:.4f}"
            )

            print(
                "\nImportant: this is a rule-derived "
                "risk proxy, not actual accident "
                "prediction."
            )


# ============================================================
# Main classification pipeline
# ============================================================

def run_classification():

    logger.info("=" * 65)
    logger.info("TRAFFIC CLASSIFICATION STARTED")
    logger.info("=" * 65)

    for directory in [
        MODELS_DIR,
        FIGURES_DIR,
        REPORTS_DIR,
        LOG_DIR,
    ]:

        directory.mkdir(
            parents=True,
            exist_ok=True,
        )

    configure_plot_style()

    train_dataframe = load_dataset(
        TRAIN_DATA_FILE,
        "Training",
    )

    validation_dataframe = load_dataset(
        VALIDATION_DATA_FILE,
        "Validation",
    )

    validate(
        len(train_dataframe) == 28402,
        "Expected training observations",
    )

    validate(
        len(validation_dataframe) == 6086,
        "Expected validation observations",
    )

    validate(
        len(FEATURE_COLUMNS) == 31,
        "Expected predictor count",
    )

    validate(
        not {
            "traffic_volume",
            CONGESTION_TARGET,
            ACCIDENT_RISK_TARGET,
            "congestion_level",
            "congestion_level_encoded",
            "traffic_category",
        }.intersection(FEATURE_COLUMNS),
        "Target-derived variables excluded",
    )

    validate(
        train_dataframe["date_time"].max()
        < validation_dataframe["date_time"].min(),
        "Training precedes validation",
    )

    task_configurations = (
        get_task_configurations()
    )

    selections = {}

    # Both model selections are completed
    # before loading the independent test data.

    for task_name, task_config in (
        task_configurations.items()
    ):

        selections[task_name] = train_and_select(
            task_name,
            task_config,
            train_dataframe,
            validation_dataframe,
        )

    test_dataframe = load_dataset(
        TEST_DATA_FILE,
        "Testing",
    )

    validate(
        len(test_dataframe) == 6087,
        "Expected testing observations",
    )

    validate(
        validation_dataframe["date_time"].max()
        < test_dataframe["date_time"].min(),
        "Validation precedes testing",
    )

    all_results = []

    for task_name in selections:

        selections[task_name] = (
            evaluate_independent_test(
                selections[task_name],
                test_dataframe,
            )
        )

        all_results.extend(
            selections[task_name]["results"]
        )

    validate(
        selections["congestion"][
            "training_observations"
        ] == 28402,
        "Congestion training observation count",
    )

    validate(
        selections["accident_risk"][
            "training_observations"
        ] == 28382,
        "Risk training observations after excluding unknowns",
    )

    metrics_dataframe = pd.DataFrame(
        all_results
    )

    validate(
        len(metrics_dataframe) == 14,
        "Twelve training/validation and "
        "two independent test evaluations",
    )

    metrics_path = (
        REPORTS_DIR
        / "classification_metrics.csv"
    )

    metrics_dataframe.to_csv(
        metrics_path,
        index=False,
    )

    generated_figures = [
        plot_model_comparison(
            metrics_dataframe
        ),
        plot_confusion_matrix(
            selections["congestion"]
        ),
        plot_confusion_matrix(
            selections["accident_risk"]
        ),
        plot_risk_curves(
            selections["accident_risk"]
        ),
    ]

    validate(
        len(generated_figures) == 4,
        "Four classification visualisations generated",
    )

    export_metadata(selections)

    print_results(
        metrics_dataframe,
        selections,
    )

    logger.info(
        "Classification metrics saved: %s",
        metrics_path,
    )

    logger.info("=" * 65)

    logger.info(
        "TRAFFIC CLASSIFICATION COMPLETED SUCCESSFULLY"
    )

    logger.info("=" * 65)


# ============================================================
# Application entry point
# ============================================================

def main():

    parser = argparse.ArgumentParser(
        description=(
            "Smart City Traffic Classification"
        )
    )

    parser.add_argument(
        "--log-level",
        choices=[
            "DEBUG",
            "INFO",
            "WARNING",
            "ERROR",
        ],
        default="INFO",
    )

    args = parser.parse_args()

    try:

        configure_logging(
            CLASSIFICATION_LOG_FILE,
            args.log_level,
        )

        run_classification()

        return 0

    except Exception:

        logger.exception(
            "Traffic classification failed."
        )

        return 1


if __name__ == "__main__":

    raise SystemExit(main())
