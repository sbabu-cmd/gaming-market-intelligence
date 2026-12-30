"""Download pinned public files without replacing known-good inputs on failure."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

RAW = Path("data/raw/gs")
SOURCES = Path(__file__).with_name("sources.json")


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def ensure(name, entry, verify=False):
    dst = RAW / name
    if dst.exists() and digest(dst) == entry["sha256"]:
        return
    if verify:
        raise ValueError(f"Missing or modified input: {name}")
    with tempfile.NamedTemporaryFile(dir=RAW, delete=False) as f:
        temp = Path(f.name)
    try:
        subprocess.run(
            [
                "curl",
                "-fLsS",
                "--retry",
                "3",
                "--proto",
                "=https",
                "--proto-redir",
                "=https",
                entry["url"],
                "-o",
                str(temp),
            ],
            check=True,
        )
        if digest(temp) != entry["sha256"]:
            raise ValueError(f"Checksum mismatch: {name}")
        temp.replace(dst)
    finally:
        temp.unlink(missing_ok=True)


def acquire(verify=False):
    RAW.mkdir(exist_ok=True, parents=True)
    for name, entry in json.loads(SOURCES.read_text()).items():
        ensure(name, entry, verify)
    return digest(SOURCES)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    print(acquire(parser.parse_args().verify))
