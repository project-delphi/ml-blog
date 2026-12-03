"""Seed-0 analyses the posts plot, written to ``cache/analysis/``.

Run after ``run_experiments.py`` has finished seed 0 (it needs the saved models):

    .venv-deep-clustering/bin/python posts/deep-clustering-dec/src/analysis.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import torch
from sklearn.cluster import KMeans
from sklearn.manifold import TSNE
from sklearn.metrics import pairwise_distances

sys.path.insert(0, str(Path(__file__).resolve().parent))
from deepclust import contrastive as C  # noqa: E402
from deepclust import data, metrics  # noqa: E402
from deepclust.dec import AutoEncoder, device, encode  # noqa: E402

OUT = data.CACHE_DIR / "analysis"
MODELS = data.DATA_DIR / "models"


def contrast(R: np.ndarray, Q: np.ndarray) -> dict:
    """Per query: nearest / median and nearest / farthest distance to the reference set."""
    D = pairwise_distances(Q, R)
    D.sort(axis=1)
    D = D[:, 1:]  # queries are drawn from R; drop the zero self-distance
    nn, med, far = D[:, 0], np.median(D, axis=1), D[:, -1]
    return {
        "nn_over_median": float(np.mean(nn / med)),
        "nn_over_far": float(np.mean(nn / far)),
        "nn_over_median_q": np.quantile(nn / med, [0.1, 0.5, 0.9]).tolist(),
    }


def concentration() -> dict:
    rng = np.random.default_rng(0)
    out = {"uniform": {}}
    for d in [1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 784, 1024]:
        R = rng.random((5000, d))
        out["uniform"][d] = contrast(R, R[:500])
    for ds in ("mnist", "fmnist"):
        X, _ = data.load(ds)
        R = X[rng.choice(len(X), 5000, replace=False)]
        out[ds] = {"pixels": contrast(R, R[:500])}
        z = np.load(data.CACHE_DIR / "snaps" / f"{ds}_dec.npz")["z"]
        out[ds]["ae_codes"] = contrast(
            z[0].astype(np.float32), z[0][:500].astype(np.float32)
        )
    return out


def nearest_mean_acc(Z: np.ndarray, y: np.ndarray) -> float:
    means = np.stack([Z[y == c].mean(0) for c in np.unique(y)])
    return float((pairwise_distances(Z, means).argmin(1) == y).mean())


def spaces() -> dict:
    """On the 1,500-point (also 1,500 for 20NG: 75 per class) snapshot sample: is each space centroid-shaped?"""
    out = {}
    for ds in ("mnist", "fmnist", "20ng"):
        X, _ = data.load(ds)
        s = {
            m: np.load(data.CACHE_DIR / "snaps" / f"{ds}_{m}.npz")
            for m in ("dec", "idec")
        }
        idx, y = s["dec"]["idx"], s["dec"]["y"]
        s["dec_adam"] = np.load(data.CACHE_DIR / "snaps" / f"{ds}_dec_adam.npz")
        sp = {
            "inputs": data.prepare(ds, X)[0][idx],
            "ae_codes": s["dec"]["z"][0].astype(np.float32),
            "dec_adam_codes": s["dec_adam"]["z"][-1].astype(np.float32),
            "dec_codes": s["dec"]["z"][-1].astype(np.float32),
            "idec_codes": s["idec"]["z"][-1].astype(np.float32),
        }
        out[ds] = {
            name: {
                "knn_purity_10": metrics.neighbour_purity(Z, y, ks=(10,))[10],
                "nearest_mean_acc": nearest_mean_acc(Z, y),
            }
            for name, Z in sp.items()
        }
    return out


def sse(Z: np.ndarray, labels: np.ndarray) -> float:
    """k-means' objective: squared distance of every point to its group's mean."""
    return float(
        sum(
            ((Z[labels == c] - Z[labels == c].mean(0)) ** 2).sum()
            for c in np.unique(labels)
        )
    )


def objective() -> dict:
    """Does k-means prefer its own partition to the true classes? Full data, seed 0."""
    dev = device()
    out = {}
    for ds in ("mnist", "fmnist"):
        X, y = data.load(ds)
        ae = AutoEncoder(784).to(dev)
        ae.load_state_dict(torch.load(MODELS / f"{ds}_ae_s0.pt", map_location=dev))
        Z = encode(ae, torch.tensor(X, device=dev)).cpu().numpy()
        out[ds] = {}
        for name, S in (("pixels", X), ("ae_codes", Z)):
            km = KMeans(10, n_init=10, random_state=0).fit(S)
            out[ds][name] = {
                "sse_kmeans": float(km.inertia_),
                "sse_classes": sse(S, y),
                "acc_kmeans": metrics.acc(y, km.labels_),
                "nearest_mean_acc": nearest_mean_acc(S, y),
            }
    return out


def tilt(img: np.ndarray) -> float:
    """Degrees between an image's principal ink axis and the vertical (image moments)."""
    w = img.reshape(28, 28)
    yy, xx = np.mgrid[0:28, 0:28]
    m = w.sum()
    cx, cy = (w * xx).sum() / m, (w * yy).sum() / m
    mu20, mu02 = (w * (xx - cx) ** 2).sum() / m, (w * (yy - cy) ** 2).sum() / m
    mu11 = (w * (xx - cx) * (yy - cy)).sum() / m
    a = np.degrees(0.5 * np.arctan2(2 * mu11, mu20 - mu02))
    return float(abs(a - 90 if a > 0 else a + 90))


def kmeans_pixels() -> dict:
    """Where seed 0's k-means on MNIST pixels puts each digit, and the slant of the 1s."""
    X, y = data.load("mnist")
    p = KMeans(10, n_init=10, random_state=0).fit_predict(X)
    M = metrics.confusion(y, p)  # rows: clusters, columns: digits
    share = M / M.sum(0, keepdims=True)
    holds = {
        int(c): [int(j) for j in np.flatnonzero(share[:, c] > 0.15)] for c in range(10)
    }
    ones = {}
    for j in holds[1]:
        t = [tilt(im) for im in X[(y == 1) & (p == j)]]
        ones[int(j)] = {"n": len(t), "median_tilt": float(np.median(t))}
    # mean pixel distance between 800 random members of two groups
    rng = np.random.default_rng(0)

    def grp(mask):
        i = np.flatnonzero(mask)
        return X[rng.choice(i, min(800, len(i)), replace=False)]

    # Part 1's prose is about k-means splitting the 1s in two (upright and slanted)
    assert len(ones) == 2, (
        f"k-means put the 1s in {len(ones)} clusters, not 2: rewrite Part 1"
    )
    up, sl = sorted(ones, key=lambda j: ones[j]["median_tilt"])
    g = {
        "4": grp(y == 4),
        "9": grp(y == 9),
        "1up": grp((y == 1) & (p == up)),
        "1sl": grp((y == 1) & (p == sl)),
    }
    dist = {
        f"{a}-{b}": float(pairwise_distances(g[a], g[b]).mean())
        for a, b in (("4", "4"), ("4", "9"), ("1up", "1up"), ("1up", "1sl"))
    }
    return {
        "confusion": M.tolist(),
        "clusters_per_digit": holds,
        "ones": ones,
        "dist": dist,
    }


def tsne_maps() -> None:
    for ds in ("mnist", "fmnist"):
        X, yfull = data.load(ds)
        s = np.load(data.CACHE_DIR / "snaps" / f"{ds}_dec.npz")
        idx, y = s["idx"], s["y"]
        km = KMeans(10, n_init=10, random_state=0).fit_predict(X)
        mk = metrics.matching(yfull, km)
        md = metrics.matching(yfull, s["final_pred"].astype(int))
        ok_km = np.array([mk[p] for p in km[idx]]) == y
        ok_dec = np.array([md[p] for p in s["final_pred"][idx].astype(int)]) == y
        ts = dict(n_components=2, perplexity=30, init="pca", random_state=0)
        np.savez_compressed(
            OUT / f"tsne_{ds}.npz",
            y=y,
            pixels=TSNE(**ts).fit_transform(X[idx]).astype(np.float32),
            dec=TSNE(**ts)
            .fit_transform(s["z"][-1].astype(np.float32))
            .astype(np.float32),
            ok_kmeans=ok_km,
            ok_dec=ok_dec,
        )


def purity_curves() -> dict:
    dev = device()
    out = {}
    for ds in ("mnist", "fmnist"):
        X, y = data.load(ds)
        sub = np.random.default_rng(1).choice(len(X), 10000, replace=False)
        Xt = torch.tensor(X[sub], device=dev)
        ae = AutoEncoder(784).to(dev)
        ae.load_state_dict(torch.load(MODELS / f"{ds}_ae_s0.pt", map_location=dev))
        bb = C.Backbone().to(dev)
        bb.load_state_dict(torch.load(MODELS / f"{ds}_simclr_s0.pt", map_location=dev))
        F_ = C.features(bb, Xt.view(-1, 1, 28, 28)).cpu().numpy()
        ks = (1, 2, 5, 10, 20, 50, 100)
        out[ds] = {
            "pixels": metrics.neighbour_purity(X[sub], y[sub], ks),
            "ae_codes": metrics.neighbour_purity(
                encode(ae, Xt).cpu().numpy(), y[sub], ks
            ),
            "simclr": metrics.neighbour_purity(F_, y[sub], ks, metric="cosine"),
        }
    return out


def structure() -> dict:
    """For every saved run: which classes a method splits, merges or mixes.

    - ``missing``: classes that are the majority of no cluster (merged into another's).
    - ``split``: classes that are the majority of two or more clusters.
    - ``mixed``: clusters whose second-largest class is at least a quarter of the
      cluster, with the mean number of inked pixels (> 0.5) of each of the two classes
      inside it, which tests whether a cut follows stroke weight rather than class.
    """
    out = {}
    for ds in ("mnist", "fmnist"):
        X, y = data.load(ds)
        inked = (X > 0.5).sum(1)
        out[ds] = {}
        for p in sorted((data.CACHE_DIR / "preds" / ds).glob("*_s[0-9].npz")):
            method, seed = p.stem.rsplit("_s", 1)
            pred = np.load(p)["pred"].astype(int)
            M = metrics.confusion(y, pred)  # rows: clusters, columns: classes
            maj = M.argmax(1)
            counts = np.bincount(maj[M.sum(1) > 0], minlength=10)
            mixed = []
            for j in range(M.shape[0]):
                top = np.argsort(M[j])[::-1][:2]
                if M[j].sum() and M[j, top[1]] >= 0.25 * M[j].sum():
                    mixed.append(
                        {
                            "cluster": j,
                            "classes": [int(c) for c in top],
                            "counts": [int(M[j, c]) for c in top],
                            "inked": [
                                float(inked[(y == c) & (pred == j)].mean()) for c in top
                            ],
                        }
                    )
            out[ds].setdefault(method, {})[seed] = {
                "missing": [int(c) for c in np.flatnonzero(counts == 0)],
                "split": [int(c) for c in np.flatnonzero(counts >= 2)],
                "mixed": mixed,
            }
    return out


def dataset_info() -> dict:
    out = {}
    for ds in ("mnist", "fmnist", "20ng"):
        X, y = data.load(ds)
        out[ds] = {
            "n": int(len(X)),
            "dim": int(X.shape[1]),
            "classes": int(len(np.unique(y))),
            "constant_columns": data.prepare(ds, X)[1],
        }
    return out


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "structure.json").write_text(json.dumps(structure(), indent=1))
    (OUT / "datasets.json").write_text(json.dumps(dataset_info(), indent=1))
    (OUT / "concentration.json").write_text(json.dumps(concentration(), indent=1))
    (OUT / "kmeans_pixels.json").write_text(json.dumps(kmeans_pixels(), indent=1))
    (OUT / "objective.json").write_text(json.dumps(objective(), indent=1))
    (OUT / "spaces.json").write_text(json.dumps(spaces(), indent=1))
    tsne_maps()
    (OUT / "purity.json").write_text(json.dumps(purity_curves(), indent=1))
    print("wrote", sorted(p.name for p in OUT.iterdir()))


if __name__ == "__main__":
    main()
