"""The comparison of two sizes says better, worse or neither, whichever way a metric points."""

import numpy as np
import pandas as pd
import pytest
from fit_scaling import comparison
from fit_scaling.comparison import HIGH, LOW, Metric


@pytest.mark.parametrize(
    ("goal", "few", "many", "expected"),
    [
        (LOW, [0.5, 0.6], [0.4, 0.5], "better"),
        (LOW, [0.5, 0.6], [0.6, 0.7], "worse"),
        (HIGH, [0.7, 0.8], [0.6, 0.7], "worse"),
        (HIGH, [0.7, 0.8], [0.8, 0.7], "seeds differ"),
        # A slope that runs past its goal is worse, on either side of it.
        (1.0, [0.9, 1.1], [0.5, 1.5], "worse"),
        (1.0, [0.5, 1.5], [0.9, 1.1], "better"),
        (0.0, [0.0, 0.0], [1e-5, -1e-5], "no change"),
        (LOW, [0.5, 0.6], [np.inf, np.inf], "worse"),
    ],
)
def test_a_verdict_needs_every_seed(monkeypatch, goal, few, many, expected):
    rows = [
        {"seed": s, "p": p, "family": "mle", "split": split, "m": values[s]}
        for p, values in ((10, few), (200, many))
        for s in (0, 1)
        for split in ("train", "cv5", "test")
    ]
    monkeypatch.setattr(
        comparison.artifacts, "load", lambda *_args, **_keep: pd.DataFrame(rows)
    )
    result = comparison.compare("toy", (Metric("Kind", "Name", "m", goal),), 10, 200)
    assert list(result["rows"]) == ["Training", "Dev", "Test"]
    assert set(result["verdict"]) == {expected}


def test_each_set_of_rows_shows_its_own_numbers(monkeypatch):
    """Training, dev and test must not be mixed up, and other splits must stay out."""
    loss = {"train": 0.1, "cv2": 9.0, "cv5": 0.2, "test": 0.3}
    rows = [
        {"seed": s, "p": p, "family": "mle", "split": split, "m": value + p / 100}
        for p in (10, 200)
        for s in (0, 1)
        for split, value in loss.items()
    ]
    monkeypatch.setattr(
        comparison.artifacts, "load", lambda *_args, **_keep: pd.DataFrame(rows)
    )
    result = comparison.compare("toy", (Metric("Kind", "Name", "m", LOW),), 10, 200)
    few = dict(zip(result["rows"], result["small"], strict=True))
    many = dict(zip(result["rows"], result["large"], strict=True))
    assert few == pytest.approx({"Training": 0.2, "Dev": 0.3, "Test": 0.4})
    assert many == pytest.approx({"Training": 2.1, "Dev": 2.2, "Test": 2.3})


def test_the_intercept_is_reported_by_its_size(monkeypatch):
    rows = [
        {"seed": s, "p": p, "family": "mle", "split": split, "alpha": sign * size}
        for p, size in ((10, 0.1), (200, 0.3))
        for s, sign in ((0, -1), (1, 1))
        for split in ("train", "cv5", "test")
    ]
    monkeypatch.setattr(
        comparison.artifacts, "load", lambda *_args, **_keep: pd.DataFrame(rows)
    )
    one = comparison.compare("toy", (Metric("K", "α", "alpha", 0.0),), 10, 200).iloc[0]
    assert (one["small"], one["large"]) == pytest.approx((0.1, 0.3))
    assert one["verdict"] == "worse"
