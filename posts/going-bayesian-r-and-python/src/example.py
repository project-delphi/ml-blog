"""The post's worked example, Python side: ten measurements of 442 diabetes patients.

    ../../.venv-going-bayesian/bin/python src/example.py

Runs scikit-learn and PyStan, then src/example.R for glmnet and brms. Writes the
coefficients to `cache/example.csv` and the tuned penalties to `cache/example.json`. The
post prints the lines between `# [name]` and `# [end]`, so what it shows is what ran.
"""

import json
import os
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
import python_tools
import shared
from bayespay.splits import make_folds
from sklearn.datasets import load_diabetes

CACHE = shared.POST / "cache"
frame = load_diabetes(as_frame=True, scaled=False).frame
frame = (frame - frame.mean()) / frame.std(ddof=0)
X, y = frame.drop(columns="target").to_numpy(), frame["target"].to_numpy()
n, p = X.shape
fold = make_folds(y, np.arange(n), 10, np.random.default_rng(1), binary=False)
folds = [(np.flatnonzero(fold != k), np.flatnonzero(fold == k)) for k in range(10)]
grid = np.geomspace(300, 0.03, 81)

# [sklearn]
from sklearn.linear_model import LassoCV  # noqa: E402

fit = LassoCV(alphas=grid / n, cv=folds).fit(X, y)
lam = n * fit.alpha_  # alpha counts per row
beta = fit.coef_
# [end]

python_tools.find_headers()
# [pystan]
import stan  # noqa: E402

program = """
data {
  int n, p;
  matrix[n, p] X;
  vector[n] y;
  real lambda;
}
parameters {
  real a;
  vector[p] b;
  real<lower=0> sigma;
}
model {
  b ~ double_exponential(0, square(sigma) / lambda);
  y ~ normal_id_glm(X, a, b, sigma);
}
"""
data = {"n": n, "p": p, "X": X, "y": y, "lambda": lam}
model = stan.build(program, data=data, random_seed=1)
fit = model.sample(num_chains=4, num_samples=1000)
# [end]
assert program.strip() == python_tools.stan_program("L1", False).strip()

names = list(frame.columns[:-1])
lo, hi = np.quantile(fit["b"], [0.05, 0.95], axis=1)
rows = [dict(name=k, tool="scikit-learn", value=v) for k, v in zip(names, beta)]
rows += [
    dict(name=k, tool="PyStan", value=m, lo=a, hi=b)
    for k, m, a, b in zip(names, fit["b"].mean(1), lo, hi)
]

work = CACHE / "parts" / "example"
work.mkdir(parents=True, exist_ok=True)
frame.rename(columns={"target": "y"}).assign(fold=fold + 1).to_csv(
    work / "data.csv", index=False
)
pd.DataFrame({"grid": grid}).to_csv(work / "grid.csv", index=False)
env = os.environ | {
    "PATH": f"{shared.RSCRIPT.parent}:{os.environ['PATH']}",
    "CMDSTAN": str(shared.RSCRIPT.parent / "cmdstan"),
}
env.pop("CPLUS_INCLUDE_PATH", None)
script = Path(__file__).with_name("example.R")
subprocess.run([shared.RSCRIPT, "--vanilla", script, work], env=env, check=True)

python_tools.find_headers()  # brms's own program, run by PyStan
moved = stan.build(
    (work / "brms.stan").read_text(), data=json.loads((work / "brms.json").read_text()), random_seed=1
).sample(num_chains=4, num_samples=1000)["b"].mean(1)  # fmt: skip

out = pd.concat([pd.DataFrame(rows), pd.read_csv(work / "r.csv")], ignore_index=True)
out.to_csv(CACHE / "example.csv", index=False, float_format="%.6g")
r = json.loads((work / "r.json").read_text())
tuned = dict(n=n, scikit_learn=lam / n, glmnet_min=r["min"], glmnet_1se=r["se1"])
(CACHE / "example.json").write_text(json.dumps(tuned, indent=1) + "\n")
wide = out.pivot(index="name", columns="tool", values="value").loc[names]
print(wide.round(4).to_string())
print(tuned, "total:", lam)
print("widest gap, penalised:", (wide["scikit-learn"] - wide["glmnet"]).abs().max())
print("widest gap, Bayesian:", (wide["PyStan"] - wide["brms"]).abs().max())
print("brms's program in PyStan against brms:", np.abs(moved - wide["brms"]).max())
assert np.abs(moved - wide["brms"]).max() < 0.01
