import json
import shutil
from functools import partial
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier
from xgboost import XGBClassifier

from backend.src.inference.clustering import cluster_coordinates, cluster_name
from backend.src.inference.preprocessing import apply_scaling, build_feature_frame


ROOT = Path(__file__).resolve().parents[2]
RESEARCH_DIR = ROOT / "research"
DATA_DIR = RESEARCH_DIR / "data" / "processed"
MODELS_DIR = RESEARCH_DIR / "models"
RESULTS_DIR = RESEARCH_DIR / "results"
ARTIFACT_DIR = ROOT / "backend" / "artifacts"

SEED = 42
TARGET = "depression_label"
NUMERIC_FIELDS = [
    "age", "daily_social_media_hours", "sleep_hours", "screen_time_before_sleep",
    "academic_performance", "physical_activity", "stress_level", "anxiety_level",
]
CATEGORICAL_FIELDS = ["gender", "social_interaction_level", "platform_usage"]
SCALE_COLUMNS = NUMERIC_FIELDS + ["social_interaction_level", "sm_sleep_ratio", "screen_sleep_ratio"]
CLUSTER_FEATURES = [
    "daily_social_media_hours", "screen_time_before_sleep", "sleep_hours", "physical_activity",
]
CLUSTER_ID = "social_media_behavior"
CLUSTER_PATH = "clustering/kmeans.pkl"
K = 3


def save_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":")) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def prepare_config(train):
    platforms = ["Both", "Instagram", "Other", "TikTok"]
    fill_values = {column: float(train[column].median()) for column in NUMERIC_FIELDS}
    fill_values.update({column: train[column].mode().iat[0] for column in CATEGORICAL_FIELDS})
    config = {
        "numeric_fields": NUMERIC_FIELDS,
        "gender_codes": {"male": 0, "female": 1},
        "social_codes": {"low": 0, "medium": 1, "high": 2},
        "platforms": platforms,
        "fill_values": fill_values,
        "sleep_epsilon": 1e-6,
        "heavy_usage_threshold": float(train["daily_social_media_hours"].quantile(0.75)),
        "low_sleep_threshold": 6,
        "feature_columns": [
            *NUMERIC_FIELDS, "gender", "social_interaction_level",
            *(f"platform_{platform}" for platform in platforms),
            "sm_sleep_ratio", "screen_sleep_ratio", "heavy_sm_user", "low_sleep",
        ],
    }
    train_features = build_feature_frame(train, config)
    scaler = StandardScaler().fit(train_features[SCALE_COLUMNS])
    config["scaling"] = {
        column: {"mean": float(mean), "scale": float(scale)}
        for column, mean, scale in zip(SCALE_COLUMNS, scaler.mean_, scaler.scale_)
    }
    return config


def prepare_data(raw):
    if not raw[TARGET].isin([0, 1]).all():
        raise ValueError("Nhãn phân loại chỉ được nhận giá trị 0 hoặc 1.")
    train, held_out = train_test_split(
        raw, test_size=0.30, random_state=SEED, stratify=raw[TARGET],
    )
    validation, test = train_test_split(
        held_out, test_size=0.50, random_state=SEED, stratify=held_out[TARGET],
    )

    config = prepare_config(train)
    processed = apply_scaling(build_feature_frame(raw, config), config)
    processed[TARGET] = raw[TARGET]
    processed.index.name = "row_id"
    splits = {
        name: processed.loc[frame.index].rename_axis("row_id")
        for name, frame in (("train", train), ("validation", validation), ("test", test))
    }

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    save_json(DATA_DIR / "preprocessing.json", config)
    processed.to_csv(DATA_DIR / "preprocessed_data.csv", index=False)
    for name, frame in splits.items():
        frame.to_csv(DATA_DIR / f"{name}_data.csv")
    return config, splits


def train_classifiers(splits, feature_columns, sources):
    train, validation, test = (splits[name] for name in ("train", "validation", "test"))
    models_dir = MODELS_DIR / "ml"
    results_dir = RESULTS_DIR / "metrics"
    models_dir.mkdir(parents=True, exist_ok=True)
    results_dir.mkdir(parents=True, exist_ok=True)

    specifications = (
        (
            "decision_tree", "Cây quyết định",
            partial(DecisionTreeClassifier, criterion="entropy", random_state=SEED),
            "max_depth", (3, 5, 8),
        ),
        (
            "random_forest", "Rừng ngẫu nhiên",
            partial(RandomForestClassifier, criterion="entropy", random_state=SEED),
            "n_estimators", (25, 50, 100),
        ),
        (
            "knn", "k-NN", partial(KNeighborsClassifier, metric="euclidean"),
            "n_neighbors", (3, 5, 9),
        ),
        (
            "xgboost_baseline", "XGBoost Baseline",
            partial(
                XGBClassifier, objective="binary:logistic", max_depth=3,
                learning_rate=0.05, tree_method="hist", n_jobs=1, random_state=SEED,
            ),
            "n_estimators", (50, 100, 150),
        ),
    )
    candidates = []
    registry = []
    test_rows = []
    class_rows = []
    source_rows = []
    labels = test[TARGET].to_numpy()
    test_sources = sources.loc[test.index]
    source_masks = {source: test_sources.eq(source).to_numpy() for source in sorted(test_sources.unique())}
    majority = int(train[TARGET].mode().iat[0])
    predictions = {"majority_baseline": np.full(len(test), majority, dtype=int)}

    for model_id, label, classifier, parameter, choices in specifications:
        fitted = []
        for value in choices:
            model = classifier(**{parameter: value})
            model.fit(train[feature_columns], train[TARGET])
            score = float(model.score(validation[feature_columns], validation[TARGET]))
            candidates.append({
                "model_id": model_id, "model": label, "parameter": parameter,
                "value": value, "validation_accuracy": score,
            })
            fitted.append((score, value, model))

        score, value, best = max(fitted, key=lambda item: item[0])
        path = f"ml/{model_id}.pkl"
        joblib.dump({"model": best, "feature_columns": feature_columns}, MODELS_DIR / path)
        predictions[model_id] = best.predict(test[feature_columns])
        registry.append({
            "id": model_id, "label": label, "path": path, "parameter": parameter,
            "value": value, "validation_accuracy": score,
        })

    model_labels = {"majority_baseline": "Dự đoán lớp đa số"}
    model_labels.update({entry["id"]: entry["label"] for entry in registry})
    for model_id, prediction in predictions.items():
        correct = prediction == labels
        test_rows.append({
            "model_id": model_id, "model": model_labels[model_id], "test_rows": len(labels),
            "correct": int(correct.sum()), "test_accuracy": float(correct.mean()),
        })
        for class_id in (0, 1):
            mask = labels == class_id
            class_rows.append({
                "model_id": model_id, "class_id": class_id, "rows": int(mask.sum()),
                "correct": int(correct[mask].sum()),
            })
        for source, mask in source_masks.items():
            positive = mask & (labels == 1)
            source_rows.append({
                "model_id": model_id, "source_dataset": source,
                "test_rows": int(mask.sum()), "correct": int(correct[mask].sum()),
                "test_accuracy": float(correct[mask].mean()),
                "label_1_rows": int(positive.sum()), "label_1_correct": int(correct[positive].sum()),
            })

    pd.DataFrame(candidates).to_csv(results_dir / "ml_validation_metrics.csv", index=False)
    pd.DataFrame(test_rows).to_csv(results_dir / "final_test_metrics.csv", index=False)
    pd.DataFrame(class_rows).to_csv(results_dir / "test_results_by_class.csv", index=False)
    pd.DataFrame(source_rows).to_csv(results_dir / "test_results_by_source.csv", index=False)
    pd.DataFrame(registry).to_csv(models_dir / "exported_top_models.csv", index=False)
    return registry


def train_clustering(raw, train_ids):
    train = raw.loc[train_ids, CLUSTER_FEATURES]
    fill_values = {column: float(train[column].median()) for column in CLUSTER_FEATURES}
    scaler = StandardScaler()
    standardized = scaler.fit_transform(train.fillna(fill_values))
    kmeans = KMeans(n_clusters=K, n_init=10, random_state=SEED).fit(standardized)
    reducer = PCA(n_components=2).fit(standardized)
    artifact = {
        "features": CLUSTER_FEATURES,
        "fill_values": fill_values,
        "scaler": scaler,
        "kmeans": kmeans,
        "reducer": reducer,
        "k": K,
        "method": "K-means",
        "display_name": "Phân cụm hành vi sử dụng mạng xã hội",
    }

    model_path = MODELS_DIR / CLUSTER_PATH
    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(artifact, model_path)

    features, points = cluster_coordinates(artifact, raw)
    labels = kmeans.predict(features)
    assignments = pd.DataFrame(
        {"cluster_id": labels, "pc1": points[:, 0], "pc2": points[:, 1]}, index=raw.index,
    )
    assignments.index.name = "row_id"
    annotated = raw[CLUSTER_FEATURES].assign(cluster_id=labels)
    profiles = annotated.groupby("cluster_id").agg(
        rows=("cluster_id", "size"),
        **{column: (column, "mean") for column in CLUSTER_FEATURES},
    )
    results_dir = RESULTS_DIR / "clustering"
    results_dir.mkdir(parents=True, exist_ok=True)
    assignments.to_csv(results_dir / "cluster_assignments.csv")
    profiles.to_csv(results_dir / "cluster_profiles.csv")
    return artifact, assignments

def export_bundle(config, registry, assignments):
    classifiers = [
        {"id": entry["id"], "kind": "ml", "label": entry["label"], "path": entry["path"]}
        for entry in registry
    ]
    clusters = [{"view": CLUSTER_ID, "path": CLUSTER_PATH}]
    for entry in [*classifiers, *clusters]:
        destination = ARTIFACT_DIR / entry["path"]
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(MODELS_DIR / entry["path"], destination)

    groups = [
        {
            "cluster_id": int(cluster_id),
            "name": cluster_name(cluster_id),
            "x": group["pc1"].tolist(),
            "y": group["pc2"].tolist(),
        }
        for cluster_id, group in assignments.groupby("cluster_id")
    ]
    save_json(ARTIFACT_DIR / "preprocessing.json", config)
    save_json(ARTIFACT_DIR / "cluster_background.json", {CLUSTER_ID: groups})
    save_json(ARTIFACT_DIR / "manifest.json", {
        "version": 2, "prediction_models": classifiers, "cluster_models": clusters,
    })


def main():
    raw = pd.read_csv(DATA_DIR / "dataset_merged.csv")
    config, splits = prepare_data(raw)
    registry = train_classifiers(splits, config["feature_columns"], raw["source_dataset"])
    _, assignments = train_clustering(raw, splits["train"].index)
    export_bundle(config, registry, assignments)
    print(f"Exported {len(registry)} classifiers and K-means with {K} clusters.")
    print(" ".join(f"{name}: {len(frame)}" for name, frame in splits.items()))


if __name__ == "__main__":
    main()
