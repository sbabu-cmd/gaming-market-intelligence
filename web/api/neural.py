"""Live inference over the same public titles and tags served to the client."""

from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse
from pathlib import Path
import json, re, math
from collections import Counter
import numpy as np
from inference.language import encode

root = Path(__file__).resolve().parents[1]
games = json.loads((root / "catalog.json").read_text())["games"]
vectors = np.load(root / "inference/vectors.npy", allow_pickle=False)
texts = [g["title"] + ". " + ", ".join(g["tags"]) for g in games]


def words(text):
    return re.findall(r"[^\W_]+", text.lower())


terms = [Counter(words(t)) for t in texts]
df = Counter(w for d in terms for w in d)
avg = sum(d.total() for d in terms) / len(terms)


def rank(q, mode):
    dense = vectors @ encode([q])[0]
    order = np.argsort(-dense, kind="stable")
    if mode != "dense":
        keys = set(words(q))
        weights = {w: math.log((len(terms) + 1) / (df[w] + 0.5)) for w in keys}
        lex = np.array(
            [
                sum(
                    weights[w] * d[w] * 2.2 / (d[w] + 0.3 + 0.9 * d.total() / avg)
                    for w in keys
                    if w in d
                )
                for d in terms
            ]
        )
        fused = np.zeros(len(terms))
        for ranking in (
            order,
            np.argsort(-lex, kind="stable")[: np.count_nonzero(lex)],
        ):
            top = ranking[:100]
            fused[top] += 1 / (61 + np.arange(len(top)))
        order = np.argsort(-fused, kind="stable")
    if mode == "rerank":
        candidates = order[:20]
        scores = encode([(q, texts[i]) for i in candidates], pairs=True)
        order = candidates[np.argsort(-scores)]
    return dict(method="live " + mode, ids=[games[i]["id"] for i in order[:10]])


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        args = parse_qs(urlparse(self.path).query)
        q = args.get("q", [""])[0].strip()
        mode = args.get("mode", [""])[0]
        if not 1 <= len(q) <= 160 or mode not in ("dense", "hybrid", "rerank"):
            self.send_error(400)
            return
        body = json.dumps(rank(q, mode)).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)
