"""Breiman's conjecture (5.18) on the even-money coin, checked by value iteration.

    .venv-favorable-games/bin/python -m favgames.runs.race_best

writes cache/race-best.json, which Part 6 reads (about 15 minutes). Everything is computed on
two grids of fortunes, i/4000 and i/8000 of the goal, so the file records how closely they
agree. The largest gap the post quotes is also simulated with fortunes that are not rounded to
a grid (``simulate_gap``). ``tests/test_race.py`` reruns a coarse grid against the file.
"""

from __future__ import annotations

import json

import numpy as np

from favgames import kelly as K
from favgames.paths import CACHE
from favgames.race import BestRace

P = 0.6
LOW = 0.05  # the bettor plays Kelly below this share of the goal
QUOTED = [0.1, 0.2, 0.3, 0.4, 0.45, 0.5, 0.6, 0.644, 0.65, 0.7, 0.8, 0.9]


def sweep(p, G):
    """The best strategy on the grid i/G, and every threshold strategy xi0 = k/G above 1/2."""
    b = BestRace(p, G, round(LOW * G))
    T, stake = b.best()
    ks = np.arange(G // 2 + 1, G)
    loss = np.array([b.threshold(k / G)[b.C : G] - T[b.C : G] for k in ks])
    per_start = loss.min(axis=0)  # the best threshold chosen afresh for each start
    worst = loss.max(axis=1)  # each threshold's worst start
    m = int(np.argmin(worst))
    i = np.arange(b.C, G)
    aside = np.flatnonzero(stake != G - i)  # fortunes from which a win is not the goal
    return (
        b,
        T,
        stake,
        dict(
            G=G,
            xi0=ks[m] / G,
            single_worst=float(worst[m]),
            single_worst_at=(b.C + int(np.argmax(loss[m]))) / G,
            per_start_worst=float(per_start.max()),
            per_start_worst_at=(b.C + int(np.argmax(per_start))) / G,
            plays_from_1e_6=b.plays_from(1e-6, T),
            threshold_from_1e_6=b.plays_from(1e-6, b.threshold(ks[m] / G)),
            bets_to_goal_from=float(i[aside[-1] + 1] / G),
            quoted={f"{x}": float(T[round(x * G)]) for x in QUOTED},
            per_start=per_start,
            single=loss[m],
            ks=ks,
        ),
    )


def simulate_gap(b, stake, rule, start, runs, batch=250_000, seed=61):
    """The closest threshold rule against the best strategy, raced on the same tosses.

    Fortunes are floats, so no move is rounded to the grid. The best strategy stakes the share
    of its fortune that the grid's best stake is at the nearest grid point.
    """
    i = np.arange(b.C, b.G)
    share = stake / i
    kelly = 2 * b.p - 1
    xi0, to_goal = rule["xi0"], rule["bets_to_goal_from"]

    def threshold(x):
        return np.where(x >= xi0, 1 / x - 1, kelly)

    def best(x):
        k = np.clip(np.round(x * b.G).astype(int), b.C, b.G - 1)
        f = np.where(x < b.C / b.G, kelly, share[k - b.C])
        return np.minimum(np.where(x >= to_goal, 1 / x - 1, f), 1 / x - 1)

    rng = np.random.default_rng(seed)
    total = np.zeros(4)  # sums of both race times, their difference and its square
    for _ in range(runs // batch):
        x = np.full((2, batch), start)
        plays = np.zeros((2, batch))
        racing = np.ones((2, batch), bool)
        while racing.any():
            head = rng.random(batch) < b.p
            for s, bet in enumerate((threshold, best)):
                r = np.flatnonzero(racing[s])
                f = bet(x[s, r])
                x[s, r] *= np.where(head[r], 1 + f, 1 - f)
                plays[s, r] += 1
                racing[s, r] = x[s, r] < 1 - 1e-12
        d = plays[0] - plays[1]
        total += plays[0].sum(), plays[1].sum(), d.sum(), (d * d).sum()
    n = runs // batch * batch
    rule_plays, best_plays, gap, square = total / n
    return dict(
        start=start,
        runs=n,
        threshold=float(rule_plays),
        best=float(best_plays),
        gap=float(gap),
        se=float(np.sqrt((square - gap**2) / n)),
    )


def main():
    mu = float(K.coin_growth_star(P))
    coarse = sweep(P, 4000)
    b, T, stake, fine = sweep(P, 8000)
    b4, T4, _, c4 = coarse
    i4 = np.arange(b4.C, b4.G)
    grids_differ = float(np.abs(T4[i4] - T[2 * i4]).max())
    lo, hi, near = b.near_best_stakes(T, slack=1e-3)
    i = np.arange(b.C, b.G)
    show = i[(i - b.C) % 10 == 0]
    a = show - b.C
    simulated = simulate_gap(b, stake, fine, start=0.644, runs=30_000_000)
    print(simulated, flush=True)
    others = {}
    for p in (0.55, 0.7, 0.8):
        _, _, _, r = sweep(p, 4000)
        others[str(p)] = {
            k: r[k]
            for k in ("per_start_worst", "per_start_worst_at", "xi0", "single_worst")
        }
        print(p, others[str(p)], flush=True)
    keep = (
        "G",
        "xi0",
        "single_worst",
        "single_worst_at",
        "per_start_worst",
        "per_start_worst_at",
        "plays_from_1e_6",
        "threshold_from_1e_6",
        "bets_to_goal_from",
        "quoted",
    )
    out = dict(
        p=P,
        mu_star=mu,
        low=LOW,
        grids_differ=grids_differ,
        coarse={k: c4[k] for k in keep},
        fine={k: fine[k] for k in keep},
        simulated=simulated,
        other_coins=others,
        xi=[round(float(x), 6) for x in show / b.G],
        best_plays=[round(float(v), 6) for v in T[show]],
        stake=[round(float(v), 6) for v in near[a] / show],
        stake_low=[round(float(v), 6) for v in lo[a] / show],
        stake_high=[round(float(v), 6) for v in hi[a] / show],
        per_start_loss=[round(float(v), 6) for v in fine["per_start"][a]],
        single_loss=[round(float(v), 6) for v in fine["single"][a]],
    )
    path = CACHE / "race-best.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(out, indent=1) + "\n")
    print(
        json.dumps(
            {
                k: out[k]
                for k in ("grids_differ", "coarse", "fine", "simulated", "other_coins")
            },
            indent=1,
        )
    )


if __name__ == "__main__":
    main()
