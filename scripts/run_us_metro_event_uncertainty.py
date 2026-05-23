"""Evaluate exceedance events and conformal intervals for US metro PM2.5 models."""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import (
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)

from run_us_metro_baselines import build_model_frame, feature_columns, read_panel
from run_us_metro_fewshot_adaptation import target_window
from run_us_metro_transfer_baseline import fit_model, load_roster, parse_int_list


BEST_ADAPTATION_END = {
    1: "2025-07-01T00:00:00Z",
    6: "2025-07-01T00:00:00Z",
    24: "2025-04-01T00:00:00Z",
    48: "2025-07-01T00:00:00Z",
}


def conformal_quantile(abs_residuals: np.ndarray, alpha: float) -> float:
    if len(abs_residuals) == 0:
        return float("nan")
    n = len(abs_residuals)
    q_level = min(1.0, np.ceil((n + 1) * (1 - alpha)) / n)
    return float(np.quantile(abs_residuals, q_level, method="higher"))


def interval_metrics(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    qhat: float,
    model: str,
    horizon: int,
    heldout_location_id: int,
    heldout_metro: str,
    calibration_rows: int,
) -> dict[str, object]:
    lower = y_pred - qhat
    upper = y_pred + qhat
    coverage = (y_true >= lower) & (y_true <= upper)
    return {
        "model": model,
        "horizon_hours": horizon,
        "heldout_location_id": heldout_location_id,
        "heldout_metro": heldout_metro,
        "n": int(len(y_true)),
        "calibration_rows": int(calibration_rows),
        "alpha": 0.10,
        "qhat": qhat,
        "coverage": float(np.mean(coverage)),
        "mean_interval_width": float(np.mean(upper - lower)),
    }


def event_metrics(
    y_true_pm25: np.ndarray,
    score_pm25: np.ndarray,
    threshold: float,
    model: str,
    horizon: int,
    heldout_location_id: int | None = None,
    heldout_metro: str | None = None,
) -> dict[str, object]:
    y_event = y_true_pm25 >= threshold
    y_pred_event = score_pm25 >= threshold
    positives = int(np.sum(y_event))
    negatives = int(len(y_event) - positives)

    if positives and negatives:
        auroc = float(roc_auc_score(y_event, score_pm25))
        auprc = float(average_precision_score(y_event, score_pm25))
        fpr, tpr, _ = roc_curve(y_event, score_pm25)
        recall_at_fpr_10 = float(np.max(tpr[fpr <= 0.10])) if np.any(fpr <= 0.10) else float("nan")
    else:
        auroc = float("nan")
        auprc = float("nan")
        recall_at_fpr_10 = float("nan")

    tn, fp, fn, tp = confusion_matrix(y_event, y_pred_event, labels=[False, True]).ravel()
    row: dict[str, object] = {
        "model": model,
        "horizon_hours": horizon,
        "threshold_pm25": threshold,
        "n": int(len(y_event)),
        "positives": positives,
        "prevalence": float(np.mean(y_event)),
        "auroc": auroc,
        "auprc": auprc,
        "precision_at_pm25_threshold": float(precision_score(y_event, y_pred_event, zero_division=0)),
        "recall_at_pm25_threshold": float(recall_score(y_event, y_pred_event, zero_division=0)),
        "f1_at_pm25_threshold": float(f1_score(y_event, y_pred_event, zero_division=0)),
        "recall_at_fpr_10": recall_at_fpr_10,
        "tn": int(tn),
        "fp": int(fp),
        "fn": int(fn),
        "tp": int(tp),
    }
    if heldout_location_id is not None:
        row["heldout_location_id"] = int(heldout_location_id)
    if heldout_metro is not None:
        row["heldout_metro"] = heldout_metro
    return row


def aggregate_interval_metrics(interval_frame: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (model, horizon), group in interval_frame.groupby(["model", "horizon_hours"]):
        rows.append(
            {
                "model": model,
                "horizon_hours": horizon,
                "n": int(group["n"].sum()),
                "folds": int(group["heldout_location_id"].nunique()),
                "calibration_rows": int(group["calibration_rows"].sum()),
                "alpha": 0.10,
                "coverage": float(np.average(group["coverage"], weights=group["n"])),
                "mean_interval_width": float(np.average(group["mean_interval_width"], weights=group["n"])),
                "median_qhat": float(group["qhat"].median()),
            }
        )
    return pd.DataFrame(rows)


def evaluate_fold_models(
    usable: pd.DataFrame,
    features: list[str],
    target_col: str,
    horizon: int,
    record: dict[str, object],
    args: argparse.Namespace,
) -> tuple[list[dict[str, object]], list[dict[str, object]], dict[tuple[str, int], list[pd.DataFrame]]]:
    heldout_location_id = int(record["location_id"])
    heldout_metro = str(record["metro_key"])
    train_end = pd.Timestamp(args.train_end, tz="UTC")
    test_start = pd.Timestamp(args.test_start, tz="UTC")

    source_train = usable[
        (usable["datetime_utc"] < train_end)
        & (usable["location_id"] != heldout_location_id)
    ]
    target_2024_train = usable[
        (usable["datetime_utc"] < train_end)
        & (usable["location_id"] == heldout_location_id)
    ]
    source_calibration = usable[
        (usable["datetime_utc"] >= train_end)
        & (usable["datetime_utc"] < test_start)
        & (usable["location_id"] != heldout_location_id)
    ]
    target_test = usable[
        (usable["datetime_utc"] >= test_start)
        & (usable["location_id"] == heldout_location_id)
    ]
    if source_train.empty or source_calibration.empty or target_test.empty:
        return [], [], {}

    models: dict[str, np.ndarray] = {
        "persistence": target_test["pm25_lag_0h"].to_numpy(),
    }
    calibration_predictions: dict[str, np.ndarray] = {
        "persistence": source_calibration["pm25_lag_0h"].to_numpy(),
    }

    source_model = fit_model(args.model, source_train[features], source_train[target_col], args.rf_trees)
    models[f"source_only_{args.model}"] = source_model.predict(target_test[features])
    calibration_predictions[f"source_only_{args.model}"] = source_model.predict(source_calibration[features])

    target_model = fit_model(args.model, target_2024_train[features], target_2024_train[target_col], args.rf_trees)
    models[f"target_2024_only_{args.model}"] = target_model.predict(target_test[features])
    calibration_predictions[f"target_2024_only_{args.model}"] = target_model.predict(source_calibration[features])

    adaptation_end = BEST_ADAPTATION_END[horizon]
    adaptation = target_window(usable, heldout_location_id, args.train_end, adaptation_end)
    adapted_train = pd.concat([source_train, adaptation], ignore_index=True)
    adapted_model = fit_model(args.model, adapted_train[features], adapted_train[target_col], args.rf_trees)
    adapted_name = f"source_plus_best_fewshot_{args.model}"
    models[adapted_name] = adapted_model.predict(target_test[features])
    calibration_predictions[adapted_name] = adapted_model.predict(source_calibration[features])

    y_test = target_test[target_col].to_numpy()
    y_cal = source_calibration[target_col].to_numpy()
    event_rows: list[dict[str, object]] = []
    interval_rows: list[dict[str, object]] = []
    pooled: dict[tuple[str, int], list[pd.DataFrame]] = defaultdict(list)

    for model_name, predictions in models.items():
        calibration_pred = calibration_predictions[model_name]
        qhat = conformal_quantile(np.abs(y_cal - calibration_pred), args.alpha)
        interval_rows.append(
            interval_metrics(
                y_test,
                predictions,
                qhat,
                model=model_name,
                horizon=horizon,
                heldout_location_id=heldout_location_id,
                heldout_metro=heldout_metro,
                calibration_rows=len(source_calibration),
            )
        )
        pooled[(model_name, horizon)].append(
            pd.DataFrame({"y_true": y_test, "score": predictions})
        )
        for threshold in args.thresholds:
            event_rows.append(
                event_metrics(
                    y_test,
                    predictions,
                    threshold=threshold,
                    model=model_name,
                    horizon=horizon,
                    heldout_location_id=heldout_location_id,
                    heldout_metro=heldout_metro,
                )
            )
    return event_rows, interval_rows, pooled


def run_event_uncertainty(args: argparse.Namespace) -> None:
    horizons = parse_int_list(args.horizons)
    args.thresholds = [float(part) for part in args.thresholds.split(",") if part.strip()]
    roster = load_roster(args.roster)
    if args.max_folds:
        roster = roster.sort_values("location_id").head(args.max_folds)
    panel = read_panel(args.inputs)
    model_frame = build_model_frame(panel, horizons)
    features = feature_columns()

    roster_ids = set(roster["location_id"].astype(int))
    model_frame = model_frame[model_frame["location_id"].isin(roster_ids)].copy()
    roster = roster[roster["location_id"].isin(model_frame["location_id"].unique())].copy()

    fold_event_rows: list[dict[str, object]] = []
    fold_interval_rows: list[dict[str, object]] = []
    pooled_predictions: dict[tuple[str, int], list[pd.DataFrame]] = defaultdict(list)

    for horizon in horizons:
        target_col = f"target_pm25_{horizon}h"
        usable = model_frame.dropna(subset=features + [target_col]).copy()
        for record in roster.sort_values("location_id").to_dict("records"):
            event_rows, interval_rows, pooled = evaluate_fold_models(
                usable, features, target_col, horizon, record, args
            )
            fold_event_rows.extend(event_rows)
            fold_interval_rows.extend(interval_rows)
            for key, frames in pooled.items():
                pooled_predictions[key].extend(frames)
            print(f"horizon={horizon} heldout={record['location_id']} events={len(event_rows)} intervals={len(interval_rows)}")

    fold_events = pd.DataFrame(fold_event_rows)
    fold_intervals = pd.DataFrame(fold_interval_rows)
    if fold_events.empty or fold_intervals.empty:
        raise RuntimeError("No event or interval metrics were produced.")

    aggregate_event_rows = []
    for (model_name, horizon), frames in pooled_predictions.items():
        pooled = pd.concat(frames, ignore_index=True)
        for threshold in args.thresholds:
            aggregate_event_rows.append(
                event_metrics(
                    pooled["y_true"].to_numpy(),
                    pooled["score"].to_numpy(),
                    threshold=threshold,
                    model=model_name,
                    horizon=horizon,
                )
            )
    aggregate_events = pd.DataFrame(aggregate_event_rows)
    aggregate_intervals = aggregate_interval_metrics(fold_intervals)

    out_paths = {
        "fold_event": Path(args.fold_event_out),
        "aggregate_event": Path(args.aggregate_event_out),
        "fold_interval": Path(args.fold_interval_out),
        "aggregate_interval": Path(args.aggregate_interval_out),
        "summary": Path(args.summary_out),
    }
    for path in out_paths.values():
        path.parent.mkdir(parents=True, exist_ok=True)

    fold_events.to_csv(out_paths["fold_event"], index=False)
    aggregate_events.to_csv(out_paths["aggregate_event"], index=False)
    fold_intervals.to_csv(out_paths["fold_interval"], index=False)
    aggregate_intervals.to_csv(out_paths["aggregate_interval"], index=False)

    summary = {
        "inputs": args.inputs,
        "roster": args.roster,
        "horizons": horizons,
        "thresholds": args.thresholds,
        "model": args.model,
        "alpha": args.alpha,
        "train_end": args.train_end,
        "test_start": args.test_start,
        "folds": int(fold_intervals["heldout_location_id"].nunique()),
        "event_rows": int(len(fold_events)),
        "interval_rows": int(len(fold_intervals)),
        "conformal_calibration": "source metros from 2025-01-01 to 2025-07-01, excluding the held-out target metro",
        "best_adaptation_end_by_horizon": BEST_ADAPTATION_END,
    }
    out_paths["summary"].write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(f"Wrote fold events to {out_paths['fold_event']}")
    print(f"Wrote aggregate events to {out_paths['aggregate_event']}")
    print(f"Wrote fold intervals to {out_paths['fold_interval']}")
    print(f"Wrote aggregate intervals to {out_paths['aggregate_interval']}")
    print(f"Wrote summary to {out_paths['summary']}")
    print(aggregate_events.sort_values(["horizon_hours", "threshold_pm25", "auprc"], ascending=[True, True, False]).to_string(index=False))
    print(aggregate_intervals.sort_values(["horizon_hours", "coverage"], ascending=[True, False]).to_string(index=False))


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
    parser.add_argument("--thresholds", default="12,35")
    parser.add_argument("--model", choices=["hist_gradient_boosting", "random_forest"], default="hist_gradient_boosting")
    parser.add_argument("--train-end", default="2025-01-01T00:00:00Z")
    parser.add_argument("--test-start", default="2025-07-01T00:00:00Z")
    parser.add_argument("--alpha", type=float, default=0.10)
    parser.add_argument("--rf-trees", type=int, default=40)
    parser.add_argument("--max-folds", type=int, default=0)
    parser.add_argument("--fold-event-out", default="data/processed/us_metro_event_fold_metrics.csv")
    parser.add_argument("--aggregate-event-out", default="data/processed/us_metro_event_aggregate_metrics.csv")
    parser.add_argument("--fold-interval-out", default="data/processed/us_metro_interval_fold_metrics.csv")
    parser.add_argument("--aggregate-interval-out", default="data/processed/us_metro_interval_aggregate_metrics.csv")
    parser.add_argument("--summary-out", default="data/processed/us_metro_event_uncertainty_summary.json")
    return parser.parse_args()


def main() -> None:
    run_event_uncertainty(parse_args())


if __name__ == "__main__":
    main()
