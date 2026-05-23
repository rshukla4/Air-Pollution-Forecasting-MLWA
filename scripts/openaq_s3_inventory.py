"""Build a PM2.5 candidate inventory from the public OpenAQ S3 archive.

The script is intentionally small and no-key by default. If OPENAQ_API_KEY is
set, it attempts one optional v3 location metadata lookup per retained station.
"""

from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor, as_completed
import gzip
import hashlib
import io
import json
import os
from dataclasses import dataclass
from pathlib import Path
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET


BUCKET = "https://openaq-data-archive.s3.amazonaws.com"
API_ROOT = "https://api.openaq.org/v3"
NS = {"s3": "http://s3.amazonaws.com/doc/2006-03-01/"}
CACHE_DIR: Path | None = None


@dataclass(frozen=True)
class S3Object:
    key: str
    size: int


def read_xml(url: str, timeout: int = 30) -> ET.Element:
    with urllib.request.urlopen(url, timeout=timeout) as response:
        return ET.fromstring(response.read())


def set_cache_dir(path: str | None) -> None:
    global CACHE_DIR
    CACHE_DIR = Path(path) if path else None
    if CACHE_DIR is not None:
        CACHE_DIR.mkdir(parents=True, exist_ok=True)


def cache_path(kind: str, key: str) -> Path | None:
    if CACHE_DIR is None:
        return None
    digest = hashlib.sha256(key.encode("utf-8")).hexdigest()
    return CACHE_DIR / f"{kind}_{digest}.json"


def list_common_prefixes(
    prefix: str,
    delimiter: str = "/",
    max_keys: int = 1000,
    continuation_token: str | None = None,
) -> tuple[list[str], str | None]:
    cache_key = json.dumps(
        {
            "prefix": prefix,
            "delimiter": delimiter,
            "max_keys": max_keys,
            "continuation_token": continuation_token,
        },
        sort_keys=True,
    )
    path = cache_path("prefixes", cache_key)
    if path is not None and path.exists():
        cached = json.loads(path.read_text(encoding="utf-8"))
        return cached["prefixes"], cached["next_token"]

    params = {
        "list-type": "2",
        "prefix": prefix,
        "delimiter": delimiter,
        "max-keys": str(max_keys),
    }
    if continuation_token:
        params["continuation-token"] = continuation_token
    url = f"{BUCKET}/?{urllib.parse.urlencode(params)}"
    root = read_xml(url)
    prefixes = [
        node.find("s3:Prefix", NS).text
        for node in root.findall("s3:CommonPrefixes", NS)
        if node.find("s3:Prefix", NS) is not None
    ]
    token_node = root.find("s3:NextContinuationToken", NS)
    next_token = token_node.text if token_node is not None else None
    if path is not None:
        path.write_text(
            json.dumps({"prefixes": prefixes, "next_token": next_token}),
            encoding="utf-8",
        )
    return prefixes, next_token


def list_objects(prefix: str, max_keys: int = 1000) -> list[S3Object]:
    cache_key = json.dumps({"prefix": prefix, "max_keys": max_keys}, sort_keys=True)
    path = cache_path("objects", cache_key)
    if path is not None and path.exists():
        return [S3Object(**item) for item in json.loads(path.read_text(encoding="utf-8"))]

    params = {
        "list-type": "2",
        "prefix": prefix,
        "max-keys": str(max_keys),
    }
    url = f"{BUCKET}/?{urllib.parse.urlencode(params)}"
    root = read_xml(url)
    objects: list[S3Object] = []
    for node in root.findall("s3:Contents", NS):
        key_node = node.find("s3:Key", NS)
        size_node = node.find("s3:Size", NS)
        if key_node is None or size_node is None:
            continue
        objects.append(S3Object(key=key_node.text, size=int(size_node.text)))
    if path is not None:
        path.write_text(
            json.dumps([{"key": obj.key, "size": obj.size} for obj in objects]),
            encoding="utf-8",
        )
    return objects


def parse_location_id(prefix: str) -> int:
    marker = "locationid="
    suffix = prefix.split(marker, 1)[1]
    return int(suffix.split("/", 1)[0])


def location_prefix(location_id: int) -> str:
    return f"records/csv.gz/locationid={location_id}/"


def collect_location_prefixes(max_locations: int, page_size: int, skip_prefixes: int = 0) -> list[str]:
    prefixes: list[str] = []
    token: str | None = None
    target_count = max_locations + skip_prefixes
    while len(prefixes) < target_count:
        page, token = list_common_prefixes(
            "records/csv.gz/locationid=",
            max_keys=min(page_size, target_count - len(prefixes)),
            continuation_token=token,
        )
        prefixes.extend(page)
        if not token or not page:
            break
    return prefixes[skip_prefixes:skip_prefixes + max_locations]


def fetch_csv_rows(key: str, max_rows: int | None = None) -> list[dict[str, str]]:
    with urllib.request.urlopen(f"{BUCKET}/{key}", timeout=60) as response:
        payload = response.read()
    with gzip.GzipFile(fileobj=io.BytesIO(payload)) as gz:
        text = io.TextIOWrapper(gz, encoding="utf-8", errors="replace", newline="")
        reader = csv.DictReader(text)
        if max_rows is None:
            return list(reader)
        return [row for _, row in zip(range(max_rows), reader)]


def normalize_units(value: str) -> str:
    return value.replace("µ", "u").replace("³", "3")


def parse_valid_measurement(row: dict[str, str]) -> float | None:
    try:
        value = float(row.get("value", ""))
    except ValueError:
        return None
    if value < 0:
        return None
    return value


def to_utc_hour(value: str) -> str | None:
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return None
    return parsed.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:00:00Z")


def fetch_location_metadata(location_id: int, api_key: str | None) -> dict[str, str]:
    if not api_key:
        return {}
    request = urllib.request.Request(
        f"{API_ROOT}/locations/{location_id}",
        headers={"X-API-Key": api_key},
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            payload = json.loads(response.read())
    except Exception as exc:
        return {"api_metadata_error": str(exc)}
    results = payload.get("results") or []
    if not results:
        return {"api_metadata_error": "no results"}
    item = results[0]
    country = item.get("country") or {}
    provider = item.get("provider") or {}
    owner = item.get("owner") or {}
    instruments = item.get("instruments") or []
    return {
        "api_name": str(item.get("name", "")),
        "api_country_code": str(country.get("code", "")),
        "api_country_name": str(country.get("name", "")),
        "api_timezone": str(item.get("timezone", "")),
        "api_is_monitor": str(item.get("isMonitor", "")),
        "api_provider": str(provider.get("name", "")),
        "api_owner": str(owner.get("name", "")),
        "api_instruments": "; ".join(str(x.get("name", "")) for x in instruments),
    }


def scan_location(
    location_prefix: str,
    years: list[int],
    months_per_year: int,
    days_per_month: int,
    target_parameter: str,
    api_key: str | None,
) -> dict[str, str] | None:
    location_id = parse_location_id(location_prefix)
    sampled_files: list[str] = []
    observed_target_rows: list[dict[str, str]] = []
    valid_target_rows: list[dict[str, str]] = []
    valid_values: list[float] = []
    parameters_seen: set[str] = set()
    sensors_seen: set[str] = set()
    years_with_target: set[int] = set()
    months_with_target: set[str] = set()
    utc_hours: set[str] = set()

    for year in years:
        year_prefix = f"{location_prefix}year={year}/"
        month_prefixes, _ = list_common_prefixes(year_prefix, max_keys=12)
        for month_prefix in month_prefixes[:months_per_year]:
            objects = [obj for obj in list_objects(month_prefix) if obj.key.endswith(".csv.gz")]
            for obj in objects[:days_per_month]:
                rows = fetch_csv_rows(obj.key)
                sampled_files.append(obj.key)
                for row in rows:
                    parameter = row.get("parameter", "")
                    parameters_seen.add(parameter)
                    if row.get("sensors_id"):
                        sensors_seen.add(row["sensors_id"])
                    if parameter != target_parameter:
                        continue
                    observed_target_rows.append(row)
                    value = parse_valid_measurement(row)
                    if value is None:
                        continue
                    valid_target_rows.append(row)
                    valid_values.append(value)
                    utc_hour = to_utc_hour(row.get("datetime", ""))
                    if utc_hour:
                        utc_hours.add(utc_hour)
                    years_with_target.add(year)
                    month = obj.key.split("/month=", 1)[1].split("/", 1)[0]
                    months_with_target.add(f"{year}-{month}")

    if not valid_target_rows:
        return None

    first = valid_target_rows[0]
    datetimes = sorted(row.get("datetime", "") for row in valid_target_rows if row.get("datetime"))
    record = {
        "location_id": str(location_id),
        "location": first.get("location", ""),
        "lat": first.get("lat", ""),
        "lon": first.get("lon", ""),
        "target_parameter": target_parameter,
        "units": normalize_units(first.get("units", "")),
        "sampled_files": str(len(sampled_files)),
        "target_rows_observed": str(len(observed_target_rows)),
        "target_rows_valid": str(len(valid_target_rows)),
        "target_rows_invalid": str(len(observed_target_rows) - len(valid_target_rows)),
        "unique_utc_hours_sampled": str(len(utc_hours)),
        "target_years_seen": ";".join(str(year) for year in sorted(years_with_target)),
        "target_months_seen": ";".join(sorted(months_with_target)),
        "first_datetime_sampled": datetimes[0] if datetimes else "",
        "last_datetime_sampled": datetimes[-1] if datetimes else "",
        "min_value_sampled": str(min(valid_values)) if valid_values else "",
        "max_value_sampled": str(max(valid_values)) if valid_values else "",
        "parameters_seen": ";".join(sorted(parameters_seen)),
        "sensor_ids_seen": ";".join(sorted(sensors_seen)),
        "metadata_source": "s3_rows",
        "s3_location_prefix": location_prefix,
    }
    record.update(fetch_location_metadata(location_id, api_key))
    return record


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
    parser.add_argument("--years", default="2024", help="Comma-separated years to sample.")
    parser.add_argument("--max-locations", type=int, default=50)
    parser.add_argument("--page-size", type=int, default=1000)
    parser.add_argument(
        "--skip-prefixes",
        type=int,
        default=0,
        help="Skip this many location prefixes before scanning. Useful for bounded discovery windows.",
    )
    parser.add_argument(
        "--stop-after-retained",
        type=int,
        default=0,
        help="Stop after this many retained candidates. Zero scans all selected prefixes.",
    )
    parser.add_argument(
        "--location-ids",
        default="",
        help="Comma-separated location ids to scan directly. Overrides --max-locations discovery.",
    )
    parser.add_argument("--months-per-year", type=int, default=1)
    parser.add_argument("--days-per-month", type=int, default=1)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--cache-dir", default="data/cache/openaq_s3_manifest")
    parser.add_argument("--out", default="data/processed/openaq_pm25_inventory.csv")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    set_cache_dir(args.cache_dir)
    years = [int(part.strip()) for part in args.years.split(",") if part.strip()]
    api_key = os.environ.get("OPENAQ_API_KEY")
    if args.location_ids.strip():
        location_prefixes = [
            location_prefix(int(part.strip()))
            for part in args.location_ids.split(",")
            if part.strip()
        ]
    else:
        location_prefixes = collect_location_prefixes(
            args.max_locations,
            args.page_size,
            args.skip_prefixes,
        )
    rows: list[dict[str, str]] = []

    def scan(prefix: str) -> tuple[str, dict[str, str] | None]:
        return prefix, scan_location(
            location_prefix=prefix,
            years=years,
            months_per_year=args.months_per_year,
            days_per_month=args.days_per_month,
            target_parameter=args.parameter,
            api_key=api_key,
        )

    if args.workers <= 1:
        for index, prefix in enumerate(location_prefixes, start=1):
            print(f"[{index}/{len(location_prefixes)}] scanning {prefix}")
            _, record = scan(prefix)
            if record:
                rows.append(record)
                print(f"  retained {record['location_id']} {record['location']}")
                if args.stop_after_retained and len(rows) >= args.stop_after_retained:
                    print(f"Stopping after {len(rows)} retained candidates.")
                    break
    else:
        with ThreadPoolExecutor(max_workers=args.workers) as executor:
            future_to_prefix = {executor.submit(scan, prefix): prefix for prefix in location_prefixes}
            completed = 0
            for future in as_completed(future_to_prefix):
                completed += 1
                prefix, record = future.result()
                print(f"[{completed}/{len(location_prefixes)}] scanned {prefix}")
                if record:
                    rows.append(record)
                    print(f"  retained {record['location_id']} {record['location']}")
                    if args.stop_after_retained and len(rows) >= args.stop_after_retained:
                        print(f"Stopping after {len(rows)} retained candidates.")
                        break

    out_path = Path(args.out)
    if rows:
        write_csv(out_path, rows)
        print(f"Wrote {len(rows)} candidate rows to {out_path}")
    else:
        print("No matching candidate rows found in the sampled prefixes.")


if __name__ == "__main__":
    main()
