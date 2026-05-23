"""Reviewer-requested major-revision experiments.

Adds:
- no-absolute-spatial HGB transfer control
- high-event weighted HGB control for 35 ug/m3 screening
- per-metro conformal coverage variability
- leave-metro-out LSTM sequence comparator
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

from run_us_metro_baselines import (
    add_skill_scores,
    build_model_frame,
    feature_columns,
    metric_row,
    read_panel,
)
from run_us_metro_event_uncertainty import BEST_ADAPTATION_END, event_metrics
from run_us_metro_fewshot_adaptation import target_window
from run_us_metro_transfer_baseline import aggregate_metrics, load_roster, parse_int_list


SPATIAL_COLUMNS = {"location_id", "lat", "lon"}
HISTORY_SEQUENCE = ["pm25_lag_48h", "pm25_lag_24h", "pm25_lag_12h", "pm25_lag_6h", "pm25_lag_3h", "pm25_lag_2h", "pm25_lag_1h", "pm25_lag_0h"]
CONTEXT_COLUMNS = [
    "hour_sin",
    "hour_cos",
    "dow_sin",
    "dow_cos",
    "month_sin",
    "month_cos",
    "is_weekend",
    "dayofyear",
    "T2M",
    "RH2M",
    "WS2M",
    "WD2M",
    "PRECTOTCORR",
    "PS",
]


class LSTMRegressor(nn.Module):
    def __init__(self, context_size: int, hidden_size: int = 24):
        super().__init__()
        self.lstm = nn.LSTM(input_size=1, hidden_size=hidden_size, batch_first=True)
        self.head = nn.Sequential(
            nn.Linear(hidden_size + context_size, 32),
            nn.ReLU(),
            nn.Linear(32, 1),
        )

    def forward(self, history: torch.Tensor, context: torch.Tensor) -> torch.Tensor:
        _, (hidden, _) = self.lstm(history)
        features = torch.cat([hidden[-1], context], dim=1)
        return self.head(features).squeeze(1)


def fit_hgb(x_train: pd.DataFrame, y_train: pd.Series, sample_weight: np.ndarray | None = None) -> HistGradientBoostingRegressor:
    model = HistGradientBoostingRegressor(
        loss="squared_error",
        learning_rate=0.06,
        max_iter=220,
        max_leaf_nodes=31,
        l2_regularization=0.01,
        random_state=42,
    )
    model.fit(x_train, y_train, sample_weight=sample_weight)
    return model


def fold_metric_row(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    model: str,
    horizon: int,
    location_id: int,
    metro: str,
    station: str,
    train_scope: str,
    train_rows: int,
) -> dict[str, object]:
    row = metric_row(y_true, y_pred, model=model, horizon=horizon, split="test", location_id=location_id)
    row["heldout_location_id"] = location_id
    row["heldout_metro"] = metro
    row["heldout_station"] = station
    row["train_scope"] = train_scope
    row["train_rows"] = int(train_rows)
    return row


def event_weighted_sample_weight(y: pd.Series, threshold: float, multiplier: float) -> np.ndarray:
    event = y.to_numpy() >= threshold
    weights = np.ones(len(y), dtype=float)
    weights[event] = multiplier
    return weights


def train_lstm_predict(
    train: pd.DataFrame,
    test: pd.DataFrame,
    target_col: str,
    seed: int,
    max_train_rows: int,
    epochs: int,
    batch_size: int,
) -> np.ndarray:
    rng = np.random.default_rng(seed)
    if len(train) > max_train_rows:
        train = train.iloc[rng.choice(len(train), size=max_train_rows, replace=False)].copy()

    hist_scaler = StandardScaler()
    context_scaler = StandardScaler()
    y_scaler = StandardScaler()

    x_hist_train = hist_scaler.fit_transform(train[HISTORY_SEQUENCE]).reshape(-1, len(HISTORY_SEQUENCE), 1)
    x_context_train = context_scaler.fit_transform(train[CONTEXT_COLUMNS])
    y_train = y_scaler.fit_transform(train[[target_col]]).ravel()

    x_hist_test = hist_scaler.transform(test[HISTORY_SEQUENCE]).reshape(-1, len(HISTORY_SEQUENCE), 1)
    x_context_test = context_scaler.transform(test[CONTEXT_COLUMNS])

    torch.manual_seed(seed)
    model = LSTMRegressor(context_size=len(CONTEXT_COLUMNS))
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.002, weight_decay=1e-4)
    loss_fn = nn.L1Loss()
    dataset = TensorDataset(
        torch.tensor(x_hist_train, dtype=torch.float32),
        torch.tensor(x_context_train, dtype=torch.float32),
        torch.tensor(y_train, dtype=torch.float32),
    )
    loader = DataLoader(dataset, batch_size=batch_size, shuffle=True)
    model.train()
    for _ in range(epochs):
        for hist_batch, context_batch, y_batch in loader:
            optimizer.zero_grad()
            loss = loss_fn(model(hist_batch, context_batch), y_batch)
            loss.backward()
            optimizer.step()

    model.eval()
    preds = []
    with torch.no_grad():
        for start in range(0, len(test), batch_size * 4):
            stop = start + batch_size * 4
            pred = model(
                torch.tensor(x_hist_test[start:stop], dtype=torch.float32),
                torch.tensor(x_context_test[start:stop], dtype=torch.float32),
            ).cpu().numpy()
            preds.append(pred)
    scaled = np.concatenate(preds)
    return y_scaler.inverse_transform(scaled.reshape(-1, 1)).ravel()


def run_revision(args: argparse.Namespace) -> None:
    horizons = parse_int_list(args.horizons)
    roster = load_roster(args.roster)
    panel = read_panel(args.inputs)
    model_frame = build_model_frame(panel, horizons)
    roster_ids = set(roster["location_id"].astype(int))
    model_frame = model_frame[model_frame["location_id"].isin(roster_ids)].copy()
    roster = roster[roster["location_id"].isin(model_frame["location_id"].unique())].copy()

    full_features = feature_columns()
    no_spatial_features = [feature for feature in full_features if feature not in SPATIAL_COLUMNS]
    train_end = pd.Timestamp(args.train_end, tz="UTC")
    test_start = pd.Timestamp(args.test_start, tz="UTC")

    transfer_rows: list[dict[str, object]] = []
    event_rows: list[dict[str, object]] = []
    pooled_event_predictions: list[pd.DataFrame] = []
    lstm_rows: list[dict[str, object]] = []

    for horizon in horizons:
        target_col = f"target_pm25_{horizon}h"
        usable = model_frame.dropna(subset=full_features + [target_col]).copy()
        for record in roster.sort_values("location_id").to_dict("records"):
            heldout = int(record["location_id"])
            metro = str(record["metro_key"])
            station = str(record["name"])
            source_train = usable[(usable["datetime_utc"] < train_end) & (usable["location_id"] != heldout)]
            target_test = usable[(usable["datetime_utc"] >= test_start) & (usable["location_id"] == heldout)]
            if source_train.empty or target_test.empty:
                continue
            y_test = target_test[target_col].to_numpy()
            persistence_pred = target_test["pm25_lag_0h"].to_numpy()
            transfer_rows.append(
                fold_metric_row(y_test, persistence_pred, "persistence", horizon, heldout, metro, station, "none", 0)
            )

            full_source = fit_hgb(source_train[full_features], source_train[target_col])
            pred_full_source = full_source.predict(target_test[full_features])
            transfer_rows.append(
                fold_metric_row(y_test, pred_full_source, "source_only_hgb_full_spatial", horizon, heldout, metro, station, "source_metros_2024_full_spatial", len(source_train))
            )

            no_spatial = fit_hgb(source_train[no_spatial_features], source_train[target_col])
            pred_no_spatial = no_spatial.predict(target_test[no_spatial_features])
            transfer_rows.append(
                fold_metric_row(y_test, pred_no_spatial, "source_only_hgb_no_absolute_spatial", horizon, heldout, metro, station, "source_metros_2024_no_absolute_spatial", len(source_train))
            )

            adaptation_end = BEST_ADAPTATION_END.get(horizon, args.test_start)
            adaptation = target_window(usable, heldout, args.train_end, adaptation_end)
            weighted_train = pd.concat([source_train, adaptation], ignore_index=True)
            unweighted_adapted = fit_hgb(weighted_train[full_features], weighted_train[target_col])
            pred_unweighted = unweighted_adapted.predict(target_test[full_features])
            transfer_rows.append(
                fold_metric_row(y_test, pred_unweighted, "source_plus_target_unweighted_hgb", horizon, heldout, metro, station, "source_2024_plus_target_window_unweighted", len(weighted_train))
            )
            weights = event_weighted_sample_weight(weighted_train[target_col], args.event_threshold, args.event_weight_multiplier)
            weighted = fit_hgb(weighted_train[full_features], weighted_train[target_col], sample_weight=weights)
            pred_weighted = weighted.predict(target_test[full_features])
            transfer_rows.append(
                fold_metric_row(y_test, pred_weighted, "source_plus_target_event_weighted_hgb", horizon, heldout, metro, station, "source_2024_plus_target_window_event_weighted", len(weighted_train))
            )
            for threshold in [args.event_threshold]:
                event_rows.append(
                    event_metrics(y_test, pred_unweighted, threshold, "source_plus_target_unweighted_hgb", horizon, heldout, metro)
                )
                event_rows.append(
                    event_metrics(y_test, pred_weighted, threshold, "source_plus_target_event_weighted_hgb", horizon, heldout, metro)
                )
                pooled_event_predictions.append(
                    pd.DataFrame(
                        {
                            "model": "source_plus_target_unweighted_hgb",
                            "horizon_hours": horizon,
                            "threshold_pm25": threshold,
                            "y_true": y_test,
                            "score": pred_unweighted,
                        }
                    )
                )
                pooled_event_predictions.append(
                    pd.DataFrame(
                        {
                            "model": "source_plus_target_event_weighted_hgb",
                            "horizon_hours": horizon,
                            "threshold_pm25": threshold,
                            "y_true": y_test,
                            "score": pred_weighted,
                        }
                    )
                )

            if args.run_lstm:
                try:
                    lstm_pred = train_lstm_predict(
                        train=source_train,
                        test=target_test,
                        target_col=target_col,
                        seed=args.seed + horizon * 1000 + heldout,
                        max_train_rows=args.lstm_max_train_rows,
                        epochs=args.lstm_epochs,
                        batch_size=args.lstm_batch_size,
                    )
                    lstm_rows.append(
                        fold_metric_row(y_test, lstm_pred, "source_only_lstm_sequence", horizon, heldout, metro, station, f"source_metros_2024_lstm_capped_{args.lstm_max_train_rows}", min(len(source_train), args.lstm_max_train_rows))
                    )
                except Exception as exc:
                    print(f"LSTM fold failed horizon={horizon} heldout={heldout}: {exc}")
            print(f"horizon={horizon} heldout={heldout} revision controls complete")

    transfer_frame = pd.DataFrame(transfer_rows)
    if lstm_rows:
        lstm_frame = pd.DataFrame(lstm_rows)
        combined = pd.concat([transfer_frame, lstm_frame], ignore_index=True)
    else:
        lstm_frame = pd.DataFrame()
        combined = transfer_frame
    combined = add_skill_scores(combined)
    aggregate = aggregate_metrics(combined)
    event_frame = pd.DataFrame(event_rows)
    event_aggregate = (
        event_frame.groupby(["model", "horizon_hours", "threshold_pm25"], as_index=False)
        .apply(lambda group: event_metrics(group["tp"].to_numpy() * 0, group["tp"].to_numpy() * 0, args.event_threshold, "placeholder", int(group.name[1])), include_groups=False)
        if False else pd.DataFrame()
    )

    pooled_event_rows = []
    if pooled_event_predictions:
        pooled_events = pd.concat(pooled_event_predictions, ignore_index=True)
        for (model, horizon, threshold), group in pooled_events.groupby(["model", "horizon_hours", "threshold_pm25"]):
            pooled_event_rows.append(
                event_metrics(
                    group["y_true"].to_numpy(),
                    group["score"].to_numpy(),
                    threshold=float(threshold),
                    model=str(model),
                    horizon=int(horizon),
                )
            )
    event_aggregate = pd.DataFrame(pooled_event_rows)

    interval_fold = pd.read_csv(args.interval_fold)
    interval_variability = (
        interval_fold.groupby(["model", "horizon_hours"], as_index=False)
        .agg(
            coverage_mean=("coverage", "mean"),
            coverage_std=("coverage", "std"),
            coverage_min=("coverage", "min"),
            coverage_max=("coverage", "max"),
            folds=("heldout_location_id", "nunique"),
        )
    )

    outputs = {
        Path(args.fold_out): combined,
        Path(args.aggregate_out): aggregate,
        Path(args.event_fold_out): event_frame,
        Path(args.event_aggregate_out): event_aggregate,
        Path(args.interval_variability_out): interval_variability,
    }
    for path, frame in outputs.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        frame.to_csv(path, index=False)

    summary = {
        "horizons": horizons,
        "features_full": full_features,
        "features_no_absolute_spatial": no_spatial_features,
        "event_threshold": args.event_threshold,
        "event_weight_multiplier": args.event_weight_multiplier,
        "run_lstm": args.run_lstm,
        "lstm_max_train_rows": args.lstm_max_train_rows,
        "lstm_epochs": args.lstm_epochs,
        "lstm_sequence": HISTORY_SEQUENCE,
        "lstm_context": CONTEXT_COLUMNS,
        "outputs": {str(path): len(frame) for path, frame in outputs.items()},
    }
    summary_path = Path(args.summary_out)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print("Revision aggregate metrics")
    print(aggregate.sort_values(["horizon_hours", "mae"]).to_string(index=False))
    if not event_aggregate.empty:
        print("Event-weighted aggregate")
        print(event_aggregate.sort_values(["horizon_hours"]).to_string(index=False))
    print(f"Wrote summary to {summary_path}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", nargs="+", default=["data/processed/us_metro_pm25_weather_2024.csv", "data/processed/us_metro_pm25_weather_2025.csv"])
    parser.add_argument("--roster", default="data/processed/us_metro_roster_2024_2025.csv")
    parser.add_argument("--horizons", default="6,24,48")
    parser.add_argument("--train-end", default="2025-01-01T00:00:00Z")
    parser.add_argument("--test-start", default="2025-07-01T00:00:00Z")
    parser.add_argument("--event-threshold", type=float, default=35.0)
    parser.add_argument("--event-weight-multiplier", type=float, default=20.0)
    parser.add_argument("--run-lstm", action="store_true")
    parser.add_argument("--lstm-max-train-rows", type=int, default=25000)
    parser.add_argument("--lstm-epochs", type=int, default=2)
    parser.add_argument("--lstm-batch-size", type=int, default=512)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--interval-fold", default="data/processed/us_metro_interval_fold_metrics.csv")
    parser.add_argument("--fold-out", default="data/processed/reviewer_revision_fold_metrics.csv")
    parser.add_argument("--aggregate-out", default="data/processed/reviewer_revision_aggregate_metrics.csv")
    parser.add_argument("--event-fold-out", default="data/processed/reviewer_revision_event_weighted_fold_metrics.csv")
    parser.add_argument("--event-aggregate-out", default="data/processed/reviewer_revision_event_weighted_aggregate_metrics.csv")
    parser.add_argument("--interval-variability-out", default="data/processed/reviewer_revision_interval_coverage_variability.csv")
    parser.add_argument("--summary-out", default="data/processed/reviewer_revision_experiments_summary.json")
    return parser.parse_args()


def main() -> None:
    run_revision(parse_args())


if __name__ == "__main__":
    main()
