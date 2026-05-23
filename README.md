# Air Pollution Forecasting for MLWA

Created: 2026-05-20

Working title:

**Transferable and Explainable Spatiotemporal Forecasting of Urban PM2.5 Using OpenAQ, NASA POWER, and Open Geospatial Context**

Target outlet: *Machine Learning with Applications*.

## Project status

This folder is the starting research workspace for a reproducible applied ML paper. The current direction is strong because it combines:

- Abundant open air-quality observations from OpenAQ.
- Global meteorological covariates from NASA POWER.
- Socioeconomic context from the World Bank and geospatial context from OpenStreetMap.
- A clear ML contribution: cross-city transfer, uncertainty, and explainability under distribution shift.

## Current files

- `docs/00_research_brief.md`: research question, novelty, target contribution.
- `docs/01_data_sources.md`: data source inventory and access notes.
- `docs/02_methodology_blueprint.md`: proposed model, baselines, evaluation design.
- `docs/03_literature_seed.md`: first literature seed with citation notes.
- `docs/04_work_plan.md`: staged plan from pilot to manuscript.
- `docs/05_stage1_research_scoping.md`: Stage 1 scoping, risk controls, and pilot candidate status.
- `docs/06_stage1_eda_report.md`: Stage 1 exploratory data analysis summary.
- `docs/07_stage2_inventory_expansion.md`: preliminary broader PM2.5 station inventory expansion.
- `docs/08_phase2_source_investigation.md`: verified Phase 2 source base and evidence gaps.
- `docs/09_monitor_first_collection.md`: accelerated monitor-first target-20 collection run.
- `docs/10_us_metro_collection.md`: US-focused 30-monitor metro collection run and merged dataset outputs.
- `docs/11_baseline_benchmark.md`: first US metro PM2.5 forecasting baseline benchmark.
- `docs/12_leave_metro_out_transfer.md`: first leave-metro-out transfer baseline.
- `docs/13_fewshot_adaptation.md`: few-shot target-metro adaptation experiment.
- `docs/14_event_uncertainty.md`: PM2.5 exceedance-event and conformal-interval evaluation.
- `docs/15_explainability_transfer_analysis.md`: transfer-success, failure-case, and feature-group explainability analysis.
- `docs/16_literature_matrix.md`: Stage 1 literature matrix and claim-boundary map.
- `docs/17_stage1_research_synthesis_handoff.md`: Stage 1 research synthesis and Stage 2 writing handoff.
- `docs/18_stage2_paper_configuration_record.md`: Stage 2 paper configuration record.
- `docs/19_stage2_manuscript_outline_evidence_map.md`: manuscript outline and evidence map.
- `docs/20_stage2_argument_blueprint.md`: claim-evidence-reasoning blueprint.
- `docs/21_stage2_literature_expansion_and_caption_plan.md`: literature expansion and caption plan.
- `docs/22_stage2_integrity_precheck_report.md`: mechanical integrity precheck for the v0.3 draft.
- `docs/23_stage2_citation_context_verification.md`: citation-context verification report.
- `docs/24_stage3_simulated_peer_review.md`: simulated peer-review package and editorial decision.
- `docs/25_stage4_revision_response.md`: Stage 4 revision response and reviewer-issue mapping.
- `docs/26_stage4_v0_4_integrity_precheck_report.md`: v0.4 pre-re-review integrity precheck.
- `docs/27_stage4_v0_4_citation_context_verification.md`: v0.4 citation-context verification.
- `docs/28_stage3prime_rereview.md`: Stage 3' verification re-review and decision.
- `docs/29_submission_reproducibility_supplement.md`: submission reproducibility supplement.
- `docs/30_stage4_5_final_integrity_report.md`: final integrity report for the journal-facing submission candidate.
- `docs/31_stage5_finalize_report.md`: final submission package inventory and Stage 5 handoff.
- `docs/32_integrated_submission_package_audit.md`: audit report for the integrated manuscript and submission package.
- `manuscript/pm25_transfer_mlwa_draft_v0_1.md`: first manuscript scaffold and partial draft.
- `manuscript/pm25_transfer_mlwa_draft_v0_4.md`: Stage 4 revised manuscript candidate.
- `manuscript/pm25_transfer_mlwa_submission_candidate.md`: journal-facing Markdown submission candidate.
- `scripts/openaq_s3_probe.py`: no-key OpenAQ S3 archive access probe.
- `scripts/nasa_power_probe.py`: NASA POWER hourly weather access probe.
- `scripts/openaq_s3_inventory.py`: no-key PM2.5 station inventory and optional OpenAQ API metadata enrichment.
- `scripts/build_pm25_weather_pilot.py`: UTC PM2.5 plus NASA POWER pilot merge builder.
- `scripts/explore_pm25_weather_pilot.py`: Stage 1 EDA summary and figure generator.
- `scripts/screen_openaq_candidates.py`: preliminary PM2.5 inventory screening.
- `scripts/screen_full_year_candidates.py`: full-year coverage screening for candidate stations.
- `scripts/enrich_openaq_metadata.py`: OpenAQ v3 metadata enrichment using `OPENAQ_API_KEY`.
- `scripts/join_candidate_metadata.py`: benchmark eligibility join for coverage and metadata.
- `scripts/openaq_api_candidate_search.py`: OpenAQ v3 PM2.5 monitor candidate search.
- `scripts/monitor_first_collection.py`: accelerated API-first, parallel S3 validation pipeline.
- `scripts/select_us_metro_roster.py`: US metro-diverse benchmark roster selector.
- `scripts/run_us_metro_baselines.py`: feature engineering and baseline forecasting benchmark.
- `scripts/run_us_metro_transfer_baseline.py`: leave-metro-out source versus target baseline experiment.
- `scripts/run_us_metro_fewshot_adaptation.py`: source-plus-target few-shot adaptation benchmark.
- `scripts/run_us_metro_event_uncertainty.py`: event-aware metrics and split-conformal interval evaluation.
- `scripts/analyze_us_metro_transfer_explainability.py`: transfer-success and feature-group analysis.
- `scripts/analyze_transfer_statistical_support.py`: paired metro-level transfer statistics with bootstrap intervals and sign tests.
- `scripts/build_submission_candidate.py`: APA-style citation and submission-candidate builder.
- `scripts/audit_submission_candidate.py`: final integrity audit for the journal-facing candidate.
- `scripts/build_manuscript_result_tables.py`: manuscript-ready table builder for the Stage 1 evidence package.
- `scripts/build_manuscript_figures.py`: manuscript figure builder from `reports/tables`.
- `data/raw/`: small downloaded samples used to verify access.
- `reports/tables/`: manuscript-ready Stage 1 result tables.
- `reports/manuscript_figures/`: manuscript-specific result figures.
- `submission/`: operational submission package with integrated DOCX manuscript, DOCX cover letter draft, DOCX supplement, figures, tables, checklist, and zip archive.

## Important access note

OpenAQ v3 API access requires a free API key in the `X-API-Key` header. However, the OpenAQ S3 archive is publicly readable without credentials and is the preferred reproducible data backbone for historical measurements.

## Current benchmark data

The active benchmark data is now US-focused: 30 metadata-confirmed AirNow PM2.5 government monitors selected across 30 metro or locality buckets.

| Dataset | Rows | Locations | Weather missing |
|---|---:|---:|---:|
| `data/processed/us_metro_pm25_weather_2024.csv` | 255,866 | 30 | 0 |
| `data/processed/us_metro_pm25_weather_2025.csv` | 255,826 | 30 | 0 |

The roster is stored at `data/processed/us_metro_roster_2024_2025.csv`.

Current baseline result: random forest is best at 1h MAE, and sklearn histogram gradient boosting is best at 6h, 24h, and 48h MAE. Full metrics are stored at `data/processed/us_metro_baseline_metrics.csv`; concentration-band metrics are stored at `data/processed/us_metro_baseline_regime_metrics.csv`.

Current transfer result: leave-metro-out source training with histogram gradient boosting improves aggregate MAE over persistence and target-only training at 6h, 24h, and 48h. Transfer metrics are stored at `data/processed/us_metro_transfer_aggregate_metrics.csv` and `data/processed/us_metro_transfer_fold_metrics.csv`.

Current few-shot result: source-plus-target adaptation improves the transfer baseline at 6h, 24h, and 48h. The best aggregate models use 6 months of target data at 6h and 48h, and 3 months of target data at 24h. Few-shot metrics are stored at `data/processed/us_metro_fewshot_aggregate_metrics.csv` and `data/processed/us_metro_fewshot_fold_metrics.csv`.

Current event and uncertainty result: adapted HGB improves moderate-event ranking at 1h, 6h, and 48h, but high-PM2.5 event detection remains weak. Split-conformal intervals reach near-90% held-out metro coverage with narrower intervals than persistence at 6h, 24h, and 48h.

Current explainability result: PM2.5 history dominates short-horizon forecasts, while weather, calendar, and station context become increasingly important at 24h and 48h. Transfer success is strongest at medium horizons and appears more useful where the target metro has enough PM2.5 signal beyond persistence.

Current academic-pipeline status: Stage 5 FINALIZE is complete. The final integrity verdict for `manuscript/pm25_transfer_mlwa_submission_candidate.md` is PASS. The operational submission package is stored in `submission/`, and the integrated manuscript with inline tables and embedded figures is stored as `submission/MLWA_PM25_submission_manuscript.docx`.

Stage 2.5 INTEGRITY passed with notes for v0.3, Stage 4 pre-re-review integrity preparation passed with notes for v0.4, Stage 4.5 FINAL INTEGRITY passed for the journal-facing submission candidate, and Stage 5 FINALIZE is complete. The candidate now uses APA-style author-year citations and an alphabetized reference list.

Current manuscript table package: `reports/tables/table_01_dataset_summary.csv` through `reports/tables/table_08_transfer_statistical_support.csv`.

## Reproduce the pilot

Run the probes, then build a station inventory for candidate cities:

```powershell
python .\scripts\openaq_s3_probe.py
python .\scripts\nasa_power_probe.py
python .\scripts\openaq_s3_inventory.py --parameter pm25 --location-ids 8118,1000 --years 2024 --months-per-year 1 --days-per-month 31 --out data\processed\openaq_pm25_inventory_pilot_month.csv
python .\scripts\build_pm25_weather_pilot.py --location-ids 8118,1000 --year 2024 --out data\processed\pm25_weather_pilot_2024.csv --summary-out data\processed\pm25_weather_pilot_2024_summary.json
python .\scripts\build_pm25_weather_pilot.py --location-ids 8118,1000 --year 2025 --out data\processed\pm25_weather_pilot_2025.csv --summary-out data\processed\pm25_weather_pilot_2025_summary.json
python .\scripts\explore_pm25_weather_pilot.py
```

Current Stage 1 correction: `locationid=2178` is a PM10 schema/access sample, not a PM2.5 pilot station. The current confirmed PM2.5 pilot pair is New Delhi `locationid=8118` and Presque Isle Riverside `locationid=1000`.
