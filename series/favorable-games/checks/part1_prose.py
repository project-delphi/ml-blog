"""Recompute every number Part 1's prose writes by hand, next to the text that quotes it."""

import math
import re
from pathlib import Path

import numpy as np
from favgames import kelly as K
from scipy.stats import binom

POST = (
    Path(__file__).resolve().parents[3]
    / "posts/favorable-games-wealthy-friend/index.qmd"
)
ln = math.log
rows = []


def say(text, value, quoted, tol):
    ok = abs(value - quoted) <= tol
    rows.append(ok)
    print(f"{'ok  ' if ok else 'FAIL'} {text:<58} {value:.6g}  (prose {quoted})")


def holds(text, ok):
    rows.append(bool(ok))
    print(f"{'ok  ' if ok else 'FAIL'} {text}")


def appears(snippet):
    ok = re.sub(r"\s+", " ", snippet) in re.sub(r"\s+", " ", POST.read_text())
    rows.append(ok)
    print(f"{'ok  ' if ok else 'FAIL'} in the post: {snippet[:60]}")


p, q = 0.6, 0.4
# the all-in plan
say("1.2^10 ≈ 6.2", 1.2**10, 6.2, 0.05)
say("0.6^10 ≈ 0.00605", 0.6**10, 0.00605, 5e-6)
say("1 / 0.00605 ≈ 165 (as printed)", 1 / 0.00605, 165, 0.5)
say("once in 165 tries", 1 / 0.6**10, 165, 0.5)
say("1024 x 0.6^10 = 1.2^10", 1024 * 0.6**10, 1.2**10, 1e-9)
say("1.2^100 about 83 million", 1.2**100 / 1e6, 83, 0.5)
say("0.6^100 ≈ 6.5e-23", 0.6**100 / 1e-23, 6.5, 0.05)
# growth of a fraction
say("0.6 log 1.1 = 0.057", 0.6 * ln(1.1), 0.057, 5e-4)
say("0.4 log 0.9 = -0.042", 0.4 * ln(0.9), -0.042, 5e-4)
say("0.057 - 0.042 = 0.015 (as printed)", 0.057 - 0.042, 0.015, 1e-9)
say("mu(0.1) = 0.015", K.coin_growth(0.1, p), 0.015, 5e-4)
say("mu(0.1) = 0.0150 (four places, later)", K.coin_growth(0.1, p), 0.0150, 5e-5)
say("e^1.5 ≈ 4.5", math.exp(100 * K.coin_growth(0.1, p)), 4.5, 0.05)
say("E V_k = 1.02", 1 + 0.1 * (p - q), 1.02, 1e-9)
say("e^0.015 ≈ 1.015", math.exp(0.015), 1.015, 5e-4)
say("0.1094 - 0.0893 = 0.0201 (as printed)", 0.1094 - 0.0893, 0.0201, 1e-9)
say("1.1 x 0.9 = 0.99", 1.1 * 0.9, 0.99, 1e-9)
say("0.6 log 1.2 = 0.1094", 0.6 * ln(1.2), 0.1094, 5e-5)
say("0.4 log 0.8 = -0.0893", 0.4 * ln(0.8), -0.0893, 5e-5)
say("mu* = 0.0201", K.coin_growth_star(p), 0.0201, 5e-5)
say("doubles every ≈ 34 tosses", ln(2) / K.coin_growth_star(p), 34, 0.5)
say("mu(0.3) = 0.0147", K.coin_growth(0.3, p), 0.0147, 5e-5)
say("f_c ≈ 0.389", K.coin_critical(p), 0.389, 5e-4)
say("39% in the cover", K.coin_critical(p), 0.39, 5e-3)
holds("0.4 is a little past f_c", 0.4 > K.coin_critical(p))
holds("twice Kelly (0.4) already loses at p = 0.6", K.coin_growth(0.4, p) < 0)
# the lab
say("mu* = 0.02014 to five places", K.coin_growth_star(p), 0.02014, 5e-6)
say("e^{500 x 0.02014} ≈ 23,600", math.exp(500 * 0.02014), 23600, 50)
say("e^{500 mu*} ≈ 23,600", math.exp(500 * K.coin_growth_star(p)), 23600, 50)
say(
    "300 heads: 1.2^300 0.8^200 = e^{500 mu*}",
    300 * ln(1.2) + 200 * ln(0.8),
    500 * K.coin_growth_star(p),
    1e-9,
)
say("(1 + 0.2 x 0.39)^500 ≈ 2 x 10^16", (1 + 0.2 * 0.39) ** 500 / 1e16, 2.0, 0.05)
say("(1 + 0.2 x 0.6)^500 ≈ 4 x 10^24", (1 + 0.2 * 0.6) ** 500 / 1e24, 4.1, 0.05)
say(
    "300 heads at f = 0.6: 1.6^300 0.4^200 ≈ 4 x 10^-19",
    10 ** (300 * math.log10(1.6) + 200 * math.log10(0.4) + 19),
    4.4,
    0.05,
)
say(
    "300 heads at f = 0.39: e^{500 mu(0.39)} = 0.93",
    math.exp(500 * K.coin_growth(0.39, p)),
    0.93,
    5e-3,
)
say(
    "half Kelly costs about a quarter of the growth",
    1 - K.coin_growth(0.1, p) / K.coin_growth_star(p),
    0.25,
    0.02,
)
say(
    "1.5 Kelly costs about a quarter of the growth",
    1 - K.coin_growth(0.3, p) / K.coin_growth_star(p),
    0.25,
    0.025,
)
holds(
    "overbetting by 0.1 costs more than underbetting by 0.1",
    K.coin_growth(0.3, p) < K.coin_growth(0.1, p),
)
say("Kelly at p = 0.51 is 0.02", K.coin_kelly(0.51), 0.02, 1e-9)
say(
    "(1.04)^500 ≈ 3 x 10^8 at the Kelly fraction",
    (1 + 0.2 * 0.2) ** 500 / 1e8,
    3.3,
    0.05,
)
W51 = K.coin_growth(0.02, 0.51)
say("mu(0.02) at p = 0.51 is 0.0002", W51, 0.0002, 5e-6)
say("500 x 0.0002 = 0.1", 500 * W51, 0.1, 0.005)
sd51 = abs(math.log(1.02) - math.log(0.98)) * math.sqrt(0.51 * 0.49)
say("luck spreads 500 log fortunes by about 0.45", sd51 * math.sqrt(500), 0.45, 0.005)
say("per-toss standard deviation about 0.02", sd51, 0.02, 5e-4)
say("1.04^500 (as printed)", 1.04**500 / 1e8, 3.3, 0.05)
say("growth catches luck after about 10,000 tosses", (sd51 / W51) ** 2, 10000, 100)

# Proposition 1 on the coin with cash: two different best splits, same payouts
M_coin = K.payout_matrix([{0}, {1}, {0, 1}], [2.0, 2.0, 1.0], 2)
pc = np.array([p, q])
a = M_coin @ np.array([0.6, 0.4, 0.0])
b = M_coin @ np.array([0.2, 0.0, 0.8])
say("0.6/0.4 split pays 1.2 on heads", a[0], 1.2, 1e-12)
say("0.6/0.4 split pays 0.8 on tails", a[1], 0.8, 1e-12)
say("0.2 heads + 0.8 cash pays 1.2 on heads", b[0], 1.2, 1e-12)
say("0.2 heads + 0.8 cash pays 0.8 on tails", b[1], 0.8, 1e-12)
_, W_menu = K.solve(pc, M_coin)
say(
    "both reach the best growth with cash on the menu",
    K.growth([0.6, 0.4, 0.0], pc, M_coin),
    W_menu,
    1e-9,
)
say("and that best growth is mu*", W_menu, K.coin_growth_star(p), 1e-9)

# the race at fair odds
P = np.array([0.5, 0.3, 0.2])
m = np.array([0.55, 0.30, 0.15])
fair = 1 / m
for o, quoted in zip(fair, (1.82, 3.33, 6.67)):
    say("fair odds", o, quoted, 5e-3)
for v, quoted in zip(P * fair, (0.91, 1.00, 1.33)):
    say("payout P/m", v, quoted, 5e-3)
say("log argument 0.909", 0.5 * fair[0], 0.909, 5e-4)
say("log argument 1.333", 0.2 * fair[2], 1.333, 5e-4)
say("0.5 log 0.909 = -0.04766", 0.5 * ln(0.5 / 0.55), -0.04766, 5e-6)
say("0.2 log 1.333 = 0.05754", 0.2 * ln(0.2 / 0.15), 0.05754, 5e-6)
say("-0.04766 + 0.05754 = 0.00988 (as printed)", -0.04766 + 0.05754, 0.00988, 1e-9)
kl = float(np.sum(P * np.log(P / m)))
say("KL growth = 0.00988", kl, 0.00988, 5e-6)
say("about 0.0099", kl, 0.0099, 5e-5)
say("e^{100 x 0.0099} ≈ 2.7", math.exp(100 * 0.0099), 2.7, 0.05)
holds(
    "the favourite is horse 1, the outsider horse 3",
    np.argmax(m) == 0 and np.argmin(m) == 2,
)

# after the cut
cut = fair / 1.05
for o, quoted in zip(cut, (1.73, 3.17, 6.35)):
    say("odds after the cut", o, quoted, 5e-3)
say("log 1.05 = 0.0488", ln(1.05), 0.0488, 5e-5)
say("0.0099 - 0.0488 = -0.0389 (as printed)", 0.0099 - 0.0488, -0.0389, 1e-9)
lam_nc, W_nc = K.solve(P, np.diag(cut))
say(
    "best split after the cut is still P (max gap)",
    float(np.max(np.abs(lam_nc - P))),
    0.0,
    1e-9,
)
say("best growth after the cut = -0.0389", W_nc, -0.0389, 5e-5)
say("outsider 0.2 x 6.35 = 1.27", 0.2 * cut[2], 1.27, 5e-3)
say("favourite returns 0.87 per dollar after the cut", 0.5 * cut[0], 0.87, 5e-3)
say("horse 2 returns 0.95 per dollar after the cut", 0.3 * cut[1], 0.95, 5e-3)
M_cash = K.payout_matrix([{0}, {1}, {2}, {0, 1, 2}], [*cut, 1.0], 3)
_, W_cash = K.solve(P, M_cash)
holds(
    f"with cash the cut race is favourable again (mu* = {W_cash:.4f} > 0)", W_cash > 0
)


# the coin as a general game: heads at even money plus cash (the odds section is now Part 2's)
def growth_at(p_, o_, f_):
    return p_ * ln(1 + (o_ - 1) * f_) + (1 - p_) * ln(1 - f_)


for o_ in (2.0,):
    for f_ in (0.05, 0.2, 0.5):
        M_ = K.payout_matrix([{0}, {0, 1}], [o_, 1.0], 2)
        say(
            f"(2.4) at split (f, 1 - f) is mu(f) at odds o = {o_}, f = {f_}",
            K.growth([f_, 1 - f_], np.array([p, q]), M_),
            growth_at(p, o_, f_),
            1e-12,
        )
for f_ in (0.05, 0.2, 0.5):
    M_ = K.payout_matrix([{0}, {1}], [2.0, 2.0], 2)
    say(
        f"even money without cash: ((1+f)/2, (1-f)/2) gives mu(f) at f = {f_}",
        K.growth([(1 + f_) / 2, (1 - f_) / 2], np.array([p, q]), M_),
        K.coin_growth(f_, p),
        1e-12,
    )

# --- the moments of one play and of the fortune (2026-12-17 addition) ---

fK = 0.2
EV = p * (1 + fK) + q * (1 - fK)
EV2 = p * (1 + fK) ** 2 + q * (1 - fK) ** 2
VarV = EV2 - EV**2
muK = K.coin_growth(fK, p)
EW2 = p * ln(1 + fK) ** 2 + q * ln(1 - fK) ** 2
sigK = math.sqrt(p * q) * ln((1 + fK) / (1 - fK))
for p_, f_ in ((0.6, 0.2), (0.51, 0.02), (0.3, 0.7), (0.9, 0.05)):
    q_ = 1 - p_
    ev = p_ * (1 + f_) + q_ * (1 - f_)
    ev2 = p_ * (1 + f_) ** 2 + q_ * (1 - f_) ** 2
    mu_ = p_ * ln(1 + f_) + q_ * ln(1 - f_)
    ew2 = p_ * ln(1 + f_) ** 2 + q_ * ln(1 - f_) ** 2
    say(f"E V_k = 1 + f(p_k - q_k) at p={p_}, f={f_}", ev, 1 + f_ * (p_ - q_), 1e-12)
    say(
        f"Var V_k = 4 f^2 p_k q_k at p={p_}, f={f_}",
        ev2 - ev**2,
        4 * f_**2 * p_ * q_,
        1e-12,
    )
    say(
        f"Var W_k = p_k q_k log^2((1+f)/(1-f)) at p={p_}, f={f_}",
        ew2 - mu_**2,
        p_ * q_ * ln((1 + f_) / (1 - f_)) ** 2,
        1e-12,
    )
    for h in (0, 1):
        v = h * (1 + f_) + (1 - h) * (1 - f_)
        say(f"V_k = (1 - f) + 2f H_k, H={h}", v, (1 - f_) + 2 * f_ * h, 1e-12)
        w = h * ln(1 + f_) + (1 - h) * ln(1 - f_)
        say(
            f"W_k = log(1-f) + log((1+f)/(1-f)) H_k, H={h}",
            w,
            ln(1 - f_) + ln((1 + f_) / (1 - f_)) * h,
            1e-12,
        )
say("E V = 1.04 at Kelly", EV, 1.04, 1e-12)
say("E V^2 = 1.12", EV2, 1.12, 1e-12)
say("Var V = 0.0384", VarV, 0.0384, 1e-12)
say("sd V = 0.196", math.sqrt(VarV), 0.196, 5e-4)
say("mu(0.2) = 0.0201", muK, 0.0201, 5e-5)
say("E W^2 = 0.0399", EW2, 0.0399, 5e-5)
say("sigma(0.2) = 0.199", sigK, 0.199, 5e-4)
say("sigma(0.2) = sqrt(E W^2 - mu^2)", math.sqrt(EW2 - muK**2), sigK, 1e-12)
say("sigma ten times the mean", sigK / muK, 10, 0.2)
say("1.04^2 = 1.0816", 1.04**2, 1.0816, 1e-12)
ratio = EV2 / EV**2
say("sd/mean of S_100 = 5.6", math.sqrt(ratio**100 - 1), 5.6, 0.05)
say("sd/mean of S_500 = 6,100", math.sqrt(ratio**500 - 1), 6100, 50)
say("level after (sigma/mu)^2 = 97 tosses", (sigK / muK) ** 2, 97, 0.5)
say("500 mu = 10.1", 500 * muK, 10.1, 0.05)
say("sigma sqrt(500) = 4.4", sigK * math.sqrt(500), 4.4, 0.05)

# the pointer to the three-ways post, and the widget's 2 of 100
n = 500
heads = np.arange(n + 1)
log_end = heads * ln(1.2) + (n - heads) * ln(0.8)
chance = binom.pmf(heads, n, p)
say(
    "the separate post puts the chance of ending behind at 1.3%",
    chance[log_end < 0].sum(),
    0.013,
    5e-4,
)
appears("puts that chance at 1.3%")
appears("which the widget's hundred gamblers put at about 2%")
appears(
    "[The Distribution of a Gambler's Fortune, Three Ways](../gamblers-fortune-three-ways/)"
)
for nn in (100, 500):
    say(
        f"sqrt(1.12^n - 1.0816^n)/1.04^n = sqrt((1.12/1.0816)^n - 1), n={nn}",
        math.sqrt(1.12**nn - 1.0816**nn) / 1.04**nn,
        math.sqrt((1.12 / 1.0816) ** nn - 1),
        1e-9,
    )
appears(
    "luck moves it by about 0.45 either way, so the growth rate needs about 10,000 tosses"
)
holds(
    "no moved material left in Part 1",
    not any(
        w in POST.read_text()
        for w in ("Berry", "Monte Carlo", "Shevtsova", "massart1990", "Phi(x)")
    ),
)

print(f"{sum(rows)}/{len(rows)} prose numbers check out")
