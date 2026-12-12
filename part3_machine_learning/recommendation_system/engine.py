
"""
Smart City Traffic Intelligence
Part 3 - Shared Prediction and Recommendation Engine.

Reuses fitted preprocessing and trained ML models.
"""

import math
from datetime import date

import joblib
import numpy as np
import pandas as pd
import torch

from ..config import (
    FEATURE_COLUMNS,
    MODELS_DIR,
    PREPROCESSOR_FILE,
    CONGESTION_LABELS,
    ACCIDENT_RISK_LABELS,
)

from ..deep_learning import TrafficDNN

from part2_python.feature_engineering import (
    WEATHER_CONDITIONS,
    create_temporal_features,
    create_cyclical_features,
    create_weather_features,
    create_derived_weather_features,
)


# Upper quartile calculated from the training partition.
TRAINING_VOLUME_REFERENCE = 4943.0

RANKING_WEIGHTS = {
    "traffic": 0.60,
    "congestion": 0.25,
    "risk_proxy": 0.15,
}


class PredictionEngine:
    """Load fitted preprocessing and selected ML models."""

    def __init__(self):

        torch.set_num_threads(4)

        self.preprocessor = joblib.load(
            PREPROCESSOR_FILE
        )

        checkpoint = torch.load(
            MODELS_DIR / "best_dnn_model.pt",
            map_location="cpu",
            weights_only=True,
        )

        if list(checkpoint["feature_columns"]) != list(
            FEATURE_COLUMNS
        ):
            raise ValueError("DNN feature schema mismatch.")

        self.dnn = TrafficDNN(
            input_size=checkpoint["input_size"],
            hidden_layers=checkpoint["hidden_layers"],
            dropout_rate=checkpoint["dropout_rate"],
        )

        self.dnn.load_state_dict(
            checkpoint["model_state_dict"]
        )

        self.dnn.eval()

        self.target_mean = float(
            checkpoint["target_mean"]
        )

        self.target_std = float(
            checkpoint["target_std"]
        )

        self.congestion_model = joblib.load(
            MODELS_DIR / "best_congestion_model.joblib"
        )

        self.risk_model = joblib.load(
            MODELS_DIR / "best_accident_risk_model.joblib"
        )

        names = list(
            self.preprocessor.get_feature_names_out()
        )

        if names != list(FEATURE_COLUMNS):
            raise ValueError(
                "Preprocessor feature order mismatch."
            )

        for model in [
            self.congestion_model,
            self.risk_model,
        ]:

            if hasattr(model, "feature_names_in_"):

                if list(model.feature_names_in_) != list(
                    FEATURE_COLUMNS
                ):

                    raise ValueError(
                        "Classifier feature schema mismatch."
                    )

    def transform(self, raw):
        """Apply original feature engineering and preprocessing."""

        frame = create_temporal_features(raw)

        frame = create_cyclical_features(frame)

        frame = create_weather_features(frame)

        frame = create_derived_weather_features(frame)

        features = frame[
            FEATURE_COLUMNS
        ].astype(float)

        transformed = self.preprocessor.transform(
            features
        )

        transformed = pd.DataFrame(
            np.asarray(transformed, dtype=float),
            columns=FEATURE_COLUMNS,
            index=raw.index,
        )

        if not np.isfinite(
            transformed.to_numpy()
        ).all():

            raise ValueError(
                "Invalid transformed feature values."
            )

        return transformed

    def predict_preprocessed(self, features, timestamps):
        """Run inference on previously transformed features."""

        features = features[FEATURE_COLUMNS]

        matrix = features.to_numpy(
            dtype=np.float32,
            copy=True,
        )

        if not np.isfinite(matrix).all():
            raise ValueError("Invalid prediction inputs.")

        tensor = torch.tensor(
            matrix,
            dtype=torch.float32,
        )

        with torch.no_grad():

            volume = (
                self.dnn(tensor)
                .numpy()
                .reshape(-1)
                * self.target_std
                + self.target_mean
            )

        volume = np.maximum(volume, 0.0)

        congestion_prob = (
            self.congestion_model.predict_proba(features)
        )

        risk_prob = (
            self.risk_model.predict_proba(features)
        )

        congestion_index = congestion_prob.argmax(axis=1)

        risk_index = risk_prob.argmax(axis=1)

        congestion_classes = (
            self.congestion_model.classes_[
                congestion_index
            ]
        )

        risk_classes = (
            self.risk_model.classes_[risk_index]
        )

        severe_index = list(
            self.congestion_model.classes_
        ).index(3)

        elevated_index = list(
            self.risk_model.classes_
        ).index(1)

        return pd.DataFrame({
            "date_time": pd.to_datetime(
                list(timestamps)
            ),
            "predicted_traffic_volume": volume,
            "predicted_congestion": [
                CONGESTION_LABELS[int(value)]
                for value in congestion_classes
            ],
            "congestion_class_probability": (
                congestion_prob.max(axis=1)
            ),
            "severe_congestion_probability": (
                congestion_prob[:, severe_index]
            ),
            "predicted_risk_proxy": [
                ACCIDENT_RISK_LABELS[int(value)]
                for value in risk_classes
            ],
            "risk_proxy_class_probability": (
                risk_prob.max(axis=1)
            ),
            "elevated_risk_proxy_probability": (
                risk_prob[:, elevated_index]
            ),
        })

    def predict(self, raw):
        """Predict from raw user scenario inputs."""

        features = self.transform(raw)

        return self.predict_preprocessed(
            features,
            raw["date_time"],
        )


def build_scenario(
    travel_date,
    start_hour,
    end_hour,
    weather,
    temp_celsius,
    rain_1h=0.0,
    snow_1h=0.0,
    clouds_all=0.0,
    is_holiday=False,
):
    """Construct a hypothetical hourly travel scenario."""

    day = date.fromisoformat(str(travel_date))

    if not 0 <= start_hour <= end_hour <= 23:
        raise ValueError(
            "Hours must satisfy 0 <= start <= end <= 23."
        )

    values = [
        temp_celsius,
        rain_1h,
        snow_1h,
        clouds_all,
    ]

    if not all(
        math.isfinite(float(value))
        for value in values
    ):
        raise ValueError(
            "Weather inputs must be finite numbers."
        )

    if not -60 <= temp_celsius <= 60:
        raise ValueError(
            "Temperature must be between -60 and 60 Celsius."
        )

    if not 0 <= rain_1h <= 200:
        raise ValueError(
            "Rainfall must be between 0 and 200 mm."
        )

    if not 0 <= snow_1h <= 200:
        raise ValueError(
            "Snowfall must be between 0 and 200 mm."
        )

    if not 0 <= clouds_all <= 100:
        raise ValueError(
            "Cloud coverage must be between 0 and 100."
        )

    lookup = {
        condition.lower(): condition
        for condition in WEATHER_CONDITIONS
    }

    conditions = []

    for item in str(weather).split(","):

        key = item.strip().lower()

        if key not in lookup:
            raise ValueError(
                f"Unsupported weather condition: {item}. "
                f"Available conditions: "
                f"{', '.join(WEATHER_CONDITIONS)}"
            )

        if lookup[key] not in conditions:
            conditions.append(lookup[key])

    timestamps = pd.date_range(
        start=pd.Timestamp(day)
        + pd.Timedelta(hours=start_hour),
        periods=end_hour - start_hour + 1,
        freq="h",
    )

    return pd.DataFrame({
        "date_time": timestamps,
        "is_holiday": int(is_holiday),
        "temp_celsius": float(temp_celsius),
        "rain_1h": float(rain_1h),
        "snow_1h": float(snow_1h),
        "clouds_all": float(clouds_all),
        "weather_main": ", ".join(conditions),
    })


def rank_predictions(predictions):
    """Rank departure options using transparent weighted scoring."""

    result = predictions.copy()

    volume = result["predicted_traffic_volume"]

    # Bounded normalisation using a training-only reference.
    result["traffic_pressure"] = (
        volume / (volume + TRAINING_VOLUME_REFERENCE)
    )

    result["recommendation_score"] = 100 * (
        RANKING_WEIGHTS["traffic"]
        * result["traffic_pressure"]
        + RANKING_WEIGHTS["congestion"]
        * result["severe_congestion_probability"]
        + RANKING_WEIGHTS["risk_proxy"]
        * result["elevated_risk_proxy_probability"]
    )

    if not result[
        "recommendation_score"
    ].between(0, 100).all():

        raise ValueError(
            "Recommendation scores outside expected range."
        )

    result = result.sort_values(
        ["recommendation_score", "date_time"],
        ascending=True,
    ).reset_index(drop=True)

    result.insert(
        0,
        "rank",
        np.arange(1, len(result) + 1),
    )

    return result


def recommend_departures(engine, **scenario):
    """Predict and rank all requested hourly departure options."""

    raw = build_scenario(**scenario)

    predictions = engine.predict(raw)

    return rank_predictions(predictions)
