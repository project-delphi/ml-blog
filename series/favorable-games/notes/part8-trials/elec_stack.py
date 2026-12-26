"""Spike 7: does stacking the Market's predictive laws fix their shape? (Ravi's suggestion).

The chosen Market quotes P(UP_t) = P(r_t > c_t) from one fitted law of the next return, and
it is overconfident in both tails (quotes under .1 average 0.025; UP happens 0.049 of the
time). Components, all walk-forward on the ladder's folds (fit on [0, t0), quote [t0, t1)):

  T     the chosen Market: AR-GARCH-X(1,1), Student-t errors, per-half-hour volatility profile
  SKT   the same with skewed-t errors
  GJR   the same with GJR asymmetry
  FHS   T's mean and volatility, with the shape replaced by the empirical law of T's past
        standardized residuals (filtered historical simulation)
  CLIM  the law of past returns at the same half-hour: history alone, no model

A linear pool of the laws quotes the same mixture of the probabilities, so the stack's
weights are fitted on past out-of-sample rows by maximising the average log score. That is
Breiman's (2.4) with past days as the outcomes and the models as the bets, and
favgames.kelly.solve solves it. A logistic blend (logit stacking) is run for contrast.

usage: elec_stack.py <openml data_home> <spikes dir> <repo root>
"""

import sys
import time
import types
import warnings

import numpy as np
import pandas as pd
from arch import arch_model
from sklearn.linear_model import LogisticRegression

warnings.filterwarnings("ignore")
HERE, REPO = sys.argv[2], sys.argv[3]
sys.path.insert(0, REPO + "/series/favorable-games/python")
from favgames import kelly  # noqa: E402

src = (
    open(HERE + "/elec_market_ladder.py")
    .read()
    .split('\nif len(sys.argv) > 2 and sys.argv[2] == "diag":')[0]
)
sys.argv = [sys.argv[0], sys.argv[1]]
ns: dict = {}
exec(
    compile(src, "elec_market_ladder.py", "exec"), ns
)  # the ladder's data setup and helpers only
lad = types.SimpleNamespace(**ns)
n, y, rr, cc, pi, X2 = lad.n, lad.y, lad.rr, lad.cc, lad.pi, lad.X2
START, STEP, EVAL = lad.START, lad.STEP, lad.EVAL
saved = np.load(HERE + "/ladder_preds.npz")
rng = np.random.default_rng(20261216)
T0 = time.time()


def variant(dist="t", gjr=False, fhs=False):
    q = np.full(n, np.nan)
    qf = np.full(n, np.nan)
    bad = 0
    for t0 in range(START, n, STEP):
        t1 = min(n, t0 + STEP)
        Xf = X2[:, X2[:t0].std(0) > 1e-9]
        rms = np.sqrt(pd.Series(rr[:t0] ** 2).groupby(pi[:t0]).mean())
        sc = rms.reindex(range(48)).to_numpy()[pi]
        ys, cs = rr / sc, cc / sc
        kw = dict(
            mean="ARX",
            lags=[1, 2, 3, 48],
            vol="GARCH",
            p=1,
            o=int(gjr),
            q=1,
            dist=dist,
            rescale=False,
        )
        res = arch_model(ys[:t0], x=Xf[:t0], **kw).fit(
            disp="off", options={"maxiter": 1000}
        )
        bad += int(res.convergence_flag != 0)
        fx = arch_model(ys[:t1], x=Xf[:t1], **kw).fix(res.params)
        mu = ys[t0:t1] - fx.resid[t0:t1]
        sd = fx.conditional_volatility[t0:t1]
        z = (cs[t0:t1] - mu) / sd
        dd = res.model.distribution
        q[t0:t1] = 1 - dd.cdf(z, res.params[dd.parameter_names()].to_numpy())
        if fhs:
            e = np.asarray(res.std_resid, float)
            e = np.sort(e[np.isfinite(e)])
            above = len(e) - np.searchsorted(e, z, side="right")
            qf[t0:t1] = (above + 0.5) / (len(e) + 1)
    print(
        f"   {dist}{' + GJR' if gjr else ''}: {bad} non-converged fits, {time.time() - T0:.0f}s",
        flush=True,
    )
    return q, qf


def clim():
    q = np.full(n, np.nan)
    for t0 in range(START, n, STEP):
        t1 = min(n, t0 + STEP)
        for h in range(48):
            past = np.sort(rr[:t0][pi[:t0] == h])
            rows = np.arange(t0, t1)[pi[t0:t1] == h]
            above = len(past) - np.searchsorted(past, cc[rows], side="right")
            q[rows] = (above + 0.5) / (len(past) + 1)
    return q


def likelihood(q, yy):
    q = np.clip(q, 1e-6, 1 - 1e-6)
    return np.where(yy == 1, q, 1 - q)


def stack(comps):
    P = np.column_stack(comps)
    out = np.full(n, np.nan)
    W = []
    for t0 in range(EVAL, n, STEP):
        t1 = min(n, t0 + STEP)
        assert np.isfinite(P[START:t1]).all()
        L = likelihood(P[START:t0], y[START:t0][:, None])
        w, _ = kelly.solve(np.full(len(L), 1.0 / len(L)), L)
        out[t0:t1] = P[t0:t1] @ w
        W.append(w)
    return out, np.array(W)


def blend(comps):
    Z = np.column_stack(
        [
            np.log(np.clip(c, 1e-6, 1 - 1e-6)) - np.log(1 - np.clip(c, 1e-6, 1 - 1e-6))
            for c in comps
        ]
    )
    out = np.full(n, np.nan)
    for t0 in range(EVAL, n, STEP):
        t1 = min(n, t0 + STEP)
        m = LogisticRegression(C=1e6, max_iter=2000).fit(Z[START:t0], y[START:t0])
        out[t0:t1] = m.predict_proba(Z[t0:t1])[:, 1]
    return out


T, FHS = variant("t", fhs=True)
ok = np.isfinite(saved["M2s"]) & np.isfinite(T)
print(
    f"T reproduces the saved M2s: max |diff| {np.abs(T[ok] - saved['M2s'][ok]).max():.2e} over {ok.sum()} rows"
)
SKT, _ = variant("skewt")
GJR, _ = variant("t", gjr=True)
CLIM = clim()
comp = {
    "T (chosen Market)": T,
    "SKT skewed-t": SKT,
    "GJR": GJR,
    "FHS empirical shape": FHS,
    "CLIM history only": CLIM,
}
st_all, W_all = stack(list(comp.values()))
st_tc, W_tc = stack([T, CLIM])
st_tf, W_tf = stack([T, FHS])
st_tfc, W_tfc = stack([T, FHS, CLIM])
bl = blend(list(comp.values()))
rc = blend([T])
np.savez_compressed(
    HERE + "/stack_preds.npz",
    T=T,
    SKT=SKT,
    GJR=GJR,
    FHS=FHS,
    CLIM=CLIM,
    STACK=st_all,
    STACK_TC=st_tc,
    STACK_TF=st_tf,
    STACK_TFC=st_tfc,
    BLEND=bl,
    CALIBRATORS=rc,
    W_all=W_all,
    y=y,
)

E = slice(EVAL, n)
Y = y[E]


def loss(q):
    q = np.clip(q[E], 1e-6, 1 - 1e-6)
    return -(Y * np.log(q) + (1 - Y) * np.log(1 - q))


def ci(d, block=336):
    m = len(d) // block
    bm = d[: m * block].reshape(m, block).mean(1)
    boot = bm[rng.integers(0, m, (4000, m))].mean(1)
    return d.mean(), np.quantile(boot, 0.025), np.quantile(boot, 0.975)


bet = saved["bets"].mean(0)
rows = {
    **comp,
    "STACK all five (Kelly weights)": st_all,
    "STACK T + CLIM": st_tc,
    "STACK T + FHS": st_tf,
    "STACK T + FHS + CLIM": st_tfc,
    "BLEND logistic, all five": bl,
    "CALIBRATORS logistic map of T": rc,
}
print(f"eval rows {n - EVAL}; bettor (3-seed average) log-loss {loss(bet).mean():.4f}")
print(
    f"{'Market':31s} logloss  gain over T, week blocks     bettor edge, week blocks     q>.9 quote/freq      q<.1 quote/freq"
)
for name, q in rows.items():
    g = ci(loss(T) - loss(q))
    e = ci(loss(q) - loss(bet))
    qe = q[E]
    hi, lo = qe > 0.9, qe < 0.1
    print(
        f"{name:31s} {loss(q).mean():.4f}  {g[0]:+.4f} [{g[1]:+.4f}, {g[2]:+.4f}]  {e[0]:+.4f} [{e[1]:+.4f}, {e[2]:+.4f}]  "
        f"{qe[hi].mean():.3f}/{Y[hi].mean():.3f} n={hi.sum():5d}  {qe[lo].mean():.3f}/{Y[lo].mean():.3f} n={lo.sum():5d}",
        flush=True,
    )
print("Kelly stack weights (first eval fold -> last):")
for label, W, names in (
    ("all five", W_all, list(comp)),
    ("T + CLIM", W_tc, ["T", "CLIM"]),
    ("T + FHS", W_tf, ["T", "FHS"]),
    ("T + FHS + CLIM", W_tfc, ["T", "FHS", "CLIM"]),
):
    print(
        f"  {label:15s} "
        + "  ".join(
            f"{nm.split()[0]} {a:.3f}->{b:.3f}" for nm, a, b in zip(names, W[0], W[-1])
        )
    )
print(f"done {time.time() - T0:.0f}s")
