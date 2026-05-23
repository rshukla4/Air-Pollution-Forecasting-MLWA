# Data Files

This repository includes the processed data artifacts required to reproduce the manuscript tables and model comparisons.

## Main benchmark panels

- `processed/us_metro_pm25_weather_2024.csv`
- `processed/us_metro_pm25_weather_2025.csv`

These are the two primary hourly PM2.5 plus weather panels used in the study.

## Roster and model outputs

- `processed/us_metro_roster_2024_2025.csv`
- `processed/us_metro_baseline_metrics.csv`
- `processed/us_metro_transfer_aggregate_metrics.csv`
- `processed/us_metro_transfer_fold_metrics.csv`
- `processed/us_metro_fewshot_aggregate_metrics.csv`
- `processed/us_metro_fewshot_fold_metrics.csv`
- `processed/us_metro_event_aggregate_metrics.csv`
- `processed/us_metro_event_fold_metrics.csv`
- `processed/us_metro_interval_aggregate_metrics.csv`
- `processed/us_metro_interval_fold_metrics.csv`
- `processed/us_metro_local_only_aggregate_metrics.csv`
- `processed/us_metro_local_only_fold_metrics.csv`

Raw OpenAQ downloads and local API/cache files are excluded from Git because they are reproducible from public sources and are not needed for normal result inspection.

