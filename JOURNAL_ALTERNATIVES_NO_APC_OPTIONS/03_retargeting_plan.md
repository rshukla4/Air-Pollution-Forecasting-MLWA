# Retargeting Plan

## Current Manuscript Core

Current title:

`A Reproducible US Monitor-Locality Benchmark for Transferable PM2.5 Forecasting with OpenAQ and NASA POWER`

Core contribution:

- Reproducible open-data PM2.5 benchmark.
- 30 US monitor-locality buckets.
- 2024 and 2025 hourly OpenAQ plus NASA POWER panel.
- Chronological baselines.
- Leave-location-out transfer.
- Few-shot target adaptation.
- Local-only controls.
- No-absolute-spatial feature control.
- Event screening.
- Split-conformal intervals.
- Feature-group explainability.

## Option A: Environmental Modelling & Software

### Revised framing

Make the manuscript a reproducible environmental modelling and software benchmark, not primarily a machine-learning paper.

### Title option

`A Reproducible Open-Data Benchmark for Transferable PM2.5 Forecasting Across US Monitoring Sites`

### Abstract changes

- Move reproducible workflow, data engineering, and software scripts into the first half.
- Use "environmental modelling" and "forecast evaluation" more often than "applied machine learning".
- Emphasize strict UTC alignment, monitor selection, and benchmark reproducibility.

### Discussion changes

- Add a paragraph on how the benchmark can support environmental model evaluation and agency reproducibility.
- Keep MLWA-style bounded claims.

### Estimated work

Low to moderate. This is the easiest retargeting path.

## Option B: Expert Systems with Applications

### Revised framing

Make the manuscript an applied intelligent-systems benchmark for environmental monitoring agencies.

### Title option

`Transferable PM2.5 Forecasting as an Applied Intelligent-System Benchmark Across US Monitoring Sites`

### Abstract changes

- Emphasize operational forecasting, intelligent decision support, model transfer, and explainability.
- Keep local-only and no-absolute-spatial controls visible.

### Discussion changes

- Explain why classical tabular systems remain strong operational baselines.
- Add a short paragraph on agency deployment constraints and resource-limited settings.

### Estimated work

Moderate. ESWA may expect stronger model comparison or intelligent-systems novelty.

## Option C: Applied Soft Computing

### Revised framing

Make the paper a computational-intelligence benchmark with robust empirical controls.

### Title option

`Transferable PM2.5 Forecasting with Tabular Ensemble Baselines, Few-Shot Adaptation, and Uncertainty Controls`

### Abstract changes

- Emphasize ensemble learning, transfer adaptation, event weighting, and uncertainty intervals.
- Avoid overstating algorithmic novelty.

### Discussion changes

- Position the paper as a strong baseline package for later sequence or graph soft-computing models.

### Estimated work

Moderate.

## Option D: Atmospheric Environment

### Revised framing

Make the manuscript an atmospheric PM2.5 forecasting and monitoring-network paper.

### Title option

`Open-Data PM2.5 Forecasting Across US Monitoring Sites: Transferability, Meteorological Context, and Event-Screening Limits`

### Abstract changes

- Lead with PM2.5 monitoring, meteorology, and air-quality interpretation.
- Move machine-learning details later.

### Discussion changes

- Add more atmospheric interpretation.
- Discuss NASA POWER spatial scale, monitor coverage bias, high-event limitations, and relevance for atmospheric composition forecasting.

### Estimated work

High. This is a domain rewrite.

## Option E: Stochastic Environmental Research and Risk Assessment

### Revised framing

Make uncertainty and risk assessment central.

### Title option

`Transferable PM2.5 Forecasting Under Spatial Distribution Shift: Error, Uncertainty, and Rare-Event Screening Across US Monitoring Sites`

### Abstract changes

- Lead with distribution shift, uncertainty, conformal coverage, and rare-event screening.
- Treat MAE results as part of risk-relevant forecast evaluation.

### Discussion changes

- Expand conformal interval interpretation.
- Expand high-event warning limitations.

### Estimated work

High.

