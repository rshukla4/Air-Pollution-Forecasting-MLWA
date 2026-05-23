# Stage 2 Argument Blueprint

Academic-pipeline status: Stage 2 WRITE, Phase 3 argument construction.

## Central Thesis

Cross-metro transfer and few-shot adaptation improve medium-horizon US PM2.5 forecasting under strict chronological and held-out-metro evaluation, and feature-group analysis explains why the benefit appears mainly beyond the 1h horizon.

## Claim-Evidence-Reasoning Chains

### Chain 1: Reproducible benchmark construction

Claim:

The study provides a reproducible benchmark for US metro PM2.5 forecasting.

Evidence:

- 2024 dataset: 255,866 rows, 30 locations, 30 metro/locality buckets, 0 missing weather rows.
- 2025 dataset: 255,826 rows, 30 locations, 30 metro/locality buckets, 0 missing weather rows.
- Weather covariates are aligned in UTC.
- OpenAQ S3 provides the historical measurement backbone.

Reasoning:

A benchmark needs enough spatial diversity, multi-year temporal coverage, and reproducible data access. The 30-monitor roster and two-year measurement/weather merge satisfy the minimum benchmark standard for the present US-focused empirical claim.

### Chain 2: Chronological baselines define a hard reference

Claim:

Classical baselines are strong enough to serve as a serious benchmark.

Evidence:

- 1h best model: random forest, MAE 1.121, skill 0.027 versus persistence.
- 6h best model: histogram gradient boosting, MAE 2.577, skill 0.129.
- 24h best model: histogram gradient boosting, MAE 3.392, skill 0.127.
- 48h best model: histogram gradient boosting, MAE 3.795, skill 0.178.

Reasoning:

The baseline table shows that short-horizon forecasting is close to persistence, while medium horizons provide room for learned models. This split prevents the paper from overstating transfer benefits at 1h.

### Chain 3: Transfer and adaptation help at medium horizons

Claim:

Few-shot adaptation improves leave-metro-out transfer at 6h, 24h, and 48h.

Evidence:

- 6h best few-shot MAE: 2.633, skill 0.110, adaptation improves source-only in 30 of 30 metros.
- 24h best few-shot MAE: 3.471, skill 0.107, adaptation improves source-only in 27 of 30 metros.
- 48h best few-shot MAE: 3.877, skill 0.160, adaptation improves source-only in 26 of 30 metros.
- 1h best model remains persistence.

Reasoning:

The model hierarchy changes across horizons. The 1h result implies recent measurements dominate; the 6h to 48h results show that source data plus limited target information can improve beyond persistence when the forecast target is less purely autoregressive.

### Chain 4: Event results expose operational limits

Claim:

Rare high-PM2.5 event detection is a limitation of the present benchmark.

Evidence:

- At 35 ug/m3, prevalence is about 0.9 percent across horizons.
- 24h high-threshold AUPRC is 0.159 with persistence as best model.
- 48h high-threshold AUPRC is 0.075 with persistence as best model.

Reasoning:

Rare-event prevalence constrains threshold-specific screening performance. The result supports caution in operational warning claims and motivates future imbalance-aware objectives.

### Chain 5: Interval forecasts are calibrated baselines

Claim:

Source-calibrated split-conformal intervals provide a usable uncertainty baseline for held-out metros.

Evidence:

- 1h selected interval coverage: 0.893, mean width 5.187.
- 6h selected interval coverage: 0.899, mean width 10.899.
- 24h selected interval coverage: 0.903, mean width 13.609.
- 48h selected interval coverage: 0.903, mean width 14.643.

Reasoning:

The intervals are close to the nominal 90 percent target and provide empirical coverage evidence across held-out metros. Under distribution shift, this should be framed as baseline calibration evidence rather than a guarantee of deployment performance.

### Chain 6: Explainability clarifies horizon-specific signal use

Claim:

The medium-horizon transfer result is consistent with a changing feature structure across horizons.

Evidence:

- PM2.5 history importance declines from 0.966 at 1h to 0.447 at 48h.
- Weather importance rises from 0.020 at 1h to 0.219 at 48h.
- Calendar importance rises from 0.009 at 1h to 0.222 at 48h.
- Station-context importance rises from 0.005 at 1h to 0.112 at 48h.

Reasoning:

Short-horizon PM2.5 forecasting is mostly autoregressive. As the horizon lengthens, meteorology, seasonality, and station context become more informative. This explains why transfer and adaptation have stronger value at medium horizons.

## Counterarguments and Responses

Counterargument:

The paper excludes deep graph models, so its contribution may look incremental.

Response:

The contribution is a strict, reproducible, open-data transfer benchmark with uncertainty and explainability baselines. Deep graph comparisons can be introduced later, but the current evidence already supports an applied ML contribution.

Counterargument:

Thirty monitors may be too small for broad claims.

Response:

The claim is US-metro scoped and benchmark-oriented. The paper should present the roster as a controlled empirical study rather than a universal forecast model.

Counterargument:

OpenAQ metadata and monitor naming can be inconsistent.

Response:

The study documents metadata screening, S3 measurement verification, and the final roster. The metadata dependence becomes a reproducibility limitation rather than a hidden weakness.

## Drafting Rule

Every results paragraph must follow this order:

1. State the comparison.
2. Give the table-backed number.
3. Interpret the number.
4. State the claim boundary.

---
Premises:
The Stage 1 result tables define the numeric evidence for dataset construction, baselines, transfer, event screening, uncertainty, and explainability.
Execution Path:
The argument blueprint turns each supported numeric result into a claim-evidence-reasoning chain and names the main counterarguments.
Formal Conclusion:
Stage 2 has a defensible argument structure for full manuscript drafting.
