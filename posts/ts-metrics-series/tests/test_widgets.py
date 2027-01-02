"""The widgets' JavaScript against the package, run under Node.

A widget computes in the reader's browser, so each metric is written twice: in
``src/ts_metrics_eval`` and in ``widgets/``. The first half of this file runs both
on the same numbers and compares them.

The second half runs each widget's own functions on the file that widget reads,
and holds the result to what the page prints from the page's file. A reader can
set the two side by side, so they have to agree to the last digit shown.

Needs Node 22.7 or newer, which reads the widgets' modules as they are. Without
it the whole file is skipped.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest
from scipy import stats
from ts_metrics_eval import (
    aggregate,
    artifacts,
    diagnostics,
    metrics,
    report,
    seeds,
    transforms,
)

ROOT = Path(__file__).resolve().parents[1]
BRIDGE = ROOT / "tests" / "node" / "call.mjs"
SPECIAL = {"NaN": float("nan"), "Infinity": float("inf"), "-Infinity": float("-inf")}


def _node() -> str | None:
    found = shutil.which("node")
    if found is None:
        return None
    said = subprocess.run([found, "--version"], capture_output=True, text=True)
    try:
        major, minor = (
            int(part) for part in said.stdout.strip().lstrip("v").split(".")[:2]
        )
    except ValueError:
        return None
    return found if (major, minor) >= (22, 7) else None


NODE = _node()
pytestmark = pytest.mark.skipif(NODE is None, reason="needs Node 22.7 or newer")


def _out(value):
    """Python to JSON: arrays become lists, a missing number becomes null."""
    if isinstance(value, np.ndarray):
        return _out(value.tolist())
    if isinstance(value, dict):
        return {str(key): _out(inner) for key, inner in value.items()}
    if isinstance(value, list | tuple):
        return [_out(inner) for inner in value]
    if isinstance(value, np.generic):
        return _out(value.item())
    if isinstance(value, float) and not np.isfinite(value):
        return None
    return value


def _back(value):
    if isinstance(value, str):
        return SPECIAL.get(value, value)
    if isinstance(value, list):
        return [_back(inner) for inner in value]
    if isinstance(value, dict):
        return {key: _back(inner) for key, inner in value.items()}
    return value


def js(*calls: tuple, **options) -> list:
    """Run widget functions under Node. A call is (module, function, *arguments)."""
    request = [
        {"module": module, "fn": fn, "args": _out(list(args)), **options}
        for module, fn, *args in calls
    ]
    done = subprocess.run(
        [NODE, str(BRIDGE), str(ROOT)],
        input=json.dumps(request, allow_nan=False),
        capture_output=True,
        text=True,
        timeout=300,
    )
    assert done.returncode == 0, done.stderr[-3000:]
    return _back(json.loads(done.stdout))


def ref(name: str, *at: str | int) -> dict:
    """A part of a saved file, read by Node as the browser reads it."""
    return {"$file": name, "at": list(at)}


def as_stored(value):
    """Round as a saved file does."""
    return artifacts.clean(value)


def near(value, rel: float = 5.1e-5):
    """Equal up to the rounding of a saved file: five significant digits."""
    return pytest.approx(value, rel=rel, abs=1e-12)


# ============================================================ the same metrics


def test_point_metrics_agree():
    rng = seeds.rng("test_widgets", "point")
    y = rng.normal(50, 10, 300)
    f = y + rng.normal(1, 5, 300)
    names = ("mae", "mse", "rmse", "mape", "smape")
    got = js(*[("metrics.js", name, y, f) for name in names])
    want = [getattr(metrics, name)(y, f) for name in names]
    assert got == pytest.approx(want, rel=1e-12)


def test_zeros_in_percentage_errors_agree():
    # A pair of zeros is no error in both. A missed zero makes MAPE infinite in both.
    y, f = np.array([0.0, 2.0, 4.0]), np.array([0.0, 3.0, 3.0])
    got = js(("metrics.js", "mape", y, f), ("metrics.js", "smape", y, f))
    assert got == pytest.approx([metrics.mape(y, f), metrics.smape(y, f)], rel=1e-12)
    f[0] = 1.0
    (mape,) = js(("metrics.js", "mape", y, f))
    assert mape == float("inf") == metrics.mape(y, f)


def test_median_and_quantile_agree_with_numpy():
    rng = seeds.rng("test_widgets", "quantile")
    for n in (1, 2, 7, 10):
        values = rng.normal(size=n)
        levels = [0.0, 0.05, 0.25, 0.5, 0.9, 1.0]
        got = js(
            ("metrics.js", "median", values),
            *[("metrics.js", "quantile", values, q) for q in levels],
        )
        want = [np.median(values), *[np.quantile(values, q) for q in levels]]
        assert got == pytest.approx(want, rel=1e-12, abs=1e-15)


def test_the_normal_distribution_agrees_with_scipy():
    z = np.linspace(-8, 8, 161)
    tails = 10.0 ** -np.arange(2, 13)
    p = np.concatenate([tails, np.linspace(0.02, 0.98, 97), 1 - tails])
    pdf, cdf, ppf = js(
        ("metrics.js", "pdf", *[[v] for v in z]),
        ("metrics.js", "cdf", *[[v] for v in z]),
        ("metrics.js", "quantileNormal", *[[v] for v in p]),
        each=True,
    )
    assert pdf == pytest.approx(stats.norm.pdf(z), rel=1e-13)
    assert cdf == pytest.approx(stats.norm.cdf(z), rel=1e-11)
    assert ppf == pytest.approx(stats.norm.ppf(p), rel=1e-9)
    assert js(
        ("metrics.js", "quantileNormal", 0), ("metrics.js", "quantileNormal", 1)
    ) == [
        float("-inf"),
        float("inf"),
    ]


def test_quantile_and_interval_scores_agree():
    rng = seeds.rng("test_widgets", "interval")
    y = rng.normal(10, 3, 400)
    mean, sd = y + rng.normal(0, 2, 400), rng.uniform(1, 4, 400)
    lower, upper = metrics.gaussian_interval(mean, sd, 0.8)
    q = metrics.gaussian_quantile(mean, sd, 0.3)
    got = js(
        ("metrics.js", "pinball", y, q, 0.3),
        ("metrics.js", "pinball", y, mean, 0.5),
        ("metrics.js", "coverage", y, lower, upper),
        ("metrics.js", "width", lower, upper),
        ("metrics.js", "intervalScore", y, lower, upper, 0.2),
    )
    want = [
        metrics.pinball(y, q, 0.3),
        metrics.mae(y, mean) / 2,  # the identity the page states
        metrics.coverage(y, lower, upper),
        metrics.width(lower, upper),
        metrics.interval_score(y, lower, upper, 0.2),
    ]
    assert got == pytest.approx(want, rel=1e-12)


def test_distribution_scores_agree():
    rng = seeds.rng("test_widgets", "distribution")
    mean, sd = rng.normal(0, 5, 400), rng.uniform(0.2, 6, 400)
    y = mean + sd * rng.standard_t(4, 400)  # some outcomes far out in the tails
    got = js(
        ("metrics.js", "crpsGaussian", y, mean, sd),
        ("metrics.js", "logScoreGaussian", y, mean, sd),
    )
    want = [metrics.crps_gaussian(y, mean, sd), metrics.log_score_gaussian(y, mean, sd)]
    assert got == pytest.approx(want, rel=1e-11)


def test_the_pit_histogram_agrees_on_the_edges_of_its_bins():
    # Shares of 10,000 draws land on a bin's edge often: 0.3 must go one way in both.
    rng = seeds.rng("test_widgets", "pit")
    edges = np.arange(0, 11) / 10
    pit = np.concatenate(
        [edges, rng.integers(0, 10001, 500) / 10000, rng.uniform(size=300)]
    )
    for bins in (10, 20):
        (counts,) = js(("metrics.js", "pitHistogram", pit, bins))
        assert sum(counts) == len(pit)
        assert np.array(counts) / len(pit) == pytest.approx(
            metrics.pit_histogram(pit, bins), abs=1e-15
        )


def test_autocorrelations_and_ljung_box_agree():
    rng = seeds.rng("test_widgets", "acf")
    x = np.zeros(600)
    shocks = rng.normal(size=600)
    for t in range(1, 600):
        x[t] = 0.6 * x[t - 1] + shocks[t]
    acf, test, white = js(
        ("metrics.js", "acf", x, 24),
        ("metrics.js", "ljungBox", x, 24, 2),
        ("metrics.js", "ljungBox", shocks, 12),
    )
    assert acf == pytest.approx(diagnostics.acf(x, 24), rel=1e-11)
    q, p = diagnostics.ljung_box(x, 24, 2)
    assert test["q"] == pytest.approx(q, rel=1e-11)
    assert test["p"] == pytest.approx(p, abs=1e-12)
    q, p = diagnostics.ljung_box(shocks, 12)
    assert (white["q"], white["p"]) == pytest.approx((q, p), rel=1e-8)


def test_the_chi_square_tail_agrees_with_scipy():
    pairs = [
        [x, df]
        for df in (1, 2, 5, 12, 24, 48, 72)
        for x in (0.01, 0.5, df / 2, df, 2 * df, 4 * df, 400)
    ]
    (got,) = js(("metrics.js", "chiSquareTail", *pairs), each=True)
    want = [stats.chi2.sf(x, df) for x, df in pairs]
    assert got == pytest.approx(want, rel=1e-8, abs=1e-13)
    assert js(("metrics.js", "chiSquareTail", 0, 3)) == [1]


def test_ranks_agree_with_scipy():
    rows = [
        [3.0, 1.0, 2.0, 2.0],
        [5.0, 5.0, 5.0, 5.0],
        [0.1, -4.0, 9.0, 0.1],
        [1.0, 2.0, 3.0, 4.0],
    ]
    (got,) = js(("metrics.js", "ranks", *[[row] for row in rows]), each=True)
    assert got == [list(stats.rankdata(row, method="average")) for row in rows]


def _table(holes: bool = True) -> np.ndarray:
    """Errors of four methods on sixty series: a tie, a zero and two missing values."""
    rng = seeds.rng("test_widgets", "table")
    errors = rng.lognormal(0, 1, (60, 4)) * rng.lognormal(3, 2, (60, 1))
    errors[3, 1] = errors[3, 2]  # a tie for a rank
    errors[7] = errors[7, 0]  # a series every method shares
    if holes:
        errors[11, 2] = 0.0  # no ratio to take
        errors[19, 0] = np.nan
        errors[23, 3] = np.inf
    return errors


@pytest.mark.parametrize("rule", list(aggregate.RULES))
def test_a_rule_over_many_series_agrees(rule):
    errors = _table()
    (got,) = js(("metrics.js", "aggregate", errors, rule, 1))
    want = aggregate.summarise(errors, rule, 1)
    assert got["values"] == pytest.approx(want["values"], rel=1e-12)
    assert got["order"] == want["order"]
    assert got["used"] == want["used"] == (57 if rule == "gmean" else 58)
    assert got["higher"] == aggregate.RULES[rule][1]


@pytest.mark.parametrize("rule", list(aggregate.RULES))
def test_the_bootstrap_agrees_draw_for_draw(rule):
    errors = _table()
    (got,) = js(("metrics.js", "bootstrap", errors, rule, 0, 200, 7))
    want = aggregate.bootstrap(errors, rule, 0, 200, 7)
    assert sum(got["first"]) == pytest.approx(1)
    for key in ("first", "low", "high"):
        assert got[key] == pytest.approx(want[key], rel=1e-11), key


def test_a_tie_goes_to_the_method_listed_first():
    assert (
        js(
            ("metrics.js", "first", [2, 1, 1, 3], False),
            ("metrics.js", "first", [2, 3, 3, 1], True),
        )
        == [aggregate.first([2, 1, 1, 3], False), aggregate.first([2, 3, 3, 1], True)]
        == [1, 1]
    )


def test_the_share_of_the_largest_series_agrees():
    values = _table(holes=False)[:, 0]
    got = js(*[("metrics.js", "topShare", values, count) for count in (1, 10, 60)])
    assert got == pytest.approx(
        [aggregate.top_share(values, c) for c in (1, 10, 60)], rel=1e-12
    )
    assert got[-1] == pytest.approx(1)


@pytest.mark.parametrize("seed", [0, 1, 2027, 2**32 - 1, 2**40 + 5])
def test_the_generator_draws_the_same_numbers(seed):
    (got,) = js(("metrics.js", "mulberry32", seed), draws=200)
    draw = seeds.mulberry32(seed)
    assert got == [draw() for _ in range(200)]
    assert all(0 <= v < 1 for v in got)


def test_numbers_are_printed_alike_on_the_page_and_in_a_widget():
    values = [
        0, 0.004, -0.004, 0.005, 0.015, 0.045, 0.125, 0.135, 0.7925, 0.79792, 1.005, 2.5,
        2.675, 7.7248, 60.25, 60.35, 79.25, 99.95, 100.5, 999.5, 999.95, 1234.5, 1500,
        1234.567, -0.5, -2.5, -60.25, -1234.5, 12345.678, 1e6, 0.0499999,
    ]  # fmt: skip
    cases = [[v, digits] for v in values for digits in (0, 1, 2, 3)]
    shown, percents = js(
        ("parts.js", "show", *cases),
        ("parts.js", "percent", *cases),
        each=True,
    )
    assert shown == [report.num(v, digits) for v, digits in cases]
    assert percents == [report.pct(v, digits) for v, digits in cases]


def test_the_way_back_from_a_transform_agrees():
    rng = seeds.rng("test_widgets", "transform")
    y = rng.lognormal(3, 1, 50)
    for lam in (0, 0.25, 0.5, 0.75, 1):
        w = transforms.forward(y, lam)
        sd = rng.uniform(0.05, 0.6, 50)
        there, back, mean = js(
            ("part08.js", "forward", *[[v, lam] for v in y]),
            ("part08.js", "inverse", *[[v, lam] for v in w]),
            ("part08.js", "inverseMean", *[[m, s, lam] for m, s in zip(w, sd)]),
            each=True,
        )
        assert there == pytest.approx(w, rel=1e-12)
        assert back == pytest.approx(transforms.inverse(w, lam), rel=1e-12)
        assert back == pytest.approx(y, rel=1e-9)
        assert mean == pytest.approx(transforms.inverse_mean(w, sd, lam), rel=1e-12)
    # Below the range of the transform the way back is 0 in both.
    assert (
        js(("part08.js", "inverse", -5, 0.5))
        == [0]
        == [float(transforms.inverse(-5.0, 0.5))]
    )


def test_the_tests_on_autocorrelations_agree():
    w = artifacts.load("widgets/part07")
    for forecast in ("truth", "ridge"):
        for step in w["steps"]:
            held = w["by"][forecast][str(step)]
            r, n = np.array(held["acf"]), held["n"]
            here = ref("widgets/part07", "by", forecast, str(step), "acf")
            band, wide, test, worth, top = js(
                ("part07.js", "band", n),
                ("part07.js", "wideBand", here, n, step),
                ("part07.js", "ljungBox", here, n, 48),
                ("part07.js", "worth", here, n, 48),
                ("part07.js", "largest", here, 48, step),
            )
            assert band == pytest.approx(diagnostics.white_band(n), rel=1e-12)
            assert wide == pytest.approx(
                diagnostics.overlap_band(r, n, step), rel=1e-12
            )
            q, p = diagnostics.ljung_box_of(r[:48], n)
            assert test["q"] == pytest.approx(q, rel=1e-11)
            assert test["p"] == pytest.approx(p, rel=1e-6, abs=1e-12)
            assert worth == pytest.approx(
                diagnostics.effective_length_of(r[:48], n), rel=1e-11
            )
            at = step - 1 + int(np.argmax(np.abs(r[step - 1 : 48])))
            assert top == {"lag": at + 1, "r": r[at]}
    assert js(("part07.js", "largest", [0.1, 0.2], 2, 3)) == [None]


# ================================================= each widget against its page


def test_part_1_the_widget_scores_the_folds_as_the_page_does():
    w, p = artifacts.load("widgets/part01"), artifacts.load("part01")
    horizon = p["setup"]["horizon"]
    pairs = [(window, model) for window in w["windows"] for model in w["models"]]
    got = js(
        *[
            ("part01.js", "allFolds", ref("widgets/part01"), window, model, horizon, 0)
            for window, model in pairs
        ]
    )
    for (window, model), folds in zip(pairs, got):
        errors = [fold["error"] for fold in folds]
        assert [fold["origin"] for fold in folds] == list(
            range(w["first_origin"], w["first_origin"] + p["setup"]["folds"])
        )
        assert errors == near(p["fold_mae"][window][model])
        assert np.mean(errors) == near(p["scores"][window][model]["mae"])
    # A gap moves the test months later and leaves fewer folds.
    (gapped,) = js(
        ("part01.js", "allFolds", ref("widgets/part01"), "expanding", "snaive", 6, 3)
    )
    y, first = np.array(w["y"]), w["first_origin"]
    assert len(gapped) == len(y) - 1 - 3 - 6 - first + 1
    path = np.array(w["paths"]["expanding"]["snaive"][0])
    assert gapped[0]["error"] == pytest.approx(
        np.mean(np.abs(y[first + 4 : first + 10] - path[3:9]))
    )


def test_part_2_the_widget_scores_equal_the_pages():
    w, p = artifacts.load("widgets/part02"), artifacts.load("part02")
    calls, keys = [], []
    for name, series in w["series"].items():
        here = ref("widgets/part02", "series", name)
        calls.append(
            ("part02.js", "bestBaseline", here, w["baselines"], series["horizon"])
        )
        keys.append((name, None))
        for method in w["methods"]:
            calls.append(("part02.js", "scores", here, method, series["horizon"]))
            keys.append((name, method))
    for (name, method), got in zip(keys, js(*calls)):
        page = p["series"][name]
        if method is None:
            assert got == page["best"], name
            continue
        for score in ("mae", "mase", "rmsse"):
            assert got[score] == near(page[score][method]), (name, method, score)
    for name, page in p["series"].items():
        # The tile "against the best baseline" is the page's relative MAE. Three
        # numbers were rounded to five digits here, the two errors and their
        # ratio, so the two sides may differ by three roundings, not by one.
        assert page["mae"]["ridge"] / page["mae"][page["best"]] == near(
            page["relative"], rel=1.6e-4
        )


def test_part_3_the_widget_finds_the_pages_lowest_scores():
    w, p = artifacts.load("widgets/part03"), artifacts.load("part03")
    for name, series in w["series"].items():
        page = p["constant"][name]
        assert series["best"] == page["best"]
        values, counts = np.array(series["values"], float), np.array(series["counts"])
        assert counts.sum() == series["n"] == p["series"][name]["n"]
        y = np.repeat(values, counts)
        here = [
            ref("widgets/part03", "series", name, key) for key in ("values", "counts")
        ]
        constants = [
            series["best"][metric] for metric in ("mae", "rmse", "mape", "smape")
        ]
        *got, zeros = js(
            *[("part03.js", "score", *here, c) for c in constants],
            ("part03.js", "zerosOf", *here),
        )
        # With a zero in the series MAPE is infinite for every forecast but 0.
        assert zeros == (y == 0).sum()
        assert (zeros > 0) == (series["best"]["mape"] == 0)
        for metric, c, scores in zip(("mae", "rmse", "mape", "smape"), constants, got):
            f = np.full(len(y), float(c))
            package = {
                "mae": metrics.mae(y, f),
                "rmse": metrics.rmse(y, f),
                "mape": metrics.mape(y, f),
                "smape": metrics.smape(y, f),
            }
            assert scores == pytest.approx(package, rel=1e-11), (name, metric)
            lowest = page["lowest"][metric]
            if lowest is None:  # a saved file holds no infinity
                assert scores[metric] == float("inf")
            else:
                assert scores[metric] == near(lowest), (name, metric)


def test_part_4_the_widget_intervals_equal_the_pages():
    w, p = artifacts.load("widgets/part04"), artifacts.load("part04")
    calls, keys = [], []
    for name, series in w["series"].items():
        for who in series["by"]:
            for level in p["levels"]:
                here = [
                    ref("widgets/part04", "series", name, "by", who, key)
                    for key in ("z", "sd")
                ]
                calls.append(("part04.js", "scores", *here, level, 1))
                keys.append((name, who, level))
    for (name, who, level), got in zip(keys, js(*calls)):
        page = p["table"][name][who][str(level)]
        for share in ("coverage", "below", "above"):
            assert as_stored(got[share]) == page[share], (name, who, level, share)
        assert got["width"] == near(page["width"]), (name, who, level)
        assert got["score"] == near(page["score"]), (name, who, level)
    # The multiple the widget calls best has the lowest score on its own grid.
    fine = [2 ** (-2 + 5 * i / 120) for i in range(121)]
    here = [
        ref("widgets/part04", "series", "births", "by", "ridge", key)
        for key in ("z", "sd")
    ]
    best, *curve = js(
        ("part04.js", "bestMultiple", *here, 0.8, fine),
        *[("part04.js", "scores", *here, 0.8, k) for k in fine],
    )
    assert best["score"] == min(point["score"] for point in curve)
    assert best["k"] == fine[int(np.argmin([point["score"] for point in curve]))]


def test_part_5_the_widget_scores_equal_the_pages():
    w, p = artifacts.load("widgets/part05"), artifacts.load("part05")
    loud = np.array(w["loud"], bool)
    keep = {"all": np.ones(len(loud), bool), "quiet": ~loud, "loud": loud}
    pairs = [(spread, days) for spread in w["spread"] for days in keep]
    got = js(
        *[
            (
                "part05.js",
                "scores",
                ref("widgets/part05", "y"),
                ref("widgets/part05", "mean"),
                ref("widgets/part05", "spread", spread),
                keep[days].tolist(),
            )
            for spread, days in pairs
        ]
    )
    for (spread, days), scores in zip(pairs, got):
        page = p["synthetic"]["table"][spread][days]
        assert scores["n"] == page["n"]
        # Exactly the page's numbers: both count the same days inside the interval.
        for key in ("coverage", "crps", "logs", "pit"):
            assert as_stored(scores[key]) == page[key], (spread, days, key)


def test_part_6_the_widget_curves_are_the_pages():
    w, p = artifacts.load("widgets/part06"), artifacts.load("part06")
    curves = ref("widgets/part06", "blocks", "all", "curves")
    steps = [1, 6, 12, 24, 48]
    every = list(range(1, p["setup"]["horizon"] + 1))
    *at, whole, squared, order = js(
        *[("part06.js", "windowErrors", curves, "mae", [h]) for h in steps],
        ("part06.js", "windowErrors", curves, "mae", every),
        ("part06.js", "windowErrors", curves, "rmse", every),
        ("part06.js", "ranking", {"b": 2.0, "a": 1.0, "c": 3.0}),
    )
    for h, means in zip(steps, at):
        for method, value in means.items():
            assert value == near(p["summary"][method]["at"][str(h)]), (method, h)
    assert order == [["a", 1.0], ["b", 2.0], ["c", 3.0]]
    assert min(whole, key=whole.get) == p["winners"]["mean"]
    for method, value in whole.items():
        assert value == near(np.mean(p["curves"][method]["mae"])), method
    for method, value in squared.items():
        by_step = np.array(w["blocks"]["all"]["curves"][method]["rmse"])
        assert value == pytest.approx(np.sqrt(np.mean(by_step**2)), rel=1e-12)
    assert w["blocks"]["all"]["n"] == p["setup"]["origins"]
    for block, held in p["origin_hour"].items():
        assert w["blocks"][block]["n"] == held["n"]
        for method, curve in held["mae"].items():
            assert w["blocks"][block]["curves"][method]["mae"] == curve, (block, method)


def test_part_6_the_rmse_over_a_stretch_pools_the_squares():
    """Over several steps the squares are averaged, then the root is taken."""
    gen = seeds.rng("tests", "part06")
    error = gen.normal(0, 1, (200, 6)) * np.arange(1, 7)  # larger at far steps
    by_step = {
        "mae": np.abs(error).mean(axis=0),
        "rmse": np.sqrt((error**2).mean(axis=0)),
    }
    steps = [2, 3, 4, 5]
    mae, rmse, one = js(
        ("part06.js", "windowErrors", {"a": by_step}, "mae", steps),
        ("part06.js", "windowErrors", {"a": by_step}, "rmse", steps),
        ("part06.js", "windowErrors", {"a": by_step}, "rmse", [3]),
    )
    pooled = error[:, 1:5]
    assert mae["a"] == pytest.approx(np.abs(pooled).mean(), rel=1e-12)
    assert rmse["a"] == pytest.approx(np.sqrt((pooled**2).mean()), rel=1e-12)
    assert rmse["a"] > by_step["rmse"][1:5].mean()  # the mean of the roots
    assert one["a"] == pytest.approx(by_step["rmse"][2], rel=1e-12)


def test_part_6_a_tie_goes_to_the_seasonal_naive():
    """At steps 24 and 48 the two baselines state the same value. The page names one."""
    w, p = artifacts.load("widgets/part06"), artifacts.load("part06")
    for block in w["blocks"].values():
        for metric in ("mae", "rmse"):
            naive, snaive = (block["curves"][k][metric] for k in ("naive", "snaive"))
            assert naive[23] == snaive[23] and naive[47] == snaive[47]
    means = {k: c["mae"][23] for k, c in w["blocks"]["all"]["curves"].items()}
    assert list(means)[:2] == ["naive", "snaive"]  # the file lists the naive first
    order, other = js(
        ("part06.js", "ranking", means),
        ("part06.js", "ranking", {"b": 1.0, "snaive": 1.0, "a": 1.0, "c": 0.5}),
    )
    assert [key for key, _ in order[:2]] == ["snaive", "naive"]
    assert [key for key, _ in other] == ["c", "snaive", "b", "a"]
    run = next(r for r in p["winners"]["runs"] if r["first"] <= 24 <= r["last"])
    assert run["method"] == "snaive"


def test_part_8_the_widget_scores_equal_the_pages():
    w, p = artifacts.load("widgets/part08"), artifacts.load("part08")
    assert w["lambdas"] == p["lambdas"] and w["ways"] == p["ways"]
    keys, calls = [], []
    for name, series in w["series"].items():
        for lam in w["lambdas"]:
            held = ["widgets/part08", "series", name, "by", f"{lam:g}"]
            for way in w["ways"]:
                calls.append(
                    ("part08.js", "onScale", ref("widgets/part08", "series", name, "actual"),
                     ref(*held, "mu"), ref(*held, "sd"), lam, way)
                )  # fmt: skip
                keys.append((name, f"{lam:g}", way))
    pairs = js(*calls)
    scored = js(*[("part08.js", "scores", pair) for pair in pairs])
    for (name, lam, way), got in zip(keys, scored):
        page = p["scale"][name]["by"][lam][way]
        assert as_stored(got["above"]) == page["above"], (name, lam, way)
        for key in ("mae", "rmse"):
            assert got[key] == near(page[key]), (name, lam, way, key)
        assert got["bias"] == pytest.approx(
            page["bias"], rel=1e-3, abs=1e-4 * got["mae"]
        ), (name, lam, way)


def test_part_9_the_widget_verdicts_equal_the_pages():
    w, p = artifacts.load("widgets/part09"), artifacts.load("part09")
    assert (w["draws"], w["top"]) == (p["draws"], p["top"])
    for name, held in w["sets"].items():
        mae, scale = np.array(held["mae"], float), np.array(held["scale"], float)
        (scaled,) = js(
            ("part09.js", "errorsOf", ref("widgets/part09", "sets", name), "scaled")
        )
        assert np.array_equal(
            np.array(scaled, float), mae / scale[:, None], equal_nan=True
        )
        tables = {"mae": mae, "scaled": mae / scale[:, None]}
        pairs = [(error, rule) for error in w["errors"] for rule in w["rules"]]
        got = js(
            *[
                ("metrics.js", "aggregate", tables[error], rule, 0)
                for error, rule in pairs
            ],
            *[
                (
                    "metrics.js",
                    "bootstrap",
                    tables[error],
                    rule,
                    0,
                    w["draws"],
                    w["seed"],
                )
                for error, rule in pairs
            ],
        )
        for (error, rule), now, again in zip(
            pairs, got[: len(pairs)], got[len(pairs) :]
        ):
            page = p["rules"][name][error][rule]
            assert now["values"] == near(page["values"]), (name, error, rule)
            assert now["order"] == page["order"], (name, error, rule)
            assert now["used"] == page["used"], (name, error, rule)
            assert held["methods"][now["order"][0]] == page["winner"]
            # The share of bootstrap samples each method wins: the same count of 1,000.
            assert as_stored(again["first"]) == page["first"], (name, error, rule)
            assert as_stored(again["first"][now["order"][0]]) == page["winner_first"]
            assert again["low"] == near(page["low"]), (name, error, rule)
            assert again["high"] == near(page["high"]), (name, error, rule)


def test_part_9_a_missing_error_stays_missing_when_scaled():
    """In JavaScript null / 2 is 0, and a 0 would win every rank."""
    held = {"mae": [[2.0, None, 6.0], [1.0, 3.0, 4.0]], "scale": [2.0, None]}
    scaled, plain = js(
        ("part09.js", "errorsOf", held, "scaled"),
        ("part09.js", "errorsOf", held, "mae"),
    )
    assert scaled[0][0] == 1.0 and scaled[0][2] == 3.0
    assert np.isnan(scaled[0][1]) and np.isnan(scaled[1]).all()
    assert plain == held["mae"]
    # Neither row is complete, so no rule may use one.
    (rows,) = js(("metrics.js", "completeRows", scaled, "mean"))
    assert rows == []


def test_part_9_the_way_the_widget_prints_a_number():
    cases = [[0.123456, "mean"], [1.23456, "mean"], [12.3456, "median"], [123.456, "gmean"],
             [1234.56, "rank"], [0.641, "best"]]  # fmt: skip
    (got,) = js(("part09.js", "fine", *cases), each=True)
    assert got == ["0.1235", "1.235", "12.35", "123.5", "1,235", "64.1%"]


def test_part_10_the_widget_names_the_loudest_and_the_silent_metrics():
    w = artifacts.load("widgets/part10")
    power = w["faults"]["one"]["power"]["whole"][w["faults"]["one"]["shown"]]
    loudest, silent, none, one, three = js(
        ("part10.js", "loudest", power),
        ("part10.js", "silent", power),
        ("part10.js", "listed", []),
        ("part10.js", "listed", ["MAE"]),
        ("part10.js", "listed", ["MAE", "RMSE", "CRPS"]),
    )
    assert loudest == int(np.argmax(power))  # the first of a tie
    assert silent == [i for i, share in enumerate(power) if share < 0.1]
    assert [w["metrics"][i] for i in silent][:3] == ["mae", "rmse", "bias"]
    assert (none, one, three) == ("", "MAE", "MAE, RMSE and CRPS")


def test_part_11_the_widget_coverage_equals_the_pages():
    w, p = artifacts.load("widgets/part11"), artifacts.load("part11")
    table = p["table"]["chosen"]
    calls, keys = [], []
    for model in w["labels"]:
        for h, horizon in enumerate(w["horizons"]):
            outcome = ref("widgets/part11", "outcome", h)
            quantiles = ref("widgets/part11", "quantiles", model, h)
            for level in (0.5, 0.8, 0.9):
                calls.append(
                    ("part11.js", "inside", outcome, quantiles, w["levels"], level)
                )
                keys.append((model, horizon, level))
            calls.append(
                (
                    "metrics.js",
                    "pitHistogram",
                    ref("widgets/part11", "pit", model, h),
                    10,
                )
            )
            keys.append((model, horizon, "pit"))
    for (model, horizon, what), got in zip(keys, js(*calls)):
        page = table[model][horizon]
        if what == "pit":
            assert as_stored(np.array(got) / sum(got)) == page["pit"], (model, horizon)
            continue
        for share in ("coverage", "below", "above"):
            assert as_stored(got[share]) == page[str(what)][share], (
                model,
                horizon,
                what,
                share,
            )
    for model in w["labels"]:
        for h, horizon in enumerate(w["horizons"]):
            assert np.mean(w["crps"][model][h]) == near(table[model][horizon]["crps"])
    assert js(
        ("part11.js", "dayName", "2020-02-07"),
        ("part11.js", "signed", 0.052),
        ("part11.js", "signed", -0.1),
    ) == [
        "7 Feb 2020",
        "+5.2%",
        "−10.0%",
    ]
