"""Forecasts are recalibrated on the dev rows, and the test rows only give the score."""

from dataclasses import replace

import numpy as np
import pandas as pd
import pytest
from fit_scaling import artifacts, draws, experiments, metrics, recalibration
from fit_scaling.sweeps import Piece, grow
from scipy.special import expit, logit, softmax

SIZES = {"n": 150, "size": experiments.SMALL}


def test_two_numbers_undo_a_known_distortion(rng):
    """Forecasts with their odds squared, then shifted, come back to the true chances."""
    truth = expit(rng.normal(0, 1.5, 100_000))
    y = (rng.random(len(truth)) < truth).astype(int)
    spoiled = expit(2 * logit(truth) + 0.3)
    alpha, beta = recalibration.learn(spoiled, y)
    assert (alpha, beta) == pytest.approx((-0.15, 0.5), abs=0.02)
    fixed = recalibration.correct(spoiled, alpha, beta)
    assert np.abs(fixed - truth).max() < 0.01
    assert metrics.roc_auc(fixed, y) == pytest.approx(metrics.roc_auc(spoiled, y))


def test_ten_classes_get_a_temperature(rng):
    """Ten classes made too extreme by the power 1.7 get a slope of 1 / 1.7, and no shift."""
    scores = rng.normal(0, 1.2, (20_000, 10))
    truth = softmax(scores, axis=1)
    y = (rng.random(len(truth))[:, None] > truth.cumsum(axis=1)).sum(axis=1).clip(0, 9)
    spoiled = softmax(1.7 * scores, axis=1)
    alpha, beta = recalibration.learn(spoiled, y)
    assert alpha == 0
    assert beta == pytest.approx(1 / 1.7, abs=0.01)
    assert np.abs(recalibration.correct(spoiled, alpha, beta) - truth).max() < 0.01


@pytest.mark.parametrize("family", ["ridge", "forest", "mlp"])
def test_the_models_are_those_of_the_sweep(family):
    """The same folds and seeds: the raw test loss, and the fit to the dev rows, agree."""
    piece = Piece(
        "synth-logit", 3, (4, 40), path="interleaved", families=(family,), **SIZES
    )
    draw = draws.make_draw(piece, test_rows=80)
    mine = pd.DataFrame(recalibration.run(piece, draw)).set_index("p")
    sweep = pd.DataFrame(grow(piece, draw).scores).set_index(["split", "p"])
    for name, split in (("log_loss", "test"), ("alpha", "cv5"), ("beta", "cv5")):
        np.testing.assert_allclose(mine[name], sweep.loc[split, name], rtol=1e-9)


def test_the_test_outcomes_do_not_touch_the_correction():
    """Turning every test outcome round changes the scores but not the intercept and slope."""
    piece = Piece("synth-logit", 5, (10,), families=("mle",), **SIZES)
    draw = draws.make_draw(piece, test_rows=80)
    y, y_test = draw.y
    (one,), (two,) = (
        recalibration.run(piece, replace(draw, y=(y, outcomes)))
        for outcomes in (y_test, 1 - y_test)
    )
    assert (one["alpha"], one["beta"]) == (two["alpha"], two["beta"])
    assert one["recalibrated"] != two["recalibrated"]


@pytest.mark.parametrize("dataset", experiments.RECALIBRATED)
def test_stored_results_match_the_sweeps(dataset):
    """Every planned model is there, with the raw loss and, for two classes, the fit stored."""
    smoke = artifacts.recorded()[dataset]["smoke"]
    stored = artifacts.load(dataset, "recalibrated")
    planned = {
        (piece.path, piece.seed, p, family)
        for piece in experiments.recalibrated(dataset, smoke)
        for p in piece.ps
        for family in piece.families
    }
    found = set(
        stored[["path", "seed", "p", "family"]].itertuples(index=False, name=None)
    )
    assert found == planned
    keys = ["path", "order", "kind", "seed", "p", "family"]
    scores = artifacts.load(dataset, "scores", labels="real").set_index(
        ["split", *keys]
    )
    rows = pd.MultiIndex.from_frame(stored[keys])
    test, dev = (scores.loc[split].loc[rows] for split in ("test", "cv5"))
    assert list(stored["log_loss"]) == list(test["log_loss"])
    if dataset not in ("mnist", "fashion"):  # ten classes: the sweeps also fit shifts
        assert list(stored["beta"]) == list(dev["beta"])
        assert list(stored["alpha"]) == list(dev["alpha"])
    # No correction learnt elsewhere beats the one that fits the test rows best.
    assert (stored["recalibrated"] >= test["log_loss_repaired"].to_numpy() - 1e-4).all()
