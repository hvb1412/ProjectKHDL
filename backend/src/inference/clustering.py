import pandas as pd


CLUSTER_NAME_VI = {
    "Light / Rested Users": "Người dùng nhẹ, ngủ tương đối đủ",
    "Heavy Daytime Social Media Users": "Dùng mạng xã hội nhiều ban ngày",
    "Heavy Night Social Media Users": "Dùng mạng xã hội nhiều về đêm",
    "Healthy Lifestyle Users": "Lối sống lành mạnh",
    "Lifestyle Risk Users": "Lối sống có rủi ro",
    "Socially Isolated Users": "Tương tác xã hội thấp",
    "Low Activity Moderate Social Users": "Tương tác vừa phải, ít vận động",
    "Moderately Social Users": "Tương tác xã hội trung bình",
    "Low Stress Users": "Nhóm stress thấp",
    "High Stress Users": "Nhóm stress cao",
}

VIEW_NAME_VI = {
    "Usage Intensity": "Cường độ sử dụng",
    "Lifestyle Health": "Lối sống",
    "Social Behavior": "Tương tác xã hội",
    "Stress Pattern": "Stress và lo âu",
}


def cluster_name(artifact, cluster_id):
    name = artifact["cluster_name_map"][int(cluster_id)]
    return CLUSTER_NAME_VI.get(name, name)


def cluster_coordinates(artifact, data):
    values = data.copy()
    values["social_interaction_score"] = values["social_interaction_level"].map(
        artifact["social_map"]
    )
    features = artifact["scaler"].transform(values[artifact["features"]])
    if artifact["reducer"] is not None:
        features = artifact["reducer"].transform(features)

    plot_pca = artifact.get("plot_pca")
    if plot_pca is not None and features.shape[1] > 2:
        plot_points = plot_pca.transform(features)
    else:
        plot_points = features[:, :2]
    return features, plot_points


def assign_clusters(cluster_models, profile):
    data = pd.DataFrame([profile])
    views = []
    for view_id, artifact in cluster_models.items():
        features, points = cluster_coordinates(artifact, data)
        cluster_id = int(artifact["kmeans"].predict(features)[0])
        views.append({
            "view": view_id,
            "title": VIEW_NAME_VI.get(artifact["display_name"], artifact["display_name"]),
            "cluster_id": cluster_id,
            "cluster_name": cluster_name(artifact, cluster_id),
            "method": artifact["method"],
            "k": int(artifact["k"]),
            "point": points[0].tolist(),
        })

    return {
        "views": views,
        "persona": " | ".join(view["cluster_name"] for view in views),
    }
