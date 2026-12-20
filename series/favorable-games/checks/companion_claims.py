"""Test the sentences of two companion posts that compare, rank or conclude.

.venv-favorable-games/bin/python series/favorable-games/checks/companion_claims.py [-v]

"Bets That Overlap" and "Kelly and Markowitz" print nearly all their numbers themselves, from
their own cells. What a cell cannot protect is the sentence around the number: "more than
halves", "the two rules agree", "the horse finished third". This script runs the cells of each
post in order, evaluates every inline expression where it stands (a name that is used above
its cell would stop the render), and then tests those sentences on the values.
"""

import math
import os
import re
import sys
from pathlib import Path

os.environ.setdefault("MPLBACKEND", "Agg")

import numpy as np  # noqa: E402
from favgames import plot as fp  # noqa: E402

REPO = Path(__file__).resolve().parents[3]
VERBOSE = "-v" in sys.argv[1:]
results = []


def holds(what, ok):
    results.append(bool(ok))
    if VERBOSE or not ok:
        print(f"{'ok  ' if ok else 'FAIL'} {what}")


def run(slug):
    """Run the post's cells and inline expressions in document order. Returns the names and the text."""
    text = (REPO / "posts" / slug / "index.qmd").read_text()
    names = {"__name__": slug}
    saved, fp.save_cover = fp.save_cover, lambda *args, **kwargs: None
    try:
        pieces = re.split(r"```\{python\}\n(.*?)```", text, flags=re.S)
        for k, piece in enumerate(pieces):
            if k % 2:
                code = "\n".join(
                    line for line in piece.splitlines() if not line.startswith("#|")
                )
                exec(compile(code, f"{slug} cell {k // 2 + 1}", "exec"), names)  # noqa: S102
            else:
                for expression in re.findall(r"`\{python\} (.*?)`", piece):
                    eval(expression, names)  # noqa: S307
    finally:
        fp.save_cover = saved
    return names, " ".join(text.split())


# --- Bets That Overlap ---------------------------------------------------------------------
v, text = run("kelly-overlapping-bets")
toy, place_chance = v["toy"], v["place_chance"]
holds(
    "six orders whose chances add up to 1",
    len(toy) == 6 and abs(sum(toy.values()) - 1) < 1e-12,
)
holds(
    "Ada, Byte, Cobol has the chance 0.5 x 0.6 = 0.3", abs(toy[(0, 1, 2)] - 0.3) < 1e-12
)
holds("Byte places in four of the six rows", len(v["byte_place"]) == 4)
chance = (0.5, 0.3, 0.2)
holds(
    "Harville in letters: first i and second j has the chance p_i p_j / (1 - p_i)",
    all(
        abs(toy[order] - chance[order[0]] * chance[order[1]] / (1 - chance[order[0]]))
        < 1e-12
        for order in toy
    ),
)
var_win, var_place = 3.80**2 * 0.3 * 0.7, 1.60**2 * place_chance * (1 - place_chance)
extra = 2 * 3.80 * 1.60 * 0.3 * (1 - place_chance)
holds(
    "the pair: the variance is the two variances plus 2 o_win o_place p_win (1 - p_place)",
    abs(v["both_pay"][1] ** 2 - (var_win + var_place + extra)) < 1e-9,
)
holds(
    "the pair: the mean is p_win o_win + p_place o_place",
    abs(v["both_pay"][0] - (0.3 * 3.80 + place_chance * 1.60)) < 1e-12,
)
holds(
    "the place bet has an edge, and the win bet a larger one",
    1 < place_chance * 1.60 < 0.3 * 3.80,
)
stakes, pocket, rate = v["stakes"], v["pocket"], v["rate"]
w_stakes, w_rate = v["wins_only"][0], v["wins_only"][2]
holds(
    "only win bets: the split of Many Horses (4.2%, 6.5%, growth 0.0040)",
    round(w_stakes[0], 3) == 0.042
    and round(w_stakes[1], 3) == 0.065
    and round(w_rate, 4) == 0.0040,
)
holds("with the place bet the growth rate is larger", rate > w_rate)
holds(
    "the program takes Byte to win and Byte to place",
    stakes[1] > 0.005 and stakes[3] > 0.005,
)
holds(
    "the place bet carries most of the money",
    stakes[3] > stakes[0] + stakes[1] + stakes[2],
)
holds(
    "there is a small bet on Ada, and none on Cobol",
    0.005 < stakes[0] < stakes[3] and stakes[2] < 1e-6,
)
worth = v["worth"]
holds(
    "every bet that is held is worth 1, Cobol to win is worth less",
    all(abs(worth[i] - 1) < 1e-4 for i in (0, 1, 3, 4)) and worth[2] < 0.99,
)
holds("the stakes and the pocket add up to 1", abs(stakes.sum() + pocket - 1) < 1e-9)
top = [j for j, o in enumerate(v["orders"]) if o[0] == 1]
holds(
    "you hold the same in the two orders that Byte wins",
    abs(v["hold"][top[0]] - v["hold"][top[1]]) < 1e-6,
)

ex = v["EXCHANGE"]
holds(
    "a dollar on Ada brings back 98 cents at the exchange",
    abs(0.5 * ex[0] - 0.98) < 1e-12,
)
shorter = [1 + 0.95 * (o - 1) for o in ex]
holds(
    "the shorter odds are 1.912, 4.04 and 3.66",
    np.allclose(shorter, [1.912, 4.04, 3.66]),
)
free_f, bet_f, net_f = v["free_f"], v["bet_f"], v["net_f"]
holds(
    "without a commission both ways give the same split",
    np.allclose(free_f, v["on_the_market"](ex, 0.0)[0], atol=2e-4),
)
holds(
    "charged on every bet, the insurance on Ada is more than halved",
    bet_f[0] < free_f[0] / 2,
)
holds(
    "charged on the market, the insurance stays where it was",
    abs(net_f[0] - free_f[0]) < 0.003,
)
holds(
    "when Ada wins with those stakes, the market as a whole is a loss",
    v["net_won"][0] < 0,
)
holds(
    "so the row where Ada wins pays no commission",
    abs(v["net_hold"][0] - (1 + v["net_won"][0])) < 1e-12,
)
holds(
    "growth: none > on the market > on every bet",
    v["free_rate"] > v["net_rate"] > v["bet_rate"],
)
holds(
    "the stakes of the middle row do worse at an exchange than the right ones",
    v["bet_rate"] < v["wrong_rate"] < v["net_rate"],
)
grid = max(
    (float(v["P3"] @ np.log(v["held"](np.array([a, b, 0.0]), ex, 0.05)[0])), a, b)
    for a in np.arange(0, 0.2001, 0.002)
    for b in np.arange(0, 0.2001, 0.002)
)
holds(
    f"a grid search agrees with the program for the commission on the market ({grid[1]:.3f}, {grid[2]:.3f})",
    abs(grid[1] - net_f[0]) < 0.003
    and abs(grid[2] - net_f[1]) < 0.003
    and grid[0] <= v["net_rate"] + 1e-9,
)

holds(
    "try it: Cobol's chance to place is 0.486",
    round(toy[(2, 0, 1)] + toy[(2, 1, 0)] + toy[(0, 2, 1)] + toy[(1, 2, 0)], 3)
    == 0.486,
)
holds(
    "try it: 0.125 + 0.075 + 0.2 + 0.0857 are those four orders",
    [round(toy[k], 4) for k in ((2, 0, 1), (2, 1, 0), (0, 2, 1), (1, 2, 0))]
    == [0.125, 0.075, 0.2, 0.0857],
)
holds(
    "try it: the commissions are 1.60 and 1.10, then 48 cents and nothing",
    abs(0.05 * 32 - 1.6) < 1e-12
    and abs(0.05 * 22 - 1.1) < 1e-12
    and abs(0.05 * 9.6 - 0.48) < 1e-12
    and 9.6 - 10 < 0,
)

race = v["race"]
holds(
    "the real race has seven horses and 210 ordered triples",
    len(race) == 7 and len(v["keys"]) == 210,
)
holds(
    "the place pool's book is about the win pool's",
    abs((1 / v["place_odds"]).sum() / 3 - (1 / v["win_odds"]).sum()) < 0.03,
)
holds(
    "both pools take about 18 cents in the dollar",
    all(
        0.17 < 1 - 1 / b < 0.20
        for b in ((1 / v["place_odds"]).sum() / 3, (1 / v["win_odds"]).sum())
    ),
)
holds("the cheapest sure dollar costs more than a dollar", v["sure"] > 1.1)
f7 = v["f7"]
holds(
    "the program bets on one horse to place, and on nothing else",
    (f7 > 1e-4).sum() == 1 and f7[7 + v["pick"]] > 0.02 and v["rate7"] > 0,
)
holds(
    "Harville's rule gives that bet an edge",
    v["harville_place"][v["pick"]] * v["place_odds"][v["pick"]] > 1.03,
)
holds(
    "the corrected chance leaves an edge of two cents at most",
    v["corrected"] * v["place_odds"][v["pick"]] < 1.02,
)
holds("that horse finished third", race[v["pick"]]["placing"] == 3)
place = v["place"]
holds(
    "Harville's rule is too kind to favourites",
    place["favourite_harville"] > place["favourite_placed"] + 0.05,
)
holds(
    "horses in that band placed less often than the rule said, and lost money",
    v["band"]["won"] < v["band"]["said"] and v["band"]["back_per_dollar"] < 0.9,
)
upper = [b for b in place["by_harville"] if b["from"] >= 0.3]
holds(
    "above a chance of 0.3 the rule is too high in every band",
    all(b["won"] < b["said"] for b in upper),
)
holds(
    "the two bets on Byte: the pair swings more than two independent bets would",
    v["both_pay"][1] > math.hypot(v["d_win"][1], v["d_place"][1]),
)

# --- Kelly and Markowitz -------------------------------------------------------------------
v, text = run("kelly-and-mean-variance")
holds(
    "log(1.1) and log(0.9) against the stand-in",
    round(math.log(1.1), 4) == 0.0953 and round(math.log(0.9), 4) == -0.1054,
)
holds(
    "the parabola 0.2f - f^2/2 has its top at Kelly's 20%", abs(0.2 - 0.2 / 1) < 1e-12
)
f = np.array([0.4])
holds(
    "up to 40% the curves are within 0.003",
    abs((0.6 * np.log(1 + f) + 0.4 * np.log(1 - f)) - (0.2 * f - f * f / 2))[0] < 0.003,
)
holds(
    "footnote: the mean is 0.04 and the variance 0.0384 at a stake of 20%",
    abs(0.2 * 0.2 - 0.04) < 1e-12 and abs(0.04 - 0.04**2 - 0.0384) < 1e-12,
)
sp = v["sp"]
holds(
    "stocks: edge over variance and Part 9's program agree to 0.1",
    abs(sp["facts"]["edge_by_variance"] - sp["hill"]["best"]) < 0.1,
)
off = [(name, v["coin"](p, o)) for name, p, o in v["bets"]]
holds(
    "near even money the formula is within a few percent",
    all(abs(mv / k - 1) < 0.08 for _, (k, mv) in off[:3]),
)
holds(
    "at longer odds it stakes too little, a fifth too little at 251",
    all(mv < k for _, (k, mv) in off[2:])
    and 0.17 < 1 - off[-1][1][1] / off[-1][1][0] < 0.23,
)
k_race, m_race, cov, mean = v["k_race"], v["m_race"], v["cov_race"], v["mean_race"]
holds(
    "only Byte has a mean above 0; a dollar on Ada loses 2.5 cents",
    mean[1] > 0 > mean[0] and abs(mean[0] + 0.025) < 1e-12 and mean[2] < 0,
)
holds("Ada and Byte have a covariance far below 0", cov[0, 1] < -1)
holds(
    "two horses in one race: the covariance is minus the product of what a dollar on each brings back",
    abs(cov[0, 1] + 0.975 * 1.14) < 1e-9 and "$-0.975 \\times 1.14 = -1.11$" in text,
)
holds(
    "the formula stakes (po - 1)/(o^2 pq), and Kelly (po - 1)/(o - 1), in every row of the coins",
    all(
        abs(k - (p * o - 1) / (o - 1)) < 1e-9
        and abs(mv - (p * o - 1) / (o * o * p * (1 - p))) < 1e-9
        for (_, p, o), (_, (k, mv)) in zip(v["bets"], off)
    ),
)
holds(
    "the swap on the coin: variance 4pq f^2 and squared mean (p - q)^2 f^2 are 0.0384 and 0.0016",
    abs(4 * 0.24 * 0.04 - 0.0384) < 1e-12 and abs(0.04 * 0.04 - 0.0016) < 1e-12,
)
holds(
    "the two rules agree to within a percentage point on every horse",
    np.abs(k_race - m_race).max() < 0.01,
)
g = v["growth"]
holds(
    "their growth rates differ in the fifth digit",
    0 < g(k_race, v["P"], v["R"]) - g(m_race, v["P"], v["R"]) < 1e-4,
)
holds(
    "both put between 4% and 5% on Ada, and nothing on Cobol",
    0.04 < k_race[0] < 0.05
    and 0.04 < m_race[0] < 0.05
    and max(k_race[2], m_race[2]) < 1e-5,
)
holds(
    "the hedge lets Markowitz bet more on Byte than Byte alone", m_race[1] > v["alone"]
)
bold = v["bold"]
holds(
    "small world: at 1 Markowitz is close to Kelly and grows nearly as fast",
    abs(bold[1][0][0] - v["k_world"][0]) < 0.25
    and g(v["k_world"], v["PW"], v["RW"]) - bold[1][1] < 0.002,
)
holds(
    "at 0.5 it holds twice as much and the growth rate is below 0",
    1.9 < bold[0.5][0].sum() / bold[1][0].sum() < 2.1 and bold[0.5][1] < 0,
)
holds("at 0.25 one bad year takes everything", bold[0.25][1] == -math.inf)
holds(
    "a careful taste grows, but more slowly than Kelly",
    0 < bold[4][1] < bold[2][1] < bold[1][1],
)
holds(
    "the all-in coin: a mean of 0.2 and a variance of 0.96",
    abs(0.6 - 0.4 - 0.2) < 1e-12 and abs(1 - 0.2**2 - 0.96) < 1e-12,
)
holds(
    "more than half of the golfers start at 251 or more",
    v["gf"]["by_odds"][-1]["players"] / v["gf"]["players"] > 0.5,
)
holds(
    "try it: logs of 1.5 and 0.5",
    round(math.log(1.5), 3) == 0.405 and round(math.log(0.5), 3) == -0.693,
)
holds(
    "try it: 0.04/0.16 is 25%, a quarter of it 6.25%", abs(0.04 / 0.16 - 0.25) < 1e-12
)
holds(
    "random variables: the mean of X minus half its mean square is 0.02",
    abs(v["x_coin"][0] - 0.5 * 0.04 - 0.02) < 1e-12,
)
holds(
    "the split has a smaller spread than Byte alone",
    v["x_race"][1] < m_race[1] * v["d_byte"][1],
)

print(f"{sum(results)}/{len(results)} checks passed")
raise SystemExit(0 if all(results) else 1)
