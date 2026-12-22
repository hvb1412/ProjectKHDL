import math

from .preprocessing import preprocess_profile


def predict(model, profile, config):
    features = preprocess_profile(profile, config)
    estimator = model["estimator"]
    positive_index = estimator.classes_.tolist().index(1)
    probabilities = estimator.predict_proba(features)[0]
    probability = float(probabilities[positive_index])
    if not math.isfinite(probability) or not 0 <= probability <= 1:
        raise RuntimeError("Mô hình trả về xác suất không hợp lệ.")

    return {
        "model_id": model["id"],
        "probability": probability,
        "prediction": int(estimator.classes_[probabilities.argmax()]),
    }
