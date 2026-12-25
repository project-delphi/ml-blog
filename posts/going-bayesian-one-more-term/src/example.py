"""The post's figure: three mixes, forecast at every age with and without the offset.

    ../../.venv-going-bayesian/bin/python src/example.py

Uses the first split of the `known` question. Among mixes with at least five tests, of
which at least one is held out, it takes the lowest, the middle and the highest offset.
Writes the forecasts to `cache/bands.csv` and those mixes' tests to `cache/tests.csv`.
"""

import os
import subprocess
import sys
from dataclasses import replace

import mixes
import numpy as np
import pandas as pd
from bayespay import penalised, posterior

if sys.platform == "darwin":  # see Part 2's python_tools.find_headers
    sdk = subprocess.check_output(["xcrun", "--show-sdk-path"], text=True).strip()
    os.environ["CPLUS_INCLUDE_PATH"] = f"{sdk}/usr/include/c++/v1"

t = mixes.load("known", 0, 0)
ridge = mixes.ridge(t.X, t.y, t.folds)
d = penalised.design(t.X, t.y, False, True)
fit = mixes.sample(d, t, ridge.lam, 2026)

names = np.unique(t.mix)
offset = pd.Series(d.scale * fit["u"].mean(1), index=names)
count = pd.Series(mixes.DATA.groups).value_counts()
fits = [m for m in names if count[m] >= 5 and (t.mix_new == m).any()]
ranked = offset[fits].sort_values().index
chosen = [ranked[0], ranked[len(ranked) // 2], ranked[-1]]

ages = np.geomspace(3, 365, 60)
bands, tests = [], []
for m in chosen:
    recipe = t.X[t.mix == m][0]
    X = np.tile(recipe, (len(ages), 1))
    X[:, 7] = np.log(ages)
    ahead = replace(
        t, X_new=X, y_new=np.zeros(len(ages)), mix_new=np.full(len(ages), m)
    )
    mean, draws = mixes.predict(fit, d, ahead, 1)
    without = posterior.ridge_matched(ridge, X)  # exact, no sampling
    for model, middle, (lo, hi) in (
        ("without", without.mean, without.interval(0.9)),
        ("with", mean, np.quantile(draws, [0.05, 0.95], axis=0)),
    ):
        bands.append(
            pd.DataFrame(dict(mix=m, model=model, age=ages, mean=middle, lo=lo, hi=hi))
        )
    for kind, X, y, mix in (
        ("known", t.X, t.y, t.mix),
        ("held out", t.X_new, t.y_new, t.mix_new),
    ):
        here = mix == m
        tests.append(
            pd.DataFrame(
                dict(mix=m, kind=kind, age=np.exp(X[here, 7]).round(), strength=y[here])
            )
        )

pd.concat(bands).to_csv(
    mixes.POST / "cache" / "bands.csv", index=False, float_format="%.5g"
)
pd.concat(tests).assign(offset=lambda x: x.mix.map(offset)).to_csv(
    mixes.POST / "cache" / "tests.csv", index=False, float_format="%.5g"
)
print(f"{len(fits)} mixes to choose from; offsets", offset[chosen].round(1).to_dict())
print(pd.concat(tests).to_string())
