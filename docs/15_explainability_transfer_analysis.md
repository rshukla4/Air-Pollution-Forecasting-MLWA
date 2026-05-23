# Explainability and Transfer-Success Analysis

Created: 2026-05-20

## Purpose

Identify what the current US metro PM2.5 models are using, where transfer works, and where transfer remains weak before entering manuscript drafting.

## Academic-Pipeline Status

Current position: **Stage 1: RESEARCH**.

Project work-plan status:

- Stages 1-2: data feasibility and US station inventory complete.
- Stage 3: chronological baseline complete.
- Stage 4: leave-metro-out transfer and few-shot adaptation complete.
- Stage 5: uncertainty and explainability now substantially complete.
- Stage 6 paper drafting has not started.

## Command

```powershell
python .\scripts\analyze_us_metro_transfer_explainability.py
```

## Outputs

| Output | Role |
|---|---|
| `scripts/analyze_us_metro_transfer_explainability.py` | Transfer-success and feature-group analysis script. |
| `data/processed/us_metro_transfer_success_analysis.csv` | Per-metro success/failure table by horizon. |
| `data/processed/us_metro_transfer_success_summary.csv` | Horizon-level transfer success summary. |
| `data/processed/us_metro_feature_group_importance.csv` | Random-forest feature importance aggregated into feature groups. |
| `data/processed/us_metro_top_features_by_horizon.csv` | Top individual features by horizon. |
| `data/processed/us_metro_transfer_success_correlations.csv` | Spearman correlations between station descriptors and transfer success. |
| `data/processed/us_metro_explainability_summary.json` | Compact machine-readable summary. |

## Transfer Success Summary

| Horizon | Median best skill vs persistence | Mean best skill vs persistence | Negative-skill metros | Metros where adaptation improved source-only | Most common best model |
|---:|---:|---:|---:|---:|---|
| 1h | 0.000 | 0.019 | 0 | 26 | Persistence |
| 6h | 0.110 | 0.115 | 0 | 30 | Source plus 6m target HGB |
| 24h | 0.137 | 0.130 | 0 | 27 | Source plus 6m target HGB |
| 48h | 0.188 | 0.183 | 0 | 26 | Source plus 3m target HGB |

Interpretation:

- The strongest horizon-level transfer story is 48h, where median skill against persistence is 0.188.
- The 6h, 24h, and 48h results all show positive median skill and widespread adaptation gains.
- The 1h result remains local persistence dominated, even though adaptation reduces source-only error in many metros.

## Feature-Group Importance

Feature importances come from the existing random-forest baseline. They are not SHAP values and should be reported as model-specific explanatory evidence.

| Horizon | PM2.5 history | Weather | Calendar | Station context |
|---:|---:|---:|---:|---:|
| 1h | 0.966 | 0.020 | 0.009 | 0.005 |
| 6h | 0.737 | 0.143 | 0.084 | 0.036 |
| 24h | 0.565 | 0.197 | 0.171 | 0.067 |
| 48h | 0.447 | 0.219 | 0.222 | 0.112 |

Interpretation:

- PM2.5 history dominates at 1h.
- Weather and calendar structure become material at 6h.
- By 24h and 48h, seasonal/calendar context and meteorology jointly explain much more of the forecast.
- Station context grows at 48h, consistent with cross-metro heterogeneity becoming more important as local autocorrelation decays.

## Top Individual Features

| Horizon | Dominant features |
|---:|---|
| 1h | Current PM2.5, 3h rolling PM2.5 mean, 1h lag, short rolling volatility. |
| 6h | Current PM2.5, 3h and 24h rolling means, humidity, pressure, day of year, wind speed, temperature. |
| 24h | Current PM2.5, day of year, 3h rolling mean, pressure, 48h lag, longitude, 24h lag, wind direction, temperature. |
| 48h | Day of year, current PM2.5, pressure, longitude, 24h rolling volatility, 3h rolling mean, 48h lag, 24h rolling mean. |

This supports a plausible mechanism: short-horizon forecasts are autoregressive; medium-horizon forecasts increasingly depend on seasonal, meteorological, and station-context signals.

## Transfer Failure and Success Examples

### Weak 24h Transfer Cases

| Metro | Station | Best model | Best skill vs persistence | Notes |
|---|---|---|---:|---|
| Corpus Christi | Corpus Christi Dona | Persistence | 0.000 | Persistence remains strongest. |
| LA PAZ | Alamo Lake | Persistence | 0.000 | Low PM2.5 burden and low event rate. |
| FOREST | Potawatomi | Source-only HGB | 0.012 | Weak gain despite source training. |
| Provo-Orem | Lindon | Source plus 1w target HGB | 0.051 | Adaptation helps but weakly. |
| WALLOWA | Enterprise - US Fore | Source plus 6m target HGB | 0.052 | Adaptation helps but weakly. |

### Strong 24h Transfer Cases

| Metro | Station | Best model | Best skill vs persistence |
|---|---|---|---:|
| Kansas City | Troost | Source plus 1m target HGB | 0.245 |
| Worcester | Worcester - Summer S | Source plus 1w target HGB | 0.239 |
| Springfield | Ware | Source plus 3m target HGB | 0.225 |
| Charlottesville | Albemarle HS | Source plus 1m target HGB | 0.210 |
| St. Joseph | St. Joseph | Source plus 3m target HGB | 0.203 |

## Descriptor Correlation Findings

These are exploratory Spearman correlations across only 30 metros, so they should be treated as hypothesis-generating.

Strongest patterns:

- At 6h, higher mean PM2.5 correlates with better transfer skill: Spearman `rho = 0.611`.
- At 6h, moderate-event rate correlates with better transfer skill: `rho = 0.605`.
- At 6h, PM2.5 p95 correlates with better transfer skill: `rho = 0.568`.
- At 1h, high PM2.5 burden also correlates with better skill, but 1h remains persistence dominated overall.
- Relative humidity mean is negatively correlated with skill at 1h and 6h, but this needs cautious interpretation.

Interpretation:

Transfer appears more useful where there is enough PM2.5 signal to learn beyond persistence. Very low-burden or idiosyncratic metros may remain persistence-dominated.

## Current Contribution Assessment

The work is still not groundbreaking, but it is stronger than before:

- It now has a reproducible US open-data benchmark.
- It has chronological, leave-metro-out, few-shot, event, uncertainty, and explainability analyses.
- It has a plausible mechanism: autoregression dominates short horizons, while weather, calendar, and station context become more important as the horizon grows.
- It has a bounded transfer claim with evidence and failure cases.

The strongest current paper framing is:

**A reproducible US metro PM2.5 benchmark showing that medium-horizon cross-metro transfer improves when source-metro training is combined with moderate local adaptation, with calibrated conformal intervals and interpretable horizon-dependent feature structure.**

## Next Academic Step

The next stage should be manuscript synthesis, not more modeling by default. The empirical result set is now sufficient for a first paper draft plan.

Recommended next process:

1. Build manuscript-ready tables from the existing CSV outputs.
2. Write a structured results narrative.
3. Update the literature matrix around transfer learning, PM2.5 forecasting, benchmark construction, conformal intervals, and explainability.
4. Then enter **Academic-Pipeline Stage 2: WRITE**.

---

Premises:
The analysis uses existing verified outputs from chronological baselines, few-shot adaptation, event/uncertainty evaluation, the US metro roster, the 2024-2025 PM2.5/weather panel, and random-forest feature importances.

Execution Path:
The script joined fold-level few-shot metrics with station descriptors, summarized per-horizon transfer success, aggregated feature importances into PM2.5 history, weather, calendar, and station-context groups, and computed exploratory station-descriptor correlations with transfer skill and adaptation gain.

Formal Conclusion:
Explainability and transfer-success analysis are complete. The project remains in Academic-Pipeline Stage 1: RESEARCH, but it now has enough empirical evidence to begin Stage 2 manuscript planning after literature-matrix strengthening.
