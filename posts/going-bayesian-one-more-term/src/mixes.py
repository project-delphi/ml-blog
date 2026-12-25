"""Concrete strength with one offset per mix: the two questions, and the Python models.

The 1,005 tests come from 428 mixes, each tested at up to eight ages. The questions:

    new      a mix nobody has tested. Whole mixes are held out, on Part 1's own splits.
    known    a mix already tested, nearly always at other ages. Single tests are held
             out; those whose mix has no test left in training are scored apart, as
             `unseen`.

Penalties are tuned the way each question is asked: on held-out mixes, or on held-out
tests. Inputs and strength are standardised on training rows, with squares and products.
"""

import sys
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
import pandas as pd

POST = Path(__file__).resolve().parents[1]
ROOT = POST.parents[1]
sys.path.insert(0, str(POST.parent / "does-going-bayesian-pay" / "src"))

from bayespay import penalised  # noqa: E402
from bayespay.data import LOADERS  # noqa: E402
from bayespay.pipelines import Conformal  # noqa: E402
from bayespay.splits import make_folds, outer_splits  # noqa: E402

RSCRIPT = ROOT / ".renv-going-bayesian" / "bin" / "Rscript"
REPEATS, FOLDS = 5, 5
TASKS = ("known", "new")
DATA = LOADERS["concrete"]()

# [stan]
PROGRAM = """
data {
  int n, p, m;
  matrix[n, p] X;
  array[n] int mix;
  vector[n] y;
  real lambda;
}
parameters {
  real a;
  vector[p] b;
  real<lower=0> sigma, tau;
  vector[m] u;
}
model {
  b ~ normal(0, sigma / sqrt(lambda));
  u ~ normal(0, tau);
  y ~ normal_id_glm(X, a + u[mix], b, sigma);
}
"""
# [end]


@dataclass
class Task:
    """One split. `units` is what the question holds out: whole mixes, or single tests."""

    X: np.ndarray
    y: np.ndarray
    mix: np.ndarray
    units: np.ndarray
    folds: np.ndarray
    X_new: np.ndarray
    y_new: np.ndarray
    mix_new: np.ndarray
    seed: int

    @property
    def known(self):
        return np.isin(self.mix_new, self.mix)


def load(task, r, f):
    rows = np.arange(len(DATA.y))
    if task == "new":
        _, _, train, test = list(outer_splits(DATA, REPEATS, FOLDS))[r * FOLDS + f]
        units = DATA.groups
    else:
        label = make_folds(DATA.y, rows, FOLDS, np.random.default_rng([77, r]), False)
        train, test, units = rows[label != f], rows[label == f], rows
    seed = int(np.random.SeedSequence([2026, r, f, len(train)]).generate_state(1)[0])
    folds = make_folds(
        DATA.y[train],
        units[train],
        penalised.K_TUNE,
        np.random.default_rng(seed),
        False,
    )
    return Task(
        DATA.X[train], DATA.y[train], DATA.groups[train], units[train], folds,
        DATA.X[test], DATA.y[test], DATA.groups[test], seed,
    )  # fmt: skip


# ---- the penalised rivals -----------------------------------------------------

SLOPES = np.logspace(-3, 5, 49)  # Part 1's grid
OFFSETS = np.logspace(-2, 4, 25)  # from almost free offsets to none


class TwoDials:
    """Ridge with an extra column per mix, whose coefficients have their own penalty.

    Minimises RSS / 2 + lam * |b|^2 / 2 + lam_mix * |u|^2 / 2 with a free intercept, on
    standardised strength. Both strengths come from cross-validation on `folds`. The mix
    is the last column of X. An unseen mix gets an offset of zero, the best guess.
    """

    def __init__(self, X, y, folds):
        loss = np.zeros((len(OFFSETS), len(SLOPES)))
        for k in np.unique(folds):
            held = folds == k
            self._read(X[~held], y[~held])
            for i, lam_mix in enumerate(OFFSETS):
                self._solve(lam_mix, SLOPES)
                loss[i] += ((y[held][:, None] - self._all(X[held])) ** 2).sum(0)
        i, j = np.unravel_index(loss.argmin(), loss.shape)
        self.lam_mix, self.lam = OFFSETS[i], SLOPES[j]
        self._read(X, y)
        self._solve(self.lam_mix, SLOPES[[j]])

    def _read(self, X, y):
        self.d = penalised.design(X[:, :-1], y, False, True)
        self.names, mix, self.count = np.unique(
            X[:, -1], return_inverse=True, return_counts=True
        )
        columns = np.column_stack([np.ones(len(y)), self.d.Z, self.d.z])
        self.cross = columns.T @ columns
        self.sums = np.zeros((len(self.names), columns.shape[1]))  # within each mix
        np.add.at(self.sums, mix, columns)

    def _solve(self, lam_mix, lams):
        """Offsets go first, then the intercept, which leaves a small ridge for b."""
        shrink = 1 / (self.count + lam_mix)
        G = self.cross - (self.sums.T * shrink) @ self.sums
        row = G[0] / G[0, 0]
        G = G - np.outer(G[:, 0], row)
        values, V = np.linalg.eigh(G[1:-1, 1:-1])
        self.b = V @ ((V.T @ G[1:-1, -1])[:, None] / (values[:, None] + lams))
        self.a = row[-1] - row[1:-1] @ self.b
        left = self.sums[:, [-1]] - self.count[:, None] * self.a
        self.u = shrink[:, None] * (left - self.sums[:, 1:-1] @ self.b)

    def _all(self, X):
        """Predictions in MPa, one column per strength in the last solve."""
        at = np.searchsorted(self.names, X[:, -1]) % len(self.names)
        seen = (self.names[at] == X[:, -1])[:, None]
        eta = self.a + self.d.prep(X[:, :-1]) @ self.b + seen * self.u[at]
        return self.d.centre + self.d.scale * eta

    def predict(self, X):
        return self._all(X)[:, 0]


def ridge(X, y, folds):
    return penalised.fit_linear(X, y, folds, False, True, False)


def hold_out_mixes(t):
    """The same split, tuned and calibrated on whole mixes left out."""
    folds = make_folds(
        t.y, t.mix, penalised.K_TUNE, np.random.default_rng(t.seed), False
    )
    return replace(t, units=t.mix, folds=folds)


def conformal(refit, X, t, X_new):
    """The tuned fit with CV+ bounds. The folds hold out what the question holds out."""
    fit = refit(X, t.y, t.folds)
    mu, resid = penalised.cv_plus(
        refit, X, t.y, t.folds, t.units, False, X_new, np.random.default_rng(t.seed)
    )
    return fit, Conformal(fit.predict(X_new), mu, resid)


# ---- the posterior ------------------------------------------------------------


def sample(d, t, lam, seed, draws=1000):
    """Four PyStan chains, on standardised inputs and strength."""
    import stan

    names, mix = np.unique(t.mix, return_inverse=True)
    data = {
        "n": len(d.z), "p": d.Z.shape[1], "m": len(names),
        "X": d.Z, "mix": mix + 1, "y": d.z, "lambda": lam,
    }  # fmt: skip
    model = stan.build(PROGRAM, data=data, random_seed=seed)
    return model.sample(num_chains=4, num_samples=draws)


def predict(fit, d, t, seed):
    """Mean and draws (draws x tests) of the held-out tests, in MPa.

    A known mix brings its own draws of u. A new one is a fresh draw from
    normal(0, tau), so its range is wider.
    """
    rng = np.random.default_rng(seed)
    names = np.unique(t.mix)
    at = np.searchsorted(names, t.mix_new) % len(names)
    fresh = np.unique(t.mix_new, return_inverse=True)[1]
    sigma, tau = fit["sigma"][0], fit["tau"][0]
    invented = tau[:, None] * rng.standard_normal((len(tau), fresh.max() + 1))
    offset = np.where(t.known, fit["u"][at].T, invented[:, fresh])
    eta = fit["a"][0][:, None] + fit["b"].T @ d.prep(t.X_new).T + offset
    draws = eta + sigma[:, None] * rng.standard_normal(eta.shape)
    return d.centre + d.scale * eta.mean(0), d.centre + d.scale * draws


def write(folder, t, d, lam):
    """The split as CSV files for src/mixes.R."""
    folder.mkdir(parents=True, exist_ok=True)
    names = [f"x{i}" for i in range(1, d.Z.shape[1] + 1)]
    train = pd.DataFrame(d.Z, columns=names).assign(y=d.z, mix=t.mix)
    new = pd.DataFrame(d.prep(t.X_new), columns=names).assign(mix=t.mix_new)
    train.to_csv(folder / "train.csv", index=False)
    new.to_csv(folder / "new.csv", index=False)
    pd.DataFrame({"lam": [lam]}).to_csv(folder / "lam.csv", index=False)
