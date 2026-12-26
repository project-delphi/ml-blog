"""Datasets for the deep-clustering series.

- MNIST and Fashion-MNIST: 70,000 28x28 greyscale images each (train and test
  combined, the protocol of the DEC, IDEC and VaDE papers), from OpenML's Parquet
  mirror (ids 554 and 40996). Pixels are scaled to [0, 1].
- 20 Newsgroups: the scikit-learn copy of Lang's 1995 Usenet collection, with
  headers, signatures and quoted replies stripped so the newsgroup name cannot leak
  through the text. Every post is embedded with the sentence-transformers model
  all-MiniLM-L6-v2 (384 dimensions, unit length). The label is the newsgroup it was
  posted to.

Raw downloads go to the series' git-ignored ``data/``; no render reads them.
"""

from __future__ import annotations

import urllib.request
from pathlib import Path

import numpy as np

PART1 = Path(__file__).resolve().parents[2]
DATA_DIR = PART1 / "data"
CACHE_DIR = PART1 / "cache"

OPENML_IDS = {"mnist": 554, "fmnist": 40996}
MINILM = "sentence-transformers/all-MiniLM-L6-v2"
MINILM_REVISION = "c9745ed1d9f207416be6d2e6f8de32d1f16199bf"

LABEL_NAMES = {
    "mnist": [str(i) for i in range(10)],
    "fmnist": [
        "T-shirt",
        "Trouser",
        "Pullover",
        "Dress",
        "Coat",
        "Sandal",
        "Shirt",
        "Sneaker",
        "Bag",
        "Boot",
    ],
}


def openml_parquet_url(data_id: int) -> str:
    return (
        f"https://data.openml.org/datasets/{data_id // 10000:04d}/"
        f"{data_id:04d}/dataset_{data_id}.pq"
    )


def _fetch(url: str, path: Path) -> Path:
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(path.suffix + ".part")
        urllib.request.urlretrieve(url, tmp)
        tmp.rename(path)
    return path


def load_images(name: str) -> tuple[np.ndarray, np.ndarray]:
    """(X, y): X float32 (70000, 784) in [0, 1], y int64 in 0..9."""
    npz = DATA_DIR / f"{name}.npz"
    if npz.exists():
        d = np.load(npz)
        return d["X"], d["y"]
    import pandas as pd

    pq = _fetch(openml_parquet_url(OPENML_IDS[name]), DATA_DIR / f"{name}.pq")
    df = pd.read_parquet(pq)
    label_col = "class"
    y = df[label_col].astype(int).to_numpy().astype(np.int64)
    X = df.drop(columns=[label_col]).to_numpy(dtype=np.float32) / 255.0
    np.savez_compressed(npz, X=X, y=y)
    return X, y


def load_newsgroups() -> tuple[np.ndarray, np.ndarray, list[str]]:
    """(X, y, names): MiniLM embeddings of 20 Newsgroups posts with >= 20 words."""
    npz = DATA_DIR / "20ng_minilm.npz"
    if npz.exists():
        d = np.load(npz, allow_pickle=False)
        return d["X"], d["y"], [str(s) for s in d["names"]]
    from sentence_transformers import SentenceTransformer
    from sklearn.datasets import fetch_20newsgroups

    ng = fetch_20newsgroups(
        subset="all",
        remove=("headers", "footers", "quotes"),
        data_home=str(DATA_DIR / "sklearn"),
    )
    keep = [i for i, t in enumerate(ng.data) if len(t.split()) >= 20]
    texts = [ng.data[i] for i in keep]
    y = np.asarray(ng.target)[keep].astype(np.int64)
    model = SentenceTransformer(MINILM, revision=MINILM_REVISION, device="cpu")
    X = model.encode(
        texts, batch_size=128, normalize_embeddings=True, show_progress_bar=True
    ).astype(np.float32)
    names = list(ng.target_names)
    np.savez_compressed(npz, X=X, y=y, names=np.array(names))
    return X, y, names


def load(name: str) -> tuple[np.ndarray, np.ndarray]:
    if name == "20ng":
        X, y, _ = load_newsgroups()
        return X, y
    return load_images(name)


def prepare(name: str, X: np.ndarray) -> tuple[np.ndarray, int]:
    """The inputs every method trains on, and how many coordinates were dropped.

    Images are used as loaded. For 20 Newsgroups, coordinates that do not vary are
    dropped and the rest standardised. "Do not vary" is relative: MiniLM has two
    exactly constant coordinates and a third whose spread is float32 rounding
    (std 1e-8), which standardising would blow up into a unit-variance noise feature.
    """
    if name in ("mnist", "fmnist"):
        return X, 0
    s = X.std(0)
    keep = s > 1e-6 * s.max()
    X = X[:, keep]
    return ((X - X.mean(0)) / X.std(0)).astype(np.float32), int((~keep).sum())


def n_clusters(name: str) -> int:
    return 20 if name == "20ng" else 10
