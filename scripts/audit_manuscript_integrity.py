"""Manuscript integrity precheck.

This is a mechanical audit, not a substitute for final human or reviewer review.
It checks citation resolution, DOI/URL reachability, figure/table availability,
and traceability of the main numeric claims to manuscript tables.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import requests


ROOT = Path(__file__).resolve().parents[1]
BIB = ROOT / "references" / "sources.bib"
TABLES = ROOT / "reports" / "tables"
FIGURES = ROOT / "reports" / "manuscript_figures"
OUTDIR = ROOT / "reports" / "integrity"
DEFAULT_MANUSCRIPT = ROOT / "manuscript" / "pm25_transfer_mlwa_draft_v0_3.md"
DEFAULT_JSON_OUT = OUTDIR / "stage2_5_integrity_precheck.json"
DEFAULT_REPORT = ROOT / "docs" / "22_stage2_integrity_precheck_report.md"
DEFAULT_CONTEXT_REPORT = ROOT / "docs" / "23_stage2_citation_context_verification.md"


@dataclass
class BibEntry:
    key: str
    entry_type: str
    fields: dict[str, str]


def parse_bib(text: str) -> list[BibEntry]:
    entries: list[BibEntry] = []
    pattern = re.compile(r"@(?P<type>\w+)\{(?P<key>[^,]+),(?P<body>.*?)(?=\n@|\Z)", re.S)
    field_pattern = re.compile(r"\n\s*(?P<name>[a-zA-Z_]+)\s*=\s*\{(?P<value>.*?)\}\s*,?", re.S)
    for match in pattern.finditer(text):
        fields = {
            field.group("name").lower(): re.sub(r"\s+", " ", field.group("value")).strip()
            for field in field_pattern.finditer(match.group("body"))
        }
        entries.append(BibEntry(match.group("key").strip(), match.group("type"), fields))
    return entries


def citation_keys(manuscript: str) -> set[str]:
    return set(re.findall(r"@([A-Za-z0-9_]+)", manuscript))


def check_url(url: str) -> dict[str, object]:
    try:
        response = requests.get(url, timeout=20, allow_redirects=True, headers={"User-Agent": "stage2-integrity-precheck/1.0"})
        return {
            "url": url,
            "status_code": response.status_code,
            "ok": 200 <= response.status_code < 400,
            "final_url": response.url,
        }
    except Exception as exc:
        return {"url": url, "status_code": None, "ok": False, "error": str(exc)}


def check_doi(doi: str) -> dict[str, object]:
    doi_url = "https://doi.org/" + doi
    crossref_url = "https://api.crossref.org/works/" + doi
    try:
        response = requests.get(
            crossref_url,
            timeout=20,
            allow_redirects=True,
            headers={"User-Agent": "stage2-integrity-precheck/1.0"},
        )
        if 200 <= response.status_code < 300:
            message = response.json().get("message", {})
            return {
                "url": doi_url,
                "status_code": response.status_code,
                "ok": True,
                "final_url": crossref_url,
                "check_type": "crossref_doi",
                "confirmed_title": " ".join(message.get("title", [])),
                "confirmed_container": " ".join(message.get("container-title", [])),
            }
    except Exception:
        pass

    result = check_url(doi_url)
    result["check_type"] = "doi"
    if result.get("status_code") in {403, 405} and result.get("final_url") != doi_url:
        result["ok"] = True
        result["access_note"] = "doi_resolved_but_publisher_blocked_automated_access"
    return result


def check_reference(entry: BibEntry) -> dict[str, object]:
    doi = entry.fields.get("doi")
    url = entry.fields.get("url")
    if doi:
        result = check_doi(doi)
    elif url:
        result = check_url(url)
        result["check_type"] = "url"
    else:
        result = {"ok": False, "check_type": "missing_doi_or_url", "url": None}

    required = ["title", "author", "year"]
    missing_fields = [field for field in required if not entry.fields.get(field)]
    if entry.entry_type.lower() == "article":
        for field in ["journal"]:
            if not entry.fields.get(field):
                missing_fields.append(field)
    if entry.entry_type.lower() == "inproceedings":
        for field in ["booktitle"]:
            if not entry.fields.get(field):
                missing_fields.append(field)

    return {
        "key": entry.key,
        "type": entry.entry_type,
        "title": entry.fields.get("title", ""),
        "year": entry.fields.get("year", ""),
        "has_doi": bool(doi),
        "has_url": bool(url),
        "missing_fields": missing_fields,
        "reachability": result,
    }


def read_csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def table_values() -> dict[str, set[str]]:
    values: dict[str, set[str]] = {}
    for table in TABLES.glob("table_*.csv"):
        vals: set[str] = set()
        for row in read_csv_rows(table):
            for value in row.values():
                if value is None:
                    continue
                vals.add(value)
                try:
                    vals.add(f"{float(value):.3f}")
                    vals.add(f"{float(value):.4f}")
                except ValueError:
                    pass
        values[table.name] = vals
    return values


def numeric_claim_checks(manuscript: str) -> list[dict[str, object]]:
    expected = {
        "dataset_2024_rows": ("255,866", "table_01_dataset_summary.csv"),
        "dataset_2025_rows": ("255,826", "table_01_dataset_summary.csv"),
        "location_count": ("30", "table_01_dataset_summary.csv"),
        "baseline_1h_mae": ("1.121", "table_02_chronological_baselines.csv"),
        "baseline_6h_mae": ("2.577", "table_02_chronological_baselines.csv"),
        "baseline_24h_mae": ("3.392", "table_02_chronological_baselines.csv"),
        "baseline_48h_mae": ("3.795", "table_02_chronological_baselines.csv"),
        "fewshot_6h_skill": ("0.110", "table_03_transfer_fewshot_summary.csv"),
        "fewshot_24h_skill": ("0.107", "table_03_transfer_fewshot_summary.csv"),
        "fewshot_48h_skill": ("0.160", "table_03_transfer_fewshot_summary.csv"),
        "event_1h_12_auprc": ("0.888", "table_04_event_screening.csv"),
        "event_6h_12_auprc": ("0.646", "table_04_event_screening.csv"),
        "event_24h_35_auprc": ("0.159", "table_04_event_screening.csv"),
        "event_48h_35_auprc": ("0.075", "table_04_event_screening.csv"),
        "interval_1h_coverage": ("0.893", "table_05_conformal_intervals.csv"),
        "interval_48h_width": ("14.643", "table_05_conformal_intervals.csv"),
        "feature_1h_pm25_history": ("0.966", "table_06_feature_group_importance.csv"),
        "feature_48h_pm25_history": ("0.447", "table_06_feature_group_importance.csv"),
        "transfer_6h_improved_metros": ("30", "table_07_transfer_success_summary.csv"),
        "transfer_24h_improved_metros": ("27", "table_07_transfer_success_summary.csv"),
        "transfer_48h_improved_metros": ("26", "table_07_transfer_success_summary.csv"),
        "paired_6h_positive_vs_source": ("24", "table_08_transfer_statistical_support.csv"),
        "paired_6h_mean_delta_vs_source": ("0.107", "table_08_transfer_statistical_support.csv"),
        "paired_6h_ci_low_vs_source": ("0.058", "table_08_transfer_statistical_support.csv"),
        "paired_6h_ci_high_vs_source": ("0.165", "table_08_transfer_statistical_support.csv"),
        "paired_6h_sign_p_vs_source": ("0.0007", "table_08_transfer_statistical_support.csv"),
        "paired_24h_positive_vs_source": ("19", "table_08_transfer_statistical_support.csv"),
        "paired_24h_mean_delta_vs_source": ("0.049", "table_08_transfer_statistical_support.csv"),
        "paired_24h_ci_low_vs_source": ("0.001", "table_08_transfer_statistical_support.csv"),
        "paired_24h_ci_high_vs_source": ("0.101", "table_08_transfer_statistical_support.csv"),
        "paired_24h_sign_p_vs_source": ("0.100", "table_08_transfer_statistical_support.csv"),
        "paired_48h_positive_vs_source": ("18", "table_08_transfer_statistical_support.csv"),
        "paired_48h_mean_delta_vs_source": ("0.135", "table_08_transfer_statistical_support.csv"),
        "paired_48h_ci_low_vs_source": ("0.017", "table_08_transfer_statistical_support.csv"),
        "paired_48h_ci_high_vs_source": ("0.291", "table_08_transfer_statistical_support.csv"),
        "paired_48h_sign_p_vs_source": ("0.181", "table_08_transfer_statistical_support.csv"),
        "paired_6h_positive_vs_persistence": ("24", "table_08_transfer_statistical_support.csv"),
        "paired_24h_positive_vs_persistence": ("26", "table_08_transfer_statistical_support.csv"),
        "paired_48h_positive_vs_persistence": ("28", "table_08_transfer_statistical_support.csv"),
        "paired_6h_mean_delta_vs_persistence": ("0.332", "table_08_transfer_statistical_support.csv"),
        "paired_24h_mean_delta_vs_persistence": ("0.424", "table_08_transfer_statistical_support.csv"),
        "paired_48h_mean_delta_vs_persistence": ("0.741", "table_08_transfer_statistical_support.csv"),
    }
    vals = table_values()
    checks = []
    for claim, (text_value, table) in expected.items():
        normalized = text_value.replace(",", "")
        in_manuscript = text_value in manuscript or normalized in manuscript
        in_table = text_value in vals.get(table, set()) or normalized in vals.get(table, set())
        checks.append(
            {
                "claim": claim,
                "expected_text": text_value,
                "source_table": table,
                "present_in_manuscript": in_manuscript,
                "present_in_source_table": in_table,
                "pass": in_manuscript and in_table,
            }
        )
    return checks


def existing_paths(paths: Iterable[Path]) -> list[dict[str, object]]:
    results = []
    for path in paths:
        results.append({"path": str(path.relative_to(ROOT)), "exists": path.exists(), "bytes": path.stat().st_size if path.exists() else 0})
    return results


def build_report(
    audit: dict[str, object],
    manuscript_path: Path,
    context_report: Path,
    stage_label: str,
    next_stage_label: str,
) -> str:
    reference_checks = audit["reference_checks"]
    failed_refs = [r for r in reference_checks if not r["reachability"].get("ok") or r["missing_fields"]]
    orphan_refs = audit["orphan_references"]
    dangling = audit["dangling_citations"]
    numeric_failures = [c for c in audit["numeric_claim_checks"] if not c["pass"]]
    missing_figures = [f for f in audit["figure_checks"] if not f["exists"]]
    missing_tables = [t for t in audit["table_checks"] if not t["exists"]]

    verdict = "PASS_WITH_NOTES"
    if dangling or numeric_failures or missing_figures or missing_tables or failed_refs:
        verdict = "FAIL_PRECHECK"
    elif orphan_refs:
        verdict = "PASS_WITH_ORPHAN_REFERENCE_NOTES"

    lines = [
        f"# {stage_label} Integrity Precheck Report",
        "",
        f"Academic-pipeline status: {stage_label} integrity preparation.",
        "",
        f"Verdict: {verdict}",
        "",
        "## Summary",
        "",
        f"- Manuscript: `{manuscript_path.relative_to(ROOT)}`.",
        f"- Bibliography entries: {audit['bibliography_entry_count']}.",
        f"- In-text citation keys: {len(audit['cited_key_count'])}.",
        f"- Dangling citations: {len(dangling)}.",
        f"- Orphan references: {len(orphan_refs)}.",
        f"- Failed reference reachability or metadata checks: {len(failed_refs)}.",
        f"- Numeric claim check failures: {len(numeric_failures)}.",
        f"- Missing table files: {len(missing_tables)}.",
        f"- Missing figure files: {len(missing_figures)}.",
        "",
        "## Dangling Citations",
        "",
        "- None." if not dangling else "\n".join(f"- `{key}`" for key in dangling),
        "",
        "## Orphan References",
        "",
        "- None." if not orphan_refs else "\n".join(f"- `{key}`" for key in orphan_refs),
        "",
        "## Reference Reachability",
        "",
    ]
    for item in reference_checks:
        status = "PASS" if item["reachability"].get("ok") and not item["missing_fields"] else "CHECK"
        lines.append(
            f"- {status}: `{item['key']}` via {item['reachability'].get('check_type')} "
            f"status={item['reachability'].get('status_code')} missing_fields={item['missing_fields']}"
        )

    lines.extend(["", "## Numeric Claim Checks", ""])
    for item in audit["numeric_claim_checks"]:
        status = "PASS" if item["pass"] else "FAIL"
        lines.append(f"- {status}: {item['claim']} = {item['expected_text']} from `{item['source_table']}`")

    lines.extend(
        [
            "",
            "## Figure and Table Checks",
            "",
            f"- Tables checked: {len(audit['table_checks'])}.",
            f"- Figures checked: {len(audit['figure_checks'])}.",
            "",
            f"## Required Corrections Before {next_stage_label}",
            "",
        ]
    )
    if verdict == "FAIL_PRECHECK":
        lines.append("- Resolve failed reference, citation, numeric, table, or figure checks listed above.")
    else:
        if orphan_refs:
            lines.append("- Cite or remove orphan references before final formatting.")
        if not context_report.exists():
            lines.append("- Run formal citation-context verification for the current manuscript version.")
        lines.append("- Convert citation style to the final Machine Learning with Applications template.")

    lines.extend(
        [
            "",
            "---",
            "Premises:",
            "The manuscript draft, bibliography, manuscript tables, and manuscript figures are available in the project workspace.",
            "Execution Path:",
            "The precheck parsed citations and bibliography entries, checked DOI/URL reachability, checked table and figure files, and verified selected numeric claims against source tables.",
            "Formal Conclusion:",
            f"The {stage_label} precheck verdict is {verdict}.",
        ]
    )
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manuscript", default=str(DEFAULT_MANUSCRIPT))
    parser.add_argument("--json-out", default=str(DEFAULT_JSON_OUT))
    parser.add_argument("--report-out", default=str(DEFAULT_REPORT))
    parser.add_argument("--context-report", default=str(DEFAULT_CONTEXT_REPORT))
    parser.add_argument("--stage-label", default="Stage 2.5")
    parser.add_argument("--next-stage-label", default="Stage 3 Review")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    manuscript_path = Path(args.manuscript)
    if not manuscript_path.is_absolute():
        manuscript_path = ROOT / manuscript_path
    json_out = Path(args.json_out)
    if not json_out.is_absolute():
        json_out = ROOT / json_out
    report_out = Path(args.report_out)
    if not report_out.is_absolute():
        report_out = ROOT / report_out
    context_report = Path(args.context_report)
    if not context_report.is_absolute():
        context_report = ROOT / context_report

    manuscript = manuscript_path.read_text(encoding="utf-8")
    entries = parse_bib(BIB.read_text(encoding="utf-8"))
    bib_by_key = {entry.key: entry for entry in entries}
    cited = citation_keys(manuscript)

    table_paths = [
        TABLES / f"table_0{i}_{name}.csv"
        for i, name in [
            (1, "dataset_summary"),
            (2, "chronological_baselines"),
            (3, "transfer_fewshot_summary"),
            (4, "event_screening"),
            (5, "conformal_intervals"),
            (6, "feature_group_importance"),
            (7, "transfer_success_summary"),
            (8, "transfer_statistical_support"),
        ]
    ]
    figure_paths = [
        FIGURES / "figure_01_chronological_baseline_mae.png",
        FIGURES / "figure_02_transfer_fewshot_performance.png",
        FIGURES / "figure_03_event_screening_auprc.png",
        FIGURES / "figure_04_conformal_intervals.png",
        FIGURES / "figure_05_feature_group_importance.png",
    ]

    audit = {
        "manuscript": str(manuscript_path.relative_to(ROOT)),
        "bibliography_entry_count": len(entries),
        "cited_key_count": sorted(cited),
        "dangling_citations": sorted(cited - set(bib_by_key)),
        "orphan_references": sorted(set(bib_by_key) - cited),
        "reference_checks": [check_reference(entry) for entry in entries],
        "numeric_claim_checks": numeric_claim_checks(manuscript),
        "table_checks": existing_paths(table_paths),
        "figure_checks": existing_paths(figure_paths),
    }

    json_out.parent.mkdir(parents=True, exist_ok=True)
    report_out.parent.mkdir(parents=True, exist_ok=True)
    json_out.write_text(json.dumps(audit, indent=2), encoding="utf-8")
    report_out.write_text(
        build_report(
            audit,
            manuscript_path=manuscript_path,
            context_report=context_report,
            stage_label=args.stage_label,
            next_stage_label=args.next_stage_label,
        ),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
