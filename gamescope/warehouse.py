"""Immutable Parquet snapshots plus a transactional current catalog."""

from pathlib import Path
import hashlib, json, os, sqlite3, tempfile
import pandas as pd
from .acquire import RAW, acquire

STORE = Path("data/processed/gs")
REPORT = Path("results")
KEY = ["app_id", "review_id"]
SPAN = KEY + ["start", "end"]
FIELDS = {
    "AppID": "app_id",
    "Name": "name",
    "Genres": "genres",
    "Tags": "tags",
    "Categories": "features",
    "Positive": "up",
    "Negative": "down",
    "Publishers": "publisher",
    "Release date": "released",
    "Last updated": "observed",
    "Price": "price",
    "About the game": "description",
    "Content descriptors": "content",
}


def read(table):
    return pd.read_parquet(
        STORE / (STORE / "CURRENT").read_text() / (table + ".parquet")
    )


def write_report(name, data):
    REPORT.mkdir(exist_ok=True)
    (REPORT / (name + ".json")).write_text(
        json.dumps(data, indent=2, allow_nan=False, default=lambda x: x.item()) + "\n"
    )


def catalog(file):
    d = pd.read_csv(
        file, usecols=list(FIELDS), keep_default_na=False, low_memory=False
    ).rename(columns=FIELDS)
    d = d[list(FIELDS.values())]
    for c in ("app_id", "up", "down", "price"):
        d[c] = pd.to_numeric(d[c], errors="raise")
        if not d[c].between(0, 1e10).all():
            raise ValueError(c)
    if d.app_id.duplicated().any() or d.app_id.min() < 1:
        raise ValueError("unsafe key")
    d["released"] = pd.to_datetime(d.released, format="%b %d, %Y", errors="coerce")
    d["observed"] = pd.to_datetime(d.observed, utc=True, errors="coerce")
    d["reviews"] = d.up + d.down
    d["positive_fraction"] = d.up / d.reviews.where(d.reviews > 0)
    return d


def annotations(folder):
    def load(n):
        return pd.read_json(
            folder / (n + ".jsonl"),
            lines=True,
            dtype={"review_id": str},
            convert_dates=False,
        )

    facts = load("review-facts")
    text = load("review-text")
    reviews = facts.merge(text, on=KEY + ["language"], validate="1:1")
    if len(reviews) != len(facts) or len(text) != len(facts):
        raise ValueError("unmatched reviews")
    lookup = {}
    for r in reviews.itertuples():
        raw = r.text.encode()
        if hashlib.sha256(raw).hexdigest() != r.text_sha256:
            raise ValueError("invalid review")
        lookup[r.app_id, r.review_id] = raw
    labels = []
    for n in ("claims", "gold"):
        a = load(n)
        a["human"] = n == "gold"
        spans = []
        for r in a.itertuples():
            raw = lookup[r.app_id, r.review_id]
            if not 0 <= r.start < r.end <= len(raw):
                raise ValueError("bad span")
            spans.append(raw[r.start : r.end].decode())
        a["claim"] = spans
        labels.append(
            a[
                SPAN
                + [
                    "claim",
                    "human",
                    "produced_by",
                    "subject",
                    "polarity",
                    "language",
                    "subset",
                ]
            ]
        )
    return reviews[
        KEY + ["created", "voted_up", "language", "playtime_at_review_minutes"]
    ], pd.concat(labels, ignore_index=True)


def update(db, d, version):
    db.execute(
        "CREATE TABLE IF NOT EXISTS catalog(app_id INTEGER PRIMARY KEY,name TEXT, reviews INTEGER, fingerprint TEXT)"
    )
    db.execute(
        "CREATE TABLE IF NOT EXISTS history(version TEXT,app_id INTEGER,kind TEXT)"
    )
    db.execute(
        "CREATE TEMP TABLE incoming(app_id INTEGER PRIMARY KEY,name TEXT,reviews INTEGER,fingerprint TEXT)"
    )
    hashes = pd.util.hash_pandas_object(d, index=False).astype(str)
    db.executemany(
        "INSERT INTO incoming VALUES(?,?,?,?)", zip(d.app_id, d.name, d.reviews, hashes)
    )
    db.execute(
        """INSERT INTO history SELECT ?,i.app_id,case when c.app_id is null then 'added' else 'changed' end
    from incoming i left join catalog c using(app_id) where c.fingerprint is not i.fingerprint""",
        (version,),
    )
    db.execute(
        "INSERT INTO history SELECT ?,app_id,'removed' from catalog where app_id not in (select app_id from incoming)",
        (version,),
    )
    db.execute("delete from catalog where app_id not in (select app_id from incoming)")
    db.execute("""insert into catalog select * from incoming where true on conflict(app_id) do update
    set fingerprint=excluded.fingerprint,name=excluded.name,reviews=excluded.reviews
    where excluded.fingerprint<>catalog.fingerprint""")
    db.execute("DROP TABLE incoming")


def build():
    version = acquire(verify=True)[:16] + "-v1"
    STORE.mkdir(parents=True, exist_ok=True)
    dest = STORE / version
    if not dest.exists():
        d = catalog(RAW / "games.csv")
        reviews, labels = annotations(RAW)
        matched = reviews.app_id.isin(d.app_id)
        audit = dict(
            snapshot=version,
            apps=len(d),
            missing={c: int((d[c].isna() | d[c].eq("")).sum()) for c in d},
            reviews=len(reviews),
            matched_reviews=int(matched.sum()),
            match_rate=matched.mean(),
            review_apps=reviews.app_id.nunique(),
            matched_apps=reviews[matched].app_id.nunique(),
            model_labels=int((~labels.human).sum()),
            human_labels=int(labels.human.sum()),
            repeated_model_spans=int(labels[~labels.human].duplicated(SPAN).sum()),
        )
        with tempfile.TemporaryDirectory(dir=STORE) as temp:
            stage = Path(temp) / "snapshot"
            stage.mkdir()
            for name, frame in [("games", d), ("reviews", reviews), ("labels", labels)]:
                frame.to_parquet(stage / (name + ".parquet"), index=False)
            (stage / "quality.json").write_text(
                json.dumps(audit, indent=2, default=lambda v: v.item()) + "\n"
            )
            stage.rename(dest)
    with sqlite3.connect(STORE / "warehouse.db") as db:
        db.execute("BEGIN IMMEDIATE")
        update(db, pd.read_parquet(dest / "games.parquet"), version)
        (STORE / "NEXT").write_text(version)
        db.commit()
        os.replace(STORE / "NEXT", STORE / "CURRENT")
    write_report("warehouse", json.loads((dest / "quality.json").read_text()))


if __name__ == "__main__":
    build()
