"""Write data/mnist_4_9.npz: MNIST fours and nines, shrunk to 14 x 14.

Holds the first 11,200 fours and nines of the official training split, which the
post cuts into seven sets of 1,600, and every four and nine of the official test
split. Run once from the repo root with .venv-bma/bin/python.
"""

from pathlib import Path

import numpy as np
from sklearn.datasets import fetch_openml

X, y = fetch_openml(
    "mnist_784", version=1, return_X_y=True, as_frame=False, parser="liac-arff"
)
X = X.reshape(-1, 14, 2, 14, 2).mean(axis=(2, 4)).round().astype(np.uint8)
wanted = np.isin(y, ["4", "9"])
train = np.flatnonzero(wanted[:60000])[: 7 * 1600]
test = 60000 + np.flatnonzero(wanted[60000:])
out = Path(__file__).parents[1] / "data" / "mnist_4_9.npz"
out.parent.mkdir(exist_ok=True)
np.savez_compressed(
    out,
    X_train=X[train],
    y_train=y[train] == "9",
    X_test=X[test],
    y_test=y[test] == "9",
)
