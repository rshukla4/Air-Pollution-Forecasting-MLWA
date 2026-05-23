"""Screen full-year OpenAQ PM2.5 candidates for benchmark readiness."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd


EXPECTED_HOURS_2024_2025 = 8784 + 8760


def split_semicolon(value: object) -> list[str]:
    if pd.isna(value):
        return []
    return [part for part in str(value).split(";") if part]


def classify(row: pd.Series) -> str:
    coverage = float(row["coverage_pct_2024_2025"])
    months = int(row["months_count"])
    invalid_pct = float(row["invalid_row_pct"])
    max_value = float(row["max_value_sampled"])

    if coverage >= 70 and months >= 20 and invalid_pct <= 5 and max_value <= 1000:
        return "coverage_pass_metadata_needed"
    if coverage >= 50 and months >= 14 and invalid_pct <= 10 and max_value <= 1000:
        return "conditional_coverage_metadata_needed"
    if max_value > 1000:
        return "outlier_review"
    return "coverage_fail"


def screen(frame: pd.DataFrame) -> pd.DataFrame:
    result = frame.copy()
    result["years_count"] = result["target_years_seen"].apply(lambda value: len(split_semicolon(value)))
    result["months_count"] = result["target_months_seen"].apply(lambda value: len(split_semicolon(value)))
    result["coverage_pct_2024_2025"] = (
        result["unique_utc_hours_sampled"].astype(float) / EXPECTED_HOURS_2024_2025 * 100
    ).round(2)
    result["invalid_row_pct"] = (
        result["target_rows_invalid"].astype(float)
        / result["target_rows_observed"].astype(float).clip(lower=1)
        * 100
    ).round(2)
    result["full_year_screen_status"] = result.apply(classify, axis=1)
    return result.sort_values(
        ["full_year_screen_status", "coverage_pct_2024_2025", "months_count"],
        ascending=[True, False, False],
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input",
        default="data/processed/openaq_pm25_inventory_candidates_2024_2025_full.csv",
    )
    parser.add_argument(
        "--out",
        default="data/processed/openaq_pm25_inventory_candidates_2024_2025_full_screened.csv",
    )
    parser.add_argument(
        "--summary-out",
        default="data/processed/openaq_pm25_inventory_candidates_2024_2025_full_screened_summary.json",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    frame = pd.read_csv(args.input)
    screened = screen(frame)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    screened.to_csv(out_path, index=False)

    summary = {
        "input_rows": int(len(frame)),
        "expected_hours_2024_2025": EXPECTED_HOURS_2024_2025,
        "status_counts": screened["full_year_screen_status"].value_counts().to_dict(),
        "coverage_pass_location_ids": screened.loc[
            screened["full_year_screen_status"] == "coverage_pass_metadata_needed",
            "location_id",
        ].astype(int).tolist(),
        "conditional_location_ids": screened.loc[
            screened["full_year_screen_status"] == "conditional_coverage_metadata_needed",
            "location_id",
        ].astype(int).tolist(),
        "outlier_review_location_ids": screened.loc[
            screened["full_year_screen_status"] == "outlier_review",
            "location_id",
        ].astype(int).tolist(),
    }
    Path(args.summary_out).write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Wrote screened full-year candidates to {out_path}")
    print(f"Wrote summary to {args.summary_out}")
    print(summary)


if __name__ == "__main__":
    main()
