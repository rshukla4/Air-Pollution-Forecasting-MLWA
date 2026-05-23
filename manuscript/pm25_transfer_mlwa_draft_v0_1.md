# Transferable and Explainable Spatiotemporal Forecasting of Urban PM2.5 Using OpenAQ, NASA POWER, and Open Geospatial Context

Academic-pipeline status: Stage 2 WRITE, draft scaffold v0.1.

## Abstract

Reliable PM2.5 forecasting is difficult when monitoring sites differ in geography, meteorology, data coverage, and local pollution dynamics. This study builds a reproducible US-metro PM2.5 forecasting benchmark from OpenAQ public measurement archives, OpenAQ metadata enrichment, and NASA POWER hourly meteorological covariates. The active benchmark contains 30 metadata-confirmed PM2.5 monitors across 30 metro or locality buckets, with 255,866 merged hourly rows in 2024 and 255,826 rows in 2025. We evaluate 1h, 6h, 24h, and 48h forecasts using chronological train, validation, and test periods, then test leave-metro-out transfer and few-shot target adaptation. Classical baselines are strong: random forest achieves the best 1h MAE of 1.121, while histogram gradient boosting achieves best chronological MAE values of 2.577, 3.392, and 3.795 at 6h, 24h, and 48h. Few-shot adaptation improves medium-horizon transfer, reaching MAE skills versus persistence of 0.110 at 6h, 0.107 at 24h, and 0.160 at 48h. Event screening shows that rare 35 ug/m3 episodes remain difficult, especially at longer horizons. Split-conformal intervals reach approximately 0.893 to 0.903 held-out coverage. Feature-group analysis shows that PM2.5 history dominates at 1h, while weather, calendar, and station context become more important at 24h and 48h. These results support a bounded US-metro claim: transfer and adaptation are useful for medium-horizon PM2.5 forecasting when evaluated under strict temporal and spatial separation.

Keywords: PM2.5 forecasting; transfer learning; air quality; OpenAQ; NASA POWER; conformal prediction; explainable machine learning

## 1. Introduction

Particulate matter with aerodynamic diameter below 2.5 micrometers, PM2.5, is a persistent urban environmental risk and a demanding forecasting target. Operational forecasts must handle local emissions, regional transport, meteorological variation, seasonal structure, and uneven monitoring coverage. For machine-learning systems, the central challenge is generalization across time and place. A model that performs well on a familiar station can fail when the target city, season, or monitor context changes.

Open air-quality data make this problem empirically tractable. OpenAQ provides public air-quality measurements and metadata access, while NASA POWER provides global meteorological covariates that can be queried hourly. Together, these sources allow a reproducible benchmark that avoids private measurement data and makes station-level evaluation auditable. The same openness creates a methodological constraint: station discovery, metadata enrichment, timestamp alignment, and inclusion criteria must be handled carefully before model development.

This paper studies transferable US-metro PM2.5 forecasting under a strict evaluation design. We construct a 30-monitor benchmark across 30 metro or locality buckets using OpenAQ PM2.5 measurements and UTC-aligned NASA POWER weather. We evaluate forecasts at 1h, 6h, 24h, and 48h horizons, first under chronological train, validation, and test splits, then under leave-metro-out transfer. We add few-shot target adaptation to test whether limited target-period information improves source-trained models. We also evaluate event-screening behavior, split-conformal intervals, and feature-group importance.

The central claim is intentionally bounded: cross-metro transfer and few-shot adaptation improve medium-horizon US PM2.5 forecasting under held-out-metro and chronological splits, while interpretability results explain why the improvement appears mainly beyond the 1h horizon. The study excludes claims of global generalization, deep graph model superiority, causal attribution, and public-health intervention impact.

## 2. Related Work

PM2.5 forecasting has been studied with statistical, machine-learning, and deep spatiotemporal methods. Recent work emphasizes distribution shift, graph structure, transfer across monitoring sites, and interpretability. Liu et al. frame PM2.5 forecasting under distribution shift as a graph learning problem [@liu2023pm25shift]. PM2.5-GNN and later multi-scale graph attention models show the importance of spatial and temporal dependence in air-quality prediction [@wang2020pm25gnn; @zhou2024mstgan].

Transfer learning is directly relevant when target monitoring stations have limited data. Yao et al. study enhanced PM2.5 forecasting at data-limited monitoring stations through multi-source transfer learning [@yao2024msvmtl]. This project follows the same broad motivation, but uses a reproducible US-metro benchmark and evaluates source-only and few-shot target adaptation across held-out metro/locality groups.

Forecast uncertainty is also necessary for operational use. Split conformal prediction provides distribution-free predictive intervals for regression under exchangeability assumptions [@lei2018distributionfree]. Adaptive conformal inference extends the discussion to distribution shift and changing environments [@gibbs2021adaptive]. The present benchmark uses split-conformal intervals as a baseline uncertainty method and reports empirical held-out coverage and interval width.

Explainable air-quality ML helps determine whether models rely on physically and operationally meaningful signals. Malakouti emphasizes the move from accurate to actionable PM2.5 forecasting through feature engineering and interpretability [@malakouti2025actionable]. In this paper, feature importance is summarized by PM2.5 history, weather, calendar, and station-context groups so the transfer result can be interpreted by horizon.

## 3. Data and Study Design

The benchmark uses OpenAQ public measurement data as the PM2.5 backbone and NASA POWER hourly meteorology as exogenous covariates. OpenAQ v3 metadata enrichment is used for station discovery and validation, while the public S3 archive provides the reproducible historical measurement source. NASA POWER weather is queried with UTC time alignment to prevent leakage or timestamp mismatch between PM2.5 observations and meteorological covariates.

The active roster contains 30 US PM2.5 monitors across 30 metro or locality buckets. The 2024 merged dataset contains 255,866 rows; the 2025 merged dataset contains 255,826 rows. Both yearly datasets contain 30 locations and 0 missing weather rows. The benchmark uses 2024 for training, January to June 2025 for validation, and July to December 2025 for testing. The transfer evaluation uses leave-metro-out folds so each target metro/locality is withheld from source training.

Table 1 reports dataset size, monitor count, coverage, and UTC time span. The selection rule requires PM2.5 measurement verification for both 2024 and 2025, metadata consistency, and metro/locality diversity.

## 4. Methods

The forecasting task predicts future PM2.5 at 1h, 6h, 24h, and 48h horizons. Features include recent PM2.5 history, rolling statistics, NASA POWER weather variables, calendar terms, and station-context variables. The chronological benchmark compares persistence, climatology, random forest, and histogram gradient boosting. Performance is measured with MAE, RMSE, sMAPE, R2, and MAE skill versus persistence.

The transfer experiment trains a source-only histogram gradient boosting model on all source metros and evaluates it on the held-out target metro. Target-only baselines use target data only. Few-shot adaptation augments source training with limited target-period examples and tests whether partial target exposure improves held-out performance.

Event screening is evaluated at PM2.5 thresholds of 12 and 35 ug/m3. Metrics include AUROC, AUPRC, precision, recall, F1, and recall at 10 percent false-positive rate. The 35 ug/m3 threshold is treated as a rare high-PM2.5 event setting.

Uncertainty is evaluated with split-conformal intervals at alpha 0.1. The reported interval table selects, for each horizon, the narrowest model with coverage at least 0.89 when available. Feature importance is grouped into PM2.5 history, weather, calendar, and station context.

## 5. Results

### 5.1 Chronological Baselines

The chronological benchmark shows that 1h forecasting is close to persistence, while learned models provide stronger gains at medium horizons. Random forest is best at 1h with MAE 1.121, RMSE 2.816, and MAE skill 0.027 versus persistence. Histogram gradient boosting is best at 6h, 24h, and 48h, with MAE values of 2.577, 3.392, and 3.795. The corresponding MAE skill values versus persistence are 0.129, 0.127, and 0.178.

### 5.2 Transfer and Few-Shot Adaptation

Leave-metro-out transfer is most useful beyond the 1h horizon. At 1h, persistence remains the best aggregate model with MAE 1.152. At 6h, the best few-shot model reaches MAE 2.633 and skill 0.110 versus persistence. At 24h, the best few-shot model reaches MAE 3.471 and skill 0.107. At 48h, the best few-shot model reaches MAE 3.877 and skill 0.160.

The transfer-success table shows that adaptation improves source-only performance in 30 of 30 metros at 6h, 27 of 30 metros at 24h, and 26 of 30 metros at 48h. Median best skill versus persistence is 0.110 at 6h, 0.137 at 24h, and 0.188 at 48h.

### 5.3 Event Screening

Moderate PM2.5 events at 12 ug/m3 are more tractable than rare high-PM2.5 events at 35 ug/m3. At 1h and 12 ug/m3, the best adapted model reaches AUPRC 0.888. At 6h and 12 ug/m3, the adapted model reaches AUPRC 0.646. At longer horizons, event ranking weakens. For 35 ug/m3 events, prevalence is about 0.9 percent, and long-horizon AUPRC is low: 0.159 at 24h and 0.075 at 48h.

### 5.4 Conformal Intervals

Selected split-conformal intervals are close to nominal 90 percent coverage. Coverage is 0.893 at 1h, 0.899 at 6h, 0.903 at 24h, and 0.903 at 48h. Mean interval width increases with horizon, from 5.187 at 1h to 14.643 at 48h. Adapted HGB provides the selected interval model at 6h, 24h, and 48h.

### 5.5 Feature-Group Explainability

Feature-group importance explains the horizon pattern. PM2.5 history contributes 0.966 of grouped importance at 1h, then declines to 0.737 at 6h, 0.565 at 24h, and 0.447 at 48h. Weather, calendar, and station context increase at longer horizons. At 48h, weather contributes 0.219, calendar contributes 0.222, and station context contributes 0.112. This pattern is consistent with the observed transfer result: medium-horizon forecasts benefit more from shared weather, seasonal, and location-context signals than 1h forecasts.

## 6. Discussion

The results support a focused empirical conclusion. Transfer and few-shot adaptation improve medium-horizon forecasting in this US-metro benchmark, while 1h forecasting remains dominated by recent PM2.5 history. The feature-group analysis provides a coherent explanation: short-horizon forecasts are mostly autoregressive, but longer horizons draw more information from meteorology, seasonality, and station context.

The benchmark also shows where current models are weaker. Rare high-PM2.5 events are difficult to rank at longer horizons because positive examples are scarce. This limits operational alert claims and suggests that future work should test threshold-specific losses, rare-event resampling, or larger event corpora. Conformal intervals provide usable empirical calibration, but distribution shift means these intervals should be treated as baseline uncertainty estimates rather than universal deployment guarantees.

## 7. Limitations

The active scope is limited to 30 US monitors and two years of hourly data. The roster is geographically diverse but still small relative to national monitoring infrastructure. The current evidence package uses strong classical ML models rather than deep graph models. This keeps the benchmark transparent and reproducible, but leaves graph-model comparison as future work. Metadata enrichment depends on OpenAQ API access, while historical measurements rely on the public S3 archive. Rare high-PM2.5 events constrain event-specific claims.

## 8. Reproducibility, Data Availability, and Ethics

All measurement data are derived from public OpenAQ records. Weather covariates are derived from NASA POWER. The project scripts document station screening, data construction, baseline modeling, transfer evaluation, event screening, conformal interval evaluation, and explainability analysis. The study uses public environmental measurements and does not involve human-subject data. The ethical risk is overinterpretation: forecast performance should not be presented as a regulatory or medical decision system without additional validation.

## 9. Conclusion

This study builds a reproducible US-metro PM2.5 forecasting benchmark and evaluates chronological baselines, leave-metro-out transfer, few-shot adaptation, event screening, uncertainty, and explainability. The strongest result is medium-horizon transfer: adapted models improve 6h, 24h, and 48h performance under held-out-metro evaluation. The weakest result is rare high-PM2.5 event screening at longer horizons. The paper should therefore be framed as a bounded, reproducible applied ML study showing where transfer helps, where persistence remains strong, and where operational forecasting requires more targeted methods.

---
Premises:
The draft scaffold uses the Stage 1 handoff, manuscript tables, literature matrix, and argument blueprint.
Execution Path:
The scaffold converts the paper configuration into a complete section sequence with table-backed numeric claims and citation-key placeholders.
Formal Conclusion:
The manuscript has a Stage 2 v0.1 draft scaffold ready for expansion, citation audit, figure generation, and integrity verification.
