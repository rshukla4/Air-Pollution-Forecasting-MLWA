# Roster Population-Rank Boundary Audit

Academic-pipeline status: Stage 4 REVISE complete.

## Purpose

This audit documents why the 30-monitor roster should not be described as a top-population US metro benchmark. The implemented roster is a coverage-qualified transfer sample selected from metadata-confirmed PM2.5 monitors, not a population-ranked sample of the largest US urban areas.

## Mechanical Result

The audit compares the selected roster against the 30 largest 2020 Census urban areas.

- Top 30 Census urban areas assessed: 30.
- Top 30 urban areas with a selected roster monitor: 4.
- Top 30 urban areas with any eligible monitor in the current metadata-confirmed candidate pool: 6.
- Selected roster monitors located in top 30 Census urban areas: 4 of 30.

The audit outputs are:

- `reports/tables/table_s01_population_rank_boundary_audit.csv`
- `reports/tables/table_s02_selected_roster_population_rank_context.csv`
- `reports/integrity/population_rank_boundary_audit_summary.json`

## Interpretation

The current design is defensible only as a monitor-locality transfer benchmark. It evaluates whether high-coverage, public PM2.5 monitors can support leave-location-out transfer and few-shot adaptation. It does not estimate population-weighted national PM2.5 forecasting performance and does not claim coverage of the largest US metropolitan populations.

The title and manuscript language were revised from US-metro framing to US monitor-locality framing. Section 3.2 now states that smaller county or locality buckets are transfer stress tests, not claims that those places are among the largest US metros.

---
Premises:
The selected roster was produced by a coverage-first selector over metadata-confirmed US PM2.5 candidates, while the population-rank audit uses 2020 Census urban-area population ranks.
Execution Path:
The audit geocoded selected roster monitors and eligible candidates to Census urban areas, compared those assignments against the 30 largest Census urban areas, and counted selected and eligible matches.
Formal Conclusion:
The roster should be framed as a US monitor-locality transfer benchmark, not as a top-population US metro benchmark.
