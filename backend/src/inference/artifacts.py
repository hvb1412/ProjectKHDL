import json
from pathlib import Path

import joblib


def read_json(path):
    with path.open(encoding="utf-8") as file:
        return json.load(file)


def load_classifier(entry, path, feature_columns):
    if entry["kind"] == "ml":
        artifact = joblib.load(path)
        estimator = artifact["model"]
        columns = artifact["feature_columns"]
        threshold = entry["threshold"]
    elif entry["kind"] == "dl":
        import torch

        from .ft_transformer import FTTransformerClassifier

        checkpoint = torch.load(path, map_location="cpu", weights_only=True)
        metadata = checkpoint["metadata"]
        if metadata["architecture"] != "FTTransformer":
            raise ValueError("Checkpoint DL không khớp kiến trúc FT-Transformer.")
        estimator = FTTransformerClassifier(n_features=metadata["input_dim"])
        estimator.load_state_dict(checkpoint["state_dict"])
        estimator.eval()
        columns = metadata["feature_cols"]
        threshold = metadata["threshold"]
    else:
        raise ValueError(f"Loại mô hình không hợp lệ: {entry['kind']}")

    if list(columns) != feature_columns:
        raise ValueError(f"Thứ tự đặc trưng không khớp cho {entry['id']}.")
    return {**entry, "estimator": estimator, "threshold": float(threshold)}


def load_artifacts(folder: Path):
    manifest = read_json(folder / "manifest.json")
    if manifest["version"] != 1:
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
