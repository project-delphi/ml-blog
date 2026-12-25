"""The point-estimate side: lasso, ridge, L1 and L2 logistic regression, CART.

Every strength is chosen by cross-validation inside the training rows, with scaling
refitted in each fold. Penalties are written on the sum scale, so that a strength is
also a prior and means the same in a fold as in the full training set:

- lasso:     RSS / 2 + lam * |b|_1
- ridge:     RSS / 2 + lam * |b|^2 / 2
- logistic:  sum of log losses + lam * |b|_1, or + lam * |b|^2 / 2

The intercept is never penalised. Numeric targets are standardised first.
"""

import warnings
from dataclasses import dataclass

import numpy as np
from numba import njit
from scipy.special import expit
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression, lasso_path
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor

from .data import Prep
from .splits import make_folds

K_TUNE = 10
MIN_LEAF = 5


def log_loss_rows(y, p):
    p = np.clip(p, 1e-15, 1 - 1e-15)
    return -(y * np.log(p) + (1 - y) * np.log1p(-p))


# ---- linear models ----------------------------------------------------------


def _ridge(Z, z, lams):
    U, s, Vt = np.linalg.svd(Z, full_matrices=False)
    return Vt.T @ ((s * (U.T @ z))[:, None] / (s[:, None] ** 2 + lams))


def _lasso(Z, z, lams, tol=1e-4, max_iter=5_000):
    # scikit-learn divides the squared error by n and expects decreasing penalties
    order = np.argsort(lams)[::-1]
    _, coef, _ = lasso_path(
        Z, z, alphas=lams[order] / len(z), tol=tol, max_iter=max_iter
    )
    out = np.empty_like(coef)
    out[:, order] = coef
    return out


def _logistic(Z, y, lams, l1, tol=1e-5):
    """Intercept in row 0; warm-started from the strongest penalty down."""
    model = LogisticRegression(
        l1_ratio=1.0 if l1 else 0.0, tol=tol, max_iter=500, warm_start=True,
        solver=("newton-cd-gram" if Z.shape[0] >= Z.shape[1] else "newton-cd")
        if l1
        else "newton-cholesky",
    )  # fmt: skip
    out = np.empty((Z.shape[1] + 1, len(lams)))
    for k in np.argsort(lams)[::-1]:
        model.set_params(alpha=float(lams[k])).fit(Z, y)
        out[0, k], out[1:, k] = model.intercept_[0], model.coef_[0]
    return out


@dataclass
class Linear:
    """A tuned linear fit. `lam` and the design are what the matched prior reuses."""

    prep: Prep
    coef: np.ndarray
    intercept: float
    centre: float
    scale: float
    lam: float
    Z: np.ndarray
    z: np.ndarray
    binary: bool
    cv_loss: np.ndarray = None
    oof: np.ndarray = None  # predictions for each training row by a fit without it

    def predict(self, X):
        eta = self.intercept + self.prep(X) @ self.coef
        return expit(eta) if self.binary else self.centre + self.scale * eta


def _grid(Z, z, binary, l1):
    if l1:  # from the penalty that empties the model down four decades
        return np.abs(Z.T @ (z - z.mean())).max() * np.logspace(0, -4, 41)
    return np.logspace(-3, 3, 37) if binary else np.logspace(-3, 5, 49)


def design(X, y, binary, quadratic):
    """The standardised problem, with nothing tuned or fitted yet."""
    prep = Prep(quadratic).fit(X)
    centre, scale = (0.0, 1.0) if binary else (y.mean(), y.std())
    Z = prep(X)
    zero = np.zeros(Z.shape[1])
    return Linear(prep, zero, 0.0, centre, scale, 1.0, Z, (y - centre) / scale, binary)


def fit_linear(X, y, folds, binary, quadratic, l1):
    fit = design(X, y, binary, quadratic)
    lams = _grid(fit.Z, fit.z, binary, l1)
    held_out = np.empty((len(y), len(lams)))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", ConvergenceWarning)
        for k in np.unique(folds):
            held = folds == k
            part = design(X[~held], y[~held], binary, quadratic)
            Zh = part.prep(X[held])
            if binary:
                b = _logistic(part.Z, part.z, lams, l1)
                held_out[held] = expit(b[0] + Zh @ b[1:])
            else:
                b = (_lasso if l1 else _ridge)(part.Z, part.z, lams)
                held_out[held] = part.centre + part.scale * (Zh @ b)
        target = y[:, None]
        loss = log_loss_rows(target, held_out) if binary else (target - held_out) ** 2
        fit.cv_loss = loss.mean(0)
        k = int(np.argmin(fit.cv_loss))
        fit.lam, fit.oof = lams[k], held_out[:, k]
        best = lams[[k]]
        if binary:
            b = _logistic(fit.Z, fit.z, best, l1, tol=1e-9)[:, 0]
            fit.intercept, fit.coef = float(b[0]), b[1:]
        elif l1:
            fit.coef = _lasso(fit.Z, fit.z, best, tol=1e-12, max_iter=100_000)[:, 0]
        else:
            fit.coef = _ridge(fit.Z, fit.z, best)[:, 0]
    return fit


# ---- CART with weakest-link pruning -----------------------------------------


@njit(cache=True)
def _collapse(left, right, risk):
    """The complexity price at which each node turns into a leaf (Breiman, 1984)."""
    n = left.size
    at = np.full(n, np.inf)
    gone = np.zeros(n, np.bool_)  # inside a branch that is already cut off
    price = 0.0
    while True:
        leaves, branch = np.zeros(n), np.zeros(n)
        # children come after their parent, so a backward pass sums the branches
        best = np.inf
        for t in range(n - 1, -1, -1):
            if gone[t]:
                continue
            if left[t] < 0 or at[t] < np.inf:
                leaves[t], branch[t] = 1, risk[t]
                continue
            leaves[t] = leaves[left[t]] + leaves[right[t]]
            branch[t] = branch[left[t]] + branch[right[t]]
            best = min(best, (risk[t] - branch[t]) / (leaves[t] - 1))
        if best == np.inf:
            return at
        price = max(price, best)
        for t in range(n):
            if gone[t]:
                continue
            is_leaf = left[t] < 0 or at[t] < np.inf
            if not is_leaf:
                if (risk[t] - branch[t]) / (leaves[t] - 1) <= price * (
                    1 + 1e-12
                ) + 1e-15:
                    at[t] = price
                    is_leaf = True
            if is_leaf and left[t] >= 0:
                gone[left[t]] = gone[right[t]] = True
            # `gone` spreads downwards because children come later
        for t in range(n):
            if gone[t] and left[t] >= 0:
                gone[left[t]] = gone[right[t]] = True


@njit(cache=True)
def _walk(X, feature, threshold, left, right, value, at, prices):
    """Predictions of the tree pruned at each price: stop at the first cheap node."""
    out = np.empty((X.shape[0], prices.size))
    for i in range(X.shape[0]):
        for k in range(prices.size):
            t = 0
            while left[t] >= 0 and at[t] > prices[k]:
                t = left[t] if X[i, feature[t]] <= threshold[t] else right[t]
            out[i, k] = value[t]
    return out


class Tree:
    """One grown CART, with the price of every branch."""

    def __init__(self, X, y, binary, seed):
        kind = DecisionTreeClassifier if binary else DecisionTreeRegressor
        criterion = "log_loss" if binary else "squared_error"
        model = kind(criterion=criterion, min_samples_leaf=MIN_LEAF, random_state=seed)
        t = model.fit(X, y).tree_
        n = t.n_node_samples
        if binary:  # leaf chances shrink by the Beta(1, 1) prior the Bayes tree has
            share = t.value[:, 0, 1] / t.value[:, 0].sum(1)
            self.value = (np.rint(share * n) + 1) / (n + 2)
        else:
            self.value = t.value[:, 0, 0].copy()
        self.feature, self.threshold = t.feature.copy(), t.threshold.copy()
        self.left, self.right = t.children_left.copy(), t.children_right.copy()
        self.at = _collapse(self.left, self.right, t.impurity * n / n[0])

    def predict(self, X, prices):
        return _walk(
            np.asarray(X, float), self.feature, self.threshold, self.left, self.right,
            self.value, self.at, np.asarray(prices, float),
        )  # fmt: skip


@dataclass
class Cart:
    tree: Tree
    price: float
    leaves: int
    oof: np.ndarray

    def predict(self, X):
        return self.tree.predict(X, [self.price])[:, 0]


def fit_cart(X, y, folds, binary, seed=0):
    full = Tree(X, y, binary, seed)
    steps = np.unique(np.concatenate([[0.0], full.at[np.isfinite(full.at)]]))
    # Breiman's candidates: geometric means of neighbours, and the root-only tree
    prices = np.append(np.sqrt(steps[:-1] * steps[1:]), steps[-1])
    oof = np.empty((len(y), len(prices)))
    for k in np.unique(folds):
        held = folds == k
        oof[held] = Tree(X[~held], y[~held], binary, seed).predict(X[held], prices)
    target = y[:, None]
    loss = (log_loss_rows(target, oof) if binary else (target - oof) ** 2).mean(0)
    k = np.flatnonzero(loss == loss.min())[-1]  # ties go to fewer leaves
    return Cart(full, prices[k], _n_leaves(full, prices[k]), oof[:, k])


def _n_leaves(tree, price):
    count, stack = 0, [0]
    while stack:
        t = stack.pop()
        if tree.left[t] < 0 or tree.at[t] <= price:
            count += 1
        else:
            stack += [tree.left[t], tree.right[t]]
    return count


# ---- bagged CART, the averaging that needs no prior -------------------------


class Bagged:
    """Unpruned CARTs on bootstrap resamples, averaged, with the same leaf rules."""

    def __init__(self, X, y, binary, seed, trees=500):
        kind = RandomForestClassifier if binary else RandomForestRegressor
        self.model = kind(
            n_estimators=trees, max_features=None, min_samples_leaf=MIN_LEAF,
            criterion="log_loss" if binary else "squared_error", random_state=seed,
        ).fit(X, y)  # fmt: skip
        self.binary = binary

    def predict(self, X):
        if not self.binary:
            return self.model.predict(X)
        total = np.zeros(len(X))
        for est in self.model.estimators_:
            t = est.tree_
            n = t.weighted_n_node_samples
            share = t.value[:, 0, 1] / t.value[:, 0].sum(1)
            total += ((share * n + 1) / (n + 2))[est.apply(X)]
        return total / len(self.model.estimators_)


# ---- conformal intervals ----------------------------------------------------


def cv_plus(fit, X, y, folds, groups, binary, X_new, rng):
    """CV+ (Barber et al., 2021) around a whole pipeline, tuning included.

    Each fold's rows are predicted by a model that never saw them, not even to tune.
    Returns that model's predictions for the new rows and the signed residuals.
    """
    mu, resid = np.empty((len(y), len(X_new))), np.empty(len(y))
    for k in np.unique(folds):
        rest, held = np.flatnonzero(folds != k), np.flatnonzero(folds == k)
        inner = make_folds(y[rest], groups[rest], K_TUNE, rng, binary)
        model = fit(X[rest], y[rest], inner)
        resid[held] = y[held] - model.predict(X[held])
        mu[held] = model.predict(X_new)
    return mu, resid


def interval(mu, resid, level):
    """The two-sided CV+ interval: order statistics of prediction -/+ |residual|."""
    n, miss = len(resid), 1 - level
    r = np.abs(resid)[:, None]
    lo = max(int(np.floor(miss * (n + 1))), 1)
    hi = min(int(np.ceil(level * (n + 1))), n)
    return np.sort(mu - r, 0)[lo - 1], np.sort(mu + r, 0)[hi - 1]


def quantile(mu, resid, q):
    """A one-sided CV+ bound at level q, rounded to the cautious side."""
    n = len(resid)
    k = np.floor(q * (n + 1)) if q < 0.5 else np.ceil(q * (n + 1))
    return np.sort(mu + resid[:, None], 0)[int(np.clip(k, 1, n)) - 1]
