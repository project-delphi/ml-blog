"""Separate the two kinds of randomness in the benchmark: seed and rerun.

    .venv-deep-clustering/bin/python posts/deep-clustering-dec/src/rerun_check.py

Run after ``run_experiments.py`` (it reuses seed 0's saved autoencoders). For seed 0
it repeats runs whose seed is already fixed, so any difference is the GPU's
non-determinism, not the seed:

- DEC, DEC with Adam, IDEC and VaDE on MNIST and Fashion-MNIST, twice each, from
  the same saved autoencoder (the clustering stage alone);
- the autoencoder itself, retrained from scratch with seed 0, then k-means on its
  codes (the pretraining stage);
- CC on MNIST, once (the most expensive run; one repeat is all the budget allows).

Writes ``cache/analysis/reruns.json``: {dataset: {method: [acc, nmi, ari] per repeat}},
alongside the original seed-0 run's scores for comparison.
"""

from __future__ import annotations

import copy
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch
from sklearn.cluster import KMeans

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_experiments as RE  # noqa: E402
from deepclust import contrastive as C  # noqa: E402
from deepclust import data, metrics  # noqa: E402
from deepclust.dec import device, encode, pretrain_ae, run_dec  # noqa: E402
from deepclust.vade import run_vade  # noqa: E402

OUT = data.CACHE_DIR / "analysis" / "reruns.json"


def triple(s: dict) -> list[float]:
    return [round(s["acc"], 4), round(s["nmi"], 4), round(s["ari"], 4)]


def drop_stale(r: dict, key: str, ds: str, method: str) -> None:
    """Forget cached reruns of a seed-0 run that has since been retrained.

    run_experiments.py --force rewrites the seed-0 scores; reruns measured against
    the old ones would then be reported as GPU noise when they are not.
    """
    orig = triple(json.loads(RE.out_path(ds, method, 0).read_text())["final"])
    if key in r and r[key]["original"] != orig:
        del r[key]


def main() -> None:
    res = json.loads(OUT.read_text()) if OUT.exists() else {}
    dev = device()
    for ds in ("mnist", "fmnist"):
        X_np, y = data.load(ds)
        X = torch.tensor(X_np, device=dev)
        r = res.setdefault(ds, {})
        # The reruns must start from the very autoencoder the original runs used; a
        # retrained one would fold pretraining noise into what the posts call GPU noise.
        if not (RE.MODELS / f"{ds}_ae_s0.pt").exists():
            raise SystemExit(f"no saved {ds} autoencoder: run run_experiments.py first")
        ae = RE.get_ae(ds, X, "bernoulli", 0)
        for m in ("dec", "dec_adam", "idec", "vade"):
            drop_stale(r, m, ds, m)
            orig = json.loads(RE.out_path(ds, m, 0).read_text())["final"]
            r.setdefault(m, {"original": triple(orig), "reruns": []})
            while len(r[m]["reruns"]) < 2:
                t0 = time.time()
                a = copy.deepcopy(ae)
                if m == "vade":
                    out = run_vade(X, y, a, 10, 0, "bernoulli", epochs=RE.VADE_EPOCHS)
                else:
                    out = run_dec(
                        X,
                        y,
                        a,
                        10,
                        0,
                        "bernoulli",
                        gamma=0.1 if m == "idec" else 0.0,
                        optimizer="sgd" if m == "dec" else "adam",
                    )
                r[m]["reruns"].append(triple(out["final"]))
                RE.log(
                    f"rerun {ds} {m}: {r[m]['reruns'][-1]} ({time.time() - t0:.0f}s)"
                )
                OUT.write_text(json.dumps(res, indent=1))
        drop_stale(r, "ae_kmeans_fresh_ae", ds, "ae_kmeans")
        if "ae_kmeans_fresh_ae" not in r:
            ae2, _ = pretrain_ae(X, "bernoulli", 0, epochs=RE.AE_EPOCHS)
            Z = encode(ae2, X).cpu().numpy()
            pred = KMeans(10, n_init=20, random_state=0).fit_predict(Z)
            orig = json.loads(RE.out_path(ds, "ae_kmeans", 0).read_text())["final"]
            r["ae_kmeans_fresh_ae"] = {
                "original": triple(orig),
                "reruns": [triple(metrics.scores(y, pred))],
            }
            RE.log(
                f"rerun {ds} fresh AE + k-means: {r['ae_kmeans_fresh_ae']['reruns']}"
            )
            OUT.write_text(json.dumps(res, indent=1))
    r = res["mnist"]
    drop_stale(r, "cc", "mnist", "cc")
    if "cc" not in r:
        X_np, y = data.load("mnist")
        Xi = torch.tensor(X_np, device=dev).view(-1, 1, 28, 28)
        out = C.train_cc(Xi, y, False, 10, 0, RE.CONTRASTIVE_EPOCHS)
        orig = json.loads(RE.out_path("mnist", "cc", 0).read_text())["final"]
        r["cc"] = {"original": triple(orig), "reruns": [triple(out["final"])]}
        RE.log(f"rerun mnist cc: {r['cc']['reruns']}")
        OUT.write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    np.random.seed(0)
    main()
