"""Probe NASA POWER hourly weather access for an OpenAQ station coordinate."""

from __future__ import annotations

import json
import urllib.parse
import urllib.request


ENDPOINT = "https://power.larc.nasa.gov/api/temporal/hourly/point"


def fetch_power_hourly(
    latitude: float,
    longitude: float,
    start: str,
    end: str,
    parameters: tuple[str, ...] = ("T2M", "RH2M", "WS2M"),
) -> dict:
    query = urllib.parse.urlencode(
        {
            "parameters": ",".join(parameters),
            "community": "RE",
            "longitude": longitude,
            "latitude": latitude,
            "start": start,
            "end": end,
            "format": "JSON",
            "time-standard": "UTC",
        }
    )
    with urllib.request.urlopen(f"{ENDPOINT}?{query}", timeout=60) as response:
        return json.loads(response.read())


def main() -> None:
    # OpenAQ location 8118: New Delhi-8118.
    payload = fetch_power_hourly(
        latitude=28.63576,
        longitude=77.22445,
        start="20240101",
        end="20240102",
    )
    print(payload["header"])
    print(payload["parameters"])
    for name, values in payload["properties"]["parameter"].items():
        first_items = list(values.items())[:3]
        print(name, first_items)


if __name__ == "__main__":
    main()
