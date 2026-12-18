"""Recompute every number Part 5's prose and captions write by hand, next to the text that quotes it.

The lab's tiles are formatted as favkit.js's learnerTiles formats them; check_part5.mjs reads
the same tiles from the widget's own code.
"""

import math
import re
from pathlib import Path

import numpy as np
from favgames import kelly as K
from favgames import learners as Lr
from scipy.stats import binom

POST = Path(__file__).resolve().parents[3] / "posts/favorable-games-magnitude/index.qmd"
TEXT = re.sub(r"\s+", " ", POST.read_text())
ln = math.log
rows = []


def say(text, value, quoted, tol):
    ok = abs(value - quoted) <= tol
    rows.append(ok)
    print(f"{'ok  ' if ok else 'FAIL'} {text:<62} {value:.6g}  (prose {quoted})")


def holds(text, ok):
    rows.append(bool(ok))
    print(f"{'ok  ' if ok else 'FAIL'} {text}")


def appears(snippet):
    ok = re.sub(r"\s+", " ", snippet) in TEXT
    rows.append(ok)
    print(f"{'ok  ' if ok else 'FAIL'} in the post: {snippet[:62]}")


def tile_lead(x):
    """favkit.js fmtLead: two significant figures below 9.5, else a whole number."""
    if x < 9.5:
        return f"{x:.{1 - math.floor(math.log10(x))}f}"
    return f"{round(x):,}"


def tiles(p, n):
    return (
        tile_lead(Lr.median_lead("plugin", n, p)),
        tile_lead(Lr.median_lead("twocoin", n, p)),
        f"{Lr.average_log_lead('plugin', n, p):.2f}",
        f"{Lr.average_log_lead('twocoin', n, p):.2f}",
    )


def shortfall(f, p):
    """A stake f on heads at even money falls short of Kelly by mu* - mu(f)."""
    return float(K.coin_growth_star(p) - K.coin_growth(f, p))


p, q = 0.6, 0.4
mu_star = float(K.coin_growth_star(p))

# the on-ramp and the description
say(
    "median lead over the plug-in learner at 2,000: 29",
    Lr.median_lead("plugin", 2000, p),
    29,
    0.5,
)
say("... at 100,000: 205", Lr.median_lead("plugin", 100_000, p), 205, 0.5)
appears(
    "Kelly's median lead over the learner, the multiple that half of all runs reach, is 29 after 2,000 tosses and 205 after 100,000"
)
appears("Kelly's median lead is 29 after 2,000 tosses and 205 after 100,000")
for n_, m_ in ((2000, 29), (100_000, 205)):
    hh = np.arange(n_ + 1)
    lead_ = np.exp(Lr.plugin_log_lead(n_, hh, p))
    med_ = Lr.median_lead("plugin", n_, p)
    holds(
        f"half of all runs reach the median lead at {n_:,} ({med_:.2f}, quoted {m_})",
        binom.pmf(hh, n_, p)[lead_ >= med_ * (1 - 1e-12)].sum() >= 0.5,
    )
lead_300 = 2 / (1 + (q / p) ** (2 * np.arange(301) - 300))
holds(
    "after a few hundred tosses (300), lead >= 1.95 on > 99% of runs",
    binom.pmf(np.arange(301), 300, p)[lead_300 >= 1.95].sum() > 0.99,
)

# Kelly's lead grows by one random gap per play
say("30% gains on a head: 1.3 against 1.2", 1 + 0.3, 1.3, 1e-12)
say("Kelly on a tail: 0.8", 1 - (p - q), 0.8, 1e-12)
say("stake 30% acts as if heads had chance 0.65", (1 + 0.3) / 2, 0.65, 1e-12)
say(
    "0.6 log(1.2/1.3) + 0.4 log(0.8/0.7) = 0.005387",
    0.6 * ln(1.2 / 1.3) + 0.4 * ln(0.8 / 0.7),
    0.005387,
    5e-7,
)
say("shortfall of a 30% stake = 0.005387", shortfall(0.3, p), 0.005387, 5e-7)
say("... = KL(0.6 || 0.65)", float(K.kl_bernoulli(p, 0.65)), shortfall(0.3, p), 1e-15)
say("stake 10% acts as if heads had chance 0.55", (1 + 0.1) / 2, 0.55, 1e-12)
say("shortfall of a 10% stake = 0.005094", shortfall(0.1, p), 0.005094, 5e-7)
holds(
    "10 points below Kelly costs about as much as 10 above (within 10%)",
    abs(shortfall(0.1, p) / shortfall(0.3, p) - 1) < 0.1,
)
appears(
    "staking 10 points below Kelly's 20% costs about as much as staking 10 points above it"
)
say("1,000 tosses x 0.005387 = 5.39", 1000 * shortfall(0.3, p), 5.39, 0.005)
say("e^5.39 ≈ 220", math.exp(1000 * shortfall(0.3, p)), 220, 2)
hh = np.arange(1001)
lead_30 = hh * ln(1.2 / 1.3) + (1000 - hh) * ln(0.8 / 0.7)
holds(
    "the 30% stake's median log lead after 1,000 tosses is 1,000 x 0.005387 (h = 600)",
    binom.pmf(hh, 1000, p)[lead_30 >= lead_30[600] - 1e-12].sum() >= 0.5
    and binom.pmf(hh, 1000, p)[lead_30 <= lead_30[600] + 1e-12].sum() >= 0.5,
)
holds(
    "for the 30% stake the median log lead equals the average, 1,000 x shortfall",
    abs(lead_30[600] - 1000 * shortfall(0.3, p)) < 1e-9,
)
appears("since for this rival the median log lead equals the average")
say(
    "median lead at 1,000 tosses (600 heads) ≈ 220",
    math.exp(600 * ln(1.2 / 1.3) + 400 * ln(0.8 / 0.7)),
    220,
    2,
)
holds(
    "Kelly's split (p, q) has rate p log 2p + q log 2q",
    abs(p * ln(2 * p) + q * ln(2 * q) - mu_star) < 1e-15,
)

# Theorem 3's footnote
say("all-in on a head, then Kelly: 2/1.2 = 5/3", 2 / 1.2, 5 / 3, 1e-12)

# betting by beliefs: heads then tails
say("plug-in gives the head 1/2", Lr.plugin_belief(0, 0), 0.5, 1e-12)
say("after a head its estimate is 2/3", Lr.plugin_belief(1, 1), 2 / 3, 1e-12)
say(
    "the sequence gets 1/2 x 1/3 = 1/6",
    0.5 * (1 - Lr.plugin_belief(1, 1)),
    1 / 6,
    1e-12,
)
say("the learner holds 4 x 1/6 = 2/3", 4 / 6, 2 / 3, 1e-12)
say("Kelly holds 4 x 0.24 = 0.96", 4 * p * q, 0.96, 1e-12)
ht = Lr.follow([1, 0], p)
say(
    "HT: lead over the plug-in learner 1.44, by betting",
    math.exp(ht["plugin"][-1]),
    1.44,
    1e-12,
)
say("HT: (n + 1) C(n, h) p^h q^t = 3 x 2 x 0.24 = 1.44", 3 * 2 * 0.24, 1.44, 1e-12)
say(
    "HT: the true chance of one head in two tosses is 0.48",
    binom.pmf(1, 2, p),
    0.48,
    1e-12,
)
say("HT: 0.48 / (1/3) = 1.44", binom.pmf(1, 2, p) * 3, 1.44, 1e-12)
appears("On heads then tails that is $0.48 \\div \\tfrac13 = 1.44$, as before.")

# the two-coin learner
say(
    "after a head the weight on the 60% coin is 0.6",
    0.5 * p / (0.5 * p + 0.5 * q),
    0.6,
    1e-12,
)
say("after a head it gives the tail 0.48", 1 - Lr.two_coin_belief(1, 1, p), 0.48, 1e-12)
# chance that tails ever take the lead (h - t reaches -1), by toss 50 and by toss 10,000
walk = {0: 1.0}
hit = 0.0
by_50 = None
for toss in range(1, 10_001):
    nxt = {}
    for d, c in walk.items():
        for step, w_ in ((1, p), (-1, q)):
            if d + step == -1:
                hit += c * w_
            else:
                nxt[d + step] = nxt.get(d + step, 0.0) + c * w_
    walk = {d: c for d, c in nxt.items() if c > 1e-300}
    if toss == 50:
        by_50 = hit
say("tails take the lead in q/p = 2/3 of runs", hit, 2 / 3, 1e-6)
holds("... which is most runs", hit > 0.5)
holds(f"usually early on: {by_50 / hit:.0%} of those by toss 50", by_50 / hit > 0.8)
appears("Tails outnumber heads at some point in most runs, usually early on")
say("the sequence gets 1/2 x 0.48 = 0.24, Kelly's chance", 0.5 * 0.48, p * q, 1e-12)
say(
    "HT: lead over the two-coin learner 1, by betting",
    math.exp(ht["twocoin"][-1]),
    1.0,
    1e-12,
)
say("heads lead tails by about 20 per 100 tosses", 100 * (p - q), 20, 1e-9)
say(
    "first shortfall = mu* = 0.0201",
    Lr.average_shortfall("twocoin", 1, p),
    0.0201,
    5e-5,
)
holds(
    "... and equals mu*", abs(Lr.average_shortfall("twocoin", 1, p) - mu_star) < 1e-15
)
say(
    "two-coin shortfall at toss 100 ≈ 0.0013",
    Lr.average_shortfall("twocoin", 100, p),
    0.0013,
    5e-5,
)
say(
    "two-coin shortfall at toss 1,000 ≈ 5e-12",
    Lr.average_shortfall("twocoin", 1000, p) / 1e-12,
    5,
    0.5,
)
say(
    "summed shortfall rises to log 2 = 0.693",
    Lr.average_log_lead("twocoin", 100_000, p),
    0.693,
    5e-4,
)
holds(
    "paid in the first few hundred tosses: 0.68 by toss 500",
    Lr.average_log_lead("twocoin", 500, p) > 0.68,
)
holds(
    "the two-coin lead never exceeds 2, at any head count up to 2,000",
    np.all(Lr.two_coin_log_lead(2000, np.arange(2001), p) <= ln(2) + 1e-12),
)

# the plug-in learner
rng = np.random.default_rng(5)
run = (rng.random(400) < p).astype(int)
lead_run = Lr.follow(run, p)["plugin"][-1]
holds(
    "betting toss by toss gives (n + 1) P(h heads) on a random run",
    abs(lead_run - ln(401 * binom.pmf(run.sum(), 400, p))) < 1e-9,
)
# Betting toss by toss, the plug-in learner's chances of all 2^10 sequences of 10 tosses,
# grouped by head count: each count gets 1/11, whatever the order of the tosses.
by_count = np.zeros(11)
for code in range(2**10):
    seq = [(code >> i) & 1 for i in range(10)]
    chance, h = 1.0, 0
    for k, head in enumerate(seq):
        b = float(Lr.plugin_belief(k, h))
        chance *= b if head else 1 - b
        h += head
    by_count[h] += chance
holds(
    "n = 10: the plug-in learner gives every head count 1/(n + 1)",
    np.allclose(by_count, 1 / 11, rtol=1e-12),
)
appears("the learner spreads its chances evenly over the $n + 1$ possible head counts")
say(
    "sqrt(n/(2 pi p q)) at 2,000 ≈ 36", math.sqrt(2000 / (2 * math.pi * p * q)), 36, 0.5
)
say("the largest lead at 2,000 ≈ 36", Lr.max_plugin_lead(2000, p), 36, 0.5)
say("against a median lead of 29", Lr.median_lead("plugin", 2000, p), 29, 0.5)
say("LIL footnote: 2 x 1.05 = 2.1", 2 * 1.05, 2.1, 1e-12)
k = 101  # toss k, with k - 1 = 100 tosses seen
h = np.arange(k)
est = (h + 1) / (k + 1)
sd = math.sqrt(
    np.sum(binom.pmf(h, k - 1, p) * (est - np.sum(binom.pmf(h, k - 1, p) * est)) ** 2)
)
say(
    "the estimate misses p by about sqrt(pq/k) (k = 101)",
    sd / math.sqrt(p * q / k),
    1,
    0.03,
)
say(
    "a small miss d falls short by about d^2/(2pq) (d = 0.01)",
    float(K.kl_bernoulli(p, p + 0.01)) / (0.01**2 / (2 * p * q)),
    1,
    0.03,
)
say(
    "plug-in shortfall at toss 100 ≈ 0.0049",
    Lr.average_shortfall("plugin", 100, p),
    0.0049,
    5e-5,
)
say(
    "plug-in shortfall at toss 1,000 ≈ 0.0005",
    Lr.average_shortfall("plugin", 1000, p),
    0.0005,
    5e-5,
)
say(
    "... close to 1/(2k) at toss 1,000",
    Lr.average_shortfall("plugin", 1000, p) * 2000,
    1,
    0.05,
)
say(
    "average log lead at 2,000 = 3.10",
    Lr.average_log_lead("plugin", 2000, p),
    3.10,
    0.005,
)
say(
    "average log lead at 100,000 = 5.05",
    Lr.average_log_lead("plugin", 100_000, p),
    5.05,
    0.005,
)
say("1/2 log 50 = 1.96", 0.5 * ln(50), 1.96, 0.005)
say(
    "the difference 5.05 - 3.10 ≈ 1/2 log 50",
    Lr.average_log_lead("plugin", 100_000, p) - Lr.average_log_lead("plugin", 2000, p),
    0.5 * ln(50),
    0.005,
)

# the lab, read as the prose tells readers to read it
holds(
    "p = 0.6, toss 2,000: tiles 29, 2.0, 3.10, 0.69",
    tiles(0.6, 2000) == ("29", "2.0", "3.10", "0.69"),
)
holds(
    "p = 0.6, toss 100,000: tiles 205, 2.0, 5.05, 0.69",
    tiles(0.6, 100_000) == ("205", "2.0", "5.05", "0.69"),
)
holds(
    "in nearly every run almost twice as rich at 2,000: P(lead >= 1.95) > 0.999",
    binom.pmf(np.arange(2001), 2000, p)[2 * np.arange(2001) - 2000 >= 10].sum() > 0.999,
)
first_off = next(
    kk for kk in range(1, 5000) if Lr.average_shortfall("twocoin", kk, p) < 1e-6
)
say(
    "two-coin shortfall leaves the panel (1e-6) within a few hundred tosses",
    first_off,
    450,
    150,
)
# The lower panel spans six decades in 140 px; the grey band is 7 px wide and the curve
# 2.4 px, so the curve lies wholly inside the band when it is within 2.3 px of 1/(2k).
INSIDE = 2.3 / (140 / 6)  # in decades
band_ks = np.unique(
    np.r_[np.arange(1, 400), np.round(np.logspace(2.6, 5, 60)).astype(int)]
)
off_band = [
    kk
    for kk in band_ks
    if abs(math.log10(Lr.average_shortfall("plugin", int(kk), p) * 2 * kk)) >= INSIDE
]
holds(
    f"p = 0.6: the plug-in shortfall is inside the band from toss {max(off_band) + 1} on",
    6 <= max(off_band) + 1 <= 14,
)
appears(
    "joins the wide grey line, $1/(2k)$, by about the tenth toss and runs inside it"
)
early = [Lr.average_shortfall("plugin", kk, p) for kk in range(1, 11)]
peak = int(np.argmax(early)) + 1
holds(
    f"the plug-in shortfall rises over the first few tosses (peak at toss {peak})",
    early[0] < early[1] < early[peak - 1] and 2 <= peak <= 5,
)
appears("rises over the first few tosses, as its early estimates swing wide")
t051 = tiles(0.51, 2000)
holds(
    "p = 0.51, toss 2,000: two-coin tiles 1.7 and 0.29",
    (t051[1], t051[3]) == ("1.7", "0.29"),
)
holds("p = 0.51, toss 10,000: two-coin lead 2.0", tiles(0.51, 10_000)[1] == "2.0")
holds(
    "p = 0.51, toss 100,000: two-coin summed shortfall 0.69",
    tiles(0.51, 100_000)[3] == "0.69",
)
for n_ in (2000, 100_000):
    ratio = Lr.median_lead("plugin", n_, 0.51) / Lr.median_lead("plugin", n_, 0.6)
    holds(
        f"the plug-in lead barely changes from 0.6 to 0.51 at {n_:,} ({ratio:.3f})",
        abs(ratio - 1) < 0.03,
    )
holds("p = 0.9, toss 2,000: plug-in 47", tiles(0.9, 2000)[0] == "47")
holds(
    "a lopsided coin's head count spreads less: sqrt(npq) at 0.9 < at 0.6",
    0.9 * 0.1 < p * q,
)
appears("the tiles read 29 and 2.0")
appears("The plug-in learner's tile climbs to 205 and its summed shortfall to 5.05")
appears("the two-coin learner's tiles stay at 2.0 and 0.69")
appears("tiles read only 1.7 and 0.29")
appears(
    "barely changes between coins of 0.51 and 0.6, but at 0.9 it reaches 47 by toss 2,000"
)

# case A
say("p_min on the 60% coin is 0.4", min(p, q), 0.4, 1e-12)

# the (4.9) callout
eta = 0.06
alpha, beta = ln(1 - (p - q)), ln(2)
say("a stake of 0.5 falls short by 0.0541", shortfall(0.5, p), 0.0541, 5e-5)
holds("... below eta = 0.06", shortfall(0.5, p) < eta)
say("a tail leaves it log(0.8/0.5) = 0.470 behind", ln(0.8 / 0.5), 0.470, 5e-4)
say("eta/p_min = 0.06/0.4 = 0.15", eta / 0.4, 0.15, 1e-12)
holds("0.470 > 0.15: Breiman's (4.9) fails", ln(0.8 / 0.5) > eta / 0.4)
say("alpha = log 0.8 = -0.223", alpha, -0.223, 5e-4)
say("beta = log 2 = 0.693", beta, 0.693, 5e-4)
say("(0.06 + 0.693 + 0.223)/0.4 = 2.44", (eta + beta - alpha) / 0.4, 2.44, 0.005)
fs = np.linspace(-0.999, 0.999, 3997)  # negative stakes back tails
gaps = np.array([[ln(1.2 / (1 + f)), ln(0.8 / (1 - f))] for f in fs])
within = np.array([shortfall(f, p) for f in fs]) < eta
holds("every gap is at least alpha - beta", np.all(gaps >= alpha - beta - 1e-12))
holds(
    "below eta, every gap is below (eta + beta - alpha)/p_min",
    np.all(gaps[within] < (eta + beta - alpha) / 0.4),
)

# the figure's caption and labels
say(
    "caption: a 30% stake falls short by 0.0054 each time",
    shortfall(0.3, p),
    0.0054,
    5e-5,
)
appears("falls short by 0.0054 each time")

print(f"{sum(rows)}/{len(rows)} prose numbers check out")
