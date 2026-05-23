"""Build the Stage 1 UTC PM2.5 plus NASA POWER weather pilot dataset."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
from pathlib import Path

import pandas as pd

from nasa_power_probe import fetch_power_hourly
from openaq_s3_inventory import (
    fetch_csv_rows,
    list_common_prefixes,
    list_objects,
    location_prefix,
    parse_valid_measurement,
    set_cache_dir,
)


POWER_PARAMETERS = ("T2M", "RH2M", "WS2M", "WD2M", "PRECTOTCORR", "PS")


def fetch_pm25_rows(location_id: int, year: int) -> pd.DataFrame:
    records: list[dict[str, object]] = []
    loc_prefix = location_prefix(location_id)
    year_prefix = f"{loc_prefix}year={year}/"
    month_prefixes, _ = list_common_prefixes(year_prefix, max_keys=12)
    for month_prefix in month_prefixes:
        objects = [obj for obj in list_objects(month_prefix) if obj.key.endswith(".csv.gz")]
        for obj in objects:
            for row in fetch_csv_rows(obj.key):
                if row.get("parameter") != "pm25":
                    continue
                value = parse_valid_measurement(row)
                if value is None:
                    continue
                records.append(
                    {
                        "location_id": location_id,
                        "location": row.get("location", ""),
                        "sensor_id": row.get("sensors_id", ""),
                        "lat": float(row["lat"]),
                        "lon": float(row["lon"]),
                        "datetime_local": row.get("datetime", ""),
                        "pm25_ug_m3": value,
                        "source_file": obj.key,
                    }
                )
    if not records:
        return pd.DataFrame()

    frame = pd.DataFrame.from_records(records)
    frame["datetime_utc"] = pd.to_datetime(frame["datetime_local"], utc=True).dt.floor("h")
    grouped = (
        frame.groupby(["location_id", "lat", "lon", "datetime_utc"], as_index=False)
        .agg(
            location=("location", lambda values: sorted(set(map(str, values)))[0]),
            location_names=("location", lambda values: ";".join(sorted(set(map(str, values))))),
            pm25_ug_m3=("pm25_ug_m3", "mean"),
            pm25_count=("pm25_ug_m3", "size"),
            sensor_ids=("sensor_id", lambda values: ";".join(sorted(set(map(str, values))))),
        )
        .sort_values(["location_id", "datetime_utc"])
    )
    return grouped


def fetch_weather_frame(
    location_id: int,
    latitude: float,
    longitude: float,
    start: str,
    end: str,
) -> pd.DataFrame:
    payload = fetch_power_hourly(
        latitude=latitude,
        longitude=longitude,
        start=start,
        end=end,
        parameters=POWER_PARAMETERS,
    )
    if payload.get("header", {}).get("time_standard") != "UTC":
        raise RuntimeError(f"NASA POWER did not return UTC for location {location_id}")

    parameter_payload = payload["properties"]["parameter"]
    rows: dict[pd.Timestamp, dict[str, object]] = {}
    for name, values in parameter_payload.items():
        for key, value in values.items():
            timestamp = pd.to_datetime(key, format="%Y%m%d%H", utc=True)
            rows.setdefault(timestamp, {"location_id": location_id, "datetime_utc": timestamp})
            rows[timestamp][name] = None if value == -999 else value
    return pd.DataFrame.from_records(list(rows.values())).sort_values("datetime_utc")


def build_location_dataset(location_id: int, year: int) -> tuple[pd.DataFrame | None, dict[str, object]]:
    pm25 = fetch_pm25_rows(location_id, year)
    if pm25.empty:
        return None, {"location_id": location_id, "status": "no_valid_pm25"}

    latitude = float(pm25["lat"].iloc[0])
    longitude = float(pm25["lon"].iloc[0])
    start = pm25["datetime_utc"].min().strftime("%Y%m%d")
    end = pm25["datetime_utc"].max().strftime("%Y%m%d")
    weather = fetch_weather_frame(location_id, latitude, longitude, start, end)
    merged = pm25.merge(weather, on=["location_id", "datetime_utc"], how="left")
    summary = {
        "location_id": location_id,
        "location": str(pm25["location"].iloc[0]),
        "year": year,
        "pm25_utc_hours": int(pm25["datetime_utc"].nunique()),
        "merged_rows": int(len(merged)),
        "weather_rows": int(len(weather)),
        "missing_weather_rows": int(merged["T2M"].isna().sum()),
        "first_datetime_utc": pm25["datetime_utc"].min().isoformat(),
        "last_datetime_utc": pm25["datetime_utc"].max().isoformat(),
    }
    return merged, summary


def build_dataset(
    location_ids: list[int],
    year: int,
    workers: int = 1,
) -> tuple[pd.DataFrame, list[dict[str, object]]]:
    merged_frames: list[pd.DataFrame] = []
    summaries: list[dict[str, object]] = []

    if workers <= 1:
        for location_id in location_ids:
            merged, summary = build_location_dataset(location_id, year)
            if merged is not None:
                merged_frames.append(merged)
            summaries.append(summary)
            print(f"processed {location_id}: {summary.get('status', summary.get('merged_rows'))}")
    else:
        with ThreadPoolExecutor(max_workers=workers) as executor:
            future_to_id = {
                executor.submit(build_location_dataset, location_id, year): location_id
                for location_id in location_ids
            }
            for future in as_completed(future_to_id):
                location_id = future_to_id[future]
                merged, summary = future.result()
                if merged is not None:
                    merged_frames.append(merged)
                summaries.append(summary)
                print(f"processed {location_id}: {summary.get('status', summary.get('merged_rows'))}")

    if not merged_frames:
        return pd.DataFrame(), summaries
    return pd.concat(merged_frames, ignore_index=True).sort_values(["location_id", "datetime_utc"]), summaries


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--location-ids", default="8118,1000")
    parser.add_argument("--year", type=int, default=2024)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--cache-dir", default="data/cache/openaq_s3_manifest")
    parser.add_argument("--out", default="data/processed/pm25_weather_pilot_2024.csv")
    parser.add_argument("--summary-out", default="data/processed/pm25_weather_pilot_2024_summary.json")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    set_cache_dir(args.cache_dir)
    location_ids = [int(part.strip()) for part in args.location_ids.split(",") if part.strip()]
    dataset, summaries = build_dataset(location_ids, args.year, workers=args.workers)
    if dataset.empty:
        print("No merged rows produced.")
    else:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        dataset.to_csv(out_path, index=False)
        print(f"Wrote {len(dataset)} merged rows to {out_path}")

    summary_path = Path(args.summary_out)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(summaries, indent=2), encoding="utf-8")
    print(f"Wrote summary to {summary_path}")


if __name__ == "__main__":
    main()
