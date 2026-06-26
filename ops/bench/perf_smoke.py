from __future__ import annotations

import json
import os
import statistics
import time
import urllib.request


def _request(url: str, headers: dict[str, str]) -> tuple[int, bytes, float]:
    req = urllib.request.Request(url, headers=headers)
    started = time.perf_counter()
    with urllib.request.urlopen(req, timeout=15) as response:
        body = response.read()
        latency_ms = (time.perf_counter() - started) * 1000
        return response.status, body, latency_ms


def main() -> None:
    base_url = os.environ.get("KYLIN_BENCH_BASE_URL", "http://127.0.0.1:18006")
    token = os.environ["KYLIN_BENCH_TOKEN"]
    headers = {"Authorization": f"Bearer {token}"}

    samples: dict[str, list[float]] = {"healthz_ms": [], "tools_ms": []}
    for _ in range(5):
        status, _, latency = _request(f"{base_url}/api/healthz", {})
        if status != 200:
            raise SystemExit(f"healthz failed with {status}")
        samples["healthz_ms"].append(latency)

    for _ in range(5):
        status, body, latency = _request(f"{base_url}/api/tools", headers)
        if status != 200:
            raise SystemExit(f"tools failed with {status}")
        payload = json.loads(body.decode("utf-8"))
        if not isinstance(payload, list) or not payload:
            raise SystemExit("tools payload is empty")
        samples["tools_ms"].append(latency)

    summary = {
        metric: {
            "min_ms": round(min(values), 2),
            "max_ms": round(max(values), 2),
            "avg_ms": round(statistics.mean(values), 2),
        }
        for metric, values in samples.items()
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
