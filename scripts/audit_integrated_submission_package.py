"""Audit the integrated submission package with inline tables and DOCX figures."""

from __future__ import annotations

import json
import re
import zipfile
from pathlib import Path

from docx import Document


ROOT = Path(__file__).resolve().parents[1]
SUBMISSION = ROOT / "submission"
MANUSCRIPT_MD = SUBMISSION / "MLWA_PM25_submission_manuscript.md"
MANUSCRIPT_DOCX = SUBMISSION / "MLWA_PM25_submission_manuscript.docx"
FORMATTED_MANUSCRIPT_DOCX = SUBMISSION / "MLWA_PM25_submission_manuscript_formatted.docx"
PACKAGE_ZIP = SUBMISSION / "MLWA_PM25_submission_package.zip"
REPORT = ROOT / "docs" / "32_integrated_submission_package_audit.md"
JSON_OUT = ROOT / "reports" / "integrity" / "integrated_submission_package_audit.json"


REQUIRED_FILES = [
    MANUSCRIPT_MD,
    MANUSCRIPT_DOCX,
    FORMATTED_MANUSCRIPT_DOCX,
    SUBMISSION / "MLWA_PM25_reproducibility_supplement.md",
    SUBMISSION / "MLWA_PM25_reproducibility_supplement.docx",
    SUBMISSION / "cover_letter_mlwa.md",
    SUBMISSION / "cover_letter_mlwa.docx",
    SUBMISSION / "highlights_mlwa.md",
    SUBMISSION / "highlights_mlwa.docx",
    SUBMISSION / "title_page_mlwa.md",
    SUBMISSION / "title_page_mlwa.docx",
    SUBMISSION / "author_biography_mlwa.md",
    SUBMISSION / "author_biography_mlwa.docx",
    SUBMISSION / "submission_declarations_mlwa.md",
    SUBMISSION / "submission_declarations_mlwa.docx",
    SUBMISSION / "graphical_abstract_mlwa.png",
    SUBMISSION / "graphical_abstract_mlwa.tiff",
    SUBMISSION / "graphical_abstract_mlwa.pdf",
    SUBMISSION / "submission_checklist.md",
    SUBMISSION / "README_submission_package.md",
    SUBMISSION / "stage4_5_final_integrity_report.md",
    SUBMISSION / "integrated_submission_package_audit.md",
    SUBMISSION / "submission_package_manifest.json",
    PACKAGE_ZIP,
]


RAW_PIPELINE_PATTERNS = [
    "source_plus_target_",
    "source_plus_best_fewshot_",
    "source_only_hist_gradient_boosting",
    "hist_gradient_boosting",
    "random_forest",
]


def docx_media_count(path: Path) -> int:
    with zipfile.ZipFile(path) as zf:
        return sum(1 for name in zf.namelist() if name.startswith("word/media/"))


def docx_table_count(path: Path) -> int:
    return len(Document(path).tables)


def zip_entries(path: Path) -> list[str]:
    with zipfile.ZipFile(path) as zf:
        return sorted(zf.namelist())


def build_audit() -> dict[str, object]:
    text = MANUSCRIPT_MD.read_text(encoding="utf-8")
    upload_texts = "\n".join(
        path.read_text(encoding="utf-8")
        for path in [
            MANUSCRIPT_MD,
            SUBMISSION / "MLWA_PM25_reproducibility_supplement.md",
            SUBMISSION / "cover_letter_mlwa.md",
            SUBMISSION / "highlights_mlwa.md",
            SUBMISSION / "title_page_mlwa.md",
            SUBMISSION / "author_biography_mlwa.md",
            SUBMISSION / "submission_declarations_mlwa.md",
        ]
    )
    entries = zip_entries(PACKAGE_ZIP)
    required_zip_entries = [
        "MLWA_PM25_submission_manuscript.docx",
        "MLWA_PM25_submission_manuscript_formatted.docx",
        "MLWA_PM25_submission_manuscript.md",
        "MLWA_PM25_reproducibility_supplement.docx",
        "MLWA_PM25_reproducibility_supplement.md",
        "cover_letter_mlwa.docx",
        "cover_letter_mlwa.md",
        "highlights_mlwa.docx",
        "highlights_mlwa.md",
        "title_page_mlwa.docx",
        "title_page_mlwa.md",
        "author_biography_mlwa.docx",
        "author_biography_mlwa.md",
        "submission_declarations_mlwa.docx",
        "submission_declarations_mlwa.md",
        "graphical_abstract_mlwa.png",
        "graphical_abstract_mlwa.tiff",
        "graphical_abstract_mlwa.pdf",
        "submission_checklist.md",
        "README_submission_package.md",
        "integrated_submission_package_audit.md",
        "submission_package_manifest.json",
        "figures/figure_01_chronological_baseline_mae.png",
        "figures/figure_02_transfer_fewshot_performance.png",
        "figures/figure_03_event_screening_auprc.png",
        "figures/figure_04_conformal_intervals.png",
        "figures/figure_05_feature_group_importance.png",
        "figures/figure_06_metro_roster_map.png",
        "tables/table_01_dataset_summary.csv",
        "tables/table_02_chronological_baselines.csv",
        "tables/table_03_transfer_fewshot_summary.csv",
        "tables/table_04_event_screening.csv",
        "tables/table_05_conformal_intervals.csv",
        "tables/table_06_feature_group_importance.csv",
        "tables/table_07_transfer_success_summary.csv",
        "tables/table_08_transfer_statistical_support.csv",
        "tables/table_09_reviewer_model_controls.csv",
        "tables/table_10_high_event_weighting_control.csv",
        "tables/table_11_local_only_transfer_control.csv",
        "tables/table_12_metro_roster_regions.csv",
        "tables/table_s01_population_rank_boundary_audit.csv",
        "tables/table_s02_selected_roster_population_rank_context.csv",
    ]
    return {
        "required_files": [
            {"path": str(path.relative_to(ROOT)), "exists": path.exists(), "bytes": path.stat().st_size if path.exists() else 0}
            for path in REQUIRED_FILES
        ],
        "inline_table_count": len(re.findall(r"^\*\*Table \d+\.", text, re.M)),
        "inline_figure_count": len(re.findall(r"^!\[Figure \d+\.", text, re.M)),
        "docx_media_count": docx_media_count(MANUSCRIPT_DOCX),
        "docx_table_count": docx_table_count(MANUSCRIPT_DOCX),
        "raw_pipeline_label_count": sum(text.count(pattern) for pattern in RAW_PIPELINE_PATTERNS),
        "upload_internal_marker_count": len(
            re.findall(r"Academic-pipeline status|Premises:|Execution Path:|Formal Conclusion:|Draft Control", upload_texts)
        ),
        "api_key_exposure_count": len(
            re.findall(r"X-API-Key:\s*[A-Za-z0-9]{20,}|(?<![A-Fa-f0-9])[A-Fa-f0-9]{64}(?![A-Fa-f0-9])", upload_texts)
        ),
        "required_zip_entries_missing": [entry for entry in required_zip_entries if entry not in entries],
        "package_zip_exists": PACKAGE_ZIP.exists(),
    }


def build_report(audit: dict[str, object]) -> str:
    missing_files = [item for item in audit["required_files"] if not item["exists"]]
    blockers = []
    if missing_files:
        blockers.append("missing_required_files")
    if audit["inline_table_count"] != 12:
        blockers.append("inline_table_count")
    if audit["inline_figure_count"] != 6:
        blockers.append("inline_figure_count")
    if audit["docx_media_count"] != 6:
        blockers.append("docx_media_count")
    if audit["docx_table_count"] != 12:
        blockers.append("docx_table_count")
    if audit["raw_pipeline_label_count"]:
        blockers.append("raw_pipeline_labels")
    if audit["upload_internal_marker_count"]:
        blockers.append("upload_internal_markers")
    if audit["api_key_exposure_count"]:
        blockers.append("api_key_exposure")
    if audit["required_zip_entries_missing"]:
        blockers.append("missing_zip_entries")
    verdict = "PASS" if not blockers else "FAIL"

    lines = [
        "# Integrated Submission Package Audit",
        "",
        "Academic-pipeline status: Stage 5 FINALIZE complete.",
        "",
        f"Verdict: {verdict}",
        "",
        "## Summary",
        "",
        f"- Inline manuscript tables: {audit['inline_table_count']}.",
        f"- Inline manuscript figures: {audit['inline_figure_count']}.",
        f"- Embedded DOCX media files: {audit['docx_media_count']}.",
        f"- DOCX table count: {audit['docx_table_count']}.",
        f"- Raw pipeline label count: {audit['raw_pipeline_label_count']}.",
        f"- Upload-facing internal marker count: {audit['upload_internal_marker_count']}.",
        f"- API key exposure count: {audit['api_key_exposure_count']}.",
        f"- Missing zip entries: {len(audit['required_zip_entries_missing'])}.",
        f"- Package zip exists: {audit['package_zip_exists']}.",
        "",
        "## Required Corrections",
        "",
    ]
    if blockers:
        for blocker in blockers:
            lines.append(f"- Resolve `{blocker}`.")
    else:
        lines.append("- None for the integrated submission package.")
    lines.extend(
        [
            "",
            "---",
            "Premises:",
            "The integrated submission manuscript, DOCX file, figures, tables, supplement, cover letter, checklist, and package zip are present in the submission folder.",
            "Execution Path:",
            "The audit checked required files, inline table count, inline figure count, DOCX embedded media count, DOCX table count, raw pipeline labels, upload-facing internal markers, credential exposure, and required zip entries.",
            "Formal Conclusion:",
            f"The integrated submission package audit verdict is {verdict}.",
        ]
    )
    return "\n".join(lines) + "\n"


def main() -> None:
    audit = build_audit()
    JSON_OUT.parent.mkdir(parents=True, exist_ok=True)
    JSON_OUT.write_text(json.dumps(audit, indent=2), encoding="utf-8")
    REPORT.write_text(build_report(audit), encoding="utf-8")
    print(f"Wrote integrated submission audit to {REPORT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
