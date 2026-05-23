# Literature Matrix for Stage 1 Closeout

Academic-pipeline status: Stage 1 RESEARCH, final evidence synthesis checkpoint before Stage 2 WRITE.

## Framing Matrix

| Manuscript need | Verified source | Role in this paper | Current gap this project addresses |
|---|---|---|---|
| Distribution-shift framing for PM2.5 forecasting | Liu et al., 2023, DOI `10.1016/j.aiopen.2023.11.001` | Establishes that chronological distribution shift is a central stress test for spatiotemporal PM2.5 models. | This project tests a US-wide held-out-metro setting and keeps chronological validation/test separation. |
| Spatiotemporal graph baseline context | Wang et al., 2020, DOI `10.1145/3397536.3422208`; Zhou et al., 2024, DOI `10.1016/j.ins.2024.121072` | Shows the dominant graph-learning direction in air-quality forecasting. | Current Stage 1 results show strong non-deep baselines and define whether graph variants are worth adding in Stage 2 or a later experiment. |
| Low-data monitor transfer | Yao et al., 2024, DOI `10.1016/j.eswa.2023.121714` | Directly supports the data-limited station transfer problem. | This project evaluates source-only and few-shot target adaptation across 30 US metro/locality holdouts. |
| Explainable PM2.5 forecasting | Malakouti, 2025, DOI `10.1016/j.envc.2025.101290` | Supports the need to move from accuracy-only claims to actionable and interpretable PM2.5 forecasts. | Current feature-group evidence quantifies how PM2.5 history, weather, calendar, and station context shift across horizons. |
| Conformal uncertainty | Lei et al., 2018, DOI `10.1080/01621459.2017.1307116` | Grounds split-conformal prediction intervals for regression. | Current intervals are evaluated on held-out metros instead of only plotted. |
| Conformal inference under shift | Gibbs and Candes, 2021, DOI `10.48550/arXiv.2106.00170` | Supports the concern that interval guarantees need care under nonstationary or shifting data. | Current Stage 1 uses source-calibrated split conformal intervals as a baseline, leaving adaptive conformal variants as an optional Stage 2 extension. |
| Open measurements backbone | OpenAQ AWS archive docs | Confirms public S3 archive layout, measurement schema, and patch/update behavior. | Current data construction uses S3 as the reproducible historical backbone and the OpenAQ v3 API only for metadata enrichment. |
| Weather alignment risk | NASA POWER Hourly API docs | Confirms hourly API has UTC and Local Solar Time modes and defaults to LST unless specified. | Current data construction requests `time-standard=UTC` and joins to OpenAQ UTC timestamps. |

## Claim Boundary

The current claim should be written as a reproducible US-metro empirical study with global generalization left outside the present evidence boundary.

Supported claims:

- A metadata-screened US PM2.5 monitor roster can be assembled from OpenAQ plus NASA POWER without relying on private measurement data.
- Chronological non-deep baselines are competitive and establish a hard benchmark.
- Leave-metro-out transfer and few-shot adaptation improve medium-horizon MAE at 6h, 24h, and 48h.
- High-threshold PM2.5 event detection remains weak because positive examples are rare.
- Split-conformal intervals are close to nominal 90 percent coverage with narrower widths for adapted HGB at medium horizons.
- Feature-group importance shifts from PM2.5 history at 1h toward weather, calendar, and station context at 24h and 48h.

Out-of-scope claims:

- State-of-the-art graph-learning performance.
- Global cross-city transfer.
- Causal meteorology or emissions attribution.
- Public-health intervention impact.

## Stage 2 Literature Tasks

- Add 8 to 12 more peer-reviewed sources on transfer learning, PM2.5 forecasting, uncertainty, and interpretable air-quality ML.
- Decide whether graph models are required for the target contribution or whether a transparent transfer benchmark is the core paper.
- Add a citation-screening table with inclusion logic once the introduction and related-work sections are drafted.

---
Premises:
The current source base includes verified PM2.5 distribution-shift, transfer-learning, graph-learning, explainability, conformal-inference, OpenAQ, and NASA POWER sources.
Execution Path:
Each source is mapped to a manuscript need and to a bounded empirical claim already supported by Stage 1 artifacts.
Formal Conclusion:
The literature matrix is sufficient for Stage 2 outline drafting, but the final manuscript still needs a broader related-work expansion before submission.
