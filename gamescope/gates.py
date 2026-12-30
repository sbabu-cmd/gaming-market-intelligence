"""Check snapshot drift and provenance without fetching raw user data."""

from pathlib import Path
import json, sys
from .acquire import digest
from .evidence import cards


def check(w):
    failures = []
    if abs(w["apps"] / 157332 - 1) > 0.1:
        failures.append("volume")
    if w["match_rate"] < 0.95:
        failures.append("review join")
    if w["missing"]["tags"] / w["apps"] > 0.5:
        failures.append("tags")
    return failures


def run(record=False):
    def read(name):
        return json.loads(Path(name).read_text())

    failures = check(read("results/warehouse.json"))
    if read("results/search.json")["methods"]["sql"]["ndcg10"] < 0.5:
        failures.append("known targets")
    if read("web/catalog.json")["cards"] != cards():
        failures.append("stale evidence")
    if (
        digest(Path("tableau/Gaming Intelligence.twbx"))
        != "c331c7e769e2b8d383865803b025c1735c3f20305d08a60292de524cb7ca25cc"
    ):
        failures.append("dashboard changed")
    if failures:
        raise ValueError(failures)
    files = sorted(
        [
            *Path("results").glob("*.json"),
            *Path("web").rglob("*"),
            Path("gamescope/sources.json"),
            Path("benchmarks/intents.json"),
        ]
    )
    manifest = {str(p): digest(p) for p in files if p.is_file()}
    registry = Path("benchmarks/release.json")
    if record:
        registry.write_text(json.dumps(manifest, indent=2) + "\n")
    elif read(registry) != manifest:
        raise ValueError("Review changed release artifacts")


if __name__ == "__main__":
    run("--record" in sys.argv)
