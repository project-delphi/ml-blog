"""The post's table of penalty units, checked in the tools themselves.

    ../../.venv-going-bayesian/bin/python -m pytest tests -q

The R half needs the environment in series/going-bayesian/R/environment.yml.
"""

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scipy.optimize import linprog, minimize
from scipy.special import expit
from scipy.stats import laplace, norm
from sklearn.linear_model import Lasso, LogisticRegression, Ridge
from sklearn.utils.estimator_checks import check_estimator

POST = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(POST / "src"))
import my_glmnet  # noqa: E402
import python_tools  # noqa: E402
import shared  # noqa: E402

LAM = 7.0  # the total strength that every tool is asked for

R = r"""
suppressMessages(library(glmnet))
args <- commandArgs(trailingOnly = TRUE)
d <- read.csv(args[1])
lam <- as.numeric(args[2])
X <- as.matrix(d[grep("^x", names(d))])
n <- nrow(X)
fit <- function(y, alpha, family, times = 1) {
  m <- glmnet(X, y, family = family, alpha = alpha, lambda = lam / n * times,
              standardize = FALSE, thresh = 1e-20, maxit = 1e7)
  unname(as.vector(coef(m)))
}
sd_n <- function(v) sqrt(mean((v - mean(v))^2))
out <- list(
  L1 = fit(d$z, 1, "gaussian"), L2 = fit(d$z, 0, "gaussian"),
  L1_raw = fit(d$raw, 1, "gaussian"), L2_raw = fit(d$raw, 0, "gaussian"),
  L2_raw_fixed = fit(d$raw, 0, "gaussian", sd_n(d$raw)),
  L1_class = fit(d$class, 1, "binomial"), L2_class = fit(d$class, 0, "binomial"),
  alpha = formals(glmnet)$alpha, standardize = formals(glmnet)$standardize,
  s = eval(formals(glmnet:::predict.cv.glmnet)$s)[1]
)
cat(jsonlite::toJSON(out, digits = NA, auto_unbox = TRUE))
"""


@pytest.fixture(scope="module")
def problem():
    rng = np.random.default_rng(0)
    X = rng.normal(size=(120, 6)) @ (np.eye(6) + 0.4)
    X = (X - X.mean(0)) / X.std(0)
    raw = 50 + 20 * (X @ [1, 0.5, 0, 0, -0.7, 0] + rng.normal(size=120))
    z = (raw - raw.mean()) / raw.std()
    return X, z, raw, (rng.random(120) < expit(1.5 * z)).astype(int)


@pytest.fixture(scope="module")
def glmnet(problem, tmp_path_factory):
    if not shared.RSCRIPT.exists():
        pytest.skip("no R environment")
    X, z, raw, label = problem
    path = tmp_path_factory.mktemp("r") / "d.csv"
    frame = pd.DataFrame(X, columns=[f"x{i}" for i in range(X.shape[1])])
    frame.assign(z=z, raw=raw, **{"class": label}).to_csv(path, index=False)
    script = path.with_name("fit.R")
    script.write_text(R)
    done = subprocess.run(
        [shared.RSCRIPT, "--vanilla", script, path, str(LAM)],
        capture_output=True, text=True, check=True,
    )  # fmt: skip
    return {
        k: np.array(v) if isinstance(v, list) else v
        for k, v in json.loads(done.stdout).items()
    }


def objective(X, y, binary, l1):
    """Misfit + LAM * penalty, written out from the post's formulas."""

    def value(b):
        eta = b[0] + X @ b[1:]
        misfit = (
            (np.logaddexp(0, eta) - y * eta).sum()
            if binary
            else ((y - eta) ** 2).sum() / 2
        )
        return misfit + LAM * (np.abs(b[1:]).sum() if l1 else (b[1:] ** 2).sum() / 2)

    return value


def scikit_learn(X, y, binary, l1):
    if binary:
        m = LogisticRegression(alpha=LAM, l1_ratio=float(l1), tol=1e-10, max_iter=10_000,
                               solver="newton-cd-gram" if l1 else "newton-cholesky")  # fmt: skip
        m.fit(X, y)
        return np.r_[m.intercept_, m.coef_[0]]
    m = (
        Lasso(alpha=LAM / len(y), tol=1e-12, max_iter=100_000)
        if l1
        else Ridge(alpha=LAM)
    )
    m.fit(X, y)
    return np.r_[m.intercept_, m.coef_]


@pytest.mark.parametrize("binary", [False, True])
@pytest.mark.parametrize("l1", [False, True])
def test_scikit_learn_minimises_the_objective(problem, binary, l1):
    X, z, _, label = problem
    y = label if binary else z
    b, value = scikit_learn(X, y, binary, l1), objective(X, y, binary, l1)
    best = min(
        minimize(
            value,
            start,
            method="Powell",
            options=dict(xtol=1e-9, ftol=1e-13, maxiter=20_000),
        ).fun
        for start in (b, np.zeros(len(b)))
    )
    assert value(b) <= best + 1e-6


@pytest.mark.parametrize("binary", [False, True])
@pytest.mark.parametrize("l1", [False, True])
def test_glmnet_agrees_when_lambda_is_divided_by_n(problem, glmnet, binary, l1):
    X, z, _, label = problem
    ours = scikit_learn(X, label if binary else z, binary, l1)
    theirs = glmnet[("L1" if l1 else "L2") + "_class" * binary]
    np.testing.assert_allclose(theirs, ours, atol=2e-5)


def test_an_outcome_in_its_own_units_changes_ridge_only(problem, glmnet):
    X, _, raw, _ = problem
    lasso, ridge = (scikit_learn(X, raw, False, l1) for l1 in (True, False))
    np.testing.assert_allclose(glmnet["L1_raw"], lasso, atol=1e-3)
    assert np.abs(glmnet["L2_raw"] - ridge).max() > 0.1
    np.testing.assert_allclose(glmnet["L2_raw_fixed"], ridge, atol=1e-3)


def test_glmnet_defaults(glmnet):
    assert glmnet["alpha"] == 1 and glmnet["standardize"] is True
    assert glmnet["s"] == "lambda.1se"


def test_scikit_learn_shrinks_by_default():
    assert LogisticRegression().alpha == 1.0 and LogisticRegression().l1_ratio == 0.0


@pytest.mark.parametrize("binary", [False, True])
@pytest.mark.parametrize("l1", [False, True])
def test_the_prior_peaks_where_the_penalty_does(problem, binary, l1):
    """The log prior in the Stan program is -lam * penalty / sigma^2, up to a constant."""
    program = python_tools.stan_program("L1" if l1 else "L2", binary)
    sigma, b = 1.0 if binary else 0.7, np.linspace(-2, 2, 9)
    if l1:
        scale = sigma**2 / LAM
        log_prior = -np.abs(b) / scale
        assert (
            "double_exponential(0, 1 / lambda)"
            if binary
            else "double_exponential(0, square(sigma) / lambda)"
        ) in program
    else:
        sd = sigma / np.sqrt(LAM)
        log_prior = -(b**2) / (2 * sd**2)
        assert (
            "normal(0, 1 / sqrt(lambda))"
            if binary
            else "normal(0, sigma / sqrt(lambda))"
        ) in program
    penalty = np.abs(b) if l1 else b**2 / 2
    np.testing.assert_allclose(log_prior, -LAM * penalty / sigma**2)


def test_a_matrix_survives_the_trip_to_r_and_back(tmp_path):
    X = np.arange(12.0).reshape(4, 3)
    (tmp_path / "x.bin").write_bytes(X.astype("<f8").tobytes(order="F"))
    np.testing.assert_array_equal(shared.read(tmp_path / "x.bin", 3), X)


def test_splits_are_part_1s():
    from bayespay.splits import outer_splits

    split = shared.load("concrete", 1, 2)
    _, _, train, test = list(outer_splits(split.data, 5, 5))[7]
    assert len(split.z) == len(train)
    np.testing.assert_array_equal(split.y_new, split.data.y[test])
    np.testing.assert_allclose(
        split.centre + split.scale * split.z, split.data.y[train]
    )


def test_a_plane_separates_the_cancer_classes():
    """All rows can be separated, so any training set can: no flat posterior exists."""
    data = shared.LOADERS["cancer"]()
    Z = (data.X - data.X.mean(0)) / data.X.std(0)
    side = np.where(data.y == 1, 1.0, -1.0)[:, None]
    A = -side * np.column_stack([Z, np.ones(len(Z))])  # side * (w.x + b) >= 1
    found = linprog(
        np.zeros(A.shape[1]), A_ub=A, b_ub=-np.ones(len(A)), bounds=(None, None)
    )
    assert found.status == 0 and (A @ found.x <= -1 + 1e-6).all()


# ---- glmnet's alpha ------------------------------------------------------------


@pytest.mark.parametrize("alpha", [0, 0.4, 1])
def test_my_glmnet_minimises_the_printed_formula(problem, alpha):
    X, z, _, _ = problem
    lam = LAM / len(z)

    def value(b):
        mix = alpha * np.abs(b).sum() + (1 - alpha) / 2 * (b**2).sum()
        return ((z - X @ b) ** 2).sum() / 2 / len(z) + lam * mix

    b = my_glmnet.MyGLMNET(alpha, lam).fit(X, z).coef_
    options = dict(xtol=1e-9, ftol=1e-13, maxiter=20_000)
    best = min(
        minimize(value, start, method="Powell", options=options).fun
        for start in (b, np.zeros(len(b)))
    )
    assert value(b) <= best + 1e-9


def test_my_glmnet_gives_rs_answer_in_the_datas_own_units(problem):
    if not shared.RSCRIPT.exists():
        pytest.skip("no R environment")
    X, _, raw, _ = problem
    still = np.full((len(X), 2), [4, 0.1])  # columns that never change
    X = np.column_stack([3 + X * [1, 10, 0.1, 1, 5, 1], still])
    assert X[:, -1].std() > 0  # rounding, which must not count as a spread
    pairs = [(alpha, lam) for alpha in (0, 0.3, 1) for lam in (0.5, 5)]
    theirs = my_glmnet.glmnet(X, raw, pairs, shared.RSCRIPT)
    unit = np.r_[1, X.std(0)] / raw.std()  # to standard deviations
    for (alpha, lam), row in zip(pairs, theirs):
        ours = my_glmnet.MyGLMNET(alpha, lam).fit(X, raw)
        gap = np.r_[ours.intercept_, ours.coef_] - row
        np.testing.assert_allclose(gap[1:] * unit[1:], 0, atol=1e-5)
        np.testing.assert_allclose(ours.predict(X), row[0] + X @ row[1:], atol=1e-3)
        assert (ours.coef_[-2:] == 0).all() and (row[-2:] == 0).all()


def test_my_glmnet_follows_scikit_learns_rules():
    check_estimator(my_glmnet.MyGLMNET())


@pytest.mark.parametrize("alpha", [0.25, 0.8])
def test_the_elastic_nets_prior_is_a_laplace_times_a_gaussian(alpha):
    b = np.linspace(-2, 2, 9)  # b[4] is 0, where the penalty is too
    log_prior = laplace.logpdf(b, scale=1 / (LAM * alpha))
    log_prior += norm.logpdf(b, scale=1 / np.sqrt(LAM * (1 - alpha)))
    penalty = LAM * (alpha * np.abs(b) + (1 - alpha) / 2 * b**2)
    np.testing.assert_allclose(log_prior - log_prior[4], -penalty, atol=1e-12)


# ---- more data, same penalty --------------------------------------------------

FADE = r"""
suppressMessages(library(glmnet))
d <- read.csv(commandArgs(trailingOnly = TRUE)[1])
z <- function(v) (v - mean(v)) / sqrt(mean((v - mean(v))^2))
kept <- sapply(c(10, 100, nrow(d)), function(n) {
  x <- z(d$bmi[1:n])
  y <- z(d$y[1:n])
  X <- cbind(x, 0) # glmnet wants two columns
  ridge <- function(lambda) {
    coef(glmnet(X, y, alpha = 0, lambda = lambda, standardize = FALSE, thresh = 1e-20))[2]
  }
  c(ridge(10 / n), ridge(1)) / coef(lm(y ~ x))[2]
})
cat(jsonlite::toJSON(kept, digits = NA))
"""


@pytest.fixture(scope="module")
def queue():
    """Body mass and progression of the diabetes patients, in the post's order."""
    data = shared.LOADERS["diabetes"]()
    order = np.random.default_rng(0).permutation(len(data.y))
    return data.X[order, 2], data.y[order]


def test_glmnet_fades_only_if_lambda_is_divided_by_n(queue, tmp_path):
    if not shared.RSCRIPT.exists():
        pytest.skip("no R environment")
    pd.DataFrame(dict(bmi=queue[0], y=queue[1])).to_csv(tmp_path / "d.csv", index=False)
    (tmp_path / "fade.R").write_text(FADE)
    done = subprocess.run(
        [shared.RSCRIPT, "--vanilla", tmp_path / "fade.R", tmp_path / "d.csv"],
        capture_output=True, text=True, check=True,
    )  # fmt: skip
    total, per_row = json.loads(done.stdout)
    np.testing.assert_allclose(total, [10 / 20, 100 / 110, 442 / 452], rtol=1e-6)
    np.testing.assert_allclose(per_row, 0.5, rtol=1e-6)


@pytest.mark.parametrize("n", [10, 100])
def test_the_posterior_mean_is_ridge_with_the_total_held(queue, n):
    """Under the Stan program's prior, normal(0, sigma / sqrt(lambda)), sigma unknown."""
    x, y = ((v[:n] - v[:n].mean()) / v[:n].std() for v in queue)
    b, sigma = np.meshgrid(np.linspace(-6, 6, 6001), np.geomspace(0.2, 10, 600))
    rss = y @ y - 2 * b * (x @ y) + b**2 * (x @ x)
    log_post = -(n + 1) * np.log(sigma) - (rss + 10 * b**2) / (2 * sigma**2)
    weight = np.exp(log_post - log_post.max()) * sigma  # an even grid in log sigma
    np.testing.assert_allclose(
        (b * weight).sum() / weight.sum(), x @ y / (n + 10), atol=1e-6
    )


# ---- the committed results ----------------------------------------------------


def cached(name):
    path = POST / "cache" / name
    if not path.exists():
        pytest.skip(f"no {name}")
    return pd.read_csv(path)


def test_cells_are_complete():
    cells = cached("cells.csv")
    assert not cells.duplicated(["data", "repeat", "fold", "family", "tool"]).any()
    counts = cells.groupby(["data", "family", "tool"]).size()
    assert (counts == 25).all() and len(counts) == 4 * (2 * 5 + 1)


def test_every_tool_found_the_same_posterior():
    tools = cached("tools.csv").set_index("tool")
    assert len(tools) == 10
    assert tools.gap.drop("PyStan").dropna().max() < 0.15  # posterior SDs
