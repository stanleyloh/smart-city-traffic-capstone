
"""
Smart City Traffic Intelligence Capstone
Part 3 - Machine Learning

Module: unsupervised_learning.py

Purpose:
    Historical traffic pattern discovery using K-Means
    clustering and Apriori association rule mining.

Clustering:
    - Training-only median imputation and scaling
    - Elbow and silhouette analysis
    - PCA visualisation
    - Traffic cluster profiling

Association rules:
    - Training-only frequent itemset discovery
    - Support, confidence and lift
    - Congestion-focused consequents
    - Independent chronological evaluation
"""

import argparse
import json
import logging
import time

import joblib
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from mlxtend.frequent_patterns import apriori

from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.impute import SimpleImputer
from sklearn.metrics import silhouette_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from threadpoolctl import threadpool_limits

from .config import (
    FEATURE_DATA_FILE,
    TRAIN_DATA_FILE,
    VALIDATION_DATA_FILE,
    TEST_DATA_FILE,
    MODELS_DIR,
    REPORTS_DIR,
    FIGURES_DIR,
    LOG_DIR,
    RANDOM_STATE,
    CONGESTION_TARGET,
    CONGESTION_LABELS,
)

from part2_python.logging_config import configure_logging


logger = logging.getLogger(__name__)

UNSUPERVISED_LOG_FILE = (
    LOG_DIR / "unsupervised_learning.log"
)

CLUSTER_FEATURES = [
    "traffic_volume",
    "hour_sin",
    "hour_cos",
    "is_weekend",
    "temp_celsius",
    "clouds_all",
]

CLUSTER_CANDIDATES = list(range(2, 9))

SILHOUETTE_SAMPLE_SIZE = 2500

MIN_SUPPORT = 0.02
MIN_CONFIDENCE = 0.60
MIN_LIFT = 1.20

MAX_ITEMSET_LENGTH = 3

PRIMARY_COLOUR = "#194F75"
SECONDARY_COLOUR = "#E87532"
BASELINE_COLOUR = "#95A4B7"

CLUSTER_COLOURS = [
    "#194F75",
    "#E87532",
    "#3A9D78",
    "#9474B3",
    "#D4A72C",
    "#5AA5B8",
    "#B96A78",
    "#778899",
]

WEATHER_FEATURES = [
    "weather_clear",
    "weather_clouds",
    "weather_rain",
    "weather_drizzle",
    "weather_mist",
    "weather_fog",
    "weather_haze",
    "weather_smoke",
    "weather_snow",
    "weather_thunderstorm",
    "weather_squall",
    "weather_missing",
]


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


def to_numeric_feature(series):

    return pd.to_numeric(
        series.replace({
            "True": 1,
            "False": 0,
            "true": 1,
            "false": 0,
        }),
        errors="raise",
    ).astype(float)


# ============================================================
# Dataset preparation
# ============================================================

def load_source_data():

    logger.info(
        "Loading Part 2 feature dataset: %s",
        FEATURE_DATA_FILE,
    )

    dataframe = pd.read_csv(
        FEATURE_DATA_FILE,
        keep_default_na=False,
        na_values=[""],
    )

    required_columns = [
        "date_time",
        "traffic_volume",
        "temp_celsius",
        "temp_imputed",
        "clouds_all",
        "is_holiday",
        *WEATHER_FEATURES,
    ]

    validate(
        set(required_columns).issubset(
            dataframe.columns
        ),
        "Required source columns present",
    )

    dataframe["date_time"] = pd.to_datetime(
        dataframe["date_time"],
        errors="raise",
    )

    dataframe = (
        dataframe.sort_values("date_time")
        .reset_index(drop=True)
    )

    validate(
        len(dataframe) == 40575,
        "Source dataset contains 40,575 observations",
    )

    validate(
        dataframe["date_time"].notna().all(),
        "Source timestamps are valid",
    )

    validate(
        dataframe["date_time"].is_unique,
        "Source timestamps are unique",
    )

    for column in [
        "traffic_volume",
        "temp_celsius",
        "temp_imputed",
        "clouds_all",
        "is_holiday",
        *WEATHER_FEATURES,
    ]:

        dataframe[column] = to_numeric_feature(
            dataframe[column]
        )

    # Remove the historical two-sided temperature
    # imputation before ML-specific preprocessing.

    imputed_mask = dataframe[
        "temp_imputed"
    ].eq(1)

    dataframe.loc[
        imputed_mask,
        "temp_celsius",
    ] = np.nan

    logger.info(
        "Reverted historic temperature imputation. "
        "Observations=%s",
        int(imputed_mask.sum()),
    )

    dataframe["hour"] = (
        dataframe["date_time"].dt.hour
    )

    dataframe["day_name"] = (
        dataframe["date_time"].dt.day_name()
    )

    dataframe["is_weekend"] = (
    dataframe["date_time"].dt.day_of_week >= 5
).astype(int)

    dataframe["hour_sin"] = np.sin(
        2 * np.pi * dataframe["hour"] / 24
    )

    dataframe["hour_cos"] = np.cos(
        2 * np.pi * dataframe["hour"] / 24
    )

    validate(
        dataframe["traffic_volume"].notna().all(),
        "Observed traffic volumes available",
    )

    validate(
        dataframe["traffic_volume"].ge(0).all(),
        "Observed traffic volumes are non-negative",
    )

    return dataframe


def load_chronological_split(
    source_dataframe,
    file_path,
    name,
    expected_rows,
):

    split = pd.read_csv(
        file_path,
        usecols=[
            "date_time",
            CONGESTION_TARGET,
        ],
    )

    split["date_time"] = pd.to_datetime(
        split["date_time"],
        errors="raise",
    )

    validate(
        len(split) == expected_rows,
        f"{name}: expected observation count",
    )

    validate(
        split["date_time"].is_unique,
        f"{name}: unique timestamps",
    )

    validate(
        split["date_time"].is_monotonic_increasing,
        f"{name}: chronological ordering",
    )

    dataframe = split.merge(
        source_dataframe,
        on="date_time",
        how="left",
        validate="one_to_one",
        indicator=True,
    )

    validate(
        dataframe["_merge"].eq("both").all(),
        f"{name}: exact source timestamp alignment",
    )

    dataframe = dataframe.drop(
        columns="_merge"
    )

    validate(
        dataframe[CONGESTION_TARGET]
        .isin([0, 1, 2, 3])
        .all(),
        f"{name}: valid congestion targets",
    )

    label_mapping = dict(
        enumerate(CONGESTION_LABELS)
    )

    dataframe["congestion_label"] = (
        dataframe[CONGESTION_TARGET]
        .map(label_mapping)
    )

    logger.info(
        "%s dataset prepared. Rows=%s",
        name,
        len(dataframe),
    )

    return dataframe


# ============================================================
# K-Means clustering
# ============================================================

def build_cluster_preprocessor():

    return Pipeline([
        (
            "imputer",
            SimpleImputer(
                strategy="median"
            ),
        ),
        (
            "scaler",
            StandardScaler(),
        ),
    ])


def calculate_silhouette(
    features,
    labels,
):

    unique_labels = np.unique(labels)

    if len(unique_labels) < 2:
        return None

    if len(unique_labels) >= len(labels):
        return None

    return float(
        silhouette_score(
            features,
            labels,
            sample_size=min(
                SILHOUETTE_SAMPLE_SIZE,
                len(features),
            ),
            random_state=RANDOM_STATE,
        )
    )


def select_cluster_model(train_dataframe):

    logger.info(
        "Starting K-Means model selection."
    )

    X_train = train_dataframe[
        CLUSTER_FEATURES
    ]

    preprocessor = (
        build_cluster_preprocessor()
    )

    scaled_train = (
        preprocessor.fit_transform(X_train)
    )

    validate(
        np.isfinite(scaled_train).all(),
        "Scaled training cluster features are finite",
    )

    candidate_models = {}
    evaluation_records = []

    with threadpool_limits(limits=4):

        for k in CLUSTER_CANDIDATES:

            start_time = time.perf_counter()

            model = KMeans(
                n_clusters=k,
                n_init=10,
                max_iter=300,
                random_state=RANDOM_STATE,
            )

            labels = model.fit_predict(
                scaled_train
            )

            fit_time = (
                time.perf_counter()
                - start_time
            )

            score = calculate_silhouette(
                scaled_train,
                labels,
            )

            validate(
                score is not None,
                f"K={k}: valid silhouette score",
            )

            candidate_models[k] = model

            evaluation_records.append({
                "K": k,
                "Training_Inertia": float(
                    model.inertia_
                ),
                "Training_Silhouette": score,
                "Training_Time_Seconds": fit_time,
                "Iterations": int(
                    model.n_iter_
                ),
            })

            logger.info(
                "K=%s | Inertia=%.4f | "
                "Silhouette=%.4f | Time=%.4fs",
                k,
                model.inertia_,
                score,
                fit_time,
            )

    evaluation_dataframe = pd.DataFrame(
        evaluation_records
    )

    best_index = evaluation_dataframe[
        "Training_Silhouette"
    ].idxmax()

    best_k = int(
        evaluation_dataframe.loc[
            best_index,
            "K",
        ]
    )

    best_model = candidate_models[
        best_k
    ]

    evaluation_dataframe["Selected"] = (
        evaluation_dataframe["K"]
        .eq(best_k)
    )

    model_pipeline = Pipeline([
        (
            "preprocessor",
            preprocessor,
        ),
        (
            "kmeans",
            best_model,
        ),
    ])

    model_path = (
        MODELS_DIR
        / "traffic_clustering_model.joblib"
    )

    joblib.dump(
        model_pipeline,
        model_path,
    )

    evaluation_dataframe.to_csv(
        REPORTS_DIR
        / "clustering_evaluation.csv",
        index=False,
    )

    logger.info(
        "Selected cluster count: K=%s",
        best_k,
    )

    return (
        model_pipeline,
        evaluation_dataframe,
        scaled_train,
        best_k,
    )


# ============================================================
# Cluster assignments and profiling
# ============================================================

def assign_clusters(
    dataframe,
    model_pipeline,
    dataset_name,
):

    result = dataframe.copy()

    X = result[CLUSTER_FEATURES]

    with threadpool_limits(limits=4):

        scaled = model_pipeline[
            "preprocessor"
        ].transform(X)

        labels = model_pipeline[
            "kmeans"
        ].predict(scaled)

        score = calculate_silhouette(
            scaled,
            labels,
        )

    result["cluster"] = labels

    result["dataset"] = dataset_name

    validate(
        len(labels) == len(result),
        f"{dataset_name}: cluster assignment count",
    )

    logger.info(
        "%s | Cluster distribution=%s | "
        "Silhouette=%s",
        dataset_name,
        result["cluster"]
        .value_counts()
        .sort_index()
        .to_dict(),
        score,
    )

    return result, scaled, score


def circular_mean_hour(hours):

    radians = (
        2 * np.pi * hours / 24
    )

    mean_sin = np.sin(radians).mean()
    mean_cos = np.cos(radians).mean()

    resultant = np.hypot(
        mean_sin,
        mean_cos,
    )

    # A near-zero resultant indicates that
    # a circular mean is not informative.

    if resultant < 1e-8:
        return np.nan

    angle = np.arctan2(
        mean_sin,
        mean_cos,
    )

    return float(
        (angle % (2 * np.pi))
        * 24 / (2 * np.pi)
    )


def build_cluster_profiles(
    clustered_dataframe,
):

    records = []

    for (
        dataset_name,
        cluster_number,
    ), group in clustered_dataframe.groupby(
        ["dataset", "cluster"]
    ):

        dataset_total = int(
            clustered_dataframe["dataset"]
            .eq(dataset_name)
            .sum()
        )

        record = {
            "Dataset": dataset_name,
            "Cluster": int(cluster_number),
            "Observations": len(group),

            "Share_Percent": (
                len(group)
                / dataset_total
                * 100
            ),

            "Average_Traffic": float(
                group["traffic_volume"].mean()
            ),

            "Median_Traffic": float(
                group["traffic_volume"].median()
            ),

            "Minimum_Traffic": float(
                group["traffic_volume"].min()
            ),

            "Maximum_Traffic": float(
                group["traffic_volume"].max()
            ),

            "Circular_Mean_Hour": (
                circular_mean_hour(
                    group["hour"]
                )
            ),

            "Weekend_Share_Percent": float(
                group["is_weekend"].mean()
                * 100
            ),

            "Average_Temperature_C": float(
                group["temp_celsius"].mean()
            ),

            "Average_Cloud_Coverage": float(
                group["clouds_all"].mean()
            ),

            "Severe_Congestion_Share_Percent": (
                float(
                    group[CONGESTION_TARGET]
                    .eq(3)
                    .mean()
                    * 100
                )
            ),
        }

        records.append(record)

    profiles = pd.DataFrame(records)

    profiles.to_csv(
        REPORTS_DIR
        / "clustering_profiles.csv",
        index=False,
    )

    validate(
        int(profiles["Observations"].sum())
        == len(clustered_dataframe),
        "Cluster profiles reconcile to source observations",
    )

    return profiles


def export_cluster_assignments(
    clustered_dataframe,
):

    columns = [
        "date_time",
        "dataset",
        "cluster",
        "traffic_volume",
        "congestion_label",
        "hour",
        "day_name",
        "is_weekend",
        "temp_celsius",
        "clouds_all",
    ]

    clustered_dataframe[columns].to_csv(
        REPORTS_DIR
        / "clustering_assignments_predictions.csv",
        index=False,
    )


# ============================================================
# Association rule transactions
# ============================================================

def build_transactions(dataframe):

    transactions = {}

    hour = dataframe["hour"]

    time_bands = {
        "Overnight": hour.between(0, 5),
        "Morning Peak": hour.between(6, 9),
        "Midday": hour.between(10, 15),
        "Evening Peak": hour.between(16, 19),
        "Late Evening": hour.between(20, 23),
    }

    for name, mask in time_bands.items():

        transactions[
            f"Time: {name}"
        ] = mask

    transactions["Day: Weekday"] = (
        dataframe["is_weekend"].eq(0)
    )

    transactions["Day: Weekend"] = (
        dataframe["is_weekend"].eq(1)
    )

    transactions["Holiday: Yes"] = (
        dataframe["is_holiday"].eq(1)
    )

    transactions["Holiday: No"] = (
        dataframe["is_holiday"].eq(0)
    )

    for column in WEATHER_FEATURES:

        weather_name = (
            column.removeprefix("weather_")
            .replace("_", " ")
            .title()
        )

        transactions[
            f"Weather: {weather_name}"
        ] = dataframe[column].eq(1)

    for class_name in CONGESTION_LABELS:

        transactions[
            f"Congestion: {class_name}"
        ] = dataframe[
            "congestion_label"
        ].eq(class_name)

    transaction_dataframe = pd.DataFrame(
        transactions,
        index=dataframe.index,
    ).astype(bool)

    congestion_columns = [
        column
        for column in transaction_dataframe.columns
        if column.startswith("Congestion:")
    ]

    time_columns = [
        column
        for column in transaction_dataframe.columns
        if column.startswith("Time:")
    ]

    validate(
        transaction_dataframe[
            congestion_columns
        ].sum(axis=1).eq(1).all(),
        "Each transaction has one congestion category",
    )

    validate(
        transaction_dataframe[
            time_columns
        ].sum(axis=1).eq(1).all(),
        "Each transaction has one time band",
    )

    logger.info(
        "Transactions prepared. Rows=%s, Items=%s",
        len(transaction_dataframe),
        len(transaction_dataframe.columns),
    )

    return transaction_dataframe


# ============================================================
# Frequent itemset discovery
# ============================================================

def discover_frequent_itemsets(
    training_transactions,
):

    logger.info(
        "Starting Apriori frequent itemset discovery."
    )

    frequent_itemsets = apriori(
        training_transactions,
        min_support=MIN_SUPPORT,
        use_colnames=True,
        max_len=MAX_ITEMSET_LENGTH,
    )

    validate(
        not frequent_itemsets.empty,
        "Frequent itemsets discovered",
    )

    export_dataframe = (
        frequent_itemsets.copy()
    )

    export_dataframe["Itemset_Length"] = (
        export_dataframe["itemsets"]
        .map(len)
    )

    export_dataframe["itemsets"] = (
        export_dataframe["itemsets"]
        .map(
            lambda values:
            " AND ".join(sorted(values))
        )
    )

    export_dataframe = (
        export_dataframe.sort_values(
            "support",
            ascending=False,
        )
    )

    export_dataframe.to_csv(
        REPORTS_DIR
        / "association_frequent_itemsets.csv",
        index=False,
    )

    logger.info(
        "Frequent itemsets discovered: %s",
        len(frequent_itemsets),
    )

    return frequent_itemsets


# ============================================================
# Rule metrics
# ============================================================

def calculate_rule_metrics(
    transactions,
    antecedents,
    consequent,
):

    antecedent_mask = transactions[
        list(antecedents)
    ].all(axis=1)

    consequent_mask = transactions[
        consequent
    ]

    joint_mask = (
        antecedent_mask
        & consequent_mask
    )

    antecedent_count = int(
        antecedent_mask.sum()
    )

    consequent_count = int(
        consequent_mask.sum()
    )

    joint_count = int(
        joint_mask.sum()
    )

    total = len(transactions)

    support = joint_count / total

    consequent_support = (
        consequent_count / total
    )

    confidence = (
        joint_count / antecedent_count
        if antecedent_count > 0
        else np.nan
    )

    lift = (
        confidence / consequent_support
        if consequent_support > 0
        else np.nan
    )

    return {
        "Support": float(support),
        "Confidence": float(confidence),
        "Lift": float(lift),
        "Antecedent_Count": antecedent_count,
        "Joint_Count": joint_count,
    }


# ============================================================
# Association rule selection
# ============================================================

def discover_association_rules(
    frequent_itemsets,
    training_transactions,
):

    selected_rules = []

    for itemset in frequent_itemsets[
        "itemsets"
    ]:

        if len(itemset) < 2:
            continue

        congestion_items = [
            item
            for item in itemset
            if item.startswith("Congestion:")
        ]

        if len(congestion_items) != 1:
            continue

        consequent = congestion_items[0]

        antecedents = sorted(
            itemset - {consequent}
        )

        # Congestion must appear only as
        # the consequent, never the antecedent.

        if any(
            item.startswith("Congestion:")
            for item in antecedents
        ):
            continue

        metrics = calculate_rule_metrics(
            training_transactions,
            antecedents,
            consequent,
        )

        if (
            metrics["Support"] >= MIN_SUPPORT
            and metrics["Confidence"] >= MIN_CONFIDENCE
            and metrics["Lift"] >= MIN_LIFT
        ):

            record = {
                "Antecedents": " AND ".join(
                    antecedents
                ),

                "Consequent": consequent,

                "Antecedent_Items": antecedents,

                "Antecedent_Length": len(
                    antecedents
                ),
            }

            record.update({
                f"Training_{key}": value
                for key, value in metrics.items()
            })

            selected_rules.append(record)

    selected_rules.sort(
        key=lambda record: (
            -record["Training_Lift"],
            -record["Training_Support"],
            record["Antecedents"],
            record["Consequent"],
        )
    )

    validate(
        len(selected_rules) > 0,
        "Congestion-focused association rules discovered",
    )

    logger.info(
        "Association rules selected using "
        "training data: %s",
        len(selected_rules),
    )

    return selected_rules


def evaluate_association_rules(
    selected_rules,
    validation_transactions,
    test_transactions,
):

    records = []

    for selected_rule in selected_rules:

        record = selected_rule.copy()

        antecedents = record.pop(
            "Antecedent_Items"
        )

        consequent = record["Consequent"]

        for dataset_name, transactions in [
            (
                "Validation",
                validation_transactions,
            ),
            (
                "Testing",
                test_transactions,
            ),
        ]:

            metrics = calculate_rule_metrics(
                transactions,
                antecedents,
                consequent,
            )

            record.update({
                f"{dataset_name}_{key}": value
                for key, value in metrics.items()
            })

            record[
                f"{dataset_name}_Thresholds_Met"
            ] = bool(
                metrics["Support"] >= MIN_SUPPORT
                and metrics["Confidence"] >= MIN_CONFIDENCE
                and metrics["Lift"] >= MIN_LIFT
            )

        records.append(record)

    rules_dataframe = pd.DataFrame(
        records
    )

    rules_dataframe.insert(
        0,
        "Rule_ID",
        [
            f"R{index:03d}"
            for index in range(
                1,
                len(rules_dataframe) + 1,
            )
        ],
    )

    rules_dataframe.to_csv(
        REPORTS_DIR
        / "association_rules.csv",
        index=False,
    )

    validate(
        rules_dataframe["Training_Support"]
        .ge(MIN_SUPPORT).all(),
        "All rules meet training minimum support",
    )

    validate(
        rules_dataframe["Training_Confidence"]
        .ge(MIN_CONFIDENCE).all(),
        "All rules meet training minimum confidence",
    )

    validate(
        rules_dataframe["Training_Lift"]
        .ge(MIN_LIFT).all(),
        "All rules meet training minimum lift",
    )

    return rules_dataframe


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
# Figure 10: Elbow and silhouette analysis
# ============================================================

def plot_cluster_evaluation(
    evaluation_dataframe,
    best_k,
):

    figure, axes = plt.subplots(
        1,
        2,
        figsize=(13, 6),
        layout="constrained",
    )

    figure.suptitle(
        "K-Means Clustering: Cluster Count Evaluation",
        fontsize=16,
        fontweight="bold",
    )

    axes[0].plot(
        evaluation_dataframe["K"],
        evaluation_dataframe["Training_Inertia"],
        marker="o",
        color=PRIMARY_COLOUR,
        linewidth=2.5,
    )

    axes[0].set_title(
        "Elbow Method",
        fontweight="bold",
    )

    axes[0].set_ylabel(
        "Within-Cluster Sum of Squares"
    )

    axes[1].plot(
        evaluation_dataframe["K"],
        evaluation_dataframe["Training_Silhouette"],
        marker="o",
        color=PRIMARY_COLOUR,
        linewidth=2.5,
    )

    axes[1].set_title(
        "Training Silhouette Analysis",
        fontweight="bold",
    )

    axes[1].set_ylabel(
        "Silhouette Score"
    )

    for axis in axes:

        axis.axvline(
            best_k,
            color=SECONDARY_COLOUR,
            linestyle="--",
            label=f"Selected K = {best_k}",
        )

        axis.set_xlabel(
            "Number of Clusters (K)"
        )

        axis.set_xticks(
            CLUSTER_CANDIDATES
        )

        axis.grid(
            alpha=0.18,
            linestyle="--",
        )

        axis.legend()

    return save_figure(
        figure,
        "10_clustering_elbow_silhouette.png",
    )


# ============================================================
# Figure 11: PCA cluster projection
# ============================================================

def plot_pca_clusters(
    scaled_training,
    scaled_testing,
    test_labels,
):

    pca = PCA(
        n_components=2,
        random_state=RANDOM_STATE,
    )

    pca.fit(scaled_training)

    projection = pca.transform(
        scaled_testing
    )

    explained_variance = (
        pca.explained_variance_ratio_
        * 100
    )

    figure, axis = plt.subplots(
        figsize=(11, 7),
        layout="constrained",
    )

    for cluster in sorted(
        np.unique(test_labels)
    ):

        mask = (
            test_labels == cluster
        )

        axis.scatter(
            projection[mask, 0],
            projection[mask, 1],
            s=12,
            alpha=0.35,
            color=CLUSTER_COLOURS[
                int(cluster)
            ],
            label=f"Cluster {cluster}",
            edgecolors="none",
        )

    axis.set_title(
        "Discovered Traffic Clusters\n"
        "PCA Projection - Independent Test Dataset",
        fontsize=16,
        fontweight="bold",
    )

    axis.set_xlabel(
        "Principal Component 1 "
        f"({explained_variance[0]:.1f}%)"
    )

    axis.set_ylabel(
        "Principal Component 2 "
        f"({explained_variance[1]:.1f}%)"
    )

    axis.legend(
        markerscale=2,
    )

    axis.grid(
        alpha=0.18,
        linestyle="--",
    )

    return save_figure(
        figure,
        "11_clustering_pca_projection.png",
    )


# ============================================================
# Figure 12: Traffic cluster profiles
# ============================================================

def plot_cluster_profiles(profiles):

    train_profiles = profiles.loc[
        profiles["Dataset"].eq("Training")
    ].sort_values("Cluster")

    figure, axes = plt.subplots(
        1,
        3,
        figsize=(16, 6),
        layout="constrained",
    )

    figure.suptitle(
        "Historical Traffic Cluster Profiles\n"
        "Training Dataset",
        fontsize=16,
        fontweight="bold",
    )

    metrics = [
        (
            "Average_Traffic",
            "Average Traffic Volume",
            "Vehicles per Hour",
            "%.0f",
        ),
        (
            "Weekend_Share_Percent",
            "Weekend Representation",
            "Weekend Observations (%)",
            "%.1f",
        ),
        (
            "Average_Temperature_C",
            "Average Temperature",
            "Temperature (°C)",
            "%.1f",
        ),
    ]

    labels = [
        f"Cluster {value}"
        for value in train_profiles["Cluster"]
    ]

    colours = [
        CLUSTER_COLOURS[int(value)]
        for value in train_profiles["Cluster"]
    ]

    for axis, metric_info in zip(
        axes,
        metrics,
    ):

        column, title, ylabel, number_format = (
            metric_info
        )

        bars = axis.bar(
            labels,
            train_profiles[column],
            color=colours,
            width=0.65,
        )

        axis.bar_label(
            bars,
            fmt=number_format,
            padding=4,
        )

        axis.set_title(
            title,
            fontweight="bold",
        )

        axis.set_ylabel(ylabel)

        axis.margins(y=0.20)

        axis.tick_params(
            axis="x",
            labelrotation=25,
        )

        axis.grid(
            axis="y",
            alpha=0.18,
            linestyle="--",
        )

        axis.set_axisbelow(True)

    return save_figure(
        figure,
        "12_clustering_traffic_profiles.png",
    )


# ============================================================
# Figure 13: Leading association rules
# ============================================================

def plot_association_rule_metrics(
    rules_dataframe,
):

    top_rules = (
        rules_dataframe.head(10)
        .iloc[::-1]
    )

    labels = [
        f"{row.Rule_ID}: "
        f"{row.Antecedents} -> "
        f"{row.Consequent.removeprefix('Congestion: ')}"
        for row in top_rules.itertuples()
    ]

    figure, axis = plt.subplots(
        figsize=(15, 8),
        layout="constrained",
    )

    bars = axis.barh(
        labels,
        top_rules["Training_Lift"],
        color=PRIMARY_COLOUR,
        height=0.65,
    )

    axis.bar_label(
        bars,
        fmt="%.2f",
        padding=5,
    )

    axis.axvline(
        1.0,
        color=BASELINE_COLOUR,
        linestyle="--",
        label="Independence baseline",
    )

    axis.set_title(
        "Top Congestion Association Rules by Lift\n"
        "Training Dataset",
        fontsize=16,
        fontweight="bold",
    )

    axis.set_xlabel(
        "Lift"
    )

    axis.set_xlim(
        0,
        float(
            top_rules["Training_Lift"].max()
        ) * 1.20,
    )

    axis.grid(
        axis="x",
        alpha=0.18,
        linestyle="--",
    )

    axis.legend(
        loc="lower right"
    )

    return save_figure(
        figure,
        "13_association_rule_metrics.png",
    )


# ============================================================
# Figure 14: Support-confidence relationship
# ============================================================

def plot_support_confidence(
    rules_dataframe,
):

    figure, axes = plt.subplots(
        1,
        2,
        figsize=(14, 6),
        layout="constrained",
    )

    figure.suptitle(
        "Association Rule Performance\n"
        "Rules Selected on Training Data",
        fontsize=16,
        fontweight="bold",
    )

    max_lift = max(
        1.0,
        float(
            rules_dataframe["Training_Lift"].max()
        ),
        float(
            rules_dataframe["Testing_Lift"].max()
        ),
    )

    scatter = None

    for axis, dataset_name in zip(
        axes,
        ["Training", "Testing"],
    ):

        subset = rules_dataframe.dropna(
            subset=[
                f"{dataset_name}_Support",
                f"{dataset_name}_Confidence",
                f"{dataset_name}_Lift",
            ]
        )

        scatter = axis.scatter(
            subset[
                f"{dataset_name}_Support"
            ] * 100,

            subset[
                f"{dataset_name}_Confidence"
            ] * 100,

            c=subset[
                f"{dataset_name}_Lift"
            ],

            cmap="viridis",
            vmin=0,
            vmax=max_lift,
            s=65,
            alpha=0.80,
            edgecolors="white",
            linewidths=0.5,
        )

        axis.axvline(
    MIN_SUPPORT * 100,
    color=BASELINE_COLOUR,
    linestyle="--",
    linewidth=1,
)

        axis.axhline(
            MIN_CONFIDENCE * 100,
            color=BASELINE_COLOUR,
            linestyle="--",
            linewidth=1,
        )

        axis.set_title(
            dataset_name,
            fontweight="bold",
        )

        axis.set_xlabel(
            "Support (%)"
        )

        axis.set_ylabel(
            "Confidence (%)"
        )

        axis.set_ylim(
            0,
            105,
        )

        axis.set_xlim(
            left=0,
        )

        axis.grid(
            alpha=0.18,
            linestyle="--",
        )

    if scatter is not None:

        figure.colorbar(
            scatter,
            ax=axes,
            label="Lift",
            shrink=0.85,
        )

    return save_figure(
        figure,
        "14_association_rule_support_confidence.png",
    )


def colour_if_supported():

    return BASELINE_COLOUR


# ============================================================
# Metadata and summary
# ============================================================

def export_metadata(
    best_k,
    cluster_scores,
    profiles,
    frequent_itemsets,
    rules_dataframe,
):

    metadata = {
        "random_state": RANDOM_STATE,
        "clustering_algorithm": "K-Means",
        "cluster_features": CLUSTER_FEATURES,
        "candidate_clusters": CLUSTER_CANDIDATES,
        "selected_k": int(best_k),

        "cluster_selection_method": (
            "Highest sampled training silhouette score"
        ),

        "silhouette_sample_size": (
            SILHOUETTE_SAMPLE_SIZE
        ),

        "silhouette_scores": cluster_scores,

        "preprocessing": (
            "Training-only median imputation "
            "and standard scaling"
        ),

        "cluster_profile_records": len(
            profiles
        ),

        "association_algorithm": "Apriori",

        "association_rule_thresholds": {
            "minimum_support": MIN_SUPPORT,
            "minimum_confidence": MIN_CONFIDENCE,
            "minimum_lift": MIN_LIFT,
            "maximum_itemset_length": MAX_ITEMSET_LENGTH,
        },

        "frequent_itemsets": len(
            frequent_itemsets
        ),

        "selected_association_rules": len(
            rules_dataframe
        ),

        "validation_rules_retaining_thresholds": int(
            rules_dataframe[
                "Validation_Thresholds_Met"
            ].sum()
        ),

        "test_rules_retaining_thresholds": int(
            rules_dataframe[
                "Testing_Thresholds_Met"
            ].sum()
        ),

        "training_only_selection": True,

        "limitations": [
            "Clusters describe historical traffic profiles.",
            "Observed traffic volume is a clustering input.",
            "Cluster labels are arbitrary identifiers.",
            "PCA is a two-dimensional projection only.",
            "Association rules indicate co-occurrence, "
            "not causal relationships.",
            "Weather conditions may overlap.",
            "Congestion thresholds come from training data.",
            "Findings apply to the observed traffic corridor.",
        ],
    }

    metadata_path = (
        REPORTS_DIR
        / "unsupervised_metadata.json"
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
        "Unsupervised metadata saved: %s",
        metadata_path,
    )

    return metadata


def print_results(
    evaluation_dataframe,
    profiles,
    rules_dataframe,
    metadata,
):

    print("\n" + "=" * 75)
    print("K-MEANS CLUSTER EVALUATION")
    print("=" * 75)

    print(
        evaluation_dataframe
        .round(4)
        .to_string(index=False)
    )

    print("\n" + "=" * 75)
    print("TRAINING CLUSTER PROFILES")
    print("=" * 75)

    columns = [
        "Cluster",
        "Observations",
        "Share_Percent",
        "Average_Traffic",
        "Weekend_Share_Percent",
        "Average_Temperature_C",
        "Severe_Congestion_Share_Percent",
    ]

    print(
        profiles.loc[
            profiles["Dataset"].eq("Training"),
            columns,
        ]
        .round(2)
        .to_string(index=False)
    )

    print("\n" + "=" * 75)
    print("TOP 10 ASSOCIATION RULES")
    print("=" * 75)

    rule_columns = [
        "Rule_ID",
        "Antecedents",
        "Consequent",
        "Training_Support",
        "Training_Confidence",
        "Training_Lift",
        "Testing_Confidence",
        "Testing_Lift",
    ]

    print(
        rules_dataframe[rule_columns]
        .head(10)
        .round(4)
        .to_string(
            index=False,
            na_rep="-",
        )
    )

    print("\n" + "=" * 75)
    print("UNSUPERVISED LEARNING SUMMARY")
    print("=" * 75)

    print(
        f"Selected K             : "
        f"{metadata['selected_k']}"
    )

    for name, value in (
        metadata["silhouette_scores"].items()
    ):

        formatted_value = (
            f"{value:.4f}"
            if value is not None
            else "Unavailable"
        )

        print(
            f"{name + ' silhouette':23}: "
            f"{formatted_value}"
        )

    print(
        f"Frequent itemsets      : "
        f"{metadata['frequent_itemsets']:,}"
    )

    print(
        f"Selected rules         : "
        f"{metadata['selected_association_rules']:,}"
    )

    print(
        f"Validation rules stable: "
        f"{metadata['validation_rules_retaining_thresholds']:,}"
    )

    print(
        f"Test rules stable      : "
        f"{metadata['test_rules_retaining_thresholds']:,}"
    )

    print(
        "\nAssociation rules indicate statistical "
        "co-occurrence, not causation."
    )


# ============================================================
# Main unsupervised learning pipeline
# ============================================================

def run_unsupervised_learning():

    logger.info("=" * 65)
    logger.info("UNSUPERVISED LEARNING STARTED")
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

    configure_plot_style()

    source_dataframe = load_source_data()

    train_dataframe = (
        load_chronological_split(
            source_dataframe,
            TRAIN_DATA_FILE,
            "Training",
            28402,
        )
    )

    validation_dataframe = (
        load_chronological_split(
            source_dataframe,
            VALIDATION_DATA_FILE,
            "Validation",
            6086,
        )
    )

    validate(
        train_dataframe["date_time"].max()
        < validation_dataframe["date_time"].min(),
        "Training precedes validation",
    )

    # Select the clustering model using
    # training observations only.

    (
        model_pipeline,
        evaluation_dataframe,
        scaled_training,
        best_k,
    ) = select_cluster_model(
        train_dataframe
    )

    # Discover association rules before test evaluation.

    training_transactions = (
        build_transactions(
            train_dataframe
        )
    )

    frequent_itemsets = (
        discover_frequent_itemsets(
            training_transactions
        )
    )

    selected_rules = (
        discover_association_rules(
            frequent_itemsets,
            training_transactions,
        )
    )

    test_dataframe = (
        load_chronological_split(
            source_dataframe,
            TEST_DATA_FILE,
            "Testing",
            6087,
        )
    )

    validate(
        validation_dataframe["date_time"].max()
        < test_dataframe["date_time"].min(),
        "Validation precedes testing",
    )

    clustered_datasets = []
    cluster_scores = {}

    scaled_testing = None
    test_labels = None

    for dataset_name, dataframe in [
        (
            "Training",
            train_dataframe,
        ),
        (
            "Validation",
            validation_dataframe,
        ),
        (
            "Testing",
            test_dataframe,
        ),
    ]:

        clustered, scaled, score = (
            assign_clusters(
                dataframe,
                model_pipeline,
                dataset_name,
            )
        )

        clustered_datasets.append(
            clustered
        )

        cluster_scores[
            dataset_name
        ] = score

        if dataset_name == "Testing":

            scaled_testing = scaled

            test_labels = clustered[
                "cluster"
            ].to_numpy()

    clustered_dataframe = pd.concat(
        clustered_datasets,
        ignore_index=True,
    )

    validate(
        len(clustered_dataframe) == 40575,
        "All observed hours assigned to clusters",
    )

    validate(
        clustered_dataframe["date_time"].is_unique,
        "Cluster assignments contain no duplicate hours",
    )

    profiles = build_cluster_profiles(
        clustered_dataframe
    )

    export_cluster_assignments(
        clustered_dataframe
    )

    validation_transactions = (
        build_transactions(
            validation_dataframe
        )
    )

    test_transactions = (
        build_transactions(
            test_dataframe
        )
    )

    rules_dataframe = (
        evaluate_association_rules(
            selected_rules,
            validation_transactions,
            test_transactions,
        )
    )

    generated_figures = [
        plot_cluster_evaluation(
            evaluation_dataframe,
            best_k,
        ),

        plot_pca_clusters(
            scaled_training,
            scaled_testing,
            test_labels,
        ),

        plot_cluster_profiles(
            profiles
        ),

        plot_association_rule_metrics(
            rules_dataframe
        ),

        plot_support_confidence(
            rules_dataframe
        ),
    ]

    validate(
        len(generated_figures) == 5,
        "Five unsupervised visualisations generated",
    )

    metadata = export_metadata(
        best_k,
        cluster_scores,
        profiles,
        frequent_itemsets,
        rules_dataframe,
    )

    print_results(
        evaluation_dataframe,
        profiles,
        rules_dataframe,
        metadata,
    )

    logger.info("=" * 65)

    logger.info(
        "UNSUPERVISED LEARNING COMPLETED SUCCESSFULLY"
    )

    logger.info("=" * 65)


# ============================================================
# Application entry point
# ============================================================

def main():

    parser = argparse.ArgumentParser(
        description=(
            "Smart City Traffic Unsupervised Learning"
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
            UNSUPERVISED_LOG_FILE,
            args.log_level,
        )

        run_unsupervised_learning()

        return 0

    except Exception:

        logger.exception(
            "Unsupervised learning failed."
        )

        return 1


if __name__ == "__main__":

    raise SystemExit(main())
