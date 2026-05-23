# Literature Seed

This is the first seed corpus, not the final literature review. The next stage should expand it through Google Scholar, Semantic Scholar, Scopus/Web of Science if available, and backward/forward citation chasing.

## Core papers and sources

1. Liu, Ma, Dhillon, and Mei. "PM2.5 forecasting under distribution shift: A graph learning approach." *AI Open*, 2023. DOI: `10.1016/j.aiopen.2023.11.001`.
   - Why it matters: directly motivates the distribution-shift problem for spatiotemporal GNNs in PM2.5 forecasting.
   - Gap for our paper: extend distribution-shift evaluation to cross-city transfer with open global data, uncertainty, and interpretability.

2. Wang et al. "PM2.5-GNN: A Domain Knowledge Enhanced Graph Neural Network For PM2.5 Forecasting." arXiv:2002.12898; ACM SIGSPATIAL 2020 DOI: `10.1145/3397536.3422208`.
   - Why it matters: early domain-knowledge graph approach for PM2.5 forecasting.
   - Gap for our paper: stronger reproducible open-data benchmark and cross-city low-data setting.

3. Recent graph/attention air-quality forecasting literature.
   - Several recent studies propose adaptive adjacency, graph attention, and dynamic graph mechanisms.
   - Gap for our paper: many are single-city or single-country, with limited emphasis on transfer, calibration, and data lineage.

4. OpenAQ documentation and platform materials.
   - Why it matters: supports the claim that OpenAQ is open, global, harmonized, and suitable for research/forecasting.
   - Key caveat: v3 API requires a key, and users must follow upstream provider terms and attribution requirements.

5. NASA POWER API documentation.
   - Why it matters: provides globally available meteorological covariates for station coordinates.
   - Key caveat: gridded/reanalysis-derived meteorology may not represent very local microclimate.

6. OSMnx documentation and papers.
   - Why it matters: enables reproducible extraction of OpenStreetMap urban-form features.
   - Key caveat: OpenStreetMap completeness varies by region.

## Search strings for formal literature review

```text
("PM2.5" OR "air quality") AND forecasting AND ("graph neural network" OR GNN) AND "distribution shift"
("PM2.5" OR "air pollution") AND forecasting AND ("transfer learning" OR "domain adaptation") AND city
("air quality forecasting") AND ("uncertainty quantification" OR probabilistic OR conformal)
("air pollution" OR "PM2.5") AND forecasting AND explainable AND machine learning
("OpenAQ" AND forecasting) OR ("OpenAQ" AND "machine learning")
```

## Early gap statement

The literature contains strong single-region spatiotemporal models and growing interest in graph learning under distribution shift. The publishable gap is a reproducible, open-data, cross-city benchmark that treats transfer learning, uncertainty calibration, and interpretability as first-class requirements for deployable air-quality forecasting.

