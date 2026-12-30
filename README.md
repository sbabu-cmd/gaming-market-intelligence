# Gaming Market Intelligence

**[Explore the four interactive dashboards on Tableau Public](https://public.tableau.com/app/profile/sanmita.babu/viz/GamingIntelligence/01Overview_1)** · No sign-in required

**[Try GameScope](https://gamescope-discovery.vercel.app)** · [Benchmark report](reports/gamescope.md) · [Architecture and setup](docs/gamescope.md) · [Product study](docs/product.md)

GameScope explores a separate Steam snapshot. Try a sample search and switch between five ranking methods. Simple keyword matching led on 24 curated queries. Selecting **Played together** shows a different way to discover games from shared play history.

[![GameScope discovery interface](reports/gamescope.png)](https://gamescope-discovery.vercel.app)

## Historical market analysis

A publisher looking at worldwide sales could easily miss how much the audience for a genre varies by market. In this December 2016 snapshot, role-playing games accounted for **27.4% of units sold in Japan**, compared with **7.5% in North America**. Japan’s share was higher across all three release periods.

I used Python, SQL and Tableau to explore where a publisher might test a localized product, how much weight to give reviews, and which well-reviewed games deserve a closer look.

[Executive brief](reports/executive.md) · [Statistical notebook](notebooks/reception.ipynb) · [Source and rights](reports/source.md) · [Dictionary](reports/dictionary.md) · [Quality report](reports/quality.json)

## Explore the four Tableau dashboards

[Download the Tableau workbook](tableau/Gaming%20Intelligence.twbx) · [Inspect the summary data and build instructions](tableau/public/) · [Validation notes](reports/tableau.md)

Try selecting **RPG** in the upper-left chart on the **02Markets** tab. The other charts narrow to that genre while keeping each region’s total as the denominator. Click the same bar again to bring the other genres back.

| [Overview](assets/overview.jpg) | [Regional markets](assets/markets.jpg) |
|---|---|
| ![Worldwide volume and typical release size](assets/overview.jpg) | ![Genre shares by market](assets/markets.jpg) |
| **[Consumer reception](assets/reception.jpg)** | **[Publisher strategy](assets/publishers.jpg)** |
| ![Ratings and review coverage](assets/reception.jpg) | ![Publisher exposure by genre and platform](assets/publishers.jpg) |

The workbook uses 12 genre summaries and 10 publisher summaries. The [source license](reports/source.md) is unknown, so individual games stay in the local analysis. For example, SQL query 08 returns individual leads locally while the Reception dashboard shows how many qualify in each genre.

## How regional demand changed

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
 F --> I[Genre and publisher summaries]
 C --> I
 I --> J[Packaged Tableau dashboards]
```

**Why split the data?** A game released on two platforms counts as two releases. Keeping regional sales in a separate table lets us compare four markets without counting each release’s worldwide sales four times.

### What made it into the study?

The source contains 16,719 records. After cleaning, **16,715 releases** remain, spanning **11,562 distinct title names** and **579 named publishers**. A title name is an imperfect proxy for a game because remakes can share a name.

<details>
<summary>How I handled duplicates, uncertain dates and sales totals</summary>

I excluded two unnamed records, an undated Sonic entry that overlapped a dated release, and the smaller of two Madden NFL 13 records for the same platform and year. This choice reduces the risk of double counting but may leave out some genuine sales.

I kept releases from different known years separate, even when their review scores matched. Four dates fell after the snapshot, so I treated their years as unknown. All 272 releases without reliable dates still contribute to overall sales, but they sit out comparisons that depend on release year.

The source reports 8,917.39 million units worldwide. Adding the 66,860 regional observations gives 8,913.15 million, a small discrepancy consistent with rounding. Regional shares use the regional totals throughout.

</details>

## How much weight should a publisher give reviews?

User scores were available for only **45.4%** of releases. Those games sold a median of 280,000 copies, compared with 110,000 for games without user scores. An analysis restricted to reviewed games would therefore give a skewed picture of the catalog.

To compare critics and players fairly, I first looked at the 7,015 releases where both groups had weighed in. Critic rankings tracked sales more closely, but reviews can come in after a game is already popular. These results cannot tell us how much an improved score would change sales.

### Which games deserve a second look?

I compared each release with the median seller in its own genre, platform and release year. That keeps a niche handheld title from being judged against a console blockbuster. A group needed at least ten releases, including the game being assessed.

A score of 80 out of 100 sits close to the top quarter of user ratings. I required at least 30 reviews to reduce the influence of a handful of players. Of the **129** high-scoring releases below their group median, **42** sold less than half that benchmark. I would start there and check distribution, discounts and time on sale before recommending a marketing test.

<details>
<summary>Statistical checks and limitations</summary>

The [association tables](reports/associations.csv) break out genres and platforms, with correlations shown for groups of at least 30 rated releases. Critic scores cover 48.7% of releases. Across available observations, Pearson’s r was 0.088 for users (95% interval 0.065–0.118) and 0.246 for critics (0.198–0.302).

For each of 1,000 bootstrap samples, I kept releases with the same title together so that ports of one game would travel together in the analysis. The percentile intervals use seed 418. Removing sales above the 99th percentile raised the correlations to 0.135 and 0.351. See [distributions](reports/distribution.csv) and [review availability](reports/selection.csv).

The four groups split at 80 points and at the sales median, with ties in the upper group. Releases without enough evidence remain unclassified. I tested [30 combinations of thresholds](reports/sensitivity.csv) to see how much the shortlist changed.

[Release periods](reports/periods.csv) group cumulative sales by launch year. Older releases had more time to sell, and the source omits information about promotions, installed devices and some sales channels. Current investment decisions would need fresh evidence.

</details>

## Reproduce locally

Use CPython 3.12 with curl and SQLite window functions. Run from repository root. The notebook can also run in a Jupyter kernel with the same dependencies.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-gamescope.txt
python src/acquire.py
python src/prepare.py
python src/query.py
python src/analyze.py
python src/figure.py
python src/workbook.py
python -m unittest discover -s tests -v
```

If Kaggle requires sign-in, download the [source ZIP](https://www.kaggle.com/datasets/rush4ratio/video-game-sales-with-ratings), extract the December 22 CSV as data/raw/games.csv and verify its SHA-256 against src/acquire.py. Each [SQL file](sql) writes a matching local CSV through query.py. To inspect one directly run `sqlite3 -header -column data/processed/games.db < sql/01_affinity.sql`. Never commit generated data.
