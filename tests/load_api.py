"""Start uvicorn on port 8137 before running this local smoke test."""

import concurrent.futures as cf
import time, json
import httpx, numpy as np
from pathlib import Path


def main():
    with httpx.Client(base_url="http://127.0.0.1:8137", timeout=15) as client:

        def request(i):
            start = time.perf_counter()
            response = client.get(
                "/search",
                params={"q": "puzzle", "mode": ["sql", "bm25", "hybrid"][i % 3]},
            )
            response.raise_for_status()
            assert response.json()["ids"]
            return (time.perf_counter() - start) * 1000

        for i in range(3):
            request(i)
        with cf.ThreadPoolExecutor(4) as pool:
            ms = list(pool.map(request, range(60)))
        Path("results/load.json").write_text(
            json.dumps(
                dict(
                    workers=4,
                    requests=len(ms),
                    p50_ms=np.median(ms),
                    p95_ms=np.percentile(ms, 95),
                ),
                indent=2,
            )
            + "\n"
        )


if __name__ == "__main__":
    main()
