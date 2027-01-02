"""The plumbing of the package: seeds, saved files, the cache, the runner, the data.

None of these tests touches the network. The readers are given small texts written
here, and the loaders are pointed at an empty folder with ``TSM_OFFLINE`` set, which
is how a machine without a connection sees them.
"""

from __future__ import annotations

import hashlib
import http.client
import importlib
import json

import numpy as np
import pytest
from statsmodels.tsa.forecasting.theta import ThetaModel
from ts_metrics_eval import (
    artifacts,
    backtest,
    baselines,
    cache,
    data,
    models,
    seeds,
    splits,
)
from ts_metrics_eval.experiments import part05, part08

# ---------------------------------------------------------------------- seeds


def test_a_seed_depends_only_on_its_names():
    text = f"{seeds.BASE}/part01/leaks/3"
    by_hand = int.from_bytes(hashlib.sha256(text.encode()).digest()[:8], "big")
    assert seeds.seed_for("part01", "leaks", 3) == by_hand
    assert seeds.seed_for("part01", "leaks", 3) != seeds.seed_for("part01", "leaks", 4)
    first, again = seeds.rng("a", 1).normal(size=5), seeds.rng("a", 1).normal(size=5)
    assert np.array_equal(first, again)
    assert not np.array_equal(first, seeds.rng("a", 2).normal(size=5))


def test_the_small_generator_is_uniform_and_repeats():
    draw, again = seeds.mulberry32(2027), seeds.mulberry32(2027)
    values = np.array([draw() for _ in range(20000)])
    assert [again() for _ in range(5)] == list(values[:5])
    assert values.min() >= 0 and values.max() < 1
    assert values.mean() == pytest.approx(0.5, abs=0.01)
    assert np.histogram(values, 10, (0, 1))[0] / 20000 == pytest.approx(0.1, abs=0.01)


# ----------------------------------------------------------------- saved files


def test_clean_rounds_to_five_digits_and_keeps_what_json_can_hold():
    got = artifacts.clean(
        {
            1: np.float64(123.456789),
            "small": 0.000123456789,
            "whole": 3.0,
            "count": np.int64(7),
            "flag": np.bool_(True),
            "holes": [np.nan, np.inf, -np.inf],
            "ints": np.array([1, 2]),
            "floats": np.array([0.1 + 0.2, 1e6 + 0.4]),
            "zero": -0.0,
            "text": "kept",
        }
    )
    assert got == {
        "1": 123.46,
        "small": 0.00012346,
        "whole": 3,
        "count": 7,
        "flag": True,
        "holes": [None, None, None],
        "ints": [1, 2],
        "floats": [0.3, 1000000],
        "zero": 0,
        "text": "kept",
    }
    assert isinstance(got["whole"], int) and got["flag"] is True
    assert artifacts.clean(123.456789, 8) == 123.45679
    json.dumps(got, allow_nan=False)  # nothing JSON cannot hold


def test_stored_is_the_array_a_file_gives_back():
    values = np.array([100.123456, 0.00098765432, np.nan, 2.5, -7.0])
    from_file = json.loads(json.dumps(artifacts.clean(values)))
    expected = np.array([np.nan if v is None else v for v in from_file])
    assert np.array_equal(artifacts.stored(values), expected, equal_nan=True)
    assert list(artifacts.stored(values)[:2]) == [100.12, 0.00098765]
    assert list(artifacts.stored(values, 8)[:2]) == [100.12346, 0.00098765432]
    assert artifacts.stored(values).dtype == float


def test_a_saved_file_comes_back_and_a_rerun_writes_the_same_bytes(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(artifacts, "ARTIFACTS", tmp_path)
    payload = {
        "meta": {"data": {}},
        "table": {"mae": np.float64(14.31789)},
        "y": np.arange(3.0),
    }
    path = artifacts.save("widgets/demo", payload)
    assert (
        path == tmp_path / "widgets" / "demo.json" == artifacts.path_of("widgets/demo")
    )
    first = path.read_bytes()
    assert artifacts.load("widgets/demo") == {
        "meta": {"data": {}},
        "table": {"mae": 14.318},
        "y": [0, 1, 2],
    }
    assert artifacts.save("widgets/demo", payload).read_bytes() == first
    artifacts.save("widgets/demo", payload, 8)
    assert artifacts.load("widgets/demo")["table"]["mae"] == 14.31789


def test_the_meta_block_says_which_data_were_stand_ins():
    series = data.Series(
        "lynx", np.arange(5.0), 1, "year", "1821", "lynx trapped", "synthetic"
    )
    real = data.Series("births", np.arange(5.0), 7, "day", "1959-01-01", "births")
    meta = artifacts.describe(series, real)
    assert set(meta) >= {
        "package",
        "python",
        "numpy",
        "scipy",
        "scikit-learn",
        "statsmodels",
        "data",
    }
    assert (
        meta["data"]["lynx"]["source"] == "synthetic"
        and meta["data"]["lynx"]["sha256"] == []
    )
    assert meta["data"]["births"]["source"] == "download"
    assert len(meta["data"]["births"]["sha256"]) == len(data.SOURCES["births"].files)
    assert artifacts.synthetic({"meta": meta}) == ["lynx"]
    assert artifacts.synthetic({"meta": artifacts.describe()}) == []
    assert artifacts.synthetic({}) == []


def test_the_meta_block_hashes_the_file_that_was_read(tmp_path, monkeypatch):
    """What went in is the file on disk, whatever the manifest remembers."""
    monkeypatch.setattr(data, "RAW", tmp_path)
    file = data.SOURCES["births"].files[0][0]
    path = data.raw_path("births", file)
    path.parent.mkdir(parents=True)
    path.write_bytes(b"not the bytes the manifest records")
    real = data.Series("births", np.arange(5.0), 7, "day", "1959-01-01", "births")
    held = artifacts.describe(real)["data"]["births"]["sha256"]
    assert held == [hashlib.sha256(b"not the bytes the manifest records").hexdigest()]
    assert held != [data.read_manifest()["births"]["files"][file]["sha256"]]
    path.unlink()
    assert artifacts.describe(real)["data"]["births"]["sha256"] == [None]


# ---------------------------------------------------------------------- cache


def _one(x):
    return x + 1


def _two(x):
    return x + 2


def test_a_signature_changes_with_a_setting_and_with_the_code():
    base = cache.signature(_one, {"lags": 24}, "jena")
    assert base == cache.signature(_one, {"lags": 24}, "jena")
    assert len(base) == 16
    assert base != cache.signature(_one, {"lags": 25}, "jena")
    assert base != cache.signature(_two, {"lags": 24}, "jena")
    # A whole module can be named: any edit to it makes a new key.
    assert cache.signature(seeds) == cache.signature(seeds) != cache.signature(splits)


def test_a_digest_follows_the_numbers():
    values = np.array([1.0, 2.0, 3.0])
    assert (
        cache.digest(values) == cache.digest([1, 2, 3]) == cache.digest(values.copy())
    )
    assert cache.digest(values) != cache.digest([1.0, 2.0, 3.0000001])


def test_the_cache_computes_once_per_key_and_drops_the_old_file(tmp_path, monkeypatch):
    monkeypatch.setattr(cache, "CACHE", tmp_path / "cache")
    monkeypatch.delenv("TSM_FRESH", raising=False)
    calls = []

    def compute():
        calls.append(1)
        return {"forecasts": np.arange(4.0) * len(calls)}

    first = cache.cached("demo", "key-a", compute)
    again = cache.cached("demo", "key-a", compute)
    assert len(calls) == 1 and np.array_equal(first["forecasts"], again["forecasts"])
    cache.cached("demo", "key-b", compute)  # a changed key: compute again
    assert len(calls) == 2
    assert [path.name for path in (tmp_path / "cache").iterdir()] == ["demo-key-b.npz"]
    monkeypatch.setenv("TSM_FRESH", "1")
    cache.cached("demo", "key-b", compute)
    assert len(calls) == 3


# ------------------------------------------------------------------- backtest


def test_a_backtest_on_a_straight_line_can_be_checked_by_hand():
    y = np.arange(20.0)
    folds = list(splits.rolling_origin(20, 3, initial=10))
    methods = {"naive": baselines.naive, "drift": baselines.drift}
    result = backtest.run(y, methods, folds)
    assert result.methods == ["naive", "drift"]
    assert list(result.origins) == list(range(9, 17))
    assert result.actual.shape == (8, 3) and list(result.actual[0]) == [10, 11, 12]
    # The naive forecast misses a line by 1, 2 and 3; the drift forecast is exact.
    assert result.mae("naive") == 2 and result.mae("drift") == pytest.approx(0)
    assert list(result.by_horizon("naive")) == [1, 2, 3]
    assert list(result.by_horizon("naive", "bias")) == [-1, -2, -3]  # forecasts too low
    assert result.by_horizon("naive", "rmse") == pytest.approx([1, 2, 3])
    assert list(result.by_origin("naive")) == [2] * 8
    assert result.rmse("naive") == pytest.approx(np.sqrt(14 / 3))
    # Each step of a line moves by 1: the scale of MASE and of RMSSE.
    assert list(result.scale) == [1] * 8 and list(result.scale2) == [1] * 8
    assert result.mase("naive") == 2 and result.rmsse("naive") == pytest.approx(
        np.sqrt(14 / 3)
    )
    assert (
        result.mae("naive", slice(0, 1)) == 1 and result.mase("naive", slice(2, 3)) == 3
    )
    with pytest.raises(ValueError):
        result.by_horizon("naive", "median")


def test_a_backtest_scales_each_fold_by_its_own_training_values():
    y = np.concatenate([np.arange(10.0), 10 + 3 * np.arange(1.0, 11.0)])
    folds = list(splits.rolling_origin(20, 1, initial=10, step=9))
    result = backtest.run(y, {"naive": baselines.naive}, folds)
    assert list(result.origins) == [9, 18]
    second = np.mean(np.abs(np.diff(y[:19])))
    assert result.scale == pytest.approx([1, second])
    # The first fold misses the jump from 9 to 13 by 4, the second misses by 3.
    assert list(result.by_origin("naive")) == [4, 3]
    assert result.mase("naive") == pytest.approx(np.mean([4 / 1, 3 / second]))


def test_a_gap_keeps_only_the_steps_after_it_and_a_spread_is_kept_too():
    y = np.arange(20.0)
    folds = list(splits.rolling_origin(20, 3, initial=10, gap=2))
    asked = []

    def with_spread(train, steps):
        asked.append(steps)
        return baselines.naive(train, steps), np.arange(1.0, steps + 1)

    result = backtest.run(y, {"naive": with_spread}, folds)
    assert set(asked) == {5}
    assert list(result.actual[0]) == [12, 13, 14]
    assert list(result.by_horizon("naive")) == [3, 4, 5]
    assert list(result.sd["naive"][0]) == [3, 4, 5]
    with pytest.raises(ValueError):
        backtest.run(y, {"naive": baselines.naive}, [])


# ------------------------------------------------------------------ baselines


def test_the_simplest_baselines_by_hand():
    train = np.array([2.0, 4.0, 9.0])
    assert list(baselines.zero(train, 2)) == [0, 0]
    assert list(baselines.mean(train, 2)) == [5, 5]
    assert list(baselines.rolling_mean(train, 2, 2)) == [6.5, 6.5]
    assert list(baselines.drift(train, 2)) == [12.5, 16]
    assert list(baselines.drift(np.array([3.0]), 2)) == [3, 3]


def test_exponential_smoothing_by_hand():
    train = np.array([1.0, 3.0, 5.0])
    assert list(baselines.ses_level(train, 0.5)) == [1, 2, 3.5]
    assert list(baselines.ses(train, 2, 0.5)) == [3.5, 3.5]
    # A weight of 1 is the naive forecast.
    assert list(baselines.ses(train, 2, 1.0)) == list(baselines.naive(train, 2))
    assert baselines.ses_alpha(np.array([1.0, 2.0])) == 1.0


def test_the_smoothing_weight_is_high_for_a_walk_and_low_for_noise():
    gen = seeds.rng("test_package", "ses")
    walk = np.cumsum(gen.normal(size=400))
    noise = 50 + gen.normal(size=400)
    assert baselines.ses_alpha(walk) >= 0.9
    assert baselines.ses_alpha(noise) <= 0.1
    chosen = baselines.ses_alpha(walk)
    cost = {
        a: np.sum((walk[1:] - baselines.ses_level(walk, a)[:-1]) ** 2)
        for a in baselines.ALPHAS
    }
    assert chosen == min(cost, key=cost.get)  # the grid's best, one step ahead


def test_theta_adds_half_the_slope_of_the_line():
    line = 5 + 2 * np.arange(30.0)
    # With a weight of 1 the level is the last value, and each step adds half the slope.
    assert baselines.theta(line, 3, 1.0) == pytest.approx(
        line[-1] + 0.5 * 2 * np.arange(1, 4)
    )
    assert list(baselines.theta(np.array([4.0]), 2, 0.5)) == [4, 4]


def test_theta_agrees_with_statsmodels_given_its_weight():
    gen = seeds.rng("test_package", "theta")
    y = 100 + 0.3 * np.arange(400) + np.cumsum(gen.normal(0, 1, 400))
    fitted = ThetaModel(y, period=1, deseasonalize=False).fit(use_mle=False)
    theirs = np.asarray(fitted.forecast(6))
    ours = baselines.theta(y, 6, float(fitted.params["alpha"]))
    # The two start their smoothing differently; after 400 points it no longer shows.
    assert ours == pytest.approx(theirs, rel=1e-6)


def test_croston_by_hand():
    # Demands of 2 and 4, after gaps of 2 and 3 periods, each smoothed with 0.5.
    train = np.array([0.0, 2.0, 0.0, 0.0, 4.0])
    assert list(baselines.croston(train, 2, 0.5)) == [3 / 2.5, 3 / 2.5]
    assert list(baselines.croston(np.zeros(6), 3)) == [0, 0, 0]


def test_the_seasonal_index_recovers_a_season_and_gives_up_when_it_cannot():
    index = np.array([0.8, 1.0, 1.3, 0.9])
    series = 10 * np.tile(index, 5)
    assert baselines.seasonal_index(series, 4) == pytest.approx(index)
    assert baselines.seasonal_index(series, 4).mean() == pytest.approx(1)
    odd = np.tile([0.7, 1.0, 1.3], 6) * 20
    assert baselines.seasonal_index(odd, 3) == pytest.approx([0.7, 1.0, 1.3])
    assert list(baselines.seasonal_index(series[:11], 4)) == [
        1,
        1,
        1,
        1,
    ]  # under 3 seasons
    with_zero = series.copy()
    with_zero[5] = 0
    assert list(baselines.seasonal_index(with_zero, 4)) == [1, 1, 1, 1]
    assert list(baselines.seasonal_index(series, 1)) == [1]
    # Take the season out, forecast, put it back: the next season comes out right.
    ahead = baselines.seasonally(baselines.naive, series[:18], 6, 4)
    assert ahead == pytest.approx(10 * index[(18 + np.arange(6)) % 4])


def test_least_squares_recovers_an_autoregression():
    y = np.empty(60)
    y[0] = 0.0
    for t in range(1, 60):
        y[t] = 2 + 0.5 * y[t - 1]  # no noise: the fit is exact
    forecast, sd = models.ar_least_squares(y, 3, 1)
    assert sd == pytest.approx(0, abs=1e-9)
    assert forecast == pytest.approx(
        [2 + 0.5 * y[-1], 2 + 0.5 * (2 + 0.5 * y[-1]), 4], abs=1e-6
    )
    gen = seeds.rng("test_package", "ar")
    noisy = np.zeros(3000)
    for t in range(2, 3000):
        noisy[t] = 0.6 * noisy[t - 1] - 0.2 * noisy[t - 2] + gen.normal(0, 1.5)
    forecast, sd = models.ar_least_squares(noisy, 1, 2)
    assert sd == pytest.approx(1.5, rel=0.05)
    assert forecast[0] == pytest.approx(0.6 * noisy[-1] - 0.2 * noisy[-2], abs=0.3)


# ----------------------------------------------------------------------- data


def test_every_source_states_its_address_and_terms_and_is_in_the_manifest():
    manifest = data.read_manifest()
    assert set(manifest) == set(data.SOURCES)
    for name, source in data.SOURCES.items():
        assert source.licence and source.credit and source.about, name
        assert source.files, name
        for file, url in source.files:
            assert url.startswith("https://"), (name, file)
            held = manifest[name]["files"][file]
            assert held["url"] == url and held["bytes"] > 0, (name, file)
            assert len(held["sha256"]) == 64 and int(held["sha256"], 16) >= 0
    # The generic client name: no person and no address goes out with a request.
    assert all("@" not in source.agent for source in data.SOURCES.values())
    assert len(data.STOCKS_2006) == len(data.STOCKS_2026) == 10


def test_accepting_the_files_keeps_the_record_of_a_missing_one(tmp_path, monkeypatch):
    """One failed download must not erase what the manifest holds for the rest."""
    before = data.read_manifest()
    monkeypatch.setattr(data, "RAW", tmp_path / "raw")
    monkeypatch.setattr(data, "MANIFEST", tmp_path / "manifest.json")
    data.MANIFEST.write_text(json.dumps(before))
    file = data.SOURCES["lynx"].files[0][0]
    path = data.raw_path("lynx", file)
    path.parent.mkdir(parents=True)
    path.write_bytes(b"new bytes")
    data.write_manifest()
    after = data.read_manifest()
    new = after["lynx"]["files"][file]
    assert new["sha256"] == hashlib.sha256(b"new bytes").hexdigest()
    assert new["bytes"] == 9 and new["url"] == before["lynx"]["files"][file]["url"]
    # Every other source has no file here, and keeps every entry it had.
    assert {k: v for k, v in after.items() if k != "lynx"} == {
        k: v for k, v in before.items() if k != "lynx"
    }


def test_a_download_that_breaks_off_counts_as_no_download(
    tmp_path, monkeypatch, capsys
):
    """The server hangs up halfway: fall back on the stand-in, as for no network."""

    class HalfAnAnswer:
        def __enter__(self):
            return self

        def __exit__(self, *problem):
            return False

        def read(self):
            raise http.client.IncompleteRead(b"half")

    monkeypatch.setattr(data, "RAW", tmp_path / "raw")
    monkeypatch.delenv(data.OFFLINE, raising=False)
    monkeypatch.setattr(data.urllib.request, "urlopen", lambda *a, **k: HalfAnAnswer())
    assert data.fetch("lynx") is False
    assert "could not download" in capsys.readouterr().err
    assert [p for p in (tmp_path / "raw").rglob("*") if p.is_file()] == []
    assert data.load("lynx").source == "synthetic"


def test_read_tsf_takes_the_values_after_the_last_colon():
    text = "\n".join(
        [
            "# A comment",
            "@relation demo",
            "@attribute series_name string",
            "@frequency monthly",
            "@data",
            "T1:1998-01-01 00-00-00:0,2,0,1.5",
            "",
            "T2:1998-01-01 00-00-00:3,?,4",
        ]
    )
    first, second = data.read_tsf(text)
    assert list(first) == [0, 2, 0, 1.5]
    assert second[0] == 3 and np.isnan(second[1]) and second[2] == 4


def test_a_missing_value_takes_the_last_one_before_it_never_the_next():
    filled, missing = data.carry_forward(
        np.array([np.nan, 1.0, np.nan, np.nan, 4.0, np.nan])
    )
    assert list(filled) == [1, 1, 1, 1, 4, 4]
    assert list(missing) == [0, 2, 3, 5]
    whole = np.array([1.0, 2.0])
    filled, missing = data.carry_forward(whole)
    assert list(filled) == [1, 2] and len(missing) == 0


def test_readings_are_averaged_by_clock_hour():
    hours = np.array([-1, 0, 0, 1, 1, 3])
    values = np.array(
        [
            [9.0, 9.0],
            [1.0, 2.0],
            [3.0, np.nan],
            [5.0, np.nan],
            [7.0, np.nan],
            [4.0, 8.0],
        ]
    )
    got = data.hourly_mean(hours, values)
    assert got.shape == (4, 2)
    assert list(got[:, 0][[0, 1, 3]]) == [2, 6, 4] and np.isnan(got[2, 0])
    assert got[0, 1] == 2 and np.isnan(got[1, 1]) and got[3, 1] == 8


def test_a_price_file_is_read_in_the_time_of_its_exchange(tmp_path):
    # 2020-02-07 21:00 UTC is the close in New York; 2020-02-10 01:00 UTC is still the 9th there.
    chart = {
        "meta": {"exchangeTimezoneName": "America/New_York"},
        "timestamp": [1581109200, 1581296400],
        "indicators": {"adjclose": [{"adjclose": [10.5, 11.0]}]},
    }
    path = tmp_path / "DEMO.json"
    path.write_text(json.dumps({"chart": {"result": [chart]}}))
    days, close = data.read_chart(path)
    assert days == ["2020-02-07", "2020-02-09"] and list(close) == [10.5, 11.0]
    chart["indicators"]["adjclose"][0]["adjclose"][1] = None
    path.write_text(json.dumps({"chart": {"result": [chart]}}))
    with pytest.raises(ValueError, match="no adjusted close"):
        data.read_chart(path)


@pytest.fixture
def offline(tmp_path, monkeypatch):
    """A machine with no files and no network."""
    monkeypatch.setattr(data, "RAW", tmp_path / "raw")
    monkeypatch.setenv(data.OFFLINE, "1")
    return tmp_path


@pytest.mark.parametrize("name", ["airpassengers", "lynx", "births", "etth1", "jena"])
def test_without_a_file_or_a_network_a_series_is_a_flagged_stand_in(
    offline, name, capsys
):
    assert data.fetch(name, quiet=True) is False
    assert data.check(name)[0].endswith("is missing")
    series = data.load(name)
    assert "synthetic stand-in" in capsys.readouterr().err
    assert series.source == "synthetic" and series.name == name
    assert len(series) == data._STAND_INS[name].n and np.isfinite(series.y).all()
    assert np.array_equal(series.y, data.load(name).y)  # the same numbers every time
    assert not (offline / "raw").exists()  # nothing was written
    assert artifacts.synthetic({"meta": artifacts.describe(series)}) == [name]
    if name in {"etth1", "jena"}:
        assert series.covariates and all(
            len(c) == len(series) for c in series.covariates.values()
        )


def test_a_stand_in_survives_what_is_done_to_the_real_series(offline):
    for name in ("lynx", "airpassengers"):  # Parts 3 and 8 take their logarithm
        assert (data.load(name).y > 0).all(), name
    jena = data.load("jena")
    assert {*part08.OTHERS, part08.ALIAS} <= set(jena.covariates)
    for name, column in jena.covariates.items():
        assert len(column) == len(jena) and np.isfinite(column).all(), name


@pytest.mark.parametrize("part", ["part02", "part03", "part05", "part08"])
def test_a_quick_experiment_runs_on_stand_ins(offline, part):
    """With no file and no network it still builds, and says what it was built on.

    These four take seconds and keep nothing between runs. The others were run this
    way by hand.
    """
    built = importlib.import_module(f"ts_metrics_eval.experiments.{part}").build()
    used = built[part]["meta"]["data"]
    assert used and artifacts.synthetic(built[part]) == list(used)
    json.dumps(artifacts.clean(built), allow_nan=False)  # every number can be saved


def test_without_files_the_prices_are_a_flagged_stand_in(offline):
    prices = data.load_prices(data.STOCKS_2006)
    assert prices.source == "synthetic"
    assert prices.symbols == list(data.STOCKS_2006) and prices.close.shape == (
        len(prices),
        10,
    )
    assert (prices.close > 0).all()
    days = np.array(prices.days, dtype="datetime64[D]")
    assert np.is_busday(days).all() and (np.diff(days) > np.timedelta64(0, "D")).all()
    assert prices.days[0] >= data.STOCK_DAYS[0] and prices.days[-1] < data.STOCK_DAYS[1]
    assert np.array_equal(prices.close, data.load_prices(data.STOCKS_2006).close)


def _runs(node, path=""):
    """Yield every run of numbers in a saved file: a list, or a table's rows and columns."""
    if isinstance(node, dict):
        for key, value in node.items():
            yield from _runs(value, f"{path}.{key}")
        return
    try:
        block = np.array(node, dtype=float)
    except (TypeError, ValueError):
        block = None
    if block is not None and block.ndim == 1:
        yield path, block
    elif block is not None and block.ndim == 2:
        yield from ((f"{path}[{i}]", row) for i, row in enumerate(block))
        yield from ((f"{path}[:, {j}]", column) for j, column in enumerate(block.T))
    elif isinstance(node, list):
        for i, value in enumerate(node):
            yield from _runs(value, f"{path}[{i}]")


def _closest(ours: np.ndarray, theirs: np.ndarray) -> float:
    """The largest |correlation| between a column of one table and a column of the other."""
    both = np.corrcoef(ours, theirs, rowvar=False)
    return float(np.abs(both[: ours.shape[1], ours.shape[1] :]).max())


def test_no_saved_array_gives_back_the_prices_of_one_stock():
    """The prices may not be passed on, so try to get them back from Part 11's files.

    A saved array gives a stock away when a straight line takes it to that stock's
    own prices, to their logs or to its returns. The portfolio's path comes closest,
    at a correlation of 0.989 with Berkshire's price. A copy reaches 1.
    """
    every = {**data.STOCKS_2006, **data.STOCKS_2026}
    if not all(data.raw_path("stocks", f"{symbol}.json").exists() for symbol in every):
        pytest.skip("the prices are not on this machine")
    prices = data.load_prices(every)
    row = {day: i for i, day in enumerate(prices.days)}
    page, widget = artifacts.load("part11"), artifacts.load("widgets/part11")
    assert page["meta"]["data"]["stocks"]["source"] == "download"
    assert page["wealth"]["hindsight"]["days"] == page["wealth"]["chosen"]["days"]
    tried = 0
    for saved, days in (
        (page, page["wealth"]["chosen"]["days"]),
        (widget, widget["days"]),
    ):
        at = np.array([row[day] for day in days])
        close = prices.close[at]
        theirs = [close, np.log(close)]
        for horizon in widget["horizons"].values():
            if at.max() + horizon < len(prices):
                gross = prices.close[at + horizon] / close
                theirs += [gross, np.log(gross)]
        theirs = np.column_stack(theirs)
        ours = np.column_stack(
            [run for _, run in _runs(saved) if len(run) == len(days) and np.ptp(run)]
        )
        tried += ours.shape[1]
        assert _closest(ours, theirs) < 0.999
        # From one day of the list to the next: the return a monthly table would hold.
        step = close[1:] / close[:-1]
        assert _closest(ours[1:], np.column_stack([step, np.log(step)])) < 0.999
        # The test has to catch a copy: one stock's path, rounded as a file rounds it.
        copy = artifacts.stored(close[:, :1] / prices.close[0, 0])
        assert _closest(copy, theirs) > 0.999999
    assert tried > 100  # the portfolio's path and return, every quantile, PIT and CRPS


# ------------------------------------------------------- an experiment, twice


def test_an_experiment_run_twice_gives_the_same_file():
    page, widget = part05.synthetic()
    again_page, again_widget = part05.synthetic()
    assert json.dumps(artifacts.clean(page)) == json.dumps(artifacts.clean(again_page))
    assert json.dumps(artifacts.clean(widget, 8)) == json.dumps(
        artifacts.clean(again_widget, 8)
    )
    # The page's table is scored on the arrays as the widget's file holds them.
    digits = part05.DIGITS["widgets/part05"]
    y, mean = (np.array(artifacts.clean(widget[key], digits)) for key in ("y", "mean"))
    loud = np.array(widget["loud"], bool)
    for spread in widget["spread"]:
        sd = np.array(artifacts.clean(widget["spread"][spread], digits))
        scored = part05.score(y[loud], mean[loud], sd[loud])
        assert artifacts.clean(scored) == artifacts.clean(page["table"][spread]["loud"])
