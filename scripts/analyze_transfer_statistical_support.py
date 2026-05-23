"""Paired statistical support for US metro transfer and adaptation results."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd


def binomial_greater_equal_p(successes: int, trials: int) -> float:
    """One-sided exact sign-test p-value under p=0.5."""
    if trials <= 0:
        return float("nan")
    numerator = sum(math.comb(trials, k) for k in range(successes, trials + 1))
    return numerator / (2**trials)


def bootstrap_mean_ci(values: np.ndarray, rng: np.random.Generator, n_bootstrap: int) -> tuple[float, float]:
    if values.size == 0:
        return float("nan"), float("nan")
    sample = rng.choice(values, size=(n_bootstrap, values.size), replace=True)
    means = sample.mean(axis=1)
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def selected_fewshot_models(aggregate: pd.DataFrame) -> dict[int, str]:
    fewshot = aggregate[
        (aggregate["split"] == "test")
        & (aggregate["regime"] == "all")
        & (aggregate["model"].str.startswith("source_plus_target_"))
    ].copy()
    selected: dict[int, str] = {}
    for horizon, group in fewshot.groupby("horizon_hours"):
        best = group.sort_values(["mae", "model"], ascending=[True, True]).iloc[0]
        selected[int(horizon)] = str(best["model"])
    return selected


def summarize_pairs(
    folds: pd.DataFrame,
    selected_models: dict[int, str],
    n_bootstrap: int,
    seed: int,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    rng = np.random.default_rng(seed)
    summary_rows: list[dict[str, object]] = []
    pair_rows: list[pd.DataFrame] = []

    for horizon, best_model in sorted(selected_models.items()):
        base = folds[
            (folds["horizon_hours"] == horizon)
            & (folds["split"] == "test")
            & (folds["regime"] == "all")
        ].copy()

        key_cols = ["heldout_location_id", "heldout_metro", "heldout_station"]
        persistence = base[base["model"] == "persistence"][key_cols + ["mae"]].rename(
            columns={"mae": "persistence_mae"}
        )
        source = base[base["model"] == "source_only_hist_gradient_boosting"][
            key_cols + ["mae"]
        ].rename(columns={"mae": "source_only_mae"})
        best = base[base["model"] == best_model][key_cols + ["mae"]].rename(
            columns={"mae": "selected_fewshot_mae"}
        )

        paired = persistence.merge(source, on=key_cols).merge(best, on=key_cols)
        paired["horizon_hours"] = horizon
        paired["selected_fewshot_model"] = best_model
        paired["adaptation_delta_mae_vs_source"] = (
            paired["source_only_mae"] - paired["selected_fewshot_mae"]
        )
        paired["selected_delta_mae_vs_persistence"] = (
            paired["persistence_mae"] - paired["selected_fewshot_mae"]
        )
        paired["source_delta_mae_vs_persistence"] = (
            paired["persistence_mae"] - paired["source_only_mae"]
        )
        pair_rows.append(paired)

        for comparison, column in [
            ("selected_fewshot_vs_source_only", "adaptation_delta_mae_vs_source"),
            ("selected_fewshot_vs_persistence", "selected_delta_mae_vs_persistence"),
            ("source_only_vs_persistence", "source_delta_mae_vs_persistence"),
        ]:
            values = paired[column].to_numpy(dtype=float)
            positives = int((values > 0).sum())
            negatives = int((values < 0).sum())
            ties = int((values == 0).sum())
            non_tied = positives + negatives
            ci_low, ci_high = bootstrap_mean_ci(values, rng, n_bootstrap)
            summary_rows.append(
                {
                    "horizon_hours": horizon,
                    "comparison": comparison,
                    "selected_fewshot_model": best_model,
                    "metros": int(len(values)),
                    "positive_delta_metros": positives,
                    "negative_delta_metros": negatives,
                    "tie_metros": ties,
                    "mean_delta_mae": float(values.mean()),
                    "median_delta_mae": float(np.median(values)),
                    "bootstrap_mean_delta_mae_ci_low": ci_low,
                    "bootstrap_mean_delta_mae_ci_high": ci_high,
                    "one_sided_sign_test_p": binomial_greater_equal_p(positives, non_tied),
                }
            )

    pairs = pd.concat(pair_rows, ignore_index=True) if pair_rows else pd.DataFrame()
    return pd.DataFrame(summary_rows), pairs


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--fewshot-folds",
        default="data/processed/us_metro_fewshot_fold_metrics.csv",
    )
    parser.add_argument(
        "--fewshot-aggregate",
        default="data/processed/us_metro_fewshot_aggregate_metrics.csv",
    )
    parser.add_argument(
        "--summary-out",
        default="data/processed/us_metro_transfer_statistical_support.csv",
    )
    parser.add_argument(
        "--pairs-out",
        default="data/processed/us_metro_transfer_statistical_pairs.csv",
    )
    parser.add_argument(
        "--table-out",
        default="reports/tables/table_08_transfer_statistical_support.csv",
    )
    parser.add_argument(
        "--json-out",
        default="data/processed/us_metro_transfer_statistical_support_summary.json",
    )
    parser.add_argument("--n-bootstrap", type=int, default=10000)
    parser.add_argument("--seed", type=int, default=42)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    aggregate = pd.read_csv(args.fewshot_aggregate)
    folds = pd.read_csv(args.fewshot_folds)

    selected = selected_fewshot_models(aggregate)
    summary, pairs = summarize_pairs(
        folds=folds,
        selected_models=selected,
        n_bootstrap=args.n_bootstrap,
        seed=args.seed,
    )

    for output in [args.summary_out, args.pairs_out, args.table_out, args.json_out]:
        Path(output).parent.mkdir(parents=True, exist_ok=True)

    summary.to_csv(args.summary_out, index=False)
    pairs.to_csv(args.pairs_out, index=False)

    table = summary[
        summary["comparison"].isin(
            ["selected_fewshot_vs_source_only", "selected_fewshot_vs_persistence"]
        )
    ].copy()
    table.to_csv(args.table_out, index=False)

    payload = {
        "inputs": [args.fewshot_folds, args.fewshot_aggregate],
        "selected_fewshot_models": selected,
        "n_bootstrap": args.n_bootstrap,
        "seed": args.seed,
        "outputs": {
            "summary": args.summary_out,
            "pairs": args.pairs_out,
            "table": args.table_out,
        },
    }
    Path(args.json_out).write_text(json.dumps(payload, indent=2), encoding="utf-8")

    print(f"Wrote statistical support summary to {args.summary_out}")
    print(f"Wrote paired metro deltas to {args.pairs_out}")
    print(f"Wrote manuscript table to {args.table_out}")


if __name__ == "__main__":
    main()
