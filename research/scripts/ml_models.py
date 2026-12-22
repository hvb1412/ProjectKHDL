"""Huấn luyện, đánh giá bốn mô hình phân loại và xuất biểu đồ."""

from pathlib import Path

import joblib
import pandas as pd
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from sklearn.tree import plot_tree

from backend.src.inference.artifacts import read_json
from backend.src.inference.prediction import predict
from research.scripts.export_inference_artifacts import (
    DATA_DIR,
    MODELS_DIR,
    RESEARCH_DIR,
    RESULTS_DIR,
    train_classifiers,
)


def plot_test_results(results: pd.DataFrame, feature_columns: list[str], figures_dir: Path) -> None:
    figures_dir.mkdir(parents=True, exist_ok=True)
    fig = Figure(figsize=(8, 5), layout="constrained")
    ax = fig.subplots()
    values = results["test_accuracy"] * 100
    colors = ["#8a9ca3", "#287b8e", "#24765e", "#6754a3", "#ad6438"]
    bars = ax.barh(results["model"], values, color=colors)
    bar_labels = [f"{value:.2f}%".replace(".", ",") for value in values]
    ax.bar_label(bars, labels=bar_labels, padding=4)
    ax.set(xlim=(0, 100), xlabel="Accuracy trên tập test (%)", title="So sánh kết quả phân loại")
    ax.invert_yaxis()
    fig.savefig(figures_dir / "model_comparison_accuracy.png", dpi=160)

    tree = joblib.load(MODELS_DIR / "ml" / "decision_tree.pkl")["model"]
    fig = Figure(figsize=(14, 7), layout="constrained")
    FigureCanvasAgg(fig)
    ax = fig.subplots()
    plot_tree(
        tree, feature_names=feature_columns, class_names=["Lớp 0", "Lớp 1"],
        max_depth=2, filled=True, fontsize=8, ax=ax,
    )
    ax.set_title("Ba mức đầu của cây quyết định")
    fig.savefig(figures_dir / "decision_tree_structure.png", dpi=160)


def main() -> None:
    config = read_json(DATA_DIR / "preprocessing.json")
    splits = {
        name: pd.read_csv(DATA_DIR / f"{name}_data.csv", index_col="row_id")
        for name in ("train", "validation", "test")
    }
    sources = pd.read_csv(DATA_DIR / "dataset_merged.csv", usecols=["source_dataset"])["source_dataset"]
    registry = train_classifiers(splits, config["feature_columns"], sources)

    metrics_dir = RESULTS_DIR / "metrics"
    results = pd.read_csv(metrics_dir / "final_test_metrics.csv")
    print("Các cấu hình thử trên validation")
    print(pd.read_csv(metrics_dir / "ml_validation_metrics.csv").to_string(index=False))
    print("\nCấu hình được chọn")
    print(pd.DataFrame(registry).to_string(index=False))
    print("\nKết quả trên test")
    print(results.to_string(index=False))
    print("\nSố dự đoán đúng theo từng nhãn")
    print(pd.read_csv(metrics_dir / "test_results_by_class.csv").to_string(index=False))
    print("\nKết quả trên test theo từng nguồn")
    print(pd.read_csv(metrics_dir / "test_results_by_source.csv").to_string(index=False))
    plot_test_results(results, config["feature_columns"], RESEARCH_DIR / "figures" / "models")

    profile = {
        "age": 16, "gender": "female", "platform_usage": "Instagram",
        "daily_social_media_hours": 5, "sleep_hours": 6.5, "screen_time_before_sleep": 1.5,
        "physical_activity": 1, "academic_performance": 3,
        "social_interaction_level": "medium", "stress_level": 5, "anxiety_level": 5,
    }
    demo_results = []
    for entry in registry:
        estimator = joblib.load(MODELS_DIR / entry["path"])["model"]
        result = predict({**entry, "estimator": estimator}, profile, config)
        demo_results.append({"Mô hình": entry["label"], "Nhãn dự đoán": result["prediction"]})
    print("\nThử trên một hồ sơ minh họa")
    print(pd.DataFrame(demo_results).to_string(index=False))


if __name__ == "__main__":
    main()
