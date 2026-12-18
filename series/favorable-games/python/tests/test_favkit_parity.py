"""The widgets' JavaScript (widgets/favkit.js) agrees with the tested Python package."""

import json
import shutil
import subprocess
from fractions import Fraction as F

import numpy as np
import pytest
from favgames import dp
from favgames import kelly as K
from favgames import learners as Lr
from favgames import race as R
from favgames.paths import WIDGETS

NODE = shutil.which("node")


def reference():
    lams = [-0.5, 0.0, 0.2, 0.5, 0.8]
    coin = [
        {
            "p": p,
            "lams": lams,
            "growth": [float(K.coin_growth(lam, p)) for lam in lams],
            "growth_star": float(K.coin_growth_star(p)),
            "critical": K.coin_critical(p),
        }
        for p in (0.51, 0.6, 0.75, 0.9)
    ]
    fs = [0.0, 0.1, 0.3, 0.6, 0.9]
    odds = [
        {
            "p": p,
            "o": o,
            "kelly": K.binary_kelly(p, o),
            "critical": K.coin_critical_at_odds(p, o),
            "growth_star": K.coin_growth_star_at_odds(p, o),
            "fs": fs,
            "growth": [float(K.coin_growth_at_odds(f, p, o)) for f in fs],
        }
        for o in (1.05, 1.5, 2.0, 3.0, 5.0)
        for p in (0.05, 0.3, 0.45, 0.6, 0.75, 0.95)
    ]
    ps = {0.6: F(3, 5), 2 / 3: F(2, 3), 0.8: F(4, 5)}
    staircase = [
        {
            "p": pf,
            "n": n,
            "values": [float(dp.phi(pq, n, F(k, 2**n))) for k in range(2**n + 1)],
        }
        for pf, pq in ps.items()
        for n in range(1, 8)
    ]
    xs = [i / 64 for i in range(65)]
    tents = [
        {"n": n, "xs": xs, "values": [float(dp.tent(n, F(i, 64))) for i in range(65)]}
        for n in range(0, 7)
    ]
    phi_star = [
        {
            "p": pf,
            "n": n,
            "xs": xs[1:],
            "values": [float(dp.phi_star(pq, n, F(i, 64))) for i in range(1, 65)],
        }
        for pf, pq in ps.items()
        for n in (3, 7)
    ]
    sup_gap = [
        {"p": pf, "n": n, "value": float(dp.sup_gap_exact(pq, n))}
        for pf, pq in ps.items()
        for n in range(1, 11)
    ]
    learners = []
    for p in (0.51, 0.6, 0.75, 0.9):
        for n in (1, 2, 10, 101, 2000, 100_000):
            hs = sorted({0, n, n // 3, int(p * n), min(n, int(p * n) + 7), n // 2})
            learners.append(
                {
                    "p": p,
                    "n": n,
                    "hs": hs,
                    "plugin": [float(Lr.plugin_log_lead(n, h, p)) for h in hs],
                    "twocoin": [float(Lr.two_coin_log_lead(n, h, p)) for h in hs],
                    "average": [Lr.average_log_lead(lr, n, p) for lr in Lr.LEARNERS],
                    "shortfall": [
                        Lr.average_shortfall(lr, min(n, 4000), p) for lr in Lr.LEARNERS
                    ],
                    "median": [Lr.median_lead(lr, n, p) for lr in Lr.LEARNERS],
                    "max_plugin": Lr.max_plugin_lead(n, p),
                }
            )
    race = []
    for p in (0.6, 0.75):
        speed = float(K.coin_growth_star(p))
        bettors = {
            ("kelly", 0.0): R.kelly(p),
            ("fixed", 0.3): R.fixed(p, 0.3),
            ("plugin", 0.0): R.learner("plugin", p),
            ("twocoin", 0.0): R.learner("twocoin", p),
        }
        for (who, stake), bettor in bettors.items():
            for goal in (10, 2e3, 1e6):
                y = float(np.log(goal))
                r = R.race(bettor, p, y)
                race.append(
                    {
                        "who": who,
                        "stake": stake,
                        "p": p,
                        "y": y,
                        "plays": r.plays,
                        "past": r.overshoot / speed,
                        "short": r.shortfall / speed,
                    }
                )
    return {
        "coin": coin,
        "odds": odds,
        "staircase": staircase,
        "tents": tents,
        "phi_star": phi_star,
        "sup_gap": sup_gap,
        "learners": learners,
        "race": race,
    }


@pytest.mark.skipif(NODE is None, reason="node is not installed")
def test_favkit_matches_python(tmp_path):
    ref = reference()
    assert all(
        np.isfinite(v).all()
        for block in ref.values()
        for item in block
        for v in item.values()
        if isinstance(v, list)
    )
    path = tmp_path / "reference.json"
    path.write_text(json.dumps(ref))
    out = subprocess.run(
        [NODE, str(WIDGETS / "check_favkit.mjs"), str(path)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert out.returncode == 0, out.stdout + out.stderr
