"""Run few-shot target adaptation for leave-metro-out US PM2.5 forecasting."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from run_us_metro_baselines import (
    add_skill_scores,
    build_model_frame,
    feature_columns,
    metric_row,
    read_panel,
    split_frame,
)
from run_us_metro_transfer_baseline import fit_model, load_roster, parse_int_list


WINDOWS = {
    "target_2025_1w": "2025-01-08T00:00:00Z",
    "target_2025_1m": "2025-02-01T00:00:00Z",
    "target_2025_3m": "2025-04-01T00:00:00Z",
    "target_2025_6m": "2025-07-01T00:00:00Z",
}


def fold_metric_row(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    model: str,
    horizon: int,
    heldout_location_id: int,
    heldout_metro: str,
    heldout_station: str,
    train_scope: str,
    train_rows: int,
    target_adaptation_rows: int,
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
    row["train_scope"] = train_scope
    row["train_rows"] = int(train_rows)
    row["target_adaptation_rows"] = int(target_adaptation_rows)
    return row


def target_window(
    usable: pd.DataFrame,
    location_id: int,
    start: str,
    end: str,
) -> pd.DataFrame:
    start_dt = pd.Timestamp(start, tz="UTC")
    end_dt = pd.Timestamp(end, tz="UTC")
    return usable[
        (usable["location_id"] == location_id)
        & (usable["datetime_utc"] >= start_dt)
        & (usable["datetime_utc"] < end_dt)
    ]


def evaluate_fold(
    usable: pd.DataFrame,
    features: list[str],
    target_col: str,
    horizon: int,
    heldout_location_id: int,
    heldout_metro: str,
    heldout_station: str,
    model_name: str,
    train_end: str,
    test_start: str,
    rf_trees: int,
) -> list[dict[str, object]]:
    source_train = usable[
        (usable["datetime_utc"] < pd.Timestamp(train_end, tz="UTC"))
        & (usable["location_id"] != heldout_location_id)
    ]
    target_2024_train = usable[
        (usable["datetime_utc"] < pd.Timestamp(train_end, tz="UTC"))
        & (usable["location_id"] == heldout_location_id)
    ]
    target_test = usable[
        (usable["datetime_utc"] >= pd.Timestamp(test_start, tz="UTC"))
        & (usable["location_id"] == heldout_location_id)
    ]
    if source_train.empty or target_2024_train.empty or target_test.empty:
        return []

    rows: list[dict[str, object]] = []
    y_test = target_test[target_col].to_numpy()
    rows.append(
        fold_metric_row(
            y_test,
            target_test["pm25_lag_0h"].to_numpy(),
            model="persistence",
            horizon=horizon,
            heldout_location_id=heldout_location_id,
            heldout_metro=heldout_metro,
            heldout_station=heldout_station,
            train_scope="none",
            train_rows=0,
            target_adaptation_rows=0,
        )
    )

    source_model = fit_model(model_name, source_train[features], source_train[target_col], rf_trees)
    rows.append(
        fold_metric_row(
            y_test,
            source_model.predict(target_test[features]),
            model=f"source_only_{model_name}",
            horizon=horizon,
            heldout_location_id=heldout_location_id,
            heldout_metro=heldout_metro,
            heldout_station=heldout_station,
            train_scope="source_metros_2024",
            train_rows=len(source_train),
            target_adaptation_rows=0,
        )
    )

    target_model = fit_model(model_name, target_2024_train[features], target_2024_train[target_col], rf_trees)
    rows.append(
        fold_metric_row(
            y_test,
            target_model.predict(target_test[features]),
            model=f"target_2024_only_{model_name}",
            horizon=horizon,
            heldout_location_id=heldout_location_id,
            heldout_metro=heldout_metro,
            heldout_station=heldout_station,
            train_scope="target_metro_2024",
            train_rows=len(target_2024_train),
            target_adaptation_rows=0,
        )
    )

    for window_name, window_end in WINDOWS.items():
        adaptation = target_window(usable, heldout_location_id, train_end, window_end)
        if adaptation.empty:
            continue
        adapted_train = pd.concat([source_train, adaptation], ignore_index=True)
        adapted_model = fit_model(model_name, adapted_train[features], adapted_train[target_col], rf_trees)
        rows.append(
            fold_metric_row(
                y_test,
                adapted_model.predict(target_test[features]),
                model=f"source_plus_{window_name}_{model_name}",
                horizon=horizon,
                heldout_location_id=heldout_location_id,
                heldout_metro=heldout_metro,
                heldout_station=heldout_station,
                train_scope=f"source_2024_plus_{window_name}",
                train_rows=len(adapted_train),
                target_adaptation_rows=len(adaptation),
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


def run_fewshot(args: argparse.Namespace) -> None:
    horizons = parse_int_list(args.horizons)
    roster = load_roster(args.roster)
    panel = read_panel(args.inputs)
    model_frame = build_model_frame(panel, horizons)
    model_frame["split"] = split_frame(model_frame, args.train_end, args.test_start)
    features = feature_columns()

    roster_ids = set(roster["location_id"].astype(int))
    model_frame = model_frame[model_frame["location_id"].isin(roster_ids)].copy()
    roster = roster[roster["location_id"].isin(model_frame["location_id"].unique())].copy()

    fold_rows: list[dict[str, object]] = []
    for horizon in horizons:
        target_col = f"target_pm25_{horizon}h"
        required = features + [target_col]
        usable = model_frame.dropna(subset=required).copy()
        for record in roster.sort_values("location_id").to_dict("records"):
            rows = evaluate_fold(
                usable=usable,
                features=features,
                target_col=target_col,
                horizon=horizon,
                heldout_location_id=int(record["location_id"]),
                heldout_metro=str(record["metro_key"]),
                heldout_station=str(record["name"]),
                model_name=args.model,
                train_end=args.train_end,
                test_start=args.test_start,
                rf_trees=args.rf_trees,
            )
            fold_rows.extend(rows)
            print(f"horizon={horizon} heldout={record['location_id']} rows={len(rows)}")

    fold_metrics = pd.DataFrame(fold_rows)
    if fold_metrics.empty:
        raise RuntimeError("No few-shot fold metrics were produced.")
    fold_metrics = add_skill_scores(fold_metrics)
    aggregate = aggregate_metrics(fold_metrics)

    fold_path = Path(args.fold_metrics_out)
    fold_path.parent.mkdir(parents=True, exist_ok=True)
    fold_metrics.to_csv(fold_path, index=False)

    aggregate_path = Path(args.aggregate_metrics_out)
    aggregate_path.parent.mkdir(parents=True, exist_ok=True)
    aggregate.to_csv(aggregate_path, index=False)

    summary = {
        "inputs": args.inputs,
        "roster": args.roster,
        "horizons": horizons,
        "model": args.model,
        "train_end": args.train_end,
        "test_start": args.test_start,
        "windows": WINDOWS,
        "folds": int(fold_metrics["heldout_location_id"].nunique()),
        "rows": int(len(fold_metrics)),
        "feature_columns": features,
        "interpretation": (
            "Few-shot models retrain HGB on source-metro 2024 rows plus target-metro "
            "2025 adaptation-window rows, then test on target-metro July-December 2025 rows."
        ),
    }
    summary_path = Path(args.summary_out)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(f"Wrote fold metrics to {fold_path}")
    print(f"Wrote aggregate metrics to {aggregate_path}")
    print(f"Wrote summary to {summary_path}")
    print(aggregate.sort_values(["horizon_hours", "mae"]).to_string(index=False))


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
    parser.add_argument("--horizons", default="1,6,24,48")
    parser.add_argument("--model", choices=["hist_gradient_boosting", "random_forest"], default="hist_gradient_boosting")
    parser.add_argument("--train-end", default="2025-01-01T00:00:00Z")
    parser.add_argument("--test-start", default="2025-07-01T00:00:00Z")
    parser.add_argument("--rf-trees", type=int, default=40)
    parser.add_argument("--fold-metrics-out", default="data/processed/us_metro_fewshot_fold_metrics.csv")
    parser.add_argument("--aggregate-metrics-out", default="data/processed/us_metro_fewshot_aggregate_metrics.csv")
    parser.add_argument("--summary-out", default="data/processed/us_metro_fewshot_summary.json")
    return parser.parse_args()


def main() -> None:
    run_fewshot(parse_args())


if __name__ == "__main__":
    main()
