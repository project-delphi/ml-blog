"""The electricity bets: no forecaster sees the future, and the files agree with each other."""

import json

import numpy as np
import pandas as pd
import pytest
from favgames import elec as E
from favgames.paths import CACHE

needs_table = pytest.mark.skipif(not E.TABLE.exists(), reason="no data/elec2.parquet")
needs_bets = pytest.mark.skipif(
    not (CACHE / "elec-bets.json").exists(), reason="no cache/elec-bets.json"
)


@pytest.fixture(scope="module")
def table():
    return E.load()


@pytest.fixture(scope="module")
def rows(table):
    return E.build(table)


@needs_table
def test_up_is_the_data_sets_own_label(table, rows):
    """UP means a price above the mean of the 48 before it, and that is a move past the line."""
    price = table.nswprice.to_numpy(float)
    mean = pd.Series(price).shift(1).rolling(E.DAY).mean().to_numpy()
    assert ((price[rows.row] > mean[rows.row]) == (rows.up == 1)).all()
    clear = np.abs(rows.move - rows.line) > 1e-9
    assert clear.mean() > 0.999
    assert ((rows.move > rows.line) == (rows.up == 1))[clear].all()


@needs_table
@pytest.mark.parametrize("t", [20_000, 30_001, 41_777])
def test_no_column_looks_ahead(table, rows, t):
    """Scramble everything from half-hour t on: what is known before t must not move."""
    rng = np.random.default_rng(t)
    changed = table.copy()
    order = t + rng.permutation(len(table) - t)
    for column in (
        "nswprice",
        "nswdemand",
        "vicprice",
        "vicdemand",
        "transfer",
        "class",
    ):
        values = changed[column].to_numpy().copy()
        values[t:] = values[order]
        changed[column] = values
    after = E.build(changed)
    i = int(np.flatnonzero(rows.row == t)[0])
    assert after.row[i] == t
    np.testing.assert_array_equal(after.market[: i + 1], rows.market[: i + 1])
    np.testing.assert_array_equal(
        after.trees.iloc[: i + 1].to_numpy(), rows.trees.iloc[: i + 1].to_numpy()
    )
    np.testing.assert_array_equal(after.line[: i + 1], rows.line[: i + 1])
    # ... while the future itself did change
    assert (after.move[i : i + 500] != rows.move[i : i + 500]).any()


def test_blocks_learn_from_the_past_only():
    seen = []
    for t0, t1 in E.blocks(45_263, E.FIRST_BET):
        assert t0 < t1 <= t0 + E.STEP
        seen += range(t0, t1)
    assert seen == list(range(E.FIRST_BET, 45_263))


def test_share_above_counts():
    assert E.share_above([1, 2, 3, 4], np.array([2.5]))[0] == pytest.approx(2.5 / 5)
    assert 0 < E.share_above([1, 2], np.array([9.0]))[0] < 1


@needs_bets
def test_the_growth_rate_is_the_difference_of_the_log_losses():
    """Part 8's main identity, on every bet of the file, for both models."""
    bets = pd.read_csv(CACHE / "elec-bets.csv.gz")
    up = bets.up.to_numpy()
    said = json.loads((CACHE / "elec-bets.json").read_text())
    assert len(bets) == said["bets"]
    for k in (100, 1000):
        q = bets[f"trees_{k}"].to_numpy()
        factor = np.where(up == 1, q / bets.market, (1 - q) / (1 - bets.market))
        difference = E.log_loss(bets.market, up).mean() - E.log_loss(q, up).mean()
        assert np.log(factor).mean() == pytest.approx(difference, abs=1e-12)
        assert difference == pytest.approx(said["trees"][str(k)]["growth"], abs=1e-5)


@needs_bets
def test_a_share_of_the_bet_is_an_average_of_the_forecasts():
    """Bet a share of Kelly and keep the rest: the factor of the averaged forecast."""
    bets = pd.read_csv(CACHE / "elec-bets.csv.gz")
    up, m, q = bets.up.to_numpy(), bets.market.to_numpy(), bets.trees_100.to_numpy()
    full = np.where(up == 1, q / m, (1 - q) / (1 - m))
    for share in (0.25, 0.5, 0.9):
        mix = share * q + (1 - share) * m
        of_mix = np.where(up == 1, mix / m, (1 - mix) / (1 - m))
        np.testing.assert_allclose(share * full + (1 - share), of_mix, rtol=1e-12)
