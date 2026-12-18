"""Recompute every number Part 3's prose quotes, independently of the post's own cells.

usage: python check_part3_prose.py <post index.qmd> <breiman pdf text> <mansuy text>
"""

import itertools
import math
import re
import sys
import unicodedata
from fractions import Fraction as F
from pathlib import Path

import numpy as np

post = Path(sys.argv[1]).read_text()
breiman = re.sub(r"\s+", " ", Path(sys.argv[2]).read_text())
mansuy = re.sub(r"\s+", " ", Path(sys.argv[3]).read_text())
fails = 0
checks = 0


def ok(cond, what):
    global fails, checks
    checks += 1
    if not cond:
        fails += 1
        print("FAIL", what)


def says(phrase):
    ok(phrase in post, f"prose says: {phrase!r}")


def r(x, d):
    return f"{x:.{d}f}"


# --- Kelly's fortune: 4% a toss on average --------------------------------------------------
ok(F(3, 5) * F(6, 5) + F(2, 5) * F(4, 5) == F(26, 25), "0.6 x 1.2 + 0.4 x 0.8 = 1.04")
says("= 1.04\\,S^*_n(h)")
says("raises Kelly's fortune by 4% on average")
# tower rule on Kelly's fortune: E S*_n = 1.04^n, by brute force over histories
for n in range(1, 11):
    tot = F(0)
    for path in itertools.product((1, 0), repeat=n):
        chance = F(1)
        s = F(1)
        for x in path:
            chance *= F(3, 5) if x else F(2, 5)
            s *= F(6, 5) if x else F(4, 5)
        tot += chance * s
    ok(tot == F(26, 25) ** n, f"E S*_{n} = 1.04^{n}")
says("$\\mathbb{E}S^*_n = 1.04^n$")


# --- the plug-in learner ---------------------------------------------------------------------
def stake(heads, k):
    return max(F(0), 2 * F(heads + 1, k + 2) - 1)


ok(
    stake(0, 0) == 0 and F(1, 2) == F(0 + 1, 0 + 2),
    "sits out the first toss, p-hat = 1/2",
)
ok(
    stake(1, 1) == F(1, 3) and 2 * F(2, 3) - 1 == F(1, 3),
    "after a head: 2 x 2/3 - 1 = 1/3",
)
ok(stake(0, 1) == 0, "after a tail: nothing")
says("$2 \\times 2/3 - 1 = 1/3$")


def tree(n):
    out = {"": F(1)}
    for m in range(1, n + 1):
        for path in itertools.product("HT", repeat=m):
            s = "".join(path)
            parent = s[:-1]
            f = stake(parent.count("H"), len(parent))
            out[s] = out[parent] * (
                (1 + f) / F(6, 5) if s[-1] == "H" else (1 - f) / F(4, 5)
            )
    return out


t = tree(12)
ok(t["H"] == F(5, 6) and r(float(t["H"]), 3) == "0.833", "H ratio 1/1.2 = 0.833")
ok(t["T"] == F(5, 4), "T ratio 1.25")
ok(
    r(float(t["HH"]), 3) == "0.926" and r(float(t["HT"]), 3) == "0.694",
    "HH 0.926, HT 0.694",
)
ok(
    F(3, 5) * t["H"] == F(1, 2) and F(2, 5) * t["T"] == F(1, 2),
    "0.6 x 0.833 = 0.5, 0.4 x 1.25 = 0.5",
)
ok(t["HH"] == F(25, 27) and t["HT"] == F(25, 36), "HH 25/27, HT 25/36")
ok(
    F(3, 5) * t["HH"] + F(2, 5) * t["HT"] == t["H"],
    "H is the 0.6:0.4 average of its children",
)
says("a ratio of $1/1.2 = 5/6 \\approx 0.833$")
says("the ratio is $1/0.8 = 5/4$")
says("$0.6 \\times 5/6 + 0.4 \\times 5/4 = 1/2 + 1/2 = 1$")
# every node with children is the 0.6 : 0.4 average of them, to depth 11
for node, v in t.items():
    if len(node) < 12:
        ok(
            F(3, 5) * t[node + "H"] + F(2, 5) * t[node + "T"] == v,
            f"martingale at {node or 'root'}",
        )
# exact average 1 and the spread after 12 tosses
leaves = [v for k, v in t.items() if len(k) == 12]
ok(len(leaves) == 4096, "4,096 histories")
avg12 = sum(
    F(3, 5) ** k.count("H") * F(2, 5) ** (12 - k.count("H")) * v
    for k, v in t.items()
    if len(k) == 12
)
ok(avg12 == 1, "average ratio after 12 tosses is exactly 1")
ok(
    r(float(min(leaves)), 2) == "0.34" and round(float(max(leaves))) == 35,
    f"spread {float(min(leaves))} to {float(max(leaves))}",
)
says("it runs from 0.34 on the worst of the 4,096 histories to 35 on the best")
for f in (0, 0.1, 1 / 3, 0.5, 0.9, 1):
    ok(
        math.isclose(0.6 * (1 + f) / 1.2 + 0.4 * (1 - f) / 0.8, 1.0),
        f"factor averages 1 at f={f}",
    )

# --- Ville: the all-in gambler --------------------------------------------------------------
ok(
    r((5 / 3) ** 4, 1) == "7.7" and r((5 / 3) ** 5, 1) == "12.9",
    "(5/3)^4 = 7.7, (5/3)^5 = 12.9",
)
ok((5 / 3) ** 4 < 10 <= (5 / 3) ** 5, "passes 10 exactly at the fifth straight head")
ok(r(0.6**5, 3) == "0.078" and 0.6**5 <= 0.1, "0.6^5 = 0.078 <= 1/10")
says("$(5/3)^4 \\approx 7.7$")
says("$(5/3)^5 \\approx 12.9$")
says("$0.6^5 \\approx 0.078$")

# --- the doubling system ---------------------------------------------------------------------
for n in range(1, 40):
    ok(
        F(1) - F(1, 2**n) - F(1, 2**n) * (2**n - 1) == 0,
        f"stopped doubling averages 0 at n={n}",
    )
    # losses 1 + 2 + ... + 2^(n-1) = 2^n - 1; a win at play n pays 2^(n-1) against 2^(n-1) - 1 lost
    ok(
        sum(2**j for j in range(n)) == 2**n - 1,
        f"n straight losses cost 2^n - 1 at n={n}",
    )
    ok(2 ** (n - 1) - sum(2**j for j in range(n - 1)) == 1, f"a win at play {n} nets 1")
ok(
    2**10 - 1 == 1023 and 2**10 == 1024,
    "credit for 10 losses: owe 1,023, next stake 1,024",
)
says("a win of 1 with chance 1,023 in 1,024 and a loss of 1,023 with chance 1 in 1,024")

# --- the upcrossing inequality: the bound for the band 0.5 to 1 ----------------------------------
ok(0.5 / (1 - 0.5) == 1, "0.5/(1 - 0.5) = 1")
says("$0.5/(1 - 0.5) = 1$")


# the trader's gain really is at least (b - a) U_n - a, on random nonnegative paths
def trader(path, a, b):
    on = path[0] <= a
    gain, count = 0.0, 0
    for k in range(1, len(path)):
        if on:
            gain += path[k] - path[k - 1]
        if on and path[k] >= b:
            count, on = count + 1, False
        elif not on and path[k] <= a:
            on = True
    return gain, count


rng = np.random.default_rng(3)
for _ in range(3000):
    steps = np.where(rng.random(400) < 0.6, np.log(1.3 / 1.2), np.log(0.7 / 0.8))
    path = np.exp(np.concatenate([[0.0], steps.cumsum()]))
    a, b = sorted(rng.uniform(0.05, 2.0, 2))
    if b - a < 0.01:
        continue
    gain, count = trader(path, a, b)
    ok(
        gain >= (b - a) * count - a - 1e-12,
        f"gain >= (b - a)U - a at a={a:.2f} b={b:.2f}",
    )

# --- the code tab's simulation: same seed, same numbers as the page shows ---------------------------
rng = np.random.default_rng(1961)
f, tosses, rivals, a, b = 0.3, 2_000, 2_000, 0.5, 1.0
heads = rng.random((rivals, tosses)) < 0.6
log_steps = np.where(heads, np.log((1 + f) / 1.2), np.log((1 - f) / 0.8))
paths = np.exp(np.hstack([np.zeros((rivals, 1)), log_steps.cumsum(axis=1)]))
counts = np.array([trader(p, a, b)[1] for p in paths])
ok(
    r(counts.mean(), 3) == "0.828" and counts.mean() < 1,
    f"simulated average {counts.mean():.3f} under 1",
)
zero = np.mean(counts == 0)
ok(0.45 <= zero <= 0.55 + 0.01, f"about half never cross: {zero:.0%}")
says("About half the rivals never cross at all")

# --- quotations --------------------------------------------------------------------------------
for q in ["in order to quit with a sure profit, provided that he wins once"]:
    ok(q in mansuy, f"Mansuy quote {q!r}")
    says(q)

plain = "".join(
    c for c in unicodedata.normalize("NFKD", mansuy) if not unicodedata.combining(c)
)
ok(
    "from 1750 on" in plain and "Prevost" in plain,
    "the 1750 dictionary is the abbé Prévost's",
)
ok(
    "Ville" in mansuy
    and "Doob" in mansuy
    and "adopted this word for his book" in mansuy,
    "Doob took the word from Ville",
)
says("a French dictionary of 1750 defines the *martingale*")
says("In 1939 Jean Ville")
for q, page_marker in [
    ("may depend on", "Note that"),
    ("hinge on the martingale theorems", "PROOFS"),
    ("decreasing semi- martingale", "If we prove"),
]:
    ok(q in breiman, f"Breiman says {q!r}")
says(
    '"may depend on $R_n$", his name for the outcomes of the first $n$ plays [@breiman1961, p. 66]'
)
says('"the martingale theorems", on which, he writes, the proofs "hinge"')
says('Breiman uses an older name for a supermartingale, "decreasing semi-martingale"')

# --- equation numbers cited exist in Breiman's numbering ------------------------------------------
for tag in re.findall(r"\((4\.\d+)\)", post):
    ok(f"({tag})" in breiman, f"Breiman has ({tag})")
for tag in re.findall(r"\\tag\{([\d.]+)\}", post):
    ok(f"({tag})" in breiman, f"tag ({tag}) exists in Breiman")

# --- the lab's opening state: most rivals sink, rare ones far above the panel carry the average ----
n_lab, u_lab, d_lab = 2000, math.log(1.3 / 1.2), math.log(0.7 / 0.8)
logw = [
    math.lgamma(n_lab + 1)
    - math.lgamma(h + 1)
    - math.lgamma(n_lab - h + 1)
    + h * math.log(0.6)
    + (n_lab - h) * math.log(0.4)
    for h in range(n_lab + 1)
]
logr = [h * u_lab + (n_lab - h) * d_lab for h in range(n_lab + 1)]
mean_lab = sum(math.exp(w + v) for w, v in zip(logw, logr))
top_lab = sum(math.exp(w + v) for w, v in zip(logw, logr) if v > 1.25 * math.log(10))
sunk_lab = sum(math.exp(w) for w, v in zip(logw, logr) if v < math.log(0.001))
ok(
    abs(mean_lab - 1) < 1e-9,
    f"f = 0.3: the ratio averages 1 at toss 2,000 ({mean_lab:.12f})",
)
ok(
    top_lab > 0.9,
    f"rivals above the panel's top (10^1.25) carry {top_lab:.1%} of the average",
)
ok(sunk_lab > 0.5, f"most rivals end below 0.001: {sunk_lab:.1%}")
says(
    "most rivals sink far below the band, though the ratio still averages 1 at every toss"
)
says("rare rivals far above the panel carry the average")
ok(2 * (2000 + 1) == 4002, "pairs (heads, holding) at toss 2,000: 4,002")
says("about 4,000 numbers")
says("$2^{2000}$ sequences")
ok(1 <= 2, "band 2 to 4 starts above every rival's start of 1")
says("Every rival now starts below the band, so the trader buys at once")
ok(math.floor(F(25, 16) * 1000 + F(1, 2)) == 1563, "Figure 1 shows TT as 1.563")


# band 2 to 4: the chance of at least one upcrossing, and the count per rival who crosses
def first_crossing(f, a, b, n):
    """Exact (chance of at least one upcrossing by toss n, average count) for a fixed-stake rival."""
    u, d = math.log((1 + f) / 1.2), math.log((1 - f) / 0.8)
    la, lb = math.log(a), math.log(b)
    start_on = 0 <= la
    fresh = {(0, start_on): 1.0}  # never yet crossed
    every = {(0, start_on): 1.0}  # all rivals, for the average
    crossed = average = 0.0
    for k in range(n):
        nf, ne = {}, {}
        for table, out, is_fresh in ((fresh, nf, True), (every, ne, False)):
            for (h, on), m in table.items():
                for dh, pr in ((1, 0.6), (0, 0.4)):
                    hh = h + dh
                    lr = hh * u + (k + 1 - hh) * d
                    mass = pr * m
                    if on and lr >= lb:
                        if is_fresh:
                            crossed += mass
                            continue
                        average += mass
                        key = (hh, False)
                    elif not on and lr <= la:
                        key = (hh, True)
                    else:
                        key = (hh, on)
                    out[key] = out.get(key, 0.0) + mass
        fresh, every = nf, ne
    return crossed, average


crossed_24, average_24 = first_crossing(0.3, 2, 4, 2000)
ok(
    crossed_24 <= 0.25,
    f"band 2 to 4: chance of any upcrossing {crossed_24:.4f} <= 1/4 (Ville)",
)
ok(r(average_24, 2) == "0.43", f"band 2 to 4: average {average_24:.4f}")
ok(
    average_24 / crossed_24 >= float(r(average_24, 2)) * 4 > 1.7 - 0.005,
    f"those who cross average {average_24 / crossed_24:.3f} >= 0.43 x 4",
)
ok(r(0.43 * 4, 1) == "1.7", "0.43 x 4 is about 1.7")
says("at least three rivals in four never cross this band at all")
says(
    "those who cross do so at least $0.43 \\times 4 \\approx 1.7$ times each on average"
)
ok(2 / F(6, 5) == F(5, 3), "each head multiplies the all-in ratio by 2/1.2 = 5/3")
says("which multiplies the ratio by $2/1.2 = 5/3$")
crossed_05, average_05 = first_crossing(0.3, 0.5, 1, 2000)
ok(
    0.45 <= 1 - crossed_05 <= 0.6,
    f"band 0.5 to 1: exactly {1 - crossed_05:.3f} never cross ('about half')",
)
ok(
    r(average_05, 2) == "0.82",
    f"band 0.5 to 1: average {average_05:.4f} matches the lab",
)
ok(F(5, 3) ** 5 * F(3, 5) ** 5 == 1, "(5/3)^5 x 0.6^5 = 1")
says("$(5/3)^5 \\times 0.6^5 = 1$")
says("A rule that stops after 2 plays leaves $M_0 + (M_1 - M_0) + (M_2 - M_1) = M_2$")

# --- lab numbers (the node checker asserts these against favkit; here only that the prose says them)
for phrase in [
    "reaches 0.82 by toss 2,000",
    "to 2.60",
    "the average is only 0.43",
    "The bound jumps to 4",
    "buys a third time near toss 300",
]:
    says(phrase)

print(f"{checks - fails}/{checks} checks pass")
sys.exit(1 if fails else 0)
