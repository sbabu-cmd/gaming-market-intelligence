"""In-memory lexical retrieval, MiniLM embeddings, rank fusion and optional reranking."""

import json, re, time, platform
from pathlib import Path
import numpy as np
from sklearn.feature_extraction.text import CountVectorizer
from .warehouse import read, STORE, write_report
from .language import encode


def selection():
    d = read("games")
    omit = d.content.str.contains("[13]") | d.name.str.contains(
        r"(?i)playtest|wallpaper engine|dedicated server"
    )
    return (
        d[d.tags.ne("") & d.name.ne("") & ~omit]
        .sort_values(["reviews", "app_id"], ascending=[False, True])
        .head(3000)
        .reset_index(drop=True)
    )


def docs(d):
    return [
        f"{r.name}. {r.tags.replace(',', ', ')}. {r.genres}. {re.sub('<[^>]+>', ' ', r.description)[:280]}"
        for r in d.itertuples()
    ]


def build():
    d = selection()
    vectors = encode(docs(d))
    np.savez_compressed(STORE / "index.npz", ids=d.app_id.to_numpy(), vectors=vectors)


def top(scores, k=10):
    return np.argsort(-scores, kind="stable")[:k]


def fuse(a, b):
    def rr(v):
        ranks = np.zeros(len(v))
        order = top(v, 100)
        ranks[order] = 1 / (61 + np.arange(len(order)))
        return ranks

    return (rr(a) if a.max() > 0 else 0) + rr(b)


class Search:
    def __init__(self):
        self.data = selection()
        self.docs = docs(self.data)
        import sqlite3

        self.db = sqlite3.connect(":memory:", check_same_thread=False)
        self.db.execute("CREATE TABLE docs(body TEXT)")
        self.db.executemany(
            "INSERT INTO docs VALUES (?)", [(s.lower(),) for s in self.docs]
        )
        self.cv = CountVectorizer(stop_words="english")
        counts = self.cv.fit_transform(self.docs).astype(float)
        length = counts.sum(axis=1).A1
        df = (counts > 0).sum(axis=0).A1
        self.idf = np.log1p((len(length) - df + 0.5) / (df + 0.5))
        denom = 1.2 * (0.25 + 0.75 * length / length.mean())
        counts.data = (
            2.2 * counts.data / (counts.data + np.repeat(denom, np.diff(counts.indptr)))
        )
        self.bm = counts.tocsc()
        self.vectors = None
        path = STORE / "index.npz"
        if path.exists():
            with np.load(path) as idx:
                if np.array_equal(idx["ids"], self.data.app_id):
                    self.vectors = idx["vectors"]

    def rank(self, q, mode):
        if mode == "sql":
            tokens = set(re.findall(r"\w+", q.lower()))
            expr = "+".join(["(instr(body,?)>0)"] * len(tokens)) or "0"
            values = np.array(
                [
                    x[0]
                    for x in self.db.execute(
                        f"SELECT {expr} FROM docs ORDER BY rowid", tuple(tokens)
                    )
                ]
            )
            return top(values) if values.any() else np.array([], dtype=int)
        indices = self.cv.transform([q]).indices
        sparse = self.bm[:, indices] @ self.idf[indices]
        if mode == "bm25" or self.vectors is None:
            return top(sparse) if sparse.max() > 0 else np.array([], dtype=int)
        dense = self.vectors @ encode([q])[0]
        if mode == "dense":
            return top(dense)
        merged = fuse(sparse, dense)
        if mode == "hybrid":
            return top(merged)
        if mode != "rerank":
            raise ValueError("Unknown mode")
        candidates = top(merged, 20)
        scores = encode([(q, self.docs[i]) for i in candidates], pairs=True)
        return candidates[top(scores)]


def measure(ids, gold):
    hits = np.array([float(i in gold) for i in ids])
    dcg = lambda v: float(np.sum(v / np.log2(np.arange(len(v)) + 2)))
    return [
        hits.sum() / 10,
        hits.sum() / len(gold),
        dcg(hits) / dcg(np.ones(len(gold))),
        1 / (1 + hits.argmax()) if hits.any() else 0.0,
    ]


def benchmark():
    search = Search()
    assert search.vectors is not None
    cases = json.loads(Path("benchmarks/intents.json").read_text())
    summary = {}
    for mode in ["sql", "bm25", "dense", "hybrid", "rerank"]:
        rows = []
        search.rank("warm up", mode)
        for q, gold in cases:
            assert set(gold) <= set(search.data.app_id)
            start = time.perf_counter()
            ix = search.rank(q, mode)
            ms = 1000 * (time.perf_counter() - start)
            ids = search.data.app_id.iloc[ix].tolist()
            rows.append(dict(q=q, ids=ids, ms=ms, scores=measure(ids, gold)))
        result = dict(
            zip(
                ["precision10", "recall10", "ndcg10", "mrr10"],
                np.mean([r["scores"] for r in rows], axis=0),
            )
        )
        result.update(
            p50_ms=np.median([r["ms"] for r in rows]),
            p95_ms=np.percentile([r["ms"] for r in rows], 95),
            queries=rows,
        )
        summary[mode] = result
        print(mode, result["ndcg10"], result["p95_ms"], flush=True)
    delta = np.array([r["scores"][2] for r in summary["hybrid"]["queries"]]) - np.array(
        [r["scores"][2] for r in summary["bm25"]["queries"]]
    )
    boot = np.random.default_rng(29).choice(delta, (5000, len(delta))).mean(axis=1)
    write_report(
        "search",
        dict(
            platform=platform.system() + " " + platform.machine(),
            n=len(search.data),
            cases=len(cases),
            methods=summary,
            hybrid_minus_bm25=dict(
                mean=delta.mean(), interval=np.quantile(boot, [0.025, 0.975]).tolist()
            ),
        ),
    )


if __name__ == "__main__":
    build()
    benchmark()
