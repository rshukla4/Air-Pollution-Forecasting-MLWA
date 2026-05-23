# Stage 2 Preliminary Inventory Expansion

Created: 2026-05-20

## Purpose

Expand beyond the two-station Stage 1 pilot and test whether OpenAQ S3 alone can produce candidate PM2.5 stations for cross-city forecasting.

## Scripts

| Script | Role |
|---|---|
| `scripts/openaq_s3_inventory.py` | Enumerates public OpenAQ S3 prefixes, samples PM2.5 measurement rows, and optionally enriches with OpenAQ API metadata if `OPENAQ_API_KEY` is set. |
| `scripts/screen_openaq_candidates.py` | Screens preliminary candidates for coverage, low-cost/private-sensor indicators, and coarse coordinate region. |
| `scripts/screen_full_year_candidates.py` | Screens full-year 2024-2025 candidates using unique UTC-hour coverage, month coverage, invalid-row fraction, and extreme-value flags. |
| `scripts/enrich_openaq_metadata.py` | Fetches OpenAQ v3 location metadata for candidate IDs using `OPENAQ_API_KEY`. |
| `scripts/join_candidate_metadata.py` | Joins full-year coverage screening with OpenAQ metadata and assigns benchmark eligibility. |

## Discovery commands

```powershell
python .\scripts\openaq_s3_inventory.py --parameter pm25 --years 2024,2025 --max-locations 500 --page-size 250 --months-per-year 2 --days-per-month 1 --stop-after-retained 30 --out data\processed\openaq_pm25_inventory_discovery_2024_2025.csv

python .\scripts\openaq_s3_inventory.py --parameter pm25 --years 2024,2025 --skip-prefixes 500 --max-locations 300 --page-size 250 --months-per-year 2 --days-per-month 1 --stop-after-retained 20 --out data\processed\openaq_pm25_inventory_discovery_2024_2025_window2.csv

python .\scripts\screen_openaq_candidates.py --input data\processed\openaq_pm25_inventory_discovery_2024_2025.csv --out data\processed\openaq_pm25_inventory_discovery_screened.csv --summary-out data\processed\openaq_pm25_inventory_discovery_screened_summary.json

python .\scripts\screen_openaq_candidates.py --input data\processed\openaq_pm25_inventory_discovery_2024_2025_window2.csv --out data\processed\openaq_pm25_inventory_discovery_2024_2025_window2_screened.csv --summary-out data\processed\openaq_pm25_inventory_discovery_2024_2025_window2_screened_summary.json
```

Combined outputs:

- `data/processed/openaq_pm25_inventory_discovery_combined_screened.csv`
- `data/processed/openaq_pm25_inventory_discovery_combined_screened_summary.json`

Full-year validation outputs:

- `data/processed/openaq_pm25_inventory_candidates_2024_2025_full.csv`
- `data/processed/openaq_pm25_inventory_candidates_2024_2025_full_screened.csv`
- `data/processed/openaq_pm25_inventory_candidates_2024_2025_full_screened_summary.json`

Metadata outputs:

- `data/processed/openaq_candidate_metadata_coverage_pass.csv`
- `data/processed/openaq_candidate_metadata_joined.csv`
- `data/processed/openaq_candidate_metadata_joined_summary.json`

## Combined screening result

| Category | Count |
|---|---:|
| Retained PM2.5 candidates across two discovery windows | 50 |
| Priority metadata review | 4 |
| Secondary metadata review | 3 |
| Exclude or review as low-cost/private sensor | 41 |
| Insufficient sampled coverage | 2 |

Priority metadata-review candidates:

| Location id | Initial role |
|---:|---|
| 1000 | Existing Stage 1 pilot, Presque Isle Riverside. |
| 1003 | Candidate reference-style station, Padonia. |
| 1004 | Candidate reference-style station, Padre Las Casas II. |
| 1006 | Candidate reference-style station, Painesville. |

Secondary metadata-review candidates:

| Location id | Initial role |
|---:|---|
| 1008419 | Port of Spain candidate. |
| 1008670 | 103rd St. candidate. |
| 1037394 | Imperial Hwy. candidate. |

## Full-year validation result

The 4 priority and 3 secondary metadata-review candidates were scanned over full 2024 and 2025 coverage.

Expected UTC hours across 2024 and 2025: `17,544`.

| Location id | Location | Unique UTC hours | Coverage | Invalid row % | Max PM2.5 | Status |
|---:|---|---:|---:|---:|---:|---|
| 1006 | Painesville-1006 | 17,149 | 97.75% | 0.00% | 54.4 | Coverage pass, metadata needed |
| 1000 | Presque Isle Riversi-1000 | 17,083 | 97.37% | 0.00% | 68.7 | Coverage pass, metadata needed |
| 1004 | Padre Las Casas II-932093 | 16,651 | 94.91% | 0.00% | 191.0 | Coverage pass, metadata needed |
| 1003 | Padonia-1003 | 16,527 | 94.20% | 2.44% | 360.0 | Coverage pass, metadata needed |
| 1008419 | Port of Spain-1018395 | 6,647 | 37.89% | 0.00% | 290.305 | Coverage fail |
| 1008670 | 103rd St.-1018526 | 5,765 | 32.86% | 0.00% | 172.1 | Coverage fail |
| 1037394 | Imperial Hwy.-1042322 | 12,911 | 73.59% | 0.00% | 7242.94 | Outlier review |

Current coverage-pass set:

- `1000`
- `1003`
- `1004`
- `1006`

## Metadata-gated benchmark candidates

OpenAQ v3 metadata was fetched for the 4 coverage-pass candidates and the outlier-review candidate `1037394`.

| Location id | Name | Country | Locality | Provider | Instrument | Monitor? | Eligibility |
|---:|---|---|---|---|---|---|---|
| 1000 | Presque Isle Riversi | US | AROOSTOOK | AirNow | Government Monitor | True | Benchmark candidate |
| 1003 | Padonia | US | Baltimore-Towson | AirNow | Government Monitor | True | Benchmark candidate |
| 1004 | Padre Las Casas II | CL | Padre las Casas | Chile - SINCA | Government Monitor | True | Benchmark candidate |
| 1006 | Painesville | US | Cleveland-Elyria-Mentor | AirNow | Government Monitor | True | Benchmark candidate |
| 1037394 | Imperial Hwy. | US | missing | Clarity | Clarity Sensor | False | Exclude, not monitor |

Current metadata-gated benchmark candidate set:

- `1000`
- `1003`
- `1004`
- `1006`

These are eligible for benchmark expansion, but they are not yet sufficient for the target 20 to 50 city roster.

## Screening rules

Priority metadata review:

- PM2.5 sampled in both 2024 and 2025.
- At least four sampled year-months.
- At least 80 sampled UTC hours.
- No low-cost/private-sensor signal from name or side-channel parameters.

Secondary metadata review:

- PM2.5 sampled in both 2024 and 2025.
- At least three sampled year-months.
- At least 50 sampled UTC hours.
- No low-cost/private-sensor signal from name or side-channel parameters.

Exclude or review low-cost/private sensor:

- Name appears to be an alphanumeric private/coded sensor name, or
- S3 rows include low-cost side-channel parameters such as `pm1`, particle-bin `um*`, `humidity`, `temperature`, `pressure`, or `voc`.

## Key limitation

The current no-key discovery pass is not sufficient for the final 20 to 50 city benchmark. It is biased by S3 prefix order and lacks authoritative OpenAQ v3 metadata for country, provider, owner, instrument type, and `isMonitor`.

OpenAQ documentation confirms:

- S3 files are partitioned by `locationid`, `year`, and `month`: https://docs.openaq.org/aws/about
- v3 location metadata requires an API key in `X-API-Key`: https://docs.openaq.org/using-the-api/quick-start

## Next inventory actions

1. Continue no-key discovery over additional prefix windows.
2. Full-year scan new priority candidates from each window.
3. Enrich coverage-pass candidates with OpenAQ v3 metadata.
4. Exclude `1037394` from the benchmark roster because OpenAQ reports `isMonitor=False` and `instrument_names=Clarity Sensor`.
5. Build a source-target city split after at least 20 metadata-gated monitor candidates are available.

---

## Logical Certificate

### Premises:
OpenAQ S3 provides public PM2.5 measurement rows with location IDs, coordinates, timestamps, parameters, sensor IDs, and values. Two bounded S3 discovery windows retained 50 PM2.5 candidates. Screening identified 4 priority metadata-review candidates, 3 secondary metadata-review candidates, 41 likely low-cost/private-sensor review candidates, and 2 insufficient-coverage candidates. Full-year scans of the 7 priority/secondary candidates found 4 coverage-pass candidates, 2 coverage-fail candidates, and 1 outlier-review candidate. OpenAQ v3 metadata confirms the 4 coverage-pass candidates are government monitors and confirms the outlier-review candidate is a non-monitor Clarity sensor.

### Execution Path:
The inventory script was extended with pagination, prefix skipping, and retained-candidate stopping. Two bounded discovery windows were sampled for 2024 and 2025. The screening script applied coverage thresholds, low-cost side-channel flags, coded-name detection, and coarse region counts. The 7 priority/secondary candidates were then scanned over full 2024-2025 coverage and screened by unique UTC-hour coverage, month coverage, invalid-row fraction, and extreme-value flags. OpenAQ v3 metadata was fetched for coverage-pass and outlier-review candidates, then joined to coverage results for benchmark eligibility. Outputs were written to processed CSV and JSON files.

### Formal Conclusion:
Stage 2 inventory expansion has started but is not complete. The project has 4 full-year coverage-pass government-monitor PM2.5 candidates, but final city selection requires broader no-key discovery and metadata enrichment until at least 20 monitor candidates are available.
