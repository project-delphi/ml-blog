"""No held-out row may touch a fit, a scale, a component or a chosen penalty."""

import numpy as np
import pytest
from fit_scaling import finance, models, sweeps
from fit_scaling.features import Prepare, mix, out_of_fold
from fit_scaling.splits import (
    Split,
    folds,
    purged_folds,
    rows_from_the_future,
    shared_months,
    walk_forward,
)

SMALL = models.Size(trees=10, rounds=10, epochs=5, hidden=8, draws=50)


@pytest.fixture
def rows(rng):
    """A small two-class problem."""
    x = rng.normal(size=(120, 12))
    y = (x[:, 0] + rng.normal(size=120) > 0).astype(int)
    return x, y


def poisoned(x, held_out, rng):
    """The same rows with the held-out ones replaced by absurd values."""
    bad = x.copy()
    bad[held_out] = rng.normal(1e6, 1e6, (len(held_out), x.shape[1]))
    return bad


@pytest.mark.parametrize("components", [None, 5])
def test_scaler_and_components_ignore_held_out_rows(components, rows, rng):
    """Poisoning the held-out rows leaves the means, spreads and axes as they were."""
    x, y = rows
    for split in folds(y, 5, rng, stratify=True):
        clean = Prepare(components).fit(x[split.train])
        dirty = Prepare(components).fit(poisoned(x, split.test, rng)[split.train])
        np.testing.assert_array_equal(clean.mean, dirty.mean)
        np.testing.assert_array_equal(clean.spread, dirty.spread)
        if components:
            np.testing.assert_array_equal(clean.turn, dirty.turn)


@pytest.mark.parametrize("family", list(models.FAMILIES))
@pytest.mark.parametrize("components", [None, 5])
def test_out_of_fold_models_ignore_held_out_rows(family, components, rows, rng):
    """The whole fold (scaler, components, penalty, model) is blind to the scored rows.

    The rows of one fold are poisoned, features and labels alike. The model that will score
    that fold must give the same answers on a fixed set of probes.
    """
    x, y = rows
    splits, probes = folds(y, 4, rng, stratify=True), rng.normal(size=(7, x.shape[1]))
    held_out = splits[0].test
    bad_x, bad_y = poisoned(x, held_out, rng), y.copy()
    bad_y[held_out] = 1 - bad_y[held_out]
    answers = []
    for features, labels in ((x, y), (bad_x, bad_y)):
        seen = {}

        def learn(z, target, fold, seen=seen):
            seen[fold] = models.fit(family, "binary", z, target, 7, SMALL)
            return seen[fold].predict

        def prepare():
            return Prepare(components)

        out_of_fold(learn, features, labels, splits, prepare)
        ready = prepare().fit(features[splits[0].train])
        answers.append(seen[0].predict(ready.transform(probes)))
    np.testing.assert_array_equal(answers[0], answers[1])


def test_the_poison_would_be_noticed(rows, rng):
    """The test above can fail: a scaler fitted on all the rows does change."""
    x, y = rows
    split = folds(y, 5, rng, stratify=True)[0]
    clean, dirty = Prepare().fit(x), Prepare().fit(poisoned(x, split.test, rng))
    assert not np.allclose(clean.mean, dirty.mean)


def test_every_row_is_forecast_once_by_a_model_that_missed_it(rows, rng):
    """Folds are disjoint, complete and stratified."""
    y = np.repeat([0, 1, 2], [70, 40, 13])
    for k in (2, 5):
        splits = folds(y, k, rng, stratify=True)
        assert sorted(np.concatenate([s.test for s in splits])) == list(range(len(y)))
        for split in splits:
            assert not set(split.train) & set(split.test)
            assert len(split.train) + len(split.test) == len(y)
            share = np.bincount(y[split.test], minlength=3)
            assert np.abs(share - np.bincount(y) / k).max() < 1
        sizes = [len(s.test) for s in splits]
        assert max(sizes) - min(sizes) <= 1


# ---- time ------------------------------------------------------------------------------------


@pytest.mark.parametrize("horizon", [1, 3, 12])
@pytest.mark.parametrize("window", [None, 60])
def test_walk_forward_only_uses_finished_outcomes(horizon, window):
    """No training outcome reaches past the month of the first forecast."""
    splits = walk_forward(200, first=80, step=7, horizon=horizon, window=window)
    assert sorted(np.concatenate([s.test for s in splits])) == list(range(80, 200))
    for split in splits:
        assert rows_from_the_future(split, horizon) == 0
        assert shared_months(split, horizon) == 0
        # The rule is not stricter than it has to be: the next row would break it.
        wider = Split(np.append(split.train, split.train.max() + 1), split.test)
        assert rows_from_the_future(wider, horizon) == 1
        if window:
            assert len(split.train) <= window


@pytest.mark.parametrize("horizon", [1, 12])
def test_purged_folds_leave_a_gap(horizon):
    """No outcome is shared, and the embargo keeps the rows whose features look back."""
    splits = purged_folds(300, 5, horizon=horizon, embargo=12)
    for split in splits:
        assert shared_months(split, horizon) == 0
        after = split.train[split.train > split.test.max()]
        if len(after):
            assert after.min() - split.test.max() == horizon + 12


def test_random_folds_share_months(rng):
    """The leak that purging exists to stop is real for overlapping outcomes."""
    split = folds(np.zeros(300), 5, rng, stratify=False)[0]
    assert shared_months(split, 12) > 200
    assert shared_months(split, 1) == 0


def test_monthly_outcomes_come_after_their_features():
    """Changing the future of the market changes no feature, only the outcomes."""
    table = finance._months()
    x, _ = finance.predictors()
    piece = sweeps.Piece("ff-forecast", 0, (1,), schemes=("expanding",))
    rows, y, months = finance._rows(piece)
    t = 300
    np.testing.assert_allclose(y[t], table["factors"][months[t] + 1, 0])
    np.testing.assert_array_equal(rows[t], x[months[t]])
    # The slowest feature of row t is made of the twelve months up to and including t.
    past = table["factors"][months[t] - 11 : months[t] + 1, 0].sum()
    assert rows[t, 3] == pytest.approx(past)


def test_paths_count_their_columns():
    """Every path holds exactly p columns, and noise only where it should."""
    for p in range(1, 50):
        for path in ("signal", "noise", "interleaved"):
            assert sum(mix(path, p, base=10)) == p
    assert mix("signal", 30, 10) == (30, 0)
    assert mix("noise", 30, 10) == (10, 20)
    assert mix("interleaved", 31, 10) == (16, 15)
