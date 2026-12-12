import json
import shutil
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler

from backend.src.inference.clustering import cluster_coordinates, cluster_name
from backend.src.inference.preprocessing import apply_scaling, build_feature_frame


ROOT = Path(__file__).resolve().parents[2]
RESEARCH_DIR = ROOT / "research"
ARTIFACT_DIR = ROOT / "backend" / "artifacts"
TARGET = "depression_label"
NUMERIC_FIELDS = [
    "age", "daily_social_media_hours", "sleep_hours", "screen_time_before_sleep",
    "academic_performance", "physical_activity", "stress_level", "anxiety_level",
]
SCALE_COLUMNS = NUMERIC_FIELDS + [
    "social_interaction_level", "sm_sleep_ratio", "screen_sleep_ratio",
]


def prepare_config(raw_data, processed_data):
    config = {
        "numeric_fields": NUMERIC_FIELDS,
        "gender_codes": {"male": 0, "female": 1},
        "social_codes": {"low": 0, "medium": 1, "high": 2},
        "platforms": sorted(raw_data["platform_usage"].unique().tolist()),
        "sleep_epsilon": 1e-6,
        "heavy_usage_threshold": float(raw_data["daily_social_media_hours"].quantile(0.75)),
        "low_sleep_threshold": 6,
        "feature_columns": processed_data.columns.drop(TARGET).tolist(),
    }

    features = build_feature_frame(raw_data, config)
    scaler = StandardScaler().fit(features[SCALE_COLUMNS])
    config["scaling"] = {}
    for index, column in enumerate(SCALE_COLUMNS):
        config["scaling"][column] = {
            "mean": float(scaler.mean_[index]),
            "scale": float(scaler.scale_[index]),
        }

    # The archived classifier input fixes the preprocessing version for these models.
    expected = processed_data[config["feature_columns"]].to_numpy()
    actual = apply_scaling(features, config).to_numpy()
    np.testing.assert_allclose(actual, expected, rtol=1e-8, atol=1e-8)
    np.testing.assert_array_equal(raw_data[TARGET], processed_data[TARGET])
    return config


def prediction_entries():
    dl_meta_path = RESEARCH_DIR / "models/dl/best_dl_model_meta.json"
    dl_metadata = json.loads(dl_meta_path.read_text(encoding="utf-8"))
    entries = [{
        "id": "fttransformer",
        "kind": "dl",
        "label": f"DL: {dl_metadata['model_name']}",
        "path": "dl/best_dl_model.pt",
    }]
    ml_registry = pd.read_csv(RESEARCH_DIR / "models/ml/exported_top_models.csv")
    for row in ml_registry.sort_values("rank").itertuples(index=False):
        path = Path(row.path)
        entries.append({
            "id": path.stem,
            "kind": "ml",
            "label": f"ML: {row.candidate_key} (test F1 {row.test_f1:.3f})",
            "path": f"ml/{path.name}",
            "threshold": 0.5,
        })
    return entries


def cluster_entries_and_background(raw_data):
    registry = pd.read_csv(RESEARCH_DIR / "models/clustering/multi_view_clustering_models.csv")
    entries = []
    background = {}
    for row in registry.itertuples(index=False):
        path = Path(row.artifact_path)
        artifact = joblib.load(RESEARCH_DIR / path)
        features, points = cluster_coordinates(artifact, raw_data.dropna())
        labels = artifact["kmeans"].predict(features)
        groups = []
        for cluster_id in sorted(np.unique(labels)):
            group_points = points[labels == cluster_id]
            groups.append({
                "cluster_id": int(cluster_id),
                "name": cluster_name(artifact, cluster_id),
                "x": group_points[:, 0].tolist(),
                "y": group_points[:, 1].tolist(),
            })

        if len(groups) != artifact["k"]:
            raise ValueError(f"Thiếu cụm trong dữ liệu nền của {row.view}.")

        background[row.view] = groups
        entries.append({"view": row.view, "path": f"clustering/{path.name}"})
    return entries, background


def save_json(name, data):
    path = ARTIFACT_DIR / name
    path.write_text(
        json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )


def main():
    raw_data = pd.read_csv(RESEARCH_DIR / "data/processed/dataset_merged.csv")
    processed_data = pd.read_csv(RESEARCH_DIR / "data/processed/preprocessed_data.csv")

    config = prepare_config(raw_data, processed_data)
    classifiers = prediction_entries()
    clusters, background = cluster_entries_and_background(raw_data)
    all_entries = classifiers + clusters

    for entry in all_entries:
        if not (RESEARCH_DIR / "models" / entry["path"]).is_file():
            raise FileNotFoundError(entry["path"])

    for entry in all_entries:
        path = ARTIFACT_DIR / entry["path"]
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(RESEARCH_DIR / "models" / entry["path"], path)

    save_json("preprocessing.json", config)
    save_json("cluster_background.json", background)
    save_json("manifest.json", {
        "version": 1,
        "prediction_models": classifiers,
        "cluster_models": clusters,
    })
    print(f"Exported {len(classifiers)} classifiers and {len(clusters)} cluster models.")
    print(f"Validated {len(processed_data)} rows and {len(config['feature_columns'])} features.")


if __name__ == "__main__":
    main()
