# Stage 1 Research Scoping

Created: 2026-05-20

Skill mode: `deep-research`, Phase 1 scoping.

## Workspace read status

The project folder has been read end to end. The active materials are:

| File | Verified role |
|---|---|
| `README.md` | Project overview, target journal, current access notes, immediate probe commands. |
| `docs/00_research_brief.md` | Working title, journal fit, core research question, sub-questions, hypotheses, risks. |
| `docs/01_data_sources.md` | Data source inventory, OpenAQ S3 pattern, NASA POWER fields, candidate station strategy. |
| `docs/02_methodology_blueprint.md` | Forecasting task, feature groups, baselines, candidate model, transfer experiments, metrics. |
| `docs/03_literature_seed.md` | Initial source seed and search strings. |
| `docs/04_work_plan.md` | Six-stage work plan from pilot to manuscript. |
| `references/sources.bib` | Initial verified bibliography seed. |
| `scripts/openaq_s3_probe.py` | Public OpenAQ S3 listing and sample file reader. |
| `scripts/nasa_power_probe.py` | NASA POWER hourly point API probe, now explicit about UTC time. |
| `data/raw/*.csv.gz` | Two small OpenAQ samples for access and schema verification. |

## Verified local observations

1. OpenAQ S3 archive access works without an API key for historical measurement files.
2. OpenAQ v3 API access requires an API key for endpoint calls using the `X-API-Key` header, so metadata discovery should either use a user-provided free key or a no-key S3 inventory workflow.
3. The New Delhi sample `locationid=8118` contains hourly `pm25` values on 2024-01-01.
4. The Del Norte sample `locationid=2178` contains `pm10`, so it cannot serve as a PM2.5 pilot station unless a separate PM2.5 file is found.
5. NASA POWER hourly point access works without a key.
6. NASA POWER hourly defaults to Local Solar Time. The probe must request `time-standard=UTC` to align with UTC-normalized OpenAQ records.

## Research question brief

Primary research question:

Can a transferable, explainable spatiotemporal machine-learning framework improve hourly PM2.5 forecasting in low-data target cities by combining OpenAQ ground observations, NASA POWER meteorology, and open geospatial context?

Refined sub-questions:

1. Does cross-city pretraining improve 1h, 6h, 24h, and 48h PM2.5 forecasts under few-shot target-city adaptation?
2. Which graph construction generalizes best across cities: distance-only, meteorology-aware, urban-form-aware, or learned adaptive adjacency?
3. Do calibrated prediction intervals remain valid during temporal distribution shift and high-pollution episodes?
4. Are explanation patterns stable across cities, or do meteorological and urban-form drivers remain city-specific?

FINER assessment:

| Criterion | Assessment |
|---|---|
| Feasible | Feasible if station inventory finds at least 20 PM2.5 locations with multi-year hourly coverage. The New Delhi sample already verifies one PM2.5 S3 path. |
| Interesting | Strong for applied ML because the task combines transfer, shift, calibration, and explainability in a public-health setting. |
| Novel | The strongest novelty is the combination of open-data cross-city transfer, uncertainty calibration, explainability, and reproducible data lineage. |
| Ethical | Low risk because the study uses public environmental data, but geographic coverage bias and overclaiming health implications must be controlled. |
| Relevant | Aligned with Machine Learning with Applications because the target contribution is an applied ML system and reproducible benchmark. |

## Methodology starting position

The first research phase should stay empirical and benchmark-driven:

1. Build a reproducible PM2.5 station inventory from OpenAQ S3.
2. Select source and target cities with explicit coverage thresholds.
3. Create UTC-aligned hourly panels of PM2.5 plus NASA POWER weather.
4. Add lightweight open geospatial descriptors after the PM2.5/weather pilot is stable.
5. Establish persistence, seasonal naive, random forest, and gradient-boosting baselines before deep graph models.
6. Treat graph neural networks as the model contribution only after the benchmark and leakage controls are validated.

## Evidence base started

The current framing is supported by these verified sources:

- OpenAQ documents the public S3 archive root and partition pattern by `locationid`, `year`, and `month`: https://docs.openaq.org/aws/about
- OpenAQ documents API usage with `X-API-Key`, confirming the API-key dependency for v3 metadata calls: https://docs.openaq.org/using-the-api/quick-start
- NASA POWER documents the hourly point API and its UTC versus Local Solar Time behavior: https://power.larc.nasa.gov/docs/services/api/temporal/hourly/
- Machine Learning with Applications describes itself as a peer-reviewed open-access applied ML journal and includes reusable scientific software in scope: https://www.sciencedirect.com/journal/machine-learning-with-applications
- Liu et al. frame PM2.5 forecasting under temporal distribution shift as a graph-learning benchmark problem: https://doi.org/10.1016/j.aiopen.2023.11.001
- Wang et al. propose PM2.5-GNN as a domain-knowledge graph neural network for PM2.5 forecasting: https://arxiv.org/abs/2002.12898
- Zhou et al. propose a multi-scale spatiotemporal graph attention model for air-quality prediction: https://doi.org/10.1016/j.ins.2024.121072
- The MSVMTL paper addresses PM2.5 forecasting at data-limited monitoring stations using transfer learning: https://doi.org/10.1016/j.eswa.2023.121714
- The Liverpool-Wirral PM2.5 study supports SHAP-based interpretability as an operational forecasting concern: https://doi.org/10.1016/j.envc.2025.101290

## Devil's Advocate checkpoint

Critical issue:

The current two-station pilot claim is not valid as a PM2.5 pilot because `locationid=2178` currently verifies `pm10`, not `pm25`.

High-severity risks:

1. Time alignment leakage can occur if OpenAQ timestamps are normalized to UTC but NASA POWER is left in Local Solar Time.
2. OpenAQ S3 alone gives measurements, but station discovery and metadata enrichment are easier with an OpenAQ API key.
3. Cross-city transfer claims will be weak unless the station inventory enforces coverage, sensor type, and geographic diversity criteria before model development.

Medium-severity risks:

1. OpenStreetMap completeness varies across regions, so OSM-derived urban-form features need missingness indicators and sensitivity analysis.
2. NASA POWER gridded meteorology may underrepresent urban microclimates, especially street-canyon effects.
3. Learned adaptive graphs may improve in-sample accuracy while degrading under leave-city-out transfer.

## Immediate research actions

1. Replace or relabel the Del Norte PM10 sample before using it in any PM2.5 experiment.
2. Build a no-key S3 station inventory script that enumerates candidate locations, years, months, pollutants, coordinates, and coverage.
3. Identify 5 to 10 confirmed PM2.5 pilot locations before expanding to the 20 to 50 city benchmark.
4. Generate the first New Delhi PM2.5 plus NASA POWER UTC merge for at least one month, then one year.
5. Define leakage rules before fitting any model: chronological split, no future pollutant lags, no future observed weather unless the task explicitly assumes forecast-weather inputs.

## Stage 1 remediation status

Implemented controls:

1. `scripts/nasa_power_probe.py` requests `time-standard=UTC`.
2. `scripts/openaq_s3_inventory.py` samples the public S3 archive and retains only locations with verified `parameter=pm25` rows.
3. `docs/01_data_sources.md` now labels `locationid=2178` as a PM10 schema/access example, not a PM2.5 pilot.
4. `docs/04_work_plan.md` now requires a confirmed second PM2.5 pilot location and UTC weather alignment.

Verification outputs:

| Output | Result |
|---|---|
| `data/processed/openaq_pm25_inventory_smoke.csv` | Smoke scan retained valid PM2.5 rows after excluding negative fill values. |
| `data/processed/openaq_pm25_inventory_pilot_candidates.csv` | Three-day targeted scan retained New Delhi `8118` and Presque Isle Riverside `1000`, each with 69 valid sampled UTC hours. |
| `data/processed/openaq_pm25_inventory_pilot_month.csv` | January 2024 scan retained New Delhi `8118` with 712 valid sampled UTC hours and Presque Isle Riverside `1000` with 685 valid sampled UTC hours. |
| `data/processed/openaq_pm25_inventory_pilot_2024.csv` | Full-year 2024 scan retained New Delhi `8118` with 7,366 valid sampled UTC hours and Presque Isle Riverside `1000` with 8,431 valid sampled UTC hours. |
| `data/processed/openaq_pm25_inventory_pilot_2025.csv` | Full-year 2025 scan retained New Delhi `8118` with 8,451 valid sampled UTC hours and Presque Isle Riverside `1000` with 8,652 valid sampled UTC hours. |
| `data/processed/pm25_weather_pilot_2024.csv` | UTC PM2.5/weather merge produced 15,797 rows and zero missing NASA POWER weather values. |
| `data/processed/pm25_weather_pilot_2025.csv` | UTC PM2.5/weather merge produced 17,103 rows and zero missing NASA POWER weather values. |
| `data/processed/pm25_weather_eda_summary.csv` | Coverage and PM2.5 summary for both pilot stations in 2024 and 2025. |
| `data/processed/pm25_weather_correlations.csv` | Pearson correlations between PM2.5 and NASA POWER weather variables. |
| `reports/figures/*.png` | Four EDA figures for daily PM2.5, hourly PM2.5, monthly coverage, and weather correlations. |

Current pilot pair:

1. New Delhi, India: `locationid=8118`.
2. Presque Isle Riverside, United States: `locationid=1000`.

Stage 1 decision:

The feasibility pilot is complete. The next step is broader PM2.5 station inventory expansion and Phase 2 literature/source investigation.

## Phase 1 checkpoint

Stage 1 feasibility scoping is complete for the two-station 2024-2025 pilot. The next valid deep-research step is Phase 2 investigation: systematic literature expansion and source verification.

Next execution target:

Broaden the OpenAQ S3 PM2.5 inventory beyond `8118` and `1000`, then screen candidate cities using coverage, metadata, and geographic-diversity thresholds.

---

## Logical Certificate

### Premises:
The workspace contains research documents, access probes, inventory tooling, merge tooling, EDA tooling, a seed bibliography, raw OpenAQ samples, processed pilot datasets, and EDA figures. Local probes confirmed public OpenAQ S3 access and NASA POWER hourly access. The New Delhi sample contains PM2.5. The Del Norte sample contains PM10. The current confirmed PM2.5 pilot pair is `locationid=8118` and `locationid=1000`. NASA POWER weather joins are requested in UTC. The 2024 and 2025 PM2.5/weather pilot datasets have zero missing NASA POWER weather values.

### Execution Path:
The folder was inventoried with `rg --files`, text/code files were read directly, compressed samples were streamed through Python, access probes were executed, OpenAQ S3 inventory was built, 2024 and 2025 UTC PM2.5/weather merges were generated, and EDA summaries and figures were produced. Scripts compile successfully, and station-name instability for `locationid=8118` is handled by grouping on `location_id`.

### Formal Conclusion:
Stage 1 feasibility is complete for the two-station 2024-2025 pilot. The next directive is broader PM2.5 station inventory expansion plus Phase 2 literature and source investigation.
