"""Spike 2: a Market that prices the public information, and a GBDT bettor against it."""

import sys
import warnings

import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.datasets import fetch_openml
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression

warnings.filterwarnings("ignore")
b = fetch_openml(data_id=151, as_frame=True, data_home=sys.argv[1], parser="auto")
df = b.frame.copy()
df["y"] = (df["class"] == "UP").astype(int)
df["day"] = df["day"].astype(int)
n = len(df)
cols = ["nswprice", "nswdemand", "vicprice", "vicdemand", "transfer"]
X = pd.DataFrame({"day": df.day, "period": df.period})
for L in (1, 2, 3, 48):
    for c in cols + ["y"]:
        X[f"{c}_l{L}"] = df[c].shift(L)
X["ma48_l1"] = df.nswprice.shift(1).rolling(48).mean()
X["dev_l1"] = df.nswprice.shift(1) - X["ma48_l1"]
X = X.iloc[48:].reset_index(drop=True)
y = df.y.iloc[48:].reset_index(drop=True).values
n = len(y)
# The Market: logistic regression on the obvious public signals (last label, deviation of last price from its mean)
mcols = ["y_l1", "y_l48", "dev_l1", "period"]


def ll(p, y):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


start, step = 10000, 2000
pm = np.full(n, np.nan)
raw = np.full(n, np.nan)
iso = np.full(n, np.nan)
platt = np.full(n, np.nan)
for t0 in range(start, n, step):
    t1 = min(n, t0 + step)
    cal0 = t0 - step  # calibration fold: the most recent past block
    tr_fit = np.arange(0, cal0)
    cal = np.arange(cal0, t0)
    te = np.arange(t0, t1)
    assert tr_fit.max() < cal.min() and cal.max() < te.min()
    lr = LogisticRegression(max_iter=2000).fit(X.iloc[np.arange(0, t0)][mcols], y[:t0])
    pm[te] = lr.predict_proba(X.iloc[te][mcols])[:, 1]
    m = lgb.LGBMClassifier(
        n_estimators=300, learning_rate=0.05, num_leaves=31, verbose=-1, random_state=0
    )
    m.fit(X.iloc[tr_fit], y[tr_fit])
    pc = m.predict_proba(X.iloc[cal])[:, 1]
    pt = m.predict_proba(X.iloc[te])[:, 1]
    raw[te] = pt
    ir = IsotonicRegression(out_of_bounds="clip", y_min=1e-4, y_max=1 - 1e-4).fit(
        pc, y[cal]
    )
    iso[te] = ir.predict(pt)
    z = np.log(np.clip(pc, 1e-6, 1 - 1e-6) / (1 - np.clip(pc, 1e-6, 1 - 1e-6)))
    pl = LogisticRegression().fit(z.reshape(-1, 1), y[cal])
    zt = np.log(np.clip(pt, 1e-6, 1 - 1e-6) / (1 - np.clip(pt, 1e-6, 1 - 1e-6)))
    platt[te] = pl.predict_proba(zt.reshape(-1, 1))[:, 1]
s = ~np.isnan(pm)
Y = y[s]
print("test rows", s.sum())
for name, p in [
    ("market LR", pm),
    ("lgbm raw", raw),
    ("lgbm iso", iso),
    ("lgbm platt", platt),
]:
    pp = p[s]
    print(
        f"{name:11s} acc {((pp > 0.5) == Y).mean():.4f}  logloss {ll(pp, Y).mean():.4f}  share p in [.30,.65] {((pp >= 0.3) & (pp <= 0.65)).mean():.3f}"
    )
d = (raw - pm)[s]
print(
    "disagreement |p_hat - p_m| quantiles 50/75/90/99%:",
    np.quantile(np.abs(d), [0.5, 0.75, 0.9, 0.99]).round(3),
)


def kelly_binary(p, q_up, q_dn):
    """Breiman (2.4) with a reserve: sets I (o=1), UP (o=1/q_up), DOWN (o=1/q_dn); q's include the vig."""
    o_up, o_dn = 1 / q_up, 1 / q_dn
    # closed form: at most one side is favourable when q_up + q_dn >= 1
    if p * o_up > 1:
        return (p * o_up - 1) / (o_up - 1), 0.0
    if (1 - p) * o_dn > 1:
        return 0.0, ((1 - p) * o_dn - 1) / (o_dn - 1)
    return 0.0, 0.0


for vig in (0.0, 0.01, 0.02, 0.04):
    for name, p in [("raw", raw), ("iso", iso), ("platt", platt)]:
        for kappa in (1.0, 0.5):
            logw = 0.0
            nbets = 0
            ruin = False
            mdd = 0.0
            peak = 0.0
            for t in np.where(s)[0]:
                qu = pm[t] * (1 + vig)
                qd = (1 - pm[t]) * (1 + vig)
                fu, fd = kelly_binary(p[t], qu, qd)
                fu, fd = kappa * fu, kappa * fd
                if fu + fd > 0:
                    nbets += 1
                    mult = 1 - fu - fd + (fu / qu if y[t] == 1 else fd / qd)
                    if mult <= 0:
                        ruin = True
                        break
                    logw += np.log(mult)
                    peak = max(peak, logw)
                    mdd = min(mdd, logw - peak)
            print(
                f"vig {vig:.2f} {name:5s} kappa {kappa}: bets {nbets:6d} log10 W {logw / np.log(10):9.2f} per-bet nats {logw / max(nbets, 1):.5f} maxDD {1 - np.exp(mdd):.3f} ruin {ruin}"
            )
