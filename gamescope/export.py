"""Publish a closed set of fields, never warehouse rows."""

from pathlib import Path
import json
from .search import selection, STORE
from .evidence import cards


def export():
    d = selection()
    neighbors = json.loads((STORE / "neighbors.json").read_text())
    games = [
        dict(
            id=int(r.app_id),
            title=r.name,
            tags=r.tags.split(",")[:8],
            reviews=int(r.reviews),
            positive=round(r.positive_fraction * 100),
            related=neighbors[str(r.app_id)],
        )
        for r in d.itertuples()
    ]
    methods = json.loads(Path("results/search.json").read_text())["methods"]
    examples = {k: {r["q"]: r["ids"] for r in v["queries"]} for k, v in methods.items()}
    Path("web/catalog.json").write_text(
        json.dumps(
            dict(games=games, cards=cards(), examples=examples),
            ensure_ascii=False,
            allow_nan=False,
        )
    )


if __name__ == "__main__":
    export()
