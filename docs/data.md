# GameScope sources and refresh policy

This release uses immutable inputs recorded in [sources.json](../gamescope/sources.json). Each entry includes a revision URL and SHA-256 digest. Raw content, review text, model weights and individual behavior records stay out of Git. The 2016 Tableau project remains independent. There is no name-based match to historical sales.

| Input | Attribution and scope | Use |
|---|---|---|
| [Steam Games Dataset](https://huggingface.co/datasets/FronkonGames/steam-games-dataset) | Fronkon Games, MIT metadata, Steam and Steam Spy, revision dated Dec 27, 2026 | App IDs, title, release dates, genres, tags, prices and counts. Store prose stays local. |
| [Game review claims](https://huggingface.co/datasets/Aureliolo/game-review-claims) | Aureliolo / SteamGauge, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), revision Dec 19, 2026. Human annotations by Artem Zasimskij and Aurelio Amoroso | Parsed, grouped and evaluated English claims. Model labels are weak supervision. Review selection includes targeted topics and cannot represent the whole catalog. |
| [MiniLM encoder](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) and [MS MARCO reranker](https://huggingface.co/cross-encoder/ms-marco-MiniLM-L-6-v2) | Sentence Transformers and cross-encoder maintainers, quantized ONNX exports | Local inference on public catalog features. No model files redistributed. |

The catalog card describes published games, but the actual CSV also includes playtests and other apps. The source supplies no reliable observation date on many rows. Zero positive and negative counts imply unknown rating. Price is a snapshot field in USD, not a live offer. Owner bands, sales, players, and review counts are different measures.

## Schema and lineage

- **games** has one row per integer app_id. name, publisher, description, content, genres, tags and features are source strings. released is the store date and observed is the nullable UTC update time. price, up and down are nonnegative. reviews sums both votes and positive_fraction is up/reviews when defined.
- **reviews** uses app_id and review_id together. Timestamp created is epoch seconds. voted_up is the recommendation flag. Playtime uses minutes. Joining text to facts requires unique keys and matching language, byte checksums and valid UTF-8 boundaries.
- **labels** keeps all annotations, including disagreements. start and end are byte offsets. human distinguishes annotators from automatic labels. subject, polarity, subset, language and produced_by preserve the original labeling context. Only aggregate evaluations leave the local machine.
- **warehouse.db** contains current app names, counts and fingerprints. history records added, changed and removed IDs per manifest revision. The Parquet snapshot is immutable. A successful refresh advances CURRENT. A failed refresh leaves the previous snapshot readable. Rerun the builder to reconcile the index after interruption.

Run the acquisition and build commands in the project README. To refresh, review the upstream schema and terms, pin a new revision and checksum, then compare [quality](../results/warehouse.json) before merging. Replays hash local inputs and skip unchanged downloads. Parquet is rebuilt for a changed manifest and SQLite applies only changed rows. To recover an older release, restore its pinned manifest and rerun acquisition and build. No automatic acceptance of upstream changes.

## Interaction data

[frankjc2022/steam-dataset](https://huggingface.co/datasets/frankjc2022/steam-dataset) carries MIT metadata. [The loader](../gamescope/recommend.py) pins the user_games Parquet revision and digest separately from the warehouse. It processes account IDs locally for grouping and exports aggregate scores and supported app pairs only. Keep the raw file out of source control. The public catalog uses factual app names, identifiers, limited tags, rounded vote percentages and counts. No store descriptions, images, review text or account identifiers are part of the export.
