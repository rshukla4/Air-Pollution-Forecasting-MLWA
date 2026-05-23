"""Build journal-system companion files for the MLWA submission package."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle


ROOT = Path(__file__).resolve().parents[1]
SUBMISSION = ROOT / "submission"


TITLE = "A Reproducible US Monitor-Locality Benchmark for Transferable PM2.5 Forecasting with OpenAQ and NASA POWER"


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.strip() + "\n", encoding="utf-8")


def build_highlights() -> None:
    highlights = """
# Highlights

- Built a reproducible US monitor-locality PM2.5 benchmark from OpenAQ and NASA POWER.
- Evaluated chronological and leave-location-out forecasting across 30 monitors.
- Few-shot adaptation improved medium-horizon held-out-location forecasts.
- Conformal intervals reached near-90% coverage across forecast horizons.
- Feature groups explain why transfer helps beyond the 1h horizon.
"""
    write_text(SUBMISSION / "highlights_mlwa.md", highlights)


def build_title_page() -> None:
    title_page = f"""
# Title Page

## Article Title

{TITLE}

## Authors

Rajat Shukla^a^

## Affiliations

^a^ School of Business and Leadership, Nazareth University, 4245 East Avenue, Rochester, NY 14618, USA

ORCID: 0009-0005-7450-8258

## Corresponding Author

Rajat Shukla

School of Business and Leadership

Nazareth University

4245 East Avenue

Rochester, NY 14618, USA

Email: rshukla4@naz.edu

Phone: +1 585-415-6563

## Article Type

Regular paper

## Keywords

PM2.5 forecasting; transfer learning; air quality; OpenAQ; NASA POWER; conformal prediction; explainable machine learning
"""
    write_text(SUBMISSION / "title_page_mlwa.md", title_page)


def build_declarations() -> None:
    declarations = """
# Submission Declarations

## Competing Interests

The author declares no competing interests.

## Funding

This research did not receive any specific grant from funding agencies in the public, commercial, or not-for-profit sectors.

## Data Availability Statement

The study uses public environmental measurements from OpenAQ and public meteorological covariates from NASA POWER. The submitted reproducibility package contains the scripts, result tables, figures, and documentation needed to reconstruct the benchmark workflow. A public repository URL or DOI should be added in the journal submission system when assigned. Until a repository DOI is assigned, processed benchmark artifacts and code are available from the corresponding author on reasonable request.

## Code Availability Statement

The code used for monitor selection, PM2.5/weather panel construction, forecasting benchmarks, event evaluation, conformal intervals, feature-group analysis, and manuscript table/figure generation is included in the submitted project package and will be made available in a public repository when a repository URL or DOI is assigned.

## Generative AI Disclosure

During the preparation of this work, the author used OpenAI Codex as a human-directed coding assistant for script implementation and debugging, and as a support tool for literature organization and wording refinement. The author directed the research design, data analysis decisions, interpretation, manuscript claims, and final revisions, and takes full responsibility for the content of the manuscript.
"""
    write_text(SUBMISSION / "submission_declarations_mlwa.md", declarations)


def draw_box(ax, xy, width, height, title, body, facecolor):
    rect = Rectangle(xy, width, height, linewidth=1.2, edgecolor="#243447", facecolor=facecolor)
    ax.add_patch(rect)
    x, y = xy
    ax.text(x + width / 2, y + height * 0.66, title, ha="center", va="center", fontsize=15, weight="bold", color="#17202a")
    ax.text(x + width / 2, y + height * 0.36, body, ha="center", va="center", fontsize=10.5, color="#17202a", linespacing=1.25)


def draw_arrow(ax, start, end):
    arrow = FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=22, linewidth=1.5, color="#34495e")
    ax.add_patch(arrow)


def build_graphical_abstract() -> None:
    width_px, height_px, dpi = 1600, 640, 200
    fig, ax = plt.subplots(figsize=(width_px / dpi, height_px / dpi), dpi=dpi)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 40)
    ax.axis("off")
    fig.patch.set_facecolor("#f7f9fb")
    ax.set_facecolor("#f7f9fb")

    ax.text(
        50,
        36,
        "Transferable PM2.5 Forecasting Across US Metro Monitors",
        ha="center",
        va="center",
        fontsize=18,
        weight="bold",
        color="#17202a",
    )

    draw_box(ax, (4, 15), 18, 16, "Open Data", "OpenAQ PM2.5\nNASA POWER weather\nUTC alignment", "#d6eaf8")
    draw_box(ax, (29, 15), 18, 16, "Benchmark", "30 US monitors\n2024 train\n2025 validation/test", "#d5f5e3")
    draw_box(ax, (54, 15), 18, 16, "Models", "Persistence\nRandom forest\nHGB transfer + few-shot", "#fcf3cf")
    draw_box(ax, (79, 15), 17, 16, "Outputs", "Medium-horizon skill\nConformal intervals\nFeature groups", "#fadbd8")

    draw_arrow(ax, (22.5, 23), (28.5, 23))
    draw_arrow(ax, (47.5, 23), (53.5, 23))
    draw_arrow(ax, (72.5, 23), (78.5, 23))

    ax.text(
        50,
        7,
        "Main result: few-shot adaptation improves held-out-location forecasts at 6h, 24h, and 48h;\n"
        "rare high-PM2.5 event screening remains a documented limitation.",
        ha="center",
        va="center",
        fontsize=12,
        color="#17202a",
    )

    png = SUBMISSION / "graphical_abstract_mlwa.png"
    tiff = SUBMISSION / "graphical_abstract_mlwa.tiff"
    pdf = SUBMISSION / "graphical_abstract_mlwa.pdf"
    fig.savefig(png, bbox_inches="tight", pad_inches=0.08)
    fig.savefig(tiff, bbox_inches="tight", pad_inches=0.08)
    fig.savefig(pdf, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)


def main() -> None:
    build_highlights()
    build_title_page()
    build_declarations()
    build_graphical_abstract()
    print("Wrote MLWA companion files")


if __name__ == "__main__":
    main()
