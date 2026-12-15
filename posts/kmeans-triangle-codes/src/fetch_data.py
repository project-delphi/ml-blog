"""Download the two image datasets the sweep uses.

UCI Letter (OpenML data_id=6, 20000 x 16 integer scores, 26 classes) and
Fashion-MNIST (OpenML data_id=40996, 70000 x 784 pixels, 10 classes) are fetched
through scikit-learn's OpenML loader and written to `data/` as small npz files:
X as uint8, y as int64 in 0..n_classes-1.

`data/` is git-ignored on purpose: it is 55 MB of third-party data that anyone
can re-download with this script. The sweep's *results* live in `cache/`, which
is committed.

Run from the repo root:

    .venv-replearn/bin/python posts/kmeans-triangle-codes/src/fetch_data.py

Fashion-MNIST is ~70 MB over the network. If that download fails, the copy at
posts/deep-clustering-dec/data/fmnist.npz (same 70000 rows, X float32, y int)
is used instead and the fact is recorded in cache/meta.json.
"""

import sys
from pathlib import Path

import numpy as np
from sklearn.datasets import fetch_openml

HERE = Path(__file__).resolve().parents[1]  # posts/kmeans-triangle-codes
DATA = HERE / "data"
FALLBACK_FMNIST = HERE.parent / "deep-clustering-dec" / "data" / "fmnist.npz"


def _labels(y):
    """Class labels as int64 codes 0..n_classes-1 (sorted for string labels)."""
    y = np.asarray(y)
    if y.dtype.kind in "iu":
        return y.astype(np.int64)
    names = sorted(set(str(v) for v in y))
    lut = {name: i for i, name in enumerate(names)}
    return np.array([lut[str(v)] for v in y], dtype=np.int64)


def _as_uint8(X):
    X = np.asarray(X)
    if X.dtype != np.uint8:
        X = np.rint(X.astype(np.float64)).clip(0, 255).astype(np.uint8)
    return X


def save_letter():
    print("fetching letter (OpenML data_id=6) ...", flush=True)
    ds = fetch_openml(data_id=6, as_frame=False, parser="liac-arff")
    X = _as_uint8(ds.data)
    y = _labels(ds.target)
    assert X.shape == (20000, 16), X.shape
    assert y.min() == 0 and y.max() == 25, (y.min(), y.max())
    out = DATA / "letter.npz"
    np.savez_compressed(out, X=X, y=y)
    print(
        f"  wrote {out}  X {X.shape} {X.dtype}  y {y.shape}  "
        f"classes {len(np.unique(y))}",
        flush=True,
    )


def save_fmnist():
    print("fetching fashion-mnist (OpenML data_id=40996) ...", flush=True)
    source = "openml data_id=40996"
    try:
        # parser="auto" (sklearn 1.9) trips over this dataset's ARFF header
        # with "expected string or bytes-like object, got 'int'"; liac-arff
        # reads it fine.
        ds = fetch_openml(data_id=40996, as_frame=False, parser="liac-arff")
        X = _as_uint8(ds.data)
        y = _labels(ds.target)
    except Exception as exc:  # network / cache miss
        print(
            f"  OpenML fetch failed ({type(exc).__name__}: {exc}); "
            f"falling back to {FALLBACK_FMNIST}",
            flush=True,
        )
        d = np.load(FALLBACK_FMNIST)
        X = _as_uint8(d["X"])
        y = _labels(d["y"])
        source = f"local fallback {FALLBACK_FMNIST}"
    assert X.shape == (70000, 784), X.shape
    assert y.min() == 0 and y.max() == 9, (y.min(), y.max())
    out = DATA / "fmnist.npz"
    np.savez_compressed(out, X=X, y=y)
    print(
        f"  wrote {out}  X {X.shape} {X.dtype}  y {y.shape}  "
        f"classes {len(np.unique(y))}  source {source}",
        flush=True,
    )
    return source


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    save_letter()
    source = save_fmnist()
    print("done; fmnist source:", source, flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
