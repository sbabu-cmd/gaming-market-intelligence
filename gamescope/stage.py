"""Stage allowlisted public files and a title/tag-only vector index for Vercel."""

from pathlib import Path
import json, shutil, sys
import numpy as np
from .acquire import ensure, RAW, SOURCES
from .language import encode


def stage(target):
    dest = Path(target)
    lib = dest / "inference"
    lib.mkdir(parents=True, exist_ok=True)
    for name in [
        "index.html",
        "app.mjs",
        "style.css",
        "study.mjs",
        "catalog.json",
        "api/search.mjs",
        "api/neural.py",
        "requirements.txt",
        "vercel.json",
    ]:
        p = dest / name
        p.parent.mkdir(exist_ok=True)
        shutil.copyfile(Path("web") / name, p)
    for name, entry in json.loads(SOURCES.read_text()).items():
        if name.startswith(("sentence-transformers.", "cross-encoder.")):
            ensure(name, entry)
            shutil.copyfile(RAW / name, lib / name)
    shutil.copyfile("gamescope/language.py", lib / "language.py")
    (lib / "__init__.py").touch()
    (lib / "acquire.py").write_text(
        "from pathlib import Path\nRAW=Path(__file__).parent\n"
    )
    games = json.loads((dest / "catalog.json").read_text())["games"]
    texts = [g["title"] + ". " + ", ".join(g["tags"]) for g in games]
    np.save(lib / "vectors.npy", encode(texts))


if __name__ == "__main__":
    stage(sys.argv[1])
