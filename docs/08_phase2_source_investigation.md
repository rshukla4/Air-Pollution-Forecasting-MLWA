# Phase 2 Source Investigation

Created: 2026-05-20

## Purpose

Expand and verify the source base for the paper framing:

**Transferable and Explainable Spatiotemporal Forecasting of Urban PM2.5 Using OpenAQ, NASA POWER, and Open Geospatial Context.**

## Verified source base

| Source | Verified relevance | Use in paper |
|---|---|---|
| Liu et al. (2023), `10.1016/j.aiopen.2023.11.001` | Introduces PM2.5 forecasting under temporal distribution shift as a graph-learning benchmark and reports that GNNs can suffer under shifted splits. | Motivates distribution-shift evaluation and warns against assuming GNN superiority. |
| Wang et al. (2020), `10.1145/3397536.3422208` | PM2.5-GNN uses domain knowledge in graph neural forecasting. | Supports graph/domain-knowledge baseline family. |
| Yao et al. (2024), `10.1016/j.eswa.2023.121714` | Multi-source transfer learning for PM2.5 forecasting at data-limited monitoring stations. | Supports low-data target-station transfer-learning framing. |
| Zhou et al. (2024), `10.1016/j.ins.2024.121072` | Multi-scale spatiotemporal graph attention network for air-quality prediction across real datasets. | Supports dynamic multi-scale graph/attention comparison. |
| Malakouti (2025), `10.1016/j.envc.2025.101290` | SHAP-based interpretable PM2.5 forecasting for Liverpool-Wirral. | Supports explainability layer and feature-engineered tree baselines. |
| OpenAQ S3 documentation | Documents S3 root, partitioning, and measurement columns. | Supports reproducible data-lineage section. |
| OpenAQ API quick start | Documents API-key requirement and example location metadata fields. | Supports metadata limitation and optional enrichment. |
| NASA POWER hourly API documentation | Documents hourly meteorology, UTC/LST time standards, and UTC request parameter. | Supports meteorology covariates and UTC leakage control. |
| World Bank Indicators API documentation | Documents programmatic access to indicators. | Supports future socioeconomic covariates. |
| Boeing (2017), OSMnx JOSS paper | Documents OSMnx as a Python tool for OpenStreetMap street-network analysis. | Supports open geospatial feature extraction. |

## Literature synthesis

Current evidence supports the paper framing, but the contribution must be positioned carefully:

1. Distribution shift is already recognized in PM2.5 graph forecasting. Liu et al. directly motivates the need for shifted temporal evaluation and shows graph models may degrade under shift.
2. Domain-informed graph construction is a credible baseline because PM2.5-GNN explicitly combines domain knowledge with graph learning.
3. Low-data station transfer is already studied, so this paper must avoid claiming transfer learning itself as novel. The stronger contribution is open-data, cross-city transfer with reproducible data lineage, uncertainty, and explainability.
4. Recent graph-attention literature supports multi-scale dynamic spatial modeling, but many studies remain dataset-specific. This paper should test whether such models transfer across cities rather than only improving in-region accuracy.
5. SHAP and engineered lag/rolling features are credible for interpretable baselines. This supports a benchmark design where tree models are strong baselines, not throwaway comparisons.

## Evidence gaps

Unresolved gaps before manuscript drafting:

1. Need a formal systematic search log with exact search dates, databases, query strings, inclusion criteria, and exclusion criteria.
2. Need more uncertainty-forecasting sources specific to air-quality forecasting. Current support for conformal or interval forecasting is not yet strong enough for a final literature review.
3. Need source verification for OpenAQ metadata fields after an API key is available.
4. Need station/city selection evidence before claiming cross-city generalizability.
5. Need explicit treatment of low-cost sensors versus government/reference monitors.

## Search strings to continue

```text
("PM2.5" OR "air quality") AND forecasting AND ("distribution shift" OR "domain shift")
("PM2.5" OR "air pollution") AND forecasting AND ("transfer learning" OR "domain adaptation") AND ("low-data" OR "data-limited")
("air quality prediction" OR "PM2.5 forecasting") AND ("graph attention" OR "dynamic graph" OR "spatiotemporal graph")
("PM2.5 forecasting") AND (SHAP OR explainable OR interpretable)
("PM2.5 forecasting" OR "air quality forecasting") AND ("prediction interval" OR conformal OR probabilistic OR uncertainty)
```

## Source-use directive

For the manuscript:

- Cite Liu et al. for temporal distribution shift and graph-model fragility.
- Cite Wang et al. and Zhou et al. for graph-based PM2.5/air-quality forecasting baselines.
- Cite Yao et al. for low-data station transfer learning.
- Cite Malakouti for SHAP-oriented PM2.5 interpretability and feature-engineered baselines.
- Cite official OpenAQ, NASA POWER, World Bank, and OSMnx sources for data and tooling claims.

---

## Logical Certificate

### Premises:
The source investigation used official documentation and source records for OpenAQ, NASA POWER, World Bank, OSMnx, and verified paper records for distribution shift, graph forecasting, transfer learning, graph attention, and interpretability. The project currently has verified pilot data but no final cross-city benchmark roster.

### Execution Path:
The literature seed was checked against online source records, core source roles were mapped to paper claims, evidence gaps were identified, and continuation search strings were specified for the formal review stage.

### Formal Conclusion:
Phase 2 source investigation has a verified starting corpus and a clear gap map. The manuscript framing is viable only if the expanded station inventory and uncertainty-literature verification continue before drafting final claims.
