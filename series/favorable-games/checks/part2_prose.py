"""Recompute every number Part 2's prose and captions write by hand, next to the text that quotes it."""

import math

import numpy as np
from favgames import kelly as K

ln = math.log
rows = []


def say(text, value, quoted, tol):
    ok = abs(value - quoted) <= tol
    rows.append(ok)
    print(f"{'ok  ' if ok else 'FAIL'} {text:<66} {value:.6g}  (prose {quoted})")


def holds(text, ok):
    rows.append(bool(ok))
    print(f"{'ok  ' if ok else 'FAIL'} {text}")


def mu(f, p, o=2.0):
    return float(K.coin_growth_at_odds(f, p, o))


def sigma(f, p, o=2.0):
    return math.sqrt(p * (1 - p)) * (math.log1p((o - 1) * f) - math.log1p(-f))


p, q = 0.6, 0.4
fc = K.coin_critical(p)
# opening
say("stake 20%: the Kelly fraction", K.coin_kelly(p), 0.2, 1e-12)
say("more than about 39%: f_c", fc, 0.39, 0.005)
# every play adds one random number
say("mean of the log factor at f = 0.2: 0.0201", mu(0.2, p), 0.0201, 5e-5)
say("standard deviation at f = 0.2: 0.199", sigma(0.2, p), 0.199, 5e-4)
say("ten times as noisy as it is large", sigma(0.2, p) / mu(0.2, p), 10, 0.2)
holds(
    "variance of a two-valued quantity is pq(a - b)^2",
    abs(
        (p * ln(1.2) ** 2 + q * ln(0.8) ** 2 - mu(0.2, p) ** 2)
        - p * q * (ln(1.2) - ln(0.8)) ** 2
    )
    < 1e-15,
)
# the four facts
for p_, o_ in [(0.6, 2), (0.4, 3), (0.25, 5), (0.45, 2)]:
    h = 1e-7
    say(
        f"slope at 0 is the edge po - 1 (p={p_}, o={o_})",
        (mu(h, p_, o_) - mu(0, p_, o_)) / h,
        p_ * o_ - 1,
        1e-5,
    )
# the best fraction
say("f*(p, 2) = 2p - 1 = 0.2", K.binary_kelly(p, 2), 0.2, 1e-12)
say("(3 x 0.6 - 1)/2 = 0.4", (3 * 0.6 - 1) / 2, 0.4, 1e-12)
say("f*(0.6, 3) = 0.4", K.binary_kelly(0.6, 3), 0.4, 1e-12)
say("(3 x 0.4 - 1)/2 = 0.1", (3 * 0.4 - 1) / 2, 0.1, 1e-12)
say("break-even at two to one 1/3", 1 / 3, 0.3333, 5e-5)
holds(
    "however generous the odds, f* < p",
    all(
        K.binary_kelly(a, o) < a
        for a in np.linspace(0.01, 0.99, 99)
        for o in (1.1, 2, 5, 50, 1e4)
    ),
)
holds(
    "the peak: 1 + (o - 1) f* = po and 1 - f* = qo/(o - 1)",
    all(
        abs(1 + (o - 1) * K.binary_kelly(a, o) - a * o) < 1e-12
        and abs(1 - K.binary_kelly(a, o) - (1 - a) * o / (o - 1)) < 1e-12
        for a, o in [(0.6, 2), (0.6, 3), (0.4, 3), (0.3, 5)]
    ),
)
say("mu* at even money 0.0201", K.coin_growth_star_at_odds(0.6, 2), 0.0201, 5e-5)
say("mu* at two to one 0.1483", K.coin_growth_star_at_odds(0.6, 3), 0.1483, 5e-5)
say(
    "mu*(p, 2) = log 2 + p log p + q log q",
    K.coin_growth_star_at_odds(0.6, 2),
    K.coin_growth_star(0.6),
    1e-12,
)
say("2/1.05 = 1.905", 2 / 1.05, 1.905, 5e-4)
# the critical fraction
holds("50 halvings reach 15 decimal places", 2.0**-50 < 1e-15)
say("f_c(0.6, 2) = 0.389", K.coin_critical_at_odds(0.6, 2), 0.389, 5e-4)
say("f_c(0.6, 3) = 0.746", K.coin_critical_at_odds(0.6, 3), 0.746, 5e-4)
say("f_c(0.4, 3) = 0.204", K.coin_critical_at_odds(0.4, 3), 0.204, 5e-4)
say("f_c(0.45, 2) = 0", K.coin_critical_at_odds(0.45, 2), 0.0, 0)
holds("0.746 below twice 0.4", K.coin_critical_at_odds(0.6, 3) < 0.8)
holds("0.389 below twice 0.2", K.coin_critical_at_odds(0.6, 2) < 0.4)
holds("0.204 above twice 0.1", K.coin_critical_at_odds(0.4, 3) > 0.2)
holds(
    "at even money f_c < 2 f* for every p in (0.5, 0.75]",
    all(K.coin_critical(a) < 2 * (2 * a - 1) for a in np.linspace(0.5005, 0.75, 500)),
)
for p_, o_ in [(0.6, 2), (0.4, 3), (0.25, 5)]:
    say(
        f"bracket p(o - 1)^2 + q = 1 + po(o - 2) at p={p_}, o={o_}",
        p_ * (o_ - 1) ** 2 + (1 - p_),
        1 + p_ * o_ * (o_ - 2),
        1e-12,
    )
for o_ in (1.5, 3, 5):
    a = 1 / o_ + 1e-3
    say(
        f"f_c close to 2 f* near break-even at o={o_}",
        K.coin_critical_at_odds(a, o_) / K.binary_kelly(a, o_),
        2,
        0.02,
    )
# a near-certain coin: the simple code's upper end is 1 - 1e-12
holds(
    "a coin within reach of the caution exists on the widget's grid (p=0.95, o=5)",
    1 - K.coin_critical_at_odds(0.95, 5) < 1e-12,
)
holds(
    "the post's examples are all far from it",
    all(
        1 - K.coin_critical_at_odds(a, o) > 1e-3
        for a, o in [(0.6, 2), (0.6, 3), (0.4, 3)]
    ),
)
# the stakes change
mu_a, mu_b = mu(0.2, p), mu(0.45, p)
say("mu(0.2) = +0.0201", mu_a, 0.0201, 5e-5)
say("mu(0.45) = -0.0162", mu_b, -0.0162, 5e-5)
say("their average +0.0020", (mu_a + mu_b) / 2, 0.0020, 5e-5)
holds("0.45 is past the critical fraction 0.389", 0.45 > fc)
say("mu(0.6) = -0.0845", mu(0.6, p), -0.0845, 5e-5)
say("alternate 0.2 and 0.6: -0.0322", (mu_a + mu(0.6, p)) / 2, -0.0322, 5e-5)
say("stakes 32.5% on average", (0.2 + 0.45) / 2, 0.325, 1e-12)
say("mu(0.325) = 0.0116", mu(0.325, p), 0.0116, 5e-5)
say("nearly six times as fast", mu(0.325, p) / ((mu_a + mu_b) / 2), 5.9, 0.1)
say("alternate 10% and 30%: 0.0149", (mu(0.1, p) + mu(0.3, p)) / 2, 0.0149, 5e-5)
holds("10% and 30% both below f_c", 0.3 < fc)
say("steady 20%: 0.0201", mu(0.2, p), 0.0201, 5e-5)
holds(
    "Jensen: the average of mu at two stakes is below mu at their average",
    all(
        (mu(a, p) + mu(b, p)) / 2 < mu((a + b) / 2, p)
        for a, b in [(0.2, 0.45), (0.1, 0.3), (0.0, 0.5)]
    ),
)
# the game changes
say("half the first coin rate, 0.0101", K.coin_growth_star(0.6) / 2, 0.0101, 5e-5)
holds("the 45% coin deserves nothing", K.binary_kelly(0.45, 2) == 0)
say(
    "doubling about every 69 plays",
    ln(2) / ((K.coin_growth_star(0.6) + 0) / 2),
    69,
    0.5,
)
fs = np.linspace(0, 0.9, 91)
holds(
    "mu is a straight-line function of p: averaging two coins' curves gives the 52.5% coin's",
    np.allclose(
        (K.coin_growth(fs, 0.6) + K.coin_growth(fs, 0.45)) / 2,
        K.coin_growth(fs, 0.525),
        atol=1e-15,
    ),
)
say("the best single fraction 0.05", K.binary_kelly(0.525, 2), 0.05, 1e-12)
say("its growth 0.00125", K.coin_growth_star(0.525), 0.00125, 5e-6)
say(
    "eight times slower",
    ((K.coin_growth_star(0.6)) / 2) / K.coin_growth_star(0.525),
    8,
    0.1,
)
say("its critical fraction 0.0998", K.coin_critical(0.525), 0.0998, 5e-5)
say("20% on both shrinks by 0.0103", -(mu(0.2, 0.6) + mu(0.2, 0.45)) / 2, 0.0103, 5e-5)
say("caption: at best 0.00125", K.coin_growth_star(0.525), 0.00125, 5e-6)
holds(
    "caption: the fortune shrinks past about 10%",
    abs(K.coin_critical(0.525) - 0.1) < 0.005,
)
say("the Kelly gambler's own average stake, 10%", (0.2 + 0) / 2, 0.1, 1e-12)
holds(
    "10% sits just past the 52.5% coin's critical fraction",
    0 < 0.1 - K.coin_critical(0.525) < 0.001,
)
holds(
    "so a steady 10% shrinks the fortune, if only very slowly",
    -1e-4 < (mu(0.1, 0.6) + mu(0.1, 0.45)) / 2 < 0,
)
grid = [
    (p_, o_)
    for p_ in np.linspace(0.05, 0.95, 19)
    for o_ in np.linspace(1.05, 5, 80)
    if p_ * o_ > 1
]
holds(
    "the parabola peaks at (po - 1)/(p(o - 1)^2 + q) = f*/(1 + (o - 2)f*)",
    all(
        abs(
            (p_ * o_ - 1) / (p_ * (o_ - 1) ** 2 + 1 - p_)
            - K.binary_kelly(p_, o_) / (1 + (o_ - 2) * K.binary_kelly(p_, o_))
        )
        < 1e-12
        for p_, o_ in grid
    ),
)
holds(
    "a small edge is not enough: p = 0.93, o = 1.1 has edge 0.023 but f_c is 8% short of 2f*",
    abs(0.93 * 1.1 - 1 - 0.023) < 1e-9
    and 1 - K.coin_critical_at_odds(0.93, 1.1) / (2 * K.binary_kelly(0.93, 1.1)) > 0.07,
)
print(f"{sum(rows)}/{len(rows)} prose numbers check out")
