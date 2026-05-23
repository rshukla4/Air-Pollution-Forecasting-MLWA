"""Select a U.S. metro-diverse benchmark roster from joined candidate results."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd


def select_roster(frame: pd.DataFrame, target: int) -> pd.DataFrame:
    eligible = frame[
        (frame["benchmark_eligibility"] == "benchmark_candidate")
        & (frame["country_code"] == "US")
    ].copy()
    if eligible.empty:
        return eligible

    eligible["metro_key"] = eligible["locality"].fillna("").replace("", pd.NA)
    eligible["metro_key"] = eligible["metro_key"].fillna(eligible["name"])
    eligible = eligible.sort_values(
        ["coverage_pct_2024_2025", "months_count", "location_id"],
        ascending=[False, False, True],
    )

    first_per_metro = eligible.drop_duplicates(subset=["metro_key"], keep="first")
    selected = first_per_metro.head(target)
    if len(selected) < target:
        remaining = eligible[~eligible["location_id"].isin(selected["location_id"])]
        selected = pd.concat([selected, remaining.head(target - len(selected))], ignore_index=True)
    return selected.head(target)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True)
    parser.add_argument("--target", type=int, default=20)
    parser.add_argument("--out", default="data/processed/us_metro_roster.csv")
    parser.add_argument("--summary-out", default="data/processed/us_metro_roster_summary.json")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    frame = pd.read_csv(args.input)
    selected = select_roster(frame, args.target)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    selected.to_csv(out_path, index=False)

    summary = {
        "target": args.target,
        "selected_count": int(len(selected)),
        "selected_location_ids": selected["location_id"].astype(int).tolist(),
        "metro_count": int(selected["metro_key"].nunique()) if not selected.empty else 0,
        "metro_counts": selected["metro_key"].value_counts().to_dict() if not selected.empty else {},
        "coverage_min_pct": float(selected["coverage_pct_2024_2025"].min()) if not selected.empty else None,
        "coverage_median_pct": float(selected["coverage_pct_2024_2025"].median()) if not selected.empty else None,
        "coverage_max_pct": float(selected["coverage_pct_2024_2025"].max()) if not selected.empty else None,
    }
    Path(args.summary_out).write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Wrote U.S. metro roster to {out_path}")
    print(f"Wrote summary to {args.summary_out}")
    print(summary)


if __name__ == "__main__":
    main()
