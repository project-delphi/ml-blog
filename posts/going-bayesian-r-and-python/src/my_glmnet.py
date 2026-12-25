"""glmnet's arguments and arithmetic as a scikit-learn estimator, checked against glmnet.

    ../../.venv-going-bayesian/bin/python src/my_glmnet.py

Fits both to the diabetes data in their own units, over a grid of `alpha` and `lambda`,
then tunes the two arguments together. Writes `cache/my_glmnet.json`. The post prints the
lines between `# [name]` and the next mark, so what it shows is what ran.
"""

import json
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

# [class]
from sklearn.base import BaseEstimator, RegressorMixin
from sklearn.linear_model import ElasticNet
from sklearn.utils.validation import check_is_fitted, validate_data


class MyGLMNET(RegressorMixin, BaseEstimator):
    """glmnet for a numeric outcome, at one `lambda`."""

    def __init__(self, alpha=1.0, lam=0.1):
        self.alpha = alpha  # the share of L1
        self.lam = lam  # `lambda` is a reserved word in Python

    def fit(self, X, y):
        X, y = validate_data(self, X, y, y_numeric=True)
        # glmnet first gives the inputs and the outcome a spread of 1
        x_sd, y_sd = X.std(axis=0), y.std() or 1
        # and skips any column that never changes
        x_sd[(X == X[0]).all(axis=0)] = float("inf")
        net = ElasticNet(
            alpha=self.lam / y_sd, l1_ratio=self.alpha, tol=1e-8, max_iter=100_000
        )
        net.fit(X / x_sd, y / y_sd)
        # then returns the coefficients in the data's own units
        self.coef_ = net.coef_ * y_sd / x_sd
        self.intercept_ = net.intercept_ * y_sd
        return self

    def predict(self, X):
        check_is_fitted(self)
        return self.intercept_ + validate_data(self, X, reset=False) @ self.coef_


# [end]


def tune(X, y, folds):
    # [search]
    from sklearn.model_selection import GridSearchCV

    grid = {"alpha": np.linspace(0, 1, 11), "lam": np.geomspace(50, 0.01, 60)}
    search = GridSearchCV(MyGLMNET(), grid, cv=folds, scoring="neg_mean_squared_error")
    search.fit(X, y)
    # [end]
    return search


R = r"""
suppressMessages(library(glmnet))
args <- commandArgs(trailingOnly = TRUE)
d <- read.csv(args[1])
pairs <- read.csv(args[2])
X <- as.matrix(d[names(d) != "y"])
fits <- mapply(function(alpha, lambda) {
  as.vector(coef(glmnet(X, d$y, alpha = alpha, lambda = lambda,
                        control = list(thresh = 1e-14))))
}, pairs$alpha, pairs$lambda)
cat(jsonlite::toJSON(t(fits), digits = NA))
"""


def glmnet(X, y, pairs, rscript):
    """R's intercept and coefficients, one row per (alpha, lambda)."""
    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder)
        pd.DataFrame(X).assign(y=np.asarray(y)).to_csv(folder / "d.csv", index=False)
        pairs = pd.DataFrame(pairs, columns=["alpha", "lambda"])
        pairs.to_csv(folder / "pairs.csv", index=False)
        (folder / "fit.R").write_text(R)
        done = subprocess.run(
            [rscript, "--vanilla", *(folder / f for f in ("fit.R", "d.csv", "pairs.csv"))],
            capture_output=True, text=True, check=True,
        )  # fmt: skip
    return np.array(json.loads(done.stdout))


if __name__ == "__main__":
    import shared
    from bayespay.splits import make_folds
    from sklearn.datasets import load_diabetes

    frame = load_diabetes(as_frame=True, scaled=False).frame
    X, y = frame.drop(columns="target"), frame["target"]
    pairs = [(a, lam) for a in (0, 0.2, 0.5, 0.8, 1) for lam in (0.1, 1, 5, 20)]
    theirs = glmnet(X, y, pairs, shared.RSCRIPT)
    ours = [MyGLMNET(a, lam).fit(X, y).coef_ for a, lam in pairs]
    unit = (X.std(ddof=0) / y.std(ddof=0)).to_numpy()  # to standard deviations
    gap = np.abs((np.array(ours) - theirs[:, 1:]) * unit).max()

    fold = make_folds(
        y.to_numpy(), np.arange(len(y)), 10, np.random.default_rng(1), False
    )
    folds = [(np.flatnonzero(fold != k), np.flatnonzero(fold == k)) for k in range(10)]
    search = tune(X, y, folds)
    runs = pd.DataFrame(search.cv_results_)
    rmse = np.sqrt(
        -runs.groupby("param_alpha").mean_test_score.max()
    )  # best `lam` for each
    print((100 * (rmse / rmse.min() - 1)).round(4).to_string())
    out = dict(
        pairs=len(pairs), gap=float(gap), best=float(round(search.best_params_["alpha"], 2)),
        range_percent=float(100 * (rmse.max() / rmse.min() - 1)),
    )  # fmt: skip
    print(out)
    (shared.POST / "cache" / "my_glmnet.json").write_text(
        json.dumps(out, indent=1) + "\n"
    )
