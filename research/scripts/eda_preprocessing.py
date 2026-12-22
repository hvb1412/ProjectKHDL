"""Khám phá dữ liệu, vẽ biểu đồ và chuẩn bị train, validation, test."""

from pathlib import Path

import pandas as pd
from matplotlib.figure import Figure

from research.scripts.export_inference_artifacts import DATA_DIR, RESEARCH_DIR, RESULTS_DIR, TARGET, prepare_data


NUMERIC_LABELS = {
    "daily_social_media_hours": "Giờ dùng MXH",
    "sleep_hours": "Giờ ngủ",
    "stress_level": "Điểm stress",
    "anxiety_level": "Điểm lo âu",
}


def plot_distributions(raw: pd.DataFrame, figures_dir: Path) -> None:
    counts = raw[TARGET].value_counts().sort_index()
    fig = Figure(figsize=(6, 4), layout="constrained")
    ax = fig.subplots()
    bars = ax.bar(counts.index.astype(str), counts, color=["#287b8e", "#e39b48"])
    ax.bar_label(bars)
    ax.set(xlabel="Nhãn trong bộ dữ liệu", ylabel="Số hồ sơ", title="Phân phối nhãn của dữ liệu ghép")
    fig.savefig(figures_dir / "target_distribution.png", dpi=160)

    fig = Figure(figsize=(8, 5), layout="constrained")
    for ax, (column, title) in zip(fig.subplots(2, 2).flat, NUMERIC_LABELS.items()):
        ax.hist(raw[column].dropna(), bins=12, color="#287b8e")
        ax.set_title(title)
    fig.savefig(figures_dir / "numeric_distributions.png", dpi=160)

    numeric = raw[list(NUMERIC_LABELS)]
    q1, q3 = numeric.quantile(0.25), numeric.quantile(0.75)
    iqr = q3 - q1
    outside = numeric.lt(q1 - 1.5 * iqr) | numeric.gt(q3 + 1.5 * iqr)
    print(outside.sum().rename("Số điểm ngoài 1,5 IQR").to_frame().to_string())

    fig = Figure(figsize=(9, 4), layout="constrained")
    for ax, (column, title) in zip(fig.subplots(1, len(NUMERIC_LABELS)), NUMERIC_LABELS.items()):
        ax.boxplot(raw[column].dropna())
        ax.set(title=title, xticks=[])
    fig.savefig(figures_dir / "boxplot_outliers.png", dpi=160)


def summarize_relationships(raw: pd.DataFrame, figures_dir: Path) -> None:
    correlations = raw[list(NUMERIC_LABELS)].corr(method="pearson")
    labels = list(NUMERIC_LABELS.values())
    fig = Figure(figsize=(6, 5), layout="constrained")
    ax = fig.subplots()
    image = ax.imshow(correlations.to_numpy(), cmap="coolwarm", vmin=-1, vmax=1)
    ax.set_xticks(range(len(labels)), labels, rotation=25, ha="right")
    ax.set_yticks(range(len(labels)), labels)
    for row in range(len(labels)):
        for col in range(len(labels)):
            value = correlations.iat[row, col]
            ax.text(
                col, row, f"{value:.2f}", ha="center", va="center",
                color="white" if abs(value) > 0.65 else "#182b3a",
            )
    ax.set_title("Tương quan Pearson")
    fig.colorbar(image, ax=ax)
    fig.savefig(figures_dir / "correlation_heatmap.png", dpi=160)

    fig = Figure(figsize=(7, 4), layout="constrained")
    ax = fig.subplots()
    ax.scatter(raw["daily_social_media_hours"], raw["stress_level"], s=9, alpha=0.2, color="#287b8e")
    ax.set(
        xlabel="Giờ dùng mạng xã hội mỗi ngày", ylabel="Điểm stress",
        title="Giờ dùng mạng xã hội và điểm stress",
    )
    fig.savefig(figures_dir / "sm_hours_vs_stress.png", dpi=160)

    analysis_dir = RESULTS_DIR / "analysis"
    analysis_dir.mkdir(parents=True, exist_ok=True)
    correlations["stress_level"].drop("stress_level").rename("pearson_r").to_csv(
        analysis_dir / "sm_stress_correlations.csv", index_label="feature",
    )

    platforms = raw.groupby("platform_usage")["stress_level"].agg(n="size", stress_mean="mean")
    platforms.to_csv(analysis_dir / "stress_by_platform.csv")
    hours_band = pd.cut(
        raw["daily_social_media_hours"], bins=[0, 2, 5, float("inf")],
        labels=["0–2 giờ", "Trên 2 đến 5 giờ", "Trên 5 giờ"], include_lowest=True,
    )
    by_band = raw.groupby(hours_band, observed=True)["stress_level"].agg(n="size", stress_mean="mean")
    by_band.to_csv(analysis_dir / "stress_by_sm_usage_band.csv", index_label="sm_usage_band")
    print(platforms.round(2).to_string())
    print(by_band.round(2).to_string())

    fig = Figure(figsize=(6, 4), layout="constrained")
    ax = fig.subplots()
    ax.bar(platforms.index, platforms["n"], color="#287b8e")
    ax.set(ylabel="Số hồ sơ", xlabel="Nền tảng", title="Số hồ sơ theo nền tảng mạng xã hội")
    fig.savefig(figures_dir / "platform_usage_distribution.png", dpi=160)


def main() -> None:
    raw = pd.read_csv(DATA_DIR / "dataset_merged.csv")
    figures_dir = RESEARCH_DIR / "figures" / "eda"
    figures_dir.mkdir(parents=True, exist_ok=True)

    print(f"{len(raw):,} dòng, {len(raw.columns)} cột")
    print(f"Bản ghi trùng toàn bộ cột: {raw.duplicated().sum()}")
    print(raw.isna().sum().rename("Số giá trị thiếu").to_frame().to_string())
    print(pd.crosstab(raw["source_dataset"], raw[TARGET], margins=True).to_string())
    print(raw.describe().round(2).to_string())
    plot_distributions(raw, figures_dir)
    summarize_relationships(raw, figures_dir)

    # Fit các tham số tiền xử lý từ train sau khi chia theo tỷ lệ 70/15/15.
    config, splits = prepare_data(raw)
    summary = pd.DataFrame({
        name: frame[TARGET].value_counts().sort_index()
        for name, frame in splits.items()
    }).T
    summary["Tổng số"] = summary.sum(axis=1)
    print(summary.to_string())
    print("Số đặc trưng:", len(config["feature_columns"]))
    print("Ngưỡng giờ dùng cao (phân vị 75% của train):", config["heavy_usage_threshold"])


if __name__ == "__main__":
    main()
