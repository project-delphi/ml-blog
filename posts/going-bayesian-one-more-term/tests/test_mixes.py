"""The two questions, the ridge with two strengths, and the committed results.

../../.venv-going-bayesian/bin/python -m pytest tests -q
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

POST = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(POST / "src"))
import mixes  # noqa: E402
from bayespay.splits import outer_splits  # noqa: E402


def columns(t):
    return np.column_stack([t.X, t.mix]), np.column_stack([t.X_new, t.mix_new])


# ---- the questions ------------------------------------------------------------


def test_new_mixes_were_never_seen_and_splits_are_part_1s():
    splits = list(outer_splits(mixes.DATA, 5, 5))
    for k in (0, 7, 24):
        t = mixes.load("new", *divmod(k, 5))
        assert not t.known.any()
        np.testing.assert_array_equal(t.y_new, mixes.DATA.y[splits[k][3]])


def test_known_mixes_have_other_tests_in_training():
    seen = np.zeros(len(mixes.DATA.y), int)
    for f in range(5):
        t = mixes.load("known", 1, f)
        assert len(t.y) + len(t.y_new) == len(mixes.DATA.y)
        assert set(t.mix_new[t.known]) <= set(t.mix)
        assert not set(t.mix_new[~t.known]) & set(t.mix)
        seen += len(t.y_new)
    assert (seen == len(mixes.DATA.y)).all()


def test_few_held_out_tests_have_a_twin_of_the_same_age():
    """The post says about 2% do."""
    twins = total = 0
    for k in range(25):
        t = mixes.load("known", *divmod(k, 5))
        trained = set(zip(t.mix, t.X[:, 7].round(6)))
        twins += sum(x in trained for x in zip(t.mix_new, t.X_new[:, 7].round(6)))
        total += t.known.sum()
    assert 0.015 < twins / total < 0.025


@pytest.mark.parametrize("task", mixes.TASKS)
def test_tuning_holds_out_what_the_question_holds_out(task):
    t = mixes.load(task, 0, 1)
    together = pd.Series(t.folds).groupby(t.mix).nunique()
    assert (together.max() == 1) if task == "new" else (together.max() > 1)


# ---- ridge with two strengths ---------------------------------------------------


@pytest.fixture(scope="module")
def known():
    return mixes.load("known", 0, 0)


def test_two_strengths_match_a_direct_solve(known):
    X, _ = columns(known)
    fit = mixes.TwoDials(X, known.y, known.folds)
    Z, z = fit.d.Z, fit.d.z
    names, mix = np.unique(known.mix, return_inverse=True)
    W = np.column_stack([np.ones(len(z)), Z, np.eye(len(names))[mix]])
    penalty = np.r_[0, np.full(Z.shape[1], fit.lam), np.full(len(names), fit.lam_mix)]
    c = np.linalg.solve(W.T @ W + np.diag(penalty), W.T @ z)
    np.testing.assert_allclose(fit.a[0], c[0], atol=1e-9)
    np.testing.assert_allclose(fit.b[:, 0], c[1 : 1 + Z.shape[1]], atol=1e-7)
    np.testing.assert_allclose(fit.u[:, 0], c[1 + Z.shape[1] :], atol=1e-7)


def test_a_huge_penalty_on_offsets_is_plain_ridge(known, monkeypatch):
    monkeypatch.setattr(mixes, "OFFSETS", np.array([1e12]))
    X, X_new = columns(known)
    two = mixes.TwoDials(X, known.y, known.folds)
    one = mixes.ridge(known.X, known.y, known.folds)
    assert two.lam == pytest.approx(one.lam)
    np.testing.assert_allclose(two.predict(X_new), one.predict(known.X_new), atol=1e-6)


def test_an_unseen_mix_gets_no_offset(known):
    X, X_new = columns(known)
    fit = mixes.TwoDials(X, known.y, known.folds)
    eta = fit.a + fit.d.prep(known.X_new) @ fit.b
    bare = (fit.d.centre + fit.d.scale * eta)[:, 0]
    unseen = ~known.known
    np.testing.assert_allclose(fit.predict(X_new)[unseen], bare[unseen])
    assert (np.abs(fit.predict(X_new) - bare)[~unseen] > 1e-6).all()


# ---- forecasts from draws ---------------------------------------------------------


def test_forecasts_use_the_offset_of_a_known_mix_only(known):
    """Made-up draws with offsets that no fresh draw could reach."""
    d = mixes.penalised.design(known.X, known.y, False, True)
    names, k = np.unique(known.mix), 400
    fit = {
        "a": np.zeros((1, k)), "b": np.zeros((d.Z.shape[1], k)),
        "sigma": np.full((1, k), 1e-6), "tau": np.full((1, k), 1e-3),
        "u": np.repeat(10.0 + np.arange(len(names))[:, None], k, 1),
    }  # fmt: skip
    mean, _ = mixes.predict(fit, d, known, 0)
    eta = (mean - d.centre) / d.scale
    place = np.searchsorted(names, known.mix_new[known.known])
    np.testing.assert_allclose(eta[known.known], 10.0 + place)
    assert np.abs(eta[~known.known]).max() < 0.01


# ---- the committed results --------------------------------------------------------


@pytest.fixture(scope="module")
def cells():
    path = POST / "cache" / "cells.csv"
    if not path.exists():
        pytest.skip("no cells.csv")
    return pd.read_csv(path)


def test_cells_are_complete(cells):
    assert not cells.duplicated(["task", "repeat", "fold", "rows", "model"]).any()
    assert (cells.groupby(["task", "rows", "model"]).size() == 25).all()


def test_held_out_tests_fall_inside_the_shifted_bands():
    """What the figure of three mixes shows, and its alt text says."""
    bands, tests = (
        pd.read_csv(POST / "cache" / f"{name}.csv") for name in ("bands", "tests")
    )
    outside = 0
    for t in tests.itertuples():
        for model in ("with", "without"):
            b = bands[(bands.mix == t.mix) & (bands.model == model)].sort_values("age")
            lo, hi = (
                np.interp(np.log(t.age), np.log(b.age), b[k]) for k in ("lo", "hi")
            )
            if model == "with" and t.kind == "held out":
                assert lo <= t.strength <= hi
            if model == "without" and t.offset < -10:
                outside += t.strength < lo
    assert outside == 4  # of the weak mix's five


def test_both_languages_found_the_same_posterior(cells):
    wide = cells.pivot_table(
        index=["task", "repeat", "fold", "rows"], columns="model", values="score"
    )
    gap = (wide["PyStan, mix"] / wide["brms, mix"] - 1).abs()
    assert gap.max() < 0.02
