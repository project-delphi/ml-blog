"""The walk, the scoring and the committed results.

../../.venv-going-bayesian-images/bin/python -m pytest tests -q
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import torch
from scipy.optimize import minimize
from scipy.special import log_softmax

POST = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(POST / "src"))
import collect  # noqa: E402
import images as im  # noqa: E402
import run_benchmark as rb  # noqa: E402
import run_checks  # noqa: E402

LINEAR = im.NETWORKS["linear"]


def toy(rows=60, seed=0):
    """Images whose brightness in two corners says which of three classes they are."""
    rng = np.random.default_rng(seed)
    y = rng.integers(3, size=rows)
    x = np.zeros((rows, 28, 28))
    x[:, 0, 0] = (y == 1) + rng.normal(0, 0.7, rows)
    x[:, 27, 27] = (y == 2) + rng.normal(0, 0.7, rows)
    x = torch.tensor(x, dtype=torch.float32, device=im.DEVICE)
    return x, torch.tensor(y, device=im.DEVICE)


# ---- the networks and the walk ----------------------------------------------


def test_sizes_the_post_quotes():
    assert (im.size(im.NETWORKS["conv"]), im.size(LINEAR)) == (20_490, 7_850)


@pytest.mark.parametrize("name", ["conv", "linear"])
def test_networks_side_by_side_match_each_alone(name):
    net = im.NETWORKS[name]
    w = im.start(net, 3, 0)
    x = torch.rand(5, 28, 28, device=im.DEVICE)
    together = im.log_chances(net, w, x)
    alone = torch.cat([im.log_chances(net, w[i : i + 1], x) for i in range(3)])
    assert torch.allclose(together, alone, atol=1e-5)


def test_slope_matches_finite_differences():
    x, y = toy()
    w = im.start(LINEAR, 1, 0) + 0.1
    g = im.slope(LINEAR, w, im.Batches(x, y, 60, 0), 2.0)[0]
    for i in (0, 1, 7_840, 7_842):
        e = torch.zeros_like(w)
        e[0, i] = 0.05
        rise = run_checks.energy(LINEAR, w + e, x, y, 2.0) - run_checks.energy(
            LINEAR, w - e, x, y, 2.0
        )
        assert float(rise) / 0.1 == pytest.approx(float(g[i]), abs=0.05)


def test_batches_cover_every_image_once_and_scale_up():
    x, y = (
        torch.arange(10.0, device=im.DEVICE)[:, None, None].expand(-1, 28, 28),
        torch.arange(10, device=im.DEVICE),
    )
    data = im.Batches(x, y, 5, 0)
    seen = torch.cat([data.next(4)[1] for _ in range(2)])
    assert (seen.sort(0).values == y[:, None]).all() and data.next(4)[2] == 2


def test_without_noise_the_walk_stops_at_the_penalised_fit():
    x, y = toy()
    w, _, _ = im.walk(
        LINEAR,
        im.start(LINEAR, 2, 0),
        im.Batches(x, y, 60, 0),
        1.0,
        0.01,
        3_000,
        cool=True,
    )
    flat, labels = x.flatten(1).cpu().double().numpy(), y.cpu().numpy()
    used = np.flatnonzero(flat.any(0))

    def loss(v):
        v = v.reshape(3, 10)
        s = log_softmax(flat[:, used] @ v[:2] + v[2], -1)
        return -s[np.arange(60), labels].sum() + (v**2).sum() / 2

    best = minimize(loss, np.zeros(30), method="BFGS").fun
    assert run_checks.energy(LINEAR, w, x, y, 1.0).cpu().numpy() == pytest.approx(
        best, abs=1e-2
    )


def test_with_noise_unseen_weights_keep_their_prior():
    """Dark pixels tell nothing about their weights, which stay Normal(0, 1 / lam)."""
    x, y = toy()
    w, visits, heat = im.walk(
        LINEAR,
        im.start(LINEAR, 4, 0),
        im.Batches(x, y, 60, 0),
        4.0,
        0.002,
        6_000,
        noise=True,
        keep=20,
    )
    dark = torch.stack(visits[5:])[:, :, 10:7_000]
    assert float(dark.var()) == pytest.approx(
        1 / 4, rel=0.05
    ) and heat * 0.95 == pytest.approx(1, abs=0.02)


def test_walk_and_exact_sampler_agree():
    x, y = toy()
    w = im.start(LINEAR, 4, 0)
    data = im.Batches(x, y, 60, 0)
    w, _, _ = im.walk(LINEAR, w, data, 2.0, 0.003, 1_000, noise=True)
    _, visits, _ = im.walk(LINEAR, w, data, 2.0, 0.003, 12_000, noise=True, keep=200)
    exact, accepted = run_checks.exact(LINEAR, w, x, y, 2.0, 0, step=0.05)
    walk, hmc = (im.average(rb.by_walk(LINEAR, v, x)).exp() for v in (visits, exact))
    assert 0.6 < accepted < 0.99
    assert float((walk - hmc).abs().max()) < 0.03


# ---- the scoring ------------------------------------------------------------


def test_cost_of_reading_and_asking():
    chances = np.array([[[0.95, 0.05], [0.95, 0.05], [0.8, 0.2]]])
    loss = collect.per_image(np.log(chances), np.array([0, 1, 0]))
    assert loss["cost"].tolist() == [0, 10, 1]
    assert loss["asked"].tolist() == [0, 0, 1] and loss["misread"].tolist() == [0, 1, 0]


def test_asking_below_nine_in_ten_is_the_cheapest_rule():
    """If forecasts are right, no other cut-off on the top chance costs less."""
    top = np.linspace(0.5, 1, 501)
    cost = {
        cut: np.where(top >= cut, collect.MISTAKE * (1 - top), 1).mean()
        for cut in (0.8, 0.9, 0.95)
    }
    assert min(cost, key=cost.get) == pytest.approx(collect.SURE)


def test_temperature_undoes_overconfidence():
    rng = np.random.default_rng(0)
    scores = torch.tensor(rng.normal(0, 2, (4_000, 10)), dtype=torch.float32)
    y = torch.distributions.Categorical(logits=scores).sample()
    logs = torch.log_softmax(3 * scores, -1)[None]
    assert float(rb.best_temperature(logs, y)[0]) == pytest.approx(3, rel=0.1)


def test_interval_covers_the_truth():
    rng, hits = np.random.default_rng(0), 0
    for _ in range(400):
        gap = (
            rng.normal(0, 1, 500)
            + rng.normal(0, 0.05, (3, 1))
            + rng.normal(0, 1, (3, 500))
        )
        _, lo, hi = collect.interval(gap)
        hits += lo <= 0 <= hi
    assert hits / 400 > 0.93


# ---- the committed results --------------------------------------------------

written = pytest.mark.skipif(
    not (collect.CACHE / "scores.csv").exists(), reason="no results yet"
)


def test_a_changed_penalty_asks_for_a_new_temperature_and_forecast(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(rb, "RUNS", tmp_path)
    run = rb.Run("digits", "linear", 100, 0)
    run.note["tuning"] = {
        "1": dict.fromkeys(rb.RULES, 0.5),
        "4": dict.fromkeys(rb.RULES, 0.6),
    }
    run.note["temperature"] = {"one at 1": 1.2}
    np.savez(run.file("one"), lam=1.0)
    assert run.temperature("one") == 1.2 and run.done("one")
    run.note["tuning"]["16"] = dict.fromkeys(rb.RULES, 0.4)
    assert run.temperature("one") is None and not run.done("one")


@written
def test_every_run_is_in_the_cache():
    scores = pd.read_csv(collect.CACHE / "scores.csv")
    runs = scores.drop_duplicates(["data", "net", "n", "draw"])
    assert len(runs) == len(list(rb.jobs())) and runs.heat.between(0.95, 1.12).all()


@written
def test_gaps_agree_with_scores():
    scores = (
        pd.read_csv(collect.CACHE / "scores.csv")
        .groupby(["data", "net", "n", "rule"])
        .cost.mean()
    )
    gaps = pd.read_csv(collect.CACHE / "gaps.csv").query("score == 'cost'")
    for g in gaps.itertuples():
        want = scores[g.data, g.net, g.n, g.rule] - scores[g.data, g.net, g.n, g.rival]
        assert g.gap == pytest.approx(want, abs=1e-5) and g.lo <= g.gap <= g.hi
