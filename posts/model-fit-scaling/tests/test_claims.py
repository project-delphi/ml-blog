"""The numbers that the pages state in words agree with the stored results.

Tables and figures are drawn from the results when a page renders. Sentences are typed by
hand, so every number in a sentence is checked here. A smoke run has other numbers, and the
checks are skipped for it.
"""

from itertools import product
from math import comb

import numpy as np
import pandas as pd
import pytest
from fit_scaling import (
    artifacts,
    comparison,
    draws,
    glm,
    metrics,
    models,
    report,
    selection,
)
from fit_scaling.artifacts import load
from fit_scaling.experiments import TABLE_AND_NOISE, WIDE
from fit_scaling.features import Prepare, mix
from fit_scaling.splits import folds, purged_folds, walk_forward
from fit_scaling.sweeps import Piece
from sklearn.neural_network import MLPClassifier


def full(*datasets):
    """Skip a test unless these data sets hold the results of a full run."""
    states = artifacts.state(list(datasets))
    if any(state != "full run" for state in states.values()):
        pytest.skip(f"needs a full run: {states}")


def means(dataset, value, table="scores", **keep):
    """Averages over the seeds, one row per size."""
    return load(dataset, table, **keep).groupby("p")[value].mean()


def by_seed(dataset, value, table="scores", **keep):
    """One row per size and one column per seed."""
    return load(dataset, table, **keep).pivot(index="p", columns="seed", values=value)


# ---- 00, overview ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("dataset", "metrics"),
    [
        ("synth-logit", comparison.CLASSIFICATION),
        ("synth-linear", comparison.REGRESSION),
    ],
)
def test_overview_scores_improve_on_training_rows_and_get_worse_on_others(
    dataset, metrics
):
    full(dataset)
    result = comparison.compare(
        dataset, metrics, 10, 200, path="noise", kind="gaussian"
    )
    says = result.set_index(["kind", "rows"])["verdict"]
    for kind in set(result["kind"]) - {"Calibration", "Information criteria"}:
        assert set(says[kind, "Training"]) == {"better"}, kind
        for rows in ("Dev", "Test"):
            assert set(says[kind, rows]) == {"worse"}, (kind, rows)
    assert set(says["Information criteria", "Training"]) == {"worse"}
    assert "worse" not in set(says["Calibration", "Training"])
    if dataset == "synth-logit":  # the first table: every metric on the dev rows
        dev = result[result["rows"] == "Dev"]
        assert set(dev["verdict"]) == {"worse"} and len(dev) == 11
    slope = result[result["metric"] == "Slope β"].set_index("rows")["verdict"]
    assert dict(slope) == {"Training": "no change", "Dev": "worse", "Test": "worse"}


def test_half_of_the_customers_renew():
    """The made-up customers of the overview, 1,000 to train on and 4,000 to test on."""
    shares = []
    for seed in range(10):
        draw = draws.make_draw(Piece("synth-logit", seed, (10,)))
        assert [len(rows) for rows in draw.y] == [1000, 4000]
        shares.append(draw.y[0].mean())
    assert np.mean(shares) == pytest.approx(0.5, abs=0.01)


def odds(f):
    return f / (1 - f)


def chance(o):
    return o / (1 + o)


def test_four_customers():
    """Every number of the worked example, before and after the odds are squared."""
    f, y = np.array([0.9, 0.8, 0.6, 0.3]), np.array([1, 0, 1, 0])
    surprise = -np.log(np.where(y == 1, f, 1 - f))
    assert list(surprise.round(2)) == [0.11, 1.61, 0.51, 0.36]
    assert list(((f - y) ** 2).round(2)) == [0.01, 0.64, 0.16, 0.09]
    assert metrics.log_loss(f, y) == pytest.approx(0.65, abs=0.005)
    assert metrics.brier(f, y) == pytest.approx(0.225)
    assert metrics.brier(np.full(4, y.mean()), y) == pytest.approx(0.25)
    assert 1 - 0.225 / 0.25 == pytest.approx(0.1)
    extreme = chance(odds(f) ** 2)
    assert odds(f)[1] == pytest.approx(4)
    assert list((100 * extreme).round()) == [99, 94, 69, 16]
    for g in (f, extreme):
        assert metrics.roc_auc(g, y) == ((g > 0.5) == y).mean() == 0.75
    assert -np.log(1 - extreme[1]) == pytest.approx(2.83, abs=0.005)
    assert metrics.log_loss(extreme, y) == pytest.approx(0.85, abs=0.005)
    # The power 0.5 undoes the square.
    assert np.allclose(chance(odds(extreme) ** 0.5), f)
    # The charges of AIC, BIC and AICc for 200 features, 1,000 rows.
    d, n = 201, 1000
    assert d / n == pytest.approx(0.2, abs=0.005)
    assert d * np.log(n) / 2 / n > d / (n - d - 1) > d / n


def test_overview_skill_falls_below_zero():
    full("synth-logit")
    keep = {"family": "mle", "path": "noise", "kind": "gaussian", "split": "cv5"}
    for skill in ("log_skill", "brier_skill"):
        assert (by_seed("synth-logit", skill, **keep).loc[200] < 0).all()
    # Log loss is then worse than that of 50% for everyone, on test rows too.
    for split in ("cv5", "test"):
        loss = by_seed("synth-logit", "log_loss", **{**keep, "split": split})
        assert (loss.loc[200] > np.log(2)).all(), split
        for score in ("auc", "accuracy"):
            good = by_seed("synth-logit", score, **{**keep, "split": split})
            assert (good.loc[200] < good.loc[10]).all(), (split, score)


def test_overview_numbers_in_the_takeaway():
    full("synth-logit")
    keep = {"family": "mle", "path": "noise", "kind": "gaussian"}
    for split, typed in (("train", (0.55, 0.44)), ("test", (0.55, 0.74))):
        loss = means("synth-logit", "log_loss", split=split, **keep)
        assert (round(loss[10], 2), round(loss[200], 2)) == typed, split
    # The size that the dev rows choose, and the score that the overview reports for it.
    dev = means("synth-logit", "log_loss", split="cv5", **keep)
    assert dev[10] < dev[200]
    assert round(loss[10], 3) == 0.554
    # The 190 new weights cost AIC more than they take off the training loss.
    train = means("synth-logit", "log_loss", split="train", **keep)
    aic = means("synth-logit", "aic", "fits", **keep)
    added = aic - train
    assert added[200] - added[10] == pytest.approx(0.19, abs=1e-6)
    assert train[10] - train[200] == pytest.approx(0.11, abs=0.005)


def test_overview_what_the_explorer_shows():
    """AIC prefers 500 features, where the training loss is 0 and the dev loss about 9."""
    full("synth-logit")
    keep = {"family": "mle", "path": "noise", "kind": "gaussian"}
    aic = means("synth-logit", "aic", "fits", **keep)
    assert aic.idxmin() == 500
    assert aic[200] > aic[10]  # the smaller step, at which AIC did warn
    train = means("synth-logit", "log_loss", split="train", **keep)
    assert train[500] < 0.005
    assert aic[500] - train[500] == pytest.approx(0.5, abs=0.005)
    folds = means("synth-logit", "log_loss", split="cv5", **keep)
    assert folds[500] == pytest.approx(9, abs=0.1)


# ---- 01, truth known --------------------------------------------------------------------------


def test_cost_of_learning_one_number():
    """A share of one half, estimated from 1,000 customers and used as the forecast."""
    n, share = 1000, 0.5

    def excess(guess):
        return share * np.log(share / guess) + (1 - share) * np.log(
            (1 - share) / (1 - guess)
        )

    typical = np.sqrt(share * (1 - share) / n)
    assert typical == pytest.approx(0.016, abs=0.0005)
    assert excess(0.516) == pytest.approx(0.0005, abs=0.00005)
    found = -(np.log(0.516) + np.log(0.484)) / 2
    assert found == pytest.approx(0.69366, abs=5e-6)
    assert np.log(2) == pytest.approx(0.69315, abs=5e-6)
    count = np.arange(1, n)
    weight = np.array([comb(n, int(k)) / 2**n for k in count])
    assert (weight * excess(count / n)).sum() == pytest.approx(1 / (2 * n), rel=0.01)


def test_price_of_a_weight():
    full("synth-logit")
    keep = {"family": "mle", "kind": "gaussian", "split": "test"}
    excess = {}
    for path in ("signal", "noise"):
        best = means(
            "synth-logit", "best_log_loss", "designs", path=path, kind="gaussian"
        )
        excess[path] = means("synth-logit", "log_loss", path=path, **keep) - best
    rule = {p: (p + 1) / 2000 for p in (10, 20, 50, 300)}
    for path, cost in excess.items():
        for p in (10, 20, 50):
            assert cost[p] == pytest.approx(rule[p], rel=0.25), (path, p)
        # From 200 to 300 features, each further weight costs about seven times as much.
        assert (cost[300] - cost[200]) / 100 * 2000 == pytest.approx(7, abs=0.7), path
    table = (1000 * excess["noise"]).round()
    assert (table[200], table[300], table[300] - table[200]) == (189, 522, 333)
    assert 333 / (151 - 101) == pytest.approx(7, abs=0.5)
    best = means(
        "synth-logit", "best_log_loss", "designs", path="signal", kind="gaussian"
    )
    for p, typed in ((10, 0.5491), (20, 0.5422), (50, 0.5376)):
        assert best[p] == pytest.approx(typed, abs=5e-5), p
    # What one more real feature would gain with its true weight, and what the weight costs.
    for start, end, typed in ((10, 20, 0.0007), (20, 50, 0.0002)):
        gain = (best[start] - best[end]) / (end - start)
        cost = (excess["signal"][end] - excess["signal"][start]) / (end - start)
        assert round(gain, 4) == typed, (start, end)
        assert cost == pytest.approx(1 / 2000, rel=0.1), (start, end)
        assert (gain > cost) == (end == 20)
    # Noise features cost about the same as weak real ones.
    ratio = excess["noise"] / excess["signal"].loc[excess["noise"].index]
    assert ratio.loc[10:300].between(0.8, 1.25).all()


def test_logistic_regression_is_best_near_twenty_features():
    full("synth-logit")
    loss = by_seed(
        "synth-logit",
        "log_loss",
        family="mle",
        kind="gaussian",
        split="test",
        path="signal",
    )
    middle = loss.mean(axis=1).loc[:300]
    assert middle.idxmin() == 20
    assert (np.diff(middle.loc[:20]) < 0).all() and (np.diff(middle.loc[20:]) > 0).all()
    assert set(loss.loc[:300].idxmin()) <= {10, 20}


def test_the_error_of_a_linear_regression_peaks_at_n():
    full("synth-linear")
    keep = {"family": "mle", "kind": "gaussian", "split": "test"}
    error = {
        path: by_seed("synth-linear", "mse", path=path, **keep)
        for path in ("signal", "noise")
    }
    middle = {path: values.median(axis=1) for path, values in error.items()}
    assert set(error["signal"].idxmin()) == {50}
    assert set(error["noise"].idxmin()) == {10}
    assert middle["signal"][1] == pytest.approx(1.9, abs=0.05)
    assert middle["signal"][50] == pytest.approx(1.1, abs=0.05)
    for path, values in middle.items():
        assert values.idxmax() == 1000, path
        assert values[1000] == pytest.approx(900, rel=0.15), path
        assert values[4000] == pytest.approx(2.4, abs=0.11), path
    # With real features the error falls twice: up to 50 of them, and from 1,000 to 3,000.
    curve = middle["signal"]
    # In theory, learning p weights multiplies the best possible error by n / (n - p).
    best = means("synth-linear", "best_mse", "designs", path="signal")
    for p, times in ((500, 2), (900, 10)):
        assert 1000 / (1000 - p) == pytest.approx(times)
        for path, values in middle.items():
            floor = best[p] if path == "signal" else best[10]
            assert values[p] / floor == pytest.approx(times, rel=0.1), (path, p)
    for path, values in middle.items():  # "hundreds of times the best possible"
        floor = best[1000] if path == "signal" else best[10]
        assert 300 < values[1000] / floor < 1000, path
    assert (np.diff(curve.loc[:50]) < 0).all()
    assert (np.diff(curve.loc[50:1000]) > 0).all()
    assert (np.diff(curve.loc[1000:3000]) < 0).all()
    assert curve[4000] / curve.min() == pytest.approx(2, abs=0.25)
    for dataset in ("synth-linear", "synth-logit"):
        designs = load(dataset, "designs").groupby(["path", "kind", "p"])
        condition = designs["condition"].median().unstack("p")
        assert set(condition.idxmax(axis=1)) == {1000}, dataset


def test_the_smallest_perfect_weights_shrink_beyond_n():
    """At p = n the weights that match every outcome are huge; each further step shrinks them."""
    sizes = (1000, 1200, 1500, 2000, 3000, 4000)
    lengths = []
    for seed in range(3):
        draw = draws.make_draw(Piece("synth-linear", seed, WIDE))
        x, y = draw.real[0], draw.y[0]
        row = []
        for p in sizes:
            z = Prepare().fit(x[:, :p]).transform(x[:, :p]).astype(float)
            w = np.linalg.lstsq(z, y - y.mean(), rcond=None)[0]
            assert np.allclose(z @ w, y - y.mean(), atol=1e-6), p
            row.append(np.linalg.norm(w))
        lengths.append(row)
    middle = np.median(lengths, axis=0)
    assert (np.diff(middle) < 0).all()
    assert middle[0] > 10 * middle[1]


def test_yes_and_no_rows_separate_near_four_hundred_features():
    full("synth-logit")
    keep = {"family": "mle", "kind": "gaussian", "split": "train"}
    for path in ("signal", "noise"):
        right = by_seed("synth-logit", "accuracy", path=path, **keep)
        apart = (right == 1).mean(axis=1)
        assert apart[300] == 0, path
        assert 0.3 < apart[400] < 0.7, path
        assert apart[500] == 1, path


def test_slope_at_two_hundred_features():
    full("synth-logit")
    keep = {"family": "mle", "kind": "gaussian", "split": "test"}
    for path in ("signal", "noise"):
        slope = means("synth-logit", "beta", path=path, **keep)[200]
        assert slope == pytest.approx(0.38, abs=0.015)
        # A forecast of 90% should have been about 70%.
        assert 9**0.38 == pytest.approx(2.3, abs=0.05)
        assert 1 / (1 + 9**-slope) == pytest.approx(0.70, abs=0.01)
    # What the explorer shows with 300 features, most of them noise.
    keep |= {"path": "noise", "p": 300}
    assert load("synth-logit", **keep)["beta"].mean() == pytest.approx(0.19, abs=0.005)
    last = load("synth-logit", "curves", **keep).iloc[0]
    assert last["forecast"][-1] == pytest.approx(0.97, abs=0.005)
    assert last["outcome"][-1] == pytest.approx(0.69, abs=0.005)


def test_who_pays_for_noise():
    """From 10 to 200 features, without a penalty and with ridge."""
    full("synth-logit")
    keep = {"path": "noise", "split": "test", "kind": "gaussian"}
    loss = {
        family: by_seed("synth-logit", "log_loss", family=family, **keep)
        for family in ("mle", "ridge")
    }
    mean = {family: values.mean(axis=1) for family, values in loss.items()}
    assert (round(mean["mle"][10], 3), round(mean["mle"][200], 3)) == (0.554, 0.738)
    assert round(mean["ridge"][200], 3) == 0.595
    assert (loss["ridge"].loc[200] < np.log(2)).all()
    assert mean["mle"][200] > np.log(2) == pytest.approx(0.693, abs=5e-4)
    rise = {family: values[200] - values[10] for family, values in mean.items()}
    assert rise["ridge"] < rise["mle"] / 4


def test_curved_data_defeat_a_weighted_sum():
    """What the explorer says about the curved data: no weighted sum can match them."""
    full("synth-rbf")
    keep = {"path": "signal", "split": "test"}
    scores = {"mle": 0.65, "ridge": 0.65, "forest": 0.50}
    for family, score in scores.items():
        loss = means("synth-rbf", "log_loss", family=family, **keep)[5]
        assert loss == pytest.approx(score, abs=0.005), family
    best = means("synth-rbf", "best_log_loss", "designs", path="signal")[5]
    assert best == pytest.approx(0.42, abs=0.005)


# ---- 02, images -------------------------------------------------------------------------------

PIXELS = {
    "path": "signal",
    "order": "variance",
    "kind": "gaussian",
    "labels": "real",
    "split": "test",
}
READERS = ["ridge", "forest", "boost", "mlp"]
ALL_READERS = ["mle", *READERS]


def per_family(dataset, value, p, families=READERS, **keep):
    """One row per seed and one column per family, for one size."""
    frame = load(dataset, p=p, **{**PIXELS, **keep})
    return frame.pivot(index="seed", columns="family", values=value)[families]


def test_four_models_end_with_similar_accuracy():
    full("mnist", "fashion")
    one = per_family("mnist", "accuracy", 1).mean()
    assert one.between(0.20, 0.23).all()  # two digits in ten
    for dataset, low, high in (("mnist", -0.01, 0.01), ("fashion", 0.015, 0.035)):
        few, every = (per_family(dataset, "accuracy", p).mean() for p in (300, 784))
        assert (every - few).between(low, high).all(), dataset
        assert every.max() - every.min() < 0.03, dataset
        loss = per_family(dataset, "log_loss", 784).mean()
        assert loss.max() / loss.min() > 1.5, dataset
    ridge, *others = (
        means("mnist", "accuracy", family=family, **PIXELS) for family in READERS
    )
    short = pd.concat(others, axis=1).max(axis=1) - ridge
    assert short.max() == pytest.approx(0.07, abs=0.005)


def test_a_forest_is_underconfident_and_two_models_are_overconfident():
    full("mnist", "fashion")
    for dataset in ("mnist", "fashion"):
        slopes = {
            family: by_seed(dataset, "beta", family=family, **PIXELS)
            for family in READERS
        }
        assert (slopes["forest"].loc[1] < 1).all(), dataset
        assert (slopes["forest"].loc[50:] > 1).all(axis=None), dataset
        assert (slopes["boost"] < 1).all(axis=None), dataset
        assert slopes["mlp"].loc[1].mean() == pytest.approx(1, abs=0.05), dataset
        assert (slopes["mlp"].loc[20:] < 1).all(axis=None), dataset
        gap = {
            family: abs(
                np.subtract(*report.confidence_and_accuracy(dataset, family)[784])
            )
            for family in ALL_READERS
        }
        assert min(gap, key=gap.get) == "ridge", dataset
        last = pd.Series({family: s.loc[784].mean() for family, s in slopes.items()})
        assert np.log(last).abs().idxmin() == "ridge", dataset
        assert last["ridge"] > 1, dataset
        for family in ("boost", "mlp"):  # they name every training picture correctly
            keep = PIXELS | {"family": family, "split": "train", "p": 784}
            assert (load(dataset, **keep)["accuracy"] == 1).all(), (dataset, family)
    said = report.confidence_and_accuracy("mnist", "forest")
    assert said[10] == pytest.approx((0.53, 0.54), abs=0.005)
    assert said[784] == pytest.approx((0.58, 0.90), abs=0.005)
    said = report.confidence_and_accuracy("fashion", "mlp")
    assert said[784] == pytest.approx((0.93, 0.80), abs=0.005)


def test_the_alternative_text_of_the_eight_panels():
    """Where the lines of accuracy and confidence begin, cross and end."""
    full("mnist", "fashion")
    for dataset, high in (("mnist", 0.9), ("fashion", 0.8)):
        said = {
            family: pd.DataFrame(
                report.confidence_and_accuracy(dataset, family), ["sure", "right"]
            ).T
            for family in READERS
        }
        for family, line in said.items():
            assert line["right"][1] == pytest.approx(0.2, abs=0.04), (dataset, family)
            assert line["right"][784] == pytest.approx(high, abs=0.03), (
                dataset,
                family,
            )
        ridge, forest = said["ridge"], said["forest"]
        assert (ridge["sure"] - ridge["right"]).abs().max() < 0.12, dataset
        over = forest["sure"] > forest["right"]
        assert over.loc[:5].all() and not over.loc[20:].any(), dataset
        for family, end in (("boost", 0.93), ("mlp", 0.95)):
            ahead = said[family]["sure"] - said[family]["right"]
            assert (ahead.loc[10:] > 0).all(), (dataset, family)
            assert said[family]["sure"][784] == pytest.approx(end, abs=0.03)
    ends = [
        report.confidence_and_accuracy(dataset, "forest")[784][0]
        for dataset in ("mnist", "fashion")
    ]
    assert ends == pytest.approx([0.58, 0.67], abs=0.005)


def test_digits_the_forest_is_half_sure_of():
    """What the explorer shows for a random forest with all the pixels."""
    full("mnist")
    curve = load("mnist", "curves", family="forest", p=784, **PIXELS).iloc[0]
    group = np.abs(curve["forecast"] - 0.45).argmin()
    assert curve["forecast"][group] == pytest.approx(0.45, abs=0.01)
    assert curve["outcome"][group] == pytest.approx(0.92, abs=0.005)


def test_two_hundred_trees_vote():
    """The vote of the opening, and what the power 3.1 makes of it."""
    full("mnist")
    votes = np.array([116, 48, 36])
    assert votes.sum() == models.Size().trees == 200
    share = votes / votes.sum()
    assert list((100 * share).round()) == [58, 24, 18]
    slopes = load("mnist", "recalibrated").groupby("family")["beta"].mean()
    assert slopes["forest"] == pytest.approx(3.1, abs=0.05)
    assert slopes["mlp"] == pytest.approx(0.49, abs=0.005)
    assert list((share**3.1).round(3)) == [0.185, 0.012, 0.005]
    for power in (3.1, slopes["forest"]):
        raised = share**power / (share**power).sum()
        assert list((100 * raised).round()) == [92, 6, 2], power
    # With all pixels of a digit, similar accuracies and very different confidences.
    ends = [report.confidence_and_accuracy("mnist", family)[784] for family in READERS]
    said, right = (sorted(round(100 * v) for v in row) for row in zip(*ends))
    assert (said[0], said[-1]) == (58, 95)
    assert (right[0], right[-1]) == (88, 90)


def test_four_votes_in_ten_go_elsewhere(downloaded):
    """One tree is right on 57% of the digits. The winner holds 61% of the votes."""
    full("mnist")
    downloaded("mnist")
    single, winner = [], []
    for seed in range(5):
        draw = draws.make_draw(Piece("mnist", seed, (784,), order="variance"))
        (x, x_test), (y, y_test) = draw.real, draw.y
        forest = models._forest("classes", seed, models.Size()).fit(x, y)
        votes = np.stack([tree.predict(x_test) for tree in forest.estimators_])
        single.append((votes == y_test).mean())
        count = np.stack([(votes == k).sum(axis=0) for k in range(10)])
        good = count.argmax(axis=0) == y_test
        winner.append(count.max(axis=0)[good].mean() / len(votes))
    assert np.mean(single) == pytest.approx(0.57, abs=0.005)
    assert np.mean(winner) == pytest.approx(0.61, abs=0.01)


@pytest.mark.filterwarnings("ignore:Stochastic Optimizer")
def test_long_training_raises_confidence_more_than_accuracy(downloaded):
    """From the pass at which every training picture is named correctly to the last pass."""
    downloaded("mnist")
    draw = draws.make_draw(Piece("mnist", 0, (784,), order="variance"))
    (x, x_test), (y, y_test) = draw.real, draw.y
    ready = Prepare().fit(x)
    x, x_test = ready.transform(x), ready.transform(x_test)

    def boosted(rounds):
        return models._booster("classes", 0, models.Size(rounds=rounds))

    def network(passes):
        return MLPClassifier(
            (64,), alpha=1e-3, batch_size=32, max_iter=passes, random_state=0
        )

    for make, early in ((boosted, 40), (network, 20)):
        few, many = (make(length).fit(x, y) for length in (early, 100))
        assert few.score(x, y) == 1, make
        right = [model.score(x_test, y_test) for model in (few, many)]
        said = [model.predict_proba(x_test).max(axis=1).mean() for model in (few, many)]
        assert np.diff(said)[0] > 0.015, make
        assert np.diff(said)[0] > 2 * np.diff(right)[0], make


def test_recalibration_lifts_the_forest_to_the_top():
    full("mnist")
    table = load("mnist", "recalibrated")
    raw, better = (
        table.pivot(index="seed", columns="family", values=value)
        for value in ("log_loss", "recalibrated")
    )
    assert per_family("mnist", "accuracy", 784).mean().idxmax() == "forest"
    assert (raw.idxmax(axis=1) == "forest").all()
    assert (better.idxmin(axis=1) == "forest").all()


def test_a_forest_with_many_noise_features_is_hardly_ever_sure():
    full("mnist")
    said = report.confidence_and_accuracy("mnist", "forest", path="noise")
    assert said[100] == pytest.approx((0.56, 0.84), abs=0.005)
    assert said[2000] == pytest.approx((0.33, 0.76), abs=0.005)


def test_noise_widens_three_of_the_four_gaps():
    """Confidence minus accuracy in points, from 100 pixels alone to 1,900 noise features."""
    full("mnist", "fashion")
    typed = {  # as the alternative text of the figure has them, at 100 and 2,000 features
        ("mnist", "forest"): (-28, -44),
        ("mnist", "boost"): (6, 9),
        ("mnist", "mlp"): (10, 15),
        ("fashion", "forest"): (-11, -24),
        ("fashion", "boost"): (13, 15),
    }
    for dataset, family in product(("mnist", "fashion"), READERS):
        said = report.confidence_and_accuracy(dataset, family, path="noise")
        gap = {p: 100 * (sure - right) for p, (sure, right) in said.items()}
        if (dataset, family) in typed:
            assert (round(gap[100]), round(gap[2000])) == typed[dataset, family]
        widens = abs(gap[2000]) > abs(gap[100])
        assert widens == (family != "ridge"), (dataset, family)
        fall = np.subtract(said[100], said[2000])  # of confidence, and of accuracy
        if family == "forest":
            assert fall[0] > fall[1] > 0, dataset
        elif family != "ridge":
            assert fall[1] > fall[0], (dataset, family)
            right = by_seed(
                dataset,
                "accuracy",
                family=family,
                **{**PIXELS, "path": "noise", "split": "train"},
            )
            assert (right.loc[200:] == 1).all(axis=None), (dataset, family)
        else:
            assert max(map(abs, gap.values())) < 12 and abs(gap[2000]) < 3, dataset
        if family == "mlp":  # most of the jump comes with the first 100 noise features
            assert gap[200] - gap[100] > 0.9 * (gap[2000] - gap[100]), dataset
    said = report.confidence_and_accuracy("fashion", "mlp", path="noise")
    gap = {p: 100 * (sure - right) for p, (sure, right) in said.items()}
    assert (round(gap[100]), round(gap[200])) == (14, 24)


def test_no_model_beats_guessing_on_shuffled_labels():
    full("mnist", "fashion")
    for dataset in ("mnist", "fashion"):
        grid = load(dataset, **{**PIXELS, "labels": "shuffled"})
        assert grid["log_loss"].min() > np.log(10) - 5e-4, dataset  # four digits kept
        assert grid.groupby(["family", "p"])["accuracy"].mean().max() < 0.11, dataset


def test_late_pixels_are_blank(downloaded):
    """On the 10,000 digits that rank the pixels."""
    downloaded("mnist")
    order = draws._pixel_order("mnist")
    rows = draws._pictures("mnist")["x_train"][: draws.RANKING_ROWS["mnist"]]
    lit = (rows.reshape(-1, 784)[:, order[300:]] > 0).mean(axis=0)
    assert (lit < 0.05).mean() > 0.75
    middle = np.abs(np.column_stack(np.divmod(order, 28)) - 13.5).max(axis=1)
    assert middle[:100].mean() < middle[300:].mean() / 1.5


# ---- 03, returns ------------------------------------------------------------------------------


def test_only_the_shuffled_split_leaks():
    full("ff-annual")
    keep = {"family": "forest", "path": "noise"}
    r2 = {
        split: means("ff-annual", "r2", split=split, **keep)
        for split in ("expanding", "rolling", "purged", "shuffled")
    }
    assert r2["shuffled"][200] == pytest.approx(0.80, abs=0.005)
    assert r2["shuffled"][6] == pytest.approx(0.39, abs=0.005)
    assert r2["expanding"][200] == pytest.approx(-0.07, abs=0.005)
    for split in ("expanding", "rolling", "purged"):
        assert r2[split].between(-0.4, 0).all(), split
        assert (r2["shuffled"] > 0).all()
        assert r2[split][200] > r2[split][6], split


def test_noise_pulls_the_forecasts_of_a_clean_split_towards_the_average(returns):
    """Why R² rises towards zero in the figure although nothing has been learned."""
    splits = ("expanding", "rolling", "purged")
    piece = Piece("ff-annual", 0, (6, 200), path="noise", kind="walk", schemes=splits)
    draw = returns.make_draw(piece)
    y = draw.y[0]
    for split in splits:
        spread = []
        for extra in (0, 194):
            x = np.hstack([draw.real[0][:, :6], draw.noise[0][:, :extra]])
            out = np.zeros(len(y))
            for train, test in draw.schemes[split]:
                forest = models._forest("regression", 0, models.Size())
                out[test] = forest.fit(x[train], y[train]).predict(x[test])
            spread.append(out[draw.scored].std())
        assert spread[1] < 0.65 * spread[0], split


def test_gaps_around_a_purged_block():
    """Eleven months on each side, where outcomes overlap, and an embargo of 12 more after it."""
    for train, test in purged_folds(737, 5, 12, embargo=12)[1:4]:
        assert test.min() - train[train < test.min()].max() - 1 == 11
        assert train[train > test.max()].min() - test.max() - 1 == 11 + 12


def test_shuffling_leaves_a_neighbour_of_nearly_every_test_month():
    months, rng = 737, np.random.default_rng(0)
    near = []
    for train, test in folds(np.zeros(months), 5, rng, stratify=False):
        gap = np.abs(test[:, None] - train[None, :]).min(axis=1)
        near += list(gap == 1)
    assert np.mean(near) > 0.95


def test_textbook_predictors_have_no_skill():
    full("ff-direction")
    grid = load("ff-direction", path="signal", p=6)
    assert set(grid["family"]) == set(FAMILIES)
    assert (grid[grid["split"] != "train"]["brier_skill"] < 0).all()


def test_real_factors_explain_an_industry():
    full("ff-explain")
    keep = {"path": "noise", "split": "expanding"}
    for kind in ("gaussian", "orthogonal"):
        for family, before, after in (("mle", 0.36, 0.0), ("ridge", 0.36, 0.26)):
            r2 = means("ff-explain", "r2", family=family, kind=kind, **keep)
            assert r2[6] == pytest.approx(before, abs=0.005), (family, kind)
            assert r2[200] == pytest.approx(after, abs=0.0051), (family, kind)


def test_the_zoo_of_useless_models():
    full("ff-zoo")
    zoo = load("ff-zoo", "zoo")
    market = zoo[zoo["how"] == "market"]["sharpe_hold"].iloc[0]
    assert market == pytest.approx(0.61, abs=0.005)
    useless = zoo[zoo["how"] == "random"].groupby("p")
    assert set(useless.size()) == {1000}
    twenty = useless.get_group(20)
    assert (twenty["sharpe_hold"] > market).sum() == 141
    passed = useless["brier_skill"].apply(lambda skill: (skill > 0).sum())
    assert dict(passed) == {2: 119, 5: 67, 10: 14, 20: 2, 50: 0, 100: 0, 200: 0}
    positive = useless["ic"].apply(lambda ic: (ic > 0).mean())
    assert positive.loc[10:].between(0.45, 0.5).all()
    assert useless["ic"].median().abs().loc[10:].max() < 0.01
    # With 2 and with 200 noise factors, the ICs spread over much the same range.
    spread = useless["ic"].quantile(0.95) - useless["ic"].quantile(0.05)
    assert 0.8 < spread[200] / spread[2] < 1.25
    skill = useless["brier_skill"].median()
    assert (np.diff(skill) < 0).all()
    assert skill[200] == pytest.approx(-0.72, abs=0.005)
    # What the alternative text says about the other two panels.
    sharpe = useless["sharpe_hold"].median()
    assert (sharpe[2], sharpe[200]) == pytest.approx((0.59, 0.45), abs=0.005)
    assert (useless["sharpe_hold"].quantile(0.95) > market).all()
    for level, edge in ((0.05, -0.07), (0.95, 0.07)):
        assert (useless["ic"].quantile(level) - edge).abs().max() < 0.02, level


def test_a_useless_strategy_holds_the_market_three_months_in_four(returns):
    _, gains, _ = returns._rows(Piece("ff-direction", 0, (1,)))
    y, n = (gains > 0).astype(int), len(gains)
    assert n - returns.FIRST == 508
    # The base rate is the share of rises in the months before, 57% on average.
    past = np.concatenate(
        [
            np.full(len(split.test), y[split.train].mean())
            for split in walk_forward(n, returns.FIRST, returns.STEP)
        ]
    )
    assert len(past) == 508 and past.mean() == pytest.approx(0.57, abs=0.005)
    rng, held, earned = np.random.default_rng(0), [], []
    for _ in range(20):
        z = rng.standard_normal((n, 20))
        for split in walk_forward(n, returns.FIRST, returns.STEP):
            ready = Prepare().fit(z[split.train])
            fitted = glm.logistic(ready.transform(z[split.train]), y[split.train])
            held += list(fitted.predict(ready.transform(z[split.test])) > 0.5)
        mine = np.array(held[-508:])
        earned.append(gains[-508:][mine].sum() / gains[-508:].sum())
    assert np.mean(held) == pytest.approx(0.75, abs=0.03)
    assert 0.6 < np.mean(earned) < 0.9  # most of the return of the market


def test_what_a_useless_strategy_can_expect():
    """Three quarters of the return, with the root of three quarters of its deviation."""
    full("ff-zoo")
    zoo = load("ff-zoo", "zoo")
    market = zoo[zoo["how"] == "market"]["sharpe_hold"].iloc[0]
    assert np.sqrt(0.75) == pytest.approx(0.87, abs=0.005)
    expected = market * 0.75 / np.sqrt(0.75)
    assert 0.61 * 0.75 / 0.87 == pytest.approx(0.53, abs=0.005)
    assert expected == pytest.approx(0.53, abs=0.01)
    useless = zoo[(zoo["how"] == "random") & (zoo["p"] == 20)]["sharpe_hold"]
    assert useless.mean() == pytest.approx(expected, abs=0.01)
    past = zoo[zoo["how"] == "honest"]["sharpe_hold"].mean()
    assert past == pytest.approx(expected, abs=0.02)


def test_the_rolling_split_trains_on_nineteen_years(returns):
    window = returns.FIRST - 11
    assert window / 12 == pytest.approx(19, abs=0.1)
    for split in walk_forward(737, returns.FIRST, 24, 12, window=window):
        assert len(split.train) == window


def test_no_model_reaches_the_best_score_for_next_month():
    """What the explorer shows when the returns are simulated."""
    full("ff-forecast")
    keep = {"path": "noise", "kind": "gaussian", "labels": "twin"}
    grid = load("ff-forecast", **keep)
    best = means("ff-forecast", "best_mse", "designs", **keep)
    for split in set(grid["split"]) - {"train"}:
        mine = grid[grid["split"] == split].groupby(["family", "p"])["mse"].mean()
        for (family, p), error in mine.items():
            assert error > best[p], (split, family, p)


def test_factors_chosen_in_hindsight_beat_the_market_on_every_score():
    full("ff-zoo")
    zoo = load("ff-zoo", "zoo").groupby("how")[["brier_skill", "ic", "sharpe_hold"]]
    mean = zoo.mean()
    assert (mean.loc["peeking"] > mean.loc["market"]).all()
    assert mean.loc["honest", "brier_skill"] < 0
    assert abs(mean.loc["honest", "ic"]) < 0.01
    assert mean.loc["honest", "sharpe_hold"] < mean.loc["market", "sharpe_hold"]


# ---- 04, tables -------------------------------------------------------------------------------

THREE = {
    "log loss": selection.CLASSIFICATION["5-fold log loss"],
    "AUC": selection.CLASSIFICATION["5-fold AUC"],
    "accuracy": selection.CLASSIFICATION["5-fold accuracy"],
}


def test_only_the_network_cares_which_metric_chooses():
    full("adult")
    for family in ("mle", "ridge", "bayes", "forest", "boost"):
        loss = selection.regret("adult", family, "interleaved", THREE)
        loss = loss.groupby("rule")["log_loss"].mean()
        assert loss.max() - loss.min() < 0.006, family
    picks = selection.regret("adult", "mlp", "interleaved", THREE)
    kept = picks.groupby("rule")["p"].median()
    assert dict(kept) == {"log loss": 4, "AUC": 200, "accuracy": 150}
    assert mix("interleaved", 200, 4) == (100, 100)
    # Accuracy hardly changes with the size, so its choice differs from seed to seed.
    keep = {"family": "mlp", "path": "interleaved", "kind": "gaussian", "split": "cv5"}
    flat = means("adult", "accuracy", **keep).loc[4:]
    assert flat.between(0.80, 0.82).all()
    wide = picks[picks["rule"] == "accuracy"]["p"]
    assert (wide.min(), wide.max()) == (4, 1300)
    keep = {"family": "mlp", "path": "interleaved", "kind": "gaussian"}
    loss, auc = (
        means("adult", value, split="test", **keep) for value in ("log_loss", "auc")
    )
    assert (round(loss[4], 2), round(auc[4], 2)) == (0.41, 0.81)
    assert (round(loss[200], 2), round(auc[200], 2)) == (0.74, 0.86)
    # After recalibration, the size that AUC keeps wins in every seed, on both sets of rows.
    dev = by_seed("adult", "log_loss_repaired", split="cv5", **keep)
    test = by_seed("adult", "recalibrated", "recalibrated", **keep)
    for rows, typed in ((dev, [0.417, 0.391]), (test, [0.410, 0.381])):
        assert (rows.loc[200] < rows.loc[4]).all(), typed
        assert list(rows.mean(axis=1).loc[[4, 200]].round(3)) == pytest.approx(typed)


def test_the_two_tables():
    """What the data section says about the people and the houses."""
    full("adult", "housing")
    people, houses = (draws._columns(name) for name in ("adult", "housing"))
    assert len(people["y"]) == 48_842
    assert people["y"].mean() == pytest.approx(0.24, abs=0.005)
    assert len(houses["y"]) == 20_640
    assert houses["y"].mean() == pytest.approx(2.07, abs=0.005)  # in $100,000
    for table in (people, houses):
        assert min(650, table["x"].shape[1]) == 650
    assert draws.RANKING_ROWS["adult"] == 6000


def test_the_large_network_is_overconfident():
    full("adult")
    keep = {"family": "mlp", "path": "interleaved", "kind": "gaussian"}
    inside = by_seed("adult", "accuracy", split="train", **keep)
    assert (inside.loc[200] == 1).all()  # every training outcome right
    alpha, beta = (
        means("adult", value, "recalibrated", family="mlp", path="interleaved")[200]
        for value in ("alpha", "beta")
    )
    assert beta == pytest.approx(0.23, abs=0.005)
    assert alpha == pytest.approx(-0.37, abs=0.005)
    # A forecast of 85%, recalibrated by hand, is within a point of the stored numbers.
    assert odds(0.85) == pytest.approx(5.7, abs=0.05)
    by_hand = 5.7**0.23 * np.exp(-0.37)
    assert by_hand == pytest.approx(1.03, abs=0.005)
    assert chance(by_hand) == pytest.approx(0.51, abs=0.005)
    assert chance(odds(0.85) ** beta * np.exp(alpha)) == pytest.approx(0.51, abs=0.01)
    keep = {"family": "mlp", "path": "interleaved", "kind": "gaussian", "split": "test"}
    curve = load("adult", "curves", p=200, **keep).iloc[0]
    group = np.flatnonzero((curve["forecast"] > 0.8) & (curve["forecast"] < 0.9)).item()
    assert curve["outcome"][group] == pytest.approx(0.54, abs=5e-3)


def test_noise_features_improve_a_forest_and_then_make_it_underconfident():
    full("adult")
    keep = {"family": "forest", "path": "noise", "kind": "gaussian", "labels": "real"}
    keep["split"] = "test"
    loss, auc = (by_seed("adult", value, **keep) for value in ("log_loss", "auc"))
    assert (loss.loc[30] < loss.loc[20]).all()
    assert (auc.loc[30] > auc.loc[20]).all()
    assert list(loss.mean(axis=1).loc[[20, 30]]) == pytest.approx(
        [0.40, 0.34], abs=5e-3
    )
    assert list(auc.mean(axis=1).loc[[20, 30]]) == pytest.approx([0.87, 0.89], abs=5e-3)
    # Every noise feature makes it less sure: overconfident at first, underconfident later.
    found = means("adult", "beta", "recalibrated", family="forest", path="noise")
    assert found[20] == pytest.approx(0.55, abs=0.005)  # from the dev rows
    slopes = by_seed("adult", "beta", **keep)
    assert (slopes.loc[20] < 1).all() and (slopes.loc[50:] > 1).all(axis=None)
    assert (
        abs(np.log(slopes.mean(axis=1)[30])) < 0.15
    )  # ten of them nearly calibrate it
    assert (np.diff(slopes.mean(axis=1)) > 0).all()
    # Its forecasts close in on their average, which stays at the share of yes.
    curves = load("adult", "curves", **keep).sort_values("p")
    shares = [c.count / c.count.sum() for c in curves.itertuples()]
    average = [s @ f for s, f in zip(shares, curves["forecast"], strict=True)]
    spread = [
        np.sqrt(s @ (f - mean) ** 2)
        for s, f, mean in zip(shares, curves["forecast"], average, strict=True)
    ]
    assert average == pytest.approx([0.24] * len(average), abs=0.01)
    assert (np.diff(spread) < 0).all()
    assert (np.diff(loss.mean(axis=1).loc[30:]) > 0).all()
    assert auc.mean(axis=1).loc[30] - auc.mean(axis=1).loc[2000] < 0.01
    # Recalibration removes most of the climb past 30 columns.
    raw = loss.mean(axis=1)
    better = means(
        "adult", "recalibrated", "recalibrated", family="forest", path="noise"
    )
    assert better[2000] - better[30] < 0.2 * (raw[2000] - raw[30])
    assert better[30] < better[20] - 0.02  # the first noise features help it too


def test_trees_agree_less_when_noise_features_join(downloaded):
    """The share of people for whom at least 95% of the 200 trees vote the same way."""
    downloaded("adult")
    agreed, known = {0: [], 10: [], 1980: []}, []
    for seed in range(3):
        draw = draws.make_draw(Piece("adult", seed, TABLE_AND_NOISE, path="noise"))
        seen, new = (
            {tuple(row) for row in real[:, :20]} if k == 0 else real[:, :20]
            for k, real in enumerate(draw.real)
        )
        known.append(np.mean([tuple(row) in seen for row in new]))
        for extra, shares in agreed.items():
            x, x_test = (
                np.hstack([real[:, :20], junk[:, :extra]])
                for real, junk in zip(draw.real, draw.noise, strict=True)
            )
            forest = models._forest("binary", seed, models.Size()).fit(x, draw.y[0])
            say = np.array([tree.predict_proba(x_test)[:, 1] for tree in forest])
            yes = (say > 0.5).mean(axis=0)
            shares.append((np.maximum(yes, 1 - yes) >= 0.95).mean())
    # Most people give the same 20 answers as somebody in the training rows.
    assert np.mean(known) == pytest.approx(0.81, abs=0.01)
    agreed = {extra: np.mean(shares) for extra, shares in agreed.items()}
    assert agreed[0] > 1.5 * agreed[10] > agreed[1980]


def test_a_linear_regression_on_house_prices_falls_below_the_average():
    """What the explorer shows from 20 to 800 features, half of them noise."""
    full("housing")
    keep = {"path": "interleaved", "kind": "gaussian", "split": "test"}
    r2 = means("housing", "r2", family="mle", **keep)
    assert (r2[20], r2[800]) == pytest.approx((0.60, -0.08), abs=0.005)


# ---- 05, playbook -----------------------------------------------------------------------------

SETS = ["synth-logit", "synth-linear", "adult", "housing"]
FAMILIES = ["mle", "ridge", "bayes", "forest", "boost", "mlp"]


@pytest.fixture(scope="module")
def bills():
    """The choices that the price list averages."""
    full(*SETS)
    return selection.bills(SETS, FAMILIES)


def test_one_choice_and_its_regret():
    """The table of the worked example, with 20 and with 300 features."""
    full("adult")
    keep = {"family": "mle", "path": "noise", "kind": "gaussian", "labels": "real"}
    table = {
        split: means("adult", "log_loss", split=split, **keep)
        for split in ("train", "cv5", "test")
    }
    table |= {name: means("adult", name, "fits", **keep) for name in ("aic", "bic")}
    typed = {
        "train": (0.33, 0.00),
        "aic": (0.35, 0.30),
        "bic": (0.40, 1.04),
        "cv5": (0.36, 5.64),
        "test": (0.34, 7.15),
    }
    for name, pair in typed.items():
        assert (round(table[name][20], 2), round(table[name][300], 2)) == pair, name
    assert mix("noise", 300, 20) == (20, 280)
    # The charges are d/n and 3.45 d/n, with 21 and 301 parameters.
    assert np.log(1000) / 2 == pytest.approx(3.45, abs=0.005)
    for p in (20, 300):
        for name, rate in (("aic", 1), ("bic", 3.45)):
            charge = table[name][p] - table["train"][p]
            assert charge == pytest.approx(rate * (p + 1) / 1000, rel=0.02), (name, p)
    d, n = 21, 1000
    aicc = means("adult", "aicc", "fits", **keep)[20] - table["train"][20]
    assert aicc == pytest.approx(d / (n - d - 1), rel=0.02)
    assert table["test"][300] - table["test"][20] == pytest.approx(6.81, abs=0.005)
    assert table["test"].idxmin() == 20


def test_a_cell_of_the_price_list_averages_120_choices(bills):
    runs = bills.groupby(["rule", "family"]).size()
    for rule in ("5-fold log loss", "Training log loss"):
        assert set(runs[rule]) == {len(SETS) * 3 * 10} == {120}
    assert len(selection.PLAYBOOK) == 12


def test_five_folds_suit_every_model(bills):
    cost = selection.price_list(bills)
    assert (cost.loc["5-fold log loss"] - cost.min()).max() < 2
    assert cost.loc["5-fold log loss"].max() < 7


def test_the_training_loss_and_aic_are_too_lenient_even_for_ridge(bills):
    cost = selection.price_list(bills)
    for rule in ("Training log loss", "AIC"):
        assert cost.loc[rule, "mle"] > 500, rule
        assert round(cost.loc[rule, "ridge"]) == 108, rule


def test_one_fit_per_size_can_be_enough(bills):
    cost = selection.price_list(bills)
    folds = cost.loc["5-fold log loss"]
    assert cost.loc["AICc", "ridge"] <= folds["ridge"]
    assert cost.loc["PSIS-LOO, flagged sizes skipped", "bayes"] <= folds["bayes"]
    assert cost.loc["Out-of-bag log loss", "forest"] <= folds["forest"]
    # Ridge shrinks its weights, so they count as fewer parameters.
    keep = {"family": "ridge", "labels": "real", "kind": "gaussian"}
    d = means("adult", "d", "fits", path="interleaved", **keep)
    assert (d.loc[20:] < d.loc[20:].index + 1).all()


def test_leave_one_out_fails_when_its_warnings_are_ignored(bills):
    cost = selection.price_list(bills)["bayes"]
    assert cost["PSIS-LOO"] == pytest.approx(60, abs=0.5)
    assert cost["PSIS-LOO, flagged sizes skipped"] == pytest.approx(3, abs=0.5)
    assert selection.FLAGGED == 0.1  # more than a tenth of the rows
    assert cost["WAIC"] == pytest.approx(97, abs=0.5)
    mine = bills[(bills["family"] == "bayes") & (bills["dataset"] == "synth-linear")]
    picks = mine[mine["rule"] == "PSIS-LOO"]["p"]
    assert (picks == 4000).mean() > 0.6
    for path in ("signal", "noise", "interleaved"):
        keep = {"family": "bayes", "path": path, "kind": "gaussian"}
        flagged = means("synth-linear", "khat_bad", "fits", **keep)
        assert flagged[4000] == pytest.approx(0.7, abs=0.05), path
    keep = {"family": "bayes", "path": "interleaved", "kind": "gaussian"}
    loo = means("synth-linear", "loo", "fits", **keep).loc[1200:]
    held = means("synth-linear", "log_score", split="cv5", **keep).loc[1200:]
    assert (np.diff(loo) < 0).all()
    assert (np.diff(held) > 0).all()


def test_aic_breaks_down_when_every_row_can_be_fitted(bills):
    keep = {"family": "mle", "path": "noise", "kind": "gaussian", "labels": "real"}
    loss = {
        split: means("adult", "log_loss", split=split, **keep)
        for split in ("train", "test")
    }
    aic = means("adult", "aic", "fits", **keep)
    assert aic.idxmin() == 300  # the lowest value that the explorer shows
    assert loss["train"][300] < 0.005
    right = by_seed("adult", "accuracy", split="train", **keep)
    assert (right.loc[300] == 1).all()
    assert (aic[300], aic[20]) == pytest.approx((0.30, 0.35), abs=0.005)
    assert (loss["test"][300], loss["test"][20]) == pytest.approx(
        (7.15, 0.34), abs=0.005
    )
    cost = selection.price_list(bills)
    assert cost.loc["AIC", "mle"] > 500


def test_bic_keeps_noise_and_weak_features_out(bills):
    bic = bills[bills["rule"] == "BIC"]
    assert (bic[bic["path"] == "noise"]["noise"] == 0).all()
    others = bic[bic["path"] != "noise"]
    assert others["p"].mean() < others["best_p"].mean() / 2
    house = bic[(bic["dataset"] == "housing") & (bic["path"] == "signal")]
    ridge = house[house["family"] == "ridge"]
    assert (ridge["p"].median(), ridge["best_p"].median()) == (50, 400)


def test_the_network_needs_a_score_that_sees_overconfidence(bills):
    cost = selection.price_list(bills)
    assert cost.loc["5-fold AUC", "mlp"] == pytest.approx(90, abs=0.5)
    assert cost.loc["5-fold accuracy", "mlp"] == pytest.approx(131, abs=0.5)
    for rule in ("5-fold AUC", "5-fold accuracy"):
        assert (
            cost.loc[rule, "mlp"] > 10 * cost.loc[rule, ["mle", "ridge", "bayes"]].max()
        )
        # A random forest suffers too, but less.
        extra = cost.loc[rule] - cost.loc["5-fold log loss"]
        assert extra.nlargest(2).index.tolist() == ["mlp", "forest"], rule


def test_auc_will_do_for_a_network_that_is_then_recalibrated():
    """Price the same choices by the log loss after recalibration."""
    full("synth-logit", "adult")
    rules = {name: selection.CLASSIFICATION[f"5-fold {name}"] for name in THREE}
    rules["recalibrated"] = selection.Rule("scores", "log_loss_repaired", "cv5")
    # Recalibration moves the choice on the incomes from 4 columns to 50 or more.
    mine = selection.regret("adult", "mlp", "interleaved", rules, loss="recalibrated")
    kept = mine.groupby("rule")["p"].median()
    assert (kept["log loss"], kept["recalibrated"]) == (4, 400)
    assert mine[mine["rule"] == "recalibrated"]["p"].min() == 50
    picks = pd.concat(
        selection.regret(dataset, "mlp", path, rules, loss="recalibrated")
        for dataset in ("synth-logit", "adult")
        for path in ("signal", "noise", "interleaved")
    )
    cost = 1000 * picks.groupby("rule")["regret"].mean()
    assert cost["AUC"] == pytest.approx(4, abs=0.5)
    assert cost["recalibrated"] < cost["log loss"] < 7
    assert cost["accuracy"] > 3 * cost["AUC"]


def test_rounding_down_keeps_fewer_features_at_little_cost(bills):
    pair = ["5-fold log loss", "5-fold log loss, rounded down"]
    chosen = bills[bills["rule"].isin(pair)]
    kept = chosen.groupby("rule")["p"].mean()
    assert 1 - kept[pair[1]] / kept[pair[0]] == pytest.approx(0.28, abs=0.005)
    cost = 1000 * chosen.groupby("rule")["regret"].mean()
    assert 0 < cost[pair[1]] - cost[pair[0]] < 1
