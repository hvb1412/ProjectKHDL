import json
from pathlib import Path

import joblib


def read_json(path):
    with path.open(encoding="utf-8") as file:
        return json.load(file)


def load_classifier(entry, path, feature_columns):
    artifact = joblib.load(path)
    if list(artifact["feature_columns"]) != feature_columns:
        raise ValueError(f"Thứ tự đặc trưng không khớp cho {entry['id']}.")
    return {**entry, "estimator": artifact["model"]}


def load_artifacts(folder: Path):
    manifest = read_json(folder / "manifest.json")
    if manifest["version"] != 2:
        raise ValueError("Phiên bản gói suy luận không được hỗ trợ.")

    config = read_json(folder / "preprocessing.json")
    models = {}
    for entry in manifest["prediction_models"]:
        path = folder / entry["path"]
        models[entry["id"]] = load_classifier(entry, path, config["feature_columns"])

    clusters = {}
    for entry in manifest["cluster_models"]:
        clusters[entry["view"]] = joblib.load(folder / entry["path"])

    return {
        "config": config,
        "models": models,
        "clusters": clusters,
        "cluster_background": read_json(folder / "cluster_background.json"),
    }
