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
from scipy.stats import binom

POST = (
    Path(__file__).resolve().parents[3]
    / "posts/favorable-games-wealthy-friend/index.qmd"
)
TEXT = re.sub(r"\s+", " ", POST.read_text())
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
seed = int(re.search(r"random\.seed\((\d+)\)\nheads, total", POST.read_text()).group(1))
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
    say(f"{name}: mean of the square", s, square, 5e-5)
    say(f"{name}: variance", s - m * m, variance, 5e-5)
    say(f"{name}: standard deviation", math.sqrt(s - m * m), sd, 5e-4)
say("W on heads", ln(1.2), 0.1823, 5e-5)
say("W on tails", ln(0.8), -0.2231, 5e-5)
say("what a head is worth in logs", ln(1.2) - ln(0.8), 0.4055, 5e-5)
say("0.18232 + 0.22314 (as printed)", 0.18232 + 0.22314, 0.40546, 1e-9)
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
say("1.04^2", 1.04**2, 1.0816, 1e-12)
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
say("1.04^100", 1.04**100, 50.50, 0.006)
say("sd of the fortune", math.sqrt(1.12**100 - 1.04**200), 285, 0.5)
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

print(f"\n{sum(rows)}/{len(rows)} checks passed")
raise SystemExit(0 if all(rows) else 1)
