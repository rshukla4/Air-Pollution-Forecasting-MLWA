"""Build a polished journal-style DOCX manuscript from the integrated Markdown."""

from __future__ import annotations

import csv
import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
SUBMISSION = ROOT / "submission"
SOURCE = SUBMISSION / "MLWA_PM25_submission_manuscript.md"
OUT = SUBMISSION / "MLWA_PM25_submission_manuscript_formatted.docx"
PROMOTED = SUBMISSION / "MLWA_PM25_submission_manuscript.docx"
FIGURES = SUBMISSION / "figures"
TABLES = SUBMISSION / "tables"


TITLE = "A Reproducible US Monitor-Locality Benchmark for Transferable PM2.5 Forecasting with OpenAQ and NASA POWER"


TABLE_SPECS = {
    1: {
        "file": "table_01_dataset_summary.csv",
        "caption": "Dataset summary and coverage after PM2.5/weather merge.",
        "columns": [
            ("year", "Year"),
            ("locations", "Monitors"),
            ("metro_count", "Buckets"),
            ("rows", "Rows"),
            ("coverage_median_pct", "Median coverage (%)"),
            ("missing_weather_rows", "Missing weather rows"),
        ],
    },
    2: {
        "file": "table_02_chronological_baselines.csv",
        "caption": "Best chronological baseline performance by horizon.",
        "columns": [
            ("horizon_hours", "Horizon"),
            ("best_model", "Best model"),
            ("test_rows", "Test rows"),
            ("best_mae", "MAE"),
            ("best_rmse", "RMSE"),
            ("best_r2", "R2"),
            ("best_mae_skill_vs_persistence", "Skill vs persistence"),
        ],
    },
    3: {
        "file": "table_03_transfer_fewshot_summary.csv",
        "caption": "Leave-location-out transfer and few-shot adaptation summary.",
        "columns": [
            ("horizon_hours", "Horizon"),
            ("persistence_mae", "Persistence MAE"),
            ("source_only_mae", "Source-only MAE"),
            ("best_model", "Best model"),
            ("best_mae", "Best MAE"),
            ("best_mae_skill_vs_persistence", "Skill"),
            ("adaptation_improved_source_metros", "Improved locations"),
        ],
    },
    7: {
        "file": "table_07_transfer_success_summary.csv",
        "caption": "Per-location transfer-success summary.",
        "columns": [
            ("horizon_hours", "Horizon"),
            ("median_best_skill_vs_persistence", "Median skill"),
            ("mean_best_skill_vs_persistence", "Mean skill"),
            ("adaptation_improved_source_metros", "Improved locations"),
            ("median_adaptation_delta_mae_vs_source", "Median delta MAE"),
            ("most_common_best_model", "Most common best model"),
        ],
    },
    8: {
        "file": "table_08_transfer_statistical_support.csv",
        "caption": "Paired location-level statistical support.",
        "columns": [
            ("horizon_hours", "Horizon"),
            ("comparison", "Comparison"),
            ("positive_delta_metros", "Positive locations"),
            ("mean_delta_mae", "Mean delta MAE"),
            ("bootstrap_mean_delta_mae_ci_low", "CI low"),
            ("bootstrap_mean_delta_mae_ci_high", "CI high"),
            ("one_sided_sign_test_p", "Sign-test p"),
        ],
    },
    4: {
        "file": "table_04_event_screening.csv",
        "caption": "Event-screening metrics for moderate and high PM2.5 thresholds.",
        "columns": [
            ("horizon_hours", "Horizon"),
            ("threshold_pm25_ug_m3", "Threshold"),
            ("best_model_by_auprc", "Best model"),
            ("positives", "Positives"),
            ("prevalence", "Prevalence"),
            ("auroc", "AUROC"),
            ("auprc", "AUPRC"),
            ("recall_at_fpr_10", "Recall at 10% FPR"),
        ],
    },
    5: {
        "file": "table_05_conformal_intervals.csv",
        "caption": "Selected split-conformal interval coverage and width.",
        "columns": [
            ("horizon_hours", "Horizon"),
            ("selected_model", "Selected model"),
            ("coverage", "Coverage"),
            ("mean_interval_width", "Mean width"),
            ("median_qhat", "Median q-hat"),
        ],
    },
    6: {
        "file": "table_06_feature_group_importance.csv",
        "caption": "Grouped feature importance by forecast horizon.",
        "columns": [
            ("horizon_hours", "Horizon"),
            ("pm25_history", "PM2.5 history"),
            ("weather", "Weather"),
            ("calendar", "Calendar"),
            ("station_context", "Station context"),
        ],
    },
    9: {
        "file": "table_09_reviewer_model_controls.csv",
        "caption": "Reviewer-requested spatial transfer control.",
        "columns": [
            ("horizon_hours", "Horizon"),
            ("model", "Model"),
            ("folds", "Folds"),
            ("mae", "MAE"),
            ("rmse", "RMSE"),
            ("mae_skill_vs_persistence", "Skill"),
        ],
    },
    10: {
        "file": "table_10_high_event_weighting_control.csv",
        "caption": "High-event weighting control at 35 ug/m3.",
        "columns": [
            ("horizon_hours", "Horizon"),
            ("model", "Model"),
            ("positives", "Positives"),
            ("auprc", "AUPRC"),
            ("precision_at_pm25_threshold", "Precision"),
            ("recall_at_pm25_threshold", "Recall"),
            ("f1_at_pm25_threshold", "F1"),
        ],
    },
    11: {
        "file": "table_11_local_only_transfer_control.csv",
        "caption": "Local-only target-window control against source-plus-target adaptation.",
        "columns": [
            ("horizon_hours", "Horizon"),
            ("target_window", "Target window"),
            ("source_only_mae", "Source-only MAE"),
            ("local_only_mae", "Local-only MAE"),
            ("adapted_mae", "Adapted MAE"),
            ("adapted_improved_local_metros", "Adapted > local locations"),
            ("adapted_vs_local_sign_test_p", "Sign-test p"),
        ],
    },
    12: {
        "file": "table_12_metro_roster_regions.csv",
        "caption": "US benchmark monitor roster, Census region, and population context.",
        "columns": [
            ("location_id", "ID"),
            ("study_metro_key", "Study bucket"),
            ("monitor_name", "Monitor"),
            ("state", "State"),
            ("census_region", "Region"),
            ("population_basis", "Population basis"),
            ("population_context_count", "Population"),
        ],
    },
}


FIGURES_BY_NUMBER = {
    1: ("figure_01_chronological_baseline_mae.png", "Chronological benchmark MAE for persistence and the best learned baseline at each horizon."),
    2: ("figure_02_transfer_fewshot_performance.png", "Leave-location-out transfer performance comparing persistence, source-only HGB, and best few-shot adaptation."),
    3: ("figure_03_event_screening_auprc.png", "Best AUPRC by horizon for moderate and high PM2.5 event thresholds."),
    4: ("figure_04_conformal_intervals.png", "Selected split-conformal coverage and mean interval width by forecast horizon."),
    5: ("figure_05_feature_group_importance.png", "Grouped feature importance by horizon for PM2.5 history, weather, calendar, and station context."),
    6: ("figure_06_metro_roster_map.png", "US benchmark monitor roster by Census region and population context."),
}


MODEL_LABELS = {
    "random_forest": "Random forest",
    "hist_gradient_boosting": "Histogram gradient boosting",
    "persistence": "Persistence",
    "source_only_hist_gradient_boosting": "Source-only HGB",
    "source_plus_target_2025_1w_hist_gradient_boosting": "Source + target 1 week HGB",
    "source_plus_target_2025_1m_hist_gradient_boosting": "Source + target 1 month HGB",
    "source_plus_target_2025_3m_hist_gradient_boosting": "Source + target 3 months HGB",
    "source_plus_target_2025_6m_hist_gradient_boosting": "Source + target 6 months HGB",
    "source_plus_best_fewshot_hist_gradient_boosting": "Best few-shot HGB",
    "source_only_hgb_full_spatial": "Source-only HGB with station context",
    "source_only_hgb_no_absolute_spatial": "Source-only HGB without absolute spatial features",
    "source_plus_target_unweighted_hgb": "Source + target HGB",
    "source_plus_target_event_weighted_hgb": "Event-weighted source + target HGB",
    "selected_fewshot_vs_persistence": "Selected few-shot vs persistence",
    "selected_fewshot_vs_source_only": "Selected few-shot vs source-only",
    "narrowest_width_with_coverage_at_least_0.89": "Narrowest width with coverage at least 0.89",
}


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_text(cell, text: str, bold: bool = False, size: int = 8) -> None:
    cell.text = ""
    paragraph = cell.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run(text)
    run.bold = bold
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def format_value(value: str) -> str:
    value = (value or "").strip()
    if value in MODEL_LABELS:
        return MODEL_LABELS[value]
    try:
        number = float(value)
    except ValueError:
        return value
    if value.isdigit():
        return f"{int(value):,}" if len(value) >= 5 else value
    if abs(number) < 0.00005 and number != 0:
        return "<0.0001"
    if number.is_integer():
        return str(int(number))
    return f"{number:.3f}".rstrip("0").rstrip(".")


def read_table(number: int) -> list[dict[str, str]]:
    path = TABLES / TABLE_SPECS[number]["file"]
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def configure_document(doc: Document) -> None:
    section = doc.sections[0]
    section.top_margin = Inches(0.85)
    section.bottom_margin = Inches(0.85)
    section.left_margin = Inches(0.8)
    section.right_margin = Inches(0.8)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(11)
    normal.paragraph_format.line_spacing = 1.15
    normal.paragraph_format.space_after = Pt(6)

    for style_name, size, color in [
        ("Heading 1", 14, "1F4E79"),
        ("Heading 2", 12, "1F4E79"),
        ("Heading 3", 11, "1F4E79"),
    ]:
        style = styles[style_name]
        style.font.name = "Times New Roman"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(color)
        style.paragraph_format.space_before = Pt(10)
        style.paragraph_format.space_after = Pt(4)


def add_paragraph(doc: Document, text: str, style: str | None = None, align=None, bold=False, italic=False, size=None):
    paragraph = doc.add_paragraph(style=style)
    if align is not None:
        paragraph.alignment = align
    run = paragraph.add_run(text)
    run.font.name = "Times New Roman"
    if size:
        run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    return paragraph


def add_reference_paragraph(doc: Document, text: str) -> None:
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.left_indent = Inches(0.35)
    paragraph.paragraph_format.first_line_indent = Inches(-0.35)
    paragraph.paragraph_format.space_after = Pt(7)
    paragraph.paragraph_format.line_spacing = 1.05
    run = paragraph.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(10)


def add_caption(doc: Document, text: str) -> None:
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(3)
    paragraph.paragraph_format.space_after = Pt(8)
    run = paragraph.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(9)
    run.italic = True


def add_publication_table(doc: Document, number: int) -> None:
    spec = TABLE_SPECS[number]
    rows = read_table(number)
    columns = spec["columns"]
    add_caption(doc, f"Table {number}. {spec['caption']}")
    table = doc.add_table(rows=1, cols=len(columns))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    table.autofit = True

    header = table.rows[0].cells
    for idx, (_, heading) in enumerate(columns):
        set_cell_text(header[idx], heading, bold=True, size=7)
        set_cell_shading(header[idx], "D9EAF7")

    for row in rows:
        cells = table.add_row().cells
        for idx, (key, _) in enumerate(columns):
            set_cell_text(cells[idx], format_value(row.get(key, "")), size=7)
    doc.add_paragraph()


def add_figure(doc: Document, number: int) -> None:
    filename, caption = FIGURES_BY_NUMBER[number]
    path = FIGURES / filename
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    run.add_picture(str(path), width=Inches(5.9))
    add_caption(doc, f"Figure {number}. {caption}")


def strip_inline_artifacts(lines: list[str]) -> list[str]:
    cleaned = []
    in_table = False
    for line in lines:
        if line.startswith("| "):
            in_table = True
            continue
        if in_table and not line.startswith("| "):
            in_table = False
        if line.startswith("**Table "):
            continue
        if line.startswith("![Figure "):
            continue
        cleaned.append(line)
    return cleaned


def parse_markdown() -> list[tuple[str, str]]:
    source_text = SOURCE.read_text(encoding="utf-8").replace(
        "The current manuscript draft references those artifacts directly so numeric claims can be audited.",
        "The manuscript references those artifacts directly so numeric claims can be audited.",
    )
    lines = strip_inline_artifacts(source_text.splitlines())
    items: list[tuple[str, str]] = []
    buffer: list[str] = []
    current_heading = ""

    def flush() -> None:
        if buffer:
            text = " ".join(line.strip() for line in buffer if line.strip()).strip()
            if text:
                items.append(("p", text))
            buffer.clear()

    for line in lines:
        stripped = line.strip()
        if not stripped:
            flush()
            continue
        if stripped.startswith("# "):
            flush()
            items.append(("title", stripped[2:].strip()))
        elif stripped.startswith("## "):
            flush()
            current_heading = stripped[3:].strip()
            items.append(("h1", current_heading))
        elif stripped.startswith("### "):
            flush()
            current_heading = stripped[4:].strip()
            items.append(("h2", current_heading))
        elif current_heading == "References":
            flush()
            items.append(("p", stripped))
        else:
            buffer.append(stripped)
    flush()
    return items


def insert_result_artifacts(doc: Document, heading: str) -> None:
    if heading == "5.1 Dataset Validity":
        add_publication_table(doc, 1)
        add_publication_table(doc, 12)
        add_figure(doc, 6)
    elif heading == "5.2 Chronological Baseline Performance":
        add_publication_table(doc, 2)
        add_figure(doc, 1)
    elif heading == "5.3 Leave-Metro-Out Transfer and Few-Shot Adaptation":
        add_publication_table(doc, 3)
        add_publication_table(doc, 7)
        add_figure(doc, 2)
    elif heading == "5.4 Paired Statistical Support for Transfer Gains":
        add_publication_table(doc, 8)
    elif heading == "5.5 Event Screening":
        add_publication_table(doc, 4)
        add_figure(doc, 3)
    elif heading == "5.6 Conformal Interval Performance":
        add_publication_table(doc, 5)
        add_figure(doc, 4)
    elif heading == "5.7 Feature-Group Explainability":
        add_publication_table(doc, 6)
        add_figure(doc, 5)
    elif heading == "5.8 Reviewer-Requested Control Experiments":
        add_publication_table(doc, 9)
        add_publication_table(doc, 10)
        add_publication_table(doc, 11)


def build_docx(promote: bool = False) -> None:
    doc = Document()
    configure_document(doc)
    items = parse_markdown()
    current_heading = ""
    paragraph_count_since_heading = 0

    for kind, text in items:
        if kind == "title":
            add_paragraph(doc, text, align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=16)
            add_paragraph(doc, "Rajat Shukla", align=WD_ALIGN_PARAGRAPH.CENTER, size=10.5)
            add_paragraph(
                doc,
                "School of Business and Leadership, Nazareth University, 4245 East Avenue, Rochester, NY 14618, USA",
                align=WD_ALIGN_PARAGRAPH.CENTER,
                size=9.5,
            )
        elif kind == "h1":
            if text == "References":
                doc.add_page_break()
            doc.add_heading(text, level=1)
            current_heading = text
            paragraph_count_since_heading = 0
        elif kind == "h2":
            doc.add_heading(text, level=2)
            current_heading = text
            paragraph_count_since_heading = 0
        else:
            if text.startswith("Keywords:"):
                add_paragraph(doc, text, bold=True)
            elif current_heading == "Abstract":
                add_paragraph(doc, text)
            elif current_heading == "References":
                add_reference_paragraph(doc, text)
            else:
                add_paragraph(doc, text)
            paragraph_count_since_heading += 1
            if current_heading.startswith("5.") and paragraph_count_since_heading == 1:
                insert_result_artifacts(doc, current_heading)

    doc.save(OUT)
    if promote:
        doc.save(PROMOTED)
    print(f"Wrote {OUT.relative_to(ROOT)}")
    if promote:
        print(f"Wrote {PROMOTED.relative_to(ROOT)}")


if __name__ == "__main__":
    build_docx(promote=True)
