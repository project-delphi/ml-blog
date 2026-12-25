"""One split of Part 1's benchmark, in a form both Python and R can read.

Data, splits, folds and scores come from Part 1's `bayespay` package, so every tool in
this post meets the rows that Part 1's models met. Inputs are standardised on training
rows (with squares and products for the numeric targets), and so are numeric targets.

A penalty is written on one scale throughout, the one a prior is written on:

    misfit + lam * penalty,   misfit = RSS / 2, or the summed log loss
"""

import json
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np

POST = Path(__file__).resolve().parents[1]
ROOT = POST.parents[1]
sys.path.insert(0, str(POST.parent / "does-going-bayesian-pay" / "src"))

from bayespay.data import LOADERS  # noqa: E402
from bayespay.penalised import K_TUNE, _grid, design  # noqa: E402
from bayespay.splits import make_folds, outer_splits  # noqa: E402

RSCRIPT = ROOT / ".renv-going-bayesian" / "bin" / "Rscript"
FAMILIES = ("L1", "L2")
REPEATS, FOLDS = 5, 5


@dataclass
class Split:
    data: object
    Z: np.ndarray
    z: np.ndarray
    folds: np.ndarray
    Z_new: np.ndarray
    y_new: np.ndarray
    centre: float
    scale: float

    def grid(self, family):
        """Total penalty strengths to try, the same list for every tool."""
        return _grid(self.Z, self.z, self.data.binary, family == "L1")


def load(name, r, f):
    data = LOADERS[name]()
    _, _, train, test = list(outer_splits(data, REPEATS, FOLDS))[r * FOLDS + f]
    y, groups = data.y[train], data.groups[train]
    seed = int(np.random.SeedSequence([2026, r, f, len(train)]).generate_state(1)[0])
    folds = make_folds(y, groups, K_TUNE, np.random.default_rng(seed), data.binary)
    d = design(data.X[train], y, data.binary, data.quadratic)
    return Split(
        data, d.Z, d.z, folds, d.prep(data.X[test]), data.y[test], d.centre, d.scale
    )


def write(split, folder, lams):
    """Raw little-endian doubles, column by column, as R's readBin wants them."""
    folder.mkdir(parents=True, exist_ok=True)
    # not Z.bin and z.bin: a Mac's file system ignores case
    files = dict(X=split.Z, y=split.z, folds=split.folds, X_new=split.Z_new)
    for name, array in files.items():
        array = np.asarray(array, "<f8")
        (folder / f"{name}.bin").write_bytes(array.tobytes(order="F"))
    meta = dict(
        n=len(split.z), p=split.Z.shape[1], m=len(split.Z_new),
        binary=split.data.binary, lam=lams,
        grid={k: split.grid(k).tolist() for k in FAMILIES},
    )  # fmt: skip
    (folder / "meta.json").write_text(json.dumps(meta))


def read(path, columns):
    """A matrix written by R's writeBin, with `columns` columns."""
    return np.fromfile(path, "<f8").reshape((-1, columns), order="F")
