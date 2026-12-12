import math

from .preprocessing import preprocess_profile


def predict(model, profile, config):
    features = preprocess_profile(profile, config)
    if model["kind"] == "ml":
        probability = float(model["estimator"].predict_proba(features)[:, 1][0])
    else:
        import torch

        inputs = torch.tensor(features.to_numpy(dtype="float32"))
        with torch.inference_mode():
            probability = float(torch.sigmoid(model["estimator"](inputs)).item())

    if not math.isfinite(probability) or not 0 <= probability <= 1:
        raise RuntimeError("Mô hình trả về xác suất không hợp lệ.")

    threshold = model["threshold"]
    return {
        "model_id": model["id"],
        "probability": probability,
        "prediction": int(probability >= threshold),
        "threshold": threshold,
    }
