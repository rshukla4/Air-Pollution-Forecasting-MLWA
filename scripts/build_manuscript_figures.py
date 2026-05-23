"""Generate manuscript figures from the Stage 1 manuscript tables."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "reports" / "tables"
FIGURES = ROOT / "reports" / "manuscript_figures"

COLORS = {
    "blue": "#2f5d8c",
    "green": "#4f8a5b",
    "orange": "#c87935",
    "red": "#a94442",
    "gray": "#6f7782",
    "purple": "#735a8f",
}


def set_style() -> None:
    plt.rcParams.update(
        {
            "font.size": 10,
            "axes.titlesize": 12,
            "axes.labelsize": 10,
            "legend.fontsize": 9,
            "xtick.labelsize": 9,
            "ytick.labelsize": 9,
            "figure.dpi": 160,
            "savefig.dpi": 300,
        }
    )


def save(fig: plt.Figure, name: str, caption: str, manifest: list[dict]) -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    path = FIGURES / name
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    manifest.append({"file": name, "caption": caption})


def baseline_figure(manifest: list[dict]) -> None:
    df = pd.read_csv(TABLES / "table_02_chronological_baselines.csv")
    fig, ax = plt.subplots(figsize=(6.2, 3.6))
    ax.bar(df["horizon_hours"].astype(str), df["persistence_mae"], color=COLORS["gray"], label="Persistence")
    ax.bar(df["horizon_hours"].astype(str), df["best_mae"], color=COLORS["blue"], label="Best learned baseline")
    ax.set_xlabel("Forecast horizon (hours)")
    ax.set_ylabel("Test MAE (ug/m3)")
    ax.set_title("Chronological baseline performance by horizon")
    ax.legend(frameon=False)
    ax.grid(axis="y", alpha=0.25)
    save(
        fig,
        "figure_01_chronological_baseline_mae.png",
        "Chronological benchmark MAE for persistence and the best learned baseline at each horizon.",
        manifest,
    )


def transfer_figure(manifest: list[dict]) -> None:
    df = pd.read_csv(TABLES / "table_03_transfer_fewshot_summary.csv")
    fig, axes = plt.subplots(1, 2, figsize=(8.2, 3.5))
    x = range(len(df))
    labels = df["horizon_hours"].astype(str).tolist()
    width = 0.25
    axes[0].bar([i - width for i in x], df["persistence_mae"], width=width, color=COLORS["gray"], label="Persistence")
    axes[0].bar(x, df["source_only_mae"], width=width, color=COLORS["orange"], label="Source-only")
    axes[0].bar([i + width for i in x], df["best_mae"], width=width, color=COLORS["green"], label="Best few-shot")
    axes[0].set_xticks(list(x))
    axes[0].set_xticklabels(labels)
    axes[0].set_xlabel("Forecast horizon (hours)")
    axes[0].set_ylabel("Test MAE (ug/m3)")
    axes[0].set_title("Transfer MAE")
    axes[0].legend(frameon=False)
    axes[0].grid(axis="y", alpha=0.25)

    axes[1].plot(labels, df["best_mae_skill_vs_persistence"], marker="o", color=COLORS["green"], label="Aggregate skill")
    axes[1].plot(labels, df["median_best_skill_vs_persistence"], marker="s", color=COLORS["blue"], label="Median metro skill")
    axes[1].axhline(0, color="#333333", linewidth=0.8)
    axes[1].set_xlabel("Forecast horizon (hours)")
    axes[1].set_ylabel("MAE skill vs persistence")
    axes[1].set_title("Transfer skill")
    axes[1].legend(frameon=False)
    axes[1].grid(axis="y", alpha=0.25)
    save(
        fig,
        "figure_02_transfer_fewshot_performance.png",
        "Leave-metro-out transfer performance comparing persistence, source-only HGB, and best few-shot adaptation.",
        manifest,
    )


def event_figure(manifest: list[dict]) -> None:
    df = pd.read_csv(TABLES / "table_04_event_screening.csv")
    fig, ax = plt.subplots(figsize=(6.5, 3.8))
    pivot = df.pivot(index="horizon_hours", columns="threshold_pm25_ug_m3", values="auprc")
    labels = pivot.index.astype(str).tolist()
    x = range(len(labels))
    width = 0.35
    ax.bar([i - width / 2 for i in x], pivot[12.0], width=width, color=COLORS["blue"], label="12 ug/m3")
    ax.bar([i + width / 2 for i in x], pivot[35.0], width=width, color=COLORS["red"], label="35 ug/m3")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels)
    ax.set_xlabel("Forecast horizon (hours)")
    ax.set_ylabel("Best AUPRC")
    ax.set_title("Event-screening performance by threshold")
    ax.legend(frameon=False, title="Threshold")
    ax.grid(axis="y", alpha=0.25)
    save(
        fig,
        "figure_03_event_screening_auprc.png",
        "Best AUPRC by horizon for moderate and high PM2.5 event thresholds.",
        manifest,
    )


def interval_figure(manifest: list[dict]) -> None:
    df = pd.read_csv(TABLES / "table_05_conformal_intervals.csv")
    labels = df["horizon_hours"].astype(str).tolist()
    fig, ax1 = plt.subplots(figsize=(6.5, 3.8))
    ax1.plot(labels, df["coverage"], marker="o", color=COLORS["blue"], label="Coverage")
    ax1.axhline(0.9, color="#333333", linewidth=0.8, linestyle=":", label="Nominal 0.90")
    ax1.set_xlabel("Forecast horizon (hours)")
    ax1.set_ylabel("Coverage")
    ax1.set_ylim(0.86, 0.92)
    ax1.grid(axis="y", alpha=0.25)
    ax2 = ax1.twinx()
    ax2.bar(labels, df["mean_interval_width"], alpha=0.32, color=COLORS["orange"], label="Mean width")
    ax2.set_ylabel("Mean interval width (ug/m3)")
    lines, labels_left = ax1.get_legend_handles_labels()
    bars, labels_right = ax2.get_legend_handles_labels()
    ax1.legend(lines + bars, labels_left + labels_right, frameon=False, loc="upper left")
    ax1.set_title("Split-conformal coverage and interval width")
    save(
        fig,
        "figure_04_conformal_intervals.png",
        "Selected split-conformal coverage and mean interval width by forecast horizon.",
        manifest,
    )


def feature_group_figure(manifest: list[dict]) -> None:
    df = pd.read_csv(TABLES / "table_06_feature_group_importance.csv")
    groups = ["pm25_history", "weather", "calendar", "station_context"]
    group_colors = [COLORS["blue"], COLORS["green"], COLORS["orange"], COLORS["purple"]]
    labels = df["horizon_hours"].astype(str).tolist()
    fig, ax = plt.subplots(figsize=(6.6, 3.8))
    bottom = pd.Series([0.0] * len(df))
    for group, color in zip(groups, group_colors):
        ax.bar(labels, df[group], bottom=bottom, color=color, label=group.replace("_", " "))
        bottom += df[group]
    ax.set_xlabel("Forecast horizon (hours)")
    ax.set_ylabel("Grouped importance share")
    ax.set_ylim(0, 1.05)
    ax.set_title("Feature-group importance shifts with horizon")
    ax.legend(frameon=False, ncol=2)
    ax.grid(axis="y", alpha=0.25)
    save(
        fig,
        "figure_05_feature_group_importance.png",
        "Grouped feature importance by horizon for PM2.5 history, weather, calendar, and station context.",
        manifest,
    )


def main() -> None:
    set_style()
    manifest: list[dict] = []
    baseline_figure(manifest)
    transfer_figure(manifest)
    event_figure(manifest)
    interval_figure(manifest)
    feature_group_figure(manifest)
    (FIGURES / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
