"""The S&P 500 bets: no stake sees the future, and the files agree with each other."""

import json

import numpy as np
import pandas as pd
import pytest
from favgames import sp500 as S
from favgames.paths import CACHE, WIDGETS
from favgames.runs import sp500_short_pasts as short

pytestmark = pytest.mark.skipif(
    not S.DAYS.exists(), reason="no cache/sp500-days.csv.gz"
)


@pytest.fixture(scope="module")
def days():
    return S.load()


@pytest.fixture(scope="module")
def found():
    return json.loads((CACHE / "sp500.json").read_text())


def test_the_days_are_in_order_and_complete(days):
    assert days.index.is_monotonic_increasing and days.index.is_unique
    assert not days.isna().any().any()
    gaps = days.index.to_series().diff().dt.days.iloc[1:]
    assert gaps.max() <= 7  # the longest pause is September 11 to 17, 2001
    assert days.bill.between(0, 0.002).all()


def test_a_stake_of_0_and_of_1(days):
    """Nothing in stocks earns the bill, everything in stocks earns the fund's return."""
    assert np.allclose(S.play(0.0, days), np.log1p(days.bill))
    assert np.allclose(S.play(1.0, days), np.log1p(days.bill + days.extra))
    assert np.isclose(S.growth(1, days), S.play(1.0, days).mean() * S.PER_YEAR)


def test_a_small_case_by_hand():
    """$100 of your own and $100 borrowed: a day of +1% and a bill that pays nothing."""
    one = pd.DataFrame({"extra": [0.01], "bill": [0.0]})
    assert np.isclose(np.exp(S.play(2.0, one)[0]), 1.02)
    assert S.worst_fall(np.log([1.2, 0.5, 1.1, 0.8, 2.0])) == pytest.approx(
        1 - 0.5 * 1.1 * 0.8
    )


@pytest.mark.parametrize("cut", [1_500, 4_003, 7_777])
def test_no_stake_looks_ahead(days, cut):
    """Scramble everything from one day on: the stakes up to and including that day stay."""
    rng = np.random.default_rng(cut)
    changed = days.copy()
    changed.iloc[cut:] = days.iloc[
        rng.permutation(np.arange(cut, len(days)))
    ].to_numpy()

    def careful(days):
        return S.follow_so_far(days, S.learned(days) / 2)

    for stakes in (S.learned, careful, S.wildness):
        before, after = stakes(days), stakes(changed)
        pd.testing.assert_series_equal(before.iloc[: cut + 1], after.iloc[: cut + 1])


def test_the_program_agrees_with_the_shortcut(days, found):
    """The best stake is close to the edge divided by the variance, and 0 growth is at twice that."""
    edge, variance = days.extra.mean(), np.mean(days.extra**2)
    best = S.best_stake(days)
    assert abs(best - edge / variance) < 0.06
    assert found["hill"]["best"] == best
    assert found["hill"]["as_savings_again"] == pytest.approx(2 * best, abs=0.051)


def test_twice_as_wild_half_the_stake(days):
    stake = S.follow_wildness(days, 1.325)
    wild = S.wildness(days)
    known = wild.notna()
    assert np.ptp((stake * wild)[known]) < 1e-12
    assert stake[known].mean() == pytest.approx(1.325)


def test_follow_so_far_by_hand(days):
    """On one day: the stake, times the usual wildness so far, as an average of 1/wildness."""
    stake = S.follow_so_far(days, pd.Series(0.8, index=days.index))
    i = 3_000
    wild = np.array([days.extra.iloc[k - 21 : k].std() for k in range(21, i + 1)])
    assert stake.iloc[i] == pytest.approx(0.8 / wild[-1] / np.mean(1 / wild))
    assert (stake.iloc[:21] == 0).all()


def test_the_gambler_of_2000(days, found):
    g = found["gambler_of_2000"]
    assert g["stake"] == S.best_stake(days[:"1999"]) == 6.3
    logs = S.play(6.3, days["2000":"2002-10-09"])
    assert np.exp(logs.sum()) == pytest.approx(g["october_2002"], rel=1e-5)


def test_the_learner_once_by_brute_force(days):
    """One month of the fast running sums against the plain program."""
    learned = S.learned(days)
    i = S.month_starts(days.index)[130]
    assert learned.iloc[i] == S.best_stake(days.iloc[:i])


def test_the_lab_file(days):
    lab = json.loads((WIDGETS / "sp500-lab.json").read_text())
    assert len(lab["extra"]) == len(lab["bill"]) == len(days)
    assert np.abs(np.array(lab["extra"]) / 1e5 - days.extra).max() < 6e-6
    assert [days.index[i].year for i in lab["year_starts"]] == list(range(1993, 2027))
    extra, bill = np.array(lab["extra"]) / 1e5, np.array(lab["bill"]) / 1e7
    assert np.log1p(extra + bill).sum() == pytest.approx(
        S.play(1.0, days).sum(), abs=2e-3
    )


def test_the_stake_of_a_short_past(days, monkeypatch):
    """Counting the slips of a past gives the stake that the program of the post finds in it."""
    monkeypatch.setattr(short, "BATCH", 40)
    run = short.short_pasts(days, years=(2,), more=(), pasts=40, seed=3)
    found = run["years"]["2"]
    draws = np.random.default_rng(3).integers(
        0, len(days), (40, 2 * S.PER_YEAR), dtype=np.int32
    )
    by_hand = [
        S.growth(S.best_stake(days.iloc[slips], short.STAKES), days) for slips in draws
    ]
    assert found["growth"] == pytest.approx(np.mean(by_hand), abs=2e-4)
    # and the same pasts, if every day is moved until the edge is 6% a year
    moved = days.assign(
        extra=days.extra - days.extra.mean() + short.SMALLER / S.PER_YEAR
    )
    by_hand = [
        S.growth(S.best_stake(moved.iloc[slips], short.STAKES), moved)
        for slips in draws
    ]
    assert run["smaller"]["years"]["2"]["growth"] == pytest.approx(
        np.mean(by_hand), abs=2e-4
    )


def test_longer_pasts_do_better():
    """tbl-cost: the average climbs with the years, and stays below the top of the hill."""
    cached = json.loads((CACHE / "sp500-short-pasts.json").read_text())
    for market in (cached, cached["smaller"]):
        growth = [row["growth"] for row in market["years"].values()]
        assert growth == sorted(growth) and growth[-1] < market["top"]
        assert all(row["error"] < 7e-4 for row in market["years"].values())
