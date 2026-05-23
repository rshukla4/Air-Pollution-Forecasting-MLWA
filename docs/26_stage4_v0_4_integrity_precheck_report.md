# Stage 4 Pre-Re-Review Integrity Precheck Report

Academic-pipeline status: Stage 4 Pre-Re-Review integrity preparation.

Verdict: PASS_WITH_NOTES

## Summary

- Manuscript: `manuscript\pm25_transfer_mlwa_draft_v0_4.md`.
- Bibliography entries: 19.
- In-text citation keys: 19.
- Dangling citations: 0.
- Orphan references: 0.
- Failed reference reachability or metadata checks: 0.
- Numeric claim check failures: 0.
- Missing table files: 0.
- Missing figure files: 0.

## Dangling Citations

- None.

## Orphan References

- None.

## Reference Reachability

- PASS: `liu2023pm25shift` via crossref_doi status=200 missing_fields=[]
- PASS: `wang2020pm25gnn` via crossref_doi status=200 missing_fields=[]
- PASS: `openaq_docs` via url status=200 missing_fields=[]
- PASS: `openaq_aws` via url status=200 missing_fields=[]
- PASS: `nasa_power_api` via url status=200 missing_fields=[]
- PASS: `yao2024msvmtl` via crossref_doi status=200 missing_fields=[]
- PASS: `zhou2024mstgan` via crossref_doi status=200 missing_fields=[]
- PASS: `malakouti2025actionable` via crossref_doi status=200 missing_fields=[]
- PASS: `lei2018distributionfree` via crossref_doi status=200 missing_fields=[]
- PASS: `gibbs2021adaptive` via doi status=200 missing_fields=[]
- PASS: `zhou2024pm25review` via crossref_doi status=200 missing_fields=[]
- PASS: `karimian2019mlpm25` via crossref_doi status=200 missing_fields=[]
- PASS: `di2019ensemblepm25` via crossref_doi status=200 missing_fields=[]
- PASS: `wang2019spatialbpnn` via crossref_doi status=200 missing_fields=[]
- PASS: `qi2019gclstm` via crossref_doi status=200 missing_fields=[]
- PASS: `kim2023midlongstgnn` via crossref_doi status=200 missing_fields=[]
- PASS: `teng2023gnnlstm` via crossref_doi status=200 missing_fields=[]
- PASS: `zhao2025dggnn` via crossref_doi status=200 missing_fields=[]
- PASS: `stankeviciute2021conformalts` via url status=200 missing_fields=[]

## Numeric Claim Checks

- PASS: dataset_2024_rows = 255,866 from `table_01_dataset_summary.csv`
- PASS: dataset_2025_rows = 255,826 from `table_01_dataset_summary.csv`
- PASS: location_count = 30 from `table_01_dataset_summary.csv`
- PASS: baseline_1h_mae = 1.121 from `table_02_chronological_baselines.csv`
- PASS: baseline_6h_mae = 2.577 from `table_02_chronological_baselines.csv`
- PASS: baseline_24h_mae = 3.392 from `table_02_chronological_baselines.csv`
- PASS: baseline_48h_mae = 3.795 from `table_02_chronological_baselines.csv`
- PASS: fewshot_6h_skill = 0.110 from `table_03_transfer_fewshot_summary.csv`
- PASS: fewshot_24h_skill = 0.107 from `table_03_transfer_fewshot_summary.csv`
- PASS: fewshot_48h_skill = 0.160 from `table_03_transfer_fewshot_summary.csv`
- PASS: event_1h_12_auprc = 0.888 from `table_04_event_screening.csv`
- PASS: event_6h_12_auprc = 0.646 from `table_04_event_screening.csv`
- PASS: event_24h_35_auprc = 0.159 from `table_04_event_screening.csv`
- PASS: event_48h_35_auprc = 0.075 from `table_04_event_screening.csv`
- PASS: interval_1h_coverage = 0.893 from `table_05_conformal_intervals.csv`
- PASS: interval_48h_width = 14.643 from `table_05_conformal_intervals.csv`
- PASS: feature_1h_pm25_history = 0.966 from `table_06_feature_group_importance.csv`
- PASS: feature_48h_pm25_history = 0.447 from `table_06_feature_group_importance.csv`
- PASS: transfer_6h_improved_metros = 30 from `table_07_transfer_success_summary.csv`
- PASS: transfer_24h_improved_metros = 27 from `table_07_transfer_success_summary.csv`
- PASS: transfer_48h_improved_metros = 26 from `table_07_transfer_success_summary.csv`
- PASS: paired_6h_positive_vs_source = 24 from `table_08_transfer_statistical_support.csv`
- PASS: paired_6h_mean_delta_vs_source = 0.107 from `table_08_transfer_statistical_support.csv`
- PASS: paired_6h_ci_low_vs_source = 0.058 from `table_08_transfer_statistical_support.csv`
- PASS: paired_6h_ci_high_vs_source = 0.165 from `table_08_transfer_statistical_support.csv`
- PASS: paired_6h_sign_p_vs_source = 0.0007 from `table_08_transfer_statistical_support.csv`
- PASS: paired_24h_positive_vs_source = 19 from `table_08_transfer_statistical_support.csv`
- PASS: paired_24h_mean_delta_vs_source = 0.049 from `table_08_transfer_statistical_support.csv`
- PASS: paired_24h_ci_low_vs_source = 0.001 from `table_08_transfer_statistical_support.csv`
- PASS: paired_24h_ci_high_vs_source = 0.101 from `table_08_transfer_statistical_support.csv`
- PASS: paired_24h_sign_p_vs_source = 0.100 from `table_08_transfer_statistical_support.csv`
- PASS: paired_48h_positive_vs_source = 18 from `table_08_transfer_statistical_support.csv`
- PASS: paired_48h_mean_delta_vs_source = 0.135 from `table_08_transfer_statistical_support.csv`
- PASS: paired_48h_ci_low_vs_source = 0.017 from `table_08_transfer_statistical_support.csv`
- PASS: paired_48h_ci_high_vs_source = 0.291 from `table_08_transfer_statistical_support.csv`
- PASS: paired_48h_sign_p_vs_source = 0.181 from `table_08_transfer_statistical_support.csv`
- PASS: paired_6h_positive_vs_persistence = 24 from `table_08_transfer_statistical_support.csv`
- PASS: paired_24h_positive_vs_persistence = 26 from `table_08_transfer_statistical_support.csv`
- PASS: paired_48h_positive_vs_persistence = 28 from `table_08_transfer_statistical_support.csv`
- PASS: paired_6h_mean_delta_vs_persistence = 0.332 from `table_08_transfer_statistical_support.csv`
- PASS: paired_24h_mean_delta_vs_persistence = 0.424 from `table_08_transfer_statistical_support.csv`
- PASS: paired_48h_mean_delta_vs_persistence = 0.741 from `table_08_transfer_statistical_support.csv`

## Figure and Table Checks

- Tables checked: 8.
- Figures checked: 5.

## Required Corrections Before Stage 3' Re-Review

- Convert citation style to the final Machine Learning with Applications template.

---
Premises:
The manuscript draft, bibliography, manuscript tables, and manuscript figures are available in the project workspace.
Execution Path:
The precheck parsed citations and bibliography entries, checked DOI/URL reachability, checked table and figure files, and verified selected numeric claims against source tables.
Formal Conclusion:
The Stage 4 Pre-Re-Review precheck verdict is PASS_WITH_NOTES.
