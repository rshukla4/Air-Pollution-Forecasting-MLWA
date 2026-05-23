"""Run leave-metro-out transfer baselines for the US PM2.5 panel."""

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
    fit_hist_gradient_boosting,
    fit_random_forest,
    metric_row,
    read_panel,
    split_frame,
)


def load_roster(path: str) -> pd.DataFrame:
    roster = pd.read_csv(path)
    required = {"location_id", "metro_key", "name"}
    missing = required.difference(roster.columns)
    if missing:
        raise ValueError(f"Roster is missing required columns: {sorted(missing)}")
    return roster[["location_id", "metro_key", "name"]].copy()


def parse_int_list(value: str) -> list[int]:
    return [int(part.strip()) for part in value.split(",") if part.strip()]


def fit_model(model_name: str, x_train: pd.DataFrame, y_train: pd.Series, rf_trees: int):
    if model_name == "hist_gradient_boosting":
        return fit_hist_gradient_boosting(x_train, y_train)
    if model_name == "random_forest":
        return fit_random_forest(x_train, y_train, rf_trees)
    raise ValueError(f"Unsupported model for transfer experiment: {model_name}")


def evaluate_fold(
    usable: pd.DataFrame,
    features: list[str],
    target_col: str,
    horizon: int,
    heldout_location_id: int,
    heldout_metro: str,
    heldout_station: str,
    model_name: str,
    rf_trees: int,
) -> list[dict[str, object]]:
    source_train = usable[
        (usable["split"] == "train")
        & (usable["location_id"] != heldout_location_id)
    ]
    target_train = usable[
        (usable["split"] == "train")
        & (usable["location_id"] == heldout_location_id)
    ]
    target_test = usable[
        (usable["split"] == "test")
        & (usable["location_id"] == heldout_location_id)
    ]
    if source_train.empty or target_train.empty or target_test.empty:
        return []

    rows: list[dict[str, object]] = []
    y_test = target_test[target_col].to_numpy()
    persistence_pred = target_test["pm25_lag_0h"].to_numpy()
    rows.append(
        fold_metric_row(
            y_test,
            persistence_pred,
            model="persistence",
            horizon=horizon,
            heldout_location_id=heldout_location_id,
            heldout_metro=heldout_metro,
            heldout_station=heldout_station,
            train_scope="none",
            train_rows=0,
        )
    )

    source_model = fit_model(model_name, source_train[features], source_train[target_col], rf_trees)
    source_pred = source_model.predict(target_test[features])
    rows.append(
        fold_metric_row(
            y_test,
            source_pred,
            model=f"source_only_{model_name}",
            horizon=horizon,
            heldout_location_id=heldout_location_id,
            heldout_metro=heldout_metro,
            heldout_station=heldout_station,
            train_scope="source_metros_2024",
            train_rows=len(source_train),
        )
    )

    target_model = fit_model(model_name, target_train[features], target_train[target_col], rf_trees)
    target_pred = target_model.predict(target_test[features])
    rows.append(
        fold_metric_row(
            y_test,
            target_pred,
            model=f"target_only_{model_name}",
            horizon=horizon,
            heldout_location_id=heldout_location_id,
            heldout_metro=heldout_metro,
            heldout_station=heldout_station,
            train_scope="target_metro_2024",
            train_rows=len(target_train),
        )
    )
    return rows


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
    return row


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
                "mae": float(np.average(group["mae"], weights=group["n"])),
                "rmse": float(np.sqrt(np.average(group["rmse"] ** 2, weights=group["n"]))),
                "smape": float(np.average(group["smape"], weights=group["n"])),
                "r2": float(np.average(group["r2"], weights=group["n"])),
                "location_id": np.nan,
            }
        )
    return add_skill_scores(pd.DataFrame(rows))


def run_transfer(args: argparse.Namespace) -> None:
    horizons = parse_int_list(args.horizons)
    roster = load_roster(args.roster)
    panel = read_panel(args.inputs)
    model_frame = build_model_frame(panel, horizons)
    features = feature_columns()
    model_frame["split"] = split_frame(model_frame, args.train_end, args.validation_end)

    roster_ids = set(roster["location_id"].astype(int))
    model_frame = model_frame[model_frame["location_id"].isin(roster_ids)].copy()
    roster = roster[roster["location_id"].isin(model_frame["location_id"].unique())].copy()

    fold_rows: list[dict[str, object]] = []
    for horizon in horizons:
        target_col = f"target_pm25_{horizon}h"
        required = features + [target_col, "split"]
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
                rf_trees=args.rf_trees,
            )
            fold_rows.extend(rows)
            print(f"horizon={horizon} heldout={record['location_id']} rows={len(rows)}")

    fold_metrics = pd.DataFrame(fold_rows)
    if fold_metrics.empty:
        raise RuntimeError("No transfer fold metrics were produced.")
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
        "validation_end": args.validation_end,
        "folds": int(fold_metrics["heldout_location_id"].nunique()),
        "rows": int(len(fold_metrics)),
        "feature_columns": features,
        "interpretation": (
            "source_only trains on 2024 rows from all non-held-out metros; "
            "target_only trains on 2024 rows from the held-out metro; "
            "both are tested on the held-out metro in July-December 2025."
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
    parser.add_argument("--validation-end", default="2025-07-01T00:00:00Z")
    parser.add_argument("--rf-trees", type=int, default=40)
    parser.add_argument("--fold-metrics-out", default="data/processed/us_metro_transfer_fold_metrics.csv")
    parser.add_argument("--aggregate-metrics-out", default="data/processed/us_metro_transfer_aggregate_metrics.csv")
    parser.add_argument("--summary-out", default="data/processed/us_metro_transfer_summary.json")
    return parser.parse_args()


def main() -> None:
    run_transfer(parse_args())


if __name__ == "__main__":
    main()
