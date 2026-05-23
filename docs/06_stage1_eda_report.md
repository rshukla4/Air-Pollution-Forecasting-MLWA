# Stage 1 EDA Report

Created: 2026-05-20

## Inputs

| Input | Rows |
|---|---:|
| `data/processed/pm25_weather_pilot_2024.csv` | 15,797 |
| `data/processed/pm25_weather_pilot_2025.csv` | 17,103 |

Station key:

- `location_id=8118`: New Delhi. The source rows use two names, `New Delhi-8118` and `US Diplomatic Post: New Delhi-8118`; analysis groups by `location_id`.
- `location_id=1000`: Presque Isle Riverside.

## Generated outputs

Tables:

- `data/processed/pm25_weather_eda_summary.csv`
- `data/processed/pm25_weather_correlations.csv`
- `data/processed/pm25_weather_eda_summary.json`

Figures:

- `reports/figures/pm25_daily_timeseries_2024_2025.png`
- `reports/figures/pm25_hourly_profile_2024_2025.png`
- `reports/figures/pm25_monthly_coverage_2024_2025.png`
- `reports/figures/pm25_weather_correlations_2024_2025.png`

Reproduction command:

```powershell
python .\scripts\explore_pm25_weather_pilot.py
```

## Coverage and missingness

| Location id | Year | Observed PM2.5 UTC hours | Coverage | Weather missing values |
|---:|---:|---:|---:|---:|
| 1000 | 2024 | 8,431 | 95.98% | 0 |
| 8118 | 2024 | 7,366 | 83.86% | 0 |
| 1000 | 2025 | 8,652 | 98.77% | 0 |
| 8118 | 2025 | 8,451 | 96.47% | 0 |

Interpretation:

- Both pilot stations satisfy the Stage 1 feasibility threshold for two-year PM2.5/weather analysis.
- NASA POWER joins are complete after the UTC boundary correction in `scripts/build_pm25_weather_pilot.py`.
- New Delhi 2024 has the weakest PM2.5 coverage among the four location-year pairs and should be flagged in modeling.

## PM2.5 distribution

| Location id | Year | Mean | Median | 95th percentile | Max |
|---:|---:|---:|---:|---:|---:|
| 1000 | 2024 | 5.364 | 3.9 | 14.7 | 47.3 |
| 8118 | 2024 | 107.171 | 69.0 | 298.75 | 1000.0 |
| 1000 | 2025 | 5.503 | 3.7 | 16.3 | 68.7 |
| 8118 | 2025 | 89.316 | 58.0 | 268.0 | 539.0 |

Interpretation:

- The pilot pair is deliberately high contrast: New Delhi has high PM2.5 burden and Presque Isle Riverside has low PM2.5 burden.
- New Delhi has extreme values, including a 2024 maximum of 1000.0 ug/m3. These should be flagged rather than automatically deleted until source behavior is checked.

## Weather correlations

Strongest observed patterns:

- New Delhi PM2.5 is negatively correlated with temperature in both years: `r=-0.5222` in 2024 and `r=-0.5905` in 2025.
- New Delhi PM2.5 is positively correlated with surface pressure in both years: `r=0.5807` in 2024 and `r=0.6413` in 2025.
- Presque Isle Riverside PM2.5 is negatively correlated with wind speed: `r=-0.2817` in 2024 and `r=-0.2277` in 2025.
- Presque Isle Riverside has weaker PM2.5/weather correlations overall, consistent with lower pollutant variability.

Interpretation:

- The pilot confirms meteorology is relevant but city-specific.
- The New Delhi temperature and pressure patterns support keeping weather variables in the baseline benchmark.
- Correlation is descriptive only. It is not causal evidence.

## Stage 1 decision

Stage 1 feasibility pilot is complete.

Next research step:

1. Expand from two stations to a broader PM2.5 inventory.
2. Add inclusion/exclusion thresholds for coverage, metadata availability, and geographic diversity.
3. Move to Phase 2 literature/source investigation in parallel with station inventory expansion.

---

## Logical Certificate

### Premises:
The 2024 and 2025 PM2.5/weather pilot CSVs exist, contain two stable location IDs, and have zero missing NASA POWER weather values after UTC boundary correction. The EDA script groups by `location_id`, not by mutable station name.

### Execution Path:
The EDA script loaded both pilot datasets, validated required columns, computed coverage and PM2.5 summaries, computed Pearson correlations with weather variables, generated four PNG figures, and wrote CSV and JSON summaries.

### Formal Conclusion:
The Stage 1 feasibility pilot is complete for the two-station 2024-2025 dataset. The project can proceed to broader station inventory and Phase 2 research investigation.
