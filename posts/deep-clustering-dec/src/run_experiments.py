"""Run the deep-clustering benchmark behind all three posts.

    .venv-deep-clustering/bin/python posts/deep-clustering-dec/src/run_experiments.py \
        --datasets mnist fmnist 20ng --seeds 0 1 2

Each (dataset, method, seed) writes ``cache/runs/<dataset>/<method>_s<seed>.json``
and is skipped when that file exists, so an interrupted run resumes. Seed 0 also
writes the widget snapshots under ``cache/snaps/`` and the analyses under
``cache/analysis/``. Pretrained autoencoders and SimCLR backbones are kept in the
git-ignored ``data/models/`` so later methods reuse them.

Seeds fix initialisation, batch order and augmentations. MPS kernels are not
bit-for-bit deterministic, so a rerun reproduces a score to about the second
decimal, not exactly.
"""

from __future__ import annotations

import argparse
import copy
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from deepclust import contrastive as C  # noqa: E402
from deepclust import data, metrics  # noqa: E402
from deepclust.dec import (  # noqa: E402
    AutoEncoder,
    device,
    encode,
    pretrain_ae,
    run_dec,
)
from deepclust.vade import run_vade  # noqa: E402

CODE_VERSION = 1
CACHE = data.CACHE_DIR
MODELS = data.DATA_DIR / "models"

AE_EPOCHS = 50
VADE_EPOCHS = 50
CONTRASTIVE_EPOCHS = 40
SCAN_EPOCHS = 15
IMAGE_METHODS = [
    "kmeans_raw",
    "ae_kmeans",
    "dec",
    "dec_adam",
    "idec",
    "vade",
    "simclr_kmeans",
    "scan",
    "cc",
]
VECTOR_METHODS = ["kmeans_raw", "ae_kmeans", "dec", "dec_adam", "idec", "vade"]


def log(msg: str) -> None:
    print(time.strftime("%H:%M:%S"), msg, flush=True)


def out_path(ds: str, method: str, seed: int) -> Path:
    return CACHE / "runs" / ds / f"{method}_s{seed}.json"


def save(ds: str, method: str, seed: int, res: dict, t0: float, pred=None) -> None:
    p = out_path(ds, method, seed)
    p.parent.mkdir(parents=True, exist_ok=True)
    pred = res.get("pred") if pred is None else pred
    if pred is not None:  # every image's cluster, for confusion tables
        pp = CACHE / "preds" / ds / f"{method}_s{seed}.npz"
        pp.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(pp, pred=np.asarray(pred, dtype=np.int8))
    res = {k: v for k, v in res.items() if k not in ("snaps", "pred", "net")}
    res.update(
        dataset=ds,
        method=method,
        seed=seed,
        seconds=round(time.time() - t0, 1),
        code_version=CODE_VERSION,
    )
    p.write_text(json.dumps(res, indent=1, default=float))
    log(
        f"{ds} {method} s{seed}: acc {res['final']['acc']:.3f} nmi {res['final']['nmi']:.3f} "
        f"ari {res['final']['ari']:.3f} ({res['seconds']:.0f}s)"
    )


def snap_index(y: np.ndarray, per_class: int) -> np.ndarray:
    rng = np.random.default_rng(0)
    return np.sort(
        np.concatenate(
            [
                rng.choice(np.flatnonzero(y == c), per_class, replace=False)
                for c in np.unique(y)
            ]
        )
    )


def get_ae(ds, X, kind, seed):
    p = MODELS / f"{ds}_ae_s{seed}.pt"
    ae = AutoEncoder(X.shape[1]).to(X.device)
    if p.exists():
        ae.load_state_dict(torch.load(p, map_location=X.device))
        return ae
    t0 = time.time()
    ae, hist = pretrain_ae(X, kind, seed, epochs=AE_EPOCHS, log=log)
    p.parent.mkdir(parents=True, exist_ok=True)
    torch.save(ae.state_dict(), p)
    (CACHE / "runs" / ds).mkdir(parents=True, exist_ok=True)
    (CACHE / "runs" / ds / f"ae_pretrain_s{seed}.json").write_text(
        json.dumps({"recon": hist, "seconds": round(time.time() - t0, 1)})
    )
    return ae


def get_simclr(ds, Ximg, flip, seed):
    p = MODELS / f"{ds}_simclr_s{seed}.pt"
    bb = C.Backbone().to(Ximg.device)
    if p.exists():
        bb.load_state_dict(torch.load(p, map_location=Ximg.device))
        return bb
    t0 = time.time()
    bb, hist = C.train_simclr(Ximg, flip, seed, CONTRASTIVE_EPOCHS, log=log)
    p.parent.mkdir(parents=True, exist_ok=True)
    torch.save(bb.state_dict(), p)
    (CACHE / "runs" / ds).mkdir(parents=True, exist_ok=True)
    (CACHE / "runs" / ds / f"simclr_pretrain_s{seed}.json").write_text(
        json.dumps({"loss": hist, "seconds": round(time.time() - t0, 1)})
    )
    return bb


def run(ds: str, methods: list[str], seed: int, force: bool = False) -> None:
    if force:  # retrain the pretrained networks too, once, before any method loads them
        for net in ("ae", "simclr"):
            (MODELS / f"{ds}_{net}_s{seed}.pt").unlink(missing_ok=True)
    dev = device()
    Xnp, y = data.load(ds)
    k = data.n_clusters(ds)
    image = ds in ("mnist", "fmnist")
    kind = "bernoulli" if image else "gaussian"
    Xnp, _ = data.prepare(ds, Xnp)
    X = torch.tensor(Xnp, device=dev)
    sidx = snap_index(y, 150 if image else 75) if seed == 0 else None
    snapdir = CACHE / "snaps"
    snapdir.mkdir(parents=True, exist_ok=True)

    for m in methods:
        if not force and out_path(ds, m, seed).exists():
            continue
        t0 = time.time()
        log(f"== {ds} {m} seed {seed}")
        if m == "kmeans_raw":
            from sklearn.cluster import KMeans

            pred = KMeans(k, n_init=10, random_state=seed).fit_predict(Xnp)
            save(ds, m, seed, {"final": metrics.scores(y, pred)}, t0, pred=pred)
        elif m == "ae_kmeans":
            from sklearn.cluster import KMeans

            ae = get_ae(ds, X, kind, seed)
            Z = encode(ae, X).cpu().numpy()
            pred = KMeans(k, n_init=20, random_state=seed).fit_predict(Z)
            save(ds, m, seed, {"final": metrics.scores(y, pred)}, t0, pred=pred)
        elif m in ("dec", "dec_adam", "idec"):
            ae = copy.deepcopy(get_ae(ds, X, kind, seed))
            ref = (
                Xnp[sidx]
                if sidx is not None
                else Xnp[snap_index(y, 150 if image else 75)]
            )
            res = run_dec(
                X,
                y,
                ae,
                k,
                seed,
                kind,
                gamma=0.1 if m == "idec" else 0.0,
                optimizer="sgd" if m == "dec" else "adam",
                snap_idx=sidx
                if sidx is not None
                else snap_index(y, 150 if image else 75),
                X_ref_knn=ref,
                log=log,
            )
            if seed == 0:
                np.savez_compressed(
                    snapdir / f"{ds}_{m}.npz",
                    idx=sidx,
                    y=y[sidx],
                    iters=np.array([s["iter"] for s in res["snaps"]]),
                    z=np.stack([s["z"] for s in res["snaps"]]).astype(np.float16),
                    mu=np.stack([s["mu"] for s in res["snaps"]]),
                    pred=np.stack([s["pred"] for s in res["snaps"]]).astype(np.int8),
                    final_pred=res["pred"].astype(np.int8),
                )
            save(ds, m, seed, res, t0)
        elif m == "vade":
            ae = copy.deepcopy(get_ae(ds, X, kind, seed))
            res = run_vade(
                X, y, ae, k, seed, kind, epochs=VADE_EPOCHS, snap_idx=sidx, log=log
            )
            if seed == 0:
                np.savez_compressed(
                    snapdir / f"{ds}_vade.npz",
                    idx=sidx,
                    y=y[sidx],
                    epochs=np.array([s["epoch"] for s in res["snaps"]]),
                    z=np.stack([s["z"] for s in res["snaps"]]).astype(np.float16),
                    pred=np.stack([s["pred"] for s in res["snaps"]]).astype(np.int8),
                    pi=np.stack([s["pi"] for s in res["snaps"]]),
                    mu_c=np.stack([s["mu_c"] for s in res["snaps"]]),
                    var_c=np.stack([s["var_c"] for s in res["snaps"]]),
                )
            save(ds, m, seed, res, t0)
        elif m in ("simclr_kmeans", "scan"):
            from sklearn.cluster import KMeans

            Ximg = X.view(-1, 1, 28, 28)
            bb = get_simclr(ds, Ximg, ds == "fmnist", seed)
            if m == "simclr_kmeans":
                Fx = C.features(bb, Ximg).cpu().numpy()
                Fx = Fx / np.linalg.norm(Fx, axis=1, keepdims=True)
                pred = KMeans(k, n_init=20, random_state=seed).fit_predict(Fx)
                save(ds, m, seed, {"final": metrics.scores(y, pred)}, t0, pred=pred)
            else:
                res = C.train_scan(
                    Ximg,
                    y,
                    copy.deepcopy(bb),
                    ds == "fmnist",
                    k,
                    seed,
                    SCAN_EPOCHS,
                    log=log,
                )
                save(ds, m, seed, res, t0)
        elif m == "cc":
            Ximg = X.view(-1, 1, 28, 28)
            probe = snap_index(y, 2) if seed == 0 else None
            res = C.train_cc(
                Ximg,
                y,
                ds == "fmnist",
                k,
                seed,
                CONTRASTIVE_EPOCHS,
                probe_idx=probe,
                log=log,
            )
            if seed == 0:
                s = res["snaps"]
                np.savez_compressed(
                    snapdir / f"{ds}_cc.npz",
                    probe=probe,
                    y=y[probe],
                    epochs=np.array([q["epoch"] for q in s]),
                    ca=np.stack([q["ca"] for q in s]),
                    cb=np.stack([q["cb"] for q in s]),
                    inst_sim=np.stack([q["inst_sim"] for q in s]),
                    clus_sim=np.stack([q["clus_sim"] for q in s]),
                )
            save(ds, m, seed, res, t0)
        if dev.type == "mps":
            torch.mps.empty_cache()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--datasets", nargs="+", default=["mnist", "fmnist", "20ng"])
    ap.add_argument("--seeds", nargs="+", type=int, default=[0, 1, 2])
    ap.add_argument("--methods", nargs="+", default=None)
    ap.add_argument(
        "--force",
        action="store_true",
        help="rerun even when cache/runs/<ds>/<method>_s<seed>.json exists (a clone has"
        " them committed, but not the snapshots, predictions and models a run writes)",
    )
    a = ap.parse_args()
    if a.force and a.methods:
        # --force deletes the shared autoencoder and SimCLR backbone, and every method
        # built on them would then be scored against networks it was not trained with.
        ap.error(
            "--force retrains the shared networks, so it reruns every method; drop --methods"
        )
    for seed in a.seeds:
        for ds in a.datasets:
            ms = a.methods or (
                IMAGE_METHODS if ds in ("mnist", "fmnist") else VECTOR_METHODS
            )
            if ds == "20ng":
                ms = [m for m in ms if m in VECTOR_METHODS]
            run(ds, ms, seed, a.force)


if __name__ == "__main__":
    main()
