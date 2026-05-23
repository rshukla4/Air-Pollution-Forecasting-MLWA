# Research Brief

## Proposed title

Transferable and Explainable Spatiotemporal Forecasting of Urban PM2.5 Using OpenAQ, NASA POWER, and Open Geospatial Context

## Target journal fit

*Machine Learning with Applications* is a peer-reviewed open-access journal focused on applied machine learning and reusable scientific software. This project should be framed as an applied ML contribution with a reproducible open-data pipeline, not simply as an environmental case study.

Journal fit:

- Applied ML problem with direct public-health and climate relevance.
- Reusable code and data-processing pipeline.
- Benchmarkable task: cross-city PM2.5 forecasting.
- Methodological contribution: transfer learning under spatial and temporal distribution shift.
- Interpretability and uncertainty outputs useful for decision support.

## Core research question

Can a transferable spatiotemporal machine-learning framework improve hourly PM2.5 forecasting in cities with limited local monitoring history by combining OpenAQ ground observations, NASA POWER meteorology, and open socioeconomic/geospatial context?

## Sub-questions

1. How much does cross-city pretraining improve PM2.5 forecasts for low-data target cities compared with city-specific models?
2. Which graph structure works best for sensor/city transfer: distance-only, meteorology-aware, road/land-use-aware, or learned adaptive adjacency?
3. Do uncertainty-calibrated forecasts remain reliable under temporal distribution shift and high-pollution episodes?
4. Can model explanations identify stable pollution drivers across cities, or are driver patterns mostly city-specific?

## Candidate contribution

The paper should contribute a reproducible benchmark and method, tentatively named:

**XCity-AQ: an explainable cross-city air-quality forecasting pipeline for low-data PM2.5 monitoring settings.**

Expected contributions:

- Open-data integration pipeline joining OpenAQ S3 measurements, NASA POWER meteorology, World Bank indicators, and OpenStreetMap features.
- Cross-city transfer benchmark with train/source cities, low-data target cities, and temporal holdout periods.
- Model comparison across classical, deep time-series, and graph/attention models.
- Probabilistic forecasting with quantile or conformal intervals.
- Explainability layer for meteorological, temporal, and geospatial drivers.

## Primary outcome

Hourly PM2.5 concentration forecast at horizons:

- 1 hour
- 6 hours
- 24 hours
- 48 hours

Secondary outcomes:

- High-pollution event detection above locally meaningful thresholds.
- Forecast interval calibration.
- Cross-city transfer degradation or gain.

## Initial hypothesis

Cross-city pretraining will improve low-data target-city performance, but only when the model is regularized against distribution shift and supplied with meteorological/geospatial context. Purely learned graph models may overfit source-city structure, while hybrid graphs that encode distance, weather similarity, and urban form should generalize more reliably.

## Scope

In scope:

- PM2.5 first, with optional PM10/NO2 extension after the pilot.
- Hourly forecasting.
- Station-level and city-level aggregation.
- Open-data-only workflow.
- Reproducible code and documented data lineage.

Out of scope for the first paper:

- Causal attribution of pollution sources.
- Health outcome modeling.
- Operational deployment.
- Private or paid data.

## Main risks

- OpenAQ metadata discovery via v3 API requires a free key. The S3 archive remains public, but station selection is easier with an API key.
- Sensor coverage differs heavily across cities and years.
- OpenAQ values are harmonized but still inherit upstream provider limitations and licensing/attribution duties.
- NASA POWER meteorology is gridded/reanalysis-derived and may not capture local street-canyon conditions.

