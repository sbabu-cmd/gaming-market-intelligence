"""User-disjoint offline library completion. Persist only supported item pairs."""

import json
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from scipy.sparse import csr_matrix
from sklearn.preprocessing import normalize
from sklearn.feature_extraction.text import TfidfVectorizer
from .acquire import ensure, RAW
from .search import selection, STORE, write_report


def score(ids, y):
    hits = y[np.arange(len(ids))[:, None], ids]
    return dict(
        recall10=hits.mean(axis=0).sum(),
        ndcg10=(hits / np.log2(np.arange(2, 12))).sum(axis=1).mean(),
        coverage=len(np.unique(ids)) / y.shape[1],
    )


def neighbors(x):
    z = normalize(x, axis=0)
    c = (x.T @ x).toarray()
    sim = (z.T @ z).toarray()
    sim[c < 10] = 0
    np.fill_diagonal(sim, 0)
    return sim


def main():
    ensure(
        "interactions.parquet",
        dict(
            url="https://huggingface.co/datasets/frankjc2022/steam-dataset/resolve/75694cc07a6cdc69f48f9c316ca1e3e38a3f0f89/data/v1/user_games.parquet",
            sha256="7369cb2b5077d2b568000f031c5b033db61fb69ce4f2e5373cfd34c4b92ea0cc",
        ),
    )
    games = selection()
    ids = games.app_id.to_numpy()
    chunks = []
    for b in pq.ParquetFile(RAW / "interactions.parquet").iter_batches(200000):
        d = b.to_pandas()
        chunks.append(
            d.loc[d.appid.isin(ids) & (d.playtime_forever >= 60), ["steamid", "appid"]]
        )
    d = pd.concat(chunks).drop_duplicates()
    x = csr_matrix(
        (
            np.ones(len(d), dtype="f"),
            (pd.factorize(d.steamid)[0], pd.Index(ids).get_indexer(d.appid)),
        ),
        shape=(d.steamid.nunique(), len(ids)),
    )
    rng = np.random.default_rng(17)
    x = x[rng.permutation(np.flatnonzero((x.getnnz(1) >= 5) & (x.getnnz(1) <= 2500)))]
    train = x[100:]
    a = x[:100].toarray()
    y = np.zeros_like(a)
    for i, row in enumerate(a):
        j = rng.choice(np.flatnonzero(row))
        row[j] = 0
        y[i, j] = 1
    sim = neighbors(train)
    links = {
        str(k): [int(ids[j]) for j in np.argsort(-s)[:10] if s[j] > 0]
        for k, s in zip(ids, sim)
    }
    (STORE / "neighbors.json").write_text(json.dumps(links))
    tags = TfidfVectorizer().fit_transform(games.tags)
    content = (tags @ tags.T).toarray().astype("f")
    pop = np.asarray(train.sum(0))[0]
    results = {}
    for key, v in [
        ("popular", np.tile(pop, (len(a), 1))),
        ("tags", a @ content),
        ("co_play", a @ sim),
        ("blend", a @ (sim + 0.2 * content)),
    ]:
        v[a > 0] = -np.inf
        rank = np.argsort(-v)[:, :10]
        p, q = np.triu_indices(10, 1)
        results[key] = dict(
            **score(rank, y),
            diversity=1 - content[rank[:, p], rank[:, q]].mean(),
            mean_support=pop[rank].mean(),
        )
    write_report(
        "recommend", dict(train=len(x.indptr) - 101, test=len(a), models=results)
    )


if __name__ == "__main__":
    main()
