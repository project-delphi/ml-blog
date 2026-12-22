"""Spike 5: a ladder of Markets on ELEC2, each scored against the same LightGBM bettor.

M1  AR-GARCH-t on returns + intraday Fourier terms (the checkpoint-A Market)
M2  M1 + exogenous mean regressors known at t-1: the UP-threshold gap c_t, NSW demand
    level and changes, the VIC-NSW price spread and interconnector transfer (zeroed
    while ELEC2 carries them as a constant fill), weekday dummies
M3  M2 + intraday seasonal volatility (returns scaled by a per-period RMS fitted on the
    past), GJR asymmetry, skewed-t errors
NN  an MLP classifier on exactly the bettor's features
BMA the Bayes mixture of M1, M2, M3, NN: weights are posteriors from past log-loss, which
    is also the wealth split of a Kelly bettor who backs each model with 1/4 of a bankroll
"""

import sys
import time
import warnings

import lightgbm as lgb
import numpy as np
import pandas as pd
from arch import arch_model
from scipy.special import logsumexp
from sklearn.datasets import fetch_openml
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings("ignore")
T0 = time.time()
df = fetch_openml(
    data_id=151, as_frame=True, data_home=sys.argv[1], parser="auto"
).frame
fill = {
    col: int(np.argmax(df[col].to_numpy(float) != df[col].to_numpy(float)[0]))
    for col in ("vicprice", "vicdemand", "transfer")
}
print("VIC columns constant-filled for the first rows:", fill)
eps = 0.01
p = df.nswprice.to_numpy(float)
d = df.nswdemand.to_numpy(float)
vp = df.vicprice.to_numpy(float)
vd = df.vicdemand.to_numpy(float)
tf = df.transfer.to_numpy(float)
day = df["day"].astype(int).to_numpy()
per = df.period.to_numpy(float)
_, per_i = np.unique(per, return_inverse=True)
y_all = (df["class"] == "UP").astype(int).to_numpy()
lp = np.log(p + eps)
r = np.r_[np.nan, np.diff(lp)] * 100
c = (
    np.log(pd.Series(p).shift(1).rolling(48).mean().to_numpy() + eps)
    - np.r_[np.nan, lp[:-1]]
) * 100


def lag(a, k=1):
    return pd.Series(np.asarray(a, float)).shift(k).to_numpy()


avail = (np.arange(len(df)) >= max(fill.values())).astype(float)
four = [f(2 * np.pi * k * per) for f in (np.sin, np.cos) for k in (1, 2, 3)]
dow = [(day == k).astype(float) for k in range(2, 8)]
exo = [
    c,
    lag(d),
    lag(d) - lag(d, 49),
    lag(d) - lag(d, 2),
    lag(avail),
    lag(avail) * (lag(vp) - lag(p)),
    lag(avail) * lag(tf),
]

B = pd.DataFrame(
    {
        "day": day,
        "period": per,
        "c": c,
        "absr48": pd.Series(np.abs(r)).shift(1).rolling(48).mean(),
    }
)
for k in (1, 2, 3, 48):
    B[f"r{k}"] = lag(r, k)
    B[f"y{k}"] = lag(y_all, k)
    for name, a in (
        ("nswdemand", d),
        ("vicprice", vp),
        ("vicdemand", vd),
        ("transfer", tf),
    ):
        B[f"{name}{k}"] = lag(a, k)

X1 = np.column_stack(four)
X2 = np.column_stack(four + dow + exo)
ok = ~np.isnan(r) & ~np.isnan(X2).any(1) & B.notna().all(1).to_numpy()
idx = np.where(ok)[0]
assert np.all(np.diff(idx) == 1)
rr, cc, y, pi = r[idx], c[idx], y_all[idx], per_i[idx]
X1, X2, Bx = X1[idx], X2[idx], B.iloc[idx].to_numpy()
n = len(idx)
START, STEP, EVAL = 10000, 2000, 18000
m0, s0 = X2[:START].mean(0), X2[:START].std(0)
s0[s0 < 1e-12] = 1.0
X2 = (X2 - m0) / s0


def ll(q, yy):
    q = np.clip(q, 1e-6, 1 - 1e-6)
    return float(-(yy * np.log(q) + (1 - yy) * np.log(1 - q)).mean())


def garch(X, gjr=False, dist="t", seasonal=False):
    pm = np.full(n, np.nan)
    bad = 0
    for t0 in range(START, n, STEP):
        t1 = min(n, t0 + STEP)
        Xf = X[:, X[:t0].std(0) > 1e-9]
        sc = np.ones(n)
        if seasonal:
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
        dd = res.model.distribution
        pm[t0:t1] = 1 - dd.cdf(
            (cs[t0:t1] - mu) / sd, res.params[dd.parameter_names()].to_numpy()
        )
    print(f"   {bad} non-converged fits, {time.time() - T0:.0f}s", flush=True)
    return pm


def walk(make, X, start=START, lo=0):
    out = np.full(n, np.nan)
    for t0 in range(start, n, STEP):
        t1 = min(n, t0 + STEP)
        assert lo < t0 <= t1
        m = make()
        m.fit(X[lo:t0], y[lo:t0])
        out[t0:t1] = m.predict_proba(X[t0:t1])[:, 1]
    return out


def lgbm(seed=0):
    return lgb.LGBMClassifier(
        n_estimators=400,
        learning_rate=0.03,
        num_leaves=31,
        min_child_samples=50,
        subsample=0.8,
        subsample_freq=1,
        colsample_bytree=0.8,
        verbose=-1,
        random_state=seed,
    )


def mlp():
    return make_pipeline(
        StandardScaler(),
        MLPClassifier(
            (64, 32), alpha=1e-3, early_stopping=True, max_iter=300, random_state=0
        ),
    )


def bma(ps):
    P = np.column_stack(ps)[START:]
    Y = y[START:]
    loglik = np.log(np.where(Y[:, None] == 1, P, 1 - P).clip(1e-12))
    cum = np.vstack([np.zeros(P.shape[1]), np.cumsum(loglik, 0)[:-1]])
    w = np.exp(cum - logsumexp(cum, 1, keepdims=True))
    out = np.full(n, np.nan)
    out[START:] = (w * P).sum(1)
    print("   final BMA weights", w[-1].round(3))
    return out


if len(sys.argv) > 2 and sys.argv[2] == "diag":
    E = slice(EVAL, n)
    for name, kw in [
        ("M2 + seasonal vol only", dict(seasonal=True)),
        ("M2 + GJR only", dict(gjr=True)),
        ("M2 + skew-t only", dict(dist="skewt")),
    ]:
        pm = garch(X2, **kw)
        print(f"{name:24s} logloss {ll(pm[E], y[E]):.4f}", flush=True)
    sys.exit()

mk = {}
print("M1", flush=True)
mk["M1 AR-GARCH-t (checkpoint A)"] = garch(X1)
print("M2", flush=True)
mk["M2 + exogenous mean"] = garch(X2)
print("M3", flush=True)
mk["M3 + seasonal vol, GJR, skew-t"] = garch(X2, gjr=True, dist="skewt", seasonal=True)
print("NN", flush=True)
mk["NN: MLP on the bettor's features"] = walk(mlp, Bx)
mk["BMA of M1, M2, M3, NN"] = bma(list(mk.values()))
bets = [walk(lambda s=s: lgbm(s), Bx) for s in (0, 1, 2)]
E = slice(EVAL, n)
print(
    f"eval rows {n - EVAL}; LightGBM bettor log-loss by seed {[round(ll(b[E], y[E]), 4) for b in bets]}"
)
print(
    f"{'Market':34s} {'logloss':>7s} {'acc':>5s} | bettor edge (3 seeds) | bettor+quote edge"
)
for name, pm in mk.items():
    lm = ll(pm[E], y[E])
    edges = [lm - ll(b[E], y[E]) for b in bets]
    bq = walk(lambda: lgbm(0), np.column_stack([Bx, pm]), start=EVAL, lo=START)
    print(
        f"{name:34s} {lm:7.4f} {((pm[E] > 0.5) == y[E]).mean():5.3f} | {min(edges):+.4f} .. {max(edges):+.4f}  | {lm - ll(bq[E], y[E]):+.4f}",
        flush=True,
    )
print(f"done {time.time() - T0:.0f}s")
