# Stage 2.5 Citation-Context Verification

Academic-pipeline status: Stage 2.5 INTEGRITY, citation-context verification.

Manuscript audited: `manuscript/pm25_transfer_mlwa_draft_v0_3.md`.

Verdict: PASS.

## Verification Basis

The audit checked every in-text citation context against one of the following evidence classes:

- Official documentation pages for OpenAQ and NASA POWER.
- Publisher or proceedings pages for peer-reviewed articles.
- Crossref DOI metadata where publisher landing pages were access-blocked but DOI metadata resolved cleanly.
- Source-role mapping from `docs/21_stage2_literature_expansion_and_caption_plan.md`.

## Citation-Context Audit

| Manuscript line | Citation keys | Manuscript claim checked | Verification basis | Verdict |
|---:|---|---|---|---|
| 17 | `openaq_docs`, `openaq_aws`, `nasa_power_api` | OpenAQ provides API documentation and an S3 archive; NASA POWER provides hourly meteorological data and UTC alignment. | OpenAQ docs list API entry points and AWS archive access. OpenAQ AWS docs specify archive bucket structure and measurement files. NASA POWER Hourly API documents hourly meteorological data and UTC or LST time standards. | PASS |
| 27 | `zhou2024pm25review` | PM2.5 deep-learning research has grown and needs standardized evaluation. | ScienceDirect page identifies the article as a PM2.5 deep-learning review, states it reviewed 118 papers, and describes the Dataset-Method-Experiment Standard framework. | PASS |
| 31 | `karimian2019mlpm25`, `di2019ensemblepm25` | Classical and hybrid ML remain relevant for PM2.5 forecasting and US PM2.5 modeling. | AAQR page states three ML approaches were evaluated for PM2.5 forecasts and highlights temporal dependence. Environment International page describes a contiguous-US PM2.5 ensemble using neural network, random forest, and gradient boosting with meteorology and other predictors. | PASS |
| 33 | `wang2019spatialbpnn` | Spatial correlation and exogenous predictors matter for PM2.5 modeling. | Scientific Reports page states the S-BPNN adds a spatial lag variable and uses ground monitors, satellite AOD, meteorology, emissions, land use, elevation, and population density. | PASS |
| 37 | `qi2019gclstm`, `wang2020pm25gnn`, `zhou2024mstgan` | Graph and spatiotemporal deep models are established PM2.5 or air-quality forecasting directions. | DOI and publisher metadata confirm GC-LSTM, PM2.5-GNN, and MSTGAN graph or spatiotemporal air-quality prediction articles. The MSTGAN page states dynamic graph modeling and multi-scale spatiotemporal graph attention. | PASS |
| 39 | `kim2023midlongstgnn`, `teng2023gnnlstm`, `zhao2025dggnn` | Later graph work emphasizes longer horizons, regional transport, geographic structure, wind-field structure, and graph interpretability. | Journal of Cleaner Production page identifies mid-to-long-term PM2.5 graph forecasting. Environment International page identifies 72-hour GNN-LSTM forecasting and regional transport. Environmental Modelling and Software page describes dynamic geographical graph construction using wind-field and geographic relationships. | PASS |
| 45 | `yao2024msvmtl` | Transfer learning is relevant for data-limited PM2.5 monitoring stations. | DOI metadata and publisher title identify multi-source transfer learning for enhanced PM2.5 forecasting at data-limited monitoring stations. | PASS |
| 47 | `liu2023pm25shift` | PM2.5 forecasting under distribution shift motivates stricter evaluation designs. | DOI metadata and publisher title identify PM2.5 forecasting under distribution shift using graph learning. The manuscript uses the source as problem framing, with no numerical claim. | PASS |
| 51 | `lei2018distributionfree`, `stankeviciute2021conformalts`, `gibbs2021adaptive` | Split conformal prediction supports distribution-free regression intervals; conformal forecasting extends to multi-horizon time series; adaptive conformal inference addresses shift. | DOI metadata confirms the distribution-free regression article. NeurIPS proceedings state conformal time-series forecasting gives lightweight uncertainty estimates for multi-horizon predictors. arXiv page states adaptive conformal inference handles distribution shift in online settings. | PASS |
| 57 | `malakouti2025actionable`, `teng2023gnnlstm`, `zhao2025dggnn` | Interpretable PM2.5 forecasting and physically meaningful graph construction support the manuscript's grouped-explainability framing. | Environmental Challenges page describes feature engineering and SHAP-based interpretation. Teng and Zhao pages support physical transport, source-receptor, wind-field, and geographic graph interpretation contexts. | PASS |
| 63 | `openaq_docs`, `openaq_aws` | OpenAQ metadata and S3 archive are the PM2.5 measurement source basis. | OpenAQ docs provide API access routes, and OpenAQ AWS docs specify archive bucket and measurement-file structure. | PASS |
| 65 | `nasa_power_api` | NASA POWER hourly API is the weather source and supports UTC alignment. | NASA POWER Hourly API documentation states the API returns hourly analysis-ready solar and meteorological data and supports UTC and LST time standards. | PASS |

## Issues Found

- No citation-context misrepresentation found.
- No citation used to support a numerical result from the manuscript's own experiment.
- No citation claims graph-model superiority for this manuscript.
- No citation claims global generalization for this manuscript.

## Remaining Integrity Tasks

- Convert citation style to the final *Machine Learning with Applications* format.
- Run the simulated peer-review stage after the user confirms Stage 2.5 completion.

---
Premises:
The v0.3 manuscript contains 12 cited contexts and 19 citation keys, all present in the bibliography and already passing mechanical DOI, URL, table, and figure checks.
Execution Path:
Each cited context was matched against official documentation, publisher pages, proceedings pages, DOI metadata, or the existing source-role plan.
Formal Conclusion:
Citation-context verification passes for the v0.3 draft, and Stage 2.5 integrity has no citation-context blocker.
