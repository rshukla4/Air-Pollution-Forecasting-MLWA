# Stage 2.5 Integrity Precheck Report

Academic-pipeline status: Stage 2.5 INTEGRITY preparation.

Verdict: PASS_WITH_NOTES

## Summary

- Manuscript: `manuscript\pm25_transfer_mlwa_draft_v0_3.md`.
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

## Figure and Table Checks

- Tables checked: 7.
- Figures checked: 5.

## Required Corrections Before Stage 3 Review

- Convert citation style to the final Machine Learning with Applications template.

---
Premises:
The v0.3 draft, bibliography, manuscript tables, and manuscript figures are available in the project workspace.
Execution Path:
The precheck parsed citations and bibliography entries, checked DOI/URL reachability, checked table and figure files, and verified selected numeric claims against source tables.
Formal Conclusion:
The Stage 2.5 precheck verdict is PASS_WITH_NOTES.
