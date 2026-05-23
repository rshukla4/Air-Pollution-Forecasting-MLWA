"""Final integrity audit for the journal-facing submission candidate."""

from __future__ import annotations

import json
import re
from pathlib import Path

from audit_manuscript_integrity import (
    BIB,
    FIGURES,
    ROOT,
    TABLES,
    check_reference,
    existing_paths,
    numeric_claim_checks,
    parse_bib,
)


MANUSCRIPT = ROOT / "submission" / "MLWA_PM25_submission_manuscript.md"
REPORT = ROOT / "docs" / "30_stage4_5_final_integrity_report.md"
JSON_OUT = ROOT / "reports" / "integrity" / "stage4_5_submission_candidate_integrity.json"
SUPPLEMENT = ROOT / "docs" / "29_submission_reproducibility_supplement.md"


def count_reference_lines(text: str) -> int:
    match = re.search(r"\n## References\n(?P<body>.*)\Z", text, re.S)
    if not match:
        return 0
    return len([line for line in match.group("body").splitlines() if line.strip()])


def build_report(audit: dict[str, object]) -> str:
    failed_refs = [r for r in audit["reference_checks"] if not r["reachability"].get("ok") or r["missing_fields"]]
    numeric_failures = [c for c in audit["numeric_claim_checks"] if not c["pass"]]
    missing_tables = [t for t in audit["table_checks"] if not t["exists"]]
    missing_figures = [f for f in audit["figure_checks"] if not f["exists"]]
    blockers = []
    for key in [
        "raw_citation_key_count",
        "internal_control_marker_count",
        "api_key_exposure_count",
    ]:
        if audit[key]:
            blockers.append(key)
    if audit["reference_line_count"] != audit["bibliography_entry_count"]:
        blockers.append("reference_line_count_mismatch")
    if not audit["has_ai_disclosure"]:
        blockers.append("missing_ai_disclosure")
    if not audit["has_reproducibility_supplement"]:
        blockers.append("missing_reproducibility_supplement")
    if failed_refs or numeric_failures or missing_tables or missing_figures:
        blockers.append("mechanical_integrity_failure")

    verdict = "PASS" if not blockers else "FAIL"

    lines = [
        "# Stage 4.5 Final Integrity Report",
        "",
        "Academic-pipeline status: Stage 4.5 FINAL INTEGRITY complete.",
        "",
        f"Verdict: {verdict}",
        "",
        "## Summary",
        "",
        f"- Manuscript: `{MANUSCRIPT.relative_to(ROOT)}`.",
        f"- Reproducibility supplement: `{SUPPLEMENT.relative_to(ROOT)}`.",
        f"- Bibliography entries from source BibTeX: {audit['bibliography_entry_count']}.",
        f"- Submission reference lines: {audit['reference_line_count']}.",
        f"- Raw citation keys remaining: {audit['raw_citation_key_count']}.",
        f"- Internal control markers remaining: {audit['internal_control_marker_count']}.",
        f"- API key exposure count: {audit['api_key_exposure_count']}.",
        f"- AI disclosure present: {audit['has_ai_disclosure']}.",
        f"- Reproducibility supplement present: {audit['has_reproducibility_supplement']}.",
        f"- Failed reference checks: {len(failed_refs)}.",
        f"- Numeric claim failures: {len(numeric_failures)}.",
        f"- Missing table files: {len(missing_tables)}.",
        f"- Missing figure files: {len(missing_figures)}.",
        "",
        "## Numeric Claim Checks",
        "",
    ]
    for item in audit["numeric_claim_checks"]:
        status = "PASS" if item["pass"] else "FAIL"
        lines.append(f"- {status}: {item['claim']} = {item['expected_text']} from `{item['source_table']}`")

    lines.extend(
        [
            "",
            "## Required Corrections Before Finalize",
            "",
        ]
    )
    if blockers:
        for blocker in blockers:
            lines.append(f"- Resolve `{blocker}`.")
    else:
        lines.append("- None for the current Markdown submission candidate.")

    lines.extend(
        [
            "",
            "---",
            "Premises:",
            "The journal-facing manuscript candidate, source bibliography, manuscript tables, manuscript figures, and reproducibility supplement are available in the workspace.",
            "Execution Path:",
            "The audit checked citation-key removal, internal control removal, AI disclosure presence, supplement presence, reference count, DOI and URL reachability, numeric traceability, table files, figure files, and API-key exposure.",
            "Formal Conclusion:",
            f"The Stage 4.5 final integrity verdict is {verdict}.",
        ]
    )
    return "\n".join(lines) + "\n"


def main() -> None:
    text = MANUSCRIPT.read_text(encoding="utf-8")
    entries = parse_bib(BIB.read_text(encoding="utf-8"))
    table_paths = [
        TABLES / "table_01_dataset_summary.csv",
        TABLES / "table_02_chronological_baselines.csv",
        TABLES / "table_03_transfer_fewshot_summary.csv",
        TABLES / "table_04_event_screening.csv",
        TABLES / "table_05_conformal_intervals.csv",
        TABLES / "table_06_feature_group_importance.csv",
        TABLES / "table_07_transfer_success_summary.csv",
        TABLES / "table_08_transfer_statistical_support.csv",
        TABLES / "table_09_reviewer_model_controls.csv",
        TABLES / "table_10_high_event_weighting_control.csv",
        TABLES / "table_11_local_only_transfer_control.csv",
        TABLES / "table_12_metro_roster_regions.csv",
    ]
    figure_paths = [
        FIGURES / "figure_01_chronological_baseline_mae.png",
        FIGURES / "figure_02_transfer_fewshot_performance.png",
        FIGURES / "figure_03_event_screening_auprc.png",
        FIGURES / "figure_04_conformal_intervals.png",
        FIGURES / "figure_05_feature_group_importance.png",
        FIGURES / "figure_06_metro_roster_map.png",
    ]

    audit = {
        "manuscript": str(MANUSCRIPT.relative_to(ROOT)),
        "bibliography_entry_count": len(entries),
        "reference_line_count": count_reference_lines(text),
        "raw_citation_key_count": len(re.findall(r"@[A-Za-z0-9_]+", text)),
        "internal_control_marker_count": len(
            re.findall(r"Academic-pipeline status:|Draft Control Note|Premises:|Execution Path:|Formal Conclusion:", text)
        ),
        "api_key_exposure_count": len(
            re.findall(r"X-API-Key:\s*[A-Za-z0-9]{20,}|(?<![A-Fa-f0-9])[A-Fa-f0-9]{64}(?![A-Fa-f0-9])", text)
        ),
        "has_ai_disclosure": "Declaration of generative AI and AI-assisted technologies" in text,
        "has_reproducibility_supplement": SUPPLEMENT.exists(),
        "reference_checks": [check_reference(entry) for entry in entries],
        "numeric_claim_checks": numeric_claim_checks(text),
        "table_checks": existing_paths(table_paths),
        "figure_checks": existing_paths(figure_paths),
    }

    JSON_OUT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    JSON_OUT.write_text(json.dumps(audit, indent=2), encoding="utf-8")
    REPORT.write_text(build_report(audit), encoding="utf-8")
    print(f"Wrote final integrity report to {REPORT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
