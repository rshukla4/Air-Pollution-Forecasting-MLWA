# Stage 4 Revision Response

Academic-pipeline status: Stage 4 REVISE.

Revised manuscript: `manuscript/pm25_transfer_mlwa_draft_v0_4.md`.

Review basis: `docs/24_stage3_simulated_peer_review.md`.

Revision decision being addressed: Major Revision.

## Revision Summary

The v0.4 manuscript responds to the Stage 3 review by reframing the paper as a reproducible US-metro open-data benchmark and transfer-baseline study. It adds reproducibility detail, paired statistical support for transfer gains, conformal calibration details, rare-event claim restraint, and a stronger data/code availability statement.

## Response Matrix

| Review issue | Stage 4 response | Artifact |
|---|---|---|
| Contribution framing was vulnerable without a graph or sequence comparator. | Revised title, abstract, introduction, discussion, and conclusion to frame the paper as a reproducible benchmark and transfer-baseline study. | `manuscript/pm25_transfer_mlwa_draft_v0_4.md` |
| Methods lacked exact feature and model details. | Added feature list, lag windows, rolling windows, weather variables, calendar variables, station-context variables, model hyperparameters, split dates, and MAE skill definition. | `manuscript/pm25_transfer_mlwa_draft_v0_4.md` |
| Monitor selection criteria needed detail. | Added selection criteria, PM2.5 verification basis, coverage sorting, and `metro_key` definition. | `manuscript/pm25_transfer_mlwa_draft_v0_4.md` |
| Statistical support around transfer gains was underdeveloped. | Added paired metro-level analysis with bootstrap 95 percent confidence intervals and exact one-sided sign-test p-values. | `scripts/analyze_transfer_statistical_support.py`; `reports/tables/table_08_transfer_statistical_support.csv` |
| Few-shot adaptation protocol was unclear. | Added exact adaptation windows and clarified that July-December 2025 remains held out from adaptation and testing. | `manuscript/pm25_transfer_mlwa_draft_v0_4.md` |
| Conformal interval protocol was too thin. | Added source-metro calibration split, residual-pooling rule, conformal quantile formula, target test window, and exchangeability caveat. | `manuscript/pm25_transfer_mlwa_draft_v0_4.md` |
| Rare-event claims needed demotion or strengthening. | Preserved 35 ug/m3 results as a limitation and diagnostic, not as an operational warning claim. | `manuscript/pm25_transfer_mlwa_draft_v0_4.md` |
| Figure captions were local-file oriented. | Replaced figure captions with standalone interpretive captions in v0.4. | `manuscript/pm25_transfer_mlwa_draft_v0_4.md` |
| Reproducibility and ethics needed a stronger statement. | Added run-order description, public-data reconstruction basis, OpenAQ API key security note, and interpretation limits. | `manuscript/pm25_transfer_mlwa_draft_v0_4.md` |

## New Statistical Evidence

The new statistical-support table selects the lowest aggregate-MAE source-plus-target model by horizon and compares it against source-only HGB and persistence across held-out metros.

Key findings:

- 6h selected few-shot versus source-only: 24 of 30 positive metro deltas, mean MAE delta 0.107 `ug/m3`, bootstrap 95 percent CI 0.058 to 0.165, sign-test p = 0.0007.
- 24h selected few-shot versus source-only: 19 of 30 positive metro deltas, mean MAE delta 0.049 `ug/m3`, bootstrap 95 percent CI 0.001 to 0.101, sign-test p = 0.100.
- 48h selected few-shot versus source-only: 18 of 30 positive metro deltas, mean MAE delta 0.135 `ug/m3`, bootstrap 95 percent CI 0.017 to 0.291, sign-test p = 0.181.
- 6h, 24h, and 48h selected few-shot models improve over persistence in 24, 26, and 28 of 30 metros, respectively.
- 1h remains a boundary case because selected few-shot HGB is worse than persistence on average.

## Remaining Work Before Re-Review

- Completed: run a v0.4 integrity check that includes Table 8 numeric claims. Result: PASS_WITH_NOTES in `docs/26_stage4_v0_4_integrity_precheck_report.md`.
- Completed: run v0.4 citation-context verification. Result: PASS in `docs/27_stage4_v0_4_citation_context_verification.md`.
- Convert citations to the final *Machine Learning with Applications* format.
- Decide whether to add a graph or sequence comparator. The v0.4 path remains benchmark-first, so this is optional but would strengthen method-comparison claims.
- Convert local project artifacts into a submission-ready supplement or repository package.

## Next Pipeline Step

Academic-pipeline next stage: Stage 3' RE-REVIEW.

---
Premises:
Stage 3 produced a Major Revision decision with specific concerns about framing, methods detail, statistical support, conformal calibration, rare-event interpretation, and reproducibility.
Execution Path:
The v0.4 revision mapped each major concern to a specific manuscript or analysis artifact and added new paired statistical evidence from existing fold-level metrics.
Formal Conclusion:
Stage 4 REVISE and pre-re-review integrity preparation are complete. The project should proceed to Stage 3' RE-REVIEW.
