# Methodology Blueprint

## Study design

Quantitative, secondary-data, applied machine-learning study with reproducible open-data extraction.

The study should be organized as a benchmark plus model contribution:

1. Build an open-data cross-city PM2.5 forecasting dataset.
2. Compare standard and modern forecasting baselines.
3. Evaluate transfer learning under low-data target-city settings.
4. Add calibrated uncertainty and explainability.

## Forecasting task

Given historical PM2.5, weather, temporal, socioeconomic, and geospatial features up to time `t`, predict PM2.5 at horizons:

- `t + 1h`
- `t + 6h`
- `t + 24h`
- `t + 48h`

## Feature groups

Temporal:

- Hour of day
- Day of week
- Month
- Holiday/weekend where available
- Lagged PM2.5 values
- Rolling means and volatility

Meteorological:

- Temperature
- Relative humidity
- Wind speed and direction
- Precipitation
- Surface pressure
- Solar radiation if relevant

Geospatial:

- Sensor latitude/longitude
- Road density near station
- Distance to major roads
- Building/industrial/green-space proxies from OpenStreetMap
- Station neighborhood urban-form metrics

Socioeconomic:

- Country-level GDP per capita
- Urban population share
- Population density where available
- Energy/fossil-fuel indicators if useful

## Baselines

Classical:

- Persistence forecast
- Seasonal naive forecast
- ARIMA/SARIMAX where feasible
- Random forest
- XGBoost/LightGBM

Deep time-series:

- LSTM/GRU
- Temporal convolutional network
- Transformer-style temporal model

Graph/spatiotemporal:

- Distance-based graph recurrent model
- Adaptive graph convolutional recurrent model
- Graph attention model
- Hybrid graph using distance, meteorological similarity, and urban-form features

## Proposed model direction

Candidate model:

**XCity-AQFormer**

Architecture:

- Temporal encoder for station history and meteorology.
- City/station graph encoder using hybrid adjacency.
- Domain adaptation layer for city-specific calibration.
- Probabilistic head for quantile forecasts.
- Explanation outputs using attention attribution, permutation importance, and SHAP-style post-hoc analysis for tabular baselines.

## Transfer-learning experiments

Experiment A: in-city forecasting

- Train and test within the same city using chronological splits.

Experiment B: cross-city zero-shot

- Train on source cities, test directly on unseen target cities.

Experiment C: few-shot adaptation

- Pretrain on source cities.
- Fine-tune on 1 week, 1 month, 3 months, and 6 months of target-city data.

Experiment D: temporal distribution shift

- Train on earlier years.
- Test on later years and high-pollution episodes.

## Evaluation metrics

Point forecast:

- MAE
- RMSE
- sMAPE
- Skill score against persistence

High-pollution events:

- AUROC
- AUPRC
- F1
- Recall at fixed false-alert rate

Uncertainty:

- Prediction interval coverage probability
- Mean prediction interval width
- Pinball loss
- Calibration curves

Transfer:

- Relative improvement over target-only model
- Performance degradation from source to target city
- Few-shot learning curve

## Validity checks

- No future weather leakage unless explicitly framed as forecast-weather input.
- Chronological train/validation/test split.
- Leave-city-out validation.
- Sensitivity to missing-data thresholds.
- Sensitivity to station density.
- Compare monitor-only versus monitor plus low-cost sensors if sensor metadata supports it.

## Ethics and reproducibility

- Use only public/open data.
- Respect OpenAQ attribution and upstream provider terms.
- Avoid health-risk claims beyond model outputs.
- Report geographic coverage limitations explicitly.
- Release code, data manifests, and download scripts rather than redistributing large raw data files.

