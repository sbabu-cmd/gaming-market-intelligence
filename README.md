# Gaming Market Intelligence

**Where should a publisher test regional positioning, and which well-reviewed releases warrant a second look?** This study uses historical sales volume and review coverage to prioritize research into localization, product discovery and portfolio risk.

[Executive brief](reports/executive.md) · [Statistical notebook](notebooks/reception.ipynb) · [Source and rights](reports/source.md) · [Dictionary](reports/dictionary.md) · [Quality report](reports/quality.json)

![RPG share by release cohort in Japan and North America](assets/cohorts.svg)

## Decisions supported

| Question | Observed result | Next decision |
|---|---|---|
| Where did RPGs over-index? | Japan had 27.4% RPG mix, 2.61× the pooled share. North America had 7.5%. | Test localized concepts against current channel data. |
| How informative are reviews? | On 7,015 paired releases, Spearman correlations with units were 0.381 for critics and 0.157 for users. | Benchmark within categories and check review timing. |
| Which releases warrant investigation? | 129 of 2,392 eligible releases scored at least 80 and sold below comparable median volume. Requiring 50 reviews reduces the count to 86. | Check distribution and time on sale before testing discovery changes. |
| Is diversification consistent across dimensions? | Nintendo had lower genre concentration than EA but slightly higher platform concentration. | Stress-test genre and device exposure separately. |

## Architecture

```mermaid
flowchart LR
 A[Kaggle ZIP] --> B[SHA-256 and schema checks]
 B --> C[Python release table]
 C --> D[SQLite releases]
 C --> E[SQLite regional]
 D --> F[10 SQL analyses]
 E --> F
 C --> G[NumPy and pandas statistics]
 G --> H[Notebook and reports]
 F --> I[Local Tableau CSVs]
 C --> I
 I --> J[Tableau XML draft]
```

16,719 source records yield **16,715 title-platform-year releases**, 11,562 distinct title strings and 579 named publishers. Two missing names, an ambiguous undated Sonic record and the smaller of two Madden NFL 13 PS3 records were excluded. This conservative policy can discard legitimate volume. Different known years remain separate, even where the source repeats scores. Four post-snapshot years become null. 272 releases lack usable dates and remain in overall totals.

Reported worldwide volume is 8,917.39 million units. The 66,860 regional records sum to 8,913.15 million. The difference is consistent with rounded estimates. Never sum global volume after expanding by region. Denominators for regional comparisons use the regional series.

## Statistical design

[Associations](reports/associations.csv) include separate genre and platform samples. Cells with fewer than 30 rated releases omit correlations. User ratings cover 45.4% and critics 48.7%. Full-sample Pearson r is 0.088 for users (95% interval 0.065–0.118) and 0.246 for critics (0.198–0.302). Percentile intervals use 1,000 title-cluster resamples with seed 418. Removing sales above the pooled 99th percentile raises r to 0.135 and 0.351. [Distributions](reports/distribution.csv) and [selection](reports/selection.csv) explain why raw correlations alone can mislead.

The screen divides global volume by median volume in the same genre, platform and year, requiring ten releases including the focal observation. The median resists blockbuster skew. A 30-review minimum limits very small samples, and 80 points is close to the user upper quartile of 82. Four groups cross ≥80 versus lower with ≥1× versus lower. Missing and thin samples stay unclassified. [Thirty threshold combinations](reports/sensitivity.csv) show dependence on these judgment calls.

[Period comparisons](reports/periods.csv) track cumulative sales by release cohort. Neither install base nor annual sell-through is observed. Unequal observation time, missing channels, publisher aliases, post-release reviews and unmeasured promotion prevent causal claims or current forecasts. No predictive model was fitted.

## Reproduce locally

Use CPython 3.12 with curl and SQLite window functions. Run from repository root. The notebook can also run in a Jupyter kernel with the same dependencies.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python src/acquire.py
python src/prepare.py
python src/query.py
python src/analyze.py
python src/figure.py
python src/workbook.py
python -m unittest discover -s tests -v
```

If Kaggle requires sign-in, download the [source ZIP](https://www.kaggle.com/datasets/rush4ratio/video-game-sales-with-ratings), extract the December 22 CSV as data/raw/games.csv and verify its SHA-256 against src/acquire.py. Each [SQL file](sql) writes a matching local CSV through query.py. To inspect one directly run `sqlite3 -header -column data/processed/games.db < sql/01_affinity.sql`. Never commit generated data.

## Tableau status

[Workbook draft](tableau/Intelligence.twb) · [Authoring instructions, formulas and QA](tableau/dashboard.md)

The XML generator produces four layouts with 16 worksheet definitions. Local source paths may require reconnection. Desktop compatibility, KPI additions, controls, action wiring, screenshots and Tableau Public publication remain pending. The figure above is a report graphic. No Tableau Public URL is available. Keep game-level data private pending redistribution clearance.
