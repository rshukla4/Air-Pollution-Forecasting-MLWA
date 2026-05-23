"""Run a monitor-first PM2.5 candidate collection pipeline."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

import pandas as pd


def run_command(args: list[str], env: dict[str, str]) -> None:
    print("Running:", " ".join(args))
    subprocess.run(args, check=True, env=env)


def select_location_ids(path: Path, pool_size: int) -> list[int]:
    frame = pd.read_csv(path)
    return frame["location_id"].astype(int).head(pool_size).tolist()


def study_datetime_filters(years: str) -> tuple[str, str]:
    parsed = sorted(int(part.strip()) for part in years.split(",") if part.strip())
    if not parsed:
        raise ValueError("--years must contain at least one year")
    return f"{parsed[0]}-01-01T00:00:00Z", f"{parsed[-1]}-12-31T00:00:00Z"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=int, default=20)
    parser.add_argument("--candidate-pool", type=int, default=80)
    parser.add_argument("--years", default="2024,2025")
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--api-max-pages", type=int, default=20)
    parser.add_argument("--api-limit", type=int, default=100)
    parser.add_argument("--api-sort-order", choices=["asc", "desc"], default="desc")
    parser.add_argument("--iso", default="")
    parser.add_argument("--cache-dir", default="data/cache/openaq_s3_manifest")
    parser.add_argument("--prefix", default="monitor_first")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if "OPENAQ_API_KEY" not in os.environ:
        raise RuntimeError("OPENAQ_API_KEY is required but was not set.")

    env = os.environ.copy()
    processed = Path("data/processed")
    processed.mkdir(parents=True, exist_ok=True)
    first_before, last_after = study_datetime_filters(args.years)

    api_candidates = processed / f"{args.prefix}_api_monitor_candidates.csv"
    full_inventory = processed / f"{args.prefix}_s3_full_inventory.csv"
    full_screened = processed / f"{args.prefix}_s3_full_screened.csv"
    full_summary = processed / f"{args.prefix}_s3_full_screened_summary.json"
    metadata = processed / f"{args.prefix}_metadata.csv"
    metadata_raw = processed / f"{args.prefix}_metadata_raw.json"
    joined = processed / f"{args.prefix}_joined.csv"
    joined_summary = processed / f"{args.prefix}_joined_summary.json"

    run_command(
        [
            sys.executable,
            "scripts/openaq_api_candidate_search.py",
            "--max-candidates",
            str(args.candidate_pool),
            "--limit",
            str(args.api_limit),
            "--max-pages",
            str(args.api_max_pages),
            "--sort-order",
            args.api_sort_order,
            "--iso",
            args.iso,
            "--datetime-first-before",
            first_before,
            "--datetime-last-after",
            last_after,
            "--out",
            str(api_candidates),
            "--raw-out",
            str(processed / f"{args.prefix}_api_monitor_candidates_raw.json"),
        ],
        env,
    )

    location_ids = select_location_ids(api_candidates, args.candidate_pool)
    location_arg = ",".join(str(location_id) for location_id in location_ids)
    run_command(
        [
            sys.executable,
            "scripts/openaq_s3_inventory.py",
            "--parameter",
            "pm25",
            "--location-ids",
            location_arg,
            "--years",
            args.years,
            "--months-per-year",
            "12",
            "--days-per-month",
            "31",
            "--workers",
            str(args.workers),
            "--cache-dir",
            args.cache_dir,
            "--out",
            str(full_inventory),
        ],
        env,
    )
    if not full_inventory.exists():
        raise RuntimeError(
            "S3 inventory produced no retained PM2.5 rows for the API candidate pool. "
            "Try increasing --candidate-pool, changing --api-sort-order, or widening years."
        )
    run_command(
        [
            sys.executable,
            "scripts/screen_full_year_candidates.py",
            "--input",
            str(full_inventory),
            "--out",
            str(full_screened),
            "--summary-out",
            str(full_summary),
        ],
        env,
    )

    screened = pd.read_csv(full_screened)
    coverage_pass_ids = screened.loc[
        screened["full_year_screen_status"] == "coverage_pass_metadata_needed",
        "location_id",
    ].astype(int).tolist()
    if not coverage_pass_ids:
        raise RuntimeError("No full-year coverage-pass candidates found.")

    run_command(
        [
            sys.executable,
            "scripts/enrich_openaq_metadata.py",
            "--location-ids",
            ",".join(str(location_id) for location_id in coverage_pass_ids),
            "--out",
            str(metadata),
            "--raw-out",
            str(metadata_raw),
        ],
        env,
    )
    run_command(
        [
            sys.executable,
            "scripts/join_candidate_metadata.py",
            "--coverage",
            str(full_screened),
            "--metadata",
            str(metadata),
            "--out",
            str(joined),
            "--summary-out",
            str(joined_summary),
        ],
        env,
    )

    summary = json.loads(joined_summary.read_text(encoding="utf-8"))
    candidates = summary.get("benchmark_candidate_location_ids", [])
    print(f"Benchmark candidates: {len(candidates)} / target {args.target}")
    print(candidates[: args.target])


if __name__ == "__main__":
    main()
