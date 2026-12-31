# GameScope • What does the extra model buy?

**Start with keyword search and show a separate “played together” path.** Keyword search put known games near the top more often than the neural alternatives in this small benchmark. Co-play broadened the set of games shown, although its advantage in recovering hidden games was just two accounts.

## Search

I compared five rankers on the same 3,000 heavily reviewed, tagged apps. The [24 queries](../benchmarks/intents.json) have handpicked targets. A good answer outside that list receives no credit, and the queries were written with particular games in mind. These numbers describe known-item retrieval. They cannot tell us whether players enjoy the recommendations.

| Method | nDCG at 10 | Warm p95 in ms |
|---|---:|---:|
| SQL substring counts | .570 | 19.46 |
| BM25 | .431 | .23 |
| MiniLM embeddings | .297 | 1.98 |
| Reciprocal rank fusion | .384 | 2.26 |
| Cross-encoder reranking | .509 | 236.67 |

nDCG gives more credit when a known target appears earlier. The paired query bootstrap interval for fusion minus BM25 ran from −.187 to +.080. A larger independently judged query set is the next test. Timing covers one warm pass on Apple silicon and excludes network time. See [per-query results](../results/search.json). The online API searches a shorter public title and tag index. The public app now ranks every query live. Its smaller index can produce different rankings from the offline benchmark.

## Recommendations

The [interaction source](https://huggingface.co/datasets/frankjc2022/steam-dataset) contains 11,285,290 rows but only 786 distinct accounts. These unusually large libraries limit generalization. Keep pairs with at least 60 minutes and accounts with 5–2,500 qualifying games in the catalog. Train on 686 accounts and hide one random item for each of 100 other accounts. Exclude visible items from results.

| Method | Hits in 100 | nDCG at 10 | Catalog coverage |
|---|---:|---:|---:|
| Popularity | 24 | .144 | 11.0% |
| Tag similarity | 1 | .004 | 4.4% |
| Co-play cosine | 26 | .185 | 14.3% |
| Co-play plus tags | 23 | .184 | 13.7% |

[Full results](../results/recommend.json) include within-list tag diversity. This tests completing a library with history available. It does not predict the next purchase. The app starts new visitors with review volume and shows single-game neighbors only for pairs supported by ten or more training accounts.

## Consumer language

Out of 25,134 reviews, 24,334 matched a catalog ID. The source covers only 69 apps. After separating human reviews and filtering ambiguous or repeated passages, the weak training pool held 32,757 English claims. Both classifiers used the same 6,000 sampled examples. TF-IDF learned its vocabulary from the training pool. Evaluation used 315 consistent human claims across 170 reviews.

Macro F1 gives each class equal weight. MiniLM scored .618 for polarity and .484 for subject versus .612 and .442 with TF-IDF. Human agreement was also lower on subject (κ .587) than polarity (.715). Grouping claims by review would be necessary for uncertainty estimates. The [confusion matrices and class scores](../results/nlp.json) support error analysis. Avoid attributing these scores to every game in the catalog.

## Commercial feasibility

The [historical analysis](../results/commercial.json) uses the separate 2016 snapshot. Exclude missing years and hold titles out across training before 2010, calibration in 2010–12 and evaluation in 2013–15. That leaves 11,020, 2,939 and 1,731 release rows. Only genre, platform and publisher inform the models.

Mean absolute error fell from 506,000 units for the training median to 494,000 for ridge and 489,000 for the forest. A nominal 90% interval calibrated on earlier absolute residuals covered only 86.2% for the forest. Later titles had less time to sell. Before using this for launch planning, collect equal-horizon sales and verify which attributes were known at launch.

## What remains unknown

The [pilot and experiment plan](../docs/product.md) describes how to test usefulness. Offline measurements do not demonstrate conversion, retention or revenue impact. [Reproduction and operations](../docs/gamescope.md) cover snapshots, application modes, checks and rollback.
