"""Run local-only HGB controls for target-window adaptation comparisons."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

from run_us_metro_baselines import (
    add_skill_scores,
    build_model_frame,
    feature_columns,
    metric_row,
    read_panel,
)
from run_us_metro_fewshot_adaptation import target_window
from run_us_metro_transfer_baseline import fit_model, load_roster, parse_int_list


WINDOWS = {
    "target_2025_3m": "2025-04-01T00:00:00Z",
    "target_2025_6m": "2025-07-01T00:00:00Z",
}


def binomial_greater_equal_p(successes: int, trials: int) -> float:
    if trials <= 0:
        return float("nan")
    return sum(math.comb(trials, k) for k in range(successes, trials + 1)) / (2**trials)


def fold_metric_row(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    model: str,
    horizon: int,
    heldout_location_id: int,
    heldout_metro: str,
    heldout_station: str,
    train_rows: int,
) -> dict[str, object]:
    row = metric_row(
        y_true,
        y_pred,
        model=model,
        horizon=horizon,
        split="test",
        location_id=heldout_location_id,
    )
    row["heldout_location_id"] = heldout_location_id
    row["heldout_metro"] = heldout_metro
    row["heldout_station"] = heldout_station
    row["train_scope"] = model.replace("local_only_", "")
    row["train_rows"] = int(train_rows)
    row["target_adaptation_rows"] = int(train_rows)
    return row


def evaluate_fold(
    usable: pd.DataFrame,
    features: list[str],
    target_col: str,
    horizon: int,
    heldout_location_id: int,
    heldout_metro: str,
    heldout_station: str,
    train_end: str,
    test_start: str,
    rf_trees: int,
) -> list[dict[str, object]]:
    target_test = usable[
        (usable["datetime_utc"] >= pd.Timestamp(test_start, tz="UTC"))
        & (usable["location_id"] == heldout_location_id)
    ]
    if target_test.empty:
        return []

    y_test = target_test[target_col].to_numpy()
    rows: list[dict[str, object]] = []
    for window_name, window_end in WINDOWS.items():
        local_train = target_window(usable, heldout_location_id, train_end, window_end)
        if local_train.empty:
            continue
        model = fit_model("hist_gradient_boosting", local_train[features], local_train[target_col], rf_trees)
        rows.append(
            fold_metric_row(
                y_true=y_test,
                y_pred=model.predict(target_test[features]),
                model=f"local_only_{window_name}_hist_gradient_boosting",
                horizon=horizon,
                heldout_location_id=heldout_location_id,
                heldout_metro=heldout_metro,
                heldout_station=heldout_station,
                train_rows=len(local_train),
            )
        )
    return rows


def aggregate_metrics(fold_metrics: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (model, horizon), group in fold_metrics.groupby(["model", "horizon_hours"]):
        rows.append(
            {
                "model": model,
                "horizon_hours": horizon,
                "split": "test",
                "regime": "all",
                "n": int(group["n"].sum()),
                "folds": int(group["heldout_location_id"].nunique()),
                "target_adaptation_rows": int(group["target_adaptation_rows"].sum()),
                "mae": float(np.average(group["mae"], weights=group["n"])),
                "rmse": float(np.sqrt(np.average(group["rmse"] ** 2, weights=group["n"]))),
                "smape": float(np.average(group["smape"], weights=group["n"])),
                "r2": float(np.average(group["r2"], weights=group["n"])),
                "location_id": np.nan,
            }
        )
    return add_skill_scores(pd.DataFrame(rows))


def weighted_mae(frame: pd.DataFrame) -> float:
    return float(np.average(frame["mae"], weights=frame["n"]))


def build_comparison(local_folds: pd.DataFrame, fewshot_folds: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    key_cols = ["heldout_location_id", "heldout_metro", "heldout_station"]
    base = fewshot_folds[(fewshot_folds["split"] == "test") & (fewshot_folds["regime"] == "all")].copy()
    local = local_folds[(local_folds["split"] == "test") & (local_folds["regime"] == "all")].copy()

    for horizon in sorted(local["horizon_hours"].unique()):
        horizon_base = base[base["horizon_hours"] == horizon]
        horizon_local = local[local["horizon_hours"] == horizon]
        source = horizon_base[horizon_base["model"] == "source_only_hist_gradient_boosting"]
        if source.empty:
            continue
        source_key = source[key_cols + ["n", "mae"]].rename(columns={"mae": "source_only_mae"})
        for window_name in WINDOWS:
            local_model = f"local_only_{window_name}_hist_gradient_boosting"
            adapted_model = f"source_plus_{window_name}_hist_gradient_boosting"
            local_model_folds = horizon_local[horizon_local["model"] == local_model]
            adapted = horizon_base[horizon_base["model"] == adapted_model]
            if local_model_folds.empty or adapted.empty:
                continue

            local_key = local_model_folds[key_cols + ["mae", "train_rows"]].rename(
                columns={"mae": "local_only_mae", "train_rows": "local_train_rows"}
            )
            adapted_key = adapted[key_cols + ["mae"]].rename(columns={"mae": "adapted_mae"})
            paired = source_key.merge(local_key, on=key_cols).merge(adapted_key, on=key_cols)
            paired["adapted_delta_mae_vs_local"] = paired["local_only_mae"] - paired["adapted_mae"]
            paired["adapted_delta_mae_vs_source"] = paired["source_only_mae"] - paired["adapted_mae"]
            paired["local_delta_mae_vs_source"] = paired["source_only_mae"] - paired["local_only_mae"]
            positives = int((paired["adapted_delta_mae_vs_local"] > 0).sum())
            negatives = int((paired["adapted_delta_mae_vs_local"] < 0).sum())
            rows.append(
                {
                    "horizon_hours": int(horizon),
                    "target_window": window_name.replace("target_2025_", ""),
                    "folds": int(len(paired)),
                    "source_only_mae": weighted_mae(source),
                    "local_only_mae": weighted_mae(local_model_folds),
                    "adapted_mae": weighted_mae(adapted),
                    "adapted_delta_mae_vs_local": float(paired["adapted_delta_mae_vs_local"].mean()),
                    "adapted_delta_mae_vs_source": float(paired["adapted_delta_mae_vs_source"].mean()),
                    "local_delta_mae_vs_source": float(paired["local_delta_mae_vs_source"].mean()),
                    "adapted_improved_local_metros": positives,
                    "adapted_improved_source_metros": int((paired["adapted_delta_mae_vs_source"] > 0).sum()),
                    "local_improved_source_metros": int((paired["local_delta_mae_vs_source"] > 0).sum()),
                    "adapted_vs_local_sign_test_p": binomial_greater_equal_p(positives, positives + negatives),
                    "median_local_train_rows": float(paired["local_train_rows"].median()),
                }
            )
    return pd.DataFrame(rows).sort_values(["horizon_hours", "target_window"])


def run(args: argparse.Namespace) -> None:
    horizons = parse_int_list(args.horizons)
    roster = load_roster(args.roster)
    panel = read_panel(args.inputs)
    model_frame = build_model_frame(panel, horizons)
    features = feature_columns()

    roster_ids = set(roster["location_id"].astype(int))
    model_frame = model_frame[model_frame["location_id"].isin(roster_ids)].copy()
    roster = roster[roster["location_id"].isin(model_frame["location_id"].unique())].copy()

    fold_rows: list[dict[str, object]] = []
    for horizon in horizons:
        target_col = f"target_pm25_{horizon}h"
        usable = model_frame.dropna(subset=features + [target_col]).copy()
        for record in roster.sort_values("location_id").to_dict("records"):
            rows = evaluate_fold(
                usable=usable,
                features=features,
                target_col=target_col,
                horizon=horizon,
                heldout_location_id=int(record["location_id"]),
                heldout_metro=str(record["metro_key"]),
                heldout_station=str(record["name"]),
                train_end=args.train_end,
                test_start=args.test_start,
                rf_trees=args.rf_trees,
            )
            fold_rows.extend(rows)
            print(f"horizon={horizon} heldout={record['location_id']} rows={len(rows)}")

    local_folds = pd.DataFrame(fold_rows)
    if local_folds.empty:
        raise RuntimeError("No local-only fold metrics were produced.")
    local_folds = add_skill_scores(local_folds)
    local_aggregate = aggregate_metrics(local_folds)
    fewshot_folds = pd.read_csv(args.fewshot_folds)
    comparison = build_comparison(local_folds, fewshot_folds)

    outputs = {
        args.fold_metrics_out: local_folds,
        args.aggregate_metrics_out: local_aggregate,
        args.comparison_out: comparison,
    }
    for path, frame in outputs.items():
        out = Path(path)
        out.parent.mkdir(parents=True, exist_ok=True)
        frame.to_csv(out, index=False)

    summary = {
        "inputs": args.inputs,
        "roster": args.roster,
        "horizons": horizons,
        "windows": WINDOWS,
        "model": "hist_gradient_boosting",
        "train_end": args.train_end,
        "test_start": args.test_start,
        "outputs": list(outputs),
        "interpretation": (
            "Local-only controls train HGB only on held-out target-metro 2025 adaptation-window rows "
            "and test on the same held-out metro in July-December 2025."
        ),
    }
    summary_path = Path(args.summary_out)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(f"Wrote local-only folds to {args.fold_metrics_out}")
    print(f"Wrote local-only aggregate metrics to {args.aggregate_metrics_out}")
    print(f"Wrote local-transfer comparison to {args.comparison_out}")
    print(comparison.to_string(index=False))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--inputs",
        nargs="+",
        default=[
            "data/processed/us_metro_pm25_weather_2024.csv",
            "data/processed/us_metro_pm25_weather_2025.csv",
        ],
    )
    parser.add_argument("--roster", default="data/processed/us_metro_roster_2024_2025.csv")
    parser.add_argument("--fewshot-folds", default="data/processed/us_metro_fewshot_fold_metrics.csv")
    parser.add_argument("--horizons", default="1,6,24,48")
    parser.add_argument("--train-end", default="2025-01-01T00:00:00Z")
    parser.add_argument("--test-start", default="2025-07-01T00:00:00Z")
    parser.add_argument("--rf-trees", type=int, default=40)
    parser.add_argument("--fold-metrics-out", default="data/processed/us_metro_local_only_fold_metrics.csv")
    parser.add_argument("--aggregate-metrics-out", default="data/processed/us_metro_local_only_aggregate_metrics.csv")
    parser.add_argument("--comparison-out", default="data/processed/us_metro_local_transfer_comparison.csv")
    parser.add_argument("--summary-out", default="data/processed/us_metro_local_only_summary.json")
    return parser.parse_args()


def main() -> None:
    run(parse_args())


if __name__ == "__main__":
    main()
