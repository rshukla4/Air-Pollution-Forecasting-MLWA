"""Build manuscript-ready result tables from validated US metro artifacts."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
TABLES = ROOT / "reports" / "tables"


def round_numeric(df: pd.DataFrame, digits: int = 3) -> pd.DataFrame:
    out = df.copy()
    numeric_cols = out.select_dtypes(include="number").columns
    out[numeric_cols] = out[numeric_cols].round(digits)
    return out


def load_json(path: Path):
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def write_table(name: str, df: pd.DataFrame, digits: int = 3) -> None:
    TABLES.mkdir(parents=True, exist_ok=True)
    round_numeric(df, digits=digits).to_csv(TABLES / name, index=False)


def dataset_summary() -> pd.DataFrame:
    rows = []
    for year in [2024, 2025]:
        summary = load_json(PROCESSED / f"us_metro_pm25_weather_{year}_summary.json")
        df = pd.DataFrame(summary)
        rows.append(
            {
                "year": year,
                "locations": int(df["location_id"].nunique()),
                "rows": int(df["merged_rows"].sum()),
                "coverage_min_pct": float(df["merged_rows"].min() / df["weather_rows"].max() * 100),
                "coverage_median_pct": float(df["merged_rows"].median() / df["weather_rows"].max() * 100),
                "coverage_max_pct": float(df["merged_rows"].max() / df["weather_rows"].max() * 100),
                "missing_weather_rows": int(df["missing_weather_rows"].sum()),
                "first_datetime_utc": str(df["first_datetime_utc"].min()),
                "last_datetime_utc": str(df["last_datetime_utc"].max()),
            }
        )

    roster = load_json(PROCESSED / "us_metro_roster_2024_2025_summary.json")
    out = pd.DataFrame(rows)
    out["metro_count"] = int(roster["metro_count"])
    out["selection_rule"] = "30 US PM2.5 monitors with 2024 and 2025 coverage after metadata and archive checks"
    return out[
        [
            "year",
            "locations",
            "metro_count",
            "rows",
            "coverage_min_pct",
            "coverage_median_pct",
            "coverage_max_pct",
            "missing_weather_rows",
            "first_datetime_utc",
            "last_datetime_utc",
            "selection_rule",
        ]
    ]


def chronological_baseline_summary() -> pd.DataFrame:
    metrics = pd.read_csv(PROCESSED / "us_metro_baseline_metrics.csv")
    aggregate = metrics[
        metrics["location_id"].isna()
        & (metrics["split"] == "test")
        & (metrics["regime"] == "all")
    ].copy()

    best_rows = []
    for horizon, group in aggregate.groupby("horizon_hours"):
        best = group.sort_values(["mae", "rmse"]).iloc[0]
        persistence = group[group["model"] == "persistence"].iloc[0]
        best_rows.append(
            {
                "horizon_hours": int(horizon),
                "best_model": best["model"],
                "test_rows": int(best["n"]),
                "best_mae": best["mae"],
                "best_rmse": best["rmse"],
                "best_r2": best["r2"],
                "best_mae_skill_vs_persistence": best["mae_skill_vs_persistence"],
                "persistence_mae": persistence["mae"],
            }
        )
    return pd.DataFrame(best_rows).sort_values("horizon_hours")


def transfer_fewshot_summary() -> pd.DataFrame:
    transfer = pd.read_csv(PROCESSED / "us_metro_transfer_aggregate_metrics.csv")
    fewshot = pd.read_csv(PROCESSED / "us_metro_fewshot_aggregate_metrics.csv")
    success = pd.read_csv(PROCESSED / "us_metro_transfer_success_summary.csv")

    aggregate = pd.concat([transfer, fewshot], ignore_index=True)
    aggregate = aggregate[
        aggregate["location_id"].isna()
        & (aggregate["split"] == "test")
        & (aggregate["regime"] == "all")
    ].copy()

    rows = []
    for horizon, group in aggregate.groupby("horizon_hours"):
        persistence = group[group["model"] == "persistence"].iloc[0]
        source = group[group["model"] == "source_only_hist_gradient_boosting"].iloc[0]
        best = group.sort_values(["mae", "rmse"]).iloc[0]
        success_row = success[success["horizon_hours"] == horizon].iloc[0]
        rows.append(
            {
                "horizon_hours": int(horizon),
                "folds": int(best["folds"]),
                "test_rows": int(best["n"]),
                "persistence_mae": persistence["mae"],
                "source_only_mae": source["mae"],
                "best_model": best["model"],
                "best_mae": best["mae"],
                "best_mae_skill_vs_persistence": best["mae_skill_vs_persistence"],
                "median_best_skill_vs_persistence": success_row["median_best_skill_vs_persistence"],
                "adaptation_improved_source_metros": int(success_row["adaptation_improved_source_metros"]),
                "negative_skill_metros": int(success_row["negative_skill_metros"]),
            }
        )
    return pd.DataFrame(rows).sort_values("horizon_hours")


def event_screening_summary() -> pd.DataFrame:
    events = pd.read_csv(PROCESSED / "us_metro_event_aggregate_metrics.csv")
    rows = []
    for (horizon, threshold), group in events.groupby(["horizon_hours", "threshold_pm25"]):
        best = group.sort_values(["auprc", "auroc"], ascending=[False, False]).iloc[0]
        rows.append(
            {
                "horizon_hours": int(horizon),
                "threshold_pm25_ug_m3": threshold,
                "best_model_by_auprc": best["model"],
                "n": int(best["n"]),
                "positives": int(best["positives"]),
                "prevalence": best["prevalence"],
                "auroc": best["auroc"],
                "auprc": best["auprc"],
                "precision_at_pm25_threshold": best["precision_at_pm25_threshold"],
                "recall_at_pm25_threshold": best["recall_at_pm25_threshold"],
                "recall_at_fpr_10": best["recall_at_fpr_10"],
            }
        )
    return pd.DataFrame(rows).sort_values(["horizon_hours", "threshold_pm25_ug_m3"])


def conformal_interval_summary() -> pd.DataFrame:
    intervals = pd.read_csv(PROCESSED / "us_metro_interval_aggregate_metrics.csv")
    variability_path = PROCESSED / "reviewer_revision_interval_coverage_variability.csv"
    variability = pd.read_csv(variability_path) if variability_path.exists() else pd.DataFrame()
    rows = []
    for horizon, group in intervals.groupby("horizon_hours"):
        best_covered = group[group["coverage"] >= 0.89]
        if best_covered.empty:
            best = group.sort_values(["coverage", "mean_interval_width"], ascending=[False, True]).iloc[0]
            rule = "highest_coverage"
        else:
            best = best_covered.sort_values(["mean_interval_width", "coverage"]).iloc[0]
            rule = "narrowest_width_with_coverage_at_least_0.89"
        rows.append(
            {
                "horizon_hours": int(horizon),
                "selected_model": best["model"],
                "n": int(best["n"]),
                "folds": int(best["folds"]),
                "alpha": best["alpha"],
                "coverage": best["coverage"],
                "mean_interval_width": best["mean_interval_width"],
                "median_qhat": best["median_qhat"],
                "selection_rule": rule,
            }
        )
    out = pd.DataFrame(rows).sort_values("horizon_hours")
    if not variability.empty:
        out = out.merge(
            variability[
                [
                    "model",
                    "horizon_hours",
                    "coverage_std",
                    "coverage_min",
                    "coverage_max",
                ]
            ],
            left_on=["selected_model", "horizon_hours"],
            right_on=["model", "horizon_hours"],
            how="left",
        ).drop(columns=["model"])
    return out


def feature_group_summary() -> pd.DataFrame:
    groups = pd.read_csv(PROCESSED / "us_metro_feature_group_importance.csv")
    pivot = (
        groups.pivot(index="horizon_hours", columns="feature_group", values="importance")
        .reset_index()
        .rename_axis(None, axis=1)
    )
    ordered = ["horizon_hours", "pm25_history", "weather", "calendar", "station_context"]
    return pivot[ordered].sort_values("horizon_hours")


def transfer_success_summary() -> pd.DataFrame:
    return pd.read_csv(PROCESSED / "us_metro_transfer_success_summary.csv").sort_values("horizon_hours")


def transfer_statistical_support_summary() -> pd.DataFrame:
    support = pd.read_csv(PROCESSED / "us_metro_transfer_statistical_support.csv")
    support = support[
        support["comparison"].isin(
            ["selected_fewshot_vs_source_only", "selected_fewshot_vs_persistence"]
        )
    ].copy()
    support["one_sided_sign_test_p"] = support["one_sided_sign_test_p"].apply(
        lambda value: "<0.0001" if value < 0.0001 else f"{value:.4f}".rstrip("0").rstrip(".")
    )
    return support.sort_values(["horizon_hours", "comparison"])


def reviewer_model_control_summary() -> pd.DataFrame:
    controls = pd.read_csv(PROCESSED / "reviewer_revision_aggregate_metrics.csv")
    keep = [
        "persistence",
        "source_only_hgb_full_spatial",
        "source_only_hgb_no_absolute_spatial",
        "source_plus_target_unweighted_hgb",
    ]
    controls = controls[controls["model"].isin(keep)].copy()
    controls["model"] = pd.Categorical(controls["model"], categories=keep, ordered=True)
    return controls[
        [
            "horizon_hours",
            "model",
            "folds",
            "mae",
            "rmse",
            "mae_skill_vs_persistence",
        ]
    ].sort_values(["horizon_hours", "model"])


def local_only_transfer_control_summary() -> pd.DataFrame:
    comparison = pd.read_csv(PROCESSED / "us_metro_local_transfer_comparison.csv")
    return comparison[
        [
            "horizon_hours",
            "target_window",
            "folds",
            "source_only_mae",
            "local_only_mae",
            "adapted_mae",
            "adapted_delta_mae_vs_local",
            "adapted_improved_local_metros",
            "adapted_vs_local_sign_test_p",
            "median_local_train_rows",
        ]
    ].sort_values(["horizon_hours", "target_window"])


def high_event_weighting_summary() -> pd.DataFrame:
    events = pd.read_csv(PROCESSED / "reviewer_revision_event_weighted_aggregate_metrics.csv")
    return events[
        [
            "horizon_hours",
            "model",
            "threshold_pm25",
            "positives",
            "prevalence",
            "auprc",
            "precision_at_pm25_threshold",
            "recall_at_pm25_threshold",
            "f1_at_pm25_threshold",
        ]
    ].sort_values(["horizon_hours", "model"])


def metro_roster_region_summary() -> pd.DataFrame:
    roster = pd.read_csv(TABLES / "table_12_metro_roster_regions.csv")
    return roster[
        [
            "location_id",
            "study_metro_key",
            "monitor_name",
            "state",
            "census_region",
            "population_basis",
            "population_geography",
            "population_context_count",
        ]
    ].sort_values(["census_region", "state", "study_metro_key"])


def main() -> None:
    outputs = {
        "table_01_dataset_summary.csv": dataset_summary(),
        "table_02_chronological_baselines.csv": chronological_baseline_summary(),
        "table_03_transfer_fewshot_summary.csv": transfer_fewshot_summary(),
        "table_04_event_screening.csv": event_screening_summary(),
        "table_05_conformal_intervals.csv": conformal_interval_summary(),
        "table_06_feature_group_importance.csv": feature_group_summary(),
        "table_07_transfer_success_summary.csv": transfer_success_summary(),
        "table_08_transfer_statistical_support.csv": transfer_statistical_support_summary(),
        "table_09_reviewer_model_controls.csv": reviewer_model_control_summary(),
        "table_10_high_event_weighting_control.csv": high_event_weighting_summary(),
        "table_11_local_only_transfer_control.csv": local_only_transfer_control_summary(),
        "table_12_metro_roster_regions.csv": metro_roster_region_summary(),
    }
    for name, df in outputs.items():
        write_table(name, df, digits=4 if name == "table_08_transfer_statistical_support.csv" else 3)

    manifest = [
        {"table": name, "rows": int(len(df)), "columns": list(df.columns)}
        for name, df in outputs.items()
    ]
    (TABLES / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
