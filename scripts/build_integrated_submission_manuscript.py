"""Build a submission manuscript with inline tables and figure images."""

from __future__ import annotations

import csv
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "manuscript" / "pm25_transfer_mlwa_submission_candidate.md"
INTEGRATED = ROOT / "manuscript" / "pm25_transfer_mlwa_submission_candidate_integrated.md"
SUBMISSION = ROOT / "submission" / "MLWA_PM25_submission_manuscript.md"
TABLES = ROOT / "reports" / "tables"


TABLES_BY_NUMBER = {
    1: ("table_01_dataset_summary.csv", "Dataset summary and coverage after PM2.5/weather merge."),
    2: ("table_02_chronological_baselines.csv", "Best chronological baseline performance by horizon."),
    3: ("table_03_transfer_fewshot_summary.csv", "Leave-location-out transfer and few-shot adaptation summary."),
    4: ("table_04_event_screening.csv", "Event-screening metrics for moderate and high PM2.5 thresholds."),
    5: ("table_05_conformal_intervals.csv", "Selected split-conformal interval coverage and width."),
    6: ("table_06_feature_group_importance.csv", "Grouped feature importance by forecast horizon."),
    7: ("table_07_transfer_success_summary.csv", "Per-location transfer-success summary."),
    8: ("table_08_transfer_statistical_support.csv", "Paired location-level statistical support."),
    9: ("table_09_reviewer_model_controls.csv", "Reviewer-requested spatial transfer control."),
    10: ("table_10_high_event_weighting_control.csv", "High-event weighting control at 35 ug/m3."),
    11: ("table_11_local_only_transfer_control.csv", "Local-only target-window control against source-plus-target adaptation."),
    12: ("table_12_metro_roster_regions.csv", "US benchmark monitor roster, Census region, and population context."),
}

FIGURES_BY_NUMBER = {
    1: ("figure_01_chronological_baseline_mae.png", "Chronological benchmark MAE for persistence and the best learned baseline at each horizon."),
    2: ("figure_02_transfer_fewshot_performance.png", "Leave-location-out transfer performance comparing persistence, source-only HGB, and best few-shot adaptation."),
    3: ("figure_03_event_screening_auprc.png", "Best AUPRC by horizon for moderate and high PM2.5 event thresholds."),
    4: ("figure_04_conformal_intervals.png", "Selected split-conformal coverage and mean interval width by forecast horizon."),
    5: ("figure_05_feature_group_importance.png", "Grouped feature importance by horizon for PM2.5 history, weather, calendar, and station context."),
    6: ("figure_06_metro_roster_map.png", "US benchmark monitor roster by Census region and population context."),
}


def label(name: str) -> str:
    exact = {
        "coverage_min_pct": "Minimum coverage (%)",
        "coverage_median_pct": "Median coverage (%)",
        "coverage_max_pct": "Maximum coverage (%)",
        "missing_weather_rows": "Missing weather rows",
        "first_datetime_utc": "First UTC timestamp",
        "last_datetime_utc": "Last UTC timestamp",
        "horizon_hours": "Horizon (h)",
        "test_rows": "Test rows",
        "best_mae": "Best MAE",
        "best_rmse": "Best RMSE",
        "best_r2": "Best R2",
        "best_mae_skill_vs_persistence": "Best MAE skill vs persistence",
        "persistence_mae": "Persistence MAE",
        "source_only_mae": "Source-only MAE",
        "best_model": "Best model",
        "median_best_skill_vs_persistence": "Median best skill vs persistence",
        "adaptation_improved_source_metros": "Locations improved vs source-only",
        "negative_skill_metros": "Negative-skill locations",
        "threshold_pm25_ug_m3": "Threshold (ug/m3)",
        "best_model_by_auprc": "Best model by AUPRC",
        "precision_at_pm25_threshold": "Precision at threshold",
        "recall_at_pm25_threshold": "Recall at threshold",
        "recall_at_fpr_10": "Recall at 10% FPR",
        "selected_model": "Selected model",
        "mean_interval_width": "Mean interval width",
        "median_qhat": "Median q-hat",
        "selection_rule": "Selection rule",
        "pm25_history": "PM2.5 history",
        "station_context": "Station context",
        "mean_best_skill_vs_persistence": "Mean best skill vs persistence",
        "median_adaptation_delta_mae_vs_source": "Median adaptation delta MAE vs source-only",
        "selected_fewshot_model": "Selected few-shot model",
        "positive_delta_metros": "Positive-delta locations",
        "negative_delta_metros": "Negative-delta locations",
        "tie_metros": "Tie locations",
        "mean_delta_mae": "Mean delta MAE",
        "median_delta_mae": "Median delta MAE",
        "bootstrap_mean_delta_mae_ci_low": "Bootstrap CI low",
        "bootstrap_mean_delta_mae_ci_high": "Bootstrap CI high",
        "one_sided_sign_test_p": "One-sided sign-test p",
        "threshold_pm25": "Threshold (ug/m3)",
        "f1_at_pm25_threshold": "F1 at threshold",
        "target_window": "Target window",
        "local_only_mae": "Local-only MAE",
        "adapted_mae": "Adapted MAE",
        "adapted_delta_mae_vs_local": "Adapted delta MAE vs local-only",
        "adapted_improved_local_metros": "Adapted improved over local-only locations",
        "adapted_vs_local_sign_test_p": "Adapted vs local sign-test p",
        "median_local_train_rows": "Median local train rows",
        "study_metro_key": "Study bucket",
        "monitor_name": "Monitor",
        "census_region": "Census region",
        "population_basis": "Population basis",
        "population_geography": "Population geography",
        "population_context_count": "Population context count",
    }
    if name in exact:
        return exact[name]
    replacements = {
        "pm25": "PM2.5",
        "ug_m3": "ug/m3",
        "mae": "MAE",
        "rmse": "RMSE",
        "r2": "R2",
        "hgb": "HGB",
        "auroc": "AUROC",
        "auprc": "AUPRC",
        "ci": "CI",
        "fpr": "FPR",
        "id": "ID",
        "n": "N",
    }
    words = []
    for part in name.split("_"):
        words.append(replacements.get(part, part.capitalize()))
    return " ".join(words)


def compact_value(value: str) -> str:
    if value is None:
        return ""
    stripped = value.strip()
    value_replacements = {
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
        "local_only_target_2025_3m_hist_gradient_boosting": "Local-only target 3 months HGB",
        "local_only_target_2025_6m_hist_gradient_boosting": "Local-only target 6 months HGB",
        "selected_fewshot_vs_persistence": "Selected few-shot vs persistence",
        "selected_fewshot_vs_source_only": "Selected few-shot vs source-only",
        "narrowest_width_with_coverage_at_least_0.89": "Narrowest width with coverage at least 0.89",
    }
    if stripped in value_replacements:
        return value_replacements[stripped]
    if stripped == "<0.0001":
        return stripped
    try:
        number = float(stripped)
    except ValueError:
        return stripped
    if stripped.isdigit():
        if len(stripped) >= 5:
            return f"{int(stripped):,}"
        return stripped
    if abs(number) < 0.00005 and number != 0:
        return f"{number:.2e}"
    if number.is_integer():
        return str(int(number))
    return f"{number:.4f}".rstrip("0").rstrip(".")


def csv_to_markdown(path: Path) -> str:
    with path.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    headers = rows[0].keys() if rows else []
    rendered_headers = [label(header) for header in headers]
    lines = [
        "| " + " | ".join(rendered_headers) + " |",
        "| " + " | ".join(["---"] * len(rendered_headers)) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(compact_value(row.get(header, "")) for header in headers) + " |")
    return "\n".join(lines)


def table_block(number: int) -> str:
    filename, caption = TABLES_BY_NUMBER[number]
    table = csv_to_markdown(TABLES / filename)
    return f"**Table {number}. {caption}**\n\n{table}"


def figure_block(number: int, image_prefix: str) -> str:
    filename, caption = FIGURES_BY_NUMBER[number]
    return f"![Figure {number}. {caption}]({image_prefix}/{filename})"


def insert_after_first_paragraph(text: str, marker: str, block: str) -> str:
    idx = text.find(marker)
    if idx == -1:
        raise ValueError(f"Marker not found: {marker}")
    end = text.find("\n\n", idx)
    if end == -1:
        raise ValueError(f"Paragraph end not found after marker: {marker}")
    return text[:end] + "\n\n" + block + text[end:]


def replace_caption_with_figure(text: str, number: int, image_prefix: str) -> str:
    pattern = re.compile(rf"\nFigure {number}\. (?P<caption>.+?)\n", re.S)
    replacement = "\n" + figure_block(number, image_prefix) + "\n"
    new_text, count = pattern.subn(replacement, text, count=1)
    if count != 1:
        raise ValueError(f"Figure {number} caption replacement count was {count}")
    return new_text


def lightly_edit(text: str) -> str:
    replacements = {
        "Table 2 and Figure 1 summarize chronological baseline performance. The best 1h model is random forest, with test MAE 1.121, RMSE 2.816, R2 0.836, and MAE skill 0.027 versus persistence. This small skill score shows that 1h forecasting is highly persistence-dominated. The recent PM2.5 value carries most of the useful short-horizon signal.": "Table 2 and Figure 1 summarize chronological baseline performance. Random forest is the best 1h model, but its MAE skill versus persistence is only 0.027. The 1h task is therefore highly persistence-dominated, with recent local PM2.5 carrying most of the useful short-horizon signal.",
        "At medium horizons, histogram gradient boosting becomes the best chronological baseline. It reaches MAE 2.577 at 6h, 3.392 at 24h, and 3.795 at 48h. MAE skill versus persistence is 0.129 at 6h, 0.127 at 24h, and 0.178 at 48h. These values show meaningful improvement over persistence while keeping the benchmark difficult. The pattern also justifies separating 1h results from medium-horizon results in the discussion.": "At medium horizons, histogram gradient boosting becomes the best chronological baseline. It produces meaningful improvement over persistence at 6h, 24h, and 48h while keeping the benchmark difficult. This pattern justifies separating 1h results from the medium-horizon transfer results in the discussion.",
        "Table 3 and Figure 2 show the transfer and few-shot results. At 1h, persistence remains the best aggregate model with MAE 1.152. The source-only HGB model has MAE 1.192, which is worse than persistence. This result is consistent with the baseline finding that 1h forecasts depend heavily on local recent PM2.5.": "Table 3 and Figure 2 show the transfer and few-shot results. At 1h, persistence remains the best aggregate model. Source-only HGB is worse than persistence, which is consistent with the baseline finding that 1h forecasts depend heavily on local recent PM2.5.",
        "At 6h, the source-only model improves over persistence, and few-shot adaptation improves further. Persistence MAE is 2.959, source-only MAE is 2.741, and the best few-shot model reaches MAE 2.633. The best few-shot skill versus persistence is 0.110. At 24h, persistence MAE is 3.887, source-only MAE is 3.519, and the best few-shot model reaches MAE 3.471 with skill 0.107. At 48h, persistence MAE is 4.615, source-only MAE is 4.016, and the best few-shot model reaches MAE 3.877 with skill 0.160.": "At 6h, 24h, and 48h, the source-only model improves over persistence, and few-shot adaptation improves further. The strongest few-shot skill versus persistence appears at 48h, while the most stable adaptation evidence appears at 6h.",
        "Table 5 and Figure 4 report split-conformal interval coverage and width. Selected intervals reach empirical coverage close to the nominal 90 percent target. Coverage is 0.893 at 1h, 0.899 at 6h, 0.903 at 24h, and 0.903 at 48h. Mean interval width increases with forecast horizon: 5.187 at 1h, 10.899 at 6h, 13.609 at 24h, and 14.643 at 48h.": "Table 5 and Figure 4 report split-conformal interval coverage and width. Selected intervals reach empirical coverage close to the nominal 90 percent target, and mean interval width increases with forecast horizon.",
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    return text


def build(image_prefix: str) -> str:
    text = SOURCE.read_text(encoding="utf-8")
    text = lightly_edit(text)
    for number, marker in [
        (1, "Table 1 reports the final dataset summary."),
        (12, "The active benchmark contains 30 US PM2.5 monitors"),
        (2, "Table 2 and Figure 1 summarize chronological baseline performance."),
        (3, "Table 3 and Figure 2 show the transfer and few-shot results."),
        (7, "Table 7 strengthens this interpretation"),
        (8, "Table 8 reports paired location-level evidence"),
        (4, "Table 4 and Figure 3 show event-screening behavior."),
        (5, "Table 5 and Figure 4 report split-conformal interval coverage and width."),
        (6, "Table 6 and Figure 5 show grouped feature importance by horizon."),
        (9, "Table 9 reports the additional spatial transfer control."),
        (10, "Table 10 reports the high-event imbalance control."),
        (11, "Table 11 reports the local-only target-window control."),
    ]:
        text = insert_after_first_paragraph(text, marker, table_block(number))
    for number in FIGURES_BY_NUMBER:
        text = replace_caption_with_figure(text, number, image_prefix)
    return text


def main() -> None:
    INTEGRATED.write_text(build("../reports/manuscript_figures"), encoding="utf-8")
    SUBMISSION.parent.mkdir(parents=True, exist_ok=True)
    SUBMISSION.write_text(build("figures"), encoding="utf-8")
    print(f"Wrote {INTEGRATED.relative_to(ROOT)}")
    print(f"Wrote {SUBMISSION.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
