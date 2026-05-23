"""Join OpenAQ candidate coverage screening with v3 metadata."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd


def eligibility(row: pd.Series) -> str:
    if row.get("metadata_status") != "ok":
        return "metadata_error"
    if str(row.get("is_monitor")) != "True":
        return "exclude_not_monitor"
    if "Government Monitor" not in str(row.get("instrument_names", "")):
        return "review_instrument"
    if row.get("full_year_screen_status") != "coverage_pass_metadata_needed":
        return "coverage_not_pass"
    return "benchmark_candidate"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--coverage",
        default="data/processed/openaq_pm25_inventory_candidates_2024_2025_full_screened.csv",
    )
    parser.add_argument(
        "--metadata",
        default="data/processed/openaq_candidate_metadata_coverage_pass.csv",
    )
    parser.add_argument(
        "--out",
        default="data/processed/openaq_candidate_metadata_joined.csv",
    )
    parser.add_argument(
        "--summary-out",
        default="data/processed/openaq_candidate_metadata_joined_summary.json",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    coverage = pd.read_csv(args.coverage)
    metadata = pd.read_csv(args.metadata)
    joined = coverage.merge(metadata, on="location_id", how="left", suffixes=("_coverage", "_metadata"))
    joined["benchmark_eligibility"] = joined.apply(eligibility, axis=1)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    joined.to_csv(out_path, index=False)

    summary = {
        "input_rows": int(len(joined)),
        "eligibility_counts": joined["benchmark_eligibility"].value_counts().to_dict(),
        "benchmark_candidate_location_ids": joined.loc[
            joined["benchmark_eligibility"] == "benchmark_candidate",
            "location_id",
        ].astype(int).tolist(),
        "excluded_not_monitor_location_ids": joined.loc[
            joined["benchmark_eligibility"] == "exclude_not_monitor",
            "location_id",
        ].astype(int).tolist(),
    }
    Path(args.summary_out).write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Wrote joined candidate table to {out_path}")
    print(f"Wrote summary to {args.summary_out}")
    print(summary)


if __name__ == "__main__":
    main()
