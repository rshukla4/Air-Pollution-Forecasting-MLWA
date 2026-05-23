# Work Plan

## Stage 1: Feasibility pilot

Status: complete for the two-station 2024-2025 pilot.

Deliverables:

- Confirm no-key OpenAQ S3 data access.
- Confirm NASA POWER weather access for station coordinates with `time-standard=UTC`.
- Build an OpenAQ S3 PM2.5 station inventory from measurement rows.
- Replace the Del Norte PM10 sample with a confirmed PM2.5 second pilot location.
- Build a two-station PM2.5/weather merge for New Delhi and one confirmed PM2.5 comparison station.
- Produce exploratory plots for PM2.5 seasonality, missingness, and weather correlation.

Acceptance criteria:

- At least two years of PM2.5 hourly data for New Delhi.
- At least one confirmed non-New-Delhi PM2.5 pilot location with 2024 and 2025 coverage. `locationid=2178` does not satisfy this unless a PM2.5 file is verified.
- At least two years of weather covariates aligned hourly in UTC.
- Inventory output records location id, station name, latitude, longitude, parameters observed, sampled coverage, metadata source, and sensor ids where available.
- Clean notebook or script that can reproduce the merged dataset.

## Stage 2: Station inventory

Status: US-focused benchmark collection complete for the first modeling pass. Monitor-first API search plus parallel S3 validation found 59 metadata-confirmed US benchmark candidates, then selected a 30-monitor roster across 30 metro or locality buckets. The global target-20 roster remains a prior exploratory artifact, but the active dataset is now US-focused.

Deliverables:

- Script to enumerate OpenAQ S3 location ids.
- Metadata table with location id, station name, lat/lon, parameters, first/last year, coverage.
- Candidate city list for cross-city experiments.

Acceptance criteria:

- 20 to 50 candidate cities with PM2.5 hourly coverage. Current active roster: 30 US PM2.5 monitors.
- Clear inclusion/exclusion criteria.
- Geographic diversity and source/target split rules defined before modeling. Current split unit should be metro/locality group.

## Stage 3: Baseline benchmark

Status: first chronological US metro baseline complete. The current benchmark trains on 2024, validates on January-June 2025, and tests on July-December 2025. Persistence, climatology, random forest, and sklearn histogram gradient boosting have been evaluated for 1h, 6h, 24h, and 48h horizons.

Deliverables:

- Persistence, seasonal naive, random forest, and LightGBM/XGBoost baselines.
- Chronological train/validation/test split.
- Metrics by city, horizon, and pollution regime. Current outputs include by-location rows in `data/processed/us_metro_baseline_metrics.csv` and concentration-band rows in `data/processed/us_metro_baseline_regime_metrics.csv`.

Acceptance criteria:

- Reproducible baseline table. Current output: `data/processed/us_metro_baseline_metrics.csv`.
- Persistence skill score reported. Current output includes MAE skill versus persistence by horizon and location.
- Remaining: add grouped leave-metro-out transfer baseline and event-aware high-PM2.5 metrics.

## Stage 4: Cross-city model

Status: leave-metro-out transfer and few-shot adaptation baselines complete. Source-only histogram gradient boosting improves aggregate MAE over persistence and target-only training at 6h, 24h, and 48h. Source-plus-target adaptation further improves the transfer baseline at 6h, 24h, and 48h.

Deliverables:

- Transfer-learning model.
- Graph construction variants.
- Zero-shot and few-shot target-city results.

Acceptance criteria:

- Evidence of where transfer helps and where it fails. Current evidence: transfer and adaptation help aggregate 6h, 24h, and 48h MAE, but not 1h MAE.
- Leave-city-out evaluation. Current output: `data/processed/us_metro_transfer_fold_metrics.csv`.
- Few-shot adaptation. Current output: `data/processed/us_metro_fewshot_fold_metrics.csv`.
- Remaining: graph construction variants and event-aware transfer metrics.

## Stage 5: Uncertainty and explainability

Status: uncertainty and explainability baselines complete. Source-calibrated conformal intervals reach near-90% held-out metro coverage, and adapted HGB gives narrower intervals than persistence at 6h, 24h, and 48h. Event-aware metrics are complete for thresholds 12 and 35 ug/m3. Feature-group and transfer-success analyses are complete.

Deliverables:

- Quantile or conformal prediction intervals.
- Calibration plots.
- Driver attribution analysis by city and pollution episode.

Acceptance criteria:

- Forecast intervals evaluated with quantitative coverage and width metrics. Current outputs: `data/processed/us_metro_interval_aggregate_metrics.csv` and `data/processed/us_metro_interval_fold_metrics.csv`.
- Event-aware metrics evaluated. Current outputs: `data/processed/us_metro_event_aggregate_metrics.csv` and `data/processed/us_metro_event_fold_metrics.csv`.
- Explanation findings tied to known meteorology/geography where possible. Current outputs: `data/processed/us_metro_feature_group_importance.csv`, `data/processed/us_metro_transfer_success_analysis.csv`, and `docs/15_explainability_transfer_analysis.md`.
- Remaining: optional calibration plots and manuscript-ready figure generation.

## Stage 6: Paper draft

Status: Stage 5 finalization complete. Manuscript-ready tables are stored in `reports/tables`, manuscript figures are stored in `reports/manuscript_figures`, the Stage 1 synthesis handoff is stored in `docs/17_stage1_research_synthesis_handoff.md`, and Stage 2 planning artifacts are stored in `docs/18_stage2_paper_configuration_record.md`, `docs/19_stage2_manuscript_outline_evidence_map.md`, `docs/20_stage2_argument_blueprint.md`, and `docs/21_stage2_literature_expansion_and_caption_plan.md`. A v0.1 draft scaffold is stored in `manuscript/pm25_transfer_mlwa_draft_v0_1.md`, the first full draft candidate is stored in `manuscript/pm25_transfer_mlwa_draft_v0_2.md`, the expanded full draft candidate is stored in `manuscript/pm25_transfer_mlwa_draft_v0_3.md`, the Stage 4 revised draft candidate is stored in `manuscript/pm25_transfer_mlwa_draft_v0_4.md`, and the journal-facing candidate is stored in `manuscript/pm25_transfer_mlwa_submission_candidate.md`. The Stage 2.5 integrity precheck report is stored in `docs/22_stage2_integrity_precheck_report.md`, the v0.3 citation-context verification report is stored in `docs/23_stage2_citation_context_verification.md`, the Stage 3 simulated peer review is stored in `docs/24_stage3_simulated_peer_review.md`, the Stage 4 revision response is stored in `docs/25_stage4_revision_response.md`, the v0.4 integrity precheck report is stored in `docs/26_stage4_v0_4_integrity_precheck_report.md`, the v0.4 citation-context verification report is stored in `docs/27_stage4_v0_4_citation_context_verification.md`, the Stage 3' re-review is stored in `docs/28_stage3prime_rereview.md`, the reproducibility supplement is stored in `docs/29_submission_reproducibility_supplement.md`, the final integrity report is stored in `docs/30_stage4_5_final_integrity_report.md`, and the Stage 5 finalization report is stored in `docs/31_stage5_finalize_report.md`.

Deliverables:

- Introduction and gap.
- Data and reproducibility section.
- Methods.
- Results.
- Discussion, limitations, and ethics.
- Code/data availability statement.

Target paper claim:

Cross-metro transfer and few-shot adaptation improve medium-horizon US urban PM2.5 forecasting when evaluated under held-out-metro and chronological splits, while interpretable feature-group analysis shows that longer horizons rely increasingly on meteorological, seasonal, and station-context signals.

Current academic-pipeline status:

Stage 5 FINALIZE is complete with a PASS final integrity verdict.
