"""Spike: where do walk-forward GBDT probabilities land on ELEC2, with and without peeking?"""

import sys
import warnings

import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.datasets import fetch_openml

warnings.filterwarnings("ignore")
b = fetch_openml(data_id=151, as_frame=True, data_home=sys.argv[1], parser="auto")
df = b.frame.copy()
df["y"] = (df["class"] == "UP").astype(int)
df["day"] = df["day"].astype(int)
n = len(df)
print("rows", n, "UP rate", df.y.mean().round(4))

# Does the label match "price above the mean of the previous 48 prices"?
ma = df.nswprice.shift(1).rolling(48).mean()
rec = (df.nswprice > ma).astype(int)
ok = ma.notna()
print(
    "label == price_t > mean(price_{t-48..t-1}):", (rec[ok] == df.y[ok]).mean().round(4)
)
ma2 = df.nswprice.rolling(48).mean()
rec2 = (df.nswprice > ma2).astype(int)
print(
    "label == price_t > mean(price_{t-47..t}):", (rec2[ok] == df.y[ok]).mean().round(4)
)
print(
    "persistence accuracy (y_t = y_{t-1}):", (df.y == df.y.shift(1))[1:].mean().round(4)
)

cols = ["nswprice", "nswdemand", "vicprice", "vicdemand", "transfer"]
lagged = pd.DataFrame({"day": df.day, "period": df.period, "date": df.date})
for L in (1, 2, 3, 48):
    for c in cols + ["y"]:
        lagged[f"{c}_l{L}"] = df[c].shift(L)
lagged["ma48_l1"] = df.nswprice.shift(1).rolling(48).mean()
lagged["dev_l1"] = df.nswprice.shift(1) - lagged["ma48_l1"]
peek = df[["day", "period", "date"] + cols].copy()


def walk(X, label, start=10000, step=2000):
    p = np.full(n, np.nan)
    for t0 in range(start, n, step):
        t1 = min(n, t0 + step)
        tr = np.arange(0, t0)
        te = np.arange(t0, t1)
        assert tr.max() < te.min()
        m = lgb.LGBMClassifier(
            n_estimators=300,
            learning_rate=0.05,
            num_leaves=31,
            verbose=-1,
            random_state=0,
        )
        m.fit(X.iloc[tr], df.y.iloc[tr])
        p[te] = m.predict_proba(X.iloc[te])[:, 1]
    s = ~np.isnan(p)
    pp, yy = p[s], df.y.values[s]
    acc = ((pp > 0.5) == yy).mean()
    ll = -np.mean(
        yy * np.log(np.clip(pp, 1e-9, 1)) + (1 - yy) * np.log(np.clip(1 - pp, 1e-9, 1))
    )
    band = ((pp >= 0.30) & (pp <= 0.65)).mean()
    print(
        f"{label}: test rows {s.sum()}, acc {acc:.4f}, logloss {ll:.4f}, share of p in [0.30,0.65] {band:.3f}"
    )
    print("   deciles of p:", np.quantile(pp, np.linspace(0, 1, 11)).round(3))
    edge = np.abs(2 * pp - 1)
    print(
        "   |2p-1| quantiles (10,25,50,75,90%):",
        np.quantile(edge, [0.1, 0.25, 0.5, 0.75, 0.9]).round(3),
    )
    return p


walk(peek, "SAME-TIME features (benchmark style, peeks at price_t)")
walk(lagged, "LAGGED features (leak-free bet)")
walk(
    lagged.drop(columns=[c for c in lagged.columns if c.startswith("y_")]),
    "LAGGED, no lagged labels",
)
