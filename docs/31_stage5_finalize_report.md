# Stage 5 Finalize Report

Academic-pipeline status: Stage 5 FINALIZE complete.

Final manuscript candidate: `manuscript/pm25_transfer_mlwa_submission_candidate.md`.

Final integrity report: `docs/30_stage4_5_final_integrity_report.md`.

## Final Package Contents

| Artifact | Path | Purpose |
|---|---|---|
| Journal-facing manuscript | `manuscript/pm25_transfer_mlwa_submission_candidate.md` | Main Markdown submission candidate with APA-style citations, references, and AI disclosure |
| Reproducibility supplement | `docs/29_submission_reproducibility_supplement.md` | Data access, run order, key outputs, environment, and credential handling |
| Final integrity report | `docs/30_stage4_5_final_integrity_report.md` | Mechanical readiness audit with PASS verdict |
| Integrated package audit | `docs/32_integrated_submission_package_audit.md` | Audit for inline tables, embedded figures, labels, markers, credentials, and zip contents |
| Result tables | `reports/tables/table_01_dataset_summary.csv` through `reports/tables/table_08_transfer_statistical_support.csv` | Manuscript-ready numeric evidence |
| Table manifest | `reports/tables/manifest.json` | Table inventory with row and column metadata |
| Manuscript figures | `reports/manuscript_figures/figure_01_chronological_baseline_mae.png` through `reports/manuscript_figures/figure_05_feature_group_importance.png` | Manuscript-ready visual evidence |
| Figure manifest | `reports/manuscript_figures/manifest.json` | Figure inventory and captions |
| Source bibliography | `references/sources.bib` | Source record used by the manuscript builder |
| Submission builder | `scripts/build_submission_candidate.py` | Converts the internal draft into the journal-facing candidate |
| Submission audit | `scripts/audit_submission_candidate.py` | Verifies the journal-facing candidate |
| Submission folder | `submission/` | Operational upload package with editable DOCX files, figures, tables, cover letter, and checklist |
| Submission zip | `submission/MLWA_PM25_submission_package.zip` | Compressed package for transfer or archive |
| Integrated manuscript source | `manuscript/pm25_transfer_mlwa_submission_candidate_integrated.md` | Manuscript version with inline tables and figure image references |
| Formatted manuscript DOCX | `submission/MLWA_PM25_submission_manuscript.docx` | Polished Word manuscript with compact tables, embedded figures, captions, and styled headings |
| Highlights | `submission/highlights_mlwa.docx` | Editable highlights file for journal upload |
| Title page | `submission/title_page_mlwa.docx` | Editable title page with author placeholders |
| Submission declarations | `submission/submission_declarations_mlwa.docx` | Funding, competing interest, data/code availability, and AI-use statement |
| Graphical abstract | `submission/graphical_abstract_mlwa.tiff` | Graphical abstract option in image format |

## Final Readiness Checks

- Stage 4.5 final integrity verdict: PASS.
- Raw citation keys remaining in the submission candidate: 0.
- Internal control markers remaining in the submission candidate: 0.
- API key exposure count in the submission candidate: 0.
- Bibliography entries: 19.
- Submission reference lines: 19.
- Numeric claim failures: 0.
- Missing table files: 0.
- Missing figure files: 0.
- Table manifest now includes all twelve manuscript tables.
- Upload-facing manuscript, supplement, and cover-letter text files contain no internal pipeline control markers.
- Editable DOCX files were generated for the manuscript, reproducibility supplement, and cover letter.
- The manuscript DOCX now embeds all six figure images and includes all twelve result tables as formatted Word tables.
- The integrated submission package audit verdict is PASS.
- Companion upload files now include highlights, title page, declarations, and graphical abstract options.

## Submission Claim Boundary

The final claim is bounded to a US monitor-locality benchmark. The manuscript supports cross-location transfer and few-shot adaptation for medium-horizon PM2.5 forecasting under chronological and leave-location-out evaluation. The manuscript also reports that rare high-PM2.5 event detection remains weak and that the 24h and 48h paired sign-test evidence is weaker than the 6h evidence.

The manuscript does not claim global generalization, graph neural network superiority, causal emissions attribution, regulatory deployment readiness, or public-health intervention impact.

## Journal-Facing Notes

The submission candidate follows the Machine Learning with Applications Guide for Authors expectations used in this project: APA-style in-text citations, alphabetized references, and a generative AI disclosure section.

## Next Operational Step

Stage 5 is complete. The next action outside the academic-research pipeline is author completion in the target journal system: author details, affiliations, funding, conflicts of interest, data/code availability URL, and final upload choices for figures and supplement files.

---
Premises:
The journal-facing manuscript, reproducibility supplement, final integrity report, result tables, manuscript figures, bibliography, and verification scripts are present in the workspace.
Execution Path:
The finalization step assembled the submission package inventory, confirmed the Stage 4.5 PASS verdict, preserved the claim boundary, and recorded the remaining operational submission action.
Formal Conclusion:
The academic-research pipeline has reached Stage 5 FINALIZE complete.
