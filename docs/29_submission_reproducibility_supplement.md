# Submission Reproducibility Supplement

Manuscript candidate: `manuscript/pm25_transfer_mlwa_submission_candidate.md`.

## Data Access

The study uses public environmental data and public weather data.

- PM2.5 measurements: OpenAQ public S3 archive.
- Monitor discovery and metadata enrichment: OpenAQ v3 API, with API key stored only in the `OPENAQ_API_KEY` environment variable when used.
- Weather covariates: NASA POWER hourly API requested with UTC time standard.

No private sensor data, health records, individual movement data, or human-subject data are used.

## Core Process Order

1. Verify source access.
   - `python .\scripts\openaq_s3_probe.py`
   - `python .\scripts\nasa_power_probe.py`

2. Search and validate PM2.5 monitors.
   - `python .\scripts\openaq_api_candidate_search.py`
   - `python .\scripts\monitor_first_collection.py`
   - `python .\scripts\select_us_metro_roster.py`

3. Build the US monitor-locality PM2.5/weather panel.
   - Panel outputs: `data/processed/us_metro_pm25_weather_2024.csv`, `data/processed/us_metro_pm25_weather_2025.csv`.
   - Roster output: `data/processed/us_metro_roster_2024_2025.csv`.

4. Run forecasting benchmarks.
   - `python .\scripts\run_us_metro_baselines.py`
   - `python .\scripts\run_us_metro_transfer_baseline.py`
   - `python .\scripts\run_us_metro_fewshot_adaptation.py`

5. Run event, uncertainty, and explainability analyses.
   - `python .\scripts\run_us_metro_event_uncertainty.py`
   - `python .\scripts\analyze_us_metro_transfer_explainability.py`
   - `python .\scripts\analyze_transfer_statistical_support.py`

6. Run reviewer-requested transfer controls and roster visualization.
   - `python .\scripts\run_reviewer_controls.py`
   - `python .\scripts\run_local_only_hgb_control.py`
   - `python .\scripts\build_metro_roster_map.py`
   - `python .\scripts\analyze_roster_population_rank_boundary.py`

7. Build manuscript tables and figures.
   - `python .\scripts\build_manuscript_result_tables.py`
   - `python .\scripts\build_manuscript_figures.py`

8. Build the submission-facing manuscript candidate.
   - `python .\scripts\build_submission_candidate.py`
   - `python .\scripts\build_integrated_submission_manuscript.py`
   - `python .\scripts\build_formatted_submission_docx.py`

9. Run final integrity checks.
   - `python .\scripts\audit_submission_candidate.py`
   - `python .\scripts\audit_integrated_submission_package.py`

## Key Outputs

| Output | Purpose |
|---|---|
| `reports/tables/table_01_dataset_summary.csv` | Dataset size, monitor count, coverage, and weather missingness |
| `reports/tables/table_02_chronological_baselines.csv` | Chronological baseline metrics |
| `reports/tables/table_03_transfer_fewshot_summary.csv` | Aggregate transfer and few-shot metrics |
| `reports/tables/table_04_event_screening.csv` | Event screening metrics |
| `reports/tables/table_05_conformal_intervals.csv` | Split-conformal coverage and width |
| `reports/tables/table_06_feature_group_importance.csv` | Grouped feature importance |
| `reports/tables/table_07_transfer_success_summary.csv` | Per-location transfer success summary |
| `reports/tables/table_08_transfer_statistical_support.csv` | Paired location deltas, bootstrap intervals, and sign tests |
| `reports/tables/table_09_reviewer_model_controls.csv` | Spatial transfer control without absolute geographic features |
| `reports/tables/table_10_high_event_weighting_control.csv` | High-event weighting stress test |
| `reports/tables/table_11_local_only_transfer_control.csv` | Local-only target-window HGB comparison against source-only and source-plus-target adaptation |
| `reports/tables/table_12_metro_roster_regions.csv` | US monitor roster, Census regions, coordinates, and population context |
| `reports/tables/table_s01_population_rank_boundary_audit.csv` | Boundary audit comparing the roster to the 30 largest Census urban areas |
| `reports/tables/table_s02_selected_roster_population_rank_context.csv` | Population-rank context for selected roster monitors |
| `reports/manuscript_figures/figure_01_chronological_baseline_mae.png` | Chronological baseline figure |
| `reports/manuscript_figures/figure_02_transfer_fewshot_performance.png` | Transfer and few-shot figure |
| `reports/manuscript_figures/figure_03_event_screening_auprc.png` | Event screening figure |
| `reports/manuscript_figures/figure_04_conformal_intervals.png` | Conformal interval figure |
| `reports/manuscript_figures/figure_05_feature_group_importance.png` | Feature-group importance figure |
| `reports/manuscript_figures/figure_06_metro_roster_map.png` | US monitor roster map with Census-region color and population-context bubble size |

## Environment

The current Python dependency list is stored in `requirements.txt`:

- `requests`
- `pandas`
- `numpy`
- `scikit-learn`
- `matplotlib`
- `pyarrow`
- `python-docx`
- `pyshp`

## Security Notes

- Do not commit API keys.
- Use `OPENAQ_API_KEY` for OpenAQ v3 metadata enrichment.
- The OpenAQ S3 archive and NASA POWER hourly API do not require private credentials for the core historical panel reconstruction.
