"""The numbers that the pages state in words agree with the stored results.

Tables and figures are drawn from the results when a page renders. Sentences are typed by
hand, so every number in a sentence is checked here. A smoke run has other numbers, and the
checks are skipped for it.
"""

from math import comb, isqrt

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
from fit_scaling.experiments import TABLE_AND_NOISE, TABLE_MIXED
from fit_scaling.features import Prepare, mix
from fit_scaling.splits import walk_forward
from fit_scaling.sweeps import Piece, seed_for
from scipy.optimize import minimize
from scipy.special import log_softmax
from sklearn.ensemble import RandomForestClassifier
from sklearn.exceptions import ConvergenceWarning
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
def test_overview_training_rows_applaud_and_held_out_rows_object(dataset, metrics):
    full(dataset)
    result = comparison.compare(
        dataset, metrics, 10, 200, path="noise", kind="gaussian"
    )
    says = result.set_index(["kind", "rows"])["verdict"]
    for kind in set(result["kind"]) - {"Calibration", "Information criteria"}:
        assert set(says[kind, "Training"]) == {"better"}, kind
        assert set(says[kind, "Held-out"]) == {"worse"}, kind
    assert set(says["Information criteria", "Training"]) == {"worse"}
    fixed = result[(result["metric"] == "Slope β") & (result["rows"] == "Training")]
    assert fixed["verdict"].item() == "no change"


def test_overview_skill_falls_below_zero():
    full("synth-logit")
    keep = {"family": "mle", "path": "noise", "kind": "gaussian", "split": "cv5"}
    for skill in ("log_skill", "brier_skill"):
        assert (by_seed("synth-logit", skill, **keep).loc[200] < 0).all()


def test_overview_aic_applauds_too_many_random_columns():
    full("synth-logit")
    keep = {"family": "mle", "path": "noise", "kind": "gaussian"}
    aic = by_seed("synth-logit", "aic", "fits", **keep)
    assert (aic.loc[500] < aic.loc[10]).all()
    assert (aic.loc[200] > aic.loc[10]).all()
    # In the explorer, the 5-fold curve climbs to a peak and comes down again.
    folds = means("synth-logit", "log_loss", split="cv5", **keep)
    assert 200 < folds.idxmax() < 1000
    assert (np.diff(folds.loc[10 : folds.idxmax()]) > 0).all()
    assert folds.iloc[-1] < folds.max() / 2


# ---- 01, truth known --------------------------------------------------------------------------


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
        assert 3 < cost[300] / rule[300] < 4, path
    best = means(
        "synth-logit", "best_log_loss", "designs", path="signal", kind="gaussian"
    )
    assert best[10] == pytest.approx(0.549, abs=5e-4)
    gain = best[10] - best[200]
    assert gain == pytest.approx(0.014, abs=5e-4)
    assert (excess["signal"][200] - excess["signal"][10]) / gain > 10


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
    assert loss.mean(axis=1).loc[:300].idxmin() == 20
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
    assert error["noise"].max().max() == pytest.approx(1.6e6, rel=0.03)
    designs = load("synth-linear", "designs", path="signal", kind="gaussian")
    condition = designs.groupby("p")["condition"].median()
    assert condition[10] == pytest.approx(3, abs=0.5)
    assert condition[400] == pytest.approx(8, abs=0.5)
    assert condition[900] == pytest.approx(58, abs=0.5)
    assert condition[1000] == pytest.approx(2900, abs=50)
    assert condition[4000] == pytest.approx(4, abs=0.5)


def test_slope_and_ranking_at_two_hundred_features():
    full("synth-logit")
    keep = {"family": "mle", "kind": "gaussian", "split": "test"}
    for path in ("signal", "noise"):
        slope = means("synth-logit", "beta", path=path, **keep)[200]
        assert slope == pytest.approx(0.38, abs=0.015)
        # A forecast of 90% should have been about 70%.
        assert 1 / (1 + 9**-slope) == pytest.approx(0.70, abs=0.01)
    auc = means("synth-logit", "auc", path="noise", **keep)
    assert (round(auc[10], 2), round(auc[200], 2)) == (0.79, 0.72)
    known = load("synth-logit", "theory", p=200).set_index("path")["scale"]
    assert known.between(1.25, 1.4).all()


def test_who_pays_for_noise():
    full("synth-logit")
    keep = {"path": "noise", "split": "test"}
    loss = {
        family: by_seed(
            "synth-logit", "log_loss", family=family, kind="gaussian", **keep
        )
        for family in ("ridge", "bayes", "forest", "boost", "mlp")
    }
    others = [name for name in loss if name != "boost"]
    for name in others:
        assert (loss["boost"].loc[4000] < loss[name].loc[4000]).all(), name
    for name in ("ridge", "bayes", "forest"):
        assert (loss["boost"].loc[10] > loss[name].loc[10]).all(), name
        assert (loss[name].loc[4000] < np.log(2)).all()
    assert (loss["mlp"].loc[200] > 1.7 * np.log(2)).all()
    copies = means("synth-logit", "log_loss", family="ridge", kind="knockoff", **keep)
    assert copies[4000] - copies[10] < 0.03
    # A handful of 63 out of 4,000 columns misses all 10 real ones 85% of the time.
    size = isqrt(4000)
    assert size == 63
    assert comb(3990, size) / comb(4000, size) == pytest.approx(0.85, abs=0.005)


def test_early_trees_start_with_a_real_column():
    """Boosted trees on 10 real columns among 4,000: the first split of the first 20 trees."""
    found = []
    for seed in range(3):
        piece = Piece("synth-logit", seed, (10, 4000), path="noise")
        draw = draws.make_draw(piece)
        x = np.hstack([draw.real[0][:, :10], draw.noise[0][:, :3990]])
        booster = models._booster("binary", seed, models.Size())
        booster.fit(Prepare().fit(x).transform(x), draw.y[0])
        splits = booster.booster_.trees_to_dataframe()
        first = splits[(splits["node_depth"] == 1) & (splits["tree_index"] < 20)]
        column = first["split_feature"].str.removeprefix("Column_").astype(int)
        found += list(column < 10)
    assert np.mean(found) > 0.9


def test_curved_data_defeat_a_weighted_sum():
    full("synth-rbf")
    keep = {"path": "signal", "split": "test"}
    assert means("synth-rbf", "log_loss", family="ridge", **keep)[5] == pytest.approx(
        0.65, abs=0.005
    )
    assert means("synth-rbf", "log_loss", family="forest", **keep)[5] == pytest.approx(
        0.50, abs=0.005
    )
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


def test_four_models_end_almost_equally_accurate():
    full("mnist", "fashion")
    for dataset, low, high in (("mnist", -0.01, 0.01), ("fashion", 0.015, 0.035)):
        few, every = (per_family(dataset, "accuracy", p).mean() for p in (300, 784))
        assert (every - few).between(low, high).all(), dataset
        assert every.max() - every.min() < 0.03, dataset
    ridge, *others = (
        means("mnist", "accuracy", family=family, **PIXELS) for family in READERS
    )
    short = pd.concat(others, axis=1).max(axis=1) - ridge
    assert short.max() == pytest.approx(0.07, abs=0.005)


def test_a_forest_is_timid_and_two_models_are_bold():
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
            family: abs(np.subtract(*report.sure_and_right(dataset, family)[784]))
            for family in ALL_READERS
        }
        assert min(gap, key=gap.get) == "ridge", dataset
        last = pd.Series({family: s.loc[784].mean() for family, s in slopes.items()})
        assert np.log(last).abs().idxmin() == "ridge", dataset
        assert last["ridge"] > 1, dataset
    said = report.sure_and_right("mnist", "forest")
    assert said[1] == pytest.approx((0.35, 0.21), abs=0.005)
    assert said[784] == pytest.approx((0.58, 0.90), abs=0.005)
    said = report.sure_and_right("fashion", "mlp")
    assert said[784] == pytest.approx((0.93, 0.80), abs=0.005)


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


def test_long_training_buys_confidence_more_than_accuracy(downloaded):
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
        sure = [model.predict_proba(x_test).max(axis=1).mean() for model in (few, many)]
        assert np.diff(sure)[0] > 0.015, make
        assert np.diff(sure)[0] > 2 * np.diff(right)[0], make


def test_late_pixels_cost_the_network_a_third_in_log_loss(downloaded):
    """Because each is divided by its own spread. With one spread for all, they cost nothing."""
    full("mnist")
    few, every = (per_family("mnist", "log_loss", p)["mlp"] for p in (300, 784))
    assert (every > few).all()
    assert every.mean() / few.mean() == pytest.approx(4 / 3, abs=0.03)

    downloaded("mnist")
    losses = {300: [], 784: []}
    for seed in range(5):
        draw = draws.make_draw(Piece("mnist", seed, (784,), order="variance"))
        (x, x_test), (y, y_test) = draw.real, draw.y
        for p, found in losses.items():
            mean = x[:, :p].mean(axis=0)
            spread = np.sqrt(((x[:, :p] - mean) ** 2).mean())
            network = models.fit(
                "mlp", "classes", (x[:, :p] - mean) / spread, y, seed, classes=10
            )
            chances = network.predict((x_test[:, :p] - mean) / spread)
            found.append(metrics.log_loss(chances, y_test))
    assert np.mean(losses[784]) < np.mean(losses[300]) + 0.01


def test_the_repair_lifts_the_forest_to_the_top():
    full("mnist")
    raw, repaired, accuracy = (
        per_family("mnist", value, 784, ALL_READERS)
        for value in ("log_loss", "log_loss_repaired", "accuracy")
    )
    assert accuracy.mean().idxmax() == "forest"
    assert list(raw.mean().sort_values().index[-2:]) == ["forest", "mle"]
    assert (repaired.idxmin(axis=1) == "forest").all()


def test_the_repair_hardly_flatters(downloaded):
    """Fit the repair on half of the test pictures and score it on the other half."""
    downloaded("mnist")
    draw = draws.make_draw(Piece("mnist", 0, (784,), order="variance"))
    (x, x_test), (y, y_test) = draw.real, draw.y
    ready = Prepare().fit(x)
    halves = np.random.default_rng(0).permutation(len(y_test)).reshape(2, -1)
    for family in ("forest", "mlp"):
        seed = seed_for("mnist", 0, 784, family, "all")
        model = models.fit(family, "classes", ready.transform(x), y, seed, classes=10)
        logs = np.log(metrics.clip_rows(model.predict(ready.transform(x_test))))

        def loss(w, rows, logs=logs):
            chances = log_softmax(w[:10] + np.exp(w[10]) * logs[rows], axis=1)
            return -chances[np.arange(len(rows)), y_test[rows]].mean()

        def fitted(rows):
            return minimize(loss, np.zeros(11), args=(rows,), method="L-BFGS-B").x

        same = metrics.recalibrate(np.exp(logs), y_test)[2]
        fresh = [loss(fitted(a), b) for a, b in (halves, halves[::-1])]
        assert 0 < np.mean(fresh) - same < 0.01, family


def test_orders_of_entry():
    full("mnist", "fashion")
    accuracy = {
        (dataset, order): means(
            dataset, "accuracy", family="forest", **{**PIXELS, "order": order}
        )
        for dataset in ("mnist", "fashion")
        for order in ("variance", "random", "pca")
    }
    lead = accuracy["mnist", "variance"] - accuracy["mnist", "random"]
    assert lead.loc[100:650].between(0, 0.02).all()
    lead = accuracy["fashion", "random"] - accuracy["fashion", "variance"]
    assert (lead.loc[2:400] > 0).all()
    for dataset in ("mnist", "fashion"):
        parts = accuracy[dataset, "pca"]
        assert parts[30] > accuracy[dataset, "variance"][150], dataset
        assert parts[400] < parts[30] - 0.01, dataset


def test_neighbouring_pixels_are_redundant(downloaded):
    """The most variable pixels of MNIST, but never two that touch."""
    full("mnist")
    downloaded("mnist")
    chosen = []  # places in the order by variance
    order = draws._pixel_order("mnist")
    for place, pixel in enumerate(order):
        spot = np.array(divmod(pixel, 28))
        if all(np.abs(spot - divmod(order[c], 28)).max() > 1 for c in chosen):
            chosen.append(place)
        if len(chosen) == 50:
            break
    right = []
    for seed in range(5):
        draw = draws.make_draw(Piece("mnist", seed, (784,), order="variance"))
        (x, x_test), (y, y_test) = draw.real, draw.y
        forest = models._forest("classes", seed, models.Size()).fit(x[:, chosen], y)
        right.append((forest.predict(x_test[:, chosen]) == y_test).mean())
    by_variance = means("mnist", "accuracy", family="forest", **PIXELS)
    assert np.mean(right) == pytest.approx(by_variance[150], abs=0.01)
    assert np.mean(right) > by_variance[50] + 0.05


def test_random_numbers_cost_every_model_accuracy():
    full("mnist", "fashion")
    for dataset in ("mnist", "fashion"):
        accuracy = {
            (kind, p): per_family(
                dataset, "accuracy", p, ALL_READERS, path="noise", kind=kind
            )
            for kind in ("gaussian", "uniform")
            for p in (100, 2000)
        }
        loss = accuracy["gaussian", 100] - accuracy["gaussian", 2000]
        assert (loss > 0).all(axis=None), dataset
        assert (loss.idxmax(axis=1) == "mlp").all(), dataset
        kinds = accuracy["uniform", 2000].mean() - accuracy["gaussian", 2000].mean()
        assert kinds.abs().max() < 0.01, dataset
        slope = {
            p: per_family(dataset, "beta", p, path="noise")["forest"]
            for p in (100, 2000)
        }
        assert (slope[2000] > slope[100]).all(), dataset
    said = report.sure_and_right("mnist", "forest", path="noise")
    assert said[2000] == pytest.approx((0.33, 0.76), abs=0.005)


def test_random_numbers_win_the_small_groups(downloaded):
    """Offer a tree every column at every split: 100 pixels and 1,900 random numbers."""
    for name in ("mnist", "fashion"):
        downloaded(name)
        draw = draws.make_draw(Piece(name, 0, (100, 2000), "noise", order="variance"))
        x = np.hstack([draw.real[0][:, :100], draw.noise[0][:, :1900]])
        forest = RandomForestClassifier(10, max_features=None, random_state=0)
        trees = [tree.tree_ for tree in forest.fit(x, draw.y[0]).estimators_]
        column = np.concatenate([tree.feature for tree in trees])
        pictures = np.concatenate([tree.n_node_samples for tree in trees])
        useless = column >= 100
        assert useless[(column >= 0) & (pictures < 20)].mean() > 0.9, name
        assert useless[(column >= 0) & (pictures >= 100)].mean() < 0.15, name


def test_no_model_beats_guessing_on_shuffled_labels():
    full("mnist", "fashion")
    for dataset in ("mnist", "fashion"):
        grid = load(dataset, **{**PIXELS, "labels": "shuffled"})
        assert grid["log_loss"].min() > np.log(10) - 5e-4, dataset  # four digits kept
        assert grid.groupby(["family", "p"])["accuracy"].mean().max() < 0.11, dataset


def test_late_pixels_are_blank_and_neighbours_alike(downloaded):
    """On the 10,000 pictures that rank the pixels."""
    for name, alike in (("mnist", 0.76), ("fashion", 0.87)):
        downloaded(name)
        order = draws._pixel_order(name)
        rows = draws._pictures(name)["x_train"][: draws.RANKING_ROWS[name]]
        x = rows.astype(float).reshape(-1, 784)
        z = Prepare().fit(x).transform(x)
        grid = np.arange(784).reshape(28, 28)
        pairs = np.vstack(
            [
                np.column_stack([grid[:, :-1].ravel(), grid[:, 1:].ravel()]),
                np.column_stack([grid[:-1].ravel(), grid[1:].ravel()]),
            ]
        )
        pairs = pairs[np.isin(pairs, order[:300]).all(axis=1)]
        r = (z[:, pairs[:, 0]] * z[:, pairs[:, 1]]).mean(axis=0)
        assert r.mean() == pytest.approx(alike, abs=0.01), name
        if name == "mnist":
            lit = (x[:, order[300:]] > 0).mean(axis=0)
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
    for split in ("expanding", "rolling", "purged"):
        assert r2[split].between(-0.4, 0).all(), split
        assert r2[split][200] > r2[split][6], split


def test_textbook_predictors_have_no_skill():
    full("ff-direction")
    grid = load("ff-direction", path="signal", p=6)
    skill = grid.groupby(["family", "split"])["brier_skill"].mean().unstack()
    assert len(skill) == 6
    assert (skill.drop(columns="train") < 0).all().all()


def test_the_positive_control_has_something_to_explain():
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
    assert (twenty["sharpe_hold"] > market).mean() == pytest.approx(0.14, abs=0.005)
    passed = useless["brier_skill"].apply(lambda skill: (skill > 0).sum())
    assert dict(passed) == {2: 119, 5: 67, 10: 14, 20: 2, 50: 0, 100: 0, 200: 0}
    positive = useless["ic"].apply(lambda ic: (ic > 0).mean())
    assert positive.loc[10:].between(0.45, 0.5).all()
    assert useless["ic"].median().abs().loc[10:].max() < 0.01
    skill = useless["brier_skill"].median()
    assert (np.diff(skill) < 0).all()
    assert skill[200] == pytest.approx(-0.72, abs=0.005)


def test_a_useless_strategy_owns_the_market_three_months_in_four(returns):
    _, gains, _ = returns._rows(Piece("ff-direction", 0, (1,)))
    y, n = (gains > 0).astype(int), len(gains)
    assert n - returns.FIRST == 508
    market = returns._months()["factors"][:, 0]
    assert (market > 0).mean() == pytest.approx(0.60, abs=0.005)
    rng, held = np.random.default_rng(0), []
    for _ in range(20):
        z = rng.standard_normal((n, 20))
        for split in walk_forward(n, returns.FIRST, returns.STEP):
            ready = Prepare().fit(z[split.train])
            fitted = glm.logistic(ready.transform(z[split.train]), y[split.train])
            held += list(fitted.predict(ready.transform(z[split.test])) > 0.5)
    assert np.mean(held) == pytest.approx(0.75, abs=0.03)


def test_hindsight_fools_every_score():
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
    keep = {"family": "mlp", "path": "interleaved", "kind": "gaussian", "split": "test"}
    fresh = {
        value: by_seed("adult", value, **keep)
        for value in ("log_loss", "auc", "log_loss_repaired")
    }
    mean = {value: table.mean(axis=1) for value, table in fresh.items()}
    assert (round(mean["log_loss"][4], 2), round(mean["auc"][4], 2)) == (0.41, 0.81)
    assert (round(mean["log_loss"][200], 2), round(mean["auc"][200], 2)) == (0.74, 0.86)
    # After the repair, the size that AUC keeps wins, in every seed.
    repaired = mean["log_loss_repaired"]
    assert (round(repaired[4], 3), round(repaired[200], 3)) == (0.409, 0.379)
    assert (
        fresh["log_loss_repaired"].loc[200] < fresh["log_loss_repaired"].loc[4]
    ).all()
    ridge = selection.regret("adult", "ridge", "interleaved", THREE)
    ridge = ridge[ridge["rule"] == "log loss"]["log_loss"].mean()
    assert ridge == pytest.approx(0.35, abs=0.005)


def test_a_large_network_exaggerates():
    full("adult")
    keep = {"family": "mlp", "path": "interleaved", "kind": "gaussian", "split": "test"}
    assert means("adult", "beta", **keep)[200] == pytest.approx(0.24, abs=0.006)
    curve = load("adult", "curves", p=200, **keep).iloc[0]
    group = np.flatnonzero((curve["forecast"] > 0.8) & (curve["forecast"] < 0.9)).item()
    assert curve["outcome"][group] == pytest.approx(0.54, abs=5e-3)


def test_a_short_training_needs_no_repair(downloaded):
    """The network of the page, with 10 passes over the rows instead of 100."""
    downloaded("adult")
    loss = []
    for seed in range(10):
        draw = draws.make_draw(Piece("adult", seed, TABLE_MIXED, path="interleaved"))
        (y, y_test), k = draw.y, mix("interleaved", 20, draw.base)
        x, x_test = (
            np.hstack([real[:, : k[0]], junk[:, : k[1]]])
            for real, junk in zip(draw.real, draw.noise, strict=True)
        )
        ready = Prepare().fit(x)
        network = MLPClassifier(
            (64,), alpha=1e-3, batch_size=32, max_iter=10, random_state=seed
        )
        with pytest.warns(ConvergenceWarning):
            network.fit(ready.transform(x), y)
        f = network.predict_proba(ready.transform(x_test))[:, 1]
        loss.append(metrics.log_loss(f, y_test))
    assert np.mean(loss) == pytest.approx(0.36, abs=0.005)


def test_random_columns_improve_a_forest_and_then_make_it_timid():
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
    alone = means("adult", "log_loss", **{**keep, "path": "signal"})
    assert alone[10] == pytest.approx(0.348, abs=5e-4)
    assert means("adult", "beta", **keep)[2000] == pytest.approx(2.8, abs=0.05)
    assert (np.diff(loss.mean(axis=1).loc[30:]) > 0).all()
    assert auc.mean(axis=1).loc[30] - auc.mean(axis=1).loc[2000] < 0.01


def test_larger_leaves_beat_random_columns(downloaded):
    """The forest of the page, with 10 rows or more in every leaf, on the same draws."""
    downloaded("adult")
    loss = {0: [], 10: []}
    for seed in range(10):
        # The size of the noise matrix decides its values, so ask for the sweep's own sizes.
        draw = draws.make_draw(Piece("adult", seed, TABLE_AND_NOISE, path="noise"))
        (y, y_test), base = draw.y, draw.base
        for extra in loss:
            x, x_test = (
                np.hstack([real[:, :base], junk[:, :extra]])
                for real, junk in zip(draw.real, draw.noise, strict=True)
            )
            forest = RandomForestClassifier(200, min_samples_leaf=10, random_state=seed)
            votes = 200 * forest.fit(x, y).predict_proba(x_test)[:, 1]
            f = (votes + y.mean()) / 201  # softened as in `models`
            loss[extra].append(metrics.log_loss(f, y_test))
    assert np.mean(loss[0]) == pytest.approx(0.340, abs=5e-4)
    assert np.mean(loss[10]) == pytest.approx(0.347, abs=5e-4)
    assert (np.array(loss[10]) > np.array(loss[0])).all()


def test_random_columns_spread_a_forecast_over_more_people(downloaded):
    """Forecasts of a forest are weighted averages of training outcomes.

    With weights w that sum to 1, the average runs over the equivalent of 1 / sum(w**2) rows.
    """
    downloaded("adult")
    rows = {0: [], 10: []}
    for seed in range(3):
        draw = draws.make_draw(Piece("adult", seed, TABLE_AND_NOISE, path="noise"))
        for extra in rows:
            x, x_test = (
                np.hstack([real[:, : draw.base], junk[:, :extra]])[:1000]
                for real, junk in zip(draw.real, draw.noise, strict=True)
            )
            forest = RandomForestClassifier(200, random_state=seed).fit(x, draw.y[0])
            weights = np.zeros((1000, 1000))
            pairs = zip(forest.estimators_, forest.estimators_samples_, strict=True)
            for tree, sample in pairs:
                mine, new = tree.apply(x.astype("f4")), tree.apply(x_test.astype("f4"))
                count = np.bincount(sample, minlength=1000)
                leaf = np.bincount(mine, count)
                weights += (new[:, None] == mine) * count / leaf[new][:, None]
            share = weights / weights.sum(axis=1, keepdims=True)
            assert np.allclose(share @ draw.y[0], forest.predict_proba(x_test)[:, 1])
            rows[extra].append(np.median(1 / (share**2).sum(axis=1)))
    assert np.mean(rows[0]) == pytest.approx(21, abs=1)
    assert np.mean(rows[10]) == pytest.approx(112, abs=2)


def test_a_squared_correlation_can_look_good_for_a_useless_forecast():
    full("housing")
    keep = {"path": "interleaved", "kind": "gaussian", "split": "test"}
    grid = load("housing", **keep)
    average = grid["rmse"] ** 2 / (1 - grid["r2"])
    grid["squared"] = 1 - grid["rmse_repaired"] ** 2 / average
    # This is the squared correlation if `average` is the variance of the test outcomes.
    spread = load("housing", "designs", labels="shuffled")["best_mse"].iloc[0]
    assert (average / spread - 1).abs().max() < 0.002
    mean = grid.groupby(["family", "p"])[["r2", "squared"]].mean()
    line = mean.loc["mle", 800]
    assert line["r2"] == pytest.approx(-0.08, abs=5e-3)
    assert line["squared"] == pytest.approx(0.36, abs=5e-3)
    assert (by_seed("housing", "r2", family="mle", **keep).loc[800] < 0).sum() == 7
    for family in ("ridge", "bayes", "boost"):
        assert mean.loc[family, 800]["squared"] - mean.loc[family, 800]["r2"] < 0.005
        r2 = by_seed("housing", "r2", family=family, **keep)
        assert (r2.loc[800] > r2.loc[20]).all(), family


# ---- 05, playbook -----------------------------------------------------------------------------

SETS = ["synth-logit", "synth-linear", "adult", "housing"]
FAMILIES = ["mle", "ridge", "bayes", "forest", "boost", "mlp"]


@pytest.fixture(scope="module")
def bills():
    """The choices that the price list averages."""
    full(*SETS)
    return selection.bills(SETS, FAMILIES)


def test_five_folds_suit_every_model(bills):
    cost = selection.price_list(bills)
    assert (cost.loc["5-fold log loss"] - cost.min()).max() < 2
    picks = bills[bills["rule"] == "5-fold log loss"]
    assert (picks["regret"] == 0).mean() == pytest.approx(2 / 3, abs=0.03)


def test_one_fit_per_size_can_be_enough(bills):
    cost = selection.price_list(bills)
    folds = cost.loc["5-fold log loss"]
    assert cost.loc["AICc", "ridge"] <= folds["ridge"]
    assert cost.loc["PSIS-LOO, warnings heeded", "bayes"] <= folds["bayes"]
    assert cost.loc["Out-of-bag log loss", "forest"] <= folds["forest"]


def test_leave_one_out_fails_when_its_warnings_are_ignored(bills):
    cost = selection.price_list(bills)["bayes"]
    assert cost["PSIS-LOO"] == pytest.approx(60, abs=0.5)
    assert cost["PSIS-LOO, warnings heeded"] == pytest.approx(3, abs=0.5)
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
    assert loss["train"][300] < 0.005
    assert (aic[300], aic[20]) == pytest.approx((0.30, 0.35), abs=0.005)
    assert (loss["test"][300], loss["test"][20]) == pytest.approx(
        (7.15, 0.34), abs=0.005
    )
    cost = selection.price_list(bills)
    assert cost.loc["AIC", "mle"] > 500


def test_bic_keeps_useless_and_weak_columns_out(bills):
    assert np.log(1000) / 2 == pytest.approx(3.5, abs=0.05)
    bic = bills[bills["rule"] == "BIC"]
    assert (bic[bic["path"] == "noise"]["noise"] == 0).all()
    others = bic[bic["path"] != "noise"]
    assert others["p"].mean() < others["best_p"].mean() / 2
    house = bic[(bic["dataset"] == "housing") & (bic["path"] == "signal")]
    ridge = house[house["family"] == "ridge"]
    assert (ridge["p"].median(), ridge["best_p"].median()) == (50, 400)


def test_the_network_needs_a_score_that_sees_boldness(bills):
    cost = selection.price_list(bills)
    for rule in ("5-fold AUC", "5-fold accuracy"):
        assert (
            cost.loc[rule, "mlp"] > 10 * cost.loc[rule, ["mle", "ridge", "bayes"]].max()
        )


def test_rounding_down_pays_where_the_extra_columns_are_random(bills):
    pair = ["5-fold log loss", "5-fold log loss, rounded down"]
    chosen = bills[bills["rule"].isin(pair)]
    kept = chosen.groupby("rule")["p"].mean()
    assert 1 - kept[pair[1]] / kept[pair[0]] == pytest.approx(0.28, abs=0.005)
    cost = 1000 * chosen.groupby(["path", "rule"])["regret"].mean().unstack()
    change = (cost[pair[1]] - cost[pair[0]]).round()
    assert dict(change) == {"interleaved": 0, "noise": -1, "signal": 2}


def test_leave_one_out_follows_the_folds():
    full("adult")
    keep = {"family": "bayes", "path": "interleaved", "labels": "real"}
    loo = means("adult", "loo", "fits", **keep)
    folds = means("adult", "log_loss", split="cv5", **keep)
    assert (loo - folds).abs().max() < 0.01
