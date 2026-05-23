"""Probe public OpenAQ S3 archive access without an API key."""

from __future__ import annotations

import csv
import gzip
import io
import urllib.request
import xml.etree.ElementTree as ET


BUCKET = "https://openaq-data-archive.s3.amazonaws.com"
NS = {"s3": "http://s3.amazonaws.com/doc/2006-03-01/"}


def list_common_prefixes(prefix: str, max_keys: int = 20) -> list[str]:
    url = f"{BUCKET}/?list-type=2&prefix={prefix}&delimiter=/&max-keys={max_keys}"
    with urllib.request.urlopen(url, timeout=30) as response:
        root = ET.fromstring(response.read())
    return [
        node.find("s3:Prefix", NS).text
        for node in root.findall("s3:CommonPrefixes", NS)
        if node.find("s3:Prefix", NS) is not None
    ]


def read_gzip_csv(url: str, limit: int = 5) -> list[dict[str, str]]:
    with urllib.request.urlopen(url, timeout=30) as response:
        payload = response.read()
    with gzip.GzipFile(fileobj=io.BytesIO(payload)) as gz:
        text = io.TextIOWrapper(gz, encoding="utf-8", errors="replace", newline="")
        reader = csv.DictReader(text)
        rows = [row for _, row in zip(range(limit), reader)]
    for row in rows:
        if row.get("units") == "µg/m³":
            row["units"] = "ug/m3"
    return rows


def main() -> None:
    print("First OpenAQ archive location prefixes:")
    for prefix in list_common_prefixes("records/csv.gz/locationid=", max_keys=10):
        print(f"  {prefix}")

    sample = (
        f"{BUCKET}/records/csv.gz/locationid=8118/year=2024/month=01/"
        "location-8118-20240101.csv.gz"
    )
    print("\nSample New Delhi PM2.5 rows:")
    for row in read_gzip_csv(sample, limit=5):
        print(row)


if __name__ == "__main__":
    main()
