"""
Smart City Traffic Intelligence Capstone
Part 3 - Machine Learning and Artificial Intelligence.

Milestone 3:
Supervised learning - Traffic volume regression.

Models:
    1. Dummy Regressor
    2. Multiple Linear Regression
    3. Random Forest Regressor

Evaluation:
    MAE, MSE, RMSE, R2, training time,
    inference time and residual analysis.
"""

import argparse
import json
import logging
import time

import joblib
import numpy as np
import pandas as pd

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt

from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score,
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
    REGRESSION_TARGET,
    RANDOM_STATE,
    DEFAULT_LOG_LEVEL,
)

from part2_python.logging_config import configure_logging


logger = logging.getLogger(__name__)


REGRESSION_LOG_FILE = LOG_DIR / "regression.log"

REGRESSION_METRICS_FILE = (
    REPORTS_DIR / "regression_metrics.csv"
)

REGRESSION_METADATA_FILE = (
    REPORTS_DIR / "regression_metadata.json"
)

REGRESSION_PREDICTIONS_FILE = (
    REPORTS_DIR / "regression_test_predictions.csv"
)

BEST_REGRESSION_MODEL_FILE = (
    MODELS_DIR / "best_regression_model.joblib"
)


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
        MODELS_DIR,
        FIGURES_DIR,
        REPORTS_DIR,
        LOG_DIR,
    ):

        directory.mkdir(
            parents=True,
            exist_ok=True,
        )


# ============================================================
# Dataset loading
# ============================================================

def load_partition(file_path, name):

    logger.info(
        "Loading %s dataset: %s",
        name,
        file_path,
    )

    if not file_path.exists():

        raise FileNotFoundError(
            f"Dataset not found: {file_path}. "
            "Run data_preparation first."
        )

    dataframe = pd.read_csv(file_path)

    required_columns = set(
        FEATURE_COLUMNS
        + [REGRESSION_TARGET, "date_time"]
    )

    missing_columns = (
        required_columns - set(dataframe.columns)
    )

    validate(
        not missing_columns,
        f"{name}: required columns present",
    )

    dataframe["date_time"] = pd.to_datetime(
        dataframe["date_time"],
        errors="raise",
    )

    validate(
        dataframe["date_time"]
        .is_monotonic_increasing,
        f"{name}: chronological ordering",
    )

    validate(
        not dataframe["date_time"].duplicated().any(),
        f"{name}: unique timestamps",
    )

    features = dataframe[
        FEATURE_COLUMNS
    ].astype(float)

    target = dataframe[
        REGRESSION_TARGET
    ].astype(float)

    validate(
        np.isfinite(features.to_numpy()).all(),
        f"{name}: all predictors finite",
    )

    validate(
        np.isfinite(target.to_numpy()).all(),
        f"{name}: all targets finite",
    )

    validate(
        (target >= 0).all(),
        f"{name}: non-negative traffic targets",
    )

    logger.info(
        "%s dataset loaded. Rows=%s, Predictors=%s",
        name,
        len(dataframe),
        len(features.columns),
    )

    return dataframe, features, target


# ============================================================
# Regression model definitions
# ============================================================

def build_models():

    return {
        "Dummy Regressor": DummyRegressor(
            strategy="mean",
        ),

        "Linear Regression": LinearRegression(),

        "Random Forest": RandomForestRegressor(
            n_estimators=100,
            max_depth=16,
            min_samples_leaf=5,
            max_features=0.8,
            random_state=RANDOM_STATE,
            n_jobs=4,
        ),
    }


# ============================================================
# Regression evaluation
# ============================================================

def calculate_metrics(
    actual,
    predicted,
):

    mse = mean_squared_error(
        actual,
        predicted,
    )

    return {
        "MAE": float(
            mean_absolute_error(
                actual,
                predicted,
            )
        ),

        "MSE": float(mse),

        "RMSE": float(np.sqrt(mse)),

        "R2": float(
            r2_score(
                actual,
                predicted,
            )
        ),
    }


# ============================================================
# Prediction helper
# ============================================================

def make_predictions(model, features):

    start_time = time.perf_counter()

    raw_predictions = model.predict(features)

    inference_time = (
        time.perf_counter() - start_time
    )

    # Traffic volume cannot be negative.
    # Apply the same constraint to every model.

    predictions = np.maximum(
        raw_predictions,
        0,
    )

    return predictions, inference_time


# ============================================================
# Model training and validation
# ============================================================

def train_and_validate(
    models,
    x_train,
    y_train,
    x_validation,
    y_validation,
):

    records = []

    trained_models = {}

    for model_name, model in models.items():

        logger.info("=" * 65)

        logger.info(
            "Training regression model: %s",
            model_name,
        )

        start_time = time.perf_counter()

        model.fit(
            x_train,
            y_train,
        )

        training_time = (
            time.perf_counter() - start_time
        )

        train_predictions, train_inference = (
            make_predictions(
                model,
                x_train,
            )
        )

        validation_predictions, validation_inference = (
            make_predictions(
                model,
                x_validation,
            )
        )

        for split_name, actual, predicted, inference in (
            (
                "Training",
                y_train,
                train_predictions,
                train_inference,
            ),
            (
                "Validation",
                y_validation,
                validation_predictions,
                validation_inference,
            ),
        ):

            metrics = calculate_metrics(
                actual,
                predicted,
            )

            record = {
                "Model": model_name,
                "Dataset": split_name,
                "Observations": len(actual),
                **metrics,
                "Training_Time_Seconds": training_time,
                "Inference_Time_Seconds": inference,
            }

            records.append(record)

            logger.info(
                "%s | %s | MAE=%.4f | RMSE=%.4f | "
                "R2=%.6f | Training time=%.4fs",
                model_name,
                split_name,
                metrics["MAE"],
                metrics["RMSE"],
                metrics["R2"],
                training_time,
            )

        model_filename = (
            model_name.lower()
            .replace(" ", "_")
        )

        model_file = (
            MODELS_DIR
            / f"regression_{model_filename}.joblib"
        )

        joblib.dump(
            model,
            model_file,
        )

        logger.info(
            "Model saved: %s",
            model_file,
        )

        trained_models[model_name] = model

    return records, trained_models


# ============================================================
# Best model selection
# ============================================================

def select_best_model(records):

    metrics_dataframe = pd.DataFrame(records)

    validation_results = (
        metrics_dataframe.loc[
            metrics_dataframe["Dataset"]
            == "Validation"
        ]
        .sort_values("RMSE")
        .reset_index(drop=True)
    )

    best_row = validation_results.iloc[0]

    best_model_name = str(
        best_row["Model"]
    )

    logger.info(
        "Best regression model selected using "
        "validation RMSE: %s",
        best_model_name,
    )

    logger.info(
        "Best validation RMSE: %.4f",
        best_row["RMSE"],
    )

    return (
        best_model_name,
        validation_results,
    )


# ============================================================
# Independent test evaluation
# ============================================================

def evaluate_best_model(
    model_name,
    model,
    records,
    test_dataframe,
    x_test,
    y_test,
):

    predictions, inference_time = (
        make_predictions(
            model,
            x_test,
        )
    )

    metrics = calculate_metrics(
        y_test,
        predictions,
    )

    training_time = next(
        record["Training_Time_Seconds"]
        for record in records
        if record["Model"] == model_name
    )

    test_record = {
        "Model": model_name,
        "Dataset": "Testing",
        "Observations": len(y_test),
        **metrics,
        "Training_Time_Seconds": training_time,
        "Inference_Time_Seconds": inference_time,
    }

    records.append(test_record)

    results = pd.DataFrame({
        "date_time": test_dataframe["date_time"],
        "actual_traffic_volume": y_test,
        "predicted_traffic_volume": predictions,
    })

    results["residual"] = (
        results["actual_traffic_volume"]
        - results["predicted_traffic_volume"]
    )

    results["absolute_error"] = (
        results["residual"].abs()
    )

    validate(
        len(results) == len(y_test),
        "Test predictions match expected observations",
    )

    validate(
        np.isfinite(predictions).all(),
        "Test predictions are finite",
    )

    validate(
        (predictions >= 0).all(),
        "Test predictions are non-negative",
    )

    logger.info(
        "Independent test evaluation | MAE=%.4f | "
        "RMSE=%.4f | R2=%.6f",
        metrics["MAE"],
        metrics["RMSE"],
        metrics["R2"],
    )

    return results, test_record


# ============================================================
# Visualisation styling
# ============================================================

def configure_plot_style():

    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "figure.dpi": 120,
        "savefig.dpi": 300,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.alpha": 0.20,
        "axes.titleweight": "bold",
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
# Figure 1: Model performance comparison
# ============================================================

def plot_model_comparison(validation_results):

    figure, axes = plt.subplots(
        1,
        2,
        figsize=(13, 5),
    )

    colors = [
        "#1D4E75",
        "#3D88B8",
        "#94A3B8",
    ]

    models = validation_results["Model"]

    rmse = validation_results["RMSE"]

    r2 = validation_results["R2"]

    bars = axes[0].bar(
        models,
        rmse,
        color=colors,
    )

    axes[0].bar_label(
        bars,
        fmt="%.2f",
        padding=4,
    )

    axes[0].set_title(
        "Validation RMSE"
    )

    axes[0].set_ylabel(
        "Vehicles per Hour"
    )

    axes[0].set_ylim(
        0,
        max(rmse) * 1.15,
    )

    bars = axes[1].bar(
        models,
        r2,
        color=colors,
    )

    axes[1].bar_label(
        bars,
        fmt="%.3f",
        padding=3,
    )

    axes[1].set_title(
        "Validation R-squared"
    )

    axes[1].set_ylabel(
        "R-squared Score"
    )

    axes[1].axhline(
        0,
        color="black",
        linewidth=0.8,
    )

    axes[1].set_ylim(
        min(-0.05, min(r2) - 0.1),
        max(1.05, max(r2) + 0.1),
    )

    for axis in axes:

        axis.tick_params(
            axis="x",
            rotation=12,
        )

    figure.suptitle(
        "Traffic Volume Regression: "
        "Validation Model Comparison",
        fontsize=15,
        fontweight="bold",
    )

    figure.tight_layout()

    return save_figure(
        figure,
        "01_regression_model_comparison.png",
    )


# ============================================================
# Figure 2: Actual versus predicted traffic
# ============================================================

def plot_actual_vs_predicted(
    predictions,
    model_name,
    metrics,
):

    figure, axis = plt.subplots(
        figsize=(8, 7)
    )

    actual = predictions[
        "actual_traffic_volume"
    ]

    predicted = predictions[
        "predicted_traffic_volume"
    ]

    maximum = max(
        actual.max(),
        predicted.max(),
    )

    axis.scatter(
        actual,
        predicted,
        s=9,
        alpha=0.20,
        color="#1D4E75",
        edgecolors="none",
    )

    axis.plot(
        [0, maximum],
        [0, maximum],
        linestyle="--",
        color="#DC2626",
        linewidth=1.5,
        label="Perfect Prediction",
    )

    axis.set_title(
        f"Actual vs Predicted Traffic Volume\n"
        f"{model_name} - Independent Test Dataset"
    )

    axis.set_xlabel(
        "Actual Vehicles per Hour"
    )

    axis.set_ylabel(
        "Predicted Vehicles per Hour"
    )

    axis.text(
        0.04,
        0.96,
        f"MAE: {metrics['MAE']:,.2f}\n"
        f"RMSE: {metrics['RMSE']:,.2f}\n"
        f"R-squared: {metrics['R2']:.4f}",
        transform=axis.transAxes,
        verticalalignment="top",
        bbox={
            "facecolor": "white",
            "alpha": 0.9,
            "edgecolor": "#CCCCCC",
        },
    )

    axis.legend(
        loc="lower right"
    )

    figure.tight_layout()

    return save_figure(
        figure,
        "02_regression_actual_vs_predicted.png",
    )


# ============================================================
# Figure 3: Residual analysis
# ============================================================

def plot_residual_analysis(
    predictions,
    model_name,
):

    figure, axes = plt.subplots(
        1,
        2,
        figsize=(13, 5),
    )

    residuals = predictions["residual"]

    predicted = predictions[
        "predicted_traffic_volume"
    ]

    axes[0].hist(
        residuals,
        bins=45,
        color="#1D4E75",
        edgecolor="white",
        alpha=0.85,
    )

    axes[0].axvline(
        0,
        color="#DC2626",
        linestyle="--",
    )

    axes[0].set_title(
        "Residual Distribution"
    )

    axes[0].set_xlabel(
        "Actual Minus Predicted Traffic"
    )

    axes[0].set_ylabel(
        "Number of Observations"
    )

    axes[1].scatter(
        predicted,
        residuals,
        s=8,
        alpha=0.18,
        color="#1D4E75",
        edgecolors="none",
    )

    axes[1].axhline(
        0,
        color="#DC2626",
        linestyle="--",
    )

    axes[1].set_title(
        "Residuals vs Predicted Traffic"
    )

    axes[1].set_xlabel(
        "Predicted Vehicles per Hour"
    )

    axes[1].set_ylabel(
        "Residual"
    )

    figure.suptitle(
        f"Regression Residual Analysis - {model_name}",
        fontsize=15,
        fontweight="bold",
    )

    figure.tight_layout()

    return save_figure(
        figure,
        "03_regression_residual_analysis.png",
    )


# ============================================================
# Figure 4: Chronological traffic comparison
# ============================================================

def plot_chronological_predictions(
    predictions,
    model_name,
):

    # Select the first seven calendar days of the
    # independent test dataset for a readable comparison.

    start = predictions["date_time"].min()

    end = start + pd.Timedelta(days=7)

    selected = predictions.loc[
        predictions["date_time"] < end
    ].copy()

    figure, axis = plt.subplots(
        figsize=(15, 5),
    )

    axis.plot(
        selected["date_time"],
        selected["actual_traffic_volume"],
        color="#1D4E75",
        linewidth=1.7,
        label="Actual Traffic",
    )

    axis.plot(
        selected["date_time"],
        selected["predicted_traffic_volume"],
        color="#EA580C",
        linewidth=1.5,
        linestyle="--",
        label="Predicted Traffic",
    )

    axis.set_title(
        f"Traffic Prediction: First Seven Test Days\n"
        f"{model_name}"
    )

    axis.set_xlabel(
        "Date and Time"
    )

    axis.set_ylabel(
        "Vehicles per Hour"
    )

    axis.legend()

    figure.autofmt_xdate()

    figure.tight_layout()

    return save_figure(
        figure,
        "04_regression_chronological_predictions.png",
    )


# ============================================================
# Figure 5: Random Forest feature importance
# ============================================================

def plot_feature_importance(model):

    importance_dataframe = pd.DataFrame({
        "Feature": FEATURE_COLUMNS,
        "Importance": model.feature_importances_,
    })

    importance_dataframe = (
        importance_dataframe
        .sort_values(
            "Importance",
            ascending=False,
        )
    )

    importance_dataframe.to_csv(
        REPORTS_DIR
        / "regression_feature_importance.csv",
        index=False,
    )

    selected = (
        importance_dataframe
        .head(15)
        .sort_values("Importance")
    )

    figure, axis = plt.subplots(
        figsize=(10, 7),
    )

    axis.barh(
        selected["Feature"],
        selected["Importance"],
        color="#1D4E75",
    )

    axis.set_xlabel(
        "Mean Decrease in Impurity"
    )

    axis.set_title(
        "Random Forest Regression\n"
        "Top 15 Feature Importances"
    )

    figure.tight_layout()

    return save_figure(
        figure,
        "05_regression_feature_importance.png",
    )


# ============================================================
# Main regression workflow
# ============================================================

def run_regression():

    logger.info("=" * 65)
    logger.info("TRAFFIC REGRESSION STARTED")
    logger.info("=" * 65)

    prepare_directories()

    configure_plot_style()

    train_dataframe, x_train, y_train = (
        load_partition(
            TRAIN_DATA_FILE,
            "Training",
        )
    )

    validation_dataframe, x_validation, y_validation = (
        load_partition(
            VALIDATION_DATA_FILE,
            "Validation",
        )
    )

    # Load test data only after model selection.

    validate(
        len(x_train) == 28402,
        "Expected training observations",
    )

    validate(
        len(x_validation) == 6086,
        "Expected validation observations",
    )

    validate(
        len(FEATURE_COLUMNS) == 31,
        "Expected predictor count",
    )

    validate(
        REGRESSION_TARGET
        not in FEATURE_COLUMNS,
        "Regression target excluded from predictors",
    )

    validate(
        train_dataframe["date_time"].max()
        < validation_dataframe["date_time"].min(),
        "Training precedes validation",
    )

    models = build_models()

    records, trained_models = train_and_validate(
        models,
        x_train,
        y_train,
        x_validation,
        y_validation,
    )

    best_model_name, validation_results = (
        select_best_model(records)
    )

    best_model = trained_models[
        best_model_name
    ]

    joblib.dump(
        best_model,
        BEST_REGRESSION_MODEL_FILE,
    )

    test_dataframe, x_test, y_test = (
        load_partition(
            TEST_DATA_FILE,
            "Testing",
        )
    )

    validate(
        len(x_test) == 6087,
        "Expected independent test observations",
    )

    validate(
        validation_dataframe["date_time"].max()
        < test_dataframe["date_time"].min(),
        "Validation precedes testing",
    )

    predictions, test_metrics = evaluate_best_model(
        best_model_name,
        best_model,
        records,
        test_dataframe,
        x_test,
        y_test,
    )

    metrics_dataframe = pd.DataFrame(records)

    metrics_dataframe.to_csv(
        REGRESSION_METRICS_FILE,
        index=False,
    )

    predictions.to_csv(
        REGRESSION_PREDICTIONS_FILE,
        index=False,
        date_format="%Y-%m-%d %H:%M:%S",
    )

    # Compare against the validation baseline.

    baseline_rmse = float(
        validation_results.loc[
            validation_results["Model"]
            == "Dummy Regressor",
            "RMSE",
        ].iloc[0]
    )

    best_validation_rmse = float(
        validation_results.iloc[0]["RMSE"]
    )

    improvement = (
        (
            baseline_rmse
            - best_validation_rmse
        )
        / baseline_rmse
        * 100
    )

    metadata = {
        "random_state": RANDOM_STATE,
        "predictor_count": len(FEATURE_COLUMNS),
        "feature_columns": FEATURE_COLUMNS,
        "training_observations": len(x_train),
        "validation_observations": len(x_validation),
        "testing_observations": len(x_test),
        "model_selection_metric": "Validation RMSE",
        "best_model": best_model_name,
        "validation_baseline_rmse": baseline_rmse,
        "best_validation_rmse": best_validation_rmse,
        "baseline_improvement_percent": improvement,
        "test_metrics": test_metrics,
        "non_negative_prediction_constraint": True,
        "test_used_for_model_selection": False,
        "model_parameters": {
            name: model.get_params()
            for name, model in trained_models.items()
        },
    }

    with open(
        REGRESSION_METADATA_FILE,
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            metadata,
            file,
            indent=4,
        )

    # Generate analytical evidence.

    figure_paths = [
        plot_model_comparison(
            validation_results
        ),

        plot_actual_vs_predicted(
            predictions,
            best_model_name,
            test_metrics,
        ),

        plot_residual_analysis(
            predictions,
            best_model_name,
        ),

        plot_chronological_predictions(
            predictions,
            best_model_name,
        ),

        plot_feature_importance(
            trained_models["Random Forest"]
        ),
    ]

    validate(
        len(figure_paths) == 5,
        "Five regression visualisations generated",
    )

    validate(
        len(metrics_dataframe) == 7,
        "Six training/validation evaluations "
        "and one independent test evaluation",
    )

    print()
    print("=" * 75)
    print("TRAFFIC VOLUME REGRESSION RESULTS")
    print("=" * 75)

    display_columns = [
        "Model",
        "Dataset",
        "MAE",
        "MSE",
        "RMSE",
        "R2",
        "Training_Time_Seconds",
    ]

    print(
        metrics_dataframe[display_columns]
        .round(4)
        .to_string(index=False)
    )

    print()
    print("=" * 75)
    print("MODEL SELECTION SUMMARY")
    print("=" * 75)

    print(
        f"Best model             : {best_model_name}"
    )

    print(
        f"Baseline validation RMSE: "
        f"{baseline_rmse:,.2f}"
    )

    print(
        f"Best validation RMSE   : "
        f"{best_validation_rmse:,.2f}"
    )

    print(
        f"RMSE improvement       : "
        f"{improvement:.2f}%"
    )

    print()
    print("Independent test results")

    print(
        f"MAE                    : "
        f"{test_metrics['MAE']:,.2f}"
    )

    print(
        f"MSE                    : "
        f"{test_metrics['MSE']:,.2f}"
    )

    print(
        f"RMSE                   : "
        f"{test_metrics['RMSE']:,.2f}"
    )

    print(
        f"R-squared              : "
        f"{test_metrics['R2']:.6f}"
    )

    print(
        f"Test observations      : {len(x_test):,}"
    )

    print(
        f"Generated figures      : {len(figure_paths)}"
    )

    logger.info(
        "Regression metrics saved: %s",
        REGRESSION_METRICS_FILE,
    )

    logger.info(
        "Best regression model saved: %s",
        BEST_REGRESSION_MODEL_FILE,
    )

    logger.info(
        "Regression validation improvement: %.2f%%",
        improvement,
    )

    logger.info("=" * 65)
    logger.info("TRAFFIC REGRESSION COMPLETED SUCCESSFULLY")
    logger.info("=" * 65)


# ============================================================
# Application entry point
# ============================================================

def main():

    parser = argparse.ArgumentParser(
        description="Traffic Volume Regression"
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
            REGRESSION_LOG_FILE,
            args.log_level,
        )

        logging.getLogger(
            "matplotlib"
        ).setLevel(logging.WARNING)

        run_regression()

        return 0

    except Exception:

        logger.error(
            "Traffic regression failed.",
            exc_info=True,
        )

        return 1


if __name__ == "__main__":
    raise SystemExit(main())