"""Recompute every number the three-ways post writes by hand, and confirm the post says it.

say(): a computed value against the number the prose quotes.
appears(): the quoted text is in the post, so the checker and the prose cannot drift apart.
"""

import math
import re
from pathlib import Path

import numpy as np
from favgames import rbridge
from scipy.stats import binom, norm

POST = (
    Path(__file__).resolve().parents[3] / "posts/gamblers-fortune-three-ways/index.qmd"
)
text = POST.read_text()
flat = re.sub(r"\s+", " ", text)
ln = math.log
rows = []


def say(label, value, quoted, tol):
    ok = abs(value - quoted) <= tol
    rows.append(ok)
    print(f"{'ok  ' if ok else 'FAIL'} {label:<62} {value:.6g}  (prose {quoted})")


def holds(label, ok):
    rows.append(bool(ok))
    print(f"{'ok  ' if ok else 'FAIL'} {label}")


def appears(snippet):
    ok = re.sub(r"\s+", " ", snippet) in flat
    rows.append(ok)
    if not ok:
        print(f"FAIL not in the post: {snippet}")


p, o, f, n = 0.6, 2.0, 0.2, 500
q = 1 - p
mu = p * ln(1 + f) + q * ln(1 - f)
step = ln((1 + f) / (1 - f))
sigma = math.sqrt(p * q) * step
mean = (1 + f * (p - q)) ** n
second = (p * (1 + f) ** 2 + q * (1 - f) ** 2) ** n
heads = np.arange(n + 1)
chance = binom.pmf(heads, n, p)
log_end = n * ln(1 - f) + heads * step

# opening and setup
say("expected fortune 330 million times the start", mean / 1e6, 330, 5)
appears("the expected fortune is 330 million times the start")
say("typical gambler about 24,000 times the start", math.exp(n * mu), 24000, 500)
appears("holds about 24,000 times the start")
holds(
    "Kelly fraction (po - 1)/(o - 1) = 0.2 at o = 2",
    abs((p * o - 1) / (o - 1) - f) < 1e-12,
)
for h in (0, 1):
    say(
        f"V_k = (1 - f) + o f H_k at H={h}",
        h * (1 + (o - 1) * f) + (1 - h) * (1 - f),
        (1 - f) + o * f * h,
        1e-12,
    )
    say(
        f"W_k = log(1-f) + delta H_k at H={h}",
        h * ln(1 + (o - 1) * f) + (1 - h) * ln(1 - f),
        ln(1 - f) + h * step,
        1e-12,
    )
    say(
        f"(W_k - mu)/sigma = (H_k - p)/sqrt(pq) at H={h}",
        (ln(1 - f) + h * step - mu) / sigma,
        (h - p) / math.sqrt(p * q),
        1e-12,
    )
say("mu(0.2) = 0.0201", mu, 0.0201, 5e-5)
say("sigma(0.2) = 0.199", sigma, 0.199, 5e-4)
say("n mu = 10.07", n * mu, 10.07, 5e-3)
say("sigma sqrt(n) = 4.44", sigma * math.sqrt(n), 4.44, 5e-3)
say("E S_500 = 3.3e8 S_0", mean / 1e8, 3.3, 0.05)


# the best stake
def growth(p_, o_, f_):
    return p_ * ln(1 + (o_ - 1) * f_) + (1 - p_) * ln(1 - f_)


def kelly(p_, o_):
    return max(0.0, (p_ * o_ - 1) / (o_ - 1))


say("0.6^500 about 1e-111", math.log10(0.6**500), -111, 0.5)
appears("they still have money with chance $0.6^{500}$, about $10^{-111}$")
fs = np.linspace(0, 0.99, 99001)
for p_, o_, f_q, mu_q in ((0.6, 2.0, 0.2, 0.0201), (0.4, 3.0, 0.1, 0.0097)):
    say(f"edge at p={p_}, o={o_} is 0.2", p_ * o_ - 1, 0.2, 1e-12)
    say(f"Kelly fraction at p={p_}, o={o_}", kelly(p_, o_), f_q, 1e-12)
    say(f"best growth rate at p={p_}, o={o_}", growth(p_, o_, f_q), mu_q, 5e-5)
    best_f = fs[np.argmax(p_ * np.log1p((o_ - 1) * fs) + (1 - p_) * np.log1p(-fs))]
    holds(
        f"a grid search for the best stake finds the Kelly fraction at p={p_}, o={o_}",
        abs(best_f - f_q) < 2e-5,
    )
    pi = 1 / o_
    say(
        f"best growth = KL divergence at p={p_}, o={o_}",
        growth(p_, o_, f_q),
        p_ * ln(p_ / pi) + (1 - p_) * ln((1 - p_) / (1 - pi)),
        1e-12,
    )
    say(f"heads factor p o at p={p_}", 1 + (o_ - 1) * f_q, p_ * o_, 1e-12)
    say(f"tails factor q o/(o - 1) at p={p_}", 1 - f_q, (1 - p_) * o_ / (o_ - 1), 1e-12)
    say(
        f"E V_k = 1 + f(po - 1) at p={p_}",
        (1 - f_q) + o_ * f_q * p_,
        1 + f_q * (p_ * o_ - 1),
        1e-12,
    )
holds("0.0097 is under half of 0.0201", growth(0.4, 3, 0.1) < 0.5 * growth(0.6, 2, 0.2))
holds(
    "a negative edge: mu only falls (p=0.45, o=1)",
    np.all(np.diff(0.45 * np.log1p(fs) + 0.55 * np.log1p(-fs)) < 0),
)
appears("| mean of one log factor | $\\mu(f)$ | 0.0201 |")
appears("| standard deviation of $\\log(S_n/S_0)$ | $\\sigma(f)\\sqrt{n}$ | 4.44 |")

# exact distribution
say("behind exactly when l < 275.2", -n * ln(1 - f) / step, 275.2, 0.05)
say("275 heads leave the gambler 7% down", 1 - math.exp(log_end[275]), 0.07, 0.005)
say("276 heads leave them 40% up", math.exp(log_end[276]) - 1, 0.40, 0.005)
behind = chance[log_end < 0].sum()
say("P(behind) = 0.0130", behind, 0.0130, 5e-5)
holds("median number of heads is 300", chance[:300].sum() < 0.5 <= chance[:301].sum())
say("1.2^300 0.8^200 = e^{500 mu} = 23,571", 1.2**300 * 0.8**200, 23571, 1)
say("each head adds log 1.5 = 0.41", step, 0.41, 5e-3)
say("largest single chance, 300 heads, 0.036", chance.max(), 0.036, 5e-4)
holds("the largest chance is at 300 heads", chance.argmax() == 300)
below_mean = chance[log_end < ln(mean)].sum()
say("98.5% of gamblers end below the mean", below_mean, 0.985, 5e-4)
appears("above the fortune of 98.5% of gamblers")

# simulation: the post's own code, both languages
rng = np.random.default_rng(1961)
N = 100_000
lg = np.zeros(N)
for _ in range(n):
    lg += np.where(rng.random(N) < p, ln(1 + f), ln(1 - f))
mc_behind = np.mean(lg < 0)
se = math.sqrt(mc_behind * (1 - mc_behind) / N)
say("Python share 0.0125", mc_behind, 0.0125, 5e-5)
say("standard error 0.0004", se, 0.0004, 5e-5)
say("Python average 1.87e8", np.mean(np.exp(lg)) / 1e8, 1.87, 0.005)
say(
    "Python estimate 1.5 standard errors below exact (inline)",
    (behind - mc_behind) / se,
    1.5,
    0.05,
)
r_out = rbridge.run(
    "p <- 0.6; f <- 0.2; n <- 500; N <- 100000; set.seed(1961)\n"
    "lg <- numeric(N)\n"
    "for (k in 1:n) { heads <- runif(N) < p; lg <- lg + ifelse(heads, log(1 + f), log(1 - f)) }\n"
    "b <- mean(lg < 0)\n"
    "cat(b, sqrt(b * (1 - b) / N), mean(exp(lg)))\n"
)
r_behind, r_se, r_mean = map(float, r_out.split())
say("R share 0.0126", r_behind, 0.0126, 5e-5)
say("R standard error 0.0004", r_se, 0.0004, 5e-5)
say("R average 1.74e8", r_mean / 1e8, 1.74, 0.005)
appears("0.0126 ± 0.0004 in R, against the exact 0.0130")
appears(
    "$1.87 \\times 10^8$ and $1.74 \\times 10^8$ times the start, against the exact $3.29 \\times 10^8$"
)
say("exact mean 3.29e8", mean / 1e8, 3.29, 0.005)
say(
    "DKW t = sqrt(log 40/(2N)) = 0.0043",
    math.sqrt(math.log(40) / (2 * N)),
    0.0043,
    5e-5,
)
say(
    "DKW: 2 e^{-2 N t^2} = 0.05 at that t",
    2 * math.exp(-2 * N * (math.log(40) / (2 * N))),
    0.05,
    1e-12,
)

# the simulated mean
contrib = chance * np.exp(log_end) / mean
holds(
    "half the mean from 346 heads or more",
    contrib[346:].sum() >= 0.5 > contrib[347:].sum(),
)
say("346 heads is 4.2 sd above 300", (346 - n * p) / math.sqrt(n * p * q), 4.2, 0.01)
tail346 = chance[346:].sum()
say("chance of 346+ is 1.2e-5", tail346 / 1e-5, 1.2, 0.05)
say("about one gambler in 81,000", 1 / tail346, 81000, 600)
say("one or two among 100,000 (expected count)", N * tail346, 1.24, 0.01)
sd_ratio = math.sqrt(second / mean**2 - 1)
say("standard deviation 6,100 times the mean", sd_ratio, 6100, 50)
say("19 times the mean at N = 100,000", sd_ratio / math.sqrt(N), 19, 0.5)
contrib2 = chance * np.exp(2 * log_end) / second
holds(
    "half of E S^2 from 386 heads or more",
    contrib2[386:].sum() >= 0.5 > contrib2[387:].sum(),
)
say("chance of 386+ is 3e-16", chance[386:].sum() / 1e-16, 3, 0.2)
fort = np.exp(log_end)
for seed in (2026, 1, 2, 3):
    r = np.random.default_rng(seed)
    small = r.multinomial(10**5, chance, size=4000) @ fort / 10**5 / mean
    big = r.multinomial(10**9, chance, size=4000) @ fort / 10**9 / mean
    holds(
        f"seed {seed}: typical 1e5 average about two thirds ({np.median(small):.3f})",
        0.6 < np.median(small) < 0.7,
    )
    holds(
        f"seed {seed}: most 1e5 averages low ({np.mean(small < 1):.3f})",
        0.75 < np.mean(small < 1) < 0.85,
    )
    holds(
        f"seed {seed}: 1e9 lands within 10% reliably ({np.mean(abs(big - 1) < 0.1):.3f})",
        np.mean(abs(big - 1) < 0.1) > 0.93,
    )

# the normal curve
z = n * mu / (sigma * math.sqrt(n))
say("Phi(-10.07/4.44) = 0.0117", norm.cdf(-z), 0.0117, 5e-5)
say("10.07/4.44 as printed", 10.07 / 4.44, z, 5e-3)
appears("\\Phi(-10.07/4.44) = 0.0117")
say("normal 0.0117 is 10% short of 0.0130", 1 - norm.cdf(-z) / behind, 0.10, 0.005)
lognormal_mean = math.exp(n * mu + n * sigma**2 / 2)
say("lognormal mean 4.5e8", lognormal_mean / 1e8, 4.5, 0.05)
say("38% above the true mean", lognormal_mean / mean - 1, 0.38, 0.005)
appears("is 38% above the true")

# error bounds
rho = (p**2 + q**2) / math.sqrt(p * q)
say("rho = (pq^3 + qp^3)/(pq)^1.5", (p * q**3 + q * p**3) / (p * q) ** 1.5, rho, 1e-12)
say("rho = 1.061", rho, 1.061, 5e-4)
say("Wasserstein bound 0.047 at n = 500", rho / math.sqrt(n), 0.047, 5e-4)
x = (heads - n * p) / math.sqrt(n * p * q)
F = np.cumsum(chance)
g = np.linspace(-12, 12, 2_400_001)
Fg = np.concatenate([[0.0], F])[np.searchsorted(x, g, side="right")]
w1 = np.trapezoid(np.abs(Fg - norm.cdf(g)), g)
say("exact Wasserstein distance 0.023", w1, 0.023, 5e-4)
say(
    "a quarter of the spacing 1/sqrt(npq) is 0.023",
    1 / (4 * math.sqrt(n * p * q)),
    0.023,
    5e-4,
)
say("C rho = 0.504", 0.4748 * rho, 0.504, 5e-4)
say("Berry-Esseen 0.050 after 100", 0.4748 * rho / 10, 0.050, 5e-4)
say("Berry-Esseen 0.023 after 500", 0.4748 * rho / math.sqrt(n), 0.023, 5e-4)
Phi = norm.cdf(log_end, n * mu, sigma * math.sqrt(n))
gap = max(np.abs(F - Phi).max(), np.abs(F - chance - Phi).max())
say("largest gap 0.019 (inline)", gap, 0.019, 5e-4)
holds("largest gap inside the bound", gap < 0.4748 * rho / math.sqrt(n))
holds("gap at least half the largest jump", gap >= chance.max() / 2)
counts = np.rint((lg - n * ln(1 - f)) / step).astype(int)
sim_gap = np.abs(np.cumsum(np.bincount(counts, minlength=n + 1) / N) - F).max()
say("simulation's largest error 0.0021 (inline)", sim_gap, 0.0021, 5e-5)
holds("inside the DKW 0.0043", sim_gap < 0.0043)
holds(
    "346+ chance under a thousandth of the bound",
    tail346 < 0.001 * 0.4748 * rho / math.sqrt(n),
)
appears("Berry–Esseen bound, ±0.023")

# bets that change from toss to toss
for p_, o_, up_q, down_q in ((0.6, 2.0, 1.2, 0.8), (0.4, 3.0, 1.2, 0.9)):
    say(f"heads factor at p={p_}, o={o_}", 1 + (o_ - 1) * kelly(p_, o_), up_q, 1e-12)
    say(f"tails factor at p={p_}, o={o_}", 1 - kelly(p_, o_), down_q, 1e-12)
appears("250 tosses of each")
appears("the $251 \\times 251$ pairs")
appears("against 0.023 for one bet")
appears("against 0.036 for one bet")
say("one-bet Berry-Esseen bound 0.023", 0.4748 * rho / math.sqrt(n), 0.023, 5e-4)
say("largest single chance with one bet 0.036", chance.max(), 0.036, 5e-4)
kinds = [
    (p_, ln(1 + (o_ - 1) * kelly(p_, o_)), ln(1 - kelly(p_, o_)))
    for p_, o_ in ((0.6, 2.0), (0.4, 3.0))
]
c = np.arange(251)
(p1, h1, t1), (p2, h2, t2) = kinds
log_pair = (c * h1 + (250 - c) * t1)[:, None] + (c * h2 + (250 - c) * t2)[None, :]
chance_pair = np.outer(binom.pmf(c, 250, p1), binom.pmf(c, 250, p2))
exact_mix = chance_pair[log_pair < 0].sum()
deltas = [h_ - t_ for _, h_, t_ in kinds]
var_mix = 250 * sum(k[0] * (1 - k[0]) * d**2 for k, d in zip(kinds, deltas))
cube_mix = 250 * sum(
    k[0] * (1 - k[0]) * (k[0] ** 2 + (1 - k[0]) ** 2) * d**3
    for k, d in zip(kinds, deltas)
)
bound_mix = 0.56 * cube_mix / var_mix**1.5
holds(
    "the bound is at most 0.56 max delta / sd",
    bound_mix <= 0.56 * max(deltas) / math.sqrt(var_mix),
)
holds(
    "the two-bet bound is above the one-bet bound",
    bound_mix > 0.4748 * rho / math.sqrt(n),
)
holds(
    "no two pairs of counts share a fortune",
    len(np.unique(np.round(log_pair, 9))) == 251 * 251,
)
holds(
    "with two bets the largest single chance is far below 0.036",
    chance_pair.max() < 0.1 * 0.036,
)
order = np.argsort(log_pair, axis=None)
atoms = chance_pair.ravel()[order]
mean_mix = 250 * sum(k[0] * k[1] + (1 - k[0]) * k[2] for k in kinds)
Phi_mix = norm.cdf(log_pair.ravel()[order], mean_mix, math.sqrt(var_mix))
gap_mix = max(
    np.abs(np.cumsum(atoms) - Phi_mix).max(),
    np.abs(np.cumsum(atoms) - atoms - Phi_mix).max(),
)
holds(
    f"the two-bet gap ({gap_mix:.4f}) is under a fifth of the one-bet gap",
    gap_mix < 0.2 * gap,
)
bracket = []
for rounding in (np.ceil, np.floor):
    dist, lowest = np.array([1.0]), 0
    for k in range(500):
        p_, h_, t_ = kinds[k % 2]
        up, down = int(rounding(h_ / 1e-4)), int(rounding(t_ / 1e-4))
        new = np.zeros(len(dist) + up - down)
        new[: len(dist)] += (1 - p_) * dist
        new[up - down :] += p_ * dist
        dist, lowest = new, lowest + down
    bracket.append(dist[lowest + np.arange(len(dist)) < 0].sum())
holds(
    f"the grid bracket [{bracket[0]:.4f}, {bracket[1]:.4f}] holds the exact {exact_mix:.4f}",
    bracket[0] <= exact_mix <= bracket[1],
)


# the comparison table quotes the same three errors
# in practice
def behind_after(length):
    k_ = np.arange(length + 1)
    return binom.pmf(k_, length, p)[
        k_ * ln(1 + (o - 1) * f) + (length - k_) * ln(1 - f) < 0
    ].sum()


lows = [
    1 - norm.cdf(-math.sqrt(m_) * mu / sigma) / behind_after(m_)
    for m_ in (100, 500, 1000)
]
say("normal approximation at most 13% low", max(lows) * 100, 13, 0.5)
say("normal approximation at least 9% low", min(lows) * 100, 9, 0.5)
appears("low at all three lengths")
say(
    "plan: (1.645 sigma / mu)^2 rounds up to 264",
    math.ceil((1.645 * sigma / mu) ** 2),
    264,
    0,
)
appears("$\\sqrt{n}\\,\\mu(f)/\\sigma(f) \\ge 1.645$, or $n \\ge 264$ tosses")
runs = np.array([behind_after(m_) for m_ in range(1, 601)])
say("exact chance first at or below 5%", int(np.argmax(runs <= 0.05)) + 1, 254, 0)
say(
    "last length with the exact chance above 5%",
    int(np.nonzero(runs > 0.05)[0][-1]) + 1,
    280,
    0,
)
appears(
    "first drops to 5% at 254 tosses, but it climbs back above 5% at some lengths up to 280"
)
appears("It computes $(n/2 + 1)^2$ pairs")

# accuracy: the hand-typed numbers and claims
holds(
    "the exact count's rounding is far below the quoted digits",
    abs(binom.cdf(275, n, p) - behind) < 1e-12,
)
say("n eta = 0.05 for the two bets in turn", 500 * 1e-4, 0.05, 1e-12)
appears("where $n\\eta = 0.05$")
appears("a grid of spacing $\\eta$, here 0.0001")
sd_count = math.sqrt(100_000 * behind * (1 - behind))
within = binom.cdf(
    math.floor(100_000 * behind + 2 * sd_count), 100_000, behind
) - binom.cdf(math.ceil(100_000 * behind - 2 * sd_count) - 1, 100_000, behind)
say("about 95% of simulations within two standard errors", within, 0.95, 0.01)
appears("about 95% of simulations land within two standard errors")
holds("DKW at 95% confidence is the log 40 of the code", abs(2 / 40 - 0.05) < 1e-12)


def grid_end(spacing, rounding):
    dist, lowest = np.array([1.0]), 0
    for k in range(500):
        p_, h_, t_ = kinds[k % 2]
        up, down = int(rounding(h_ / spacing)), int(rounding(t_ / spacing))
        new = np.zeros(len(dist) + up - down)
        new[: len(dist)] += (1 - p_) * dist
        new[up - down :] += p_ * dist
        dist, lowest = new, lowest + down
    return dist[lowest + np.arange(len(dist)) < 0].sum(), len(dist)


coarse = [grid_end(1e-3, r) for r in (np.ceil, np.floor)]
fine = [grid_end(5e-4, r) for r in (np.ceil, np.floor)]
say(
    "halving eta doubles the grid's points",
    fine[0][1] / coarse[0][1],
    2,
    0.01,
)


def pair_bracket(eta):
    """The two-bet bracket's width, from every pair's rounded log fortune: instant at any eta."""
    c_, ends = np.arange(251), []
    for way in (np.floor, np.ceil):
        s = [int(way(x / eta)) for x in (*kinds[0][1:], *kinds[1][1:])]
        total = (c_ * s[0] + (250 - c_) * s[1])[:, None] + (
            c_ * s[2] + (250 - c_) * s[3]
        )[None, :]
        ends.append(chance_pair[total < 0].sum())
    return ends[0] - ends[1]


def many_bets_bracket(eta, seed):
    """The bracket's width for 500 bets, no two alike, counted on the grid."""
    r_ = np.random.default_rng(seed)
    p_ = r_.uniform(0.35, 0.65, 500)
    o_ = (1 + r_.uniform(0.05, 0.25, 500)) / p_
    f_ = (p_ * o_ - 1) / (o_ - 1)
    ends = []
    for way in (np.floor, np.ceil):
        dist, lowest = np.array([1.0]), 0
        for a, h_, t_ in zip(
            p_, np.log(1 + (o_ - 1) * f_), np.log(1 - f_), strict=True
        ):
            up, down = int(way(h_ / eta)), int(way(t_ / eta))
            new = np.zeros(len(dist) + up - down)
            new[: len(dist)] += (1 - a) * dist
            new[up - down :] += a * dist
            dist, lowest = new, lowest + down
        ends.append(dist[lowest + np.arange(len(dist)) < 0].sum())
    return ends[0] - ends[1]


for seed in (1, 2, 3):
    say(
        f"many different bets (set {seed}): halving eta halves the bracket",
        many_bets_bracket(8e-4, seed) / many_bets_bracket(1.6e-3, seed),
        0.5,
        0.005,
    )
band = chance_pair[np.abs(log_pair) < 0.05].sum()
holds(
    f"the bracket's width {bracket[1] - bracket[0]:.4f} is within its bound {band:.4f}",
    bracket[1] - bracket[0] <= band,
)
small = 0.013
holds(
    "a chance ten times smaller takes about ten times the gamblers",
    abs(((1 - small / 10) / (small / 10)) / ((1 - small) / small) - 10) < 0.2,
)
appears("Four times the gamblers halve it")
appears("With many different bets, halving $\\eta$ halves the bracket.")
halvings = [
    pair_bracket(e / 2) / pair_bracket(e) for e in np.geomspace(2e-5, 1e-3, 200)
]
holds(
    f"two kinds of bet: halving eta leaves {min(halvings):.2f} to {max(halvings):.2f} of the bracket, so it is uneven",
    min(halvings) < 0.3 and max(halvings) > 0.8,
)
appears("the bracket narrows in uneven steps")
miss_1000 = abs(norm.cdf(-math.sqrt(1000) * mu / sigma) - behind_after(1000))
runs_ = np.arange(100_001)
say(
    "the simulation is the closer in 55% of runs at 1,000 tosses",
    binom.pmf(runs_, 100_000, behind_after(1000))[
        np.abs(runs_ / 100_000 - behind_after(1000)) < miss_1000
    ].sum(),
    0.55,
    0.005,
)
appears("a single simulation is still the closer of the two in")
say("terms with two kinds of bet after 500 tosses", 500 / 2 + 1, 251, 0)
say("terms with four kinds, in millions", (500 / 4 + 1) ** 3 / 1e6, 2, 0.05)
say("terms with five kinds, in millions", (500 / 5 + 1) ** 4 / 1e6, 100, 5)
appears(
    "251 terms with two kinds of bet, about 2 million with four and about 100 million with five"
)


def jumps_share(length):
    """The share of the normal approximation's miss that a half-step correction removes."""
    edge = -length * ln(1 - f) / step  # ending behind means fewer heads than this
    sd = math.sqrt(length * p * q)
    plain = norm.cdf((edge - length * p) / sd)
    half_step = norm.cdf((math.ceil(edge) - 0.5 - length * p) / sd)
    return (half_step - plain) / (behind_after(length) - plain)


holds(
    f"at 100 tosses almost all of the miss is the jumps ({jumps_share(100):.2f})",
    abs(jumps_share(100) - 1) < 0.1,
)
say("at 1,000 tosses the jumps explain about a third", jumps_share(1000), 1 / 3, 0.05)
appears("the jumps explain only about a third")
appears("about one gambler in")
holds(
    "the simulation's standard error is below the normal approximation's error at 100 and 500 tosses, not at 1,000",
    all(
        math.sqrt(behind_after(m_) * (1 - behind_after(m_)) / 100_000)
        < abs(norm.cdf(-math.sqrt(m_) * mu / sigma) - behind_after(m_))
        for m_ in (100, 500)
    )
    and math.sqrt(behind_after(1000) * (1 - behind_after(1000)) / 100_000)
    > abs(norm.cdf(-math.sqrt(1000) * mu / sigma) - behind_after(1000)),
)
appears(
    "the standard error of 100,000 gamblers is larger than the normal approximation's error"
)
holds(
    "the bound passes the chance itself between 100 and 500 tosses",
    0.4748 * rho / 10 < behind_after(100)
    and 0.4748 * rho / math.sqrt(500) > behind_after(500),
)
closer = [
    ln_
    for ln_ in text.splitlines()
    if ln_ and all(w.endswith(".") and w[0].isupper() for w in ln_.split())
]
holds(
    f"one-word closer of 8 to 12 words ({len(closer[-1].split()) if closer else 0})",
    closer and 8 <= len(closer[-1].split()) <= 12,
)
print(f"{sum(rows)}/{len(rows)} prose numbers check out")
