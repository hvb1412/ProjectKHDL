import pandas as pd


def build_feature_frame(data, config):
    features = data[config["numeric_fields"]].astype(float).copy()
    features["gender"] = data["gender"].map(config["gender_codes"])
    features["social_interaction_level"] = data["social_interaction_level"].map(
        config["social_codes"]
    )

    for platform in config["platforms"]:
        features[f"platform_{platform}"] = (data["platform_usage"] == platform).astype(int)

    # Use the formulas that produced the saved training data.
    sleep_denominator = features["sleep_hours"] + config["sleep_epsilon"]
    features["sm_sleep_ratio"] = features["daily_social_media_hours"] / sleep_denominator
    features["screen_sleep_ratio"] = features["screen_time_before_sleep"] / sleep_denominator
    features["heavy_sm_user"] = (
        features["daily_social_media_hours"] > config["heavy_usage_threshold"]
    ).astype(int)
    features["low_sleep"] = (
        features["sleep_hours"] < config["low_sleep_threshold"]
    ).astype(int)

    return features[config["feature_columns"]]


def apply_scaling(features, config):
    features = features.copy()
    for column, stats in config["scaling"].items():
        features[column] = (features[column] - stats["mean"]) / stats["scale"]
    return features


def preprocess_profile(profile, config):
    data = pd.DataFrame([profile])
    features = build_feature_frame(data, config)
    return apply_scaling(features, config)
