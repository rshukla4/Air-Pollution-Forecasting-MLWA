"""Find PM2.5 reference-monitor candidates from the OpenAQ v3 API."""

from __future__ import annotations

import argparse
import csv
import json
import os
from pathlib import Path
import urllib.parse
import urllib.request


API_ROOT = "https://api.openaq.org/v3"


def get_json(path: str, api_key: str, params: dict[str, object] | None = None) -> dict:
    query = f"?{urllib.parse.urlencode(params or {})}" if params else ""
    request = urllib.request.Request(
        f"{API_ROOT}{path}{query}",
        headers={"X-API-Key": api_key},
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.loads(response.read())


def resolve_parameter_id(api_key: str, parameter_name: str) -> int:
    page = 1
    while True:
        payload = get_json(
            "/parameters",
            api_key,
            {"parameter_type": "pollutant", "limit": 100, "page": page},
        )
        for item in payload.get("results") or []:
            if str(item.get("name", "")).lower() == parameter_name.lower():
                return int(item["id"])
        if len(payload.get("results") or []) < 100:
            break
        page += 1
    raise RuntimeError(f"Could not resolve OpenAQ parameter id for {parameter_name!r}")


def flatten_location(item: dict) -> dict[str, str]:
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
        "location_id": str(item.get("id", "")),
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
        "instrument_names": ";".join(str(instrument.get("name", "")) for instrument in instruments),
        "sensor_ids": ";".join(sorted(set(sensor_ids))),
        "sensor_parameters": ";".join(sorted(set(parameters))),
        "license_names": ";".join(str(license_item.get("name", "")) for license_item in licenses),
        "datetime_first": str((item.get("datetimeFirst") or {}).get("utc", "")),
        "datetime_last": str((item.get("datetimeLast") or {}).get("utc", "")),
    }


def passes_datetime_filters(
    row: dict[str, str],
    datetime_first_before: str,
    datetime_last_after: str,
) -> bool:
    first = row.get("datetime_first", "")
    last = row.get("datetime_last", "")
    if datetime_first_before and (not first or first > datetime_first_before):
        return False
    if datetime_last_after and (not last or last < datetime_last_after):
        return False
    return True


def search_locations(
    api_key: str,
    parameter_id: int,
    max_candidates: int,
    limit: int,
    max_pages: int,
    iso: str | None,
    sort_order: str,
    datetime_first_before: str,
    datetime_last_after: str,
) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    seen: set[str] = set()
    for page in range(1, max_pages + 1):
        params: dict[str, object] = {
            "parameters_id": parameter_id,
            "monitor": "true",
            "mobile": "false",
            "limit": limit,
            "page": page,
            "order_by": "id",
            "sort_order": sort_order,
        }
        if iso:
            params["iso"] = iso
        payload = get_json("/locations", api_key, params)
        results = payload.get("results") or []
        if not results:
            break
        for item in results:
            row = flatten_location(item)
            if row["location_id"] in seen:
                continue
            if row["is_monitor"] != "True":
                continue
            if "pm25" not in row["sensor_parameters"].split(";"):
                continue
            if not passes_datetime_filters(row, datetime_first_before, datetime_last_after):
                continue
            seen.add(row["location_id"])
            rows.append(row)
            if len(rows) >= max_candidates:
                return rows
        if len(results) < limit:
            break
    return rows


def write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = sorted({key for row in rows for key in row})
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parameter", default="pm25")
    parser.add_argument("--max-candidates", type=int, default=100)
    parser.add_argument("--limit", type=int, default=100)
    parser.add_argument("--max-pages", type=int, default=20)
    parser.add_argument("--sort-order", choices=["asc", "desc"], default="desc")
    parser.add_argument("--datetime-first-before", default="")
    parser.add_argument("--datetime-last-after", default="")
    parser.add_argument("--iso", default="")
    parser.add_argument("--out", default="data/processed/openaq_api_monitor_candidates.csv")
    parser.add_argument("--raw-out", default="data/processed/openaq_api_monitor_candidates_raw.json")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    api_key = os.environ.get("OPENAQ_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAQ_API_KEY is required but was not set.")

    parameter_id = resolve_parameter_id(api_key, args.parameter)
    rows = search_locations(
        api_key=api_key,
        parameter_id=parameter_id,
        max_candidates=args.max_candidates,
        limit=args.limit,
        max_pages=args.max_pages,
        iso=args.iso or None,
        sort_order=args.sort_order,
        datetime_first_before=args.datetime_first_before,
        datetime_last_after=args.datetime_last_after,
    )
    write_csv(Path(args.out), rows)
    Path(args.raw_out).write_text(
        json.dumps({"parameter": args.parameter, "parameter_id": parameter_id, "rows": rows}, indent=2),
        encoding="utf-8",
    )
    print(f"Resolved {args.parameter} to OpenAQ parameter id {parameter_id}")
    print(f"Wrote {len(rows)} monitor candidates to {args.out}")


if __name__ == "__main__":
    main()
