# US Metro Collection Run

Created: 2026-05-20

## Purpose

Shift the benchmark data collection to a US-focused PM2.5 panel using as many distinct metro or locality buckets as possible from metadata-confirmed AirNow government monitors.

## Scope Decision

The global target-20 roster was technically valid but geographically imbalanced. The project now uses a US-focused roster for the next modeling stage because it gives stronger provider consistency, clearer metadata, and a cleaner first benchmark for cross-metro transfer experiments.

## Implemented Changes

| Component | File | Result |
|---|---|---|
| API country filter | `scripts/monitor_first_collection.py` | Adds `--iso US` so OpenAQ v3 discovery can target US monitors. |
| US metro roster selector | `scripts/select_us_metro_roster.py` | Selects one high-coverage benchmark candidate per `locality` or station-name fallback. |
| Parallel merge builder | `scripts/build_pm25_weather_pilot.py` | Adds `--workers` and `--cache-dir` so PM2.5 plus NASA POWER weather panels can be built faster. |

## Discovery Command

```powershell
$env:OPENAQ_API_KEY='<redacted>'
python .\scripts\monitor_first_collection.py --target 30 --candidate-pool 100 --workers 8 --api-limit 100 --api-max-pages 30 --api-sort-order asc --iso US --prefix us_monitor_first_2024_2025
Remove-Item Env:\OPENAQ_API_KEY
```

## Roster Selection Command

```powershell
python .\scripts\select_us_metro_roster.py --input data\processed\us_monitor_first_2024_2025_joined.csv --target 30 --out data\processed\us_metro_roster_2024_2025.csv --summary-out data\processed\us_metro_roster_2024_2025_summary.json
```

## Dataset Build Commands

```powershell
$ids = '472,216,220,342,221,240,530,288,344,331,605,326,334,507,305,559,358,242,603,234,239,577,339,260,274,259,426,384,535,289'
python .\scripts\build_pm25_weather_pilot.py --location-ids $ids --year 2024 --workers 8 --cache-dir data/cache/openaq_s3_manifest --out data\processed\us_metro_pm25_weather_2024.csv --summary-out data\processed\us_metro_pm25_weather_2024_summary.json
python .\scripts\build_pm25_weather_pilot.py --location-ids $ids --year 2025 --workers 8 --cache-dir data/cache/openaq_s3_manifest --out data\processed\us_metro_pm25_weather_2025.csv --summary-out data\processed\us_metro_pm25_weather_2025_summary.json
```

## Discovery Results

| Metric | Value |
|---|---:|
| API monitor candidates requested | 100 |
| S3 retained candidates | 95 |
| Full-year coverage-pass candidates | 68 |
| Metadata-confirmed benchmark candidates | 59 |
| Selected US metro roster | 30 |
| Distinct selected metro/locality buckets | 30 |
| Selected roster minimum coverage | 93.57% |
| Selected roster median coverage | 97.30% |
| Selected roster maximum coverage | 98.99% |

## Selected Roster

| Location ID | Station | Metro or locality | Coverage |
|---:|---|---|---:|
| 472 | Portsmouth | Boston-Cambridge-Quincy | 98.99% |
| 216 | South Bend-Shields D | South Bend-Mishawaka | 98.92% |
| 220 | Larwill | WHITLEY | 98.88% |
| 342 | Lancaster | Lancaster | 98.85% |
| 221 | Indpls-Washington Pa | Indianapolis | 98.83% |
| 240 | Waterbury | New Haven-Milford | 98.57% |
| 530 | Ware | Springfield | 98.42% |
| 288 | Hawthorne | Salt Lake City | 98.40% |
| 344 | Sunrise Acres | Las Vegas-Paradise | 98.38% |
| 331 | Lindon | Provo-Orem | 97.96% |
| 605 | Phoenix JLG Supersit | Phoenix-Mesa-Scottsdale | 97.65% |
| 326 | Jackson NCORE | Jackson | 97.60% |
| 334 | Miami Fire Station # | Miami-Fort Lauderdale-Miami Beach | 97.45% |
| 507 | Worcester - Summer S | Worcester | 97.34% |
| 305 | Smithfield | CACHE | 97.30% |
| 559 | Fall River | Providence-New Bedford-Fall River | 97.30% |
| 358 | Albemarle HS | Charlottesville | 97.09% |
| 242 | Potawatomi | FOREST | 96.98% |
| 603 | Yuma Supersite | Yuma | 96.84% |
| 234 | Enterprise - US Fore | WALLOWA | 96.61% |
| 239 | Alamo Lake | LA PAZ | 96.47% |
| 577 | Corpus Christi Dona | Corpus Christi | 96.43% |
| 339 | Waco C1037 | Waco | 96.41% |
| 260 | St. Joseph | St. Joseph | 96.32% |
| 274 | Reading Airport | Reading | 96.25% |
| 259 | Troost | Kansas City | 95.89% |
| 426 | Burdens Creek | Durham | 95.89% |
| 384 | CCNY | New York-Northern New Jersey-Long Island | 95.67% |
| 535 | Great Falls | CASCADE | 95.37% |
| 289 | LOCKELAND | Nashville-Davidson--Murfreesboro | 93.57% |

## PM2.5 Plus Weather Outputs

| Output | Locations | Rows | Missing weather rows | Runtime |
|---|---:|---:|---:|---:|
| `data/processed/us_metro_pm25_weather_2024.csv` | 30 | 255,866 | 0 | 8.73 minutes |
| `data/processed/us_metro_pm25_weather_2025.csv` | 30 | 255,826 | 0 | 7.25 minutes |

## Modeling Implication

The next modeling stage should use this roster as the first US cross-metro benchmark. The clean experimental framing is leave-metro-out or grouped metro splits, with chronological validation inside each station and no leakage across UTC-normalized forecast horizons.

---

Premises:
OpenAQ v3 metadata was filtered to US PM2.5 monitors, S3 coverage was scanned for 2024-2025, and the selected 30-location roster has one station per metro or locality bucket.

Execution Path:
The API-first pipeline produced 59 metadata-confirmed benchmark candidates, the selector retained 30 distinct US metro/locality buckets, and the PM2.5/weather builder generated 2024 and 2025 merged datasets with zero missing NASA POWER weather rows.

Formal Conclusion:
The project now has a verified US-focused 30-monitor PM2.5 plus UTC weather panel for 2024-2025, suitable for the next cross-metro modeling stage.
