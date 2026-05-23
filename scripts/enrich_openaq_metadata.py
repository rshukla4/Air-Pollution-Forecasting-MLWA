"""Fetch OpenAQ v3 location metadata for candidate location IDs."""

from __future__ import annotations

import argparse
import csv
import json
import os
from pathlib import Path
import urllib.request


API_ROOT = "https://api.openaq.org/v3"


def fetch_location(location_id: int, api_key: str) -> dict:
    request = urllib.request.Request(
        f"{API_ROOT}/locations/{location_id}",
        headers={"X-API-Key": api_key},
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.loads(response.read())


def flatten_location(location_id: int, payload: dict) -> dict[str, str]:
    results = payload.get("results") or []
    if not results:
        return {"location_id": str(location_id), "metadata_status": "no_results"}

    item = results[0]
    coordinates = item.get("coordinates") or {}
    country = item.get("country") or {}
    owner = item.get("owner") or {}
    provider = item.get("provider") or {}
    instruments = item.get("instruments") or []
    sensors = item.get("sensors") or []
    licenses = item.get("licenses") or []

    parameters = []
    sensor_ids = []
    for sensor in sensors:
        sensor_ids.append(str(sensor.get("id", "")))
        parameter = sensor.get("parameter") or {}
        if parameter.get("name"):
            parameters.append(str(parameter["name"]))

    return {
        "location_id": str(location_id),
        "metadata_status": "ok",
        "api_location_id": str(item.get("id", "")),
        "name": str(item.get("name", "")),
        "locality": str(item.get("locality", "")),
        "timezone": str(item.get("timezone", "")),
        "is_mobile": str(item.get("isMobile", "")),
        "is_monitor": str(item.get("isMonitor", "")),
        "latitude": str(coordinates.get("latitude", "")),
        "longitude": str(coordinates.get("longitude", "")),
        "country_code": str(country.get("code", "")),
        "country_name": str(country.get("name", "")),
        "owner_name": str(owner.get("name", "")),
        "provider_name": str(provider.get("name", "")),
        "instrument_names": ";".join(str(item.get("name", "")) for item in instruments),
        "sensor_ids": ";".join(sorted(set(sensor_ids))),
        "sensor_parameters": ";".join(sorted(set(parameters))),
        "license_names": ";".join(str(item.get("name", "")) for item in licenses),
        "datetime_first": str((item.get("datetimeFirst") or {}).get("utc", "")),
        "datetime_last": str((item.get("datetimeLast") or {}).get("utc", "")),
    }


def write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = sorted({key for row in rows for key in row})
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--location-ids", required=True)
    parser.add_argument(
        "--out",
        default="data/processed/openaq_candidate_metadata.csv",
    )
    parser.add_argument(
        "--raw-out",
        default="data/processed/openaq_candidate_metadata_raw.json",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    api_key = os.environ.get("OPENAQ_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAQ_API_KEY is required but was not set.")

    location_ids = [int(part.strip()) for part in args.location_ids.split(",") if part.strip()]
    rows: list[dict[str, str]] = []
    raw_payloads: dict[str, dict] = {}
    for location_id in location_ids:
        print(f"Fetching OpenAQ metadata for location {location_id}")
        try:
            payload = fetch_location(location_id, api_key)
            raw_payloads[str(location_id)] = payload
            rows.append(flatten_location(location_id, payload))
        except Exception as exc:
            rows.append({"location_id": str(location_id), "metadata_status": "error", "error": str(exc)})

    write_csv(Path(args.out), rows)
    Path(args.raw_out).write_text(json.dumps(raw_payloads, indent=2), encoding="utf-8")
    print(f"Wrote flattened metadata to {args.out}")
    print(f"Wrote raw metadata to {args.raw_out}")


if __name__ == "__main__":
    main()
