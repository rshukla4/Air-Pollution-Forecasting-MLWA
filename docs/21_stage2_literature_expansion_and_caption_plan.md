# Stage 2 Literature Expansion and Caption Plan

Academic-pipeline status: Stage 2 WRITE, related-work expansion and figure-caption polishing.

## Added Source Roles

| Source key | Verified role in draft |
|---|---|
| `zhou2024pm25review` | Review-level support for PM2.5 deep-learning model families and the need for standardized evaluation. |
| `karimian2019mlpm25` | Classical and hybrid ML PM2.5 forecasting baseline context. |
| `di2019ensemblepm25` | US PM2.5 ensemble modeling and uncertainty context. |
| `wang2019spatialbpnn` | Spatial correlation and exogenous-variable support for PM2.5 modeling. |
| `qi2019gclstm` | Early GC-LSTM spatiotemporal PM2.5 forecasting baseline. |
| `kim2023midlongstgnn` | Mid-to-long-term PM2.5 graph forecasting context. |
| `teng2023gnnlstm` | 72-hour graph deep learning and regional transport context. |
| `zhao2025dggnn` | Dynamic geographical graph forecasting and interpretability context. |
| `stankeviciute2021conformalts` | Time-series conformal forecasting support for multi-horizon interval discussion. |

## Figure Caption Plan

| Figure | File | Manuscript caption |
|---|---|---|
| Figure 1 | `figure_01_chronological_baseline_mae.png` | Chronological benchmark MAE for persistence and the best learned baseline at each horizon. |
| Figure 2 | `figure_02_transfer_fewshot_performance.png` | Leave-metro-out transfer performance comparing persistence, source-only HGB, and best few-shot adaptation. |
| Figure 3 | `figure_03_event_screening_auprc.png` | Best AUPRC by horizon for moderate and high PM2.5 event thresholds. |
| Figure 4 | `figure_04_conformal_intervals.png` | Selected split-conformal coverage and mean interval width by forecast horizon. |
| Figure 5 | `figure_05_feature_group_importance.png` | Grouped feature importance by horizon for PM2.5 history, weather, calendar, and station context. |

## Stage 2 Drafting Impact

The v0.3 draft should:

- Expand Related Work from four paragraphs into structured subsections.
- Cite all nine newly added sources where they directly support a method or evaluation gap.
- Convert bare figure file references into formal caption blocks.
- Preserve the evidence boundary: US-only, 30 monitors, classical models, no graph-model superiority claim.

---
Premises:
The v0.2 draft had a complete structure but limited related-work coverage and informal figure references.
Execution Path:
This plan maps newly verified sources and generated figures to specific manuscript roles before draft expansion.
Formal Conclusion:
The v0.3 draft can expand scholarly framing and caption quality without changing the empirical claim boundary.
