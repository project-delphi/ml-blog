"""The Python side: scikit-learn tunes the penalty, PyStan samples the matching posterior."""

import os
import subprocess
import sys

import numpy as np
from sklearn.linear_model import LassoCV, LogisticRegressionCV, RidgeCV

PRIOR = {
    "L1": "double_exponential(0, square(sigma) / lambda)",
    "L2": "normal(0, sigma / sqrt(lambda))",
}


def stan_program(family, binary):
    """The Stan program for one penalty and one kind of target."""
    if binary:  # no noise level, so sigma is 1
        target, noise = "array[n] int y", ""
        prior = PRIOR[family].replace("square(sigma)", "1").replace("sigma", "1")
        likelihood = "bernoulli_logit_glm(X, a, b)"
    else:
        target, noise = "vector[n] y", "\n  real<lower=0> sigma;"
        prior, likelihood = PRIOR[family], "normal_id_glm(X, a, b, sigma)"
    return f"""data {{
  int n, p;
  matrix[n, p] X;
  {target};
  real lambda;
}}
parameters {{
  real a;
  vector[p] b;{noise}
}}
model {{
  b ~ {prior};
  y ~ {likelihood};
}}
"""


def tune(Z, z, folds, grid, family, binary):
    """scikit-learn's own cross-validation; returns the fit and the total strength."""
    cv = [(np.flatnonzero(folds != k), np.flatnonzero(folds == k)) for k in range(10)]
    if binary:
        fit = LogisticRegressionCV(
            alphas=np.sort(grid), l1_ratios=(1.0 if family == "L1" else 0.0,), cv=cv,
            scoring="neg_log_loss", tol=1e-6, max_iter=1000,
            solver="newton-cd-gram" if family == "L1" else "newton-cholesky",
        ).fit(Z, z)  # fmt: skip
        return fit, float(np.ravel(fit.alpha_)[0])
    if family == "L1":  # LassoCV's alpha is per row
        fit = LassoCV(alphas=grid / len(z), cv=cv, tol=1e-5, max_iter=10_000).fit(Z, z)
        return fit, float(fit.alpha_ * len(z))
    fit = RidgeCV(alphas=grid, cv=cv, scoring="neg_mean_squared_error").fit(Z, z)
    return fit, float(fit.alpha_)


def predict(fit, Z_new, binary):
    return fit.predict_proba(Z_new)[:, 1] if binary else fit.predict(Z_new)


def find_headers():
    """Show clang the Mac SDK's C++ headers.

    The Command Line Tools can hold a partial copy that hides them. PyStan's build then
    stops at "'sstream' file not found". Conda's compiler, which R uses, must not see
    this setting.
    """
    if sys.platform == "darwin":
        sdk = subprocess.check_output(["xcrun", "--show-sdk-path"], text=True).strip()
        os.environ["CPLUS_INCLUDE_PATH"] = f"{sdk}/usr/include/c++/v1"


def sample(Z, z, lam, family, binary, seed, draws=1000):
    """Four chains of PyStan's default sampler: draws of (a, b, sigma)."""
    import stan

    find_headers()
    data = dict(n=len(z), p=Z.shape[1], X=Z, y=z.astype(int) if binary else z)
    model = stan.build(
        stan_program(family, binary), data=data | {"lambda": lam}, random_seed=seed
    )
    fit = model.sample(num_chains=4, num_samples=draws)
    sigma = np.ones(4 * draws) if binary else fit["sigma"][0]
    return dict(a=fit["a"][0], b=fit["b"], sigma=sigma, fit=fit)
