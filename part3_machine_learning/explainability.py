
"""
Milestone 7: Explainable AI.

Global SHAP feature attribution and local LIME explanations
for the Smart City Traffic Intelligence platform.
"""

import json
import logging

import joblib
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shap
import torch

from lime.lime_tabular import LimeTabularExplainer
from torch import nn

from .config import (
    FEATURE_COLUMNS,
    TRAIN_DATA_FILE,
    TEST_DATA_FILE,
    MODELS_DIR,
    REPORTS_DIR,
    FIGURES_DIR,
    RANDOM_STATE,
    REGRESSION_TARGET,
    CONGESTION_TARGET,
    ACCIDENT_RISK_TARGET,
    CONGESTION_LABELS,
    ACCIDENT_RISK_LABELS,
)

from .deep_learning import TrafficDNN


LOGGER = logging.getLogger(__name__)

SHAP_SAMPLE_SIZE = 128
SHAP_BACKGROUND_SIZE = 64
LIME_NUM_FEATURES = 10
LIME_NUM_SAMPLES = 3000

BLUE = "#175779"
ORANGE = "#F05B30"


class TrafficPredictionWrapper(nn.Module):
    """Return DNN predictions in original traffic-volume units."""

    def __init__(self, model, target_mean, target_std):
        super().__init__()
        self.model = model
        self.target_mean = float(target_mean)
        self.target_std = float(target_std)

    def forward(self, x):
        predictions = (
            self.model(x) * self.target_std
            + self.target_mean
        )

        return torch.clamp(
            predictions, min=0.0
        ).reshape(-1, 1)


def load_datasets():
    """Load chronological, preprocessed ML datasets."""

    train = pd.read_csv(TRAIN_DATA_FILE)
    test = pd.read_csv(TEST_DATA_FILE)

    train["date_time"] = pd.to_datetime(train["date_time"])
    test["date_time"] = pd.to_datetime(test["date_time"])

    train = train.sort_values("date_time").reset_index(drop=True)
    test = test.sort_values("date_time").reset_index(drop=True)

    if train["date_time"].max() >= test["date_time"].min():
        raise ValueError("Chronological dataset overlap detected.")

    for name, dataset in [
        ("Training", train),
        ("Testing", test),
    ]:
        values = dataset[FEATURE_COLUMNS].to_numpy(dtype=float)

        if not np.isfinite(values).all():
            raise ValueError(
                f"{name} features contain invalid values."
            )

        LOGGER.info(
            "%s dataset: %s observations",
            name,
            len(dataset),
        )

    return train, test


def load_models():
    """Load previously trained models without retraining."""

    checkpoint = torch.load(
        MODELS_DIR / "best_dnn_model.pt",
        map_location="cpu",
        weights_only=True,
    )

    if list(checkpoint["feature_columns"]) != list(FEATURE_COLUMNS):
        raise ValueError("DNN feature schema mismatch.")

    dnn = TrafficDNN(
        input_size=checkpoint["input_size"],
        hidden_layers=checkpoint["hidden_layers"],
        dropout_rate=checkpoint["dropout_rate"],
    )

    dnn.load_state_dict(checkpoint["model_state_dict"])
    dnn.eval()

    wrapped_dnn = TrafficPredictionWrapper(
        dnn,
        checkpoint["target_mean"],
        checkpoint["target_std"],
    )

    wrapped_dnn.eval()

    models = {
        "Deep Neural Network": wrapped_dnn,
        "Random Forest Regression": joblib.load(
            MODELS_DIR / "best_regression_model.joblib"
        ),
        "Congestion Classification": joblib.load(
            MODELS_DIR / "best_congestion_model.joblib"
        ),
        "Accident-Risk Proxy Classification": joblib.load(
            MODELS_DIR / "best_accident_risk_model.joblib"
        ),
    }

    for name, model in models.items():
        if hasattr(model, "feature_names_in_"):
            if list(model.feature_names_in_) != list(FEATURE_COLUMNS):
                raise ValueError(f"{name}: feature schema mismatch.")

        LOGGER.info("Model loaded: %s", name)

    return models


def predict_dnn(model, values):
    """Generate DNN predictions for NumPy inputs."""

    tensor = torch.tensor(
        np.asarray(values, dtype=np.float32),
        dtype=torch.float32,
    )

    with torch.no_grad():
        predictions = model(tensor)

    return predictions.numpy().reshape(-1)


def normalise_shap_values(values, class_index=None):
    """Handle SHAP output formats across supported versions."""

    if isinstance(values, list):
        values = values[
            0 if class_index is None else class_index
        ]

    values = np.asarray(values)

    if values.ndim == 3:
        values = values[
            :, :, 0 if class_index is None else class_index
        ]

    if values.ndim != 2:
        raise ValueError(
            f"Unexpected SHAP dimensions: {values.shape}"
        )

    if values.shape[1] != len(FEATURE_COLUMNS):
        raise ValueError("SHAP feature count mismatch.")

    if not np.isfinite(values).all():
        raise ValueError("Non-finite SHAP values detected.")

    return values


def summarise_shap(model_name, output_name, values):
    """Rank features using mean absolute SHAP attribution."""

    results = pd.DataFrame({
        "model": model_name,
        "explained_output": output_name,
        "feature": FEATURE_COLUMNS,
        "mean_absolute_shap": np.abs(values).mean(axis=0),
        "mean_signed_shap": values.mean(axis=0),
    })

    results = results.sort_values(
        "mean_absolute_shap",
        ascending=False,
    ).reset_index(drop=True)

    results["rank"] = np.arange(1, len(results) + 1)

    return results


def generate_shap_explanations(models, train, test):
    """Explain reproducibly selected independent test observations."""

    background = train[FEATURE_COLUMNS].sample(
        n=min(SHAP_BACKGROUND_SIZE, len(train)),
        random_state=RANDOM_STATE,
    )

    sample = test[FEATURE_COLUMNS].sample(
        n=min(SHAP_SAMPLE_SIZE, len(test)),
        random_state=RANDOM_STATE,
    )

    reports = []
    diagnostics = {}

    # DNN: gradient-based SHAP attribution.
    LOGGER.info("Generating DNN SHAP explanations.")

    background_tensor = torch.tensor(
        background.to_numpy(dtype=np.float32, copy=True)
    )

    sample_tensor = torch.tensor(
        sample.to_numpy(dtype=np.float32, copy=True)
    )

    dnn_explainer = shap.GradientExplainer(
        models["Deep Neural Network"],
        background_tensor,
    )

    dnn_values = normalise_shap_values(
        dnn_explainer.shap_values(
            sample_tensor,
            nsamples=256,
            rseed=RANDOM_STATE,
        )
    )

    reports.append(
        summarise_shap(
            "Deep Neural Network",
            "Traffic volume",
            dnn_values,
        )
    )

    # Tree-based explanations.
    tasks = [
        (
            "Random Forest Regression",
            "Traffic volume",
            None,
        ),
        (
            "Congestion Classification",
            "Severe congestion probability",
            3,
        ),
        (
            "Accident-Risk Proxy Classification",
            "Elevated proxy-risk probability",
            1,
        ),
    ]

    for model_name, output_name, target_class in tasks:

        LOGGER.info(
            "Generating Tree SHAP explanations: %s",
            model_name,
        )

        model = models[model_name]

        class_index = None

        if target_class is not None:
            class_index = list(model.classes_).index(target_class)

        explainer = shap.TreeExplainer(
            model,
            feature_perturbation="tree_path_dependent",
        )

        values = normalise_shap_values(
            explainer.shap_values(
                sample,
                check_additivity=False,
            ),
            class_index,
        )

        expected = np.asarray(
            explainer.expected_value
        ).reshape(-1)

        baseline = float(
            expected[
                0 if class_index is None else class_index
            ]
        )

        if class_index is None:
            predictions = model.predict(sample)
        else:
            predictions = model.predict_proba(sample)[
                :, class_index
            ]

        reconstructed = baseline + values.sum(axis=1)

        max_error = float(
            np.max(
                np.abs(predictions - reconstructed)
            )
        )

        diagnostics[model_name] = {
            "expected_value": baseline,
            "maximum_additivity_error": max_error,
        }

        if not np.allclose(
            predictions,
            reconstructed,
            atol=1e-4,
            rtol=1e-5,
        ):
            raise ValueError(
                f"SHAP additivity validation failed: {model_name}"
            )

        reports.append(
            summarise_shap(
                model_name,
                output_name,
                values,
            )
        )

    results = pd.concat(reports, ignore_index=True)

    results.to_csv(
        REPORTS_DIR / "shap_feature_importance.csv",
        index=False,
    )

    metadata = {
        "test_observations_explained": len(sample),
        "dnn_background_observations": len(background),
        "tree_shap_diagnostics": diagnostics,
    }

    return results, metadata


def plot_shap_importance(results):
    """Create global feature-attribution comparisons."""

    fig, axes = plt.subplots(
        2, 2,
        figsize=(16, 11),
        constrained_layout=True,
    )

    for ax, (model_name, subset) in zip(
        axes.flat,
        results.groupby("model", sort=False),
    ):
        top = subset.nsmallest(10, "rank").iloc[::-1]

        ax.barh(
            top["feature"],
            top["mean_absolute_shap"],
            color=BLUE,
        )

        ax.set_title(
            model_name,
            fontweight="bold",
        )

        unit = (
            "vehicles/hour"
            if subset["explained_output"].iloc[0]
            == "Traffic volume"
            else "probability units"
        )

        ax.set_xlabel(f"Mean absolute SHAP ({unit})")
        ax.grid(axis="x", alpha=0.2)

    fig.suptitle(
        "Global SHAP Feature Importance\n"
        "Independent Test Observations",
        fontsize=17,
        fontweight="bold",
    )

    fig.savefig(
        FIGURES_DIR / "19_shap_global_feature_importance.png",
        dpi=300,
        bbox_inches="tight",
    )

    plt.close(fig)


def plot_lime(explanation, title, prediction_text, filename):
    """Visualise signed local surrogate feature weights."""

    plot_data = explanation.iloc[::-1]

    colors = [
        BLUE if weight >= 0 else ORANGE
        for weight in plot_data["weight"]
    ]

    fig, ax = plt.subplots(
        figsize=(12, 7),
        constrained_layout=True,
    )

    ax.barh(
        plot_data["feature"],
        plot_data["weight"],
        color=colors,
    )

    ax.axvline(0, color="black", linewidth=0.8)

    ax.set_xlabel("Local surrogate feature weight")
    ax.set_title(prediction_text, fontsize=11)
    ax.grid(axis="x", alpha=0.2)

    fig.suptitle(
        title,
        fontsize=16,
        fontweight="bold",
    )

    fig.savefig(
        FIGURES_DIR / filename,
        dpi=300,
        bbox_inches="tight",
    )

    plt.close(fig)


def generate_lime_explanations(models, train, test):
    """Explain the same individual observation across models."""

    training_values = train[FEATURE_COLUMNS].to_numpy(
        dtype=float,
        copy=True,
    )

    observation = test.iloc[0]

    observation_values = observation[
        FEATURE_COLUMNS
    ].to_numpy(dtype=float)

    timestamp = str(observation["date_time"])

    reports = []
    diagnostics = {}

    tasks = [
        (
            "Deep Neural Network",
            "regression",
            REGRESSION_TARGET,
            None,
            "20_lime_dnn_prediction.png",
        ),
        (
            "Congestion Classification",
            "classification",
            CONGESTION_TARGET,
            CONGESTION_LABELS,
            "21_lime_congestion_prediction.png",
        ),
        (
            "Accident-Risk Proxy Classification",
            "classification",
            ACCIDENT_RISK_TARGET,
            ACCIDENT_RISK_LABELS,
            "22_lime_accident_risk_prediction.png",
        ),
    ]

    for name, mode, target, labels, filename in tasks:

        LOGGER.info("Generating LIME explanation: %s", name)

        model = models[name]

        explainer = LimeTabularExplainer(
            training_data=training_values,
            feature_names=list(FEATURE_COLUMNS),
            class_names=list(labels) if labels else None,
            mode=mode,
            discretize_continuous=False,
            random_state=RANDOM_STATE,
        )

        actual = observation[target]

        if mode == "regression":

            def prediction_function(values):
                return predict_dnn(model, values)

            predicted = float(
                prediction_function(
                    observation_values.reshape(1, -1)
                )[0]
            )

            explanation = explainer.explain_instance(
                observation_values,
                prediction_function,
                num_features=LIME_NUM_FEATURES,
                num_samples=LIME_NUM_SAMPLES,
            )

            weights = explanation.as_list()

            prediction_text = (
                f"Actual: {float(actual):,.0f} | "
                f"Predicted: {predicted:,.0f} vehicles/hour"
            )

            details = {
                "actual": float(actual),
                "predicted": predicted,
            }

        else:

            def prediction_function(values):
                frame = pd.DataFrame(
                    values,
                    columns=FEATURE_COLUMNS,
                )

                return model.predict_proba(frame)

            probabilities = prediction_function(
                observation_values.reshape(1, -1)
            )[0]

            class_index = int(np.argmax(probabilities))

            predicted_class = int(
                model.classes_[class_index]
            )

            predicted = labels[predicted_class]
            actual_label = labels[int(actual)]

            confidence = float(probabilities[class_index])

            explanation = explainer.explain_instance(
                observation_values,
                prediction_function,
                labels=(class_index,),
                num_features=LIME_NUM_FEATURES,
                num_samples=LIME_NUM_SAMPLES,
            )

            weights = explanation.as_list(
                label=class_index
            )

            prediction_text = (
                f"Actual: {actual_label} | "
                f"Predicted: {predicted} | "
                f"Model probability: {confidence:.1%}"
            )

            details = {
                "actual": actual_label,
                "predicted": predicted,
                "model_probability": confidence,
            }

        result = pd.DataFrame(
            weights,
            columns=["feature", "weight"],
        )

        result.insert(0, "model", name)
        result.insert(1, "date_time", timestamp)

        result["rank"] = np.arange(1, len(result) + 1)

        reports.append(result)

        score = float(explanation.score)

        details["local_surrogate_r_squared"] = (
            score if np.isfinite(score) else None
        )

        diagnostics[name] = details

        plot_lime(
            result,
            f"LIME Local Explanation\n{name}",
            prediction_text,
            filename,
        )

    results = pd.concat(reports, ignore_index=True)

    results.to_csv(
        REPORTS_DIR / "lime_local_explanations.csv",
        index=False,
    )

    return {
        "explained_timestamp": timestamp,
        "synthetic_samples_per_explanation": LIME_NUM_SAMPLES,
        "local_explanation_diagnostics": diagnostics,
    }


def main():
    """Execute the explainability pipeline."""

    logging.basicConfig(
        level=logging.INFO,
        format=(
            "%(asctime)s | %(levelname)-8s | "
            "%(name)s | %(message)s"
        ),
    )

    np.random.seed(RANDOM_STATE)
    torch.manual_seed(RANDOM_STATE)
    torch.set_num_threads(4)

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    LOGGER.info("=" * 65)
    LOGGER.info("EXPLAINABLE AI PIPELINE STARTED")
    LOGGER.info("=" * 65)

    train, test = load_datasets()
    models = load_models()

    shap_results, shap_metadata = generate_shap_explanations(
        models, train, test
    )

    plot_shap_importance(shap_results)

    lime_metadata = generate_lime_explanations(
        models, train, test
    )

    metadata = {
        "random_state": RANDOM_STATE,
        "training_observations": len(train),
        "test_observations": len(test),
        "feature_count": len(FEATURE_COLUMNS),
        "shap": shap_metadata,
        "lime": lime_metadata,
        "limitations": [
            "SHAP values describe model attribution, not causation.",
            "Gradient-based SHAP uses approximate attributions.",
            "Correlated features can share or redistribute importance.",
            "LIME perturbations may violate real-world feature relationships.",
            "LIME explains a local surrogate, not the complete model.",
            "Accident risk is a rule-derived proxy, not observed accident probability.",
        ],
        "validation_status": "PASS",
    }

    with open(
        REPORTS_DIR / "explainability_metadata.json",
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
    print("EXPLAINABLE AI SUMMARY")
    print("=" * 65)

    for name, subset in shap_results.groupby(
        "model",
        sort=False,
    ):
        print(f"\n{name}")

        print(
            subset[
                ["feature", "mean_absolute_shap"]
            ].head(5).to_string(index=False)
        )

    print("\nSHAP feature records:", len(shap_results))
    print("LIME observation:", lime_metadata["explained_timestamp"])
    print("Visualisations generated: 4")
    print("Validation Status: PASS")

    LOGGER.info("EXPLAINABLE AI PIPELINE COMPLETED")


if __name__ == "__main__":
    main()
