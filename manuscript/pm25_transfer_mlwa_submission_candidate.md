# A Reproducible US-Metro Benchmark for Transferable PM2.5 Forecasting with OpenAQ and NASA POWER


## Abstract

Reliable PM2.5 forecasting requires models that generalize across monitoring sites, seasons, meteorological regimes, and local pollution dynamics. This study builds a reproducible US-metro PM2.5 forecasting benchmark from OpenAQ public measurement archives, OpenAQ metadata enrichment, and NASA POWER hourly meteorological covariates. The active benchmark contains 30 metadata-confirmed PM2.5 monitors across 30 metro or locality buckets, with 255,866 merged hourly rows in 2024 and 255,826 rows in 2025. We evaluate 1h, 6h, 24h, and 48h forecasts using chronological train, validation, and test periods, then test leave-metro-out transfer and few-shot target adaptation. Classical baselines are strong: random forest achieves the best 1h MAE of 1.121, while histogram gradient boosting achieves best chronological MAE values of 2.577, 3.392, and 3.795 at 6h, 24h, and 48h. Few-shot adaptation improves medium-horizon transfer, reaching MAE skills versus persistence of 0.110 at 6h, 0.107 at 24h, and 0.160 at 48h. Paired metro analysis strengthens the 6h and 48h results: the selected few-shot model improves over source-only HGB in 24 of 30 metros at 6h, with mean MAE delta 0.107 and bootstrap 95 percent CI 0.058 to 0.165, and in 18 of 30 metros at 48h, with mean delta 0.135 and CI 0.017 to 0.291. At 24h, few-shot adaptation improves over source-only in 19 of 30 metros, with mean delta 0.049 and CI 0.001 to 0.101, but the sign-test evidence is weaker. Event screening shows that rare 35 ug/m3 episodes remain difficult, especially at longer horizons. Split-conformal intervals reach approximately 0.893 to 0.903 held-out coverage. Feature-group analysis shows that PM2.5 history dominates at 1h, while weather, calendar, and station context become more important at 24h and 48h. These results support a bounded benchmark claim: open-data transfer and adaptation are useful for medium-horizon US PM2.5 forecasting when evaluated under strict temporal and spatial separation.

Keywords: PM2.5 forecasting; transfer learning; air quality; OpenAQ; NASA POWER; conformal prediction; explainable machine learning

## 1. Introduction

Fine particulate matter, PM2.5, is a major environmental forecasting target because its concentration can vary sharply across time and location. Hourly PM2.5 measurements reflect local emissions, atmospheric mixing, regional transport, seasonal meteorology, and measurement-network coverage. Forecasting models must therefore handle more than short-term autocorrelation. They must also operate when the target location differs from the source locations used for training.

This generalization problem is central for open-data air-quality machine learning. A model can perform well when training and testing data come from the same station and period, then fail when deployed to a different city, a different season, or a target monitor with limited historical data. This problem is a form of distribution shift. It affects the scientific value of reported metrics because same-station test sets can hide weak cross-location transfer. It also affects operational use because new or data-limited monitors may need forecasts before long local histories are available.

OpenAQ and NASA POWER make a reproducible evaluation of this problem feasible. OpenAQ provides public air-quality measurements and metadata access, while the OpenAQ S3 archive provides historical measurement files suitable for reproducible reconstruction (OpenAQ, 2026b; OpenAQ, 2026a). NASA POWER provides global hourly meteorological covariates and supports UTC time alignment (NASA POWER, 2026). These sources create a practical benchmark pipeline, but they also introduce risks. Monitor discovery can be inconsistent, measurement archives and metadata can diverge, and weather timestamps must be aligned to OpenAQ timestamps to avoid leakage or temporal mismatch. This study treats those data-engineering decisions as part of the research contribution rather than as background implementation details.

The paper asks a focused research question: can cross-metro transfer and few-shot target adaptation improve medium-horizon PM2.5 forecasting across US monitoring sites when the evaluation uses chronological splits, held-out metro/locality splits, UTC-aligned weather covariates, and interpretable feature-group analysis? The active empirical scope is the United States. The benchmark contains 30 PM2.5 monitors selected across 30 metro or locality buckets, with 2024 used for training, January to June 2025 used for validation and adaptation, and July to December 2025 used for testing. Forecast horizons are 1h, 6h, 24h, and 48h.

The contribution is fourfold. First, the study provides a reproducible US-metro PM2.5 forecasting benchmark using OpenAQ S3 measurements, OpenAQ v3 metadata enrichment, and NASA POWER hourly weather. Second, it evaluates chronological baselines and leave-metro-out transfer under the same forecast horizons. Third, it quantifies few-shot target adaptation with paired per-metro statistical support and shows that the strongest evidence occurs at medium horizons. Fourth, it adds event-screening, conformal interval, and feature-group analyses so performance is interpreted beyond aggregate MAE.

The central claim is intentionally bounded. Cross-metro transfer and few-shot adaptation improve medium-horizon US PM2.5 forecasting under held-out-metro and chronological splits, while feature-group analysis shows why the benefit appears mainly beyond the 1h horizon. The paper does not claim global generalization, deep graph model superiority, causal emissions attribution, regulatory readiness, or public-health intervention impact.

## 2. Related Work

PM2.5 forecasting has been studied with statistical models, tree-based machine learning, recurrent neural networks, graph neural networks, hybrid spatiotemporal architectures, and satellite or land-use fusion systems. Recent reviews note rapid growth in deep-learning methods and call for more standardized dataset, method, and experiment evaluation frameworks (Zhou et al., 2024a). That critique is directly relevant to this paper. The goal is to make the benchmark protocol explicit before adding more complex model classes.

### 2.1 Machine-learning baselines and US PM2.5 modeling

Classical and hybrid machine-learning models remain important for PM2.5 forecasting and estimation. Karimian et al. compare multiple ML approaches for PM2.5 mass concentration forecasting and show that temporal structure and model choice materially affect forecast performance (Karimian et al., 2019). Di et al. build an ensemble PM2.5 model across the contiguous United States using neural networks, random forest, gradient boosting, satellite data, meteorology, land-use variables, and other predictors (Di et al., 2019). Their study supports the relevance of ensemble and tree-based modeling for US PM2.5 analysis and motivates including random forest and gradient boosting as hard baselines.

Spatial correlation and exogenous predictors are also central in PM2.5 modeling. Wang et al. show that adding a spatial lag variable to a back-propagation neural network improves PM2.5 concentration estimation using ground monitors, satellite observations, meteorology, emissions, and geographic variables (Wang et al., 2019). This supports the use of station context and meteorological covariates in the present benchmark. The current paper differs by forecasting future hourly PM2.5 under chronological and leave-metro-out splits rather than estimating spatial concentration fields.

### 2.2 Spatiotemporal graph forecasting

Graph learning is a major direction in air-quality forecasting because monitor networks have spatial and meteorological dependencies. Qi et al. integrate graph convolution and LSTM modules for hourly PM2.5 forecasting and show the value of modeling spatiotemporal dependence (Qi et al., 2019). Wang et al. introduce PM2.5-GNN as a domain-knowledge enhanced graph neural network for PM2.5 forecasting (Wang et al., 2020). Zhou et al. propose a multi-scale spatiotemporal graph attention network for air-quality prediction (Zhou et al., 2024b).

Later graph work expands the argument for longer horizons and physically informed spatial relations. Kim et al. propose spatiotemporal graph neural networks for mid-to-long-term PM2.5 prediction and report specific improvements for longer forecast horizons (Kim et al., 2023). Teng et al. develop a 72-hour hybrid graph deep neural network with neighborhood spatiotemporal information and emphasize the importance of regional transport (Teng et al., 2023). Zhao et al. add geographical and wind-field structure through a dynamic geographical graph neural network and frame interpretability as part of graph construction (Zhao et al., 2025).

These studies establish graph models as a strong future comparator. The present paper uses classical models at this stage because its first target is a reproducible transfer benchmark with strict temporal and spatial separation. The benchmark can later serve as a controlled test bed for graph variants. This evidence boundary prevents the manuscript from claiming graph-model superiority without graph-model experiments.

### 2.3 Transfer learning and data-limited monitoring

Transfer learning is directly relevant when target monitoring stations have limited data. Yao et al. study multi-source transfer learning for enhanced PM2.5 forecasting at data-limited stations (Yao et al., 2024). Their work motivates the source-only and few-shot target adaptation experiments in this paper. The present study contributes a different evaluation setting: 30 US metro/locality holdouts, public OpenAQ measurements, NASA POWER weather, and fixed chronological splits.

Distribution shift is the broader problem behind transfer. Liu et al. study PM2.5 forecasting under distribution shift and frame graph learning as one way to improve robustness (Liu et al., 2024). Their framing supports evaluation designs that look beyond random splits or same-location test sets. The present benchmark adopts that concern by combining future-period testing with leave-metro-out folds.

### 2.4 Forecast uncertainty and conformal intervals

Uncertainty quantification is required when forecasts may support operational decisions. Split conformal prediction provides distribution-free predictive inference for regression under exchangeability assumptions (Lei et al., 2018). Stankeviciute et al. extend conformal prediction to multi-horizon time-series forecasting and emphasize lightweight uncertainty estimation for forecast models (Stankeviciute et al., 2021). Distribution shift complicates interval calibration, and adaptive conformal inference studies how conformal methods can respond to changing environments (Gibbs & Candes, 2021).

The present study uses split-conformal intervals as a baseline uncertainty method and reports empirical coverage and width on held-out metros. This is a measured uncertainty result rather than a universal deployment guarantee. The draft therefore treats conformal intervals as part of benchmark reporting, not as proof of future operational calibration under every target regime.

### 2.5 Interpretability and actionable forecasting

Interpretability matters because accurate air-quality models can still be operationally opaque. Malakouti emphasizes interpretable PM2.5 forecasting with feature engineering and SHAP-oriented analysis (Malakouti, 2025). Graph studies also increasingly frame edge construction and physical transport as interpretability problems (Teng et al., 2023; Zhao et al., 2025). The present study summarizes feature importance by PM2.5 history, weather, calendar, and station-context groups. This grouping allows the results section to connect forecast horizon, transfer value, and signal source without making unsupported causal claims.

## 3. Data and Study Design

### 3.1 Data Sources

The PM2.5 measurements come from OpenAQ. OpenAQ v3 metadata access is used for monitor discovery and enrichment, while historical measurements are reconstructed from the OpenAQ public S3 archive (OpenAQ, 2026b; OpenAQ, 2026a). This separation matters because the API improves station discovery and metadata quality, but the S3 archive gives a reproducible historical measurement backbone.

Meteorological covariates come from the NASA POWER hourly API (NASA POWER, 2026). Weather variables are requested with UTC time alignment so they can be merged directly with OpenAQ measurement timestamps. This is a high-severity design requirement. If PM2.5 timestamps are normalized to UTC while weather remains in Local Solar Time, features can be shifted relative to the target and introduce hidden leakage or degraded performance.

The benchmark uses public environmental measurements and public weather covariates. It does not include private sensor data, health records, individual movement data, or human-subject data.

### 3.2 Monitor Roster and Coverage

The active benchmark contains 30 US PM2.5 monitors across 30 metro or locality buckets. Candidate monitors were retained only when they passed four checks: OpenAQ metadata identified the monitor as a US PM2.5 candidate, S3 measurement files verified PM2.5 observations in both 2024 and 2025, combined coverage was high enough for two-year hourly modeling, and the final roster preserved one primary monitor per metro or locality bucket before adding any duplicate locality. The roster selector sorted benchmark candidates by combined 2024-2025 coverage, observed months, and location id, then kept the first monitor per `metro_key`. In this project, `metro_key` is the OpenAQ locality when available and the station name when locality is missing.

Table 1 reports the final dataset summary. The 2024 dataset contains 255,866 merged hourly rows, and the 2025 dataset contains 255,826 merged hourly rows. Both years include 30 locations, 30 metro/locality buckets, and 0 missing weather rows. Median coverage is 97.468 percent in 2024 and 97.347 percent in 2025. PM2.5 values are represented in `ug/m3`.

The benchmark is US-focused. That choice reduces global heterogeneity and improves the validity of early model comparisons. It also limits the claim boundary. The results should be read as a US-metro empirical study, not as a global cross-city forecasting conclusion.

### 3.3 Temporal and Spatial Evaluation

The chronological design uses 2024 as the training period, January to June 2025 as the validation period, and July to December 2025 as the test period. This design tests future-period generalization and avoids training on data from the final test window. The transfer design uses leave-metro-out folds. In each fold, one metro/locality bucket is withheld as the target, and the remaining buckets form the source training pool.

This evaluation combines two forms of separation. Chronological separation tests whether models can forecast a later period. Spatial separation tests whether models can generalize to a held-out metro/locality. The combination is stricter than a same-station random split and better aligned with the target contribution.

## 4. Methods

### 4.1 Forecasting Targets and Features

The forecasting task predicts PM2.5 at 1h, 6h, 24h, and 48h horizons. These horizons separate immediate nowcasting-like behavior from medium-horizon forecasting. The feature set has 31 predictors. Station-context predictors are `location_id`, latitude, and longitude. Calendar predictors are sine and cosine encodings of hour, day of week, and month, plus weekend indicator and day of year. NASA POWER weather predictors are 2 m temperature (`T2M`), relative humidity (`RH2M`), 2 m wind speed (`WS2M`), 2 m wind direction (`WD2M`), corrected precipitation (`PRECTOTCORR`), and surface pressure (`PS`). PM2.5 history predictors are lags at 0h, 1h, 2h, 3h, 6h, 12h, 24h, and 48h, plus rolling means and rolling standard deviations over 3h, 6h, and 24h windows.

All features are constructed so the target value at the forecast horizon is excluded from predictors. PM2.5 histories are created within each location after hourly reindexing. Rows with missing required predictors or targets are excluded for a given horizon. The main performance metric is MAE because it is directly interpretable in `ug/m3`. RMSE, sMAPE, R2, and MAE skill versus persistence provide secondary views. MAE skill is defined as `(MAE_persistence - MAE_model) / MAE_persistence`, so positive values indicate improvement over persistence.

### 4.2 Chronological Baselines

The chronological benchmark compares persistence, climatology, random forest, and histogram gradient boosting. Persistence predicts future PM2.5 from the current PM2.5 value, implemented as `pm25_lag_0h`. Climatology predicts from the training mean for each location, month, and hour, with a global training mean fallback. Random forest uses 250 trees unless overridden by the run script, maximum depth 18, minimum leaf size 5, 0.75 feature subsampling, 0.65 row subsampling, parallel fitting, and random seed 42. Histogram gradient boosting uses squared-error loss, learning rate 0.06, 220 iterations, 31 maximum leaf nodes, L2 regularization 0.01, and random seed 42.

The baseline comparison has two purposes. First, it establishes whether learned models beat simple references under future-period testing. Second, it identifies which horizons have enough signal beyond persistence to justify transfer experiments. This matters because 1h PM2.5 forecasting can be dominated by recent measurements.

### 4.3 Leave-Metro-Out Transfer

The transfer experiment evaluates whether source metros can support prediction in a held-out target metro. For each fold, one monitor is held out as the target and the remaining 29 monitors form the source pool. The source-only model trains on source-metro 2024 rows and tests on the held-out target's July-December 2025 rows. The target-only comparison trains on the held-out target's 2024 rows and tests on the same July-December 2025 target rows. The source-only and target-only learned models use histogram gradient boosting because the chronological baseline shows strong medium-horizon performance.

This setup tests cross-metro transfer directly. A source-only model that improves over persistence indicates that shared structure across metros is useful. A target-only model that performs poorly indicates that limited target data alone is insufficient. The comparison across horizons reveals where source information has practical value.

### 4.4 Few-Shot Target Adaptation

Few-shot adaptation augments source training with a limited amount of target-period data. The goal is to test whether a small target sample can correct source-trained models for local target behavior. The adaptation windows start at 2025-01-01 and end at 2025-01-08, 2025-02-01, 2025-04-01, or 2025-07-01, corresponding to approximately 1 week, 1 month, 3 months, and 6 months of target data. Adapted models train on source-metro 2024 rows plus the selected target adaptation window and test on target rows from July-December 2025. The test period is therefore held out from training and adaptation.

The key adaptation question is practical: if a target monitor has some local data, does adding that data improve transfer? The benchmark reports aggregate MAE, skill versus persistence, counts of target metros where adaptation improves the source-only model, paired per-metro MAE deltas, bootstrap confidence intervals for mean MAE deltas, and one-sided exact sign-test p-values.

### 4.5 Event Screening

Aggregate regression metrics can hide performance on higher-concentration episodes. The study therefore evaluates event screening at PM2.5 thresholds of 12 and 35 ug/m3. The 12 ug/m3 threshold represents moderate exceedance-style screening, while 35 ug/m3 represents a rare high-PM2.5 setting in this benchmark. Metrics include AUROC, AUPRC, threshold precision, threshold recall, F1, and recall at 10 percent false-positive rate.

AUPRC is emphasized because high-threshold positives are rare. When prevalence is low, AUROC can remain high while precision-recall performance is weak. Reporting prevalence alongside AUPRC prevents overstatement.

### 4.6 Split-Conformal Intervals

The uncertainty analysis uses split-conformal residual intervals with alpha 0.1. For each held-out metro and horizon, residuals are calibrated on source-metro rows from 2025-01-01 to 2025-07-01, excluding the target metro. The conformal half-width is the higher empirical quantile of absolute calibration residuals at `ceil((n + 1) * (1 - alpha)) / n`. The same half-width is applied to the target metro's July-December 2025 predictions for that fold and horizon. For each horizon, the selected interval model is the narrowest model with empirical coverage of at least 0.89 when such a model exists. This selection rule approximates a 90 percent interval target while still penalizing excessive width.

The conformal intervals are baseline uncertainty estimates under held-out-metro evaluation. Distribution shift can weaken formal guarantees, so the paper reports empirical coverage and width rather than presenting deployment-level coverage as guaranteed.

### 4.7 Feature-Group Explainability

Feature importance is summarized by four groups: PM2.5 history, weather, calendar, and station context. This grouped analysis is intended to explain horizon-specific behavior. If PM2.5 history dominates at 1h, transfer gains should be limited because the local recent measurement is already a strong predictor. If weather, calendar, and context become more important at longer horizons, source metros may provide useful shared structure.

## 5. Results

### 5.1 Dataset Validity

The final dataset meets the Stage 1 benchmark requirements. Table 1 shows that both study years contain 30 monitors and 30 metro/locality buckets. The 2024 row count is 255,866, and the 2025 row count is 255,826. Weather missingness is 0 in both years after the UTC merge. Coverage is high: median coverage is above 97 percent in both years, with minimum coverage of 88.045 percent in 2024 and 94.194 percent in 2025.

These values support the use of the dataset as a controlled benchmark. The roster is large enough for 30 leave-metro-out folds and has enough hourly data for chronological training, validation, and testing. The dataset remains limited to the US and to 30 monitors, so it supports a focused benchmark claim rather than a universal deployment claim.

### 5.2 Chronological Baseline Performance

Table 2 and Figure 1 summarize chronological baseline performance. The best 1h model is random forest, with test MAE 1.121, RMSE 2.816, R2 0.836, and MAE skill 0.027 versus persistence. This small skill score shows that 1h forecasting is highly persistence-dominated. The recent PM2.5 value carries most of the useful short-horizon signal.

At medium horizons, histogram gradient boosting becomes the best chronological baseline. It reaches MAE 2.577 at 6h, 3.392 at 24h, and 3.795 at 48h. MAE skill versus persistence is 0.129 at 6h, 0.127 at 24h, and 0.178 at 48h. These values show meaningful improvement over persistence while keeping the benchmark difficult. The pattern also justifies separating 1h results from medium-horizon results in the discussion.

Figure 1. Chronological benchmark MAE for persistence and the best learned baseline at each horizon. The figure shows that 1h forecasts are persistence-dominated, while learned baselines provide clearer MAE gains at 6h, 24h, and 48h.

### 5.3 Leave-Metro-Out Transfer and Few-Shot Adaptation

Table 3 and Figure 2 show the transfer and few-shot results. At 1h, persistence remains the best aggregate model with MAE 1.152. The source-only HGB model has MAE 1.192, which is worse than persistence. This result is consistent with the baseline finding that 1h forecasts depend heavily on local recent PM2.5.

At 6h, the source-only model improves over persistence, and few-shot adaptation improves further. Persistence MAE is 2.959, source-only MAE is 2.741, and the best few-shot model reaches MAE 2.633. The best few-shot skill versus persistence is 0.110. At 24h, persistence MAE is 3.887, source-only MAE is 3.519, and the best few-shot model reaches MAE 3.471 with skill 0.107. At 48h, persistence MAE is 4.615, source-only MAE is 4.016, and the best few-shot model reaches MAE 3.877 with skill 0.160.

Table 7 strengthens this interpretation by reporting fold-level transfer-success structure when each metro can use its best adaptation window. Under that per-metro best-window view, adaptation improves source-only performance in 30 of 30 metros at 6h, 27 of 30 metros at 24h, and 26 of 30 metros at 48h. Median best skill versus persistence is 0.110 at 6h, 0.137 at 24h, and 0.188 at 48h. The evidence therefore supports the main claim for medium horizons and rejects a broad 1h transfer claim.

Figure 2. Leave-metro-out transfer performance comparing persistence, source-only HGB, and best few-shot adaptation. The figure summarizes the horizon pattern: adaptation has little 1h value but improves medium-horizon MAE.

### 5.4 Paired Statistical Support for Transfer Gains

Table 8 reports paired metro-level evidence for the selected few-shot model at each horizon. The selected model is the source-plus-target 6-month HGB model at 1h, 6h, and 48h, and the source-plus-target 3-month HGB model at 24h. Against source-only HGB, the 6h selected few-shot model improves MAE in 24 of 30 metros, with mean paired MAE delta 0.107 `ug/m3`, bootstrap 95 percent CI 0.058 to 0.165, and one-sided sign-test p = 0.0007. At 48h, it improves in 18 of 30 metros, with mean delta 0.135, CI 0.017 to 0.291, and sign-test p = 0.181. At 24h, it improves in 19 of 30 metros, with mean delta 0.049, CI 0.001 to 0.101, and sign-test p = 0.100.

The paired evidence supports a strong adaptation claim at 6h and a useful but more heterogeneous adaptation claim at 24h and 48h. The source-plus-target models compare more clearly against persistence at medium horizons. The selected few-shot model improves over persistence in 24 of 30 metros at 6h, 26 of 30 metros at 24h, and 28 of 30 metros at 48h, with mean paired deltas of 0.332, 0.424, and 0.741 `ug/m3`, respectively. At 1h, the selected few-shot model improves over source-only HGB in 21 of 30 metros, but it remains worse than persistence on average. This confirms that the 1h result should be treated as a boundary condition rather than a transfer success.

### 5.5 Event Screening

Table 4 and Figure 3 show event-screening behavior. For moderate events at 12 ug/m3, ranking performance is strongest at short horizons. At 1h, the best model by AUPRC is the source-plus-best-few-shot HGB model, with AUPRC 0.888 and AUROC 0.971. At 6h, the same model type reaches AUPRC 0.646 and AUROC 0.889. These results indicate useful event ranking at short and near-medium horizons.

At longer horizons and higher thresholds, performance weakens. For 24h at 12 ug/m3, persistence is the best AUPRC model with AUPRC 0.423. For 48h at 12 ug/m3, the adapted HGB model reaches AUPRC 0.297. At the 35 ug/m3 high-event threshold, prevalence is approximately 0.9 percent across horizons. AUPRC is 0.834 at 1h with persistence, 0.370 at 6h with adapted HGB, 0.159 at 24h with persistence, and 0.075 at 48h with persistence.

These results set an important operational limit. Medium-horizon regression skill does not automatically imply high-threshold event-screening skill. Rare high-PM2.5 episodes require threshold-aware modeling, larger event corpora, or imbalance-specific methods before strong warning claims can be made.

Figure 3. Best AUPRC by horizon for moderate and high PM2.5 event thresholds. The figure shows that moderate-event ranking remains usable at short horizons, while rare high-event ranking degrades sharply at longer horizons.

### 5.6 Conformal Interval Performance

Table 5 and Figure 4 report split-conformal interval coverage and width. Selected intervals reach empirical coverage close to the nominal 90 percent target. Coverage is 0.893 at 1h, 0.899 at 6h, 0.903 at 24h, and 0.903 at 48h. Mean interval width increases with forecast horizon: 5.187 at 1h, 10.899 at 6h, 13.609 at 24h, and 14.643 at 48h.

The selected model is source-only HGB at 1h and adapted HGB at 6h, 24h, and 48h. This pattern is consistent with the transfer results. At medium horizons, adapted models provide useful point forecasts and competitive interval widths while maintaining empirical coverage. Under distribution shift, these intervals should be treated as empirically calibrated held-out-metro baselines. They provide practical uncertainty information, but they require further testing before deployment claims.

Figure 4. Selected split-conformal coverage and mean interval width by forecast horizon. The figure shows near-90 percent empirical coverage and increasing interval width as forecast horizon increases.

### 5.7 Feature-Group Explainability

Table 6 and Figure 5 show grouped feature importance by horizon. At 1h, PM2.5 history dominates with importance 0.966. Weather contributes 0.020, calendar contributes 0.009, and station context contributes 0.005. This explains why persistence remains hard to beat at 1h and why source-only transfer is weak.

At longer horizons, the feature structure changes. PM2.5 history declines to 0.737 at 6h, 0.565 at 24h, and 0.447 at 48h. Weather rises to 0.143 at 6h, 0.197 at 24h, and 0.219 at 48h. Calendar rises to 0.084 at 6h, 0.171 at 24h, and 0.222 at 48h. Station context rises from 0.036 at 6h to 0.112 at 48h.

This feature pattern gives a coherent explanation for the main result. Transfer and adaptation help most when the forecast depends on signals that can be learned across locations. Weather, seasonality, and station context become more important at medium horizons, making source data more useful. At 1h, local recent PM2.5 is so dominant that cross-metro structure has limited added value.

Figure 5. Grouped feature importance by horizon for PM2.5 history, weather, calendar, and station context. The figure shows the decline of PM2.5 history importance and the increasing role of weather, calendar, and station context at longer horizons.

## 6. Discussion

The strongest result is medium-horizon transfer. Across the 6h, 24h, and 48h horizons, source-only training improves over persistence, and few-shot target adaptation improves the source-only model in most or many target metros. The paired analysis makes this statement more precise. The 6h adaptation gain is the most statistically stable, with 24 of 30 positive metro deltas and a bootstrap interval that remains clearly positive. The 24h and 48h adaptation gains are still useful in aggregate, but they are more heterogeneous across metros. This pattern supports the practical value of combining broad source monitoring data with limited target data, especially when the forecast horizon has enough non-persistence signal.

The 1h result is equally important because it prevents overclaiming. At 1h, persistence remains the best aggregate transfer model, and the feature-group analysis shows why. PM2.5 history contributes 0.966 of grouped importance at 1h. In that setting, recent local measurements already explain much of the target. Transfer models can add complexity without adding reliable information.

The event-screening results define another boundary. Moderate PM2.5 events at 12 ug/m3 are ranked reasonably at 1h and 6h, but high events at 35 ug/m3 become difficult because positives are rare. This is a common operational tension: a model can improve average forecast error while still underperforming on rare high-impact episodes. The benchmark therefore supports regression and moderate-event claims more strongly than rare-event warning claims.

The conformal interval results add a useful uncertainty layer. Coverage stays close to 90 percent across horizons, and interval widths increase with forecast horizon as expected. The intervals also show that adapted HGB can provide calibrated medium-horizon uncertainty baselines under held-out-metro testing. Because calibration uses source-metro 2025 validation residuals and evaluation uses held-out target metros, exchangeability is an approximation rather than a guarantee. The intervals should therefore be treated as empirical performance results rather than formal guarantees for all future deployments.

The study also clarifies the role of classical models. Graph neural networks and deep spatiotemporal models are important in the literature, but a strict, reproducible transfer benchmark has value before graph complexity is added. The current results create a defensible baseline package. Future graph models should beat these baselines under the same chronological and leave-metro-out protocol.

## 7. Limitations

The active scope is US-only. This improves the internal coherence of the benchmark but limits external generalization. A global benchmark would need additional controls for country-level monitoring systems, regulatory station types, sensor networks, meteorological regimes, and data availability.

The roster contains 30 monitors. This is sufficient for the current leave-metro-out experiment, but it remains a small sample of US monitoring infrastructure. More monitors would improve rare-event coverage, regional diversity, and the ability to compare metro typologies.

The current evidence package uses classical models. Random forest and histogram gradient boosting are strong baselines, but the paper does not test graph neural networks, sequence models, or hybrid deep architectures. This limits claims about model class superiority. The contribution is the benchmark, transfer result, uncertainty baseline, and explainability analysis. A stronger method-comparison submission would need at least one spatial, sequence, or graph comparator under the same splits.

Metadata quality remains a data-source limitation. OpenAQ S3 provides reproducible measurement files, while OpenAQ v3 improves station discovery and enrichment. Future reproducibility depends on documenting both measurement archive access and metadata-enrichment steps.

Rare high-PM2.5 event results are limited by low prevalence. The 35 ug/m3 threshold has approximately 0.9 percent positives in the test sets. Larger event corpora or threshold-aware training objectives are needed before high-event operational claims can be strengthened.

The meteorological covariates are point requests from NASA POWER, so they may be spatially coarser than urban PM2.5 gradients. This limitation is acceptable for an open benchmark but should be considered when interpreting local performance differences.

## 8. Reproducibility, Data Availability, and Ethics

The project is designed around public data and reproducible scripts. Measurement data come from OpenAQ public records. Weather covariates come from NASA POWER. OpenAQ S3 measurement files and NASA POWER requests can reconstruct the core panel. OpenAQ v3 metadata access improves monitor discovery and enrichment; API keys are treated as optional environment variables and should never be committed to the repository or included in supplements.

The main reproducibility artifacts are the processed dataset files, manuscript tables, and figure-generation scripts. The table package is stored in `reports/tables`. The figure package is stored in `reports/manuscript_figures`. The current manuscript draft references those artifacts directly so numeric claims can be audited.

The reproducible run order is: monitor candidate search, full-year S3 validation, US metro roster selection, PM2.5/weather panel construction, chronological baselines, leave-metro-out transfer, few-shot adaptation, event and conformal evaluation, transfer explainability analysis, statistical support analysis, manuscript table generation, and manuscript figure generation. The corresponding scripts are `openaq_api_candidate_search.py`, `monitor_first_collection.py`, `select_us_metro_roster.py`, the panel construction scripts, `run_us_metro_baselines.py`, `run_us_metro_transfer_baseline.py`, `run_us_metro_fewshot_adaptation.py`, `run_us_metro_event_uncertainty.py`, `analyze_us_metro_transfer_explainability.py`, `analyze_transfer_statistical_support.py`, `build_manuscript_result_tables.py`, and `build_manuscript_figures.py`.

Ethically, the study uses public environmental measurements and does not involve human-subject data. The main risk is interpretive overreach. Forecast results should not be presented as regulatory determinations, medical advice, or validated public-warning systems. The study supports an applied ML benchmark claim and identifies where further validation is needed.

## 9. Conclusion

This study builds a reproducible US-metro PM2.5 forecasting benchmark and evaluates chronological baselines, leave-metro-out transfer, few-shot adaptation, event screening, split-conformal intervals, and feature-group explainability. The benchmark contains 30 PM2.5 monitors, two years of hourly PM2.5/weather data, and strict temporal and spatial evaluation.

The main empirical result is that transfer and few-shot adaptation improve medium-horizon forecasting at 6h, 24h, and 48h, with the strongest paired adaptation support at 6h and the clearest few-shot advantage over persistence at 6h, 24h, and 48h. The main boundary is that 1h forecasts remain persistence-dominated, and rare 35 ug/m3 event screening is weak at longer horizons. The feature-group analysis explains the horizon pattern: PM2.5 history dominates at 1h, while weather, calendar, and station context become more important at longer horizons.

The paper should therefore be framed as a bounded, reproducible applied ML study. Its value is in the strict benchmark, the medium-horizon transfer evidence, the uncertainty baseline, and the transparent claim boundary. The next research step is to test graph or sequence models against the same protocol and to strengthen rare-event modeling.

## Declaration of generative AI and AI-assisted technologies in the manuscript preparation process

During the preparation of this work, the author used OpenAI Codex as a human-directed coding assistant for script implementation and debugging, and as a support tool for literature organization and wording refinement. The author directed the research design, data analysis decisions, interpretation, manuscript claims, and final revisions, and takes full responsibility for the content of the manuscript.

## References

Di, Q., Amini, H., Shi, L., Kloog, I., Silvern, R., Kelly, J., Sabath, M. B., Choirat, C., Koutrakis, P., Lyapustin, A., Wang, Y., Mickley, L. J., & Schwartz, J. (2019). An ensemble-based model of PM2.5 concentration across the contiguous United States with high spatiotemporal resolution. Environment International, 130, Article 104909. https://doi.org/10.1016/j.envint.2019.104909.
Gibbs, I., & Candes, E. (2021). Adaptive conformal inference under distribution shift. Advances in Neural Information Processing Systems, 34. https://doi.org/10.48550/arXiv.2106.00170.
Karimian, H., Li, Q., Wu, C., Qi, Y., Mo, Y., Chen, G., Zhang, X., & Sachdeva, S. (2019). Evaluation of different machine learning approaches to forecasting PM2.5 mass concentrations. Aerosol and Air Quality Research, 19(6), 1400–1410. https://doi.org/10.4209/aaqr.2018.12.0450.
Kim, D. Y., Jin, D. Y., & Suk, H. I. (2023). Spatiotemporal graph neural networks for predicting mid-to-long-term PM2.5 concentrations. Journal of Cleaner Production, 415, Article 138880. https://doi.org/10.1016/j.jclepro.2023.138880.
Lei, J., G'Sell, M., Rinaldo, A., Tibshirani, R. J., & Wasserman, L. (2018). Distribution-free predictive inference for regression. Journal of the American Statistical Association, 113(523), 1094–1111. https://doi.org/10.1080/01621459.2017.1307116.
Liu, Y., Ma, J., Dhillon, P., & Mei, Q. (2024). PM2.5 forecasting under distribution shift: A graph learning approach. AI Open, 5, 23–29. https://doi.org/10.1016/j.aiopen.2023.11.001.
Malakouti, S. M. (2025). From accurate to actionable: Interpretable PM2.5 forecasting with feature engineering and SHAP for the Liverpool-Wirral region. Environmental Challenges, 21, Article 101290. https://doi.org/10.1016/j.envc.2025.101290.
NASA POWER (2026). NASA POWER data services: Temporal APIs. Retrieved from https://power.larc.nasa.gov/docs/services/api/temporal/. Accessed May 21, 2026.
OpenAQ (2026a). About open data on AWS. Retrieved from https://docs.openaq.org/aws/about. Accessed May 21, 2026.
OpenAQ (2026b). OpenAQ API documentation. Retrieved from https://docs.openaq.org/. Accessed May 21, 2026.
Qi, Y., Li, Q., Karimian, H., & Liu, D. (2019). A hybrid model for spatiotemporal forecasting of PM2.5 based on graph convolutional neural network and long short-term memory. Science of the Total Environment, 664, 1–10. https://doi.org/10.1016/j.scitotenv.2019.01.333.
Stankeviciute, K., Alaa, A. M., & van der Schaar, M. (2021). Conformal time-series forecasting. Advances in Neural Information Processing Systems, 34. https://proceedings.neurips.cc/paper/2021/hash/312f1ba2a72318edaaa995a67835fad5-Abstract.html.
Teng, M., Li, S., Xing, J., Fan, C., Yang, J., Wang, S., Song, G., Ding, Y., Dong, J., & Wang, S. (2023). 72-hour real-time forecasting of ambient PM2.5 by hybrid graph deep neural network with aggregated neighborhood spatiotemporal information. Environment International, 176, Article 107971. https://doi.org/10.1016/j.envint.2023.107971.
U.S. Census Bureau (2020). TIGERweb 2020 urban areas population tables [dataset]. Retrieved from https://tigerweb.geo.census.gov/tigerwebmain/Files/acs24/tigerweb_acs24_ua_2020_tab20_us.html. Accessed May 21, 2026.
U.S. Census Bureau (2023). Cartographic boundary files: 2023 states, 1:20,000,000 [dataset]. Retrieved from https://www2.census.gov/geo/tiger/GENZ2023/shp/cb_2023_us_state_20m.zip. Accessed May 21, 2026.
U.S. Census Bureau (2024). Annual county resident population estimates, April 1, 2020 to July 1, 2024 [dataset]. Retrieved from https://www2.census.gov/programs-surveys/popest/datasets/2020-2024/counties/totals/co-est2024-alldata.csv. Accessed May 21, 2026.
U.S. Census Bureau (2026). Census geocoder geographies service. Retrieved from https://geocoding.geo.census.gov/geocoder/geographies/coordinates. Accessed May 21, 2026.
Wang, W., Zhao, S., Jiao, L., Taylor, M., Zhang, B., Xu, G., & Hou, H. (2019). Estimation of PM2.5 concentrations in China using a spatial back propagation neural network. Scientific Reports, 9, Article 13788. https://doi.org/10.1038/s41598-019-50177-1.
Wang, S., Li, Y., Zhang, J., Meng, Q., Meng, L., & Gao, F. (2020). PM2.5-GNN: A domain knowledge enhanced graph neural network for PM2.5 forecasting. In Proceedings of the 28th International Conference on Advances in Geographic Information Systems (pp. 163–166). Association for Computing Machinery. https://doi.org/10.1145/3397536.3422208.
Yao, B., Ling, G., Liu, F., & Ge, M. F. (2024). Multi-source variational mode transfer learning for enhanced PM2.5 concentration forecasting at data-limited monitoring stations. Expert Systems with Applications, 238, Article 121714. https://doi.org/10.1016/j.eswa.2023.121714.
Zhao, Q., Liu, J., Yang, X., Qi, H., & Lian, J. (2025). Spatiotemporal PM2.5 forecasting via dynamic geographical graph neural network. Environmental Modelling & Software, 186, Article 106351. https://doi.org/10.1016/j.envsoft.2025.106351.
Zhou, S., Wang, W., Zhu, L., Qiao, Q., & Kang, Y. (2024a). Deep-learning architecture for PM2.5 concentration prediction: A review. Environmental Science and Ecotechnology, 21, Article 100400. https://doi.org/10.1016/j.ese.2024.100400.
Zhou, X., Wang, J., Wang, J., & Guan, Q. (2024b). Predicting air quality using a multi-scale spatiotemporal graph attention network. Information Sciences, 680, Article 121072. https://doi.org/10.1016/j.ins.2024.121072.
