# Stage 1 Research Synthesis and Stage 2 Handoff

Academic-pipeline status: Stage 1 RESEARCH closeout. The next pipeline step is Stage 2 WRITE.

## Research Position

Working title:

Transferable and Explainable Spatiotemporal Forecasting of Urban PM2.5 Using OpenAQ, NASA POWER, and Open Geospatial Context

Current empirical scope:

- Geography: United States.
- Monitoring network: 30 metadata-confirmed PM2.5 monitors across 30 metro or locality buckets.
- Years: 2024 and 2025.
- Forecast horizons: 1h, 6h, 24h, 48h.
- Core split: train on 2024, validate on January to June 2025, test on July to December 2025.
- Transfer split: leave one metro/locality out.

## Manuscript-Ready Tables

The table package is stored in `reports/tables`.

| Table | File | Purpose |
|---|---|---|
| 1 | `table_01_dataset_summary.csv` | Dataset size, coverage, and UTC time span by year. |
| 2 | `table_02_chronological_baselines.csv` | Best chronological baseline by horizon. |
| 3 | `table_03_transfer_fewshot_summary.csv` | Persistence, source-only, and best few-shot transfer summary. |
| 4 | `table_04_event_screening.csv` | Best PM2.5 event ranking model by threshold and horizon. |
| 5 | `table_05_conformal_intervals.csv` | Selected split-conformal interval model by horizon. |
| 6 | `table_06_feature_group_importance.csv` | Feature-group importance by horizon. |
| 7 | `table_07_transfer_success_summary.csv` | Held-out metro transfer-success summary. |

## Main Empirical Findings

1. Chronological forecasting baseline:
   - 1h best MAE: random forest, 1.121.
   - 6h best MAE: histogram gradient boosting, 2.577.
   - 24h best MAE: histogram gradient boosting, 3.392.
   - 48h best MAE: histogram gradient boosting, 3.795.

2. Leave-metro-out transfer:
   - 1h remains persistence-dominated.
   - 6h best few-shot MAE: 2.633, skill 0.110 versus persistence.
   - 24h best few-shot MAE: 3.471, skill 0.107 versus persistence.
   - 48h best few-shot MAE: 3.877, skill 0.160 versus persistence.

3. Transfer-success structure:
   - Adaptation improves source-only in 30 of 30 metros at 6h.
   - Adaptation improves source-only in 27 of 30 metros at 24h.
   - Adaptation improves source-only in 26 of 30 metros at 48h.
   - Zero horizons have negative median best skill versus persistence.

4. Event screening:
   - Moderate events at 12 ug/m3 are strongest at 1h and 6h.
   - High events at 35 ug/m3 have very low prevalence, about 0.9 percent, and weak long-horizon AUPRC.

5. Uncertainty:
   - Selected split-conformal models reach approximately 0.893 to 0.903 coverage.
   - Adapted HGB gives narrower intervals than persistence at 6h, 24h, and 48h.

6. Explainability:
   - PM2.5 history contributes 0.966 of feature importance at 1h.
   - At 48h, PM2.5 history drops to 0.447 while weather, calendar, and station context rise to 0.219, 0.222, and 0.112.

## Stage 2 Drafting Claim

Recommended paper claim:

Cross-metro transfer and few-shot adaptation improve medium-horizon US urban PM2.5 forecasting when evaluated under held-out-metro and chronological splits, while interpretable feature-group analysis shows that longer horizons rely increasingly on meteorological, seasonal, and station-context signals.

This claim is defensible because it is tied to the completed US-metro benchmark and excludes unimplemented graph-model performance claims.

## Limitations to State Explicitly

- The active scope is US-only.
- The monitor roster is limited to 30 locations.
- The models are strong classical ML baselines, with deep graph models left outside the current evidence package.
- OpenAQ S3 measurement files provide the reproducible data backbone, while station metadata quality still depends on API enrichment and archive schema consistency.
- High-PM2.5 event claims are limited by rare positive examples.
- Split conformal intervals are calibrated from source residuals and should be treated as baseline uncertainty results under shift.

## Stage 2 Entry Criteria

Ready:

- Reproducible dataset.
- Reproducible baseline, transfer, event, uncertainty, and explainability scripts.
- Manuscript-ready result tables.
- Literature matrix for framing.
- Clear claim boundary.

Needed during Stage 2:

- Formal paper outline.
- Related-work expansion.
- Methods section with exact split and feature definitions.
- Results narrative tied to tables.
- Reproducibility and ethics statements.

---
Premises:
Stage 1 artifacts include validated data, model metrics, transfer metrics, event metrics, interval metrics, explainability metrics, manuscript tables, and a literature matrix.
Execution Path:
The handoff maps those artifacts to paper claims, limitations, and Stage 2 drafting requirements.
Formal Conclusion:
Stage 1 RESEARCH is ready to close for this project, and the next process should start Stage 2 WRITE with an outline and manuscript plan.
