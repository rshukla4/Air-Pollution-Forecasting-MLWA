# Monitor-First Collection Run

Created: 2026-05-20

## Purpose

Accelerate data collection by using OpenAQ v3 metadata before expensive full-year S3 scans.

## Implemented acceleration

| Component | File | Effect |
|---|---|---|
| API monitor search | `scripts/openaq_api_candidate_search.py` | Pulls PM2.5 `isMonitor=True`, `mobile=False` locations from OpenAQ v3. |
| Parallel S3 scan | `scripts/openaq_s3_inventory.py` | Adds `--workers` to scan location IDs concurrently. |
| S3 manifest cache | `scripts/openaq_s3_inventory.py` | Adds `--cache-dir` and SHA-256 cache keys for prefix/object listings. |
| Pipeline orchestration | `scripts/monitor_first_collection.py` | Runs API search, S3 full-year scan, full-year screen, metadata enrichment, and final join. |

The API key is read from `OPENAQ_API_KEY`. It is not written to project files.

## Target-20 command

```powershell
$env:OPENAQ_API_KEY='<redacted>'
python .\scripts\monitor_first_collection.py --target 20 --candidate-pool 60 --workers 8 --api-limit 100 --api-max-pages 20 --api-sort-order asc --prefix monitor_first_target20
Remove-Item Env:\OPENAQ_API_KEY
```

## Outputs

| Output | Role |
|---|---|
| `data/processed/monitor_first_target20_api_monitor_candidates.csv` | API-filtered monitor candidate pool. |
| `data/processed/monitor_first_target20_s3_full_inventory.csv` | Full-year 2024-2025 S3 PM2.5 coverage scan. |
| `data/processed/monitor_first_target20_s3_full_screened.csv` | Full-year coverage classification. |
| `data/processed/monitor_first_target20_metadata.csv` | OpenAQ v3 metadata for coverage-pass candidates. |
| `data/processed/monitor_first_target20_joined.csv` | Coverage plus metadata eligibility table. |
| `data/processed/monitor_first_target20_roster.csv` | Selected top 20 benchmark candidates by coverage. |
| `data/processed/monitor_first_target20_roster_summary.json` | Target-20 roster summary. |

## Run result

| Metric | Value |
|---|---:|
| API monitor candidates requested | 60 |
| Candidates retained in S3 full-year scan | 57 |
| Full-year coverage-pass candidates | 32 |
| Metadata-confirmed benchmark candidates | 32 |
| Selected target roster | 20 |
| Selected roster minimum coverage | 92.82% |
| Selected roster median coverage | 95.495% |
| Selected roster maximum coverage | 98.92% |

Selected location IDs:

```text
216, 157, 220, 221, 73, 26, 45, 54, 72, 65,
25, 68, 27, 155, 210, 69, 218, 223, 191, 213
```

## Selected roster composition

Country counts:

| Country | Count |
|---|---:|
| Chile | 11 |
| United States | 7 |
| United Kingdom | 2 |

Provider counts:

| Provider | Count |
|---|---:|
| Chile - SINCA | 11 |
| AirNow | 7 |
| London Air Quality Network | 1 |
| EEA | 1 |

## Interpretation

The acceleration worked. The target of 20 verified PM2.5 government-monitor candidates was exceeded because 32 metadata-confirmed benchmark candidates were found from a 60-location API monitor pool.

The roster is not yet the final benchmark roster because it is geographically imbalanced. It is suitable for initial multi-city pipeline development and baseline testing. The final paper benchmark should continue discovery until it has broader regional representation.

## Next action

Run additional monitor-first windows with API pagination or country filters to improve geographic diversity before freezing the benchmark roster.

---

## Logical Certificate

### Premises:
The OpenAQ API key was used through `OPENAQ_API_KEY`. The monitor-first pipeline filtered OpenAQ v3 locations to PM2.5 monitors whose metadata spans 2024-2025, scanned full-year PM2.5 rows from S3 using parallel workers and manifest cache, screened unique UTC-hour coverage, enriched coverage-pass candidates with metadata, and selected the top 20 by coverage.

### Execution Path:
The target-20 run requested 60 API monitor candidates, scanned 2024-2025 S3 data with 8 workers, found 32 full-year coverage-pass metadata-confirmed benchmark candidates, and wrote the selected top 20 roster plus summaries.

### Formal Conclusion:
The accelerated data-collection workflow is implemented and verified. It reached the target of 20 verified PM2.5 government-monitor candidates, but the roster requires further geographic balancing before final benchmark use.
