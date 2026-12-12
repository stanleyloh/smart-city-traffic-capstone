
"""
Smart City Traffic Intelligence Capstone
Part 3 - Machine Learning

Module: deep_learning.py

Purpose:
    Deep Neural Network regression using PyTorch.

Methodology:
    - Chronological dataset separation
    - Training-only feature preprocessing
    - Training-only target standardisation
    - Feedforward neural network
    - Dropout and weight decay
    - Validation-based early stopping
    - Independent test evaluation
    - Random Forest benchmark comparison
    - CPU-based reproducible training
"""

import argparse
import copy
import json
import logging
import random
import time

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import torch
from torch import nn
from torch.utils.data import (
    DataLoader,
    TensorDataset,
)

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
    REPORTS_DIR,
    FIGURES_DIR,
    LOG_DIR,
    FEATURE_COLUMNS,
    REGRESSION_TARGET,
    RANDOM_STATE,
)

from part2_python.logging_config import configure_logging


logger = logging.getLogger(__name__)

DEEP_LEARNING_LOG_FILE = (
    LOG_DIR / "deep_learning.log"
)

HIDDEN_LAYERS = [128, 64, 32]

DROPOUT_RATE = 0.10
LEARNING_RATE = 0.001
WEIGHT_DECAY = 0.0001
BATCH_SIZE = 256
MAX_EPOCHS = 100
PATIENCE = 12
CPU_THREADS = 4

DEVICE = torch.device("cpu")

PRIMARY_COLOUR = "#194F75"
SECONDARY_COLOUR = "#E87532"
BASELINE_COLOUR = "#95A4B7"


# ============================================================
# Reproducibility and validation
# ============================================================

def configure_reproducibility():

    random.seed(RANDOM_STATE)
    np.random.seed(RANDOM_STATE)
    torch.manual_seed(RANDOM_STATE)

    torch.set_num_threads(CPU_THREADS)

    torch.use_deterministic_algorithms(True)

    logger.info(
        "PyTorch version: %s",
        torch.__version__,
    )

    logger.info(
        "Execution device: %s",
        DEVICE,
    )

    logger.info(
        "CPU threads: %s",
        CPU_THREADS,
    )

    logger.info(
        "Random seed: %s",
        RANDOM_STATE,
    )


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

def load_dataset(
    file_path,
    dataset_name,
    expected_rows,
):

    logger.info(
        "Loading %s dataset: %s",
        dataset_name,
        file_path,
    )

    dataframe = pd.read_csv(file_path)

    required_columns = [
        "date_time",
        *FEATURE_COLUMNS,
        REGRESSION_TARGET,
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
        len(dataframe) == expected_rows,
        f"{dataset_name}: expected row count",
    )

    validate(
        dataframe["date_time"].notna().all(),
        f"{dataset_name}: valid timestamps",
    )

    validate(
        dataframe["date_time"].is_unique,
        f"{dataset_name}: unique timestamps",
    )

    validate(
        dataframe["date_time"]
        .is_monotonic_increasing,
        f"{dataset_name}: chronological ordering",
    )

    X = dataframe[
    FEATURE_COLUMNS
].to_numpy(
    dtype=np.float32,
    copy=True,
    )

    y = dataframe[
        REGRESSION_TARGET
    ].to_numpy(
        dtype=np.float64
    )

    validate(
        np.isfinite(X).all(),
        f"{dataset_name}: finite predictors",
    )

    validate(
        np.isfinite(y).all(),
        f"{dataset_name}: finite target values",
    )

    validate(
        (y >= 0).all(),
        f"{dataset_name}: non-negative traffic volumes",
    )

    logger.info(
        "%s dataset prepared. Rows=%s, Features=%s",
        dataset_name,
        len(dataframe),
        X.shape[1],
    )

    return dataframe, X, y


# ============================================================
# Deep Neural Network architecture
# ============================================================

class TrafficDNN(nn.Module):

    def __init__(
        self,
        input_size,
        hidden_layers=None,
        dropout_rate=DROPOUT_RATE,
    ):

        super().__init__()

        if hidden_layers is None:
            hidden_layers = HIDDEN_LAYERS

        layers = []

        previous_size = input_size

        for index, hidden_size in enumerate(
            hidden_layers
        ):

            layers.append(
                nn.Linear(
                    previous_size,
                    hidden_size,
                )
            )

            layers.append(
                nn.ReLU()
            )

            if index < len(hidden_layers) - 1:

                layers.append(
                    nn.Dropout(
                        dropout_rate
                    )
                )

            previous_size = hidden_size

        # Linear output for standardised
        # continuous regression targets.

        layers.append(
            nn.Linear(
                previous_size,
                1,
            )
        )

        self.network = nn.Sequential(
            *layers
        )

    def forward(self, X):

        return self.network(X).squeeze(-1)


# ============================================================
# Target standardisation
# ============================================================

def calculate_target_statistics(y_train):

    target_mean = float(
        y_train.mean()
    )

    target_std = float(
        y_train.std(ddof=0)
    )

    validate(
        target_std > 0,
        "Training target standard deviation is positive",
    )

    logger.info(
        "Training target mean: %.4f",
        target_mean,
    )

    logger.info(
        "Training target standard deviation: %.4f",
        target_std,
    )

    return target_mean, target_std


def standardise_target(
    target,
    target_mean,
    target_std,
):

    return (
        (
            target - target_mean
        ) / target_std
    ).astype(np.float32)


def restore_target(
    predictions,
    target_mean,
    target_std,
):

    restored_predictions = (
        predictions * target_std
        + target_mean
    )

    return np.maximum(
        restored_predictions,
        0,
    )


# ============================================================
# Prediction and regression metrics
# ============================================================

def predict_standardised(
    model,
    X,
):

    model.eval()

    predictions = []

    tensor = torch.from_numpy(
        np.asarray(
            X,
            dtype=np.float32,
        )
    )

    with torch.inference_mode():

        for start in range(
            0,
            len(tensor),
            4096,
        ):

            batch = tensor[
                start:start + 4096
            ].to(DEVICE)

            output = model(batch)

            predictions.append(
                output.cpu().numpy()
            )

    return np.concatenate(
        predictions
    ).astype(np.float64)


def evaluate_model(
    model,
    X,
    y,
    target_mean,
    target_std,
    dataset_name,
):

    inference_start = (
        time.perf_counter()
    )

    standardised_predictions = (
        predict_standardised(
            model,
            X,
        )
    )

    predictions = restore_target(
        standardised_predictions,
        target_mean,
        target_std,
    )

    inference_time = (
        time.perf_counter()
        - inference_start
    )

    validate(
        len(predictions) == len(y),
        f"{dataset_name}: prediction count",
    )

    validate(
        np.isfinite(predictions).all(),
        f"{dataset_name}: finite predictions",
    )

    validate(
        (predictions >= 0).all(),
        f"{dataset_name}: non-negative predictions",
    )

    mse = float(
        mean_squared_error(
            y,
            predictions,
        )
    )

    metrics = {
        "Model": "Deep Neural Network",
        "Dataset": dataset_name,
        "Observations": len(y),

        "MAE": float(
            mean_absolute_error(
                y,
                predictions,
            )
        ),

        "MSE": mse,

        "RMSE": float(
            np.sqrt(mse)
        ),

        "R2": float(
            r2_score(
                y,
                predictions,
            )
        ),

        "Inference_Time_Seconds": (
            float(inference_time)
        ),
    }

    logger.info(
        "%s | MAE=%.4f | "
        "RMSE=%.4f | R2=%.6f",
        dataset_name,
        metrics["MAE"],
        metrics["RMSE"],
        metrics["R2"],
    )

    return metrics, predictions


# ============================================================
# Neural network training
# ============================================================

def train_model(
    X_train,
    y_train,
    X_validation,
    y_validation,
    target_mean,
    target_std,
):

    model = TrafficDNN(
        input_size=len(FEATURE_COLUMNS)
    ).to(DEVICE)

    parameter_count = sum(
        parameter.numel()
        for parameter in model.parameters()
        if parameter.requires_grad
    )

    logger.info(
        "Trainable parameters: %s",
        parameter_count,
    )

    logger.info(
        "Model architecture:\n%s",
        model,
    )

    y_train_scaled = standardise_target(
        y_train,
        target_mean,
        target_std,
    )

    y_validation_scaled = standardise_target(
        y_validation,
        target_mean,
        target_std,
    )

    training_dataset = TensorDataset(
        torch.from_numpy(X_train),
        torch.from_numpy(y_train_scaled),
    )

    generator = torch.Generator()

    generator.manual_seed(
        RANDOM_STATE
    )

    training_loader = DataLoader(
        training_dataset,
        batch_size=BATCH_SIZE,
        shuffle=True,
        num_workers=0,
        generator=generator,
    )

    criterion = nn.MSELoss()

    optimiser = torch.optim.Adam(
        model.parameters(),
        lr=LEARNING_RATE,
        weight_decay=WEIGHT_DECAY,
    )

    best_validation_rmse = float("inf")
    best_epoch = 0
    best_state = None

    epochs_without_improvement = 0

    history = []

    training_start = time.perf_counter()

    for epoch in range(
        1,
        MAX_EPOCHS + 1,
    ):

        epoch_start = time.perf_counter()

        model.train()

        accumulated_loss = 0.0

        for X_batch, y_batch in training_loader:

            X_batch = X_batch.to(DEVICE)
            y_batch = y_batch.to(DEVICE)

            optimiser.zero_grad(
                set_to_none=True
            )

            output = model(X_batch)

            loss = criterion(
                output,
                y_batch,
            )

            if not torch.isfinite(loss).item():

                raise ValueError(
                    "Non-finite training loss detected."
                )

            loss.backward()

            optimiser.step()

            accumulated_loss += (
                loss.item()
                * len(X_batch)
            )

        optimisation_loss = (
            accumulated_loss
            / len(training_dataset)
        )

        # Evaluate both datasets with dropout
        # disabled for comparable learning curves.

        train_scaled_predictions = (
            predict_standardised(
                model,
                X_train,
            )
        )

        validation_scaled_predictions = (
            predict_standardised(
                model,
                X_validation,
            )
        )

        training_loss = float(
            np.mean(
                (
                    train_scaled_predictions
                    - y_train_scaled
                ) ** 2
            )
        )

        validation_loss = float(
            np.mean(
                (
                    validation_scaled_predictions
                    - y_validation_scaled
                ) ** 2
            )
        )

        train_predictions = restore_target(
            train_scaled_predictions,
            target_mean,
            target_std,
        )

        validation_predictions = restore_target(
            validation_scaled_predictions,
            target_mean,
            target_std,
        )

        training_rmse = float(
            np.sqrt(
                mean_squared_error(
                    y_train,
                    train_predictions,
                )
            )
        )

        validation_rmse = float(
            np.sqrt(
                mean_squared_error(
                    y_validation,
                    validation_predictions,
                )
            )
        )

        if not np.isfinite(
            validation_rmse
        ):

            raise ValueError(
                "Non-finite validation RMSE detected."
            )

        improved = (
            validation_rmse
            < best_validation_rmse
        )

        if improved:

            best_validation_rmse = (
                validation_rmse
            )

            best_epoch = epoch

            best_state = copy.deepcopy(
                model.state_dict()
            )

            epochs_without_improvement = 0

        else:

            epochs_without_improvement += 1

        epoch_time = (
            time.perf_counter()
            - epoch_start
        )

        history.append({
            "Epoch": epoch,
            "Optimisation_Loss": optimisation_loss,
            "Training_Loss": training_loss,
            "Validation_Loss": validation_loss,
            "Training_RMSE": training_rmse,
            "Validation_RMSE": validation_rmse,
            "Epoch_Time_Seconds": epoch_time,
            "Improved": improved,
        })

        logger.info(
            "Epoch %03d/%03d | "
            "Train loss=%.6f | "
            "Val loss=%.6f | "
            "Train RMSE=%.2f | "
            "Val RMSE=%.2f | "
            "Best=%s | Patience=%s/%s",
            epoch,
            MAX_EPOCHS,
            training_loss,
            validation_loss,
            training_rmse,
            validation_rmse,
            "YES" if improved else "NO",
            epochs_without_improvement,
            PATIENCE,
        )

        if epochs_without_improvement >= PATIENCE:

            logger.info(
                "Early stopping triggered "
                "at epoch %s.",
                epoch,
            )

            break

    training_time = (
        time.perf_counter()
        - training_start
    )

    validate(
        best_state is not None,
        "Best model checkpoint available",
    )

    # Restore the checkpoint that achieved
    # the lowest validation RMSE.

    model.load_state_dict(
        best_state
    )

    model.eval()

    history_dataframe = pd.DataFrame(
        history
    )

    history_dataframe.to_csv(
        REPORTS_DIR
        / "deep_learning_training_history.csv",
        index=False,
    )

    validate(
        np.isclose(
            history_dataframe[
                "Validation_RMSE"
            ].min(),
            best_validation_rmse,
        ),
        "Best checkpoint matches minimum validation RMSE",
    )

    logger.info(
        "Best epoch: %s",
        best_epoch,
    )

    logger.info(
        "Best validation RMSE: %.4f",
        best_validation_rmse,
    )

    logger.info(
        "Total training time: %.2fs",
        training_time,
    )

    return (
        model,
        history_dataframe,
        best_epoch,
        best_validation_rmse,
        training_time,
        parameter_count,
    )


# ============================================================
# Model persistence
# ============================================================

def save_model(
    model,
    target_mean,
    target_std,
    best_epoch,
):

    checkpoint = {
        "model_state_dict": model.state_dict(),
        "input_size": len(FEATURE_COLUMNS),
        "feature_columns": list(FEATURE_COLUMNS),
        "hidden_layers": HIDDEN_LAYERS,
        "dropout_rate": DROPOUT_RATE,
        "target_mean": target_mean,
        "target_std": target_std,
        "best_epoch": best_epoch,
    }

    model_path = (
        MODELS_DIR
        / "best_dnn_model.pt"
    )

    torch.save(
        checkpoint,
        model_path,
    )

    validate(
        model_path.exists()
        and model_path.stat().st_size > 0,
        "PyTorch model checkpoint saved",
    )

    # Verify that the checkpoint can
    # be loaded into the same architecture.

    restored_checkpoint = torch.load(
        model_path,
        map_location="cpu",
        weights_only=True,
    )

    restored_model = TrafficDNN(
        input_size=restored_checkpoint[
            "input_size"
        ],
        hidden_layers=restored_checkpoint[
            "hidden_layers"
        ],
        dropout_rate=restored_checkpoint[
            "dropout_rate"
        ],
    )

    restored_model.load_state_dict(
        restored_checkpoint[
            "model_state_dict"
        ]
    )

    restored_model.eval()

    validate(
        all(
            torch.equal(
                parameter,
                restored_model.state_dict()[name],
            )
            for name, parameter
            in model.state_dict().items()
        ),
        "Reloaded model parameters match saved checkpoint",
    )

    return model_path


# ============================================================
# Random Forest benchmark comparison
# ============================================================

def compare_with_random_forest(
    dnn_metrics,
):

    regression_metrics_path = (
        REPORTS_DIR
        / "regression_metrics.csv"
    )

    regression_metrics = pd.read_csv(
        regression_metrics_path
    )

    random_forest = regression_metrics.loc[
        regression_metrics["Model"]
        .eq("Random Forest")
    ].copy()

    random_forest = random_forest.loc[
        random_forest["Dataset"].isin([
            "Training",
            "Validation",
            "Testing",
        ])
    ]

    validate(
        len(random_forest) == 3,
        "Random Forest benchmark contains all three evaluations",
    )

    metric_columns = [
        "Model",
        "Dataset",
        "Observations",
        "MAE",
        "MSE",
        "RMSE",
        "R2",
        "Training_Time_Seconds",
        "Inference_Time_Seconds",
    ]

    comparison = pd.concat([
        random_forest[metric_columns],

        dnn_metrics[metric_columns],
    ], ignore_index=True)

    for dataset_name in [
        "Training",
        "Validation",
        "Testing",
    ]:

        counts = comparison.loc[
            comparison["Dataset"].eq(
                dataset_name
            ),
            "Observations",
        ]

        validate(
            len(counts) == 2
            and counts.nunique() == 1,
            f"{dataset_name}: benchmark observation counts match",
        )

    comparison.to_csv(
        REPORTS_DIR
        / "deep_learning_model_comparison.csv",
        index=False,
    )

    validation_comparison = comparison.loc[
        comparison["Dataset"]
        .eq("Validation")
    ]

    selected_index = (
        validation_comparison["RMSE"]
        .idxmin()
    )

    preferred_model = (
        validation_comparison.loc[
            selected_index,
            "Model",
        ]
    )

    logger.info(
        "Preferred regression model based on "
        "validation RMSE: %s",
        preferred_model,
    )

    return comparison, preferred_model


# ============================================================
# Visualisations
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
# Figure 15: Training and validation learning curves
# ============================================================

def plot_learning_curves(
    history,
    best_epoch,
):

    figure, axes = plt.subplots(
        1,
        2,
        figsize=(14, 6),
        layout="constrained",
    )

    figure.suptitle(
        "Deep Neural Network: Learning Curves",
        fontsize=16,
        fontweight="bold",
    )

    configurations = [
        (
            "Training_Loss",
            "Validation_Loss",
            "Standardised Target MSE",
            "Mean Squared Error",
        ),
        (
            "Training_RMSE",
            "Validation_RMSE",
            "Traffic Volume RMSE",
            "Vehicles per Hour",
        ),
    ]

    for axis, config in zip(
        axes,
        configurations,
    ):

        train_column, val_column, title, ylabel = config

        axis.plot(
            history["Epoch"],
            history[train_column],
            color=PRIMARY_COLOUR,
            linewidth=2,
            label="Training",
        )

        axis.plot(
            history["Epoch"],
            history[val_column],
            color=SECONDARY_COLOUR,
            linewidth=2,
            label="Validation",
        )

        axis.axvline(
            best_epoch,
            color="#3A9D78",
            linestyle="--",
            label=f"Best epoch = {best_epoch}",
        )

        axis.set_title(
            title,
            fontweight="bold",
        )

        axis.set_xlabel("Epoch")

        axis.set_ylabel(ylabel)

        axis.grid(
            alpha=0.18,
            linestyle="--",
        )

        axis.legend()

    return save_figure(
        figure,
        "15_dnn_training_validation_loss.png",
    )


# ============================================================
# Figure 16: Actual versus predicted traffic
# ============================================================

def plot_actual_vs_predicted(
    actual,
    predicted,
    metrics,
):

    figure, axis = plt.subplots(
        figsize=(9, 8),
        layout="constrained",
    )

    axis.scatter(
        actual,
        predicted,
        color=PRIMARY_COLOUR,
        s=12,
        alpha=0.20,
        edgecolors="none",
    )

    maximum = float(
        max(
            actual.max(),
            predicted.max(),
        )
    )

    axis.plot(
        [0, maximum],
        [0, maximum],
        color="crimson",
        linestyle="--",
        linewidth=1.5,
        label="Perfect Prediction",
    )

    axis.text(
        0.03,
        0.97,
        (
            f"MAE: {metrics['MAE']:,.2f}\n"
            f"RMSE: {metrics['RMSE']:,.2f}\n"
            f"R-squared: {metrics['R2']:.4f}"
        ),
        transform=axis.transAxes,
        verticalalignment="top",
        bbox={
            "facecolor": "white",
            "edgecolor": "#DDDDDD",
            "alpha": 0.90,
        },
    )

    axis.set_title(
        "Deep Neural Network: Actual vs Predicted Traffic\n"
        "Independent Test Dataset",
        fontsize=15,
        fontweight="bold",
    )

    axis.set_xlabel(
        "Actual Vehicles per Hour"
    )

    axis.set_ylabel(
        "Predicted Vehicles per Hour"
    )

    axis.set_aspect(
        "equal",
        adjustable="box",
    )

    axis.grid(
        alpha=0.18,
        linestyle="--",
    )

    axis.legend(
        loc="lower right"
    )

    return save_figure(
        figure,
        "16_dnn_actual_vs_predicted.png",
    )


# ============================================================
# Figure 17: Chronological traffic estimates
# ============================================================

def plot_chronological_predictions(
    prediction_dataframe,
):

    start_date = prediction_dataframe[
        "date_time"
    ].min()

    end_date = (
        start_date + pd.Timedelta(days=7)
    )

    subset = prediction_dataframe.loc[
        prediction_dataframe["date_time"]
        .lt(end_date)
    ].copy()

    # Reindex to actual hourly intervals so
    # missing observations produce line breaks.

    hourly_index = pd.date_range(
        start=start_date,
        periods=7 * 24,
        freq="h",
    )

    subset = (
        subset.set_index("date_time")
        .reindex(hourly_index)
    )

    figure, axis = plt.subplots(
        figsize=(16, 5),
        layout="constrained",
    )

    axis.plot(
        subset.index,
        subset["actual_traffic_volume"],
        color=PRIMARY_COLOUR,
        linewidth=2,
        label="Actual Traffic",
    )

    axis.plot(
        subset.index,
        subset["predicted_traffic_volume"],
        color=SECONDARY_COLOUR,
        linewidth=1.8,
        linestyle="--",
        label="Predicted Traffic",
    )

    axis.set_title(
        "Deep Neural Network: First Seven Test Days",
        fontsize=16,
        fontweight="bold",
    )

    axis.set_ylabel(
        "Vehicles per Hour"
    )

    axis.set_xlabel(
        "Date and Time"
    )

    axis.grid(
        alpha=0.18,
        linestyle="--",
    )

    axis.legend()

    figure.autofmt_xdate()

    return save_figure(
        figure,
        "17_dnn_chronological_predictions.png",
    )


# ============================================================
# Figure 18: Random Forest vs DNN comparison
# ============================================================

def plot_model_comparison(comparison):

    figure, axes = plt.subplots(
        1,
        2,
        figsize=(13, 6),
        layout="constrained",
    )

    figure.suptitle(
        "Traffic Regression: Random Forest vs Deep Neural Network",
        fontsize=16,
        fontweight="bold",
    )

    models = [
        "Random Forest",
        "Deep Neural Network",
    ]

    dataset_names = [
        "Training",
        "Validation",
        "Testing",
    ]

    positions = np.arange(
        len(dataset_names)
    )

    width = 0.35

    for axis, metric, title, ylabel in [
        (
            axes[0],
            "RMSE",
            "Root Mean Squared Error",
            "Vehicles per Hour",
        ),
        (
            axes[1],
            "R2",
            "R-squared",
            "R-squared Score",
        ),
    ]:

        for index, model_name in enumerate(
            models
        ):

            selected = (
                comparison.loc[
                    comparison["Model"].eq(
                        model_name
                    )
                ]
                .set_index("Dataset")
                .reindex(dataset_names)
            )

            bars = axis.bar(
                positions
                + (index - 0.5) * width,
                selected[metric],
                width,
                label=model_name,
                color=[
                    PRIMARY_COLOUR,
                    SECONDARY_COLOUR,
                ][index],
            )

            axis.bar_label(
                bars,
                fmt=(
                    "%.2f"
                    if metric == "RMSE"
                    else "%.3f"
                ),
                padding=4,
                fontsize=9,
            )

        axis.set_title(
            title,
            fontweight="bold",
        )

        axis.set_ylabel(
            ylabel
        )

        axis.set_xticks(
            positions,
            dataset_names,
        )

        if metric == "R2":

            minimum = min(
                0,
                float(
                    comparison["R2"].min()
                ) - 0.1,
            )

            axis.set_ylim(
                minimum,
                1.15,
            )

        else:

            axis.margins(y=0.20)

        axis.grid(
            axis="y",
            alpha=0.18,
            linestyle="--",
        )

        axis.set_axisbelow(True)

        axis.legend(
            fontsize=9
        )

    return save_figure(
        figure,
        "18_dnn_random_forest_comparison.png",
    )


# ============================================================
# Metadata export
# ============================================================

def export_metadata(
    best_epoch,
    best_validation_rmse,
    history,
    training_time,
    parameter_count,
    target_mean,
    target_std,
    test_metrics,
    preferred_model,
):

    metadata = {
        "framework": "PyTorch",
        "pytorch_version": str(
            torch.__version__
        ),
        "device": str(DEVICE),
        "random_state": RANDOM_STATE,
        "cpu_threads": CPU_THREADS,

        "architecture": {
            "input_size": len(FEATURE_COLUMNS),
            "hidden_layers": HIDDEN_LAYERS,
            "activation": "ReLU",
            "output_size": 1,
            "dropout_rate": DROPOUT_RATE,
            "trainable_parameters": parameter_count,
        },

        "training_configuration": {
            "optimiser": "Adam",
            "learning_rate": LEARNING_RATE,
            "weight_decay": WEIGHT_DECAY,
            "loss_function": "Mean Squared Error",
            "batch_size": BATCH_SIZE,
            "maximum_epochs": MAX_EPOCHS,
            "early_stopping_patience": PATIENCE,
        },

        "target_standardisation": {
            "training_mean": target_mean,
            "training_std": target_std,
            "fitted_on": "Training",
        },

        "feature_columns": list(FEATURE_COLUMNS),

        "epochs_completed": len(history),

        "best_epoch": best_epoch,

        "early_stopping_triggered": (
            len(history) < MAX_EPOCHS
        ),

        "best_validation_rmse": (
            best_validation_rmse
        ),

        "training_time_seconds": (
            training_time
        ),

        "test_metrics": test_metrics,

        "preferred_regression_model": (
            preferred_model
        ),

        "model_selection_metric": (
            "Validation RMSE"
        ),

        "test_used_for_model_selection": False,

        "model_artifact": (
            "best_dnn_model.pt"
        ),

        "non_negative_prediction_constraint": True,

        "limitations": [
            "Feedforward architecture does not model "
            "historical traffic sequences directly.",

            "Performance is based on historical "
            "chronologically separated observations.",

            "Operational predictions require weather "
            "inputs available at prediction time.",

            "Results apply to the observed traffic corridor.",

            "Training time is a computational cost proxy, "
            "not a direct energy consumption measurement.",
        ],
    }

    metadata_path = (
        REPORTS_DIR
        / "deep_learning_metadata.json"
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

    return metadata


# ============================================================
# Main deep learning pipeline
# ============================================================

def run_deep_learning():

    logger.info("=" * 65)
    logger.info("DEEP LEARNING STARTED")
    logger.info("=" * 65)

    for directory in [
        MODELS_DIR,
        REPORTS_DIR,
        FIGURES_DIR,
        LOG_DIR,
    ]:

        directory.mkdir(
            parents=True,
            exist_ok=True,
        )

    configure_reproducibility()
    configure_plot_style()

    validate(
        len(FEATURE_COLUMNS) == 31,
        "Expected predictor count",
    )

    validate(
        not {
            REGRESSION_TARGET,
            "traffic_category",
            "congestion_level",
            "congestion_level_encoded",
            "congestion_target",
            "accident_risk_target",
        }.intersection(FEATURE_COLUMNS),
        "Target-derived predictors excluded",
    )

    (
        train_dataframe,
        X_train,
        y_train,
    ) = load_dataset(
        TRAIN_DATA_FILE,
        "Training",
        28402,
    )

    (
        validation_dataframe,
        X_validation,
        y_validation,
    ) = load_dataset(
        VALIDATION_DATA_FILE,
        "Validation",
        6086,
    )

    validate(
        train_dataframe["date_time"].max()
        < validation_dataframe["date_time"].min(),
        "Training precedes validation",
    )

    target_mean, target_std = (
        calculate_target_statistics(
            y_train
        )
    )

    (
        model,
        history,
        best_epoch,
        best_validation_rmse,
        training_time,
        parameter_count,
    ) = train_model(
        X_train,
        y_train,
        X_validation,
        y_validation,
        target_mean,
        target_std,
    )

    model_path = save_model(
        model,
        target_mean,
        target_std,
        best_epoch,
    )

    training_metrics, _ = evaluate_model(
        model,
        X_train,
        y_train,
        target_mean,
        target_std,
        "Training",
    )

    validation_metrics, _ = evaluate_model(
        model,
        X_validation,
        y_validation,
        target_mean,
        target_std,
        "Validation",
    )

    validate(
        np.isclose(
            validation_metrics["RMSE"],
            best_validation_rmse,
            rtol=1e-6,
        ),
        "Restored checkpoint matches best validation RMSE",
    )

    # Independent test data is loaded only
    # after the neural network is finalised.

    (
        test_dataframe,
        X_test,
        y_test,
    ) = load_dataset(
        TEST_DATA_FILE,
        "Testing",
        6087,
    )

    validate(
        validation_dataframe["date_time"].max()
        < test_dataframe["date_time"].min(),
        "Validation precedes testing",
    )

    test_metrics, test_predictions = (
        evaluate_model(
            model,
            X_test,
            y_test,
            target_mean,
            target_std,
            "Testing",
        )
    )

    results = [
        training_metrics,
        validation_metrics,
        test_metrics,
    ]

    for metrics in results:

        metrics[
            "Training_Time_Seconds"
        ] = float(training_time)

    metrics_dataframe = pd.DataFrame(
        results
    )

    metrics_dataframe.to_csv(
        REPORTS_DIR
        / "deep_learning_metrics.csv",
        index=False,
    )

    prediction_dataframe = pd.DataFrame({
        "date_time": test_dataframe[
            "date_time"
        ],

        "actual_traffic_volume": y_test,

        "predicted_traffic_volume": (
            test_predictions
        ),

        "residual": (
            y_test - test_predictions
        ),

        "absolute_error": np.abs(
            y_test - test_predictions
        ),
    })

    prediction_dataframe.to_csv(
        REPORTS_DIR
        / "deep_learning_test_predictions.csv",
        index=False,
    )

    comparison, preferred_model = (
        compare_with_random_forest(
            metrics_dataframe
        )
    )

    figures = [
        plot_learning_curves(
            history,
            best_epoch,
        ),

        plot_actual_vs_predicted(
            y_test,
            test_predictions,
            test_metrics,
        ),

        plot_chronological_predictions(
            prediction_dataframe
        ),

        plot_model_comparison(
            comparison
        ),
    ]

    validate(
        len(figures) == 4,
        "Four deep learning visualisations generated",
    )

    metadata = export_metadata(
        best_epoch,
        best_validation_rmse,
        history,
        training_time,
        parameter_count,
        target_mean,
        target_std,
        test_metrics,
        preferred_model,
    )

    print("\n" + "=" * 75)
    print("DEEP LEARNING REGRESSION RESULTS")
    print("=" * 75)

    print(
        metrics_dataframe[
            [
                "Model",
                "Dataset",
                "Observations",
                "MAE",
                "MSE",
                "RMSE",
                "R2",
            ]
        ]
        .round(4)
        .to_string(index=False)
    )

    print("\n" + "=" * 75)
    print("RANDOM FOREST VS DEEP NEURAL NETWORK")
    print("=" * 75)

    print(
        comparison[
            [
                "Model",
                "Dataset",
                "MAE",
                "RMSE",
                "R2",
                "Training_Time_Seconds",
            ]
        ]
        .round(4)
        .to_string(index=False)
    )

    print("\n" + "=" * 75)
    print("DEEP LEARNING SUMMARY")
    print("=" * 75)

    print(
        f"Execution device       : {DEVICE}"
    )

    print(
        f"Trainable parameters   : {parameter_count:,}"
    )

    print(
        f"Epochs completed       : {len(history)}"
    )

    print(
        f"Best epoch             : {best_epoch}"
    )

    print(
        "Early stopping         : "
        f"{metadata['early_stopping_triggered']}"
    )

    print(
        "Training time          : "
        f"{training_time:.2f} seconds"
    )

    print(
        "Best validation RMSE   : "
        f"{best_validation_rmse:,.2f}"
    )

    print(
        f"Test MAE               : "
        f"{test_metrics['MAE']:,.2f}"
    )

    print(
        f"Test RMSE              : "
        f"{test_metrics['RMSE']:,.2f}"
    )

    print(
        f"Test R-squared         : "
        f"{test_metrics['R2']:.6f}"
    )

    print(
        f"Preferred regression model by "
        f"validation RMSE: {preferred_model}"
    )

    print(
        f"Generated figures      : {len(figures)}"
    )

    logger.info(
        "Saved model: %s",
        model_path,
    )

    logger.info("=" * 65)

    logger.info(
        "DEEP LEARNING COMPLETED SUCCESSFULLY"
    )

    logger.info("=" * 65)


# ============================================================
# Application entry point
# ============================================================

def main():

    parser = argparse.ArgumentParser(
        description=(
            "Smart City Traffic Deep Learning"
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
            DEEP_LEARNING_LOG_FILE,
            args.log_level,
        )

        run_deep_learning()

        return 0

    except Exception:

        logger.exception(
            "Deep learning pipeline failed."
        )

        return 1


if __name__ == "__main__":

    raise SystemExit(main())
