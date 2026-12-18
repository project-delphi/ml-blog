"""Spike 4: GBDT bettors (raw / isotonic / Platt; with and without the Market's quote as a feature) vs the GARCH Market."""

import sys
import warnings

import catboost as cb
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
eps = 0.01
lp = np.log(df.nswprice.values + eps)
r = np.r_[np.nan, np.diff(lp)]
F = pd.DataFrame({"day": df.day, "period": df.period})
for L in (1, 2, 3, 48):
    F[f"r_l{L}"] = pd.Series(r).shift(L)
    F[f"y_l{L}"] = df.y.shift(L)
    for cname in ["nswdemand", "vicprice", "vicdemand", "transfer"]:
        F[f"{cname}_l{L}"] = df[cname].shift(L)
ma = df.nswprice.shift(1).rolling(48).mean()
F["c"] = np.log(ma + eps) - pd.Series(lp).shift(1)  # the UP threshold, known at t-1
F["absr_mean48"] = (
    pd.Series(np.abs(r)).shift(1).rolling(48).mean()
)  # a realised-volatility proxy
gm = np.load(sys.argv[2])
idx = gm[:, 0].astype(int)
pm_full = np.full(len(df), np.nan)
pm_full[idx] = gm[:, 1]
F["pm"] = pm_full
ok = F.notna().all(axis=1).values & ~np.isnan(pm_full)
rows = np.where(ok)[0]
X = F.iloc[rows].reset_index(drop=True)
y = df.y.values[rows]
pm = pm_full[rows]
n = len(y)
print("rows", n)


def ll(q, yy):
    q = np.clip(q, 1e-6, 1 - 1e-6)
    return -(yy * np.log(q) + (1 - yy) * np.log(1 - q))


def walk(cols, model="lgbm", seed=0, start=8000, step=2000):
    out = {k: np.full(n, np.nan) for k in ("raw", "iso", "platt")}
    for t0 in range(start, n, step):
        t1 = min(n, t0 + step)
        cal0 = t0 - step
        tr = np.arange(0, cal0)
        cal = np.arange(cal0, t0)
        te = np.arange(t0, t1)
        assert tr.max() < cal.min() and cal.max() < te.min()
        if model == "lgbm":
            m = lgb.LGBMClassifier(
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
        else:
            m = cb.CatBoostClassifier(
                iterations=400,
                learning_rate=0.05,
                depth=6,
                verbose=0,
                random_seed=seed,
                thread_count=8,
            )
        m.fit(X.iloc[tr][cols], y[tr])
        pc = m.predict_proba(X.iloc[cal][cols])[:, 1]
        pt = m.predict_proba(X.iloc[te][cols])[:, 1]
        out["raw"][te] = pt
        out["iso"][te] = (
            IsotonicRegression(out_of_bounds="clip", y_min=1e-4, y_max=1 - 1e-4)
            .fit(pc, y[cal])
            .predict(pt)
        )

        def lg(q):
            return np.log(np.clip(q, 1e-6, 1 - 1e-6) / (1 - np.clip(q, 1e-6, 1 - 1e-6)))

        out["platt"][te] = (
            LogisticRegression()
            .fit(lg(pc).reshape(-1, 1), y[cal])
            .predict_proba(lg(pt).reshape(-1, 1))[:, 1]
        )
    return out


def kelly(pv, vig, kappa, band=(0, 1)):
    s = ~np.isnan(pv)
    logw = 0.0
    nb = 0
    peak = 0.0
    mdd = 0.0
    for t in np.where(s)[0]:
        if not (band[0] <= pv[t] <= band[1]):
            continue
        qu, qd = pm[t] * (1 + vig), (1 - pm[t]) * (1 + vig)
        qu, qd = min(qu, 0.999), min(qd, 0.999)
        ou, od = 1 / qu, 1 / qd
        fu = max(0.0, (pv[t] * ou - 1) / (ou - 1))
        fd = max(0.0, ((1 - pv[t]) * od - 1) / (od - 1))
        fu, fd = kappa * fu, kappa * fd
        if fu + fd == 0:
            continue
        nb += 1
        mult = 1 - fu - fd + (fu * ou if y[t] == 1 else fd * od)
        if mult <= 0:
            return nb, -np.inf, 1.0
        logw += np.log(mult)
        peak = max(peak, logw)
        mdd = min(mdd, logw - peak)
    return nb, logw, 1 - np.exp(mdd)


base = [c for c in X.columns if c != "pm"]
s_mask = None
for name, cols, model in [
    ("lgbm (no quote)", base, "lgbm"),
    ("lgbm + quote", base + ["pm"], "lgbm"),
    ("catboost + quote", base + ["pm"], "cat"),
]:
    out = walk(cols, model)
    s = ~np.isnan(out["raw"])
    print(f"== {name}: market logloss on same rows {ll(pm[s], y[s]).mean():.4f}")
    for k in ("raw", "iso", "platt"):
        q = out[k][s]
        print(
            f"   {k:5s} logloss {ll(q, y[s]).mean():.4f}  edge/bet {ll(pm[s], y[s]).mean() - ll(q, y[s]).mean():+.4f}  |p-pm| median {np.median(np.abs(q - pm[s])):.3f}"
        )
    for vig in (0.0, 0.01):
        for k in ("raw", "platt"):
            for kappa in (0.25, 0.5, 1.0, 1.5):
                nb, lw, dd = kelly(out[k], vig, kappa)
                print(
                    f"   vig {vig:.2f} {k:5s} kappa {kappa:4.2f}: bets {nb:6d} log-growth/bet {lw / max(nb, 1):+.5f} total log10 {lw / np.log(10):8.2f} maxDD {dd:.3f}"
                )
