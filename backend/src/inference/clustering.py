import pandas as pd


def cluster_name(cluster_id):
    return f"Cụm {int(cluster_id) + 1}"


def cluster_coordinates(artifact, data):
    features = data[artifact["features"]].fillna(artifact["fill_values"])
    standardized = artifact["scaler"].transform(features)
    return standardized, artifact["reducer"].transform(standardized)


def assign_clusters(cluster_models, profile):
    data = pd.DataFrame([profile])
    views = []
    for view_id, artifact in cluster_models.items():
        features, points = cluster_coordinates(artifact, data)
        cluster_id = int(artifact["kmeans"].predict(features)[0])
        views.append({
            "view": view_id,
            "title": artifact["display_name"],
            "cluster_id": cluster_id,
            "cluster_name": cluster_name(cluster_id),
            "method": artifact["method"],
            "k": int(artifact["k"]),
            "point": points[0].tolist(),
        })
    return {"views": views}
