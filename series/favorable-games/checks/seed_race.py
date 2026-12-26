"""Recompute the numbers in notes/part8-seed-race.md, the race cut from Part 1 on 2026-12-18."""

import math

import numpy as np
from favgames import kelly as K

ln = math.log
rows = []


def say(text, value, quoted, tol):
    ok = abs(value - quoted) <= tol
    rows.append(ok)
    print(f"{'ok  ' if ok else 'FAIL'} {text:<58} {value:.6g}  (note {quoted})")


def holds(text, ok):
    rows.append(bool(ok))
    print(f"{'ok  ' if ok else 'FAIL'} {text}")


p, q = 0.6, 0.4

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


# the coin as a general game: heads at even money plus cash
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

print(f"\n{sum(rows)}/{len(rows)} checks passed")
raise SystemExit(0 if all(rows) else 1)
