# Stage 4 Citation-Context Verification

Academic-pipeline status: Stage 4 integrity preparation before Stage 3' RE-REVIEW.

Manuscript audited: `manuscript/pm25_transfer_mlwa_draft_v0_4.md`.

Verdict: PASS.

## Verification Basis

The audit checked every in-text citation context against one of the following evidence classes:

- Official documentation pages for OpenAQ and NASA POWER.
- Publisher or proceedings pages for peer-reviewed articles.
- Crossref DOI metadata where publisher landing pages were access-blocked but DOI metadata resolved cleanly.
- Source-role mapping from `docs/21_stage2_literature_expansion_and_caption_plan.md`.
- Prior citation-context verification in `docs/23_stage2_citation_context_verification.md`, rechecked against the v0.4 line positions and wording.

## Citation-Context Audit

| Manuscript line | Citation keys | Manuscript claim checked | Verification basis | Verdict |
|---:|---|---|---|---|
| 17 | `openaq_docs`, `openaq_aws`, `nasa_power_api` | OpenAQ provides public air-quality measurement and metadata access; OpenAQ S3 provides historical measurement files; NASA POWER provides hourly meteorological covariates and UTC alignment. | OpenAQ documentation describes API access and OpenAQ AWS archive access. NASA POWER temporal API documentation describes hourly meteorological data and UTC or LST time standards. | PASS |
| 27 | `zhou2024pm25review` | PM2.5 forecasting research includes multiple model families and recent reviews call for standardized dataset, method, and experiment evaluation. | The source-role map and publisher metadata identify this source as a PM2.5 deep-learning review with standardized evaluation framing. | PASS |
| 31 | `karimian2019mlpm25`, `di2019ensemblepm25` | Classical and hybrid ML remain relevant for PM2.5 forecasting and US PM2.5 modeling; ensemble and tree-based baselines are appropriate hard baselines. | The Karimian source supports ML PM2.5 forecasting baseline context. The Di source supports US PM2.5 ensemble modeling with neural network, random forest, gradient boosting, meteorology, and other predictors. | PASS |
| 33 | `wang2019spatialbpnn` | Spatial correlation and exogenous predictors matter for PM2.5 modeling. | The source-role map identifies this source as supporting spatial correlation and exogenous-variable use in PM2.5 modeling. | PASS |
| 37 | `qi2019gclstm`, `wang2020pm25gnn`, `zhou2024mstgan` | Graph and spatiotemporal deep models are established PM2.5 or air-quality forecasting directions. | DOI and publisher metadata identify GC-LSTM, PM2.5-GNN, and multi-scale spatiotemporal graph attention air-quality prediction work. | PASS |
| 39 | `kim2023midlongstgnn`, `teng2023gnnlstm`, `zhao2025dggnn` | Later graph work emphasizes longer horizons, regional transport, geographical or wind-field structure, and graph interpretability. | Publisher and DOI metadata identify mid-to-long-term PM2.5 graph forecasting, 72-hour GNN-LSTM forecasting with regional transport, and dynamic geographical graph construction with wind-field and geographic relationships. | PASS |
| 45 | `yao2024msvmtl` | Transfer learning is relevant for PM2.5 forecasting at data-limited monitoring stations. | DOI metadata and source-role mapping identify multi-source transfer learning for enhanced PM2.5 forecasting at data-limited stations. | PASS |
| 47 | `liu2023pm25shift` | PM2.5 forecasting under distribution shift motivates stricter evaluation designs. | DOI metadata identifies the source as PM2.5 forecasting under distribution shift using graph learning. The manuscript uses the source for problem framing, not for numerical support. | PASS |
| 51 | `lei2018distributionfree`, `stankeviciute2021conformalts`, `gibbs2021adaptive` | Split conformal prediction supports distribution-free regression intervals; conformal forecasting extends to multi-horizon time series; adaptive conformal inference addresses shift. | DOI and proceedings metadata support distribution-free predictive inference, conformal time-series forecasting, and adaptive conformal inference under distribution shift. | PASS |
| 57 | `malakouti2025actionable`, `teng2023gnnlstm`, `zhao2025dggnn` | Interpretable PM2.5 forecasting and physically meaningful graph construction support grouped explainability framing. | Source-role mapping identifies feature engineering and SHAP-oriented PM2.5 interpretation, regional transport graph framing, and dynamic geographical graph construction with interpretability relevance. | PASS |
| 63 | `openaq_docs`, `openaq_aws` | OpenAQ metadata and S3 archive are the PM2.5 measurement source basis. | OpenAQ documentation supports metadata/API access, and OpenAQ AWS documentation supports archive measurement-file access. | PASS |
| 65 | `nasa_power_api` | NASA POWER hourly API is the weather source and supports UTC alignment. | NASA POWER temporal API documentation supports hourly meteorological variables and UTC or LST time-standard selection. | PASS |

## Issues Found

- No citation-context misrepresentation found.
- No citation is used to support a manuscript numerical result from the project's own experiments.
- No citation claims graph-model superiority for this manuscript.
- No citation claims global generalization for this manuscript.
- No citation is used to imply regulatory readiness, public-health intervention impact, or causal emissions attribution.

## Remaining Integrity Tasks

- Convert citation style to the final *Machine Learning with Applications* format.

---
Premises:
The v0.4 manuscript contains 12 cited contexts and 19 citation keys, all present in the bibliography and already passing mechanical DOI, URL, table, and figure checks.
Execution Path:
Each cited context was matched against official documentation, publisher pages, proceedings pages, DOI metadata, the source-role plan, and the prior v0.3 citation-context verification.
Formal Conclusion:
Citation-context verification passes for the v0.4 draft, and Stage 4 integrity preparation has no citation-context blocker.
