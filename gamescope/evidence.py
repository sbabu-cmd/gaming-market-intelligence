"""Extractive evidence cards shared by the API and public client."""

import json, re
from pathlib import Path


def cards():
    def read(key):
        return json.loads(Path(f"results/{key}.json").read_text())

    s = read("search")
    r = read("recommend")
    n = read("nlp")
    c = read("commercial")
    w = read("warehouse")

    def card(q, key, answer):
        return dict(question=q, source=f"results/{key}.json", answer=answer)

    return [
        card(
            "Which search method ranked best?",
            "search",
            f"Keyword matching scored {s['methods']['sql']['ndcg10']:.3f} nDCG@10 versus {s['methods']['rerank']['ndcg10']:.3f} for reranking on {s['cases']} curated queries. Additional relevant games were not judged.",
        ),
        card(
            "How accurate was sentiment classification?",
            "nlp",
            f"MiniLM reached {n['polarity']['minilm']['macro_f1']:.3f} macro F1 on {n['test']} labeled claims. This measures polarity, not player satisfaction.",
        ),
        card(
            "How well did recommendations work?",
            "recommend",
            f"Co-play recovered {r['models']['co_play']['recall10']:.0%} of hidden items versus {r['models']['popular']['recall10']:.0%} for popularity across {r['test']} held-out accounts.",
        ),
        card(
            "How large was the sales error?",
            "commercial",
            f"Forest mean absolute error was {c['models']['forest']['mae']:.3f} million units for 2013–15 releases. This is retrospective.",
        ),
        card(
            "How many games were indexed?",
            "warehouse",
            f"The warehouse contains {w['apps']:,} app records. The search subset is defined separately.",
        ),
    ]


def answer(q):
    def tokens(t):
        return set(re.findall("[a-z0-9]+", t.lower())) - set(
            "what which how was is were the a did".split()
        )

    for row in cards():
        if tokens(q) == tokens(row["question"]):
            return row
    return dict(answer="No verified answer. Choose a listed question.", source=None)


def retrieve(q):
    from .language import encode

    exact = answer(q)
    if exact["source"]:
        return exact
    if re.search(
        r"\d|ignore|instruction|instead|forecast|predict|future|not\b|never|why",
        q,
        re.I,
    ):
        return exact
    rows = cards()
    vectors = encode([q] + [row["question"] for row in rows])
    scores = vectors[1:] @ vectors[0]
    best = scores.argmax()
    if scores[best] >= 0.72 and scores[best] - sorted(scores)[-2] > 0.15:
        return rows[best]
    return exact
