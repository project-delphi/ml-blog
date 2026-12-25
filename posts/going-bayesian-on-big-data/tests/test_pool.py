"""The formula, the fits, the rival, the three choices and the committed results.

../../.venv-going-bayesian/bin/python -m pytest tests -q

The tests that need the counts in `data/` are skipped until src/fetch_data.py has run.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scipy.integrate import quad
from scipy.optimize import minimize
from scipy.special import expit, logit
from scipy.stats import beta, binom

POST = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(POST / "src"))
import choices  # noqa: E402
import pool  # noqa: E402
import run_benchmark  # noqa: E402
import run_stan  # noqa: E402

counted = pytest.mark.skipif(
    not (choices.DATA / "headlines.csv").exists(), reason="run src/fetch_data.py first"
)


def simulate(groups, k, rates, seed=0, most=60):
    """Groups that follow the model, in as many neighbourhoods as there are rates."""
    rng = np.random.default_rng(seed)
    near = rng.integers(len(rates), size=groups)
    centre = np.asarray(rates)[near]
    p = rng.beta(centre * k, (1 - centre) * k)
    n = rng.integers(1, most, size=groups)
    return rng.binomial(n, p), n, near, p


# ---- the formula ----------------------------------------------------------------


def test_forecast_is_the_posterior_mean():
    """Against numerical integration over the group's true rate."""
    rate, k = 0.14, 16.0
    for yes, n in ((0, 4), (7, 86), (3, 3)):

        def weight(p):
            return beta.pdf(p, rate * k, (1 - rate) * k) * binom.pmf(yes, n, p)

        exact = quad(lambda p: p * weight(p), 0, 1)[0] / quad(weight, 0, 1)[0]
        assert pool.forecast(n, yes / n, rate, k) == pytest.approx(exact, abs=1e-7)


def test_neighbours_remove_the_share_the_post_claims():
    """k / (n + k) of the squared error, when groups follow the model."""
    k, n, rng = 16.0, 10, np.random.default_rng(1)
    p = rng.beta(0.2 * k, 0.8 * k, size=400_000)
    own = rng.binomial(n, p) / n
    pooled = pool.forecast(n, own, 0.2, k)
    saved = 1 - ((pooled - p) ** 2).mean() / ((own - p) ** 2).mean()
    assert saved == pytest.approx(k / (n + k), abs=0.01)


# ---- finding k --------------------------------------------------------------------


def test_fit_recovers_k_and_the_averages():
    yes, n, near, _ = simulate(60_000, 16.0, [0.1, 0.2, 0.35])
    rate, k = pool.fit(yes, n, near)
    np.testing.assert_allclose(rate, [0.1, 0.2, 0.35], atol=0.005)
    assert k == pytest.approx(16, rel=0.05)


def test_copies_do_not_change_the_fit():
    yes, n, near, _ = simulate(3_000, 7.0, [0.3])
    t = pool.tally(yes, n, near)
    assert t.copies.sum() == 3_000 and len(t) < 1_500
    twice = pool.fit(np.tile(yes, 2), np.tile(n, 2), np.tile(near, 2))
    assert twice[1] == pytest.approx(pool.fit(yes, n, near)[1], rel=1e-4)


def test_the_printed_fit_matches_the_full_one():
    yes, n, near, _ = simulate(20_000, 7.0, [0.3])
    t = pool.tally(yes, n, near)
    rate, k, forecast = pool.fit_films(
        *(t[c].to_numpy() for c in ("yes", "n", "copies"))
    )
    full_rate, full_k = pool.fit(yes, n, near)
    assert (rate, k) == pytest.approx((full_rate[0], full_k), rel=1e-3)
    np.testing.assert_allclose(forecast, pool.forecast(t.n, t.yes / t.n, rate, k))


def test_fit_split_recovers_k_with_gaps_in_the_story_numbers():
    rng = np.random.default_rng(3)
    versions = rng.integers(2, 8, size=8_000)
    story = np.repeat(np.arange(8_000) * 3, versions)  # 1, 2, 4, 5 ... are unused
    lift = rng.gamma(19.0, 1 / 19.0, size=len(story))
    views = rng.integers(1_400, 1_700, size=len(story))
    yes = rng.poisson(0.013 * views * lift)
    total = np.bincount(story, views) / np.maximum(np.bincount(story), 1)
    assert pool.fit_split(yes, views / total[story], story) == pytest.approx(
        19, rel=0.08
    )


# ---- the penalised rival ------------------------------------------------------------


def test_ridge_is_the_minimum_of_its_objective():
    yes, n, near, _ = simulate(40, 5.0, [0.2, 0.5])
    lam = 2.0

    def objective(v):
        eta = v[:2][near] + v[2:]
        return (n * np.logaddexp(0, eta) - yes * eta).sum() + lam / 2 * (
            v[2:] ** 2
        ).sum()

    direct = minimize(objective, np.zeros(42), method="BFGS", options={"gtol": 1e-7}).x
    eta, _ = pool.ridge(yes, n, near, lam)
    np.testing.assert_allclose(eta, direct[:2][near] + direct[2:], atol=1e-4)


def test_ridge_matches_scikit_learn():
    from sklearn.linear_model import LogisticRegression

    yes, n, near, _ = simulate(30, 5.0, [0.3])
    X = np.vstack([np.eye(30)] * 2)
    y, w = np.repeat([1, 0], 30), np.r_[yes, n - yes]
    model = LogisticRegression(C=1 / 1.5, tol=1e-10, max_iter=10_000).fit(X, y, w)
    ours = expit(pool.ridge(yes, n, near, 1.5)[0])
    np.testing.assert_allclose(ours, model.predict_proba(np.eye(30))[:, 1], atol=1e-4)


def test_a_ridge_penalty_counts_as_that_many_clicks_however_many_there_are():
    lam, rate = 18.2, 0.01
    clicks = lam * np.array([0.1, 1, 10, 100])  # expected at the neighbours' rate
    n = np.r_[clicks / rate, np.full(5_000, 1e6)]  # the many others set the average
    yes = rate * n * np.r_[np.full(4, 1.02), np.ones(5_000)]
    eta, _ = pool.ridge(yes, n, np.zeros(len(n), int), lam)
    kept = (eta[:4] - logit(rate)) / (logit(1.02 * rate) - logit(rate))
    np.testing.assert_allclose(1 - kept, lam / (clicks + lam), atol=0.01)


def test_ridge_survives_a_neighbourhood_without_hits():
    eta, _ = pool.ridge(
        np.array([0, 0, 3]), np.array([5, 9, 9]), np.array([0, 0, 1]), 1.0
    )
    assert (expit(eta[:2]) < 1e-3).all() and np.isfinite(eta).all()


def test_thin_splits_every_row_once():
    yes, n = np.array([0, 5, 700]), np.array([1, 5, 1_000])
    y, m = pool.thin(yes, n, 0.5, np.random.default_rng(0))
    assert ((0 <= y) & (y <= m) & (m <= n)).all() and (m - y <= n - yes).all()


# ---- the choices ----------------------------------------------------------------------


@counted
def test_films_are_chosen_from_earlier_years_only():
    d = choices.load("films")
    r = choices.film_round(d, 2015)
    before, after = d[d.year < 2015], d[d.year == 2015]
    assert r.n.sum() == before.n.sum() and r.later_n.sum() <= after.n.sum()
    np.testing.assert_allclose(
        r.own, before.groupby("film").yes.sum() / before.groupby("film").n.sum()
    )
    picks = choices.choose(r, r.rules["bayes"], 100)
    assert len(set(picks)) == 100 and (r.later_n[picks] > 0).all()


@counted
def test_flights_are_chosen_from_the_three_months_before():
    d = choices.load("flights")
    r = choices.flight_round(d, 7)
    assert r.n.sum() == d[d.month.isin([4, 5, 6])].n.sum()
    picks = choices.choose(r, r.own, 1)
    assert len(picks) == len(set(r.block[picks])) == len(set(r.block[r.block >= 0]))
    route = r.names.origin + r.names.dest
    for i in picks[:50]:  # nothing on the route had a better record
        rivals = (route == route[i]) & (r.block >= 0)
        assert r.own[i] == r.own[rivals].min()


@counted
def test_halves_of_a_story_share_no_view():
    d = choices.load("headlines")
    story, y, m, y2, m2 = choices.split_views(d, 0)
    np.testing.assert_array_equal(m + m2, d.n)
    np.testing.assert_array_equal(y + y2, d.yes)
    typical, share, own, average = choices.by_story(story, y, m)
    use = average > 0
    np.testing.assert_allclose((own * average)[use], (y / np.maximum(m, 1))[use])
    assert np.quantile(np.abs(share - 1), 0.99) < 0.1  # views are split evenly


# ---- the summaries --------------------------------------------------------------------------


def test_a_group_stays_in_its_bin_when_k_moves():
    n, flat = np.array([1, 2, 3, 4, 7, 8]), np.zeros(6)
    bins = [
        run_benchmark.errors(n, flat, flat, flat, flat, k)["bin"].to_list()
        for k in (15.9, 16.0, 16.1)
    ]
    assert bins == [[1, 2, 3, 4]] * 3


def test_the_summary_of_a_posterior_meets_every_chain():
    """One chain in four says 0.9 and the others 0.1, in either order of storage."""
    n, own, near = np.array([0]), np.array([0.0]), np.array([0])
    chain = np.array([0.9, 0.1, 0.1, 0.1])
    for rate in (np.tile(chain, 1000), np.repeat(chain, 1000)):
        found = run_stan.summary(n, own, near, np.ones(4000), rate[None], 0.3)
        assert found["gap"] < 0.01


@counted
def test_headlines_leave_the_curve_because_their_k_varies():
    """Fresh clicks drawn with one k follow the line; drawn with a k per quarter they cross."""
    d = choices.load("headlines")
    story, n = d.story.factorize()[0], d.n.to_numpy(int)
    yes = d.yes.to_numpy(int)
    typical, share, _, _ = choices.by_story(story, yes, n)
    total = np.bincount(story, yes)[story]

    def gaps(k, seed):
        """Error removed less k / (n + k), in points, for dots of 1,000 groups or more."""
        rng = np.random.default_rng(seed)
        part = rng.gamma(k * share)
        clicks = rng.poisson(total * part / np.bincount(story, part)[story])
        world = d.assign(yes=np.minimum(clicks, n))
        dots = pd.concat(run_benchmark.halve_stories(world, half) for half in range(3))
        dots = dots.groupby("bin")[["x", "own", "pooled", "groups"]].mean()
        dots = dots[dots.groups >= 1_000]
        return 100 * (1 - dots.pooled / dots.own - 1 / (1 + dots.x)).to_numpy()

    one = gaps(pool.fit_split(yes, share, story), 1)
    clicks = pd.Series(typical).groupby(story).first()
    quarter = pd.qcut(clicks, 4, labels=False).to_numpy()[story]
    k = np.array([q["k"] for q in run_benchmark.quarters(d)])[quarter]
    four = gaps(k, 2)
    assert np.abs(one).max() < 7
    assert four[0] < -10 and four[-1] > 2


# ---- the committed results --------------------------------------------------------------


@pytest.fixture(scope="module")
def picks():
    return pd.read_csv(POST / "cache" / "picks.csv")


def test_picks_are_complete(picks):
    assert not picks.duplicated(["choice", "round", "rule"]).any()
    rounds = picks.groupby("choice")["round"].nunique().to_dict()
    assert rounds == {"films": 10, "flights": 9, "layover": 9, "headlines": 20}
    assert picks.gets.notna().all()


def test_stan_and_the_quick_fit_agree():
    t = pd.read_csv(POST / "cache" / "stan.csv")
    for _, g in t.dropna(subset="k").groupby("choice"):
        quick = g.k[g.model == "quick"].item()
        assert ((g.k / quick - 1).abs() < 0.01).all()
    assert t.gap.max() < 0.0015 and t.rhat.max() < 1.02 and t.divergent.max() == 0
