"""Audit how the selected roster relates to top Census urban areas.

This script does not reselect the benchmark roster. It documents the boundary
between the implemented coverage-first roster and a separate population-ranked
study design.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from build_metro_roster_map import (
    CACHE,
    GEOCODER_URL,
    REGION_NAMES,
    UA_POP_URL,
    cached_table,
    first_geo,
)
import requests


ROOT = Path(__file__).resolve().parents[1]
CANDIDATES = ROOT / "data" / "processed" / "us_monitor_first_2024_2025_joined.csv"
ROSTER = ROOT / "data" / "processed" / "us_metro_roster_2024_2025.csv"
TABLES = ROOT / "reports" / "tables"
REPORTS = ROOT / "reports" / "integrity"


def geocode_candidate(row: pd.Series) -> dict[str, object]:
    cache_path = CACHE / "geocoder_population_rank_audit" / f"{int(row['location_id'])}.json"
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    if cache_path.exists():
        return json.loads(cache_path.read_text(encoding="utf-8"))
    response = requests.get(
        GEOCODER_URL,
        params={
            "x": float(row["longitude"]),
            "y": float(row["latitude"]),
            "benchmark": "Public_AR_Current",
            "vintage": "Current_Current",
            "format": "json",
        },
        timeout=60,
    )
    response.raise_for_status()
    payload = response.json()
    cache_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload


def annotate_with_urban_area(frame: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    for record in frame.to_dict("records"):
        row = pd.Series(record)
        payload = geocode_candidate(row)
        urban = first_geo(payload, "Urban Areas")
        state = first_geo(payload, "States")
        out = dict(record)
        out["urban_area_geoid"] = str(urban.get("GEOID", ""))
        out["urban_area_name"] = str(urban.get("NAME", ""))
        out["census_region"] = REGION_NAMES.get(str(state.get("REGION", "")), "Unknown")
        rows.append(out)
    return pd.DataFrame(rows)


def main() -> None:
    ua = cached_table(UA_POP_URL, "tigerweb_ua_2020_population.csv")
    ua["POP100"] = pd.to_numeric(ua["POP100"], errors="coerce")
    ua_top = (
        ua[["GEOID", "NAME", "POP100"]]
        .dropna(subset=["POP100"])
        .sort_values("POP100", ascending=False)
        .head(30)
        .reset_index(drop=True)
    )
    ua_top["urban_area_rank"] = ua_top.index + 1

    candidates = pd.read_csv(CANDIDATES)
    eligible = candidates[
        (candidates["benchmark_eligibility"] == "benchmark_candidate")
        & (candidates["country_code"] == "US")
        & candidates["latitude"].notna()
        & candidates["longitude"].notna()
    ].copy()
    roster = pd.read_csv(ROSTER)

    eligible_geo = annotate_with_urban_area(eligible)
    roster_geo = annotate_with_urban_area(roster)

    rows: list[dict[str, object]] = []
    for _, urban in ua_top.iterrows():
        geoid = str(urban["GEOID"])
        eligible_hits = eligible_geo[eligible_geo["urban_area_geoid"] == geoid]
        roster_hits = roster_geo[roster_geo["urban_area_geoid"] == geoid]
        rows.append(
            {
                "urban_area_rank": int(urban["urban_area_rank"]),
                "urban_area_name": str(urban["NAME"]),
                "urban_area_population_2020": int(urban["POP100"]),
                "selected_roster_monitor_count": int(len(roster_hits)),
                "eligible_candidate_monitor_count": int(len(eligible_hits)),
                "selected_location_ids": ";".join(roster_hits["location_id"].astype(int).astype(str)),
                "eligible_candidate_location_ids": ";".join(eligible_hits["location_id"].astype(int).astype(str)),
                "interpretation": (
                    "selected"
                    if len(roster_hits)
                    else "eligible_not_selected"
                    if len(eligible_hits)
                    else "not_in_eligible_candidate_pool"
                ),
            }
        )

    audit = pd.DataFrame(rows)
    TABLES.mkdir(parents=True, exist_ok=True)
    out = TABLES / "table_s01_population_rank_boundary_audit.csv"
    audit.to_csv(out, index=False)

    roster_ranked = roster_geo.merge(
        ua_top[["GEOID", "urban_area_rank", "POP100"]], left_on="urban_area_geoid", right_on="GEOID", how="left"
    )
    roster_ranked_out = TABLES / "table_s02_selected_roster_population_rank_context.csv"
    roster_ranked[
        [
            "location_id",
            "name",
            "metro_key",
            "urban_area_name",
            "urban_area_rank",
            "POP100",
            "coverage_pct_2024_2025",
            "census_region",
        ]
    ].to_csv(roster_ranked_out, index=False)

    summary = {
        "top_30_urban_areas": 30,
        "top_30_with_selected_roster_monitor": int((audit["selected_roster_monitor_count"] > 0).sum()),
        "top_30_with_eligible_candidate_monitor": int((audit["eligible_candidate_monitor_count"] > 0).sum()),
        "selected_roster_monitors_in_top_30_urban_areas": int(roster_ranked["urban_area_rank"].notna().sum()),
        "selected_roster_count": int(len(roster)),
        "eligible_candidate_count": int(len(eligible)),
        "outputs": [str(out.relative_to(ROOT)), str(roster_ranked_out.relative_to(ROOT))],
    }
    REPORTS.mkdir(parents=True, exist_ok=True)
    summary_path = REPORTS / "population_rank_boundary_audit_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
