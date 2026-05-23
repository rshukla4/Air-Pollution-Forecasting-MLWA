# Stage 4 Second Major Revision Response

Academic-pipeline status: Stage 4 REVISE complete.

## Reviewer Concern Resolution

The second critique identified three required scientific repairs and one presentation request:

1. The capped LSTM comparator was removed from the main evidence package because it was not a fair neural baseline.
2. A local-only HGB control was added for 3-month and 6-month target adaptation windows.
3. Adaptation claims were bounded to distinguish aggregate MAE reductions from statistically supported paired metro improvements.
4. The monitor roster is now reported as a named US monitor-locality table and a US map with Census-region colors and population-context bubble sizes.

## New Empirical Control

The local-only target-window control trains HGB only on held-out target-location rows from January through March 2025 or January through June 2025, then evaluates July through December 2025. The control compares source-only HGB, local-only HGB, and source-plus-target adapted HGB under the same held-out target-location folds.

The source-plus-target adapted model outperforms local-only HGB at every horizon and target-window setting. At 6 hours, the 3-month window gives 2.670 MAE for adapted HGB versus 3.795 for local-only HGB across all 30 locations. At 6 hours, the 6-month window gives 2.633 MAE for adapted HGB versus 3.021 for local-only HGB, with adapted HGB better in 28 of 30 locations.

## Manuscript Changes

- The abstract now states that adaptation improves aggregate MAE at 6, 24, and 48 hours, while exact sign-test support is strongest at 6 hours and heterogeneous at 24 and 48 hours.
- The methods section documents a 10,000-replicate percentile bootstrap over 30 paired location-level MAE deltas and exact one-sided sign tests excluding ties.
- The split-conformal section now states that intervals are empirical held-out-location baselines, not formal exchangeability guarantees under spatial distribution shift.
- The limitations and ethics sections now state that the models are average-concentration predictors and must not be used as operational warning systems for extreme air-quality events.
- The NASA POWER limitation now links coarse gridded meteorology to the dominance of local PM2.5 history at the 1-hour horizon.
- The dataset section now includes Table 12 and Figure 6 to show the 30 named monitors, Census regions, coordinates, and population-context bubble map.

## Updated Files

- `scripts/run_local_only_hgb_control.py`
- `scripts/build_metro_roster_map.py`
- `scripts/build_manuscript_result_tables.py`
- `scripts/build_integrated_submission_manuscript.py`
- `scripts/build_formatted_submission_docx.py`
- `manuscript/pm25_transfer_mlwa_submission_candidate.md`
- `reports/tables/table_11_local_only_transfer_control.csv`
- `reports/tables/table_12_metro_roster_regions.csv`
- `reports/manuscript_figures/figure_06_metro_roster_map.png`

---
Premises:
The reviewer critique required removal or correction of the weak LSTM baseline, addition of local-only HGB baselines, bounded interpretation of non-significant 24-hour and 48-hour sign tests, and a named monitor-locality roster with regional and population visualization.
Execution Path:
The revision removed the capped LSTM from main evidence, added a target-window-only HGB control, regenerated manuscript tables and figures, added Census-backed roster metadata and a US bubble map, rewrote the manuscript claims, and refreshed submission scripts.
Formal Conclusion:
The second Stage 4 revision resolves the stated baseline, statistical-boundary, and metro-visualization requirements and is ready for Stage 4.5 integrity verification.
