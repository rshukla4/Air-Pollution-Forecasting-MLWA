# Stage 2 Manuscript Outline and Evidence Map

Academic-pipeline status: Stage 2 WRITE, Phase 2 architecture.

## Proposed Manuscript Structure

### 1. Introduction

Purpose:

Frame PM2.5 forecasting as an operational problem where robust cross-location performance matters more than within-site interpolation.

Core points:

- PM2.5 forecasting supports exposure awareness, public-health operations, and air-quality management.
- Open monitoring data creates a reproducible path for applied ML, but monitor coverage and metadata quality vary.
- Many spatiotemporal models optimize in-sample or same-network accuracy, while held-out-city transfer remains a harder test.
- The paper evaluates whether source training plus few-shot target adaptation improves US metro forecasting under chronological and leave-metro-out splits.

Evidence and citations:

- OpenAQ AWS archive and API docs for reproducible measurements and metadata.
- NASA POWER hourly API docs for UTC meteorological covariates.
- Liu et al. for distribution-shift framing.
- Yao et al. for low-data monitor transfer.

### 2. Related Work

Subsections:

- PM2.5 and air-quality forecasting.
- Spatiotemporal graph learning for air quality.
- Transfer learning and low-data monitoring stations.
- Forecast uncertainty and conformal prediction.
- Interpretable air-quality ML.

Evidence and citations:

- Wang et al. and Zhou et al. for graph forecasting context.
- Yao et al. for transfer learning.
- Lei et al. and Gibbs and Candes for conformal inference.
- Malakouti for explainability.

Stage 2 expansion requirement:

- Add 8 to 12 more peer-reviewed sources before the integrity gate.

### 3. Data and Study Design

Purpose:

Define the data sources, monitor selection logic, time alignment, and benchmark scope.

Core points:

- Active data are 30 US PM2.5 monitors across 30 metro or locality buckets.
- 2024 and 2025 are merged from OpenAQ PM2.5 measurements and NASA POWER weather.
- OpenAQ timestamps and NASA POWER weather are both aligned in UTC.
- 2024 forms the main training period; January to June 2025 forms validation; July to December 2025 forms testing.

Evidence:

- Table 1.
- `data/processed/us_metro_roster_2024_2025.csv`.
- `docs/10_us_metro_collection.md`.

### 4. Methods

Subsections:

- Forecasting targets and horizons.
- Feature construction.
- Chronological baselines.
- Leave-metro-out transfer design.
- Few-shot target adaptation.
- Event-screening metrics.
- Split-conformal interval construction.
- Feature-group importance.

Core methods:

- Forecast horizons: 1h, 6h, 24h, 48h.
- Baselines: persistence, climatology, random forest, histogram gradient boosting.
- Transfer: source-only HGB trained on all but one metro/locality.
- Few-shot adaptation: source plus target 2025 calibration windows.
- Event thresholds: 12 and 35 ug/m3.
- Uncertainty: split conformal residual intervals with alpha 0.1.

Evidence:

- `scripts/run_us_metro_baselines.py`.
- `scripts/run_us_metro_transfer_baseline.py`.
- `scripts/run_us_metro_fewshot_adaptation.py`.
- `scripts/run_us_metro_event_uncertainty.py`.
- `scripts/analyze_us_metro_transfer_explainability.py`.

### 5. Results

Subsections:

- Dataset coverage and benchmark validity.
- Chronological forecasting benchmark.
- Leave-metro-out transfer and few-shot adaptation.
- Event screening under rare high PM2.5.
- Conformal interval calibration.
- Feature-group explainability and transfer success.

Evidence:

- Table 1 through Table 7.
- Current result figures under `reports/figures`.
- Manuscript-specific figures to be generated during Stage 2.

### 6. Discussion

Core points:

- Medium-horizon transfer is the strongest empirical result.
- 1h forecasts are persistence-dominated because recent PM2.5 explains most variance.
- Longer horizons need weather, calendar, and station context.
- High-PM2.5 events need either larger rare-event corpora, threshold-specific objectives, or dedicated imbalance handling.
- Classical ML baselines form a defensible applied contribution because the evaluation is strict and reproducible.

### 7. Limitations

Required limitations:

- US-only scope.
- 30-monitor roster.
- Deep graph models excluded from current evidence package.
- Metadata enrichment depends on OpenAQ API availability.
- Split-conformal intervals are baseline uncertainty estimates under shift.
- Rare high-PM2.5 events constrain threshold-specific conclusions.

### 8. Reproducibility, Data Availability, and Ethics

Core points:

- Measurement data: OpenAQ public S3 archive.
- Metadata: OpenAQ v3 API with key-based access.
- Weather data: NASA POWER hourly API.
- Code: project scripts listed in README.
- Ethics: public environmental observations, no human subjects, avoid overstating policy or health impacts.

### 9. Conclusion

Core point:

The paper closes by positioning transfer and adaptation as useful for medium-horizon US PM2.5 forecasting, with interpretability and uncertainty results defining where operational trust is stronger or weaker.

## Evidence-to-Claim Map

| Claim | Required evidence | Draft location |
|---|---|---|
| Dataset is reproducible and UTC-aligned | Table 1, collection docs, OpenAQ and NASA POWER docs | Data and Study Design |
| Chronological baselines are strong and hard to beat at 1h | Table 2 | Results, baseline subsection |
| Few-shot transfer improves 6h, 24h, and 48h skill | Table 3 and Table 7 | Results, transfer subsection |
| High-PM2.5 event detection remains weak at longer horizons | Table 4 | Results, event subsection |
| Conformal intervals are close to 90 percent coverage | Table 5 | Results, uncertainty subsection |
| Longer horizons rely more on weather, calendar, and station context | Table 6 | Results, explainability subsection |

## Section Word Budget

| Section | Target words |
|---|---:|
| Abstract | 220 to 260 |
| Introduction | 800 to 1,000 |
| Related Work | 900 to 1,200 |
| Data and Study Design | 800 to 1,000 |
| Methods | 1,200 to 1,500 |
| Results | 1,300 to 1,700 |
| Discussion | 900 to 1,200 |
| Limitations, Ethics, Reproducibility | 600 to 900 |
| Conclusion | 250 to 400 |

---
Premises:
The Stage 1 evidence package provides data, model metrics, event metrics, uncertainty metrics, feature attribution, and a literature matrix.
Execution Path:
The outline assigns each manuscript section to concrete tables, scripts, source categories, and claim boundaries.
Formal Conclusion:
The manuscript architecture is ready for Stage 2 argument construction and full drafting.
