# Stage 3' Verification Re-Review

Academic-pipeline status: Stage 3' RE-REVIEW.

Review mode: re-review verification.

Original review: `docs/24_stage3_simulated_peer_review.md`.

Revision response: `docs/25_stage4_revision_response.md`.

Revised manuscript: `manuscript/pm25_transfer_mlwa_draft_v0_4.md`.

Integrity basis:

- `docs/26_stage4_v0_4_integrity_precheck_report.md`: PASS_WITH_NOTES.
- `docs/27_stage4_v0_4_citation_context_verification.md`: PASS.

Editorial decision after re-review: Minor Revision.

## Re-Review Summary

The v0.4 manuscript materially resolves the Stage 3 Major Revision concerns. The paper is now framed as a reproducible US-metro benchmark and transfer-baseline study rather than as a broad new spatiotemporal forecasting method. Methods detail is substantially stronger. The new Table 8 paired statistical analysis directly addresses the request for metro-level uncertainty around transfer gains. Conformal calibration, rare-event limitations, API-key handling, and open-data reproducibility are now documented.

The remaining issues are submission-readiness tasks: final citation-style conversion, supplement or repository packaging, and optional improvement of method-comparison strength through a graph or sequence comparator. These do not require another major manuscript rewrite under the current benchmark-first framing.

## Traceability Matrix

| Stage 3 roadmap item | Author response | Verification judgment | Residual issue |
|---|---|---|---|
| Reframe the contribution as benchmark-transfer unless adding a graph baseline. | Title, abstract, introduction, discussion, and conclusion now identify the work as a reproducible US-metro benchmark and transfer-baseline study. | Verified. The revised framing is coherent and avoids graph-model superiority claims. | None for benchmark-first submission. A graph comparator remains optional for a stronger method-comparison submission. |
| Expand methods for reproducibility. | v0.4 adds exact feature list, lag windows, rolling windows, weather variables, calendar variables, station context, model hyperparameters, split dates, adaptation windows, MAE skill definition, and conformal calibration details. | Verified. Methods are now reproducible at manuscript level. | A supplement should still provide run commands and environment details. |
| Add statistical support for transfer gains. | `scripts/analyze_transfer_statistical_support.py` generates paired metro deltas, bootstrap confidence intervals, and one-sided sign-test p-values. Table 8 is included in `reports/tables`. | Verified. This resolves the major statistical-support gap. | The 24h and 48h source-only comparison evidence remains heterogeneous and is appropriately described as such. |
| Clarify conformal calibration. | v0.4 specifies source-metro 2025 validation residuals, target exclusion, quantile rule, alpha 0.1, and exchangeability caveat. | Verified. The conformal protocol is now interpretable and reproducible. | None. |
| Demote or strengthen rare-event claims. | v0.4 preserves high-threshold 35 `ug/m3` results as a limitation and diagnostic. | Verified. Operational warning claims are not made. | None. |
| Convert tables, figures, and citations to submission form. | Figure captions are now standalone. Table 8 was added. Citation mechanics pass, but final journal citation style is still pending. | Partly verified. Figure and table evidence improved; citation formatting remains. | Convert citations and references to final *Machine Learning with Applications* style. |
| Strengthen reproducibility and ethics statements. | v0.4 adds public-data reconstruction basis, script run order, API-key security note, and public-health interpretation limits. | Verified. | Convert these details into a submission supplement or repository README before final submission. |

## Re-Review Findings

### Resolved Major Issues

- Contribution identity is now defensible as a benchmark paper.
- The manuscript no longer depends on an implicit graph-model contribution.
- Feature engineering, model settings, split logic, adaptation windows, and conformal calibration are now described.
- Transfer gains now have paired metro-level support.
- Rare-event claims are appropriately limited.
- API-key handling and public-data reconstruction are explicitly addressed.
- v0.4 mechanical integrity checks found 0 dangling citations, 0 orphan references, 0 failed reference checks, 0 numeric claim failures, 0 missing tables, and 0 missing figures.
- v0.4 citation-context verification found no source misrepresentation.

### Residual Minor Issues

- The manuscript still uses Markdown citation keys and needs final *Machine Learning with Applications* citation style conversion.
- Submission packaging is not complete. The scripts, processed outputs, and run order should be converted into a clean supplement or repository package.
- The paper remains a classical-model benchmark. This is acceptable under the revised framing, but readers should still see the graph or sequence comparator as future work.
- The final manuscript should remove the internal draft-control certificate before journal submission, while retaining project audit reports outside the submitted manuscript.

## Editorial Decision Letter

The revised manuscript is substantially improved. The authors addressed the main first-round concerns about overclaiming, reproducibility, statistical support, conformal calibration, rare-event limitations, and data/code availability. The benchmark-first framing is now appropriate for the evidence base. The new paired analysis is especially important because it separates the strong 6h adaptation result from the more heterogeneous 24h and 48h source-only comparisons.

The remaining revisions are minor and primarily production-facing. The manuscript should proceed toward final integrity and formatting after converting citations to the target journal style and preparing the reproducibility package.

Decision: Minor Revision.

## Required Actions Before Final Integrity

1. Convert in-text citations and references to the final *Machine Learning with Applications* style.
2. Prepare a clean reproducibility supplement or repository README with script order, input files, output files, and environment requirements.
3. Remove internal draft-control text and Logical Certificate blocks from the journal-facing manuscript copy while preserving them in project audit files.
4. Run final integrity verification after the citation-style and submission-format changes.

## Next Pipeline Step

Academic-pipeline next stage: Stage 5 FINALIZE after Stage 4.5 final integrity.

---
Premises:
The re-review compared the original Stage 3 Major Revision roadmap, the Stage 4 response record, the v0.4 manuscript, the v0.4 integrity precheck, and the v0.4 citation-context verification.
Execution Path:
Each original roadmap item was mapped to a concrete revision artifact and judged as verified, partly verified, or residual. The remaining issues are formatting, packaging, and final-integrity tasks rather than scientific blockers.
Formal Conclusion:
Stage 3' RE-REVIEW is complete with a Minor Revision decision, and the project should proceed to Stage 4.5 FINAL INTEGRITY preparation.
