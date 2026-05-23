# Stage 4 Major Revision Response

Academic-pipeline status: Stage 4 REVISE complete for the reviewer-requested scientific controls; Stage 4.5 package audit complete with PASS.

## Reviewer Verdict

The external scientific evaluation recommended Major Revision for three high-priority modeling gaps and three section-level clarifications.

## Response Matrix

| Reviewer issue | Revision action | Evidence location | Resolution |
|---|---|---|---|
| Add a deep sequential comparator. | Implemented a standard LSTM sequence comparator under the same leave-metro-out protocol at 6h, 24h, and 48h. | `scripts/run_reviewer_revision_experiments.py`; `reports/tables/table_09_reviewer_model_controls.csv`; manuscript Section 4.8 and Section 5.8. | Addressed as a conservative neural baseline. The LSTM does not outperform HGB transfer baselines in this CPU-bounded control run. |
| Address absolute-coordinate transfer risk. | Added a no-absolute-spatial HGB control that removes `location_id`, latitude, and longitude from source-only transfer. | `reports/tables/table_09_reviewer_model_controls.csv`; manuscript Section 5.8. | Addressed. The main transfer result is empirically stable after absolute coordinate and station-id features are removed. |
| Test high-event imbalance correction. | Added a 20x event-weighted adapted HGB model for the 35 `ug/m3` high-event threshold. | `reports/tables/table_10_high_event_weighting_control.csv`; manuscript Section 5.8. | Addressed. Weighting increases recall but worsens AUPRC and aggregate MAE, so the rare-event limitation remains. |
| Clarify spatial interpolation papers versus forecasting. | Added explicit text distinguishing interpolation and concentration-estimation studies from the autoregressive forecasting protocol. | Manuscript Section 2.1. | Addressed. |
| State possible monitor-selection bias. | Added a coverage-first roster caveat about stable long-running monitors and station-type representativeness. | Manuscript Section 3.2. | Addressed. |
| Report per-metro conformal coverage variability. | Added coverage standard deviation, minimum, and maximum to Table 5 and interpreted the values in Section 5.6. | `reports/tables/table_05_conformal_intervals.csv`; manuscript Section 5.6. | Addressed. |

## Key Scientific Outcomes

The revision strengthens the manuscript as a benchmark paper, but it does not make the result groundbreaking in the sense of a new model architecture. The stronger claim is now methodological and empirical: the benchmark defines a reproducible US-metro transfer protocol, verifies UTC-aligned OpenAQ and NASA POWER integration, tests few-shot adaptation, adds a neural sequence comparator, controls for absolute spatial features, and quantifies the failure mode of simple event weighting at rare high-pollution thresholds.

The LSTM control is useful but bounded. At 6h and 24h it underperforms persistence and HGB. At 48h it beats persistence but remains worse than HGB transfer and few-shot adaptation. This supports the manuscript's use of strong tabular baselines while leaving graph and optimized sequence models as future work.

The spatial control is favorable to the manuscript. Removing `location_id`, latitude, and longitude does not weaken the transfer result in this held-out-metro protocol. The no-absolute-spatial HGB control has MAE 2.733 at 6h versus 2.741 for full-spatial source-only HGB, 3.540 at 24h versus 3.519, and 3.960 at 48h versus 4.016. The cross-metro result is therefore empirically stable after removing absolute-coordinate inputs.

The event-weighting control is unfavorable to operational high-event claims. At 35 `ug/m3`, recall improves, but AUPRC and MAE worsen. This means the paper should preserve the rare-event limitation rather than claim that the high-pollution warning problem is solved.

## Package Gate

The rebuilt package passed the integrated audit. The audit verified ten inline tables, five inline figures, ten Word table objects, five DOCX media files, no upload-facing internal markers, no raw pipeline labels, no credential exposure, and a zip containing the updated manuscript, tables, figures, companion files, and audit report.

---
Premises:
The reviewer requested a deep sequence comparator, spatial-feature control, high-event imbalance correction, interpolation-versus-forecasting clarification, monitor-selection caveat, and per-metro conformal coverage variability.
Execution Path:
The revision added LSTM, no-absolute-spatial HGB, and event-weighted HGB experiments, generated Tables 9 and 10, expanded Table 5, and patched the manuscript text in Sections 2.1, 3.2, 4.8, 5.6, and 5.8.
Formal Conclusion:
The Major Revision scientific response is implemented at the manuscript, evidence-table, Word-document, and package-audit levels.
