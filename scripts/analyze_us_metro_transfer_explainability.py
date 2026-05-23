"""Analyze transfer success/failure and feature-group explanations."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd


FEATURE_GROUPS = {
    "station_context": {"location_id", "lat", "lon"},
    "calendar": {
        "hour_sin",
        "hour_cos",
        "dow_sin",
        "dow_cos",
        "month_sin",
        "month_cos",
        "is_weekend",
        "dayofyear",
    },
    "weather": {"T2M", "RH2M", "WS2M", "WD2M", "PRECTOTCORR", "PS"},
}


def feature_group(feature: str) -> str:
    for group, names in FEATURE_GROUPS.items():
        if feature in names:
            return group
    if feature.startswith("pm25_lag_") or feature.startswith("pm25_roll_"):
        return "pm25_history"
    return "other"


def read_metric(path: str, model: str) -> pd.DataFrame:
    frame = pd.read_csv(path)
    return frame[(frame["model"] == model) & (frame["regime"] == "all")].copy()


def station_descriptors(panel_paths: list[str], roster_path: str) -> pd.DataFrame:
    roster = pd.read_csv(roster_path)
    cols = [
        "location_id",
        "name",
        "metro_key",
        "lat",
        "lon",
        "coverage_pct_2024_2025",
        "max_value_sampled",
        "parameters_seen",
    ]
    roster = roster[cols].copy()
    frames = []
    for path in panel_paths:
        frame = pd.read_csv(path, usecols=["location_id", "datetime_utc", "pm25_ug_m3", "T2M", "RH2M", "WS2M", "PS"])
        frame["datetime_utc"] = pd.to_datetime(frame["datetime_utc"], utc=True)
        frames.append(frame)
    panel = pd.concat(frames, ignore_index=True)
    summary = (
        panel.groupby("location_id")
        .agg(
            pm25_mean=("pm25_ug_m3", "mean"),
            pm25_std=("pm25_ug_m3", "std"),
            pm25_p95=("pm25_ug_m3", lambda values: float(np.quantile(values, 0.95))),
            high_event_rate=("pm25_ug_m3", lambda values: float(np.mean(values >= 35.0))),
            moderate_event_rate=("pm25_ug_m3", lambda values: float(np.mean(values >= 12.0))),
            temp_mean=("T2M", "mean"),
            rh_mean=("RH2M", "mean"),
            wind_mean=("WS2M", "mean"),
            pressure_mean=("PS", "mean"),
            hours=("pm25_ug_m3", "size"),
        )
        .reset_index()
    )
    return roster.merge(summary, on="location_id", how="left")


def transfer_success_table(fewshot_path: str, descriptors: pd.DataFrame) -> pd.DataFrame:
    metrics = pd.read_csv(fewshot_path)
    metrics = metrics[metrics["regime"] == "all"].copy()
    source = metrics[metrics["model"] == "source_only_hist_gradient_boosting"][
        ["heldout_location_id", "horizon_hours", "mae", "mae_skill_vs_persistence"]
    ].rename(
        columns={
            "mae": "source_mae",
            "mae_skill_vs_persistence": "source_skill_vs_persistence",
        }
    )
    best = (
        metrics.sort_values("mae")
        .groupby(["heldout_location_id", "horizon_hours"], as_index=False)
        .first()
    )
    best = best[
        [
            "heldout_location_id",
            "heldout_metro",
            "heldout_station",
            "horizon_hours",
            "model",
            "mae",
            "rmse",
            "mae_skill_vs_persistence",
            "target_adaptation_rows",
        ]
    ].rename(
        columns={
            "model": "best_model",
            "mae": "best_mae",
            "rmse": "best_rmse",
            "mae_skill_vs_persistence": "best_skill_vs_persistence",
        }
    )
    joined = best.merge(source, on=["heldout_location_id", "horizon_hours"], how="left")
    joined["adaptation_delta_mae_vs_source"] = joined["source_mae"] - joined["best_mae"]
    joined["adaptation_improved_source"] = joined["adaptation_delta_mae_vs_source"] > 0
    joined = joined.merge(
        descriptors,
        left_on="heldout_location_id",
        right_on="location_id",
        how="left",
    )
    return joined.sort_values(["horizon_hours", "best_skill_vs_persistence"], ascending=[True, False])


def feature_group_importance(path: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    frame = pd.read_csv(path)
    frame["feature_group"] = frame["feature"].map(feature_group)
    group = (
        frame.groupby(["horizon_hours", "feature_group"], as_index=False)["importance"]
        .sum()
        .sort_values(["horizon_hours", "importance"], ascending=[True, False])
    )
    top_features = (
        frame.sort_values(["horizon_hours", "importance"], ascending=[True, False])
        .groupby("horizon_hours")
        .head(8)
        .reset_index(drop=True)
    )
    return group, top_features


def correlation_table(success: pd.DataFrame) -> pd.DataFrame:
    descriptors = [
        "coverage_pct_2024_2025",
        "max_value_sampled",
        "pm25_mean",
        "pm25_std",
        "pm25_p95",
        "high_event_rate",
        "moderate_event_rate",
        "temp_mean",
        "rh_mean",
        "wind_mean",
        "pressure_mean",
    ]
    rows = []
    for horizon, group in success.groupby("horizon_hours"):
        for descriptor in descriptors:
            valid = group[[descriptor, "best_skill_vs_persistence", "adaptation_delta_mae_vs_source"]].dropna()
            if len(valid) < 5:
                continue
            rows.append(
                {
                    "horizon_hours": horizon,
                    "descriptor": descriptor,
                    "corr_with_best_skill": float(valid[descriptor].corr(valid["best_skill_vs_persistence"], method="spearman")),
                    "corr_with_adaptation_gain": float(valid[descriptor].corr(valid["adaptation_delta_mae_vs_source"], method="spearman")),
                    "n": int(len(valid)),
                }
            )
    return pd.DataFrame(rows).sort_values(["horizon_hours", "corr_with_best_skill"], ascending=[True, False])


def summary_by_horizon(success: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for horizon, group in success.groupby("horizon_hours"):
        rows.append(
            {
                "horizon_hours": horizon,
                "metros": int(group["heldout_location_id"].nunique()),
                "median_best_skill_vs_persistence": float(group["best_skill_vs_persistence"].median()),
                "mean_best_skill_vs_persistence": float(group["best_skill_vs_persistence"].mean()),
                "negative_skill_metros": int((group["best_skill_vs_persistence"] < 0).sum()),
                "adaptation_improved_source_metros": int(group["adaptation_improved_source"].sum()),
                "median_adaptation_delta_mae_vs_source": float(group["adaptation_delta_mae_vs_source"].median()),
                "most_common_best_model": str(group["best_model"].mode().iloc[0]),
            }
        )
    return pd.DataFrame(rows)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fewshot-folds", default="data/processed/us_metro_fewshot_fold_metrics.csv")
    parser.add_argument("--feature-importance", default="data/processed/us_metro_baseline_feature_importance.csv")
    parser.add_argument("--roster", default="data/processed/us_metro_roster_2024_2025.csv")
    parser.add_argument(
        "--panel-paths",
        nargs="+",
        default=[
            "data/processed/us_metro_pm25_weather_2024.csv",
            "data/processed/us_metro_pm25_weather_2025.csv",
        ],
    )
    parser.add_argument("--success-out", default="data/processed/us_metro_transfer_success_analysis.csv")
    parser.add_argument("--summary-out", default="data/processed/us_metro_transfer_success_summary.csv")
    parser.add_argument("--feature-group-out", default="data/processed/us_metro_feature_group_importance.csv")
    parser.add_argument("--top-feature-out", default="data/processed/us_metro_top_features_by_horizon.csv")
    parser.add_argument("--correlation-out", default="data/processed/us_metro_transfer_success_correlations.csv")
    parser.add_argument("--json-out", default="data/processed/us_metro_explainability_summary.json")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    descriptors = station_descriptors(args.panel_paths, args.roster)
    success = transfer_success_table(args.fewshot_folds, descriptors)
    summary = summary_by_horizon(success)
    group_importance, top_features = feature_group_importance(args.feature_importance)
    correlations = correlation_table(success)

    outputs = {
        args.success_out: success,
        args.summary_out: summary,
        args.feature_group_out: group_importance,
        args.top_feature_out: top_features,
        args.correlation_out: correlations,
    }
    for path, frame in outputs.items():
        out = Path(path)
        out.parent.mkdir(parents=True, exist_ok=True)
        frame.to_csv(out, index=False)

    strongest_corr = (
        correlations.reindex(correlations["corr_with_best_skill"].abs().sort_values(ascending=False).index)
        .head(10)
        .to_dict("records")
    )
    payload = {
        "summary_by_horizon": summary.to_dict("records"),
        "feature_group_importance": group_importance.to_dict("records"),
        "strongest_descriptor_correlations": strongest_corr,
    }
    Path(args.json_out).write_text(json.dumps(payload, indent=2), encoding="utf-8")

    print("Summary by horizon")
    print(summary.to_string(index=False))
    print("\nFeature group importance")
    print(group_importance.to_string(index=False))
    print("\nStrongest descriptor correlations")
    print(pd.DataFrame(strongest_corr).to_string(index=False))


if __name__ == "__main__":
    main()
