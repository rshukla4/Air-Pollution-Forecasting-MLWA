# Few-Shot Target Adaptation

Created: 2026-05-20

## Purpose

Test whether limited local target-metro data improves leave-metro-out PM2.5 transfer after the source-only baseline.

## Experimental Design

Each of the 30 selected US metro or locality groups is held out once.

For each held-out metro:

- `persistence` uses current PM2.5 at the forecast origin.
- `source_only_hist_gradient_boosting` trains on 2024 rows from the other 29 metros.
- `target_2024_only_hist_gradient_boosting` trains on 2024 rows from the held-out metro only.
- `source_plus_target_2025_*_hist_gradient_boosting` retrains on source-metro 2024 rows plus a limited held-out target-metro 2025 adaptation window.
- All models test on the held-out metro in July-December 2025.

Adaptation windows:

| Window | Target-metro adaptation period |
|---|---|
| `target_2025_1w` | 2025-01-01 to 2025-01-08 |
| `target_2025_1m` | 2025-01-01 to 2025-02-01 |
| `target_2025_3m` | 2025-01-01 to 2025-04-01 |
| `target_2025_6m` | 2025-01-01 to 2025-07-01 |

This is retraining with limited local data, not incremental fine-tuning.

## Command

```powershell
python .\scripts\run_us_metro_fewshot_adaptation.py --horizons 1,6,24,48 --model hist_gradient_boosting --fold-metrics-out data\processed\us_metro_fewshot_fold_metrics.csv --aggregate-metrics-out data\processed\us_metro_fewshot_aggregate_metrics.csv --summary-out data\processed\us_metro_fewshot_summary.json
```

Runtime: 29.08 minutes.

## Outputs

| Output | Role |
|---|---|
| `scripts/run_us_metro_fewshot_adaptation.py` | Reproducible few-shot adaptation experiment. |
| `data/processed/us_metro_fewshot_fold_metrics.csv` | Per-held-out-metro metrics and persistence skill. |
| `data/processed/us_metro_fewshot_aggregate_metrics.csv` | Row-weighted aggregate metrics across 30 held-out folds. |
| `data/processed/us_metro_fewshot_summary.json` | Experiment configuration, windows, and feature list. |

## Best Aggregate Results

| Horizon | Best model | MAE | RMSE | MAE skill vs persistence | Target adaptation rows |
|---:|---|---:|---:|---:|---:|
| 1h | Persistence | 1.152 | 3.052 | 0.000 | 0 |
| 6h | Source plus 6m target | 2.633 | 5.301 | 0.110 | 117,541 |
| 24h | Source plus 3m target | 3.471 | 6.385 | 0.107 | 58,549 |
| 48h | Source plus 6m target | 3.877 | 6.753 | 0.160 | 116,748 |

## Aggregate Test Results

| Model | Horizon | MAE | RMSE | sMAPE | R2 | MAE skill vs persistence |
|---|---:|---:|---:|---:|---:|---:|
| Persistence | 1h | 1.152 | 3.052 | 14.538 | 0.800 | 0.000 |
| Source plus 6m target | 1h | 1.180 | 3.051 | 15.294 | 0.807 | -0.024 |
| Source plus 3m target | 1h | 1.187 | 3.112 | 15.372 | 0.805 | -0.030 |
| Source-only | 1h | 1.192 | 3.083 | 15.538 | 0.805 | -0.035 |
| Source plus 1m target | 1h | 1.193 | 3.105 | 15.474 | 0.803 | -0.036 |
| Source plus 1w target | 1h | 1.255 | 3.146 | 16.234 | 0.801 | -0.089 |
| Target 2024 only | 1h | 1.296 | 3.426 | 15.898 | 0.745 | -0.125 |
| Source plus 6m target | 6h | 2.633 | 5.301 | 34.136 | 0.406 | 0.110 |
| Source plus 3m target | 6h | 2.670 | 5.346 | 34.686 | 0.396 | 0.097 |
| Source plus 1m target | 6h | 2.729 | 5.390 | 35.372 | 0.391 | 0.078 |
| Source-only | 6h | 2.741 | 5.426 | 35.592 | 0.374 | 0.074 |
| Target 2024 only | 6h | 2.801 | 5.632 | 34.942 | 0.334 | 0.053 |
| Persistence | 6h | 2.959 | 6.155 | 36.410 | 0.170 | 0.000 |
| Source plus 1w target | 6h | 2.966 | 5.781 | 36.816 | 0.338 | -0.002 |
| Source plus 3m target | 24h | 3.471 | 6.385 | 44.671 | 0.131 | 0.107 |
| Source plus 6m target | 24h | 3.489 | 6.358 | 44.900 | 0.135 | 0.103 |
| Source-only | 24h | 3.519 | 6.427 | 45.279 | 0.117 | 0.095 |
| Source plus 1w target | 24h | 3.538 | 6.439 | 45.441 | 0.111 | 0.090 |
| Source plus 1m target | 24h | 3.617 | 6.503 | 46.023 | 0.110 | 0.070 |
| Target 2024 only | 24h | 3.728 | 6.822 | 46.259 | 0.015 | 0.041 |
| Persistence | 24h | 3.887 | 7.367 | 48.024 | -0.255 | 0.000 |
| Source plus 6m target | 48h | 3.877 | 6.753 | 49.665 | 0.010 | 0.160 |
| Source plus 3m target | 48h | 3.906 | 6.791 | 49.889 | -0.015 | 0.154 |
| Source plus 1w target | 48h | 3.983 | 6.886 | 50.579 | -0.050 | 0.137 |
| Source-only | 48h | 4.016 | 6.894 | 50.927 | -0.053 | 0.130 |
| Source plus 1m target | 48h | 4.072 | 6.917 | 51.303 | -0.035 | 0.118 |
| Target 2024 only | 48h | 4.087 | 7.109 | 50.506 | -0.101 | 0.114 |
| Persistence | 48h | 4.615 | 8.430 | 55.522 | -0.581 | 0.000 |

## Fold-Level Pattern

Best model counts by held-out metro:

| Horizon | Main pattern |
|---:|---|
| 1h | Persistence wins 16 of 30 metros; adaptation does not beat persistence overall. |
| 6h | Source plus 6m target wins 13 of 30 metros. |
| 24h | Source plus 6m target wins 10 metros; source plus 1w target wins 6; source plus 3m target wins 5. |
| 48h | Source plus 3m target and source plus 6m target each win 7 metros. |

Adapted models beat source-only in many held-out metros:

| Horizon | Best adaptation win count over source-only |
|---:|---:|
| 1h | 21 of 30 for 6m target |
| 6h | 24 of 30 for 6m target |
| 24h | 19 of 30 for 3m or 6m target |
| 48h | 20 of 30 for 3m target |

## Interpretation

Few-shot adaptation strengthens the transfer result:

- The 6h and 48h horizons benefit most from six months of local 2025 data.
- The 24h horizon is best with three months of local 2025 data, slightly better than six months.
- One week of target data is unstable; it underperforms source-only at 6h and only modestly helps at 48h.
- One month of target data is not consistently enough to improve over source-only.
- The 1h horizon remains persistence dominated, even though larger adaptation windows reduce source-only error.

The evidence now supports a bounded claim: source-metro training plus moderate local adaptation improves medium-horizon PM2.5 forecasting in the US metro panel.

## Risk Notes

- The few-shot models are retrained with target-window data; they are not neural fine-tuning experiments.
- The test period is fixed to July-December 2025, so shorter adaptation windows leave a temporal gap before testing.
- The six-month window is strongest at 6h and 48h, but the three-month 24h result shows that more local data is not always better.
- Event-specific high-PM2.5 performance still needs separate evaluation.

## Next Modeling Step

The next experiment should add event-aware evaluation and uncertainty:

1. Convert PM2.5 targets into exceedance events such as `target_pm25 >= 12` and `target_pm25 >= 35`.
2. Evaluate AUROC, AUPRC, F1, and recall at controlled false-alert rates.
3. Add quantile or conformal intervals for the best 6h, 24h, and 48h models.

---

Premises:
The few-shot experiment used the verified 30-monitor US metro PM2.5 plus UTC weather panel, held out each metro once, trained source-only and target-only comparators, and retrained source-plus-target models with 1-week, 1-month, 3-month, and 6-month target-metro adaptation windows from early 2025.

Execution Path:
The script generated horizon targets, trained histogram gradient boosting models per held-out metro and horizon, tested on July-December 2025 target rows, computed fold-level metrics, aggregated row-weighted metrics, and compared each adaptation window against persistence, source-only, and target-only baselines.

Formal Conclusion:
Few-shot adaptation is complete. Adaptation improves the transfer baseline at 6h, 24h, and 48h, with six months best at 6h and 48h, three months best at 24h, and persistence still best at 1h.
