# Data Sources

## Source inventory

| Source | Role | Access | Notes |
|---|---|---|---|
| OpenAQ S3 archive | Historical pollutant measurements | Public HTTPS/S3, no key for files | Use as primary measurement source. Files are partitioned by location, year, and month. |
| OpenAQ v3 API | Metadata, locations, sensors, latest values | Free API key required | Useful for station discovery and metadata enrichment. |
| NASA POWER hourly API | Weather covariates | Public API, no key | Global point time series for temperature, humidity, wind, precipitation, radiation, etc. |
| World Bank Indicators API | Country socioeconomic context | Public API, no key | Country-level features such as population, GDP per capita, urbanization, energy, health context. |
| OpenStreetMap via OSMnx | Local geospatial context | Public Overpass API | Road density, land-use/amenity proxies, distance to major roads, urban form indicators. |
| Optional: national portals | Validation or richer local data | Varies | EPA AQS/AirNow, EEA, UK DEFRA, etc. Can be used later for robustness checks. |

## OpenAQ S3 archive pattern

Bucket root:

```text
https://openaq-data-archive.s3.amazonaws.com/
```

Example file:

```text
records/csv.gz/locationid=8118/year=2024/month=01/location-8118-20240101.csv.gz
```

Observed columns:

```text
location_id, sensors_id, location, datetime, lat, lon, parameter, units, value
```

Pilot files already downloaded:

- `data/raw/openaq_sample_location2178_20220503.csv.gz`
- `data/raw/openaq_sample_location8118_20240101.csv.gz`

The New Delhi sample contains hourly PM2.5 values on 2024-01-01.
The Del Norte sample currently verifies OpenAQ S3 access and schema only. It contains PM10, so it is not a valid PM2.5 pilot sample.

## NASA POWER fields for first pilot

Initial parameters:

- `T2M`: temperature at 2 meters
- `RH2M`: relative humidity at 2 meters
- `WS2M`: wind speed at 2 meters
- `WD2M`: wind direction at 2 meters
- `PRECTOTCORR`: precipitation
- `PS`: surface pressure

NASA POWER hourly endpoint format:

```text
https://power.larc.nasa.gov/api/temporal/hourly/point
```

Required time standard:

```text
time-standard=UTC
```

The hourly API defaults to Local Solar Time unless a time standard is requested. All PM2.5 and weather joins must use UTC-normalized timestamps.

## Candidate station/city strategy

Phase 1 pilot:

- New Delhi, India: `locationid=8118`, high PM2.5 variability.
- Presque Isle Riverside, United States: `locationid=1000`, confirmed PM2.5 in the January 2024 one-month inventory scan.
- `locationid=2178` remains a PM10 schema/access example until a PM2.5 file is verified.

Phase 2 expansion:

- Select 20 to 50 cities across regions.
- Require at least 2 years of hourly PM2.5 data.
- Prefer cities with multiple stations for within-city graph evaluation.
- Keep a held-out set of low-data cities for transfer evaluation.

No-key inventory workflow:

```powershell
python .\scripts\openaq_s3_inventory.py --parameter pm25 --years 2024 --max-locations 100
python .\scripts\openaq_s3_inventory.py --parameter pm25 --location-ids 8118,1000 --years 2024 --months-per-year 1 --days-per-month 31 --out data\processed\openaq_pm25_inventory_pilot_month.csv
python .\scripts\openaq_s3_inventory.py --parameter pm25 --location-ids 8118,1000 --years 2025 --months-per-year 12 --days-per-month 31 --out data\processed\openaq_pm25_inventory_pilot_2025.csv
```

Optional metadata enrichment:

- If `OPENAQ_API_KEY` is set, the inventory script attempts OpenAQ v3 location metadata lookup.
- Without an API key, sensor type, country, provider, and timezone are marked as unavailable or inferred only from S3 measurement rows.
- Candidate inclusion decisions must record whether metadata came from S3 rows or the OpenAQ API.

Minimum Stage 1 candidate criteria:

- `parameter=pm25` verified from downloaded or streamed S3 measurement rows.
- Valid latitude and longitude present in measurement rows.
- UTC-compatible timestamps after parsing.
- At least one month of hourly PM2.5 data for pilot merge.
- No use of a PM10-only sample as PM2.5 evidence.

Minimum benchmark candidate criteria:

- At least 24 months with PM2.5 observations.
- At least 70 percent hourly coverage in retained months after quality filtering.
- Known monitor/sensor metadata where the OpenAQ API key is available.
- Geographic diversity across countries or regions after metadata enrichment.
- Separate source-city and held-out target-city groups defined before model training.

Current pilot processed outputs:

| Output | Rows or status |
|---|---|
| `data/processed/openaq_pm25_inventory_pilot_2024.csv` | Full-year 2024 PM2.5 inventory for `8118` and `1000`. |
| `data/processed/openaq_pm25_inventory_pilot_2025.csv` | Full-year 2025 PM2.5 inventory for `8118` and `1000`. |
| `data/processed/pm25_weather_pilot_2024.csv` | 15,797 merged PM2.5/weather rows, zero missing NASA POWER weather values. |
| `data/processed/pm25_weather_pilot_2025.csv` | 17,103 merged PM2.5/weather rows, zero missing NASA POWER weather values. |

## Data quality rules

- Standardize timestamps to UTC and retain local-time features.
- Remove impossible negative PM2.5 values.
- Flag extreme values instead of deleting automatically.
- Require minimum hourly coverage per station/month.
- Track upstream source, station, sensor id, and archive URL for each record.
- Build missingness features because missingness itself may signal provider/reporting behavior.
