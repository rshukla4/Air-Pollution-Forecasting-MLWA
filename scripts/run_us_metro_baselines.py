"""Run first-pass PM2.5 forecasting baselines for the US metro panel."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Callable

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


WEATHER_FEATURES = ["T2M", "RH2M", "WS2M", "WD2M", "PRECTOTCORR", "PS"]
LAGS = [0, 1, 2, 3, 6, 12, 24, 48]
ROLLING_WINDOWS = [3, 6, 24]
DEFAULT_HORIZONS = [1, 6, 24, 48]


def read_panel(paths: list[str]) -> pd.DataFrame:
    frames = []
    columns = [
        "location_id",
        "lat",
        "lon",
        "datetime_utc",
        "pm25_ug_m3",
        *WEATHER_FEATURES,
    ]
    for path in paths:
        frame = pd.read_csv(path, usecols=columns)
        frames.append(frame)
    panel = pd.concat(frames, ignore_index=True)
    panel["datetime_utc"] = pd.to_datetime(panel["datetime_utc"], utc=True)
    panel = panel.sort_values(["location_id", "datetime_utc"])
    return panel


def hourly_reindex(group: pd.DataFrame) -> pd.DataFrame:
    location_id = int(group.name)
    group = group.set_index("datetime_utc").sort_index()
    full_index = pd.date_range(group.index.min(), group.index.max(), freq="h", tz="UTC")
    group = group.reindex(full_index)
    group.index.name = "datetime_utc"
    group["location_id"] = location_id
    group[["lat", "lon"]] = group[["lat", "lon"]].ffill().bfill()
    return group.reset_index()


def add_time_features(frame: pd.DataFrame) -> pd.DataFrame:
    dt = frame["datetime_utc"]
    frame["hour"] = dt.dt.hour
    frame["dayofweek"] = dt.dt.dayofweek
    frame["month"] = dt.dt.month
    frame["dayofyear"] = dt.dt.dayofyear
    frame["is_weekend"] = (frame["dayofweek"] >= 5).astype(int)

    frame["hour_sin"] = np.sin(2 * np.pi * frame["hour"] / 24)
    frame["hour_cos"] = np.cos(2 * np.pi * frame["hour"] / 24)
    frame["dow_sin"] = np.sin(2 * np.pi * frame["dayofweek"] / 7)
    frame["dow_cos"] = np.cos(2 * np.pi * frame["dayofweek"] / 7)
    frame["month_sin"] = np.sin(2 * np.pi * frame["month"] / 12)
    frame["month_cos"] = np.cos(2 * np.pi * frame["month"] / 12)
    return frame


def add_pm25_history(frame: pd.DataFrame) -> pd.DataFrame:
    grouped = frame.groupby("location_id", group_keys=False)
    for lag in LAGS:
        frame[f"pm25_lag_{lag}h"] = grouped["pm25_ug_m3"].shift(lag)
    for window in ROLLING_WINDOWS:
        frame[f"pm25_roll_mean_{window}h"] = grouped["pm25_ug_m3"].transform(
            lambda values: values.rolling(window=window, min_periods=window).mean()
        )
        frame[f"pm25_roll_std_{window}h"] = grouped["pm25_ug_m3"].transform(
            lambda values: values.rolling(window=window, min_periods=window).std()
        )
    return frame


def add_targets(frame: pd.DataFrame, horizons: list[int]) -> pd.DataFrame:
    grouped = frame.groupby("location_id", group_keys=False)
    for horizon in horizons:
        frame[f"target_pm25_{horizon}h"] = grouped["pm25_ug_m3"].shift(-horizon)
    return frame


def build_model_frame(panel: pd.DataFrame, horizons: list[int]) -> pd.DataFrame:
    reindexed = (
        panel.groupby("location_id", group_keys=False)
        .apply(hourly_reindex, include_groups=False)
        .reset_index(drop=True)
    )
    reindexed = add_time_features(reindexed)
    reindexed = add_pm25_history(reindexed)
    reindexed = add_targets(reindexed, horizons)
    return reindexed


def split_frame(frame: pd.DataFrame, train_end: str, validation_end: str) -> pd.Series:
    train_end_dt = pd.Timestamp(train_end, tz="UTC")
    validation_end_dt = pd.Timestamp(validation_end, tz="UTC")
    split = pd.Series("test", index=frame.index)
    split[frame["datetime_utc"] < train_end_dt] = "train"
    split[
        (frame["datetime_utc"] >= train_end_dt)
        & (frame["datetime_utc"] < validation_end_dt)
    ] = "validation"
    return split


def feature_columns() -> list[str]:
    lag_features = [f"pm25_lag_{lag}h" for lag in LAGS]
    rolling_features = [
        f"pm25_roll_{stat}_{window}h"
        for window in ROLLING_WINDOWS
        for stat in ("mean", "std")
    ]
    calendar_features = [
        "hour_sin",
        "hour_cos",
        "dow_sin",
        "dow_cos",
        "month_sin",
        "month_cos",
        "is_weekend",
        "dayofyear",
    ]
    station_features = ["location_id", "lat", "lon"]
    return station_features + calendar_features + WEATHER_FEATURES + lag_features + rolling_features


def smape(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    denominator = np.abs(y_true) + np.abs(y_pred)
    valid = denominator > 0
    if not np.any(valid):
        return float("nan")
    return float(np.mean(2 * np.abs(y_pred[valid] - y_true[valid]) / denominator[valid]) * 100)


def metric_row(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    model: str,
    horizon: int,
    split: str,
    location_id: int | None = None,
    regime: str = "all",
) -> dict[str, object]:
    rmse = float(np.sqrt(mean_squared_error(y_true, y_pred)))
    row: dict[str, object] = {
        "model": model,
        "horizon_hours": horizon,
        "split": split,
        "n": int(len(y_true)),
        "mae": float(mean_absolute_error(y_true, y_pred)),
        "rmse": rmse,
        "smape": smape(y_true, y_pred),
        "r2": float(r2_score(y_true, y_pred)) if len(y_true) > 1 else float("nan"),
        "regime": regime,
    }
    if location_id is not None:
        row["location_id"] = int(location_id)
    return row


def train_climatology(train: pd.DataFrame, target_col: str) -> tuple[pd.Series, float]:
    group_mean = train.groupby(["location_id", "month", "hour"])[target_col].mean()
    fallback = float(train[target_col].mean())
    return group_mean, fallback


def predict_climatology(frame: pd.DataFrame, group_mean: pd.Series, fallback: float) -> np.ndarray:
    index = pd.MultiIndex.from_frame(frame[["location_id", "month", "hour"]])
    return group_mean.reindex(index).fillna(fallback).to_numpy()


def fit_hist_gradient_boosting(x_train: pd.DataFrame, y_train: pd.Series) -> HistGradientBoostingRegressor:
    model = HistGradientBoostingRegressor(
        loss="squared_error",
        learning_rate=0.06,
        max_iter=220,
        max_leaf_nodes=31,
        l2_regularization=0.01,
        random_state=42,
    )
    model.fit(x_train, y_train)
    return model


def fit_random_forest(
    x_train: pd.DataFrame,
    y_train: pd.Series,
    n_estimators: int,
) -> RandomForestRegressor:
    model = RandomForestRegressor(
        n_estimators=n_estimators,
        max_depth=18,
        min_samples_leaf=5,
        max_features=0.75,
        max_samples=0.65,
        n_jobs=-1,
        random_state=42,
    )
    model.fit(x_train, y_train)
    return model


def evaluate_by_location(
    frame: pd.DataFrame,
    y_pred: np.ndarray,
    model: str,
    horizon: int,
    split: str,
    target_col: str,
) -> list[dict[str, object]]:
    rows = []
    temp = frame[["location_id", target_col]].copy()
    temp["prediction"] = y_pred
    for location_id, group in temp.groupby("location_id"):
        rows.append(
            metric_row(
                group[target_col].to_numpy(),
                group["prediction"].to_numpy(),
                model=model,
                horizon=horizon,
                split=split,
                location_id=int(location_id),
            )
        )
    return rows


def assign_regime(values: pd.Series) -> pd.Series:
    return pd.cut(
        values,
        bins=[-np.inf, 5.0, 12.0, 35.0, np.inf],
        labels=["low_lt5", "moderate_5_12", "elevated_12_35", "high_ge35"],
        right=False,
    ).astype(str)


def evaluate_by_regime(
    frame: pd.DataFrame,
    y_pred: np.ndarray,
    model: str,
    horizon: int,
    split: str,
    target_col: str,
) -> list[dict[str, object]]:
    rows = []
    temp = frame[[target_col]].copy()
    temp["prediction"] = y_pred
    temp["regime"] = assign_regime(temp[target_col])
    for regime, group in temp.groupby("regime"):
        if len(group) < 2:
            continue
        rows.append(
            metric_row(
                group[target_col].to_numpy(),
                group["prediction"].to_numpy(),
                model=model,
                horizon=horizon,
                split=split,
                regime=str(regime),
            )
        )
    return rows


def add_skill_scores(metrics: pd.DataFrame) -> pd.DataFrame:
    metrics = metrics.copy()
    metrics["mae_skill_vs_persistence"] = np.nan
    keys = ["horizon_hours", "split", "regime"]
    for key, group in metrics[metrics["location_id"].isna()].groupby(keys):
        persistence = group.loc[group["model"] == "persistence", "mae"]
        if persistence.empty or float(persistence.iloc[0]) == 0:
            continue
        baseline_mae = float(persistence.iloc[0])
        mask = (
            metrics["location_id"].isna()
            & (metrics["horizon_hours"] == key[0])
            & (metrics["split"] == key[1])
            & (metrics["regime"] == key[2])
        )
        metrics.loc[mask, "mae_skill_vs_persistence"] = 1 - metrics.loc[mask, "mae"] / baseline_mae
    location_metrics = metrics[metrics["location_id"].notna()]
    for key, group in location_metrics.groupby(["horizon_hours", "split", "location_id", "regime"]):
        persistence = group.loc[group["model"] == "persistence", "mae"]
        if persistence.empty or float(persistence.iloc[0]) == 0:
            continue
        baseline_mae = float(persistence.iloc[0])
        mask = (
            metrics["location_id"].eq(key[2])
            & (metrics["horizon_hours"] == key[0])
            & (metrics["split"] == key[1])
            & (metrics["regime"] == key[3])
        )
        metrics.loc[mask, "mae_skill_vs_persistence"] = 1 - metrics.loc[mask, "mae"] / baseline_mae
    return metrics


def run_benchmark(args: argparse.Namespace) -> None:
    horizons = [int(part) for part in args.horizons.split(",") if part.strip()]
    requested_models = {part.strip() for part in args.models.split(",") if part.strip()}
    panel = read_panel(args.inputs)
    model_frame = build_model_frame(panel, horizons)
    features = feature_columns()
    model_frame["split"] = split_frame(model_frame, args.train_end, args.validation_end)

    metrics: list[dict[str, object]] = []
    feature_importance_rows: list[dict[str, object]] = []
    summary: dict[str, object] = {
        "inputs": args.inputs,
        "horizons": horizons,
        "models": sorted(requested_models),
        "train_end": args.train_end,
        "validation_end": args.validation_end,
        "feature_columns": features,
    }

    for horizon in horizons:
        target_col = f"target_pm25_{horizon}h"
        required = features + [target_col, "split"]
        usable = model_frame.dropna(subset=required).copy()
        train = usable[usable["split"] == "train"]
        evaluation_splits = {
            name: split_frame.copy()
            for name, split_frame in usable[usable["split"].isin(["validation", "test"])].groupby("split")
        }
        if train.empty or not evaluation_splits:
            raise RuntimeError(f"No train or evaluation data for horizon {horizon}")

        x_train = train[features]
        y_train = train[target_col]

        predictors: dict[str, Callable[[pd.DataFrame], np.ndarray]] = {}
        if "persistence" in requested_models:
            predictors["persistence"] = lambda frame: frame["pm25_lag_0h"].to_numpy()
        if "climatology" in requested_models:
            climatology, fallback = train_climatology(train, target_col)
            predictors["climatology"] = lambda frame, cm=climatology, fb=fallback: predict_climatology(frame, cm, fb)
        if "hist_gradient_boosting" in requested_models:
            hgb = fit_hist_gradient_boosting(x_train, y_train)
            predictors["hist_gradient_boosting"] = lambda frame, model=hgb: model.predict(frame[features])
        if "random_forest" in requested_models:
            forest = fit_random_forest(x_train, y_train, args.rf_trees)
            predictors["random_forest"] = lambda frame, model=forest: model.predict(frame[features])
            for feature, importance in zip(features, forest.feature_importances_):
                feature_importance_rows.append(
                    {
                        "model": "random_forest",
                        "horizon_hours": horizon,
                        "feature": feature,
                        "importance": float(importance),
                    }
                )

        for split_name, split_data in evaluation_splits.items():
            y_true = split_data[target_col].to_numpy()
            for model_name, predictor in predictors.items():
                y_pred = predictor(split_data)
                metrics.append(metric_row(y_true, y_pred, model_name, horizon, split_name))
                metrics.extend(
                    evaluate_by_location(
                        split_data,
                        y_pred,
                        model=model_name,
                        horizon=horizon,
                        split=split_name,
                        target_col=target_col,
                    )
                )
                metrics.extend(
                    evaluate_by_regime(
                        split_data,
                        y_pred,
                        model=model_name,
                        horizon=horizon,
                        split=split_name,
                        target_col=target_col,
                    )
                )

        summary[f"horizon_{horizon}h"] = {
            "train_rows": int(len(train)),
            "validation_rows": int(len(evaluation_splits.get("validation", []))),
            "test_rows": int(len(evaluation_splits.get("test", []))),
            "locations_train": int(train["location_id"].nunique()),
        }

    metrics_frame = add_skill_scores(pd.DataFrame(metrics))
    out_path = Path(args.metrics_out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    metrics_frame.to_csv(out_path, index=False)

    summary_path = Path(args.summary_out)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    if feature_importance_rows:
        importance_path = Path(args.feature_importance_out)
        importance_path.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(feature_importance_rows).to_csv(importance_path, index=False)

    regime_path = Path(args.regime_metrics_out)
    regime_path.parent.mkdir(parents=True, exist_ok=True)
    metrics_frame[
        metrics_frame["location_id"].isna() & (metrics_frame["regime"] != "all")
    ].to_csv(regime_path, index=False)

    print(f"Wrote metrics to {out_path}")
    print(f"Wrote summary to {summary_path}")
    print(f"Wrote regime metrics to {regime_path}")
    if feature_importance_rows:
        print(f"Wrote feature importances to {args.feature_importance_out}")
    print(
        metrics_frame[
            metrics_frame["location_id"].isna()
            & (metrics_frame["split"] == "test")
            & (metrics_frame["regime"] == "all")
        ]
        .sort_values(["horizon_hours", "mae"])
        .to_string(index=False)
    )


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
    parser.add_argument("--horizons", default="1,6,24,48")
    parser.add_argument(
        "--models",
        default="persistence,climatology,hist_gradient_boosting,random_forest",
        help="Comma-separated subset: persistence,climatology,hist_gradient_boosting,random_forest",
    )
    parser.add_argument("--train-end", default="2025-01-01T00:00:00Z")
    parser.add_argument("--validation-end", default="2025-07-01T00:00:00Z")
    parser.add_argument("--rf-trees", type=int, default=60)
    parser.add_argument("--metrics-out", default="data/processed/us_metro_baseline_metrics.csv")
    parser.add_argument("--summary-out", default="data/processed/us_metro_baseline_summary.json")
    parser.add_argument("--regime-metrics-out", default="data/processed/us_metro_baseline_regime_metrics.csv")
    parser.add_argument(
        "--feature-importance-out",
        default="data/processed/us_metro_baseline_feature_importance.csv",
    )
    return parser.parse_args()


def main() -> None:
    run_benchmark(parse_args())


if __name__ == "__main__":
    main()
