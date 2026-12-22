"""Phân cụm hành vi bằng K-means và dùng PCA để vẽ kết quả."""

import pandas as pd
from matplotlib.figure import Figure

from backend.src.inference.clustering import assign_clusters, cluster_name
from research.scripts.export_inference_artifacts import (
    CLUSTER_ID,
    DATA_DIR,
    RESEARCH_DIR,
    RESULTS_DIR,
    train_clustering,
)


def main() -> None:
    raw = pd.read_csv(DATA_DIR / "dataset_merged.csv")
    train_ids = pd.read_csv(DATA_DIR / "train_data.csv", usecols=["row_id"])["row_id"]
    artifact, assignments = train_clustering(raw, train_ids)
    profiles = pd.read_csv(RESULTS_DIR / "clustering" / "cluster_profiles.csv")
    print(profiles.round(2).to_string(index=False))
    explained_variance = artifact["reducer"].explained_variance_ratio_.round(3)
    print("Tỷ lệ phương sai giải thích bởi hai trục PCA:", explained_variance)

    figures_dir = RESEARCH_DIR / "figures" / "clustering"
    figures_dir.mkdir(parents=True, exist_ok=True)
    fig = Figure(figsize=(8, 5), layout="constrained")
    ax = fig.subplots()

    colors = ["#246bb5", "#2b926b", "#8a56ba"]
    for cluster_id, group in assignments.groupby("cluster_id"):
        ax.scatter(
            group["pc1"], group["pc2"], s=12, alpha=0.35,
            color=colors[cluster_id], label=cluster_name(cluster_id),
        )
    centers = artifact["reducer"].transform(artifact["kmeans"].cluster_centers_)
    ax.scatter(centers[:, 0], centers[:, 1], s=110, marker="X", color="#152938", label="Tâm cụm")
    ax.set(
        xlabel="Thành phần chính 1", ylabel="Thành phần chính 2",
        title="Kết quả K-means trên biểu đồ PCA",
    )
    ax.legend()
    fig.savefig(figures_dir / "clusters_pca_scatter.png", dpi=160)

    profile = {
        "daily_social_media_hours": 5,
        "screen_time_before_sleep": 1.5,
        "sleep_hours": 6.5,
        "physical_activity": 1,
    }
    result = assign_clusters({CLUSTER_ID: artifact}, profile)["views"][0]
    print(f"Hồ sơ minh họa thuộc {result['cluster_name']}")
    print("Tọa độ PCA:", result["point"])


if __name__ == "__main__":
    main()
