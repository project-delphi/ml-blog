"""Write the three posts' ``widget-data/data.js`` from the seed-0 snapshots in ``cache/``.

    .venv-deep-clustering/bin/python posts/deep-clustering-dec/src/export_widget_data.py

- Part 1, ``dec-stage``: 600 MNIST codes (60 per digit) and the ten DEC centroids at
  18 of DEC's target updates (24 log-spaced picks, duplicates dropped), projected to 3-D on the top three principal axes
  of the final codes.
- Part 2, ``vade-mesh``: the VaDE mixture (weights, means, variances) at each saved
  epoch, a plane through the final means, and 600 codes; the widget's ``model.js``
  projects the mixture onto the plane.
- Part 3, ``cc-dual``: CC's two soft-assignment matrices (20 probe images x 10
  clusters, two augmented views) and their row and column similarities by epoch.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from deepclust import data  # noqa: E402

POSTS = data.PART1.parent
SNAPS = data.CACHE_DIR / "snaps"


def r(a, d=3):
    return np.round(np.asarray(a, dtype=float), d).tolist()


def pick(y: np.ndarray, per: int) -> np.ndarray:
    return np.concatenate([np.flatnonzero(y == c)[:per] for c in np.unique(y)])


def majority(y: np.ndarray, pred: np.ndarray, k: int) -> list[int]:
    """The digit most members of each cluster are (-1 for an empty cluster).

    Unlike the one-to-one matching behind ACC, two clusters can share a digit,
    so a split class shows as two labels and a merged one as a missing label.
    """
    return [
        int(np.bincount(y[pred == j], minlength=10).argmax())
        if (pred == j).any()
        else -1
        for j in range(k)
    ]


def write(slug: str, key: str, payload: dict) -> None:
    out = POSTS / slug / "widget-data" / "data.js"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        "window.WK_DATA = window.WK_DATA || {};\nwindow.WK_DATA["
        + json.dumps(key)
        + "] = "
        + json.dumps(payload, separators=(",", ":"))
        + ";\n"
    )
    print(f"{out.relative_to(POSTS)}: {out.stat().st_size / 1024:.0f} kB")


def dec_stage() -> dict:
    s = np.load(SNAPS / "mnist_dec.npz")
    hist = json.loads((data.CACHE_DIR / "runs" / "mnist" / "dec_s0.json").read_text())[
        "history"
    ]
    z, mu, pred, y = s["z"].astype(np.float64), s["mu"], s["pred"].astype(int), s["y"]
    S = len(z)
    keep = np.unique(np.round(np.geomspace(1, S, 24)).astype(int) - 1)
    keep = np.unique(np.concatenate([[0], keep, [S - 1]]))
    sel = pick(y, 60)
    zf = z[-1] - z[-1].mean(0)
    _, _, Vt = np.linalg.svd(zf, full_matrices=False)
    V = Vt[:3].T
    snaps = []
    for i in keep:
        c = z[i].mean(0)
        P, M = (z[i] - c) @ V, (mu[i] - c) @ V
        scale = np.sqrt((P**2).sum(1).mean())
        shown = ((z[i] - c) @ V).var(0).sum() / (z[i] - c).var(0).sum()
        maj = majority(y, pred[i], len(mu[i]))
        mapped = np.array([maj[p] for p in pred[i]])
        h = hist[i]
        snaps.append(
            {
                "iter": int(h["iter"]),
                "acc": round(h["acc"], 4),
                "nmi": round(h["nmi"], 4),
                "spread": round(float(scale), 3),
                "shown": round(float(shown), 3),
                "pts": r(P[sel] / scale * 1.6, 2),
                "mu": r(M / scale * 1.6, 2),
                "mu_class": maj,
                "ok": [int(v) for v in (mapped[sel] == y[sel])],
            }
        )
    return {
        "y": [int(v) for v in y[sel]],
        "snaps": snaps,
        "final": {k: round(hist[-1][k], 4) for k in ("acc", "nmi", "ari")},
        "n_updates": S - 1,
        "iters": int(hist[-1]["iter"]),
    }


def vade_mesh() -> dict:
    s = np.load(SNAPS / "mnist_vade.npz")
    hist = json.loads((data.CACHE_DIR / "runs" / "mnist" / "vade_s0.json").read_text())[
        "history"
    ]
    by_ep = {h["epoch"]: h for h in hist}
    y, mu_c = s["y"], s["mu_c"]
    sel = pick(y, 60)
    m = mu_c[-1].mean(0)
    _, sv, Vt = np.linalg.svd(mu_c[-1] - m, full_matrices=False)
    V = Vt[:2].T
    snaps = []
    for i, ep in enumerate(s["epochs"]):
        h = by_ep[int(ep)]
        pred = s["pred"][i].astype(int)
        maj = majority(y, pred, len(mu_c[i]))
        snaps.append(
            {
                "epoch": int(ep),
                "acc": round(h["acc"], 4),
                "nmi": round(h["nmi"], 4),
                "elbo": None if h["elbo"] is None else round(h["elbo"], 2),
                "pi": r(s["pi"][i], 4),
                "mu": r(s["mu_c"][i], 3),
                "var": r(s["var_c"][i], 4),
                "pts": r((s["z"][i][sel].astype(np.float64) - m) @ V, 3),
                "comp_class": maj,
                "pred": [int(v) for v in pred[sel]],
            }
        )
    return {
        "y": [int(v) for v in y[sel]],
        "V": r(V, 5),
        "origin": r(m, 4),
        "plane_share": round(float((sv[:2] ** 2).sum() / (sv**2).sum()), 3),
        "snaps": snaps,
    }


def cc_dual() -> dict:
    s = np.load(SNAPS / "mnist_cc.npz")
    hist = {
        h["epoch"]: h
        for h in json.loads(
            (data.CACHE_DIR / "runs" / "mnist" / "cc_s0.json").read_text()
        )["history"]
    }
    o = np.argsort(s["y"], kind="stable")  # rows grouped by digit
    snaps = []
    for i, ep in enumerate(s["epochs"]):
        h = hist.get(int(ep), {})
        snaps.append(
            {
                "epoch": int(ep),
                "acc": h.get("acc"),
                "nmi": h.get("nmi"),
                "ca": r(s["ca"][i][o], 3),
                "cb": r(s["cb"][i][o], 3),
                "inst": r(s["inst_sim"][i][np.ix_(o, o)], 3),
                "clus": r(s["clus_sim"][i], 3),
            }
        )
    return {"y": [int(v) for v in s["y"][o]], "snaps": snaps}


def main() -> None:
    write("deep-clustering-dec", "dec-stage", dec_stage())
    write("deep-clustering-idec-vade", "vade-mesh", vade_mesh())
    write("deep-clustering-contrastive", "cc-dual", cc_dual())


if __name__ == "__main__":
    main()
