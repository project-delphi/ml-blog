"""The numbers that the pages state in words agree with the stored results.

Tables and figures are drawn from the results when a page renders. Sentences are typed by
hand, so every number in a sentence is checked here. A smoke run has other numbers, and the
checks are skipped for it.
"""

from math import comb, isqrt

import numpy as np
import pytest
from fit_scaling import artifacts, comparison, draws, glm, metrics, selection
from fit_scaling.artifacts import load
from fit_scaling.experiments import TABLE_AND_NOISE
from fit_scaling.features import Prepare
from fit_scaling.splits import walk_forward
from fit_scaling.sweeps import Piece
from sklearn.ensemble import RandomForestClassifier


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
    for kind in set(result["kind"]) - {"Calibration", "Penalised fit"}:
        assert set(says[kind, "Training"]) == {"better"}, kind
        assert set(says[kind, "Held-out"]) == {"worse"}, kind
    assert set(says["Penalised fit", "Training"]) == {"worse"}
    fixed = result[(result["metric"] == "Slope β") & (result["rows"] == "Training")]
    assert fixed["verdict"].item() == "no change"


def test_overview_skill_falls_below_zero():
    full("synth-logit")
    keep = {"family": "mle", "path": "noise", "kind": "gaussian", "split": "cv5"}
    for skill in ("log_skill", "brier_skill"):
        assert (by_seed("synth-logit", skill, **keep).loc[200] < 0).all()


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
    assert (loss["mlp"].loc[20:] > np.log(2)).all().all()
    copies = means("synth-logit", "log_loss", family="ridge", kind="knockoff", **keep)
    assert copies[4000] - copies[10] < 0.03
    # A handful of 63 out of 4,000 columns misses all 10 real ones 85% of the time.
    size = isqrt(4000)
    assert size == 63
    assert comb(3990, size) / comb(4000, size) == pytest.approx(0.85, abs=0.005)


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


def test_the_zoo_of_useless_models():
    full("ff-zoo")
    zoo = load("ff-zoo", "zoo")
    market = zoo[zoo["how"] == "market"]["sharpe_hold"].iloc[0]
    assert market == pytest.approx(0.61, abs=0.005)
    useless = zoo[zoo["how"] == "random"].groupby("p")
    assert set(useless.size()) == {1000}
    twenty = useless.get_group(20)
    assert (twenty["sharpe_hold"] > market).mean() == pytest.approx(0.14, abs=0.005)
    assert (twenty["brier_skill"] < 0).sum() == 998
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
    keep = {"family": "mlp", "path": "interleaved", "kind": "gaussian", "split": "test"}
    fresh = load("adult", **keep).set_index(["seed", "p"])
    seen = {
        rule: fresh.loc[list(zip(chosen["seed"], chosen["p"], strict=True))].mean(
            numeric_only=True
        )
        for rule, chosen in picks.groupby("rule")
    }
    small, large = seen["log loss"], seen["AUC"]
    assert (round(small["log_loss"], 2), round(small["auc"], 2)) == (0.41, 0.81)
    assert (round(large["log_loss"], 2), round(large["auc"], 2)) == (0.73, 0.85)
    # After the repair, the size that AUC chose wins.
    assert small["log_loss_repaired"] == pytest.approx(0.411, abs=5e-4)
    assert large["log_loss_repaired"] == pytest.approx(0.385, abs=5e-4)


def test_a_large_network_exaggerates():
    full("adult")
    keep = {"family": "mlp", "path": "interleaved", "kind": "gaussian", "split": "test"}
    assert means("adult", "beta", **keep)[200] == pytest.approx(0.24, abs=0.006)
    curve = load("adult", "curves", p=200, **keep).iloc[0]
    group = np.flatnonzero((curve["forecast"] > 0.8) & (curve["forecast"] < 0.9)).item()
    assert curve["outcome"][group] == pytest.approx(0.54, abs=5e-3)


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


def test_one_fit_per_size_can_be_enough(bills):
    cost = selection.price_list(bills)
    folds = cost.loc["5-fold log loss"]
    assert cost.loc["AICc", "ridge"] <= folds["ridge"]
    assert cost.loc["PSIS-LOO", "bayes"] <= folds["bayes"]
    assert cost.loc["Out-of-bag log loss", "forest"] <= folds["forest"]
    # The rules that the page recommends are cheap for every model.
    assert folds.drop("mlp").max() < 10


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
    house = bic[(bic["dataset"] == "housing") & (bic["path"] == "signal")]
    ridge = house[house["family"] == "ridge"]
    assert (ridge["p"].median(), ridge["best_p"].median()) == (50, 400)


def test_the_network_needs_a_score_that_sees_boldness(bills):
    cost = selection.price_list(bills)
    for rule in ("5-fold AUC", "5-fold accuracy"):
        assert (
            cost.loc[rule, "mlp"] > 10 * cost.loc[rule, ["mle", "ridge", "bayes"]].max()
        )


def test_rounding_down_keeps_fewer_features_at_the_same_price(bills):
    pair = ["5-fold log loss", "5-fold log loss, rounded down"]
    means = bills[bills["rule"].isin(pair)].groupby("rule")[["p", "regret"]].mean()
    best, down = means.loc[pair[0]], means.loc[pair[1]]
    assert 1 - down["p"] / best["p"] == pytest.approx(0.29, abs=0.005)
    assert abs(down["regret"] - best["regret"]) < 0.001


def test_leave_one_out_follows_the_folds():
    full("adult")
    keep = {"family": "bayes", "path": "interleaved", "labels": "real"}
    loo = means("adult", "loo", "fits", **keep)
    folds = means("adult", "log_loss", split="cv5", **keep)
    assert (loo - folds).abs().max() < 0.01
