# Stage 3 Simulated Peer Review

Academic-pipeline status: Stage 3 REVIEW.

Reviewed manuscript: `manuscript/pm25_transfer_mlwa_draft_v0_3.md`.

Review mode: full simulated peer review using an Editor-in-Chief, three peer reviewers, a Devil's Advocate reviewer, and editorial synthesis.

Editorial decision: Major Revision.

## Reviewer Configuration Card

| Role | Configuration | Review emphasis |
|---|---|---|
| Editor-in-Chief | Applied machine learning editor for *Machine Learning with Applications* | Journal fit, contribution clarity, claim boundary, manuscript readiness |
| Reviewer 1 | Methodology reviewer in spatiotemporal forecasting and reproducible ML | Evaluation design, leakage control, statistical support, reproducibility |
| Reviewer 2 | Air-quality domain reviewer focused on PM2.5 monitoring data | Monitor selection, PM2.5 interpretation, meteorology, event claims |
| Reviewer 3 | Operational decision-support reviewer focused on uncertainty and open science | Conformal intervals, explainability, reproducible data/code, practical relevance |
| Devil's Advocate | Critical reviewer testing novelty, overclaiming, and weakest evidence links | Incremental contribution, missing comparators, unsupported generalization |

## Executive Decision

The manuscript has a viable applied ML contribution, but it is not yet submission-ready. The strongest evidence is the strict US-metro benchmark with chronological and leave-metro-out evaluation, the medium-horizon few-shot transfer result, and the explicit claim boundary. The weakest points are contribution positioning, missing statistical uncertainty around improvements, incomplete method detail, limited rare-event evidence, and the absence of a stronger spatial, sequence, or graph comparator.

The recommended decision is Major Revision. The paper should be revised as a reproducible open benchmark and transfer-baseline study, or it should add at least one stronger spatiotemporal comparator before claiming broader model contribution.

## Editor-in-Chief Report

### Strengths

- The manuscript targets a relevant applied ML problem: PM2.5 forecasting under temporal and spatial distribution shift.
- The active dataset is coherent: 30 metadata-confirmed US PM2.5 monitors across 30 metro or locality buckets, with 255,866 rows in 2024 and 255,826 rows in 2025.
- The study avoids the invalid earlier PM10 pilot issue and now uses PM2.5-verified monitors.
- The claim boundary is explicit. The draft does not claim global generalization, graph-model superiority, regulatory readiness, or causal attribution.
- The manuscript includes useful secondary analyses: event screening, split-conformal intervals, and grouped feature importance.

### Major Concerns

1. The contribution framing remains vulnerable. If the paper is submitted as a forecasting-method paper, the lack of graph, sequence, or spatial comparator will be a major weakness. If it is submitted as an open benchmark and transfer-baseline paper, the contribution is more defensible.
2. The title and abstract sound more ambitious than the empirical model class. "Spatiotemporal" and "open geospatial context" are defensible only if the methods section makes clear that station context and weather covariates are used rather than explicit graph structure.
3. The paper needs a cleaner statement of why *Machine Learning with Applications* readers should value a classical-model benchmark. The answer should be reproducibility, strict evaluation, transfer evidence, and transparent uncertainty.
4. The manuscript is still in draft form because figure references point to local source files and the citation style has not been converted to the journal format.

### Minor Concerns

- The conclusion should separate empirical findings from next-step research directions.
- The data availability statement should specify whether processed files and scripts will be released with the manuscript.
- The OpenAQ API key should be described only as optional metadata enrichment. No private key should appear in any manuscript, repository, or supplement.

Recommendation: Major Revision.

## Reviewer 1: Methodology and Reproducibility

### Strengths

- The chronological split is appropriate: 2024 training, January to June 2025 validation, and July to December 2025 testing.
- The leave-metro-out design directly tests spatial generalization.
- The UTC alignment issue is recognized and controlled by requesting NASA POWER weather in UTC.
- Persistence is used as a serious baseline, which is essential for PM2.5 forecasting.
- Stage 2.5 integrity checks verified 19 bibliography entries, 19 in-text citation keys, 0 dangling citations, 0 orphan references, 0 failed DOI/URL checks, 0 numeric-claim failures, and 0 missing figure/table files.

### Major Concerns

1. Feature engineering is underspecified. The methods section needs the exact lag features, rolling windows, weather variables, calendar variables, station-context variables, and filtering rules.
2. Model training details are underspecified. The manuscript needs model hyperparameters, validation selection criteria, imputation behavior, random seeds, target construction rules, and software versions.
3. Few-shot adaptation needs clearer protocol definition. The draft states that target windows are used but does not sufficiently specify which months, how windows are selected, whether validation data leaks into adaptation, and how adaptation differs across horizons.
4. Statistical uncertainty around improvements is missing. The paper reports fold counts and aggregate metrics, but it should add paired confidence intervals, bootstrap intervals across metros, or a paired sign or Wilcoxon analysis for 6h, 24h, and 48h gains.
5. The conformal interval protocol is too thin. It needs the calibration split, residual pooling rule, horizon-specific calibration handling, per-metro versus source-wide calibration choice, and exchangeability caveat.

### Minor Concerns

- The methods section should define MAE skill formally.
- The table captions should state whether metrics are aggregate weighted by rows or averaged across metros.
- The manuscript should clarify whether the 30 leave-metro-out folds use identical test windows.

Recommendation: Major Revision.

## Reviewer 2: Air-Quality Domain Validity

### Strengths

- The pivot to a US-focused PM2.5 roster improves internal validity.
- The manuscript uses metadata-confirmed AirNow government monitors, which is more defensible than a mixed sensor roster.
- The paper correctly treats 1h forecasting as persistence-dominated.
- The event analysis appropriately reports AUPRC and prevalence, which is important for rare high-PM2.5 events.
- The limitations section acknowledges that 35 ug/m3 high-event detection remains weak.

### Major Concerns

1. Monitor-selection criteria need more detail. The paper should define coverage thresholds, station-type filters, geographic diversity criteria, and exclusion logic.
2. The term "metro/locality bucket" needs a reproducible definition. The reader must know how monitors were assigned to metros or localities and how duplicates were prevented.
3. NASA POWER weather is point-based and coarse relative to urban PM2.5 dynamics. The manuscript should acknowledge this spatial-resolution limitation and specify the exact meteorological variables used.
4. The high-event analysis should be demoted unless strengthened. A 35 ug/m3 prevalence near 0.9 percent and AUPRC values of 0.159 at 24h and 0.075 at 48h do not support operational warning claims.
5. The paper should avoid implying public-health actionability. It supports forecasting-benchmark conclusions, not validated warning-system conclusions.

### Minor Concerns

- The manuscript should state whether PM2.5 units are standardized as `ug/m3`.
- The data section should describe how duplicate or irregular hourly observations were handled.
- The limitations should mention wildfire, local emissions, and regional transport only where supported by data or cited literature.

Recommendation: Major Revision.

## Reviewer 3: Uncertainty, Explainability, and Open Science

### Strengths

- The split-conformal analysis gives the paper a useful uncertainty layer beyond point accuracy.
- Empirical coverage near 90 percent across horizons is useful: 0.893, 0.899, 0.903, and 0.903.
- Grouped feature importance supports the central horizon-specific explanation.
- The open-data design is aligned with reproducible applied ML.

### Major Concerns

1. Conformal intervals are presented as baseline empirical intervals, but the calibration protocol needs enough detail to reproduce the reported widths of 5.187, 10.899, 13.609, and 14.643.
2. Explainability is currently grouped importance only. That is acceptable for a benchmark paper, but the manuscript should avoid language that implies causal drivers.
3. The paper needs a reproducibility table listing data files, scripts, processed outputs, and exact run order.
4. The data and code availability statement should include a security note that API keys are environment variables and are never committed.
5. The manuscript should specify whether the OpenAQ S3 archive, OpenAQ metadata API, and NASA POWER API can fully reconstruct the processed data without private data access.

### Minor Concerns

- The figure captions should include enough information to stand alone.
- The ethics section should state that public environmental data do not remove the need for careful interpretation.
- The paper should distinguish explainability for model diagnosis from explainability for policy attribution.

Recommendation: Major Revision.

## Devil's Advocate Report

### Core Challenge

The paper may be seen as an incremental benchmark using standard tree models unless the contribution is sharpened. Current results are useful, but they are not yet groundbreaking. The strongest defensible claim is that a transparent US-metro OpenAQ plus NASA POWER benchmark shows medium-horizon transfer value under strict splits.

### Critical Risks

1. Novelty risk: The manuscript cites graph and transfer-learning papers but does not compare against graph, recurrent, transformer, or spatial-lag neural baselines.
2. Generalization risk: The study has 30 US monitors. The title and abstract must not imply global or broad cross-network conclusions.
3. Rare-event risk: The event-screening evidence is weak at high thresholds. This should be framed as a limitation and benchmark diagnostic.
4. Reproducibility risk: If methods detail remains high-level, reviewers cannot reproduce the work even though the data sources are open.
5. Evidence-strength risk: Aggregate improvements can hide metro-specific failures. The manuscript needs per-metro distributions or uncertainty intervals around the reported gains.

### Strongest Counter-Argument A Reviewer Could Make

"The paper demonstrates that histogram gradient boosting with limited target adaptation can beat persistence at medium horizons on a small US monitor set. This is useful engineering, but the manuscript does not yet establish a strong methodological advance or a sufficiently general benchmark."

### Required Response

The revision should make the paper's identity explicit. The safest route is to frame it as a reproducible benchmark and baseline-transfer study with strict evaluation and open-data reconstruction. A stronger route is to add one graph or sequence comparator, but that would require additional implementation, runtime, and verification.

Recommendation: Major Revision.

## Editorial Synthesis

### Consensus Findings

- All reviewers agree that the data-engineering correction from the invalid PM10 pilot to PM2.5-verified US monitors materially improved the project.
- All reviewers agree that the main empirical claim is bounded and promising at 6h, 24h, and 48h.
- All reviewers agree that 1h transfer should not be claimed because persistence remains strongest.
- All reviewers agree that high-threshold event forecasting is currently weak.
- All reviewers agree that the manuscript needs more methods detail and statistical uncertainty before submission.

### Decision Rationale

Major Revision is appropriate because the core empirical package is coherent and integrity-checked, but the manuscript is not yet ready for journal submission. The paper has a valid applied ML story if framed as a reproducible benchmark and transfer-baseline study. It has a weaker story if framed as a new spatiotemporal forecasting method.

### Revision Roadmap

1. Reframe the contribution.
   - Choose the benchmark-transfer framing explicitly.
   - Revise title, abstract, and introduction to emphasize open-data benchmark, strict chronological and leave-metro-out evaluation, few-shot adaptation, uncertainty, and claim boundaries.
   - Avoid implying graph-model or deep-model superiority.

2. Expand methods for reproducibility.
   - Add exact feature lists, lag windows, rolling windows, target construction rules, weather variables, calendar variables, station-context variables, model hyperparameters, split dates, random seeds, software versions, and aggregation rules.
   - Define all monitor inclusion and exclusion criteria.

3. Add statistical support for transfer gains.
   - Add per-metro distributions for MAE skill or MAE difference.
   - Add paired bootstrap intervals, sign tests, or Wilcoxon tests across metros for 6h, 24h, and 48h improvements.
   - Report both adaptation failures and adaptation improvements.

4. Clarify conformal calibration.
   - Specify calibration split, residual pooling, per-horizon calibration, per-metro versus global calibration, interval selection rule, and exchangeability caveat.
   - State that intervals are empirical held-out-metro baselines.

5. Demote or strengthen rare-event claims.
   - Treat 35 ug/m3 event results as a limitation and future-work target unless threshold-aware methods are added.
   - Keep prevalence and AUPRC central in the text.

6. Convert tables, figures, and citations to submission form.
   - Replace local figure-path references with manuscript-ready figure captions.
   - Convert citation format to the final *Machine Learning with Applications* style.
   - Ensure all tables state aggregation units.

7. Strengthen reproducibility and ethics statements.
   - Add a run-order table for scripts and outputs.
   - State that OpenAQ API keys are optional for metadata enrichment, stored in environment variables, and not committed.
   - State the limits of operational and public-health interpretation.

## Next Pipeline Step

Academic-pipeline next stage: Stage 4 REVISE.

The immediate revision target is manuscript v0.4. The minimum viable v0.4 should implement roadmap items 1, 2, 4, 5, 6, and 7 in text. Roadmap item 3 should be implemented with additional analysis if scripts can generate per-metro intervals or paired tests from existing fold metrics.

---
Premises:
The v0.3 manuscript, Stage 2.5 integrity precheck, citation-context verification, result tables, and result figures are available in the workspace. The empirical evidence shows medium-horizon transfer gains, weak 1h transfer, weak rare high-event screening, and near-90 percent empirical conformal coverage.
Execution Path:
The academic review workflow was applied as a read-only simulated review with an editor, three specialist reviewers, a Devil's Advocate reviewer, and an editorial synthesis. Each critique was derived from the manuscript's stated evidence and the verified Stage 2.5 reports.
Formal Conclusion:
The manuscript should proceed to Stage 4 REVISE with a Major Revision decision, focused on benchmark framing, reproducibility detail, statistical support, conformal protocol clarity, event-claim restraint, journal formatting, and data/code availability.
