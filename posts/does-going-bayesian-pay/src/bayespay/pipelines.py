"""From training rows to a predictive distribution, once per side of each pair."""

from dataclasses import dataclass

import numpy as np

from . import bcart, penalised, posterior
from .posterior import Chance, Draws, split_rhat

FAMILIES = ("L1", "L2", "tree")


@dataclass
class Conformal:
    """A point forecast with CV+ bounds around it."""

    mean: np.ndarray
    mu: np.ndarray
    resid: np.ndarray

    def quantile(self, q):
        return penalised.quantile(self.mu, self.resid, q)

    def interval(self, level):
        return penalised.interval(self.mu, self.resid, level)


def fit_penalised(family, data, X, y, folds, seed=0):
    if family == "tree":
        return penalised.fit_cart(X, y, folds, data.binary, seed)
    return penalised.fit_linear(
        X, y, folds, data.binary, data.quadratic, family == "L1"
    )


def conformal(refit, data, X, y, groups, folds, X_new, mean, seed):
    mu, resid = penalised.cv_plus(
        refit, X, y, folds, groups, data.binary, X_new, np.random.default_rng(seed)
    )
    return Conformal(mean, mu, resid)


def predict_penalised(family, data, X, y, groups, folds, X_new, seed):
    """The tuned fit, and its predictions; numeric ones carry conformal bounds."""
    fit = fit_penalised(family, data, X, y, folds)
    mean = fit.predict(X_new)
    if data.binary:
        return fit, Chance(mean)

    def refit(X, y, folds):
        return fit_penalised(family, data, X, y, folds)

    return fit, conformal(refit, data, X, y, groups, folds, X_new, mean, seed)


def predict_bagged(data, X, y, groups, folds, X_new, seed):
    def refit(X, y, folds):
        return penalised.Bagged(X, y, data.binary, seed)

    mean = refit(X, y, folds).predict(X_new)
    if data.binary:
        return Chance(mean)
    return conformal(refit, data, X, y, groups, folds, X_new, mean, seed)


def predict_bayes(family, data, fit, X_new, learned, seed, check=False):
    """`fit` supplies the design, and the penalty unless the prior scale is learned."""
    l1 = family == "L1"
    if data.binary:
        return posterior.logistic(fit, X_new, l1, learned, seed, check)
    if l1:
        return posterior.lasso(fit, X_new, learned, seed, check)
    if learned:
        return posterior.ridge_learned(fit, X_new, seed)
    return posterior.ridge_matched(fit, X_new)


# 20 restarts of 12,000 steps: 4,000 to settle, then every 80th tree
TREE = dict(alpha=0.95, beta=1.0, chains=20, burn=4000, keep=100, thin=80)
# the same with a deeper or a shallower tree prior, and a shorter or a longer run
TREE_CHECKS = {
    "deeper": dict(beta=0.5),
    "shallower": dict(beta=2.0),
    "short": dict(burn=1000, thin=20),
    "long": dict(burn=20_000, thin=400),
}


def predict_bayes_tree(data, X, y, X_new, seed, **changes):
    out = bcart.sample(X, y, X_new, data.binary, seed=seed, **{**TREE, **changes})
    rhat = split_rhat(out["logpost"])  # restarts sit in different modes: far above 1
    if data.binary:
        return Chance(out["mean"], rhat)
    return Draws(out["mean"], out["draws"], rhat)
