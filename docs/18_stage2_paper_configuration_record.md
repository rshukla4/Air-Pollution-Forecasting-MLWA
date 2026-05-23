# Stage 2 Paper Configuration Record

Academic-pipeline status: Stage 2 WRITE, Phase 0 configuration.

## Paper Identity

Working title:

Transferable and Explainable Spatiotemporal Forecasting of Urban PM2.5 Using OpenAQ, NASA POWER, and Open Geospatial Context

Short title:

Transferable US-Metro PM2.5 Forecasting

Target outlet:

Machine Learning with Applications

Paper type:

Applied machine-learning research article with reproducible empirical benchmark.

Discipline:

Environmental machine learning, air-quality forecasting, spatiotemporal prediction, open-data science.

Citation style:

Elsevier numeric or author-year style to be finalized after journal template selection. Current draft uses citation keys from `references/sources.bib`.

Output format:

Markdown draft first, then LaTeX or DOCX after integrity verification.

Target length:

6,000 to 8,000 words, excluding references and tables.

## Core Research Question

Can cross-metro transfer and few-shot target adaptation improve medium-horizon PM2.5 forecasting across US monitoring sites when the evaluation uses chronological splits, held-out metro/locality splits, UTC-aligned weather covariates, and interpretable feature-group analysis?

## Contribution Statement

The paper contributes:

- A reproducible US-metro PM2.5 forecasting benchmark using OpenAQ S3 measurements, OpenAQ v3 metadata enrichment, and NASA POWER hourly meteorology.
- A chronological and leave-metro-out evaluation protocol for 1h, 6h, 24h, and 48h PM2.5 forecasting.
- Evidence that source-plus-target few-shot adaptation improves medium-horizon forecasting skill at 6h, 24h, and 48h.
- Event-screening and split-conformal interval baselines that expose operational limits under rare high-PM2.5 events.
- Feature-group analysis showing the horizon-dependent transition from PM2.5 history toward weather, calendar, and station-context signals.

## Evidence Boundary

Included evidence:

- 30 US PM2.5 monitors across 30 metro or locality buckets.
- 2024 and 2025 hourly measurement/weather merge.
- Chronological benchmark.
- Leave-metro-out transfer benchmark.
- Few-shot target adaptation benchmark.
- PM2.5 event ranking at 12 and 35 ug/m3.
- Source-calibrated split-conformal intervals.
- Feature-group importance and transfer-success analysis.

Excluded evidence claims:

- Global generalization.
- Deep graph model superiority.
- Causal source attribution.
- Public-health intervention impact.
- Regulatory compliance performance.

## Required Tables

- Table 1: Dataset summary, `reports/tables/table_01_dataset_summary.csv`.
- Table 2: Chronological baselines, `reports/tables/table_02_chronological_baselines.csv`.
- Table 3: Transfer and few-shot summary, `reports/tables/table_03_transfer_fewshot_summary.csv`.
- Table 4: Event screening, `reports/tables/table_04_event_screening.csv`.
- Table 5: Conformal intervals, `reports/tables/table_05_conformal_intervals.csv`.
- Table 6: Feature-group importance, `reports/tables/table_06_feature_group_importance.csv`.
- Table 7: Transfer-success summary, `reports/tables/table_07_transfer_success_summary.csv`.

## Required Figures

Current figure candidates:

- Dataset coverage by monitor and month.
- Daily PM2.5 time series for 2024 and 2025.
- Horizon-by-model MAE comparison.
- Leave-metro-out skill distribution.
- Interval coverage and width by horizon.
- Feature-group importance by horizon.

Needed before Stage 2 completion:

- Generate manuscript-specific result figures from the same processed metric files.
- Ensure each figure has a script, caption, and direct table or CSV trace.

## Stage 2 Quality Gates

- Every numeric claim must trace to `reports/tables` or `data/processed`.
- Every literature claim must map to `references/sources.bib` or a verified source added during Stage 2.
- The abstract must include scope, data, method, result, and limitation.
- The discussion must keep the US-only and non-deep-model evidence boundary explicit.
- The draft must be ready for Stage 2.5 integrity verification.

---
Premises:
The Stage 1 handoff defines the evidence package, target outlet, empirical scope, and claim boundary.
Execution Path:
This configuration record converts those elements into an academic-paper Phase 0 record with paper type, target, contribution, evidence boundary, tables, figures, and quality gates.
Formal Conclusion:
Stage 2 WRITE has a valid configuration record and can proceed to manuscript architecture.
