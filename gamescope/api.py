from functools import lru_cache
from typing import Literal
from fastapi import FastAPI, Query
from fastapi.staticfiles import StaticFiles
from .search import Search
from .evidence import retrieve, answer

app = FastAPI(title="GameScope")


@lru_cache(maxsize=1)
def engine():
    return Search()


@app.get("/health")
def health():
    return {"games": len(engine().data), "indexed": engine().vectors is not None}


@app.get("/search")
def search(
    q: str = Query(min_length=1, max_length=160),
    mode: Literal["sql", "bm25", "dense", "hybrid", "rerank"] = "sql",
):
    s = engine()
    if s.vectors is None and mode != "sql":
        mode = "bm25"
    try:
        ids = s.rank(q, mode)
    except (RuntimeError, OSError, ValueError):
        mode = "bm25"
        ids = s.rank(q, mode)
    return dict(method=mode, ids=s.data.app_id.iloc[ids].tolist())


@app.get("/ask")
def ask(q: str = Query(min_length=1, max_length=160)):
    try:
        return retrieve(q)
    except (RuntimeError, OSError, ValueError):
        return answer(q)


app.mount("/", StaticFiles(directory="web", html=True))
