"""Time fit and predict for each model on one new-site split.

Every model trains on the 617 patients outside Cleveland, then scores one Cleveland
patient and all 303. CatBoost runs on the CPU, the others on the Mac GPU. The post
reports the fastest of 20 calls, after warm-up calls that load the weights: other
programs can only slow a call down. The median and the slowest call are stored too,
with the CPU's idle share before and after. Three packages can also process the
context once, at fit, and reuse it: those runs are stored as "mps cached".

Usage: python latency.py [<model> ...]
"""

import json
import re
import statistics
import subprocess
import sys
import time
import warnings
from pathlib import Path

from benchmark import machine
from heart import FEATURES, load
from models import FOUNDATION, make, proba

warnings.filterwarnings("ignore")
CACHE = Path(__file__).resolve().parents[1] / "cache"
WARM_UP = 3
REPEATS = 20
QUIET = 75  # percent idle
CACHED = {
    "TabPFN": {"fit_mode": "fit_with_cache"},
    "TabPFN-2": {"fit_mode": "fit_with_cache"},
    "TabICL": {"kv_cache": True},
    "Causilo": {"use_kv_cache": True},
}


def idle(tries=6):
    """Wait up to `tries` * 4 seconds for a quiet CPU; return its idle percentage."""
    for _ in range(tries):
        top = subprocess.run(
            ["top", "-l", "2", "-n", "0", "-s", "4"], capture_output=True, text=True
        )
        share = float(re.findall(r"([\d.]+)% idle", top.stdout)[-1])
        if share >= QUIET:
            break
    return share


def clock(action):
    """Return the median and range of an action's run time, in milliseconds."""
    for _ in range(WARM_UP):
        action()
    times = []
    for _ in range(REPEATS):
        start = time.perf_counter()
        action()
        times.append(1000 * (time.perf_counter() - start))
    return {
        "median": round(statistics.median(times), 2),
        "min": round(min(times), 2),
        "max": round(max(times), 2),
    }


def main():
    """Time each requested model."""
    names = sys.argv[1:] or ["CatBoost", *FOUNDATION]
    patients = load()
    here = (patients.hospital == "Cleveland").to_numpy()
    X, y = patients[FEATURES].to_numpy("float32"), patients.sick.to_numpy()
    path = CACHE / "latency.json"
    results = json.loads(path.read_text()) if path.exists() else {}
    for name in names:
        runs = [("cpu" if name == "CatBoost" else "mps", {})]
        if name in CACHED:
            runs.append(("mps cached", CACHED[name]))
        for label, options in runs:
            model = make(name, 0, label.split()[0], **options)
            before = idle()
            entry = {
                "fit_ms": clock(lambda m=model: m.fit(X[~here], y[~here])),
                "one_ms": clock(lambda m=model: proba(m, X[here][:1])),
                "all_ms": clock(lambda m=model: proba(m, X[here])),
                "cpu_idle_before": before,
            }
            entry["cpu_idle_after"] = idle(1)
            results.setdefault(name, {})[label] = entry
            print(name, label, entry, flush=True)
            results["machine"] = machine()
            path.write_text(json.dumps(results, indent=1) + "\n")


if __name__ == "__main__":
    main()
