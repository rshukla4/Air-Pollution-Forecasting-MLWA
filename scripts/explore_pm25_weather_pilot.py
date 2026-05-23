"""Generate Stage 1 EDA summaries and figures for the PM2.5/weather pilot."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd


WEATHER_COLUMNS = ["T2M", "RH2M", "WS2M", "WD2M", "PRECTOTCORR", "PS"]
REQUIRED_COLUMNS = ["location_id", "location", "datetime_utc", "pm25_ug_m3", *WEATHER_COLUMNS]


def load_dataset(paths: list[Path]) -> pd.DataFrame:
    frames: list[pd.DataFrame] = []
    for path in paths:
        frame = pd.read_csv(path)
        missing = [column for column in REQUIRED_COLUMNS if column not in frame.columns]
        if missing:
            raise ValueError(f"{path} is missing required columns: {missing}")
        year = int(path.stem.rsplit("_", 1)[-1])
        frame["source_year"] = year
        frames.append(frame)
    data = pd.concat(frames, ignore_index=True)
    data["datetime_utc"] = pd.to_datetime(data["datetime_utc"], utc=True)
    data["date_utc"] = data["datetime_utc"].dt.date
    data["month_utc"] = data["datetime_utc"].dt.strftime("%Y-%m")
    data["hour_utc"] = data["datetime_utc"].dt.hour
    return data.sort_values(["location_id", "datetime_utc"])


def expected_hours(year: int) -> int:
    start = pd.Timestamp(f"{year}-01-01T00:00:00Z")
    end = pd.Timestamp(f"{year + 1}-01-01T00:00:00Z")
    return int((end - start).total_seconds() // 3600)


def build_coverage_summary(data: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    for (location_id, year), group in data.groupby(["location_id", "source_year"]):
        expected = expected_hours(int(year))
        observed = int(group["datetime_utc"].nunique())
        weather_missing = int(group[WEATHER_COLUMNS].isna().sum().sum())
        location_names = sorted(set(map(str, group["location"])))
        rows.append(
            {
                "location_id": int(location_id),
                "location": location_names[0],
                "location_names": ";".join(location_names),
                "source_year": int(year),
                "expected_hours": expected,
                "observed_pm25_hours": observed,
                "missing_pm25_hours": max(expected - observed, 0),
                "pm25_coverage_pct": round(observed / expected * 100, 2),
                "weather_missing_values": weather_missing,
                "pm25_mean": round(float(group["pm25_ug_m3"].mean()), 3),
                "pm25_median": round(float(group["pm25_ug_m3"].median()), 3),
                "pm25_p95": round(float(group["pm25_ug_m3"].quantile(0.95)), 3),
                "pm25_max": round(float(group["pm25_ug_m3"].max()), 3),
            }
        )
    return pd.DataFrame(rows).sort_values(["source_year", "location_id"])


def build_correlation_summary(data: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    for (location_id, year), group in data.groupby(["location_id", "source_year"]):
        location_names = sorted(set(map(str, group["location"])))
        for column in WEATHER_COLUMNS:
            rows.append(
                {
                    "location_id": int(location_id),
                    "location": location_names[0],
                    "location_names": ";".join(location_names),
                    "source_year": int(year),
                    "feature": column,
                    "pearson_r": round(float(group["pm25_ug_m3"].corr(group[column])), 4),
                }
            )
    return pd.DataFrame(rows).sort_values(["source_year", "location_id", "feature"])


def plot_daily_timeseries(data: pd.DataFrame, out_path: Path) -> None:
    daily = (
        data.groupby(["location_id", "date_utc"], as_index=False)
        .agg(pm25_mean=("pm25_ug_m3", "mean"))
        .sort_values("date_utc")
    )
    fig, ax = plt.subplots(figsize=(12, 6))
    for location_id, group in daily.groupby("location_id"):
        ax.plot(pd.to_datetime(group["date_utc"]), group["pm25_mean"], linewidth=1.2, label=str(location_id))
    ax.set_title("Daily mean PM2.5, 2024-2025 pilot")
    ax.set_xlabel("UTC date")
    ax.set_ylabel("PM2.5 (ug/m3)")
    ax.legend()
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(out_path, dpi=160)
    plt.close(fig)


def plot_hourly_profile(data: pd.DataFrame, out_path: Path) -> None:
    hourly = (
        data.groupby(["location_id", "hour_utc"], as_index=False)
        .agg(pm25_mean=("pm25_ug_m3", "mean"))
        .sort_values("hour_utc")
    )
    fig, ax = plt.subplots(figsize=(10, 5))
    for location_id, group in hourly.groupby("location_id"):
        ax.plot(group["hour_utc"], group["pm25_mean"], marker="o", linewidth=1.5, label=str(location_id))
    ax.set_title("Mean PM2.5 by UTC hour")
    ax.set_xlabel("UTC hour")
    ax.set_ylabel("PM2.5 (ug/m3)")
    ax.set_xticks(range(0, 24, 2))
    ax.legend()
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(out_path, dpi=160)
    plt.close(fig)


def plot_monthly_coverage(data: pd.DataFrame, out_path: Path) -> None:
    monthly = (
        data.groupby(["location_id", "month_utc"], as_index=False)
        .agg(observed_hours=("datetime_utc", "nunique"))
        .sort_values("month_utc")
    )
    fig, ax = plt.subplots(figsize=(12, 5))
    for location_id, group in monthly.groupby("location_id"):
        ax.plot(group["month_utc"], group["observed_hours"], marker="o", linewidth=1.5, label=str(location_id))
    ax.set_title("Observed PM2.5 hours by UTC month")
    ax.set_xlabel("UTC month")
    ax.set_ylabel("Observed hours")
    ax.tick_params(axis="x", rotation=60)
    ax.legend()
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(out_path, dpi=160)
    plt.close(fig)


def plot_correlation_heatmap(correlations: pd.DataFrame, out_path: Path) -> None:
    labels = (
        correlations.assign(label=lambda df: df["location_id"].astype(str) + " " + df["source_year"].astype(str))
        .pivot(index="label", columns="feature", values="pearson_r")
        .loc[:, WEATHER_COLUMNS]
    )
    fig, ax = plt.subplots(figsize=(9, 4.8))
    image = ax.imshow(labels.values, cmap="coolwarm", vmin=-1, vmax=1)
    ax.set_title("Pearson correlation with PM2.5")
    ax.set_xticks(range(len(labels.columns)), labels.columns)
    ax.set_yticks(range(len(labels.index)), labels.index)
    for row_index in range(labels.shape[0]):
        for col_index in range(labels.shape[1]):
            ax.text(col_index, row_index, f"{labels.iloc[row_index, col_index]:.2f}", ha="center", va="center")
    fig.colorbar(image, ax=ax, fraction=0.046, pad=0.04)
    fig.tight_layout()
    fig.savefig(out_path, dpi=160)
    plt.close(fig)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--inputs",
        nargs="+",
        default=[
            "data/processed/pm25_weather_pilot_2024.csv",
            "data/processed/pm25_weather_pilot_2025.csv",
        ],
    )
    parser.add_argument("--summary-out", default="data/processed/pm25_weather_eda_summary.csv")
    parser.add_argument("--correlation-out", default="data/processed/pm25_weather_correlations.csv")
    parser.add_argument("--json-out", default="data/processed/pm25_weather_eda_summary.json")
    parser.add_argument("--fig-dir", default="reports/figures")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    fig_dir = Path(args.fig_dir)
    fig_dir.mkdir(parents=True, exist_ok=True)

    data = load_dataset([Path(path) for path in args.inputs])
    coverage = build_coverage_summary(data)
    correlations = build_correlation_summary(data)

    coverage.to_csv(args.summary_out, index=False)
    correlations.to_csv(args.correlation_out, index=False)

    outputs = {
        "input_rows": int(len(data)),
        "location_ids": sorted(int(location_id) for location_id in data["location_id"].unique()),
        "locations": sorted(data["location"].unique().tolist()),
        "source_years": sorted(int(year) for year in data["source_year"].unique()),
        "coverage_summary": coverage.to_dict(orient="records"),
        "figure_outputs": {
            "daily_timeseries": str(fig_dir / "pm25_daily_timeseries_2024_2025.png"),
            "hourly_profile": str(fig_dir / "pm25_hourly_profile_2024_2025.png"),
            "monthly_coverage": str(fig_dir / "pm25_monthly_coverage_2024_2025.png"),
            "weather_correlations": str(fig_dir / "pm25_weather_correlations_2024_2025.png"),
        },
    }
    Path(args.json_out).write_text(json.dumps(outputs, indent=2), encoding="utf-8")

    plot_daily_timeseries(data, fig_dir / "pm25_daily_timeseries_2024_2025.png")
    plot_hourly_profile(data, fig_dir / "pm25_hourly_profile_2024_2025.png")
    plot_monthly_coverage(data, fig_dir / "pm25_monthly_coverage_2024_2025.png")
    plot_correlation_heatmap(correlations, fig_dir / "pm25_weather_correlations_2024_2025.png")

    print(f"Wrote coverage summary to {args.summary_out}")
    print(f"Wrote correlation summary to {args.correlation_out}")
    print(f"Wrote JSON summary to {args.json_out}")
    print(f"Wrote figures to {fig_dir}")


if __name__ == "__main__":
    main()
