"""Screen preliminary OpenAQ S3 PM2.5 inventory candidates."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re

import pandas as pd


LOW_COST_SIDE_CHANNELS = {
    "humidity",
    "temperature",
    "pressure",
    "voc",
    "pm1",
    "um003",
    "um005",
    "um010",
    "um025",
    "um050",
    "um100",
}
CODED_NAME = re.compile(r"^[A-Z0-9]{4,}[-_]")


def split_semicolon(value: object) -> list[str]:
    if pd.isna(value):
        return []
    return [part for part in str(value).split(";") if part]


def likely_low_cost(row: pd.Series) -> bool:
    parameters = set(split_semicolon(row.get("parameters_seen")))
    if parameters.intersection(LOW_COST_SIDE_CHANNELS):
        return True
    location = str(row.get("location", ""))
    if CODED_NAME.search(location):
        return True
    if "TCEH-PA" in location or "PurpleAir" in location:
        return True
    return False


def screen_status(row: pd.Series) -> str:
    years_count = int(row["years_count"])
    months_count = int(row["months_count"])
    valid_hours = int(row["unique_utc_hours_sampled"])
    if row["likely_low_cost_or_private_sensor"]:
        return "exclude_or_review_low_cost"
    if years_count >= 2 and months_count >= 4 and valid_hours >= 80:
        return "priority_metadata_review"
    if years_count >= 2 and months_count >= 3 and valid_hours >= 50:
        return "secondary_metadata_review"
    return "insufficient_sampled_coverage"


def add_screening_columns(frame: pd.DataFrame) -> pd.DataFrame:
    screened = frame.copy()
    screened["years_count"] = screened["target_years_seen"].apply(lambda value: len(split_semicolon(value)))
    screened["months_count"] = screened["target_months_seen"].apply(lambda value: len(split_semicolon(value)))
    screened["likely_low_cost_or_private_sensor"] = screened.apply(likely_low_cost, axis=1)
    screened["screen_status"] = screened.apply(screen_status, axis=1)
    screened["coarse_region"] = screened.apply(
        lambda row: f"{'N' if float(row['lat']) >= 0 else 'S'}_{'E' if float(row['lon']) >= 0 else 'W'}",
        axis=1,
    )
    return screened.sort_values(
        ["screen_status", "years_count", "months_count", "unique_utc_hours_sampled"],
        ascending=[True, False, False, False],
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input",
        default="data/processed/openaq_pm25_inventory_discovery_2024_2025.csv",
    )
    parser.add_argument(
        "--out",
        default="data/processed/openaq_pm25_inventory_discovery_screened.csv",
    )
    parser.add_argument(
        "--summary-out",
        default="data/processed/openaq_pm25_inventory_discovery_screened_summary.json",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    frame = pd.read_csv(args.input)
    screened = add_screening_columns(frame)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    screened.to_csv(out_path, index=False)

    summary = {
        "input_rows": int(len(frame)),
        "screen_status_counts": screened["screen_status"].value_counts().to_dict(),
        "coarse_region_counts": screened["coarse_region"].value_counts().to_dict(),
        "priority_location_ids": screened.loc[
            screened["screen_status"] == "priority_metadata_review",
            "location_id",
        ].astype(int).tolist(),
        "secondary_location_ids": screened.loc[
            screened["screen_status"] == "secondary_metadata_review",
            "location_id",
        ].astype(int).tolist(),
    }
    Path(args.summary_out).write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Wrote screened candidates to {out_path}")
    print(f"Wrote summary to {args.summary_out}")
    print(summary)


if __name__ == "__main__":
    main()
