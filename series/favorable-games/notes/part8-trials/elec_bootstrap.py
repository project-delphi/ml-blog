"""Spike 6: can bootstrapping help? Two uses on ELEC2.

(a) A bagged Market: M2 + per-half-hour volatility (the chosen Market), with its quote
    averaged over 30 parameter draws from the fit's asymptotic normal law (a parametric
    bootstrap, i.e. a Laplace-approximate posterior predictive). Does integrating out
    parameter uncertainty fix the Market's overconfidence at the extremes?
(b) Error bars: day- and week-block bootstrap of the per-half-hour log-loss differences,
    for the Market upgrades and for the bettor's edge.
Also: does averaging the bettor's three seeds (bagging) help?
Predictions are saved to ladder_preds.npz for later use.
"""

import sys
import time
import types
import warnings

import numpy as np
from arch import arch_model

warnings.filterwarnings("ignore")
ladder_src = (
    open(sys.argv[2])
    .read()
    .split('\nif len(sys.argv) > 2 and sys.argv[2] == "diag":')[0]
)
sys.argv = [sys.argv[0], sys.argv[1]]
lad = types.SimpleNamespace()
ns: dict = {}
exec(
    compile(ladder_src, "elec_market_ladder.py", "exec"), ns
)  # the ladder's data setup and helpers only
lad.__dict__.update(ns)
n, y, rr, cc, pi, X1, X2, Bx = (
    lad.n,
    lad.y,
    lad.rr,
    lad.cc,
    lad.pi,
    lad.X1,
    lad.X2,
    lad.Bx,
)
START, STEP, EVAL = lad.START, lad.STEP, lad.EVAL
rng = np.random.default_rng(20261216)
T0 = time.time()


def market(X, seasonal, draws=0):
    point = np.full(n, np.nan)
    bag = np.full(n, np.nan)
    for t0 in range(START, n, STEP):
        t1 = min(n, t0 + STEP)
        Xf = X[:, X[:t0].std(0) > 1e-9]
        sc = np.ones(n)
        if seasonal:
            import pandas as pd

            rms = np.sqrt(pd.Series(rr[:t0] ** 2).groupby(pi[:t0]).mean())
            sc = rms.reindex(range(48)).to_numpy()[pi]
        ys, cs = rr / sc, cc / sc
        kw = dict(
            mean="ARX",
            lags=[1, 2, 3, 48],
            vol="GARCH",
            p=1,
            q=1,
            dist="t",
            rescale=False,
        )
        res = arch_model(ys[:t0], x=Xf[:t0], **kw).fit(
            disp="off", options={"maxiter": 1000}
        )
        am2 = arch_model(ys[:t1], x=Xf[:t1], **kw)

        def quote(params):
            fx = am2.fix(params)
            mu = ys[t0:t1] - fx.resid[t0:t1]
            sd = fx.conditional_volatility[t0:t1]
            dd = res.model.distribution
            return 1 - dd.cdf((cs[t0:t1] - mu) / sd, np.asarray([params["nu"]]))

        point[t0:t1] = quote(res.params)
        if draws:
            cov = res.param_cov.to_numpy()
            w, V = np.linalg.eigh((cov + cov.T) / 2)
            L = V * np.sqrt(np.clip(w, 0, None))
            acc, got = np.zeros(t1 - t0), 0
            while got < draws:
                th = res.params.copy()
                th[:] = res.params.to_numpy() + L @ rng.standard_normal(len(th))
                if (
                    th["omega"] <= 0
                    or th["alpha[1]"] < 0
                    or th["beta[1]"] < 0
                    or th["alpha[1]"] + th["beta[1]"] >= 1
                    or th["nu"] <= 2.05
                ):
                    continue
                acc += quote(th)
                got += 1
            bag[t0:t1] = acc / draws
    print(f"   market done {time.time() - T0:.0f}s", flush=True)
    return point, bag


M1, _ = market(X1, seasonal=False)
M2s, M2s_bag = market(X2, seasonal=True, draws=30)
bets = [lad.walk(lambda s=s: lad.lgbm(s), Bx) for s in (0, 1, 2)]
bet_bag = np.mean(bets, axis=0)
np.savez_compressed(
    sys.argv[1] + "/../spikes/ladder_preds.npz",
    M1=M1,
    M2s=M2s,
    M2s_bag=M2s_bag,
    bets=np.array(bets),
    y=y,
)

E = slice(EVAL, n)
Y = y[E]


def loss(q):
    q = np.clip(q[E], 1e-6, 1 - 1e-6)
    return -(Y * np.log(q) + (1 - Y) * np.log(1 - q))


def ci(d, block):
    m = len(d) // block
    bm = d[: m * block].reshape(m, block).mean(1)
    idx = rng.integers(0, m, (4000, m))
    boot = bm[idx].mean(1)
    return d.mean(), np.quantile(boot, 0.025), np.quantile(boot, 0.975)


print(
    f"log-loss: M1 {loss(M1).mean():.4f}  M2s {loss(M2s).mean():.4f}  M2s bagged {loss(M2s_bag).mean():.4f}"
)
print(
    f"bettor seeds {[round(loss(b).mean(), 4) for b in bets]}  seed-average {loss(bet_bag).mean():.4f}"
)
for name, d in [
    ("M1 - M2s (upgrade gain)", loss(M1) - loss(M2s)),
    ("M2s - M2s bagged (bagging gain)", loss(M2s) - loss(M2s_bag)),
    ("M2s - bettor seed 0 (edge)", loss(M2s) - loss(bets[0])),
    ("M2s - bettor seed-avg (edge)", loss(M2s) - loss(bet_bag)),
]:
    for block, label in ((48, "day"), (336, "week")):
        m, lo, hi = ci(d, block)
        print(f"{name:34s} {label:4s} blocks: {m:+.4f}  95% [{lo:+.4f}, {hi:+.4f}]")
# the Market's calibration at the extremes, before and after bagging
for name, q in (("M2s", M2s[E]), ("M2s bagged", M2s_bag[E])):
    hi_ = q > 0.9
    lo_ = q < 0.1
    print(
        f"{name:11s} quotes > .9: mean {q[hi_].mean():.3f} vs freq {Y[hi_].mean():.3f} (n={hi_.sum()});  < .1: mean {q[lo_].mean():.3f} vs freq {Y[lo_].mean():.3f} (n={lo_.sum()})"
    )
print(f"done {time.time() - T0:.0f}s")
