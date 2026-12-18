"""Spike 3: a time-series Market. AR-GARCH-t on half-hourly log price returns prices P(UP)."""

import sys
import warnings

import numpy as np
import pandas as pd
from arch import arch_model
from scipy import stats
from sklearn.datasets import fetch_openml

warnings.filterwarnings("ignore")
b = fetch_openml(data_id=151, as_frame=True, data_home=sys.argv[1], parser="auto")
df = b.frame.copy()
df["y"] = (df["class"] == "UP").astype(int)
p = df.nswprice.values
print(
    "nswprice min",
    p.min(),
    "zeros",
    int((p <= 0).sum()),
    "quantiles",
    np.quantile(p, [0, 0.001, 0.01, 0.5, 0.99, 1]).round(5),
)
# log returns need positive prices
eps = float(sys.argv[3])
lp = np.log(p + eps)
r = np.r_[np.nan, np.diff(lp)] * 100  # percent log returns
ma = pd.Series(p).shift(1).rolling(48).mean().values
c = (np.log(ma + eps) - np.r_[np.nan, lp[:-1]]) * 100  # threshold for UP, known at t-1
y = df.y.values
ok = ~np.isnan(r) & ~np.isnan(c)
print(
    "rows usable",
    ok.sum(),
    " check: UP == r > c :",
    ((r[ok] > c[ok]).astype(int) == y[ok]).mean(),
)
per = df.period.values
X = np.column_stack(
    [np.sin(2 * np.pi * k * per) for k in (1, 2, 3)]
    + [np.cos(2 * np.pi * k * per) for k in (1, 2, 3)]
)
idx = np.where(ok)[0]
r_, c_, y_, X_ = r[idx], c[idx], y[idx], X[idx]
n = len(idx)
start, step = 10000, 2000
pm = np.full(n, np.nan)
for t0 in range(start, n, step):
    t1 = min(n, t0 + step)
    am = arch_model(
        r_[:t0],
        x=X_[:t0],
        mean="ARX",
        lags=[1, 2, 3, 48],
        vol="GARCH",
        p=1,
        q=1,
        dist="t",
        rescale=False,
    )
    res = am.fit(disp="off", options={"maxiter": 500})
    am2 = arch_model(
        r_[:t1],
        x=X_[:t1],
        mean="ARX",
        lags=[1, 2, 3, 48],
        vol="GARCH",
        p=1,
        q=1,
        dist="t",
        rescale=False,
    )
    fixed = am2.fix(res.params)
    # one-step predictive mean and sd at each t in the test block (filtered with params from the past)
    resid = fixed.resid[t0:t1]
    mu = r_[t0:t1] - resid
    sd = fixed.conditional_volatility[t0:t1]
    nu = res.params["nu"]
    z = (c_[t0:t1] - mu) / sd
    scale = np.sqrt(nu / (nu - 2))  # standardised t has unit variance
    pm[t0:t1] = 1 - stats.t.cdf(z * scale, nu)
    if t0 == start:
        print(res.params.round(4).to_string())
s = ~np.isnan(pm)


def ll(q, yy):
    q = np.clip(q, 1e-6, 1 - 1e-6)
    return -(yy * np.log(q) + (1 - yy) * np.log(1 - q))


P, Y = pm[s], y_[s]
print(
    f"GARCH market: test rows {s.sum()} acc {((P > 0.5) == Y).mean():.4f} logloss {ll(P, Y).mean():.4f} share in [.30,.65] {((P >= 0.3) & (P <= 0.65)).mean():.3f}"
)
print("deciles", np.quantile(P, np.linspace(0, 1, 11)).round(3))
# reliability of the market
bins = np.linspace(0, 1, 11)
k = np.digitize(P, bins) - 1
print("market reliability (bin mean p, freq, n):")
for i in range(10):
    m = k == i
    if m.sum():
        print(
            f"  {bins[i]:.1f}-{bins[i + 1]:.1f}: {P[m].mean():.3f} {Y[m].mean():.3f} {m.sum()}"
        )
np.save(sys.argv[2], np.column_stack([idx, pm]))
