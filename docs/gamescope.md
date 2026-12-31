# Run GameScope

[Public app](https://gamescope-discovery.vercel.app) · [Results](../reports/gamescope.md) · [Data](data.md) · [Product brief](product.md)

```mermaid
flowchart LR
  Steam[Steam catalog] --> W[Versioned Parquet + SQLite]
  Claims[Annotated claims] --> W
  W --> R[Search and language models]
  Libraries[Private interaction matrix] --> C[Supported item pairs]
  Sales[2016 releases] --> E[Sales evaluation]
  E --> F[Evidence cards]
  R --> F
  R --> A[Local FastAPI]
  C --> P[Public catalog]
  F --> P
  P --> V[Vercel search and discovery]
```

The web app can compare model results without publishing the player histories, review passages or model files that produced them. The historical Tableau workbook stays independent.

## Try the three modes

- **Public app.** All five modes rank sample and custom queries live using titles and up to eight tags. Dense search embeds your query against 3,000 precomputed vectors. Hybrid merges the first 100 semantic and BM25 results using reciprocal rank fusion. Reranking scores the top 20 candidates with a cross-encoder. If the API is unavailable, the app labels local title and tag matches. Search terms reach the host and may appear in request logs. Avoid personal information. Study events and saved IDs stay in browser storage.
- **Static copy.** Serve the web directory with a static host for local title and tag filtering, co-play and fixed evidence cards. The client attempts FastAPI on localhost and falls back if unavailable.
- **Full local API.** The steps below enable dynamic embedding search, reranking and semantic retrieval over five cited answers on localhost. An ambiguous match can abstain. Check the returned question before using an answer. No generative model is used.

## Reproduce from the repository root

Use Python 3.12, curl and Node 22.12 or newer. Allow several GB for local data and memory. Review [source terms](data.md) before downloading. Run the historical acquisition and preparation steps only if the local releases file is missing.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-gamescope.txt
python -m gamescope.gates
node --test tests/*.test.mjs
python src/acquire.py
python src/prepare.py
python -m gamescope.acquire
python -m gamescope.warehouse
python -m gamescope.sentiment
python -m gamescope.search
python -m gamescope.recommend
python -m gamescope.commercial
python -m gamescope.export
uvicorn gamescope.api:app --host 127.0.0.1 --port 8137
```

Open [the local app](http://127.0.0.1:8137) or [API docs](http://127.0.0.1:8137/docs). In another activated shell run `python tests/load_api.py` for a local smoke test with four clients. [Recorded timings](../results/load.json) cover 60 warm queries across SQL, BM25 and hybrid. They cannot establish hosted capacity. The full historical test suite also needs the original project’s prepared files.

## Release and recovery

1. Run the [CI checks](../.github/workflows/gamescope.yml) on a clean checkout. Weekly runs inspect committed artifacts. They do not fetch new player data or monitor uptime.
2. After a refresh compare missing tags, join coverage, app counts, per-query changes and licensing with the previous version. The gates reject volume shifts over 10%, review match below 95%, missing tags over 50%, keyword nDCG below .50 or an altered Tableau checksum. Timing changes normally change the file hashes.
3. Review the diff before running `python -m gamescope.gates --record`. Then run `python -m gamescope.gates`, the Python tests and Node tests. Commit the manifest with the reviewed artifacts.
4. Run `python -m gamescope.stage /tmp/gamescope-release` with a fresh staging directory after acquisition. It copies the public client, server functions, pinned models and tokenizers, then builds the public vector index. Deploy that directory to the linked gamescope-discovery Vercel project. Run `node tests/live.mjs` to verify all neural modes and server asset restrictions. Check the catalog, a sample and [a live search](https://gamescope-discovery.vercel.app/api/search?q=Portal&mode=bm25) without login. For a regression, promote the last verified deployment and revert the affected change in Git. For the local service, check out the prior revision in a separate worktree, rebuild its pinned inputs and indexes and verify /health before switching back.
