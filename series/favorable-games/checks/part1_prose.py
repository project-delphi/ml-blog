"""Recompute every number Part 1's prose, tables and captions write by hand.

The lab's numbers are checked by widgets/check_part1.mjs. The race and the general game left
Part 1 on 2026-12-18; checks/seed_race.py covers the note that holds them.
"""

import math
import random
import re
from pathlib import Path

import numpy as np
from favgames import kelly as K
from favgames import ride
from prosecheck import REPO, Checker
from scipy.stats import binom

# Part 1 is six pages. A number may stand on any of them.
PAGES = (
    "favorable-games-wealthy-friend",
    "favorable-games-growth-rate",
    "favorable-games-stake-your-edge",
    "favorable-games-growth-beats-luck",
    "favorable-games-the-ride",
    "favorable-games-press-play",
)
POSTS = [
    Path(__file__).resolve().parents[3] / "posts" / slug / "index.qmd" for slug in PAGES
]
TEXT = re.sub(r"\s+", " ", " ".join(post.read_text() for post in POSTS))
ln = math.log
rows = []


def say(text, value, quoted, tol):
    ok = abs(value - quoted) <= tol
    rows.append(ok)
    print(f"{'ok  ' if ok else 'FAIL'} {text:<62} {value:.7g}  (prose {quoted})")


def holds(text, ok):
    rows.append(bool(ok))
    print(f"{'ok  ' if ok else 'FAIL'} {text}")


def appears(snippet):
    ok = re.sub(r"\s+", " ", snippet) in TEXT
    rows.append(ok)
    print(f"{'ok  ' if ok else 'FAIL'} in the post: {snippet[:76]}")


p, q = 0.6, 0.4


def mu(f, p=0.6):
    return float(K.coin_growth(f, p))


def middle(f, heads=60, tails=40):
    return (1 + f) ** heads * (1 - f) ** tails


# --- the opening ---------------------------------------------------------------------------------
say("10% of $1.10 is 11 cents", 0.1 * 1.1, 0.11, 1e-12)
say("10% of $0.90 is 9 cents", 0.1 * 0.9, 0.09, 1e-12)

# --- betting everything --------------------------------------------------------------------------
for k, (left, each, room, average) in enumerate(
    (
        (1000, 1, 1000, 1.00),
        (600, 2, 1200, 1.20),
        (360, 4, 1440, 1.44),
        (216, 8, 1728, 1.73),
    )
):
    say(f"toss {k}: gamblers left", 1000 * p**k, left, 1e-9)
    say(f"toss {k}: each holds", 2**k, each, 0)
    say(f"toss {k}: money in the room", 1000 * p**k * 2**k, room, 1e-9)
    say(f"toss {k}: average per gambler", 1.2**k, average, 0.005)
say("1.2^10 = 6.19", 1.2**10, 6.19, 0.005)
say("about 6 of the 1,000 left after ten tosses", 1000 * p**10, 6, 0.5)
say("the other 994", 1000 - round(1000 * p**10), 994, 0)
say("2^10 = 1,024", 2**10, 1024, 0)
say("0.6^3 = 0.216", p**3, 0.216, 1e-12)
say("8 x 0.216 + 0 x 0.784 = 1.728", 8 * 0.216 + 0 * 0.784, 1.728, 1e-12)
say("0.6^100 in units of 10^-23", p**100 / 1e-23, 6.5, 0.05)
holds(
    "0.6^100 is a decimal point, 22 zeros, then 65",
    f"{p**100:.25f}".startswith("0." + "0" * 22 + "65"),
)
say("640 of 1,000 broke after two tosses", 1000 * (1 - p**2), 640, 1e-9)

# --- five tosses at 10% --------------------------------------------------------------------------
money = 1.0
for toss, (factor, quoted) in enumerate(
    ((1.1, 1.100), (0.9, 0.990), (0.9, 0.891), (1.1, 0.980), (0.9, 0.882)), start=1
):
    money *= factor
    say(f"money after toss {toss}", money, quoted, 5e-4)
say("1.1^2 x 0.9^3", 1.1**2 * 0.9**3, 0.882, 5e-4)
holds(
    "no stake beats betting everything on the average: the mean factor is 1 + 0.2 f",
    all(
        abs((p * (1 + f) + q * (1 - f)) - (1 + 0.2 * f)) < 1e-12
        for f in np.arange(0, 1.01, 0.1)
    ),
)

# --- the middle of the crowd -----------------------------------------------------------------------
heads = binom(100, p)
below, at, above = (
    1000 * heads.cdf(59),
    1000 * heads.pmf(60),
    1000 * heads.sf(60),
)
say("fewer than 60 heads, of 1,000", below, 457, 0.5)
say("exactly 60", at, 81, 0.5)
say("more than 60", above, 462, 0.5)
say("... they add up to", 457 + 81 + 462, 1000, 0)
holds("numbers 458 to 538 have 60 heads, and 500 is one of them", 457 < 500 <= 457 + 81)
say("1.1^60 x 0.9^40", middle(0.1), 4.50, 0.005)
for h, quoted in (
    (45, 0.22),
    (50, 0.61),
    (55, 1.65),
    (65, 12.27),
    (70, 33.48),
    (75, 91.31),
):
    say(f"fig-heads: {h} heads are worth", middle(0.1, h, 100 - h), quoted, 0.005)
for f, quoted in (
    (0.0, 1.00),
    (0.1, 4.50),
    (0.2, 7.49),
    (0.3, 4.37),
    (0.4, 0.78),
    (0.5, 0.03),
):
    say(f"the code's line for {f:.0%}", middle(f), quoted, 0.005)

# --- growth per toss ---------------------------------------------------------------------------------
say("1.1^6 x 0.9^4", middle(0.1, 6, 4), 1.1623, 5e-5)
say("... its tenth root", middle(0.1, 6, 4) ** 0.1, 1.0152, 5e-5)
say("log 1.1", ln(1.1), 0.09531, 5e-6)
say("log 0.9", ln(0.9), -0.10536, 5e-6)
total = 0.0
for toss, (factor, quoted) in enumerate(
    (
        (1.1, 0.09531),
        (0.9, -0.01005),
        (0.9, -0.11541),
        (1.1, -0.02010),
        (0.9, -0.12546),
    ),
    start=1,
):
    total += ln(factor)
    say(f"total of the logs after toss {toss}", total, quoted, 5.1e-6)
say("e^-0.12546", math.exp(-0.12546), 0.882, 5e-4)
say("-0.12546/5", -0.12546 / 5, -0.02509, 5e-6)
say("e^0.01504", math.exp(0.01504), 1.0152, 5e-5)
say("0.6 x 0.09531 - 0.4 x 0.10536", 0.6 * 0.09531 - 0.4 * 0.10536, 0.01504, 5e-6)
say("the growth rate of 10%", mu(0.1), 0.01504, 5e-6)
many = binom(10_000, p)
holds(
    f"in 10,000 tosses, 58% to 62% heads is nearly certain ({many.cdf(6200) - many.cdf(5799):.5f})",
    many.cdf(6200) - many.cdf(5799) > 0.9999,
)
ten = binom(10, p)
holds(
    f"in ten tosses 40% or 80% heads is common ({ten.pmf(4):.2f}, {ten.pmf(8):.2f})",
    ten.pmf(4) > 0.1 and ten.pmf(8) > 0.1,
)
# the settling program, as the post prints it
seed = int(
    re.search(
        r"random\.seed\((\d+)\)\nheads, total", "\n".join(p.read_text() for p in POSTS)
    ).group(1)
)
rng = random.Random(seed)
count, total, share = 0, 0.0, {}
for n in range(1, 100_001):
    head = rng.random() < 0.6
    count, total = count + head, total + ln(1.1 if head else 0.9)
    if n in (10, 100, 1_000, 10_000, 100_000):
        share[n] = count / n
        print(f"     settling: {n:>7,} tosses {count / n:6.2%} heads, {total / n:+.4f}")
gaps = [abs(v - 0.6) for v in share.values()]
holds("the share of heads jumps about at first", gaps[0] > 0.05)
holds(
    "... and closes in: each line is nearer 60% than the one before",
    gaps == sorted(gaps, reverse=True),
)
say("the last average step", total / 100_000, 0.0150, 5e-4)
say("mean factor at 10%", 1.1 * 0.6 + 0.9 * 0.4, 1.02, 1e-12)
say("1.1 x 0.9", 1.1 * 0.9, 0.99, 1e-12)
say("a pair costs 1%, so half a percent per toss", 1 - (1.1 * 0.9) ** 0.5, 0.005, 5e-5)
say("... the gap between 2% and 1.5%", 1.02 - math.exp(mu(0.1)), 0.005, 5e-4)
say("e^(100 x 0.01504)", math.exp(1.504), 4.50, 0.005)
say("e^15.04 in millions", math.exp(15.04) / 1e6, 3.4, 0.05)
say("1.1^600 x 0.9^400 in millions", middle(0.1, 600, 400) / 1e6, 3.4, 0.05)

# --- the best stake ------------------------------------------------------------------------------------
say("p - q", p - q, 0.2, 1e-12)
say("the solver agrees", float(K.coin_kelly(p)), 0.2, 1e-12)
say("slope at 0.5: 0.6/1.5 - 0.4/0.5", 0.6 / 1.5 - 0.4 / 0.5, -0.4, 1e-12)
say("0.6 log 1.2", 0.6 * ln(1.2), 0.1094, 5e-5)
say("0.4 log 0.8", 0.4 * ln(0.8), -0.0893, 5e-5)
say("0.1094 - 0.0893 (as printed)", 0.1094 - 0.0893, 0.0201, 1e-9)
say("the best growth rate", mu(0.2), 0.0201, 5e-5)
say("tosses to double", ln(2) / mu(0.2), 34, 0.5)
say("0.693/0.0201 (as printed)", 0.693 / 0.0201, 34, 0.5)
say("growth at 10%", mu(0.1), 0.0150, 5e-5)
say("growth at 30%", mu(0.3), 0.0147, 5e-5)
holds(
    "each gives up about a quarter of the best rate",
    all(0.24 < 1 - mu(f) / mu(0.2) < 0.27 for f in (0.1, 0.3)),
)

# --- the brink -------------------------------------------------------------------------------------------
fc = float(K.coin_critical(p))
say("the critical fraction", fc, 0.389, 5e-4)
say("... as a percentage", 100 * fc, 38.9, 0.05)
holds("39% is past it", 0.39 > fc)
say("one head and one tail at 50%", 1.5 * 0.5, 0.75, 1e-12)
say("six heads and four tails at 50%", middle(0.5, 6, 4), 0.71, 0.005)
holds(
    "at even money, doubling the best stake is always past the brink",
    all(
        mu(2 * (2 * x - 1), x) < 0
        for x in np.arange(0.501, 0.7496, 0.001)  # past 0.75 the double is over 100%
    ),
)
holds(
    "... and for a small edge the brink is almost exactly the double",
    all(abs(K.coin_critical(x) / (2 * (2 * x - 1)) - 1) < 0.002 for x in (0.505, 0.51)),
)

# --- try it yourself ---------------------------------------------------------------------------------------
say("70% coin: best stake", 0.7 - 0.3, 0.4, 1e-12)
say("1.4^7 x 0.6^3", 1.4**7 * 0.6**3, 2.28, 0.005)
say("0.7 log 1.8", 0.7 * ln(1.8), 0.41, 5e-3)
say("0.3 log 0.2", 0.3 * ln(0.2), -0.48, 5e-3)
say("0.41 - 0.48 (as printed)", 0.41 - 0.48, -0.07, 1e-9)
say("growth at 80%", mu(0.8, 0.7), -0.07, 5e-3)
say("1.8^7 x 0.2^3", 1.8**7 * 0.2**3, 0.49, 0.005)

# --- growth against luck --------------------------------------------------------------------------------------
say("sqrt(24)", math.sqrt(24), 4.9, 0.05)
say("1.2/0.8", 1.2 / 0.8, 1.5, 1e-12)
say("1.5^5", 1.5**5, 7.6, 0.05)
say("the gambler in the middle after 100 tosses", middle(0.2), 7.49, 0.005)
say("... to one decimal", middle(0.2), 7.5, 0.05)
say("55 heads: 7.5/7.6", middle(0.2, 55, 45), 0.99, 0.005)
say("7.5/7.6 (as printed)", 7.5 / 7.6, 0.99, 0.005)
say("after 500 tosses", middle(0.2, 300, 200), 23_600, 50)
say("sqrt(500 x 0.6 x 0.4)", math.sqrt(120), 11, 0.05)
say("1.5^11", 1.5**11, 86, 0.5)
say("11 heads too few after 500 tosses", middle(0.2, 289, 211), 270, 5)
say("23,600/86 (as printed)", 23_600 / 86, 270, 5)
in_band = [
    binom(n, p).cdf(math.floor(p * n + math.sqrt(n * p * q)))
    - binom(n, p).cdf(math.ceil(p * n - math.sqrt(n * p * q)) - 1)
    for n in range(50, 501)
]
holds(
    f"about two gamblers in three lie in the band ({min(in_band):.2f} to {max(in_band):.2f})",
    0.6 < min(in_band) and max(in_band) < 0.75,
)
table = {
    "H": (1, 0, 0.6, 0.6, 0.24, 0.490),
    "V": (1.2, 0.8, 1.04, 1.12, 0.0384, 0.196),
    "W": (ln(1.2), ln(0.8), 0.0201, 0.0399, 0.0395, 0.199),
}
for name, (a, b, mean_, square, variance, sd) in table.items():
    m, s = p * a + q * b, p * a * a + q * b * b
    say(f"{name}: mean", m, mean_, 5e-5)
    say(f"{name}: variance", s - m * m, variance, 5e-5)
    say(f"{name}: standard deviation", math.sqrt(s - m * m), sd, 5e-4)
say("W on heads", ln(1.2), 0.1823, 5e-5)
say("W on tails", ln(0.8), -0.2231, 5e-5)
say("what a head is worth in logs", ln(1.2) - ln(0.8), 0.4055, 5e-5)
say("log 1.5", ln(1.5), 0.4055, 5e-5)
say("0.490 x 0.4055", 0.490 * 0.4055, 0.199, 5e-4)
holds(
    "W = log(1 - f) + H [log(1 + f) - log(1 - f)] on heads and on tails",
    all(
        abs(ln(1 - f) + h * (ln(1 + f) - ln(1 - f)) - ln(1 + f if h else 1 - f)) < 1e-12
        for f in (0.1, 0.2, 0.7)
        for h in (0, 1)
    ),
)
sigma = math.sqrt(p * q) * (ln(1.2) - ln(0.8))
say("sigma(0.2) from the formula", sigma, 0.199, 5e-4)
holds("ten times the mean", 9.5 < sigma / mu(0.2) < 10.5)
say("growth and luck are level after", (sigma / mu(0.2)) ** 2, 97, 0.5)
say("(0.1986/0.02014)^2 (as printed)", (0.1986 / 0.02014) ** 2, 97, 0.5)
s51 = math.sqrt(0.51 * 0.49) * (ln(1.02) - ln(0.98))
say("51% coin: growth rate", mu(0.02, 0.51), 0.0002, 5e-6)
say("51% coin: sigma", s51, 0.02, 5e-4)
say("51% coin: level after", (s51 / mu(0.02, 0.51)) ** 2, 10_000, 100)
say("the edge is ten times smaller", 0.2 / 0.02, 10, 1e-9)
say(
    "... the wait a hundred times longer",
    (s51 / mu(0.02, 0.51)) ** 2 / (sigma / mu(0.2)) ** 2,
    100,
    4,
)
say(
    "chance of being behind after 500 tosses, %",
    100 * binom(500, p).cdf(275),
    1.3,
    0.05,
)
holds(
    "... 275 heads is behind and 276 is ahead",
    middle(0.2, 275, 225) < 1 < middle(0.2, 276, 224),
)

# --- random variables and their distributions (2026-12-19) ----------------------------------------------------------
say("tbl-dist: chance of three heads", 0.6**3, 0.216, 1e-9)
say("tbl-dist: chance of a tail in three", 1 - 0.6**3, 0.784, 1e-9)
say("mean of the all-in money after 3 tosses", 0 * 0.784 + 8 * 0.216, 1.728, 1e-9)
say("the crowd does the same sum", (216 * 8 + 784 * 0) / 1000, 1.728, 1e-9)
say("weight at $0 after ten tosses", 1 - 0.6**10, 0.994, 0.0005)
say("weight at $1,024 after ten tosses", 0.6**10, 0.006, 0.0005)
say("balance point after ten tosses", 1024 * 0.6**10, 6.19, 0.005)
say("two tosses: mean", 4 * 0.36, 1.44, 1e-9)
say("log of the mean factor", ln(1.02), 0.0198, 0.00005)
holds("the log of the mean is more than the mean of the log", ln(1.02) > mu(0.1))
say("tbl-spread: mean of the misses", 0.6 * 0.4 + 0.4 * (-0.6), 0, 1e-12)
say("variance of one toss", 0.6 * 0.4**2 + 0.4 * 0.6**2, 0.24, 1e-9)
say("sd of one toss", math.sqrt(0.24), 0.490, 0.0005)
say("sd of a fair toss", math.sqrt(0.25), 0.5, 1e-9)
say("sd of a 90% toss", math.sqrt(0.09), 0.3, 1e-9)
holds(
    "no coin has a larger sd than the fair one",
    all(x * (1 - x) <= 0.25 for x in np.arange(0, 1.001, 0.001)),
)
say("variance of the heads in 100 tosses", binom(100, p).var(), 24, 1e-9)
say("sd of the heads in 100 tosses", binom(100, p).std(), 4.9, 0.05)
say(
    "share with 56 to 64 heads, %",
    100 * (binom(100, p).cdf(64) - binom(100, p).cdf(55)),
    64,
    0.5,
)
two = binom(2, p)
for h, quoted in ((0, 0.16), (1, 0.48), (2, 0.36)):
    say(f"two tosses: chance of {h} heads", two.pmf(h), quoted, 1e-9)
say("two tosses: mean", two.mean(), 1.2, 1e-9)
say(
    "two tosses: variance by hand",
    0.16 * 1.44 + 0.48 * 0.04 + 0.36 * 0.64,
    0.48,
    1e-9,
)
say("two tosses: variance", two.var(), 0.48, 1e-9)
# tbl-rv, at f = 0.2 and n = 100
sd_w = math.sqrt(p * q) * (ln(1.2) - ln(0.8))
say("tbl-rv: mean of V", 1 + (p - q) * 0.2, 1.04, 1e-9)
say("tbl-rv: sd of V", 2 * 0.2 * math.sqrt(p * q), 0.196, 0.0005)
say(
    "tbl-rv: sd of V from its two values",
    math.sqrt(p * 1.2**2 + q * 0.8**2 - 1.04**2),
    0.196,
    0.0005,
)
say("tbl-rv: sd of W", sd_w, 0.199, 0.0005)
say(
    "tbl-rv: sd of W from its two values",
    math.sqrt(p * ln(1.2) ** 2 + q * ln(0.8) ** 2 - mu(0.2) ** 2),
    0.199,
    0.0005,
)
say("tbl-rv: sd of the average step", sd_w / 10, 0.0199, 0.00005)
say("tbl-rv: mean of the log of the fortune", 100 * mu(0.2), 2.01, 0.005)
say("tbl-rv: sd of the log of the fortune", 10 * sd_w, 1.99, 0.005)
heads = np.arange(101)
fortune = 1.2**heads * 0.8 ** (100 - heads)
chance = binom(100, p).pmf(heads)
mean_fortune = float((fortune * chance).sum())
say("tbl-rv: mean fortune", mean_fortune, 50.50, 0.006)
say(
    "tbl-rv: sd of the fortune",
    math.sqrt(float((fortune**2 * chance).sum()) - mean_fortune**2),
    285,
    0.5,
)
say("the middle gambler holds e^2.01", middle(0.2), 7.49, 0.005)
say(
    "gamblers in 100 below the mean fortune",
    100 * float(chance[fortune < mean_fortune].sum()),
    82,
    0.5,
)

# --- the close ----------------------------------------------------------------------------------------------------
holds(
    "a fair coin: every stake shrinks your money",
    all(mu(f, 0.5) < 0 for f in np.arange(0.01, 1, 0.01)),
)
say("slope of the curve at 0 is p - q", (mu(1e-7) - mu(0)) / 1e-7, 0.2, 1e-5)
for x in (0.51, 0.6, 0.9):
    holds(f"p = {x}: the best stake grows your money", mu(2 * x - 1, x) > 0)
appears("What to do?")
appears(
    "we soon begin to worry about how much of our available fortune to bet at every toss."
)

# --- the five pages: the sentences that each page added ----------------------------------------------------------
# Part 1.1, the exercise on the 70% coin
say("70% coin: gamblers left after three tosses", 1000 * 0.7**3, 343, 1e-9)
say("70% coin: money in the room", 1000 * 0.7**3 * 2**3, 2744, 1e-9)
say("70% coin: average per gambler", 1.4**3, 2.74, 0.005)
say("70% coin: mean of one gambler's money", 8 * 0.7**3 + 0 * (1 - 0.7**3), 2.744, 1e-9)
say("70% coin: chance of $0", 1 - 0.7**3, 0.657, 1e-9)
say(
    "70% coin: the middle gambler after ten tosses at 10%", 1.1**7 * 0.9**3, 1.42, 0.005
)
appears("so $1{,}000 \\times 0.7^3 = 343$ of them still hold money")
appears("so they hold $1.1^7 \\times 0.9^3 = 1.42$ dollars")
# Part 1.1, its three sentences
say("all in: the mean grows by 20% a toss", 2 * p - 1, 0.20, 1e-12)
appears(
    "the mean of your money grows by 20% at every toss, while the chance that you still hold any is only $0.6^n$ after $n$ tosses"
)

# Part 1.2, twenty gamblers settle. The cell asserts the same numbers when it draws them.
rng20 = np.random.default_rng(1961)
steps20 = np.where(rng20.random((20, 10_000)) < 0.6, ln(1.1), ln(0.9))
average20 = steps20.cumsum(axis=1) / np.arange(1, 10_001)
say(
    "twenty gamblers, 10 tosses: lowest average step",
    average20[:, 9].min(),
    -0.025,
    0.0005,
)
say(
    "twenty gamblers, 10 tosses: highest average step",
    average20[:, 9].max(),
    0.095,
    0.0005,
)
say("twenty gamblers, 10 tosses: behind so far", int((average20[:, 9] < 0).sum()), 8, 0)
say("twenty gamblers, 10,000 tosses: lowest", average20[:, -1].min(), 0.0125, 0.00005)
say("twenty gamblers, 10,000 tosses: highest", average20[:, -1].max(), 0.0169, 0.00005)
holds(
    "after 10,000 tosses the twenty lie on both sides of the growth rate",
    average20[:, -1].min() < mu(0.1) < average20[:, -1].max(),
)
appears(
    "their average steps lie anywhere between −0.025 and +0.095, and eight of the twenty have lost money so far"
)
appears("After 10,000 tosses all twenty lie between 0.0125 and 0.0169.")
say("the growth rate that the figure marks", mu(0.1), 0.0150, 0.00005)
# Part 1.2, the exercise on the 70% coin
say("70% coin at 10%: the head's part", 0.7 * ln(1.1), 0.0667, 0.00005)
say("70% coin at 10%: the tail's part", -0.3 * ln(0.9), 0.0316, 0.00005)
say("70% coin at 10%: growth rate", mu(0.1, 0.7), 0.0351, 0.00005)
say("70% coin at 10%: growth rate, one more digit", mu(0.1, 0.7), 0.03511, 0.000005)
say("70% coin at 10%: the middle gambler after 100 tosses", math.exp(3.511), 33.5, 0.05)
say(
    "70% coin at 10%: the same from the exact rate",
    math.exp(100 * mu(0.1, 0.7)),
    33.5,
    0.05,
)
say("70% coin at 50%: the mean factor", 0.7 * 1.5 + 0.3 * 0.5, 1.2, 1e-12)
say("70% coin at 50%: the head's part", 0.7 * ln(1.5), 0.2838, 0.00005)
say("70% coin at 50%: the tail's part", -0.3 * ln(0.5), 0.2079, 0.00005)
say("70% coin at 50%: growth rate", mu(0.5, 0.7), 0.0759, 0.00005)
say("70% coin at 50%: the middle gambler's factor", math.exp(0.0759), 1.079, 0.0005)
say(
    "70% coin at 50%: the same from the exact rate",
    math.exp(mu(0.5, 0.7)),
    1.079,
    0.0005,
)
appears("so the gambler in the middle holds $e^{3.511} = 33.5$ dollars")
appears("so the gambler in the middle gains 7.9% a toss, and not 20%")

# Part 1.3, its three sentences
say("the best stake on our coin", float(K.coin_kelly(p)), 0.20, 1e-12)
say("the growth rate at the top", mu(0.2), 0.0201, 0.00005)
say("tosses to double at the top", ln(2) / mu(0.2), 34, 0.5)
say("the brink", float(K.coin_critical(p)), 0.389, 0.0005)
holds(
    "mu* = p log 2p + q log 2q", abs(mu(0.2) - (p * ln(2 * p) + q * ln(2 * q))) < 1e-12
)
appears(
    "The growth rate is a hill, and its top is at your edge: the best stake is $f^* = p - q$, which is 20% on our coin."
)
appears(
    "So over a long game the gambler in the middle doubles their money about every 34 tosses."
)
appears("Past the brink $f_c$, which is 38.9% on our coin")

# Part 1.4, its three sentences and the exercise on the 70% coin
sigma_star = math.sqrt(p * q) * (ln(1.2) - ln(0.8))
say("growth and luck are level at the best stake", (sigma_star / mu(0.2)) ** 2, 97, 0.5)
appears("which is 97 at the best stake on our coin")
say("70% coin: mean heads in 100 tosses", 100 * 0.7, 70, 1e-9)
say("70% coin: variance of the heads", 100 * 0.7 * 0.3, 21, 1e-9)
say("70% coin: standard deviation of the heads", math.sqrt(21), 4.6, 0.05)
say("70% coin: the edge", 0.7 - 0.3, 0.40, 1e-12)
say("70% coin: one extra head", 1.4 / 0.6, 2.33, 0.005)
say("70% coin: growth rate at the edge", mu(0.4, 0.7), 0.0823, 0.00005)
say("70% coin: sqrt(pq)", math.sqrt(0.21), 0.458, 0.0005)
say("70% coin: log 1.4 - log 0.6", ln(1.4) - ln(0.6), 0.847, 0.0005)
sigma_70 = math.sqrt(0.21) * (ln(1.4) - ln(0.6))
say("70% coin: sigma", sigma_70, 0.388, 0.0005)
say("70% coin: sigma, from the two printed factors", 0.458 * 0.847, 0.388, 0.0005)
say(
    "70% coin: tosses until growth and luck are level",
    (sigma_70 / mu(0.4, 0.7)) ** 2,
    22,
    0.5,
)
say("70% coin: the same from the printed numbers", (0.388 / 0.0823) ** 2, 22, 0.5)
say("70% coin: the rule for small edges", 4 / 0.4**2, 25, 1e-9)
appears("Growth and luck are level after $(0.388/0.0823)^2 = 22$ tosses.")

# The sentences that the review of the five pages added (2026-12-20)
say("Part 1.3: a step of 0.0201 in the log", math.exp(0.0201), 1.0203, 0.00005)
say("Part 1.3: six heads and four tails at 20%", 1.2**6 * 0.8**4, 1.22, 0.005)
say("Part 1.3: a pair costs 4% at 20%", 1 - 1.2 * 0.8, 0.04, 1e-12)
say("Part 1.3: a pair costs 25% at 50%", 1 - 1.5 * 0.5, 0.25, 1e-12)
say("Part 1.3: the brink of the 70% coin", float(K.coin_critical(0.7)), 0.717, 0.0005)
holds(
    "Part 1.3: 80% is past the brink of the 70% coin", 0.8 > float(K.coin_critical(0.7))
)
holds(
    "Part 1.3: 39% is the brink to the nearest percent",
    round(100 * float(K.coin_critical(p))) == 39,
)
appears("The two extra heads more than pay for all four: $1.2^6 \\times 0.8^4 = 1.22$.")
appears("Two heads cannot pay for four of those: $1.5^6 \\times 0.5^4 = 0.71$.")
appears("$e^{0.0201} = 1.0203$")
say("Part 1.4: 60 heads and 40 tails at 20%", 1.2**60 * 0.8**40, 7.5, 0.05)
say(
    "Part 1.4: counts within 4.9 of 60, %",
    100 * float(binom.cdf(64, 100, p) - binom.cdf(55, 100, p)),
    64,
    0.5,
)
holds(
    "Part 1.4: 56 to 64 are the counts within 4.9 of 60",
    [h for h in range(101) if abs(h - 60) < 4.9] == list(range(56, 65)),
)


# behind after n tosses at the best stake: too few heads for the logs to add up to more than 0
def behind(n):
    return float(binom.cdf(math.ceil(-n * ln(0.8) / (ln(1.2) - ln(0.8))) - 1, n, p))


say("Part 1.4: behind at the level point, one in", 1 / behind(97), 6, 0.1)
say("Part 1.4: behind after 500 tosses, one in", 1 / behind(500), 77, 0.5)
say("Part 1.4: behind after 500 tosses, %", 100 * behind(500), 1.3, 0.05)
appears(
    "The band holds two gamblers in three, so about one in six is above it, and one in six is below it. That one is still behind where they started. After 500 tosses only one gambler in 77 is behind: the chance is about 1.3%."
)
appears("So $\\sigma(0.2; 0.6) = 0.490 \\times 0.4055 = 0.199$.")
holds(
    "Part 1.4: the usual luck of one toss is ten times its growth",
    9.5 < sigma / mu(0.2) < 10.5,
)
say("Part 1.5: the wait, 4 over the edge squared", 4 / 0.2**2, 100, 1e-9)
appears(
    "If you stake your edge, it takes about 4 divided by the square of your edge until growth is as big as luck. With an edge of 20% that is 100 tosses, and with an edge of 2% it is 10,000."
)
appears(
    "For an edge of 2% that is $4/0.02^2 = 10{,}000$ tosses. For our coin it is $4/0.2^2 = 100$, and the exact number is 97."
)
say("Part 1.5: the wait with an edge of 2%", 4 / 0.02**2, 10_000, 1e-6)

# Part 1.6: the table has the eight random variables that its opening counts
table_rows = re.findall(
    r"^\| \$[^|]*\| (\$\{|[^|]*P\()", POSTS[5].read_text(), flags=re.M
)
say("rows in the table of random variables", len(table_rows), 8, 0)
appears("The pages of Part 1 brought in eight random variables, one or two at a time")
for here, following in zip(POSTS, PAGES[1:]):
    holds(
        f"{here.parent.name} links to {following}",
        f"(../{following}/)" in here.read_text(),
    )


# --- the second pass: every amount as a function of n, and what it does as n grows ---------------


def share_ahead(f):
    """The share of heads above which a stake f ends ahead of its start."""
    return -ln(1 - f) / (ln(1 + f) - ln(1 - f))


def share_mean(f, p=0.6):
    """The share of heads from which a stake f reaches the mean."""
    return (ln(1 + (2 * p - 1) * f) - ln(1 - f)) / (ln(1 + f) - ln(1 - f))


def heads_above(n, share, p=0.6):
    """P(H > share * n), for a share that is not a whole number of heads."""
    return float(binom.sf(math.floor(share * n), n, p))


def heads_from(n, share, p=0.6):
    """P(H >= share * n)."""
    return float(binom.sf(math.ceil(share * n) - 1, n, p))


def heads_below(n, share, p=0.6):
    """P(H < share * n), for a share that is not a whole number of heads."""
    return float(binom.cdf(math.floor(share * n), n, p))


def mid_factor(f, p=0.6):
    return (1 + f) ** p * (1 - f) ** (1 - p)


# Your multiple as a function of the number of heads, Z_n = g(N_n) (Ravi, 2026-12-20): the
# mean of g(N_n) is the binomial-theorem form, the product form when the chances differ,
# g(np) is the gambler in the middle, and SD[L_n] = sigma sqrt(n). Checked by brute force.
def g(h, n, f):
    return (1 + f) ** h * (1 - f) ** (n - h)


for n, f, p in ((10, 0.1, 0.6), (37, 0.4, 0.55), (60, 1.0, 0.6), (25, 0.2, 0.5)):
    q = 1 - p
    by_sum = sum(g(h, n, f) * binom.pmf(h, n, p) for h in range(n + 1))
    holds(
        f"1.1: E[g(N_n)] = [1 + (p - q)f]^n at n={n}, f={f}, p={p}",
        math.isclose(by_sum, (1 + (p - q) * f) ** n, rel_tol=1e-9),
    )
    mean_log = (
        sum(math.log(g(h, n, f)) * binom.pmf(h, n, p) for h in range(n + 1))
        if f < 1
        else None
    )
    if mean_log is not None:
        rate = p * math.log1p(f) + q * math.log1p(-f)
        holds(
            f"1.2: E[L_n] = n mu(f) at n={n}, f={f}",
            math.isclose(mean_log, n * rate, rel_tol=1e-9),
        )
        holds(
            f"1.2: g(np) = e^(n mu) at n={n}, f={f}",
            math.isclose(g(n * p, n, f), math.exp(n * rate), rel_tol=1e-12),
        )
        holds(
            f"1.2: E[g(N_n)] > g(np) at n={n}, f={f}", by_sum > g(n * p, n, f) or f == 0
        )
        var_log = sum(
            (math.log(g(h, n, f)) - n * rate) ** 2 * binom.pmf(h, n, p)
            for h in range(n + 1)
        )
        sigma = math.sqrt(p * q) * math.log((1 + f) / (1 - f))
        holds(
            f"1.4: SD[L_n] = sigma sqrt(n) at n={n}, f={f}",
            math.isclose(math.sqrt(var_log), sigma * math.sqrt(n), rel_tol=1e-9),
        )
# chances that differ from toss to toss: brute force over every one of the 2^8 orders
chances = [0.6, 0.55, 0.7, 0.5, 0.65, 0.6, 0.52, 0.8]
for f in (0.1, 0.4):
    total = 0.0
    for bits in range(2 ** len(chances)):
        chance, multiple = 1.0, 1.0
        for k, pk in enumerate(chances):
            head = bits >> k & 1
            chance *= pk if head else 1 - pk
            multiple *= (1 + f) if head else (1 - f)
        total += chance * multiple
    product = math.prod(1 + (pk - (1 - pk)) * f for pk in chances)
    holds(
        f"1.1: E[Z_n] = prod [1 + (p_k - q_k) f] at f={f}, eight unequal chances",
        math.isclose(total, product, rel_tol=1e-12),
    )
appears(
    "\\mathbb{E}[Z_n] = \\prod_{k=1}^{n} \\bigl[p_k (1 + f) + q_k (1 - f)\\bigr] = \\prod_{k=1}^{n} \\bigl[1 + (p_k - q_k) f\\bigr]"
)
appears(
    "Z_n = \\frac{S_n}{S_0} = V_1 V_2 \\cdots V_n &= \\prod_{k=1}^{n} (1 + f)^{H_k} (1 - f)^{1 - H_k}"
)
appears("&= (1 + f)^{H_1 + \\cdots + H_n} \\, (1 - f)^{n - (H_1 + \\cdots + H_n)} .")
appears("Z_n = z_n(N_n; f) , \\qquad\\text{where}\\qquad z_n(h; f)")

# The factor of a toss, the multiple and the fortune, on a worked example (Ravi, 2026-12-24: "Z and
# V could be explained a bit more")
three = 1.2 * 0.8 * 1.2
say("1.1, 1.6: the multiple after heads, tails, heads at 20%", three, 1.152, 1e-12)
say("1.1, 1.6: the fortune, from $25", 25 * three, 28.80, 1e-9)
holds("1.6: tails, heads, heads gives the same", math.isclose(0.8 * 1.2 * 1.2, three))
appears("every dollar has become $Z_3 = 1.2 \\times 0.8 \\times 1.2 = 1.152$ dollars.")
appears("a multiple of 1.152 leaves you with $25 \\times 1.152 = 28.80$ dollars.")
appears("$Z_3 = 1.2 \\times 0.8 \\times 1.2 = 1.152$. So every dollar that you started")
appears("you now hold $S_3 = S_0 Z_3 = 25 \\times 1.152 = 28.80$ dollars.")
five = 1.1 * 0.9 * 0.9 * 1.1 * 0.9
say("1.2: the multiple after the five tosses of the table", five, 0.882, 5e-4)
say("1.2: the fortune after them, from $25", 25 * five, 22.05, 5e-3)
appears("$Z_5 = 1.1 \\times 0.9 \\times 0.9 \\times 1.1 \\times 0.9 = 0.882$")
appears("holds $S_5 = 25 \\times 0.882 = 22.05$ dollars.")
appears("**Unless a page says otherwise, every toss is the same bet.**")
appears("$p_k = p$, $o_k = o$ and $f_k = f$")
appears("V &= (1 + f)^{H} (1 - f)^{1 - H} = 1 - f + 2f H")
appears("L_n = W_1 + \\cdots + W_n = n \\log(1 - f) + N_n \\log\\frac{1 + f}{1 - f}")
appears("&= \\bigl[1 + (p - q)f\\bigr]^n .")
appears("so $\\mathbb{E}[L_n] = np \\log(1 + f) + nq \\log(1 - f) = n\\,\\mu(f; p)$")
appears("= \\sqrt{npq} \\times \\log\\frac{1 + f}{1 - f} = \\sigma(f; p)\\sqrt{n}")

# Part 1.1
holds(
    "1.1: all in, the middle has money after one toss and none after two",
    0.6 > 0.5 > 0.6**2,
)
say("1.1: the middle's number at 10%", mid_factor(0.1), 1.0152, 5e-5)
say("1.1: the middle's number at 40%", mid_factor(0.4), 0.9976, 5e-5)
holds(
    "1.1: below 1 by about a quarter of a percent",
    0.0020 < 1 - mid_factor(0.4) < 0.0030,
)
say(
    "1.1: cents of each dollar after 1,000 tosses at 40%",
    100 * mid_factor(0.4) ** 1000,
    8.7,
    0.05,
)
# The world's GDP in 2025, about $117 trillion (nkit.js WORLD_GDP): the first toss after
# which a dollar has become more than that.
WORLD_GDP = 1.17e14
for label, factor, quoted in (
    ("at 10%, the mean", 1.02, 1636),
    ("at 10%, the middle", mid_factor(0.1), 2154),
    ("all in, the mean", 1.2, 178),
):
    first = math.floor(math.log(WORLD_GDP) / math.log(factor)) + 1
    holds(
        f"1.1: {label} passes the world's GDP after {quoted:,} tosses", first == quoted
    )
    appears(f"after {quoted:,}")
say("1.1: the share of heads to end ahead at 10%", share_ahead(0.1), 0.525, 5e-4)
say("1.1: the share of heads to reach the mean at 10%", share_mean(0.1), 0.624, 5e-4)
say("1.1: the share of heads to end ahead at 40%", share_ahead(0.4), 0.603, 5e-4)
say(
    "1.1: P(ahead) at 10% after 100 tosses",
    heads_above(100, share_ahead(0.1)),
    0.94,
    0.005,
)
holds(
    "1.1: after 1,000 it misses 1 by less than one in a million",
    1 - heads_above(1000, share_ahead(0.1)) < 1e-6,
)
for n, quoted, tol in ((100, 0.31, 0.005), (1000, 0.064, 5e-4), (10000, 5.7e-7, 5e-9)):
    say(
        f"1.1: P(the mean or more) at 10% after {n:,}",
        heads_from(n, share_mean(0.1)),
        quoted,
        tol,
    )
for n, quoted in ((100, 0.46), (1000, 0.44), (10000, 0.28)):
    say(
        f"1.1: P(ahead) at 40% after {n:,}",
        heads_above(n, share_ahead(0.4)),
        quoted,
        0.005,
    )
holds(
    "1.1: on any coin that favours you, the mean needs more heads than p",
    all(
        share_mean(f, pp) > pp
        for pp in np.linspace(0.51, 0.99, 25)
        for f in np.linspace(0.01, 0.99, 50)
    ),
)
say("1.1 step 1: 1.2^100", 1.2**100 / 1e7, 8.3, 0.05)
say("1.1 step 1: 0.6^100", 0.6**100 / 1e-23, 6.5, 0.05)
say("1.1 step 2: 1.02^100", 1.02**100, 7.24, 0.005)
say("1.1 step 2: the middle at 10% after 100", mid_factor(0.1) ** 100, 4.50, 0.005)
say(
    "1.1 step 2: 1.02^10000, mantissa", 10 ** (10000 * math.log10(1.02) - 86), 1.0, 0.05
)
say(
    "1.1 step 2: the middle after 10,000, mantissa",
    10 ** (10000 * math.log10(mid_factor(0.1)) - 65),
    2.1,
    0.05,
)
say("1.1 step 3: 1.08^100", 1.08**100, 2200, 0.5)
say("1.1 step 3: the middle at 40% after 100", mid_factor(0.4) ** 100, 0.783, 5e-4)
say("1.1 step 3: the middle at 40% after 1,000", mid_factor(0.4) ** 1000, 0.0866, 5e-5)
say(
    "1.1 step 4: the middle at 38% after 10,000",
    mid_factor(0.38) ** 10000 / 1e8,
    6.9,
    0.05,
)
say(
    "1.1 step 4: the middle at 39% after 10,000", mid_factor(0.39) ** 10000, 0.256, 5e-4
)
holds(
    "1.1 step 4: the brink lies between 38% and 39%", 0.38 < K.coin_critical(0.6) < 0.39
)
holds(
    "1.1 answer 4: the share to end ahead has no p in it",
    abs(share_ahead(0.1) - 0.525) < 5e-4,
)

# Part 1.2
log_mean = ln(1.02)
say("1.2: the log of the mean factor at 10%", log_mean, 0.0198, 5e-5)
say("1.2: the gap between the two rates", log_mean - mu(0.1), 0.00476, 5e-6)
say(
    "1.2: the middle over the mean after 100",
    math.exp(-100 * (log_mean - mu(0.1))),
    0.621,
    5e-4,
)
say("1.2: ... after 1,000", math.exp(-1000 * (log_mean - mu(0.1))), 0.0086, 5e-5)
say(
    "1.2 step 2: ... after 1,000, three figures",
    math.exp(-1000 * (log_mean - mu(0.1))),
    0.00856,
    5e-6,
)
holds(
    "1.2: the log of the mean beats the mean of the log at every stake above 0",
    all(ln(1 + 0.2 * f) > mu(f) for f in np.linspace(0.001, 0.99, 200)),
)


def near(n, p=0.6, width=0.01):
    lo, hi = math.ceil(n * (p - width) - 1e-9), math.floor(n * (p + width) + 1e-9)
    return float(binom.cdf(hi, n, p) - binom.cdf(lo - 1, n, p))


for n, quoted in ((100, 0.24), (1000, 0.50), (10000, 0.96)):
    say(
        f"1.2: P(share of heads within a point of p) after {n:,}",
        near(n),
        quoted,
        0.005,
    )
say(
    "1.2: one point of heads moves the average step by",
    0.01 * ln(1.1 / 0.9),
    0.0020,
    5e-5,
)
say("1.2 step 3: the growth rate at 40%", mu(0.4), -0.0024, 5e-5)
say("1.2 step 3: the log of the mean factor at 40%", ln(1.08), 0.077, 5e-4)
say("1.2 step 4: the growth rate at 10% on a fair coin", mu(0.1, 0.5), -0.0050, 5e-5)
say("1.2 answer 4: log 1.04", ln(1.04), 0.03922, 5e-6)
say("1.2 answer 4: the gap on the 70% coin", ln(1.04) - mu(0.1, 0.7), 0.00411, 5e-6)
say("1.2 answer 4: e^-0.411", math.exp(-100 * (ln(1.04) - mu(0.1, 0.7))), 0.66, 0.005)

# Part 1.3


def kelly_share(f, fs=0.2):
    """The share of heads that leaves Kelly level with the stake f on the same tosses."""
    a, b = ln((1 + fs) / (1 + f)), ln((1 - fs) / (1 - f))
    return -b / (a - b)


say("1.3: Kelly is ahead of 10% above this share", kelly_share(0.1), 0.575, 5e-4)
say("1.3: Kelly is ahead of 40% below this share", kelly_share(0.4), 0.651, 5e-4)
for n, quoted, tol in ((100, 0.70, 0.005), (1000, 0.94, 0.005)):
    say(
        f"1.3: P(Kelly ahead of 10%) after {n:,}",
        heads_above(n, kelly_share(0.1)),
        quoted,
        tol,
    )
say(
    "1.3: ... after 10,000 it misses 1 by",
    (1 - heads_above(10000, kelly_share(0.1))) / 1e-7,
    2.1,
    0.05,
)
say(
    "1.3: P(Kelly ahead of 40%) after 100",
    heads_below(100, kelly_share(0.4)),
    0.87,
    0.005,
)
say(
    "1.3: ... after 1,000 it misses 1 by",
    (1 - heads_below(1000, kelly_share(0.4))) / 1e-4,
    4.1,
    0.05,
)
say("1.3: e^mu*", math.exp(mu(0.2)), 1.0203, 5e-5)
say("1.3: mu* - mu(10%)", mu(0.2) - mu(0.1), 0.0051, 5e-5)
say("1.3: mu* - mu(40%)", mu(0.2) - mu(0.4), 0.0226, 5e-5)
for n, quoted, tol in ((100, 1.66, 0.005), (1000, 163, 0.5)):
    say(
        f"1.3: Kelly's middle over 10%'s after {n:,}",
        math.exp(n * (mu(0.2) - mu(0.1))),
        quoted,
        tol,
    )
say(
    "1.3: ... after 10,000, mantissa",
    10 ** (10000 * (mu(0.2) - mu(0.1)) / ln(10) - 22),
    1.3,
    0.05,
)
holds(
    "1.3: the share to end ahead rises with the stake",
    all(np.diff([share_ahead(f) for f in np.linspace(0.01, 0.99, 99)]) > 0),
)
say(
    "1.3: at the brink the share to end ahead is p",
    share_ahead(K.coin_critical(0.6)),
    0.6,
    1e-9,
)
for f, quoted in ((0.38, 0.70), (0.39, 0.49), (0.40, 0.28)):
    say(
        f"1.3 step 4: P(ahead) at {f:.0%} after 10,000",
        heads_above(10000, share_ahead(f)),
        quoted,
        0.005,
    )
say(
    "1.3 answer 4: Kelly (40%) against 20% on the 70% coin",
    kelly_share(0.2, 0.4),
    0.651,
    5e-4,
)

# Part 1.4
sig = lambda f, p=0.6: math.sqrt(p * (1 - p)) * ln((1 + f) / (1 - f))  # noqa: E731
say("1.4: sqrt(pq)", math.sqrt(0.24), 0.490, 5e-4)
say("1.4: sigma at the best stake", sig(0.2), 0.199, 5e-4)
say("1.4: sigma over mu", sig(0.2) / mu(0.2), 9.86, 0.005)
for n, quoted, tol in (
    (10, 3.12, 0.005),
    (97, 1, 0.005),
    (100, 0.99, 0.005),
    (500, 0.44, 0.005),
    (10000, 0.10, 0.005),
):
    say(
        f"1.4: luck over growth after {n:,}",
        sig(0.2) / (mu(0.2) * math.sqrt(n)),
        quoted,
        tol,
    )
say("1.4: behind below this share at the best stake", share_ahead(0.2), 0.550, 5e-4)
for n, quoted, tol in (
    (10, 0.37, 0.005),
    (100, 0.18, 0.005),
    (500, 0.013, 5e-4),
    (1000, 0.00074, 5e-6),
):
    say(
        f"1.4: P(behind) at 20% after {n:,}",
        heads_below(n, share_ahead(0.2)),
        quoted,
        tol,
    )
say("1.4: ... after 10,000", heads_below(10000, share_ahead(0.2)) / 1e-24, 3.6, 0.05)
say("1.4: one in 77 after 500", 1 / heads_below(500, share_ahead(0.2)), 77, 0.5)
say(
    "1.4 step 2: level point on the 51% coin at 2%",
    (sig(0.02, 0.51) / mu(0.02, 0.51)) ** 2,
    9997,
    0.5,
)
say(
    "1.4 step 2: P(behind) there after 10,000",
    heads_below(10000, share_ahead(0.02), 0.51),
    0.16,
    0.005,
)
say(
    "1.4 step 2: P(behind) on our coin at 97",
    heads_below(97, share_ahead(0.2)),
    0.16,
    0.005,
)
say("1.4 step 3: growth rate at 30%", mu(0.3), 0.0147, 5e-5)
say("1.4 step 3: level point at 10%", (sig(0.1) / mu(0.1)) ** 2, 43, 0.5)
say("1.4 step 3: level point at 30%", (sig(0.3) / mu(0.3)) ** 2, 423, 0.5)
say(
    "1.4 step 3: P(behind) at 10% after 1,000",
    heads_below(1000, share_ahead(0.1)) / 1e-7,
    9.2,
    0.05,
)
say(
    "1.4 step 3: P(behind) at 30% after 1,000",
    heads_below(1000, share_ahead(0.3)),
    0.065,
    5e-4,
)
say(
    "1.4 step 3: ten times sooner",
    (sig(0.3) / mu(0.3)) ** 2 / (sig(0.1) / mu(0.1)) ** 2,
    10,
    0.5,
)
for n, quoted in ((1000, 0.56), (10000, 0.72)):
    say(
        f"1.4 step 4: P(behind) at 40% after {n:,}",
        heads_below(n, share_ahead(0.4)),
        quoted,
        0.005,
    )

# Part 1.5
for n, quoted, tol in ((10, 0.65, 0.005), (100, 5.6, 0.05), (500, 6100, 50)):
    say(
        f"1.5: SD over mean of the fortune after {n:,}",
        math.sqrt((1.12 / 1.04**2) ** n - 1),
        quoted,
        tol,
    )
for n, quoted, tol in (
    (10, 0.62, 0.005),
    (100, 0.82, 0.005),
    (500, 0.985, 5e-4),
    (1000, 0.999, 5e-4),
):
    say(
        f"1.5: P(below the mean) at 20% after {n:,}",
        1 - heads_from(n, share_mean(0.2)),
        quoted,
        tol,
    )
appears("## Eight things worth knowing about this table")

# --- the notation pass, and what a stake changes (Ravi, 2026-12-21) ----------------------------
# "Might be good to show how the number of wins distribution is fixed, but the distribution of
# Z_n = S_n/S_0 changes depending on how we fraction or kelly bet." Page 1.3, #stake-not-coin.
c = Checker(*PAGES)
p = 0.6  # the loops above leave p at another coin


def worth(h, n, f):
    return (1 + f) ** h * (1 - f) ** (n - h)


def mean_coin(f, p=0.6):
    return p * (1 + f) / (1 + (2 * p - 1) * f)


# five tosses: the first row is the coin's, every other row is a distribution of Z_5
five = c.table("tbl-stakes")
chances = binom.pmf(range(6), 5, p)
for h in range(6):
    c.cell(f"tbl-stakes: the chance of {h} heads", chances[h], five[0][h + 1])
for row, f in zip(five[1:], (0.1, 0.2, 0.4, 1.0)):
    for h in range(6):
        c.cell(
            f"tbl-stakes: {h} heads at {f:.0%}", worth(h, 5, f), row[h + 1].strip("*")
        )
    c.cell(f"tbl-stakes: the mean at {f:.0%}", (1 + 0.2 * f) ** 5, row[7])
    # a reader who works the mean out from the printed cells gets the printed mean
    printed = sum(
        float(a) * float(b.strip("*")) for a, b in zip(five[0][1:7], row[1:7])
    )
    c.cell(f"tbl-stakes: the printed cells give the mean at {f:.0%}", printed, row[7])
    c.holds(
        f"tbl-stakes: the bold column is 3 heads at {f:.0%}", row[4].startswith("**")
    )
c.holds("the middle of N_5 is 3 heads", binom.cdf(2, 5, p) < 0.5 <= binom.cdf(3, 5, p))
c.prose(
    "At every stake it is the column of 3 heads: <> gamblers in 100 throw fewer than 3, and <> in 100 throw 3 or fewer, so the one halfway along has 3.",
    100 * binom.cdf(2, 5, p),
    100 * binom.cdf(3, 5, p),
    about=True,
)
c.prose("At 10% the values lie between <> and <>.", worth(0, 5, 0.1), worth(5, 5, 0.1))
c.prose("At 40% they lie between <> and <>.", worth(0, 5, 0.4), worth(5, 5, 0.4))
c.prose(
    "A dollar becomes <>, then <> at Kelly's stake, then <>, then 0.",
    worth(3, 5, 0.1),
    worth(3, 5, 0.2),
    worth(3, 5, 0.4),
)
c.holds(
    "the middle's dollar rises to 20% and falls after it",
    worth(3, 5, 0.1) < worth(3, 5, 0.2) > worth(3, 5, 0.4),
)
c.prose(r"the last column alone gives $32 \times <> = <>$", chances[5], 32 * chances[5])
c.prose(
    "so the mean keeps rising, from <> to <>, <> and <>.",
    *((1 + 0.2 * f) ** 5 for f in (0.1, 0.2, 0.4, 1.0)),
)
c.prose(r"With five tosses that is $2 \times 3/5 - 1 = <>$.", 2 * 3 / 5 - 1)
# the coin of the mean: each count's part of the mean is binomial with chance mean_coin(f)
for n, f in ((5, 0.2), (100, 0.1), (100, 0.4), (1000, 0.2)):
    hs = np.arange(n + 1)
    lhs = binom.pmf(hs, n, p) * worth(hs, n, f) / (1 + 0.2 * f) ** n
    c.holds(
        f"the parts of the mean are binom(n, h, t) at n={n}, f={f}",
        np.allclose(lhs, binom.pmf(hs, n, mean_coin(f)), atol=1e-13),
    )
c.prose(
    "on ours, <> of the time at a stake of 10%, <> at 20%, <> at 40%, and always when you bet everything.",
    mean_coin(0.1),
    mean_coin(0.2),
    mean_coin(0.4),
)
c.holds("all in, the coin of the mean always lands heads", mean_coin(1.0) == 1)


def holds_half(n, f):
    """The most heads h such that the gamblers with h or more hold half the mean, and their share."""
    t = mean_coin(f)
    # the smallest h with P_t(N <= h) >= 1/2, as nkit's medianHeads
    half = next(h for h in range(n + 1) if binom.cdf(h, n, t) >= 0.5)
    return half, float(binom.sf(half - 1, n, p)), float(binom.sf(half - 1, n, t))


for n, f in ((100, 0.1), (100, 0.2), (100, 0.4), (1000, 0.1)):
    half, crowd, held = holds_half(n, f)
    c.holds(
        f"at n={n}, f={f}: the gamblers with {half}+ heads hold half the mean",
        held >= 0.5,
    )
c.prose(
    "After 100 tosses they are the gamblers with <> heads or more, <> of the crowd. After 1,000 tosses they are those with <> or more, <> of it.",
    holds_half(100, 0.1)[0],
    holds_half(100, 0.1)[1],
    holds_half(1000, 0.1)[0],
    holds_half(1000, 0.1)[1],
    about=True,
)
c.prose(
    "Your share of heads closes in on 60%, and at a stake of 10% the coin of the mean's share closes in on <>.",
    mean_coin(0.1),
)
# the lab's steps
c.prose(
    "The gambler in the middle holds ×<>, and the mean is ×<>.",
    worth(60, 100, 0.1),
    1.02**100,
)
c.prose(
    "are a share <> of the crowd: those with <> heads or more.",
    holds_half(100, 0.1)[1],
    holds_half(100, 0.1)[0],
)
c.prose(
    r"At 20% the gambler in the middle holds ×<> and the mean is ×<>. At 40% the gambler in the middle holds ×<> and the mean is ×<>, and half of the mean belongs to a share $<> \times 10^{-4}$ of the crowd, those with <> heads or more.",
    worth(60, 100, 0.2),
    1.04**100,
    worth(60, 100, 0.4),
    1.08**100,
    holds_half(100, 0.4)[1] / 1e-4,
    holds_half(100, 0.4)[0],
    about=True,
)
c.prose(
    r"The mean is $<> \times 10^7$, and all of it belongs to the gamblers who throw nothing but heads: a share $<> \times 10^{-23}$ of the crowd.",
    1.2**100 / 1e7,
    0.6**100 / 1e-23,
)
c.prose(
    "The middle is <> heads, and the top of its curve in the bottom panel is still at <>.",
    next(h for h in range(1001) if binom.cdf(h, 1000, p) >= 0.5),
    2 * 600 / 1000 - 1,
)
c.prose(
    "and the gamblers who hold half of the mean are a share <> of the crowd.",
    holds_half(1000, 0.1)[1],
)
# exercises 4 and 5 on the 70% coin
kelly70, you70 = worth(7, 10, 0.4), worth(7, 10, 0.2)
c.prose(
    r"Kelly holds $1.4^7 \times 0.6^3 = <>$ dollars, and you hold $1.2^7 \times 0.8^3 = <>$. So Kelly holds $2.277/1.835 = <>$ times as much as you.",
    kelly70,
    you70,
    kelly70 / you70,
)
c.cell("1.3 answer 4: the same from the printed numbers", 2.277 / 1.835, "1.24")
c.prose(
    "The chance is <> at every stake, because the coin does not know what you stake.",
    binom.pmf(7, 10, 0.7),
)
c.prose(
    r"they turn a dollar into <> at a stake of 20%, and into <> at 40%.", you70, kelly70
)
# the letters of the notation pass
for snippet in (
    r"N_n = N(\vec H) = H_1 + H_2 + \cdots + H_n",
    r"z_n(h; f) = (1 + f)^h \, (1 - f)^{n - h}",
    r"\mu(f; p) = p \log(1 + f) + q \log(1 - f)",
    r"so the growth rate is $\mu(f; p) = \mathbb{E}[W]$.",
    r"f^*(p) = p - q",
    r"So the best growth rate is $\mu(f^*; p) = p \log(2p) + q \log(2q)$.",
    r"Write $\mu^* = \mu(f^*; p)$ for the best growth rate",
    r"P\bigl(Z_n = z_n(h; f)\bigr) = P(N_n = h) = \operatorname{binom}(n, h, p)",
    r"Z_n = z_n(N_{n,1}, \dots, N_{n,K}; \vec f, \vec o) = v_1^{N_{n,1}}",
):
    c.prose(snippet)
# no page of Part 1 keeps an old form
for old in (
    r"\\mu\(f\)",
    r"\\sigma\(f\)",
    r"g\(N_n\)",
    r"(?<![a-z_])g\(h\)",
    r"\\mu\(0\.\d+\)",
    r"\\sigma\(0\.\d+\)",
):
    c.holds(f"no Part 1 page writes {old}", not re.search(old, c.raw))
# the letters column of every tbl-n holds symbols only
for slug in PAGES[:5]:
    for row in Checker(slug).table("tbl-n"):
        c.holds(
            f"{slug} tbl-n letters column has no decimals: {row[1][:40]}",
            not re.search(r"\d\.\d", row[1]),
        )
# The letters fix (Ravi, 2026-12-21): the money function is z_n, a value of Z_n, so that G_n and g
# stay the guessed chance of Parts 5 and 8; an exchange's commission is delta, since c(f; o) is the
# level share; risk aversion is eta, since gamma is the cut. 1.1 says why the letter is z.
c.prose(
    "And the letter is a small $z$ because the function gives the values of $Z_n$: when $N_n = h$, "
    "your multiple is $Z_n = z_n(h; f)$."
)
SERIES = sorted(
    p.parent.name for p in (REPO / "posts").glob("favorable-games-*/index.qmd")
)
SERIES += [
    "kelly-many-horses",
    "kelly-where-the-cut-hides",
    "kelly-overlapping-bets",
    "kelly-and-mean-variance",
]
for slug in SERIES:
    text = (REPO / "posts" / slug / "index.qmd").read_text()
    c.holds(
        f"{slug} names the money function z_n, never g_n",
        not re.search(r"(?<![A-Za-z\\])g_(?:n|\{|\d)", text),
    )
    c.holds(
        f"{slug} writes no commission c",
        "(1 - c)(o - 1)" not in text and "$c$, odds" not in text,
    )
    c.holds(
        f"{slug} keeps gamma for the cut",
        slug != "kelly-and-mean-variance" or "\\gamma" not in text,
    )


# --- one idea per page, and the ride (2026-12-24) ----------------------------------------------
def mid(f, n, p=0.6):
    """The gambler in the middle after n tosses, from $1."""
    return math.exp(n * float(K.coin_growth(f, p)))


# Part 1.1: the game, the crowd and the mean that nobody reaches
broke_by = {n: (1 - 0.6**n) ** 1000 for n in (14, 15)}
c.prose(
    "If 1,000 gamblers bet everything, then after 15 tosses they are probably all broke, and their average is 0."
)
c.holds(
    f"1.1: probably all broke after 15 tosses, not after 14 ({broke_by[14]:.2f}, {broke_by[15]:.2f})",
    broke_by[14] < 0.5 < broke_by[15],
)
c.prose(
    r"At 20% the gambler in the middle turns those \$25 into <>.",
    25 * worth(60, 100, 0.2),
    about=True,
)
c.prose(
    r"At a stake of 10% the mean is $1.02^{100} = <>$ dollars after 100 tosses. To hold that much you need <> heads, and the coin brings about 60. So only <> gamblers in 100 end with the mean or more. After 1,000 tosses it is <> in 100, and after 10,000 tosses fewer than one in a million.",
    1.02**100,
    math.ceil(100 * share_mean(0.1)),
    100 * heads_from(100, share_mean(0.1)),
    100 * heads_from(1000, share_mean(0.1)),
    about=True,
)
c.holds("1.1: fewer than one in a million", heads_from(10_000, share_mean(0.1)) < 1e-6)
c.prose(
    "However long you play, you need <> heads or more, and in a long game your share of heads settles at 60%.",
    share_mean(0.1),
)
c.prose(
    "**At every stake above 0, your chance of ending with the mean or more goes to 0 as the game goes on.**"
)
c.prose(
    r"Bet everything, and after 178 tosses the mean of a single dollar is more than the whole world produced in 2025, about <> trillion.",
    WORLD_GDP / 1e12,
)
c.prose(
    "On our coin that is <> at a stake of 10%, <> at 20%, and <> at 100%.",
    1 + 0.2 * 0.1,
    1 + 0.2 * 0.2,
    1 + 0.2 * 1.0,
)
# the game at the top: the same tosses for you and for Kelly
c.prose(
    "A gambler who bets 10% on every toss ends ahead of Kelly in <> games out of 100, and one who bets 40% in <>.",
    100 * (1 - heads_above(100, kelly_share(0.1))),
    100 * (1 - heads_below(100, kelly_share(0.4))),
    about=True,
)
c.holds(
    "1.1: neither of them can end level with Kelly after 100 tosses",
    all(abs(100 * kelly_share(f) % 1 - 0.5) < 0.49 for f in (0.1, 0.4)),
)
for f in (0.05, 0.1, 0.3, 0.4, 0.6, 1.0):
    # your money over Kelly's has the mean 1 at every stake, so ten times is at most one in ten
    ratio = [worth(h, 100, f) / worth(h, 100, 0.2) for h in range(101)]
    chance_h = binom.pmf(range(101), 100, p)
    c.holds(
        f"1.1: ten times Kelly's money is at most one in ten at {f:.0%}",
        sum(x for r, x in zip(ratio, chance_h) if r >= 10) <= 0.1
        and abs(sum(r * x for r, x in zip(ratio, chance_h)) - 1) < 1e-9,
    )
c.prose(
    r"If you bet \$5 every time, and don't run out on the way, your \$25 become <>. If you bet 20% every time, you start with a bet of \$5 as well, and your \$25 become <>.",
    25 + 5 * (60 - 40),
    25 * worth(60, 100, 0.2),
    about=True,
)
c.prose(
    r"so they are up $40 \times 5 = <>$ dollars and hold <>.",
    5 * (70 - 30),
    25 + 5 * (70 - 30),
)
c.prose(
    r"The other gambler holds $25 \times 1.2^{70} \times 0.8^{30}$ dollars, about \$10,800, because their bets grow as their money grows."
)
c.prose(
    r"and $1.5^6 \times 0.5^4 = <>$. They lose more than a quarter", worth(6, 10, 0.5)
)
c.prose(r"and $1.5^7 \times 0.5^3 = <>$. They more than double it.", worth(7, 10, 0.5))
c.holds("1.1 answer 4: about $10,800", abs(25 * worth(70, 100, 0.2) - 10_800) < 50)
# the coin experiment, as the paper reports it (arXiv 1701.01427)
c.prose("gave <> people \\$25 each, and half an hour with a coin like this one", 61)
c.prose(
    "Still, <> of them lost all of their money or nearly all of it, and <> of the 61 bet everything on a single toss at least once.",
    0.28,
    18,
)

# Part 1.2: the middle's share of the mean
c.prose(
    r"After 100 tosses the mean is $1.02^{100} = <>$ dollars, and the gambler in the middle holds <> dollars, which is <> of it. After 1,000 tosses they hold less than 1% of it.",
    1.02**100,
    mid(0.1, 100),
    mid(0.1, 100) / 1.02**100,
    about=True,
)
c.prose(
    "At a stake of 50% a tail is a step of <>, and a head is a step of only <>.",
    ln(0.5),
    ln(1.5),
)
c.holds("1.2: at 50% the plank balances to the left of 0", mu(0.5) < 0 < mu(0.1))
c.prose(
    "The factors are 1.5 and 0.5. Their average is <>, and yet a quarter of your money is gone.",
    (1.5 + 0.5) / 2,
)
c.prose(
    "the average of a very large crowd grows by <> a toss, because a few lucky gamblers carry it. The gambler in the middle grows by only <> a toss",
    0.2 * 0.1,
    math.exp(mu(0.1)) - 1,
)
c.holds("1.2: less than 1% after 1,000", mid(0.1, 1000) / 1.02**1000 < 0.01)
c.prose(
    r"so after 100 tosses the mean is $1.04^{100} = <>$ dollars. The gambler in the middle holds <> dollars, from answer 2. That is $33.5/50.5 = <>$ of the mean.",
    1.04**100,
    mid(0.1, 100, 0.7),
    mid(0.1, 100, 0.7) / 1.04**100,
)
c.cell("1.2 answer 4: the same from the printed numbers", 33.5 / 50.5, "0.66")

# Part 1.3: Kelly's lead over a steady 10%
c.prose(
    "After 100 tosses Kelly is ahead of you in <> games out of 100, and after 1,000 tosses in <>.",
    100 * heads_above(100, kelly_share(0.1)),
    100 * heads_above(1000, kelly_share(0.1)),
    about=True,
)
c.prose("At a stake of 20% a pair costs <>.", 1 - 1.2 * 0.8)
c.prose("At a stake of 50% a pair costs <>.", 1 - 1.5 * 0.5)
c.prose(
    "At 10% the growth rate is <>, and at 30% it is <>. In both cases you give up about a quarter of the best growth rate.",
    mu(0.1),
    mu(0.3),
)
c.holds(
    "1.3: the chance that Kelly is ahead goes to 1 against every other stake",
    all(
        kelly_share(f) < 0.6 if f < 0.2 else kelly_share(f) > 0.6
        for f in np.linspace(0.01, 0.99, 99)
        if abs(f - 0.2) > 1e-9
    ),
)

# Part 1.4: four times as long
growth_4, luck_4 = middle(0.2) ** 4, 1.5 ** math.sqrt(400 * 0.24)
c.holds(
    f"1.4: 7.5 four times over is more than 3,000 ({7.5**4:.0f}, exactly {growth_4:.0f})",
    7.5**4 > 3000 and growth_4 > 3000,
)
c.prose(
    "But the usual distance from the middle only doubles, to about <> heads, because",
    math.sqrt(400 * 0.24),
    about=True,
)
c.prose(
    "So luck multiplies your money by 7.6 only twice over, or divides it by that, which makes about <>.",
    7.6**2,
    about=True,
)
c.holds("1.4: ... and ten heads are worth the same", abs(1.5**10 - 7.6**2) < 0.5)
c.prose(
    "you need a little more than <> of heads to end ahead: 55 heads in 100 tosses leave you with <> of your start.",
    share_ahead(0.2),
    worth(55, 100, 0.2),
    about=True,
)
c.holds("1.4: ... a little more than 55%", 0.55 < share_ahead(0.2) < 0.551)
c.holds(
    "1.4: at 10% growth is three quarters as fast and luck half as big",
    0.74 < mu(0.1) / mu(0.2) < 0.76 and 0.49 < sig(0.1) / sig(0.2) < 0.51,
)
c.prose("One head and one tail leave you with <> of your start.", 1.2 * 0.8)
c.holds(
    "1.4: at small edges sigma is close to the edge, and growth to half its square",
    all(
        abs(sig(e, 0.5 + e / 2) / e - 1) < 0.01
        and abs(mu(e, 0.5 + e / 2) / (e * e / 2) - 1) < 0.01
        for e in (0.01, 0.02, 0.05, 0.1)
    ),
)
c.prose(
    r"About $4/0.04^2 = 2{,}500$ tosses. At 50 tosses a week that is <> weeks, about a year.",
    4 / 0.04**2 / 50,
)
exact_4 = (
    math.sqrt(0.52 * 0.48) * ln(1.04 / 0.96) / float(K.coin_growth(0.04, 0.52))
) ** 2
c.holds(f"1.4 answer 4: the exact number is {exact_4:.0f}", 2400 < exact_4 < 2600)

# Part 1.5: the ride
heads_ride = np.random.default_rng(638).random(100) < 0.6
path = np.concatenate([[1.0], np.where(heads_ride, 1.2, 0.8).cumprod()])
most = np.maximum.accumulate(path)
top, bottom = 27, 61
between = heads_ride[top:bottom]
c.holds("fig-ride: 60 heads", heads_ride.sum() == 60)
c.prose(
    "They throw 60 heads, so they end with <>, as the gambler in the middle does.",
    path[-1],
)
c.prose(
    "After 27 tosses this gambler holds <>. After 61 tosses they hold <>, less than a quarter of that.",
    path[top],
    path[bottom],
)
c.holds("fig-ride: less than a quarter", path[bottom] < path[top] / 4)
c.holds(
    "fig-ride: that is the deepest fall of the game",
    int((path / most).argmin()) == bottom and most[bottom] == path[top],
)
c.prose(
    "The <> tosses in between simply brought <> heads and <> tails, where the coin brings about <> and <> on average.",
    bottom - top,
    int(between.sum()),
    int((~between).sum()),
    round(0.6 * len(between)),
    round(0.4 * len(between)),
)
c.holds(
    "fig-ride: only after 92 tosses do they hold more than after 27",
    next(k for k in range(bottom, 101) if path[k] > path[top]) == 92,
)
c.prose("Only after <> tosses do they hold more than <> again.", 92, path[top])
usual = ride.falls_from_most(0.2, 0.6, path[bottom] / path[top] * (1 + 1e-9), [100])[
    100
]
c.holds(
    f"fig-ride: about half of all games fall as deep ({usual:.3f})", 0.48 < usual < 0.52
)
c.prose(
    "About half of all games of 100 tosses at this stake have a fall as deep as this one, or deeper."
)
c.prose("so four tails in a row leave you $0.8^4 = <>$ of it", 0.8**4)
c.prose(
    "four tails in a row turn up in <> games out of 100",
    100 * ride.run_of_tails(4, 0.6, 100),
    about=True,
)
STAKES = (0.1, 0.2, 0.3)
MARKS = [10, 100, 1000, 10_000]
half = {f: ride.ever_down(f, 0.6, 0.5, MARKS) for f in (*STAKES, 0.4)}
tenth = {f: ride.ever_down(f, 0.6, 0.1, [10_000])[10_000] for f in STAKES}
from_most = {f: ride.falls_from_most(f, 0.6, 0.5, [100])[100] for f in STAKES}
growth_row, half_row, tenth_row = c.table("tbl-ride")
for k, f in enumerate(STAKES, start=1):
    c.cell(f"tbl-ride: the growth rate at {f:.0%}", mu(f), growth_row[k])
    c.cell(f"tbl-ride: ever down to half, at {f:.0%}", half[f][10_000], half_row[k])
    c.cell(f"tbl-ride: ever down to a tenth, at {f:.0%}", tenth[f], tenth_row[k])
    c.holds(
        f"tbl-ride: at {f:.0%} the last 9,000 tosses add less than half a unit to the cell",
        half[f][10_000] - half[f][1000] < 0.005,
    )
c.prose(
    "Count them all, and in <> games out of 100 the money falls, at some time in the 100 tosses, to half of the most that it had reached.",
    100 * from_most[0.2],
    about=True,
)
c.prose(
    "on our coin, in <> games out of 100 within the first 100 tosses.",
    100 * from_most[0.2],
    about=True,
)
small_stake = ride.falls_from_most(0.1, 0.6, 0.5, [100, 200, 500, 1000])
c.prose(
    "At a stake of 10% the money falls to half of its highest value within 100 tosses in <> games out of 100, and within 500 tosses in <>.",
    100 * small_stake[100],
    100 * small_stake[500],
    about=True,
)


def deepest(tosses, f=0.2):
    """The money at the end, and its lowest share of the most held until then."""
    money = np.concatenate(
        [[1.0], np.where([t == "H" for t in tosses], 1 + f, 1 - f).cumprod()]
    )
    return money[-1], float((money / np.maximum.accumulate(money)).min())


c.prose(
    r"In any order they leave you with $1.2^5 \times 0.8^5 = <>$ of your money. If heads and tails take turns, you never fall below <> of the most that you have held. If the five tails come in a row, you fall to $0.8^5 = <>$ of it.",
    deepest("HT" * 5)[0],
    deepest("HT" * 5)[1],
    deepest("HHHHHTTTTT")[1],
)
c.holds(
    "1.5: the same if the tail comes first, and for five tails anywhere",
    abs(deepest("TH" * 5)[1] - deepest("HT" * 5)[1]) < 1e-12
    and abs(deepest("HTTTTTHHHH")[1] - 0.8**5) < 1e-12,
)
c.holds("1.5: almost half are ever down to half", 0.44 < half[0.2][10_000] < 0.5)
c.holds("1.5: about one in ten at 10%", 0.09 < half[0.1][10_000] < 0.115)
c.holds("1.5: more than three in four at 30%", 0.75 < half[0.3][10_000] < 0.8)
c.holds(
    "1.5: half the stake grows about three quarters as fast",
    0.74 < mu(0.1) / mu(0.2) < 0.76,
)
c.prose(
    "**Half of the best stake grows about three quarters as fast as the best, and it cuts your chance of ever being down to half of your start from almost one in two to about one in ten.**"
)
c.prose(
    "At the best stake the gambler in the middle doubles their money about every <> tosses, and at half of it about every <>.",
    ln(2) / mu(0.2),
    ln(2) / mu(0.1),
    about=True,
)
c.prose(
    "After 500 tosses the one holds about 23,600 times their start, and the other about 1,850 times."
)
c.holds(
    "1.5: 23,600 and 1,850",
    abs(mid(0.2, 500) - 23_600) < 50 and abs(mid(0.1, 500) - 1_850) < 5,
)
c.prose(
    "the chance of ever being down to the share $x$ is at most $x$. For a half it is at most one half, and for a tenth at most one tenth."
)
c.prose(
    "it is at most $x^3$. For a half that is $(1/2)^3$, or one eighth, and for a tenth it is one thousandth."
)
c.holds(
    "1.5: the two rules hold on many coins, for many shares",
    all(
        ride.ever_down(2 * pp - 1, pp, x, [1500])[1500] <= x
        and ride.ever_down(pp - 0.5, pp, x, [1500])[1500] <= x**3
        for pp in (0.51, 0.55, 0.6, 0.7, 0.9)
        for x in (0.75, 0.5, 0.25, 0.1)
    ),
)
# the steps of the lab on 1.4
c.prose(
    "The chance of being behind falls from <> after 10 tosses to <> after 100 and <> after 500.",
    heads_below(10, share_ahead(0.2)),
    heads_below(100, share_ahead(0.2)),
    heads_below(500, share_ahead(0.2)),
)
c.prose(
    "The chance of being behind is still <>, about one gambler in six.",
    heads_below(10_000, share_ahead(0.02), 0.51),
)
c.holds("1.4: one in six", 5.5 < 1 / heads_below(10_000, share_ahead(0.02), 0.51) < 6.5)
# the long run of 1.5, and the steps of its lab
far = ride.falls_from_most(0.2, 0.6, 0.5, [10, 100])
c.prose("| <> after 100 tosses | levels off", half[0.2][100])
c.prose("| <> after 100 tosses | goes to 1, at every stake above 0 |", far[100])
c.prose("At a stake of 40% it is <> after 1,000 tosses.", half[0.4][1000])
c.prose(
    "The chance of having been down to half of the start rises from <> to <> after 100 tosses, and then levels off at <>. The chance of a fall to half of the most held is <> after 10 tosses, and <> after 100.",
    half[0.2][10],
    half[0.2][100],
    half[0.2][10_000],
    far[10],
    far[100],
)
c.prose(
    "Now the first chance levels off at <>. The second one still goes to 1, only later: it is <> after 100 tosses, <> after 500, and <> after 1,000.",
    half[0.1][10_000],
    small_stake[100],
    small_stake[500],
    small_stake[1000],
)
c.prose(
    "on our coin it cuts your chance of ever being down to half of your start from <> to <>.",
    half[0.2][10_000],
    half[0.1][10_000],
)
# the exercises of 1.5
quarter = {f: ride.ever_down(f, 0.7, 0.25, [10_000])[10_000] for f in (0.4, 0.2)}
c.prose(
    "there the chance is at most $x^3 = (1/4)^3 = 1/64$, which is <>. The exact chances are <> and <>.",
    0.25**3,
    quarter[0.4],
    quarter[0.2],
)
c.prose(
    r"so you would be down to $0.8 \times 0.6 = <>$ of it, and not to $0.8 \times 0.8 = <>$.",
    0.8 * 0.6,
    0.8 * 0.8,
)
c.prose(
    r"At 10% the growth rate is $0.6 \log 1.1 + 0.4 \log 0.9 = <>$ if the coin is as good as they say, and $0.55 \log 1.1 + 0.45 \log 0.9 = <>$ if it is only 55%.",
    mu(0.1),
    mu(0.1, 0.55),
)
c.prose(
    r"At 20% it is <> for the 60% coin and $0.55 \log 1.2 + 0.45 \log 0.8 = <>$ for the 55% coin.",
    mu(0.2),
    mu(0.2, 0.55),
)

# Part 1.5: the four rules
c.prose(
    "If you stake 20%, your money shrinks when the coin in truth lands heads less than <> of the time. If you stake 10%, it shrinks only below <>.",
    share_ahead(0.2),
    share_ahead(0.1),
    about=True,
)
c.holds(
    "1.5: at the best stake one in 77 is behind after 500 tosses",
    76.5 < 1 / behind(500) < 77.5,
)
fall_on = {
    pp: ride.falls_from_most(0.2, pp, 0.5, [100])[100] for pp in (0.5, 0.55, 0.6)
}
c.prose(
    "the fall says very little about the coin, because at the best stake it happens to nearly everybody."
)
c.holds(
    "1.5: at a stake of 20% nearly everybody falls by half within 100 tosses, on a good coin or a bad one",
    all(0.98 < v for v in fall_on.values()),
)
# the lab opens with the game of the figure: the same draws, cut to four digits
kit = (REPO / "series/favorable-games/widgets/ridekit.js").read_text()
first = [int(u) for u in re.findall(r"\d+", kit.split("FIRST = [")[1].split("]")[0])]
c.holds(
    "1.5: the lab's first game is the figure's",
    first == [math.floor(10_000 * u) for u in np.random.default_rng(638).random(100)],
)
c.holds(
    "1.5: half of the edge grows about three quarters as fast, up to an edge of 60%",
    all(
        0.71
        < float(K.coin_growth(pp - 0.5, pp)) / float(K.coin_growth(2 * pp - 1, pp))
        < 0.7501
        for pp in np.arange(0.51, 0.801, 0.01)
    ),
)
c.holds(
    "1.5: a stake above the edge grows more slowly and falls deeper",
    all(
        mu(f) < mu(0.2)
        and ride.ever_down(f, 0.6, 0.5, [2000])[2000] > half[0.2][10_000]
        for f in (0.25, 0.3, 0.35, 0.4, 0.6)
    ),
)
c.holds(
    "1.5: with no edge every stake shrinks your money",
    all(mu(f, pp) < 0 for pp in (0.3, 0.45, 0.5) for f in np.linspace(0.01, 0.99, 50)),
)
rows.extend(c.results)

print(f"\n{sum(rows)}/{len(rows)} checks passed")
raise SystemExit(0 if all(rows) else 1)
