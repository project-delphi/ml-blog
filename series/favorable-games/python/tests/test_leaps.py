"""Part 10's options: the rules by hand, no look into the future, and the files agree."""

import json
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
from favgames import leaps as L
from favgames import sp500 as S
from favgames.paths import CACHE, WIDGETS

pytestmark = pytest.mark.skipif(not L.BETS.exists(), reason="no cache/leaps-bets.csv")


@pytest.fixture(scope="module")
def found():
    return json.loads((CACHE / "leaps.json").read_text())


@pytest.fixture(scope="module")
def days():
    return S.load()


# --- the bet ------------------------------------------------------------------------------------


def test_what_an_option_pays():
    """The end price minus the strike, or nothing. If the last day is a holiday, the day before counts."""
    dates = pd.to_datetime(["2013-12-30", "2013-12-31", "2014-01-02"])
    close = pd.Series([183.82, 184.69, 182.92], index=dates)
    on_the_day = SimpleNamespace(strike=146.0, expiration=pd.Timestamp("2013-12-31"))
    on_a_holiday = SimpleNamespace(strike=146.0, expiration=pd.Timestamp("2014-01-01"))
    too_high = SimpleNamespace(strike=190.0, expiration=pd.Timestamp("2013-12-31"))
    assert L.settle(on_the_day, close) == (dates[1], pytest.approx(38.69))
    assert L.settle(on_a_holiday, close) == (dates[1], pytest.approx(38.69))
    assert L.settle(too_high, close) == (dates[1], 0.0)


def test_which_option_is_chosen():
    """The last expiry before the year is over that has enough strikes, and the nearest strike."""
    rows = [
        ("call", k, end)
        for end, strikes in {
            "2013-06-28": range(80, 121, 2),
            "2013-12-31": range(80, 121, 2),
            "2014-01-03": range(80, 121, 2),  # ends too late
            "2014-01-01": (99, 100, 101),  # too few strikes
        }.items()
        for k in strikes
    ]
    quotes = pd.DataFrame(rows, columns=["type", "strike", "expiration"])
    quotes["expiration"] = pd.to_datetime(quotes.expiration)
    until = pd.Timestamp("2014-01-01")
    for strike, wanted in ((1.0, 100), (0.9, 90), (1.1, 110)):
        option = L.choose(quotes, 100.3, until, strike)
        assert option.expiration == pd.Timestamp("2013-12-31")
        assert option.strike == wanted
    with pytest.raises(LookupError):
        L.choose(quotes, 100.3, until, 1.5)


# --- the rules of the text ------------------------------------------------------------------------


@pytest.mark.parametrize("chance", [0.02, 0.1, 0.5, 0.9])
def test_the_best_stake_is_never_larger_than_the_chance(chance):
    stakes = np.linspace(0, 0.9999, 10_000)
    for odds in (1.05, 2, 11, 20, 100, 1e6):
        rates = chance * np.log(1 - stakes + stakes * odds) + (1 - chance) * np.log(
            1 - stakes
        )
        rule = L.long_shot(chance, odds)
        assert stakes[np.argmax(rates)] == pytest.approx(rule, abs=2e-4)
        assert rule <= chance


def test_any_list_of_prizes_keeps_the_stake_below_the_chance_of_winning():
    """Not only one prize: the share of slips that bring back anything at all is the limit."""
    rng = np.random.default_rng(7)
    for _ in range(200):
        n = rng.integers(2, 30)
        prizes = rng.lognormal(1, 2, n) * (rng.random(n) < rng.random())
        if (prizes > 0).all():
            continue
        best = L.best_split(np.ones(n), prizes, 1.0, step=0.01, no_stocks=True)[1]
        assert best <= np.mean(prizes > 0) + 1e-9


def test_the_option_is_stocks_with_a_loan():
    """$100 becomes $120 or $80. The option pays $20 or nothing and costs $10: half a fund, and $40 of debt."""
    fund = np.array([1.2] * 60 + [0.8] * 40)
    option = np.array([2.0] * 60 + [0.0] * 40)
    half_a_fund_and_a_loan = (50 * fund - 40) / 10
    assert np.allclose(option, half_a_fund_and_a_loan)
    assert L.best_split(fund, option, 1.0, no_stocks=True) == (0.0, 0.2)
    assert L.best_loan(fund, 1.0) == 1.0
    assert np.allclose(0.8 + 0.2 * option, fund)  # the same money in both cases
    # without an edge in the fund there is none in the option
    fair = np.array([0.5, 0.5])
    assert fair @ [1.2, 0.8] == pytest.approx(1) and fair @ [2, 0] == pytest.approx(1)


def test_several_bets_at_the_same_time_by_hand():
    """Three outcomes (30, 40, 30%) and three bets: savings account, fund, option."""
    slips = [0] * 3 + [1] * 4 + [2] * 3
    fund = np.array([0.8, 1.1, 1.3])[slips]
    option = np.array([0.0, 1.25, 3.75])[slips]
    factor = 0.2 + 0.7 * fund + 0.1 * option
    assert sorted(set(factor.round(3))) == [0.76, 1.095, 1.485]
    by_hand = 0.3 * np.log(0.76) + 0.4 * np.log(1.095) + 0.3 * np.log(1.485)
    assert L.growth(0.7, 0.1, fund, option, 1.0) == pytest.approx(by_hand)
    assert by_hand == pytest.approx(0.0726, abs=5e-5)


def test_the_best_split_beats_its_neighbours():
    rng = np.random.default_rng(3)
    fund = np.exp(rng.normal(0.06, 0.2, 500))
    option = np.maximum(fund - 1, 0) / 0.08
    s, o = L.best_split(fund, option, 1.01)
    top = L.growth(s, o, fund, option, 1.01)
    for ds, do in ((0.05, 0), (-0.05, 0), (0, 0.05), (0, -0.05), (0.05, -0.05)):
        if min(s + ds, o + do) >= 0 and s + ds + o + do <= 1:
            assert L.growth(s + ds, o + do, fund, option, 1.01) <= top


def test_three_ends_and_five_beliefs():
    """The small world of the post: first the savings move into stocks, and then options come in."""
    fund, option = np.array([0.75, 1.0, 1.25]), np.array([0.0, 0.0, 2.5])
    wanted = {8: (0, 0), 9: (0.5, 0), 10: (1, 0), 11: (0.9, 0.1), 12: (0.8, 0.2)}
    for up, split in wanted.items():
        slips = [0] * (16 - up) + [1] * 4 + [2] * up  # 20 slips of 5% each
        assert L.best_split(fund[slips], option[slips], 1.0) == split
    # the option's price is fair if stocks have no edge
    slips = [0] * 8 + [1] * 4 + [2] * 8
    assert fund[slips].mean() == option[slips].mean() == pytest.approx(1)


def test_chances_from_neighbouring_prices():
    """If the prices come from a bag, the pair of neighbours gives back the bag's chances."""
    ends = np.arange(50, 151)  # every price from $50 to $150 with the same chance
    prices = {k: np.maximum(ends - k, 0).mean() for k in range(60, 141, 10)}
    for middle, chance in L.chance_above(prices).items():
        assert chance == pytest.approx(np.mean(ends > middle), abs=0.006)


# --- the bag of years ---------------------------------------------------------------------------


def test_a_year_is_252_days_in_a_row(days):
    """Worked out slowly for three years, and the program of the post gets the same list."""
    years = L.years_of(days)
    assert len(years) == len(days) - S.PER_YEAR
    for i in (0, 4_000, len(years) - 1):
        part = days.iloc[i + 1 : i + 1 + S.PER_YEAR]
        stocks, savings = (1 + part.bill + part.extra).prod(), (1 + part.bill).prod()
        assert years[i] == pytest.approx(stocks / savings)


def test_the_edge_of_the_bag_can_be_changed(days):
    years = L.years_of(days)
    for edge in (0, 0.03, 0.12):
        moved = L.with_edge(years, edge)
        assert moved.mean() == pytest.approx(1 + edge)
        assert np.ptp(moved / years) == pytest.approx(
            0, abs=1e-12
        )  # one factor for all


def test_wilder_years(days):
    years = L.years_of(days)
    same = L.wilder(years, 1.0)
    assert np.allclose(same, years)
    twice = L.wilder(years, 2.0)
    assert np.log(twice).std() == pytest.approx(2 * np.log(years).std())
    assert twice.mean() == pytest.approx(years.mean())
    times = L.times_for_price(years, 1.0, 0.08)
    fair = L.wilder(L.with_edge(years, 0), times)
    assert np.maximum(fair - 1, 0).mean() == pytest.approx(0.08, abs=1e-6)


@pytest.mark.parametrize("year", [2009, 2015, 2022])
def test_no_split_looks_ahead(days, found, year):
    """Scramble everything from the day of the bet on. The gambler decides the same."""
    offer = SimpleNamespace(**found["offers"][str(year)])
    offer.day = days.index[days.index.year == year][0]
    changed = days.copy()
    cut = days.index.get_loc(offer.day)
    rng = np.random.default_rng(year)
    changed.iloc[cut:] = days.iloc[
        rng.permutation(np.arange(cut, len(days)))
    ].to_numpy()
    for name, share in (("believer", 1.0), ("doubter", 0.5)):
        split = L.decide(days, offer, share)
        assert L.decide(changed, offer, share) == split
        assert list(split) == found["test"]["1"][name]["splits"][year - L.FIRST]


# --- the files --------------------------------------------------------------------------------------


def test_the_files_agree(found):
    lab = json.loads((WIDGETS / "leaps-lab.json").read_text())
    assert lab["first"] == L.FIRST and len(lab["games"]) == 12
    for month in L.QUARTERS:
        for strike in L.STRIKES:
            bets = L.load_bets(strike, month)
            assert list(bets.year) == list(range(L.FIRST, L.LAST + 1))
            assert (bets.strike - strike).abs().max() <= L.NEAR
            assert (bets.option >= 0).all() and (bets.cost > 0).all()
            rows = np.array(lab["games"][f"{month}-{round(100 * strike)}"])
            assert np.allclose(rows, bets[["option", "stocks", "savings"]], atol=5.1e-5)
    january = L.load_bets()
    for row in january.itertuples():
        deal = found["dollars"][str(row.year)]
        pays = max(deal["final"] - deal["strike"], 0)
        assert row.option == pytest.approx(pays / deal["ask"], rel=2e-3)
        assert row.cost == pytest.approx(deal["ask"] / deal["spot"], rel=1e-3)
    assert found["january"]["worthless"] == (january.option == 0).sum() == 5
