# Leave-Metro-Out Transfer Baseline

Created: 2026-05-20

## Purpose

Test the first direct version of the paper's transfer-learning claim after selecting the US metro PM2.5 panel.

## Experimental Design

Each of the 30 selected US metro or locality groups is held out once.

For each held-out metro:

- `source_only_hist_gradient_boosting` trains on 2024 rows from the other 29 metros.
- `target_only_hist_gradient_boosting` trains on 2024 rows from the held-out metro only.
- `persistence` uses current PM2.5 at the forecast origin.
- All models test on the held-out metro in July-December 2025.

This is a leave-metro-out transfer baseline, not a few-shot adaptation experiment. The source-only model uses held-out metro lagged PM2.5 and weather at test time, but no held-out metro target labels in training.

## Command

```powershell
python .\scripts\run_us_metro_transfer_baseline.py --horizons 1,6,24,48 --model hist_gradient_boosting --fold-metrics-out data\processed\us_metro_transfer_fold_metrics.csv --aggregate-metrics-out data\processed\us_metro_transfer_aggregate_metrics.csv --summary-out data\processed\us_metro_transfer_summary.json
```

Runtime: 6.54 minutes.

## Outputs

| Output | Role |
|---|---|
| `scripts/run_us_metro_transfer_baseline.py` | Reproducible leave-metro-out transfer experiment. |
| `data/processed/us_metro_transfer_fold_metrics.csv` | Per-held-out-metro metrics and persistence skill. |
| `data/processed/us_metro_transfer_aggregate_metrics.csv` | Row-weighted aggregate metrics across 30 held-out folds. |
| `data/processed/us_metro_transfer_summary.json` | Experiment configuration and feature list. |

## Aggregate Test Results

| Model | Horizon | Rows | Folds | MAE | RMSE | sMAPE | R2 | MAE skill vs persistence |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Persistence | 1h | 114,036 | 30 | 1.152 | 3.052 | 14.538 | 0.800 | 0.000 |
| Source-only HGB | 1h | 114,036 | 30 | 1.192 | 3.083 | 15.538 | 0.805 | -0.035 |
| Target-only HGB | 1h | 114,036 | 30 | 1.296 | 3.426 | 15.898 | 0.745 | -0.125 |
| Source-only HGB | 6h | 113,541 | 30 | 2.741 | 5.426 | 35.592 | 0.374 | 0.074 |
| Target-only HGB | 6h | 113,541 | 30 | 2.801 | 5.632 | 34.942 | 0.334 | 0.053 |
| Persistence | 6h | 113,541 | 30 | 2.959 | 6.155 | 36.410 | 0.170 | 0.000 |
| Source-only HGB | 24h | 112,486 | 30 | 3.519 | 6.427 | 45.279 | 0.117 | 0.095 |
| Target-only HGB | 24h | 112,486 | 30 | 3.728 | 6.822 | 46.259 | 0.015 | 0.041 |
| Persistence | 24h | 112,486 | 30 | 3.887 | 7.367 | 48.024 | -0.255 | 0.000 |
| Source-only HGB | 48h | 111,177 | 30 | 4.016 | 6.894 | 50.927 | -0.053 | 0.130 |
| Target-only HGB | 48h | 111,177 | 30 | 4.087 | 7.109 | 50.506 | -0.101 | 0.114 |
| Persistence | 48h | 111,177 | 30 | 4.615 | 8.430 | 55.522 | -0.581 | 0.000 |

## Fold Win Counts

| Horizon | Persistence wins | Source-only HGB wins | Target-only HGB wins |
|---:|---:|---:|---:|
| 1h | 16 | 13 | 1 |
| 6h | 4 | 17 | 9 |
| 24h | 3 | 21 | 6 |
| 48h | 4 | 21 | 5 |

Source-only HGB beats target-only HGB in:

| Horizon | Source better | Target better |
|---:|---:|---:|
| 1h | 28 | 2 |
| 6h | 19 | 11 |
| 24h | 21 | 9 |
| 48h | 22 | 8 |

## Interpretation

The first transfer result supports a narrow version of the study claim:

- Leave-metro-out source training improves aggregate MAE over persistence at 6h, 24h, and 48h.
- Leave-metro-out source training also beats target-only training at 6h, 24h, and 48h.
- At 1h, persistence remains the strongest aggregate baseline, confirming that very-short-horizon PM2.5 is dominated by local autocorrelation.
- Source-only transfer wins more held-out metros than target-only training at every horizon.

The result is promising but not sufficient for the full paper claim. It uses a tabular transfer baseline, not yet a graph, domain-adaptation, uncertainty, or explainability model.

## Risk Notes

- `R2` in the aggregate table is a row-weighted average of fold-level R2, not a single pooled global R2.
- The source-only model has access to held-out metro lagged PM2.5 and weather at test time. This is valid for operational forecasting but should be described precisely.
- The experiment does not yet test few-shot adaptation, high-PM2.5 event detection, or graph-structured transfer.

## Next Modeling Step

The next experiment should implement few-shot adaptation:

1. Train source-only HGB on 2024 source metros.
2. Fine-tune or retrain with target metro windows from 2025: 1 week, 1 month, 3 months, and 6 months.
3. Test on a later non-overlapping 2025 target period.
4. Compare against source-only, target-only, and persistence.

---

Premises:
The transfer experiment used the verified 30-monitor US metro panel, held out each metro once, trained source-only models on the other 29 metros from 2024, trained target-only comparators on held-out metro 2024 rows, and tested on held-out metro July-December 2025 rows.

Execution Path:
The transfer script generated per-fold and aggregate metrics for 1h, 6h, 24h, and 48h horizons using persistence and histogram gradient boosting. Aggregate MAE skill was computed against persistence, and fold win counts were computed by held-out metro.

Formal Conclusion:
The leave-metro-out transfer baseline is complete. Source-metro training improves aggregate 6h, 24h, and 48h PM2.5 forecasting over persistence and target-only training, while 1h forecasting remains persistence dominated.
