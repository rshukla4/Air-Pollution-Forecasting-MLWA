# Event-Aware Evaluation and Uncertainty

Created: 2026-05-20

## Purpose

Evaluate whether the strongest transfer and adaptation models support high-PM2.5 event screening and calibrated forecast intervals.

## Experimental Design

The script evaluates four model families on the held-out metro July-December 2025 test period:

- `persistence`
- `source_only_hist_gradient_boosting`
- `target_2024_only_hist_gradient_boosting`
- `source_plus_best_fewshot_hist_gradient_boosting`

The best few-shot model is selected from the previous adaptation benchmark:

| Horizon | Best few-shot setup |
|---:|---|
| 1h | Source plus 6m target |
| 6h | Source plus 6m target |
| 24h | Source plus 3m target |
| 48h | Source plus 6m target |

Event thresholds:

- `target_pm25 >= 12 ug/m3`
- `target_pm25 >= 35 ug/m3`

Uncertainty method:

- Split conformal intervals with `alpha = 0.10`.
- Calibration residuals come from source metros during January-June 2025, excluding the held-out target metro.
- Test coverage is measured on held-out target metros during July-December 2025.

## Command

```powershell
python .\scripts\run_us_metro_event_uncertainty.py --horizons 1,6,24,48 --fold-event-out data\processed\us_metro_event_fold_metrics.csv --aggregate-event-out data\processed\us_metro_event_aggregate_metrics.csv --fold-interval-out data\processed\us_metro_interval_fold_metrics.csv --aggregate-interval-out data\processed\us_metro_interval_aggregate_metrics.csv --summary-out data\processed\us_metro_event_uncertainty_summary.json
```

Runtime: 14.57 minutes.

## Outputs

| Output | Role |
|---|---|
| `scripts/run_us_metro_event_uncertainty.py` | Event and conformal interval experiment. |
| `data/processed/us_metro_event_aggregate_metrics.csv` | Pooled event metrics across held-out metros. |
| `data/processed/us_metro_event_fold_metrics.csv` | Per-fold event metrics. |
| `data/processed/us_metro_interval_aggregate_metrics.csv` | Aggregate conformal coverage and interval width. |
| `data/processed/us_metro_interval_fold_metrics.csv` | Per-fold conformal interval metrics. |
| `data/processed/us_metro_event_uncertainty_summary.json` | Run configuration. |

## Best Event Results by AUPRC

| Horizon | Threshold | Best model | Positives | Prevalence | AUROC | AUPRC | F1 at PM2.5 threshold | Recall at FPR 0.10 |
|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 1h | 12 | Source plus best few-shot HGB | 17,669 | 0.155 | 0.971 | 0.888 | 0.820 | 0.934 |
| 1h | 35 | Persistence | 1,075 | 0.009 | 0.990 | 0.834 | 0.813 | 0.974 |
| 6h | 12 | Source plus best few-shot HGB | 17,578 | 0.155 | 0.889 | 0.646 | 0.570 | 0.668 |
| 6h | 35 | Source plus best few-shot HGB | 1,077 | 0.009 | 0.919 | 0.370 | 0.138 | 0.795 |
| 24h | 12 | Persistence | 17,229 | 0.153 | 0.779 | 0.423 | 0.438 | 0.432 |
| 24h | 35 | Persistence | 1,014 | 0.009 | 0.827 | 0.159 | 0.261 | 0.595 |
| 48h | 12 | Source plus best few-shot HGB | 16,907 | 0.152 | 0.719 | 0.297 | 0.207 | 0.289 |
| 48h | 35 | Persistence | 1,002 | 0.009 | 0.722 | 0.075 | 0.169 | 0.375 |

## Event Interpretation

The event result is mixed:

- The adapted model is useful for `>=12 ug/m3` screening at 1h, 6h, and 48h by AUPRC.
- The 6h `>=35 ug/m3` adapted model has better ranking performance than persistence, but point-threshold F1 remains weak.
- The 24h event task is not improved by the current adapted HGB setup.
- The `>=35 ug/m3` event class is sparse, about 0.9 percent prevalence, and needs event-specific modeling rather than direct regression-thresholding.

## Conformal Interval Results

| Horizon | Narrowest model with near-90% coverage | Coverage | Mean interval width |
|---:|---|---:|---:|
| 1h | Source-only HGB | 0.893 | 5.187 |
| 6h | Source plus best few-shot HGB | 0.899 | 10.899 |
| 24h | Source plus best few-shot HGB | 0.903 | 13.609 |
| 48h | Source plus best few-shot HGB | 0.903 | 14.643 |

Full adapted interval metrics:

| Horizon | Model | Coverage | Mean interval width | Median qhat |
|---:|---|---:|---:|---:|
| 1h | Source plus best few-shot HGB | 0.894 | 5.191 | 2.606 |
| 6h | Source plus best few-shot HGB | 0.899 | 10.899 | 5.452 |
| 24h | Source plus best few-shot HGB | 0.903 | 13.609 | 6.804 |
| 48h | Source plus best few-shot HGB | 0.903 | 14.643 | 7.315 |

## Uncertainty Interpretation

The interval result is strong enough for the paper pipeline:

- Source-calibrated conformal intervals reach approximately 90 percent target-metro coverage.
- At 6h, 24h, and 48h, the adapted model gives much narrower intervals than persistence while maintaining near-nominal coverage.
- At 1h, source-only and adapted HGB intervals are slightly below 90 percent coverage, while persistence is closer to nominal.
- Target-2024-only HGB is over-conservative, with wider intervals and higher coverage.

## Risk Notes

- Event metrics are computed from regression scores, not a model trained directly for classification.
- `recall_at_fpr_10` is an oracle threshold summary from the ROC curve, not a deployed threshold.
- Conformal calibration uses source-metro residuals, so coverage is a cross-metro calibration stress test.
- The high-event threshold `>=35 ug/m3` is too sparse for strong claims without event-specific training.

## Next Modeling Step

The next step should be explainability and paper-facing synthesis:

1. Add permutation importance or SHAP-style analysis for the best adapted HGB models.
2. Summarize results by horizon: point forecast, transfer, few-shot adaptation, event screening, and interval calibration.
3. Convert the current empirical results into manuscript-ready tables.

---

Premises:
The event and uncertainty experiment used the verified 30-monitor US metro panel, the existing leave-metro-out structure, the best few-shot setup per horizon, PM2.5 event thresholds of 12 and 35 ug/m3, and source-metro January-June 2025 residuals for split-conformal calibration.

Execution Path:
The script retrained HGB models per held-out metro and horizon, generated July-December 2025 target predictions, computed pooled event metrics and per-fold event metrics, then computed conformal interval coverage and width using source-metro calibration residuals.

Formal Conclusion:
Event-aware evaluation and conformal uncertainty are complete. Adapted HGB supports moderate-event ranking and calibrated medium-horizon intervals, but high-PM2.5 event detection remains weak and requires event-specific modeling before it can support a strong paper claim.
