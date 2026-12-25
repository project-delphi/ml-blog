"""Predict heart disease for 920 patients under two splits, and cache every prediction.

The protocol was fixed before any foundation model had been scored:

- new site: train on three sites, predict the fourth;
- random: shuffle all patients into four folds of the same four sizes, so both
  designs train on equally many patients and score the same 920;
- ten repeats, each with its own shuffle and model seed;
- foundation models at package defaults, CatBoost at defaults and tuned;
- tuning minimises log loss over inner folds cut the same way as the outer ones.

Usage: python benchmark.py <device> <model> [<model> ...]
"""

import itertools
import json
import os
import platform
import subprocess
import sys
import time
import warnings
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas as pd
from heart import FEATURES, HOSPITALS, load
from models import FOUNDATION, make, proba

warnings.filterwarnings("ignore")
CACHE = Path(__file__).resolve().parents[1] / "cache"
REPEATS = 10
TREES = 1000
EVERY = 20
GRID = [
    {"depth": depth, "learning_rate": rate, "l2_leaf_reg": penalty}
    for depth, rate, penalty in itertools.product((2, 4, 6), (0.03, 0.1), (3, 30))
]


def cut(rows, sizes, rng=None):
    """Cut rows into blocks of the given sizes, shuffling first if given an rng."""
    rows = rows if rng is None else rng.permutation(rows)
    return np.split(rows, np.cumsum(sizes)[:-1])


def folds(sizes, rng=None):
    """Yield (train, test, inner folds of train) for each of the four blocks."""
    blocks = cut(np.arange(sum(sizes)), sizes, rng)
    for i, test in enumerate(blocks):
        train = np.concatenate([b for j, b in enumerate(blocks) if j != i])
        inner = [size for j, size in enumerate(sizes) if j != i]
        yield train, test, cut(train, inner, rng)


def log_loss(y, p):
    """Return each patient's log loss."""
    p = np.clip(p, 1e-15, 1 - 1e-15)
    return -np.where(y == 1, np.log(p), np.log1p(-p))


def tune(X, y, train, inner):
    """Return the CatBoost settings with the lowest log loss over the inner folds."""
    stages = range(EVERY, TREES + 1, EVERY)
    best = (np.inf, None)
    for settings in GRID:
        total = np.zeros(len(stages))
        for held_out in inner:
            fit_on = np.setdiff1d(train, held_out)
            model = make("CatBoost", 0, iterations=TREES, **settings)
            model.fit(X[fit_on], y[fit_on])
            staged = model.staged_predict_proba(X[held_out], eval_period=EVERY)
            total += [log_loss(y[held_out], p[:, 1]).sum() for p in staged]
        score = total.min() / len(train)
        if score < best[0]:
            trees = stages[int(total.argmin())]
            best = (score, {**settings, "iterations": trees})
    return best[1]


def run(name, device, X, y, sizes):
    """Return one row per model, design, repeat and patient."""
    rows, chosen = [], []
    tuned = name == "CatBoost tuned"
    for design in ("new site", "random"):
        settings = {}
        for repeat in range(REPEATS):
            rng = np.random.default_rng(repeat) if design == "random" else None
            for k, (train, test, inner) in enumerate(folds(sizes, rng)):
                # Site folds never change, so one search serves all ten repeats.
                if tuned and (design == "random" or k not in settings):
                    settings[k] = tune(X, y, train, inner)
                    chosen.append(
                        {"design": design, "repeat": repeat, "fold": k, **settings[k]}
                    )
                model = make(name.split()[0], repeat, device, **settings.get(k, {}))
                model.fit(X[train], y[train])
                p = proba(model, X[test])
                rows.append(
                    pd.DataFrame(
                        {"design": design, "repeat": repeat, "patient": test, "p": p}
                    )
                )
            print(f"{name}: {design} {repeat + 1}/{REPEATS}", flush=True)
    return pd.concat(rows, ignore_index=True), chosen


def shell(*command):
    """Return a command's output, stripped."""
    return subprocess.run(command, capture_output=True, text=True).stdout.strip()


def machine():
    """Describe the hardware and software."""
    return {
        "chip": shell("sysctl", "-n", "machdep.cpu.brand_string"),
        "cpu_cores": os.cpu_count(),
        "memory_gb": round(int(shell("sysctl", "-n", "hw.memsize") or 0) / 2**30),
        "system": f"{platform.system()} {platform.mac_ver()[0]}",
        "python": platform.python_version(),
        "packages": {
            p: version(p)
            for p in (
                "tabpfn",
                "tabicl",
                "tabdpt",
                "causilo",
                "catboost",
                "torch",
                "scikit-learn",
                "numpy",
            )
        },
    }


def main():
    """Run each requested model and write its predictions and settings."""
    device, names = sys.argv[1], sys.argv[2:]
    patients = load()
    # 32-bit because the Mac GPU has no 64-bit floats.
    X, y = patients[FEATURES].to_numpy("float32"), patients.sick.to_numpy()
    sizes = [int((patients.hospital == h).sum()) for h in HOSPITALS.values()]
    CACHE.mkdir(exist_ok=True)
    for name in names:
        start = time.time()
        out, chosen = run(name, device, X, y, sizes)
        stem = name.lower().replace(" ", "-")
        out["p"] = out.p.round(6)
        out.to_csv(CACHE / f"predictions-{stem}.csv.gz", index=False)
        record = {"model": name, "seconds": round(time.time() - start)}
        if name in FOUNDATION:
            record["device"] = device
        if chosen:
            record["settings"] = chosen
        record["machine"] = machine()
        (CACHE / f"run-{stem}.json").write_text(json.dumps(record, indent=1) + "\n")


if __name__ == "__main__":
    main()
