"""The splits, the penalised fits and the conformal intervals."""

import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.special import expit
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from bayespay import penalised as P  # noqa: E402
from bayespay.data import LOADERS, Prep  # noqa: E402
from bayespay.splits import make_folds, outer_splits  # noqa: E402


@pytest.fixture(scope="module", params=list(LOADERS))
def data(request):
    return LOADERS[request.param]()


def tuned(data, l1, n=200):
    rows = next(outer_splits(data, 1, 5))[2][:n]
    X, y = data.X[rows], data.y[rows]
    folds = make_folds(
        y, data.groups[rows], P.K_TUNE, np.random.default_rng(0), data.binary
    )
    return P.fit_linear(X, y, folds, data.binary, data.quadratic, l1), X, y


# ---- splits -----------------------------------------------------------------


def test_outer_splits_partition_and_respect_groups(data):
    seen = np.zeros(len(data.y), int)
    for _, _, train, test in outer_splits(data, 2, 5):
        assert len(np.intersect1d(train, test)) == 0
        assert len(train) + len(test) == len(data.y)
        assert not set(data.groups[train]) & set(data.groups[test])
        seen[test] += 1
    assert (seen == 2).all()  # each row is tested once per repeat


def test_training_prefixes_keep_the_class_balance(data):
    if not data.binary:
        pytest.skip("numeric target")
    for _, _, train, _ in outer_splits(data, 2, 5):
        for n in data.sizes:
            assert abs(data.y[train[:n]].mean() - data.y[train].mean()) < 1.5 / n


def test_tuning_folds_respect_groups(data):
    rng = np.random.default_rng(3)
    folds = make_folds(data.y, data.groups, 10, rng, data.binary)
    assert set(folds) == set(range(10))
    for g in np.unique(data.groups):
        assert len(np.unique(folds[data.groups == g])) == 1


def test_scaling_never_sees_held_out_rows(data):
    """Moving the held-out rows a long way must not move the training design."""
    X = data.X.copy()
    train = np.arange(200)
    before = Prep(data.quadratic).fit(X[train])(X[train])
    X[200:] += 1e6
    after = Prep(data.quadratic).fit(X[train])(X[train])
    assert np.array_equal(before, after)


@pytest.mark.parametrize("quadratic", [True, False])
def test_constant_training_column_stays_silent_on_new_rows(quadratic):
    """Both sides must ignore a predictor that never moved in training."""
    rng = np.random.default_rng(0)
    X, new = rng.normal(size=(30, 3)), rng.normal(size=(5, 3))
    X[:, 1] = 4.0
    prep, moved = Prep(quadratic).fit(X), new.copy()
    moved[:, 1] += 100
    assert np.isfinite(prep(new)).all()
    assert np.array_equal(prep(new), prep(moved))


# ---- penalties --------------------------------------------------------------


@pytest.mark.parametrize("l1", [True, False])
def test_penalised_fit_is_optimal_on_the_sum_scale(data, l1):
    """At the optimum the gradient of the summed loss balances the penalty."""
    fit, _, _ = tuned(data, l1)
    eta = fit.intercept + fit.Z @ fit.coef
    fitted = expit(eta) if fit.binary else eta
    pull = fit.Z.T @ (fit.z - fitted)
    scale = np.abs(fit.Z.T @ (fit.z - fit.z.mean())).max()
    assert abs((fit.z - fitted).sum()) < 1e-3 * scale  # the intercept is free
    if l1:
        on = fit.coef != 0
        assert on.any() and not on.all()
        np.testing.assert_allclose(
            pull[on], fit.lam * np.sign(fit.coef[on]), atol=2e-3 * scale
        )
        assert (np.abs(pull[~on]) <= fit.lam + 2e-3 * scale).all()
    else:
        np.testing.assert_allclose(pull, fit.lam * fit.coef, atol=1e-3 * scale)


def test_tuned_penalty_is_inside_the_grid(data):
    for l1 in (True, False):
        fit, _, _ = tuned(data, l1)
        k = int(np.argmin(fit.cv_loss))
        assert 0 < k < len(fit.cv_loss) - 1


# ---- pruning ----------------------------------------------------------------


@pytest.mark.parametrize("binary", [True, False])
def test_pruning_matches_scikit_learn(binary):
    """Every pruned tree equals the one scikit-learn grows at that ccp_alpha."""
    data = LOADERS["cancer" if binary else "concrete"]()
    X, y = data.X[:300], data.y[:300]
    tree = P.Tree(X, y, binary, seed=0)
    steps = np.unique(tree.at[np.isfinite(tree.at)])
    kind = DecisionTreeClassifier if binary else DecisionTreeRegressor
    criterion = "log_loss" if binary else "squared_error"

    def reference(price):
        return kind(
            criterion=criterion, min_samples_leaf=P.MIN_LEAF, random_state=0,
            ccp_alpha=price,
        ).fit(X, y)  # fmt: skip

    # compared between the steps, where rounding cannot decide which tree it is
    for price in np.sqrt(steps[:-1] * steps[1:]):
        model = reference(price)
        ours = tree.predict(data.X, [price])[:, 0]
        if binary:
            t, leaf = model.tree_, model.apply(data.X)
            n = t.n_node_samples[leaf]
            theirs = (t.value[leaf, 0, 1] * n + 1) / (n + 2)
        else:
            theirs = model.predict(data.X)
        np.testing.assert_allclose(ours, theirs, atol=1e-9)
        assert P._n_leaves(tree, price) == model.get_n_leaves()


def test_leaf_chances_are_smoothed_and_bounded():
    data = LOADERS["cancer"]()
    tree = P.Tree(data.X, data.y, True, seed=0)
    p = tree.predict(data.X, [0.0])
    assert p.min() > 0 and p.max() < 1


# ---- conformal intervals ----------------------------------------------------


def test_cv_plus_intervals_cover():
    """About 90% of new rows land inside, and a tenth or less miss each one side."""
    rng = np.random.default_rng(1)
    inside, below = [], []

    def fit(X, y, folds):
        return P.fit_linear(X, y, folds, False, False, False)

    for _ in range(40):
        X = rng.normal(size=(100, 5))
        y = X[:, 0] - X[:, 1] + rng.standard_t(4, 100)
        folds = make_folds(y, np.arange(100), 10, rng, False)
        X_new = rng.normal(size=(200, 5))
        y_new = X_new[:, 0] - X_new[:, 1] + rng.standard_t(4, 200)
        mu, r = P.cv_plus(fit, X, y, folds, np.arange(100), False, X_new, rng)
        lo, hi = P.interval(mu, r, 0.9)
        inside.append(((lo <= y_new) & (y_new <= hi)).mean())
        below.append((y_new <= P.quantile(mu, r, 10 / 11)).mean())
    assert 0.88 < np.mean(inside) < 0.94
    assert 10 / 11 - 0.02 < np.mean(below) < 10 / 11 + 0.03


def test_cv_plus_never_shows_a_model_its_own_calibration_rows():
    """The model that scores a row must have been fitted without that row's group."""
    data = LOADERS["concrete"]()
    rows = np.arange(150)
    X, y, g = data.X[rows], data.y[rows], data.groups[rows]
    X = np.column_stack([X, rows])  # carry the row number along
    rng = np.random.default_rng(0)
    folds = make_folds(y, g, 10, rng, False)
    log = []

    class Spy:
        def __init__(self, X):
            self.rows = X[:, -1].astype(int)

        def predict(self, X):
            log.append((self.rows, X[:, -1].astype(int)))
            return np.zeros(len(X))

    P.cv_plus(lambda X, y, f: Spy(X), X, y, folds, g, False, X[:1], rng)
    for trained_on, scored in log[::2]:  # calls alternate: held-out rows, new rows
        assert not set(g[trained_on]) & set(g[scored])
