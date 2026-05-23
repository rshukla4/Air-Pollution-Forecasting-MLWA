# US Metro Baseline Benchmark

Created: 2026-05-20

## Purpose

Establish the first reproducible forecasting benchmark after selecting the US metro PM2.5 monitor panel.

## Dataset

| Input | Rows | Locations | Period |
|---|---:|---:|---|
| `data/processed/us_metro_pm25_weather_2024.csv` | 255,866 | 30 | 2024 |
| `data/processed/us_metro_pm25_weather_2025.csv` | 255,826 | 30 | 2025 |

The benchmark uses 2024 as training data, January through June 2025 as validation data, and July through December 2025 as test data.

## Forecasting Task

Predict hourly PM2.5 at four horizons:

- 1 hour
- 6 hours
- 24 hours
- 48 hours

Features are built at the forecast origin time only:

- Station ID, latitude, and longitude.
- UTC calendar features.
- Current NASA POWER weather variables.
- PM2.5 lags at 0, 1, 2, 3, 6, 12, 24, and 48 hours.
- PM2.5 rolling means and standard deviations over 3, 6, and 24 hours.

No future PM2.5 values or future weather values are used as features.

## Command

```powershell
python .\scripts\run_us_metro_baselines.py --horizons 1,6,24,48 --models persistence,climatology,hist_gradient_boosting,random_forest --rf-trees 60 --metrics-out data\processed\us_metro_baseline_metrics.csv --summary-out data\processed\us_metro_baseline_summary.json --feature-importance-out data\processed\us_metro_baseline_feature_importance.csv
```

Runtime: 1.14 minutes.

## Outputs

| Output | Role |
|---|---|
| `scripts/run_us_metro_baselines.py` | Reproducible feature engineering and baseline evaluation script. |
| `data/processed/us_metro_baseline_metrics.csv` | Overall and per-location MAE, RMSE, sMAPE, R2, and persistence skill. |
| `data/processed/us_metro_baseline_summary.json` | Split sizes, features, horizons, and model configuration. |
| `data/processed/us_metro_baseline_regime_metrics.csv` | Overall metrics stratified by observed PM2.5 concentration band. |
| `data/processed/us_metro_baseline_feature_importance.csv` | Random-forest feature importances by forecast horizon. |

## Test Results

| Horizon | Best model | MAE | RMSE | sMAPE | R2 | MAE skill vs persistence |
|---:|---|---:|---:|---:|---:|---:|
| 1h | Random forest | 1.121 | 2.816 | 14.536 | 0.836 | 0.027 |
| 6h | Histogram gradient boosting | 2.577 | 5.221 | 33.364 | 0.461 | 0.129 |
| 24h | Histogram gradient boosting | 3.392 | 6.335 | 43.628 | 0.219 | 0.127 |
| 48h | Histogram gradient boosting | 3.795 | 6.717 | 48.437 | 0.118 | 0.178 |

Full test metrics:

| Model | Horizon | MAE | RMSE | sMAPE | R2 | MAE skill vs persistence |
|---|---:|---:|---:|---:|---:|---:|
| Random forest | 1h | 1.121 | 2.816 | 14.536 | 0.836 | 0.027 |
| Persistence | 1h | 1.152 | 3.052 | 14.542 | 0.807 | 0.000 |
| Histogram gradient boosting | 1h | 1.181 | 3.039 | 15.424 | 0.808 | -0.025 |
| Climatology | 1h | 4.134 | 6.871 | 51.176 | 0.021 | -2.588 |
| Histogram gradient boosting | 6h | 2.577 | 5.221 | 33.364 | 0.461 | 0.129 |
| Random forest | 6h | 2.606 | 5.305 | 33.535 | 0.444 | 0.119 |
| Persistence | 6h | 2.959 | 6.155 | 36.421 | 0.251 | 0.000 |
| Climatology | 6h | 4.153 | 7.040 | 51.320 | 0.020 | -0.404 |
| Histogram gradient boosting | 24h | 3.392 | 6.335 | 43.628 | 0.219 | 0.127 |
| Random forest | 24h | 3.412 | 6.362 | 43.890 | 0.212 | 0.122 |
| Persistence | 24h | 3.887 | 7.367 | 48.028 | -0.057 | 0.000 |
| Climatology | 24h | 4.161 | 7.123 | 51.576 | 0.012 | -0.070 |
| Histogram gradient boosting | 48h | 3.795 | 6.717 | 48.437 | 0.118 | 0.178 |
| Random forest | 48h | 3.804 | 6.732 | 48.592 | 0.114 | 0.176 |
| Climatology | 48h | 4.162 | 7.097 | 51.763 | 0.015 | 0.098 |
| Persistence | 48h | 4.615 | 8.430 | 55.523 | -0.389 | 0.000 |

## Interpretation

The first modeling signal is credible:

- Persistence remains hard to beat at 1h because near-term PM2.5 is highly autocorrelated.
- Tree models clearly improve 6h, 24h, and 48h MAE over persistence.
- Histogram gradient boosting is the best overall first-pass model for 6h to 48h.
- Climatology is weak at short horizons but becomes less poor by 48h, which is expected as autoregressive signal decays.
- The positive 48h persistence skill suggests that multivariate features and seasonal structure add useful information beyond current PM2.5.

## Random-Forest Feature Signal

Top feature patterns by horizon:

| Horizon | Dominant features |
|---:|---|
| 1h | Current PM2.5 and 3h PM2.5 rolling mean. |
| 6h | Current PM2.5, short rolling mean, 24h rolling mean, humidity, pressure, day of year. |
| 24h | Current PM2.5, day of year, short rolling mean, pressure, 48h lag, longitude. |
| 48h | Day of year, current PM2.5, pressure, longitude, 24h rolling volatility, short rolling mean. |

This supports the expected transition from short-horizon persistence to longer-horizon seasonal and meteorological structure.

## Pollution-Regime Signal

Descriptive PM2.5 concentration bands are used only for error stratification: `low_lt5`, `moderate_5_12`, `elevated_12_35`, and `high_ge35`.

| Horizon | Regime | Best model | Test rows | MAE | MAE skill vs persistence |
|---:|---|---|---:|---:|---:|
| 1h | low_lt5 | Persistence | 43,253 | 0.512 | 0.000 |
| 1h | moderate_5_12 | Random forest | 53,114 | 0.999 | 0.094 |
| 1h | elevated_12_35 | Random forest | 16,594 | 2.386 | 0.053 |
| 1h | high_ge35 | Persistence | 1,075 | 8.258 | 0.000 |
| 6h | low_lt5 | Persistence | 43,244 | 1.728 | 0.000 |
| 6h | moderate_5_12 | Random forest | 52,719 | 1.835 | 0.291 |
| 6h | elevated_12_35 | Histogram gradient boosting | 16,501 | 5.038 | 0.160 |
| 6h | high_ge35 | Persistence | 1,077 | 23.835 | 0.000 |
| 24h | low_lt5 | Persistence | 43,300 | 2.614 | 0.000 |
| 24h | moderate_5_12 | Random forest | 51,957 | 2.119 | 0.357 |
| 24h | elevated_12_35 | Histogram gradient boosting | 16,215 | 6.671 | 0.099 |
| 24h | high_ge35 | Persistence | 1,014 | 32.350 | 0.000 |
| 48h | low_lt5 | Persistence | 43,101 | 3.259 | 0.000 |
| 48h | moderate_5_12 | Random forest | 51,169 | 2.241 | 0.415 |
| 48h | elevated_12_35 | Random forest | 15,905 | 7.349 | 0.151 |
| 48h | high_ge35 | Persistence | 1,002 | 38.674 | 0.000 |

The high concentration band remains weak for the learned models. It contains only about one thousand test rows per horizon and should be treated as an event-modeling target rather than a solved point-forecasting regime.

## Next Modeling Step

The next experiment should move from ordinary chronological forecasting to the paper's actual contribution:

1. Define grouped leave-metro-out splits.
2. Train source-metro models and evaluate zero-shot target-metro transfer.
3. Add event-aware metrics for high PM2.5 exceedances.
4. Add few-shot target adaptation windows: 1 week, 1 month, 3 months, and 6 months.
5. Compare transfer models against target-only baselines.

---

Premises:
The benchmark uses the verified US metro PM2.5 plus UTC weather panel for 2024-2025, with 2024 as training data and July-December 2025 as the final test period.

Execution Path:
The baseline script constructed per-location horizon targets, used only forecast-origin features, evaluated persistence, climatology, histogram gradient boosting, and random forest models, and computed MAE, RMSE, sMAPE, R2, MAE skill against persistence, and pollution-regime metrics.

Formal Conclusion:
The baseline benchmark is complete. The study now has evidence that tree-based multivariate models improve 6h, 24h, and 48h PM2.5 forecasts over persistence on the US metro panel, while 1h forecasting remains near-persistence dominated.
