"""One posterior, many tools: L1 logistic regression on the biodegradation data.

This file holds the Python tools, src/tools.R the R ones. src/run_tools.py starts each of
them in a process of its own, which stops after one of three stages:

    load      read the data and import the library
    compile   the same, and build the model
    sample    the same, and draw 4 chains of 1,000 (or tune the penalty, for a point fit)

so that differences between stages give the CPU time of compiling and of sampling. The
post prints the lines between `# [name]` and `# [end]`.
"""

import json
import sys
import uuid
from pathlib import Path

import numpy as np
import python_tools

name, stage, work = sys.argv[1], sys.argv[2], Path(sys.argv[3])
meta = json.loads((work / "meta.json").read_text())
n, p, lam = meta["n"], meta["p"], meta["lam"]["L1"]
grid = np.array(meta["grid"]["L1"])
X = np.fromfile(work / "X.bin", "<f8").reshape((n, p), order="F")
y = np.fromfile(work / "y.bin", "<f8").astype(int)
fold = np.fromfile(work / "folds.bin", "<f8").astype(int)
folds = [(np.flatnonzero(fold != k), np.flatnonzero(fold == k)) for k in range(10)]


def stop_unless(wanted):
    if stage == wanted:
        raise SystemExit


def fresh(program):
    """A comment nobody has seen before, so that no cached build is reused."""
    return f"// {uuid.uuid4()}\n{program}"


def save(b):
    """Draws of the coefficients as chains x draws x coefficients."""
    np.save(work / f"{name}.npy", np.asarray(b, float))


def scikit_learn():
    from sklearn.linear_model import LogisticRegressionCV

    stop_unless("load")
    stop_unless("compile")
    LogisticRegressionCV(
        alphas=np.sort(grid), l1_ratios=(1.0,), cv=folds, scoring="neg_log_loss",
        solver="newton-cd-gram", tol=1e-6, max_iter=1000,
    ).fit(X, y)  # fmt: skip


def pystan():
    import stan

    stop_unless("load")
    python_tools.find_headers()
    program = fresh(python_tools.stan_program("L1", True))
    data = {"n": n, "p": p, "X": X, "y": y, "lambda": lam}
    model = stan.build(program, data=data, random_seed=1)
    stop_unless("compile")
    fit = model.sample(num_chains=4, num_samples=1000)
    save(fit["b"].reshape(p, 1000, 4).T)


def cmdstanpy():
    from cmdstanpy import CmdStanModel

    stop_unless("load")
    path = work / f"cmdstanpy-{uuid.uuid4().hex}.stan"
    path.write_text(python_tools.stan_program("L1", True))
    data = {"n": n, "p": p, "X": X, "y": y, "lambda": lam}
    # [cmdstanpy]
    model = CmdStanModel(stan_file=path)
    # [stage]
    stop_unless("compile")
    # [cmdstanpy]
    fit = model.sample(data)
    # [end]
    save(fit.stan_variable("b").reshape(4, 1000, p))


def pymc():
    import pymc as pm

    stop_unless("load")
    # [pymc]
    with pm.Model():
        a = pm.Flat("a")
        b = pm.Laplace("b", 0, 1 / lam, shape=p)
        pm.Bernoulli("y", logit_p=a + X @ b, observed=y)
        # [stage]
        if stage == "compile":
            pm.sample(tune=1, draws=1, chains=1, cores=1, progressbar=False)
            raise SystemExit
        # [pymc]
        fit = pm.sample()
    # [end]
    save(fit["posterior"]["b"].values)


def numpyro():
    import jax
    import numpyro
    import numpyro.distributions as dist
    from numpyro.infer import MCMC, NUTS

    jax.config.update("jax_enable_x64", True)
    stop_unless("load")

    # [numpyro]
    def model():
        a = numpyro.sample("a", dist.ImproperUniform(dist.constraints.real, (), ()))
        b = numpyro.sample("b", dist.Laplace(0, 1 / lam).expand([p]))
        numpyro.sample("y", dist.Bernoulli(logits=a + X @ b), obs=y)

    # [stage]
    if stage == "compile":
        MCMC(NUTS(model), num_warmup=1, num_samples=1, progress_bar=False).run(
            jax.random.key(1)
        )
        raise SystemExit
    # [numpyro]
    fit = MCMC(NUTS(model), num_warmup=1000, num_samples=1000, num_chains=4)
    fit.run(jax.random.key(1))
    # [end]
    save(fit.get_samples(group_by_chain=True)["b"])


def bambi():
    import bambi as bmb
    import pandas as pd

    stop_unless("load")
    names = [f"x{i}" for i in range(1, p + 1)]
    d = pd.DataFrame(X, columns=names).assign(y=y)
    # [bambi]
    priors = {
        "common": bmb.Prior("Laplace", mu=0, b=1 / lam),
        "Intercept": bmb.Prior("Flat"),  # else "common" shrinks it too
    }
    model = bmb.Model("y ~ " + " + ".join(names), d, family="bernoulli", priors=priors)
    # [stage]
    if stage == "compile":
        model.fit(tune=1, draws=1, chains=1, cores=1, progressbar=False)
        raise SystemExit
    # [bambi]
    fit = model.fit()
    # [end]
    post = fit["posterior"]
    save(np.stack([post[k].values for k in names], axis=-1))


def part_1():
    """Part 1's own Gibbs sampler, written for this one model."""
    from bayespay import posterior
    from bayespay.data import Prep
    from bayespay.penalised import Linear

    stop_unless("load")
    zero = np.zeros(p)
    fit = Linear(Prep(False), zero, 0.0, 0.0, 1.0, lam, X, y.astype(float), True)
    stop_unless("compile")
    save(posterior.logistic_posterior(fit, True, False, 1, keep=1000)[..., 1:])


if __name__ == "__main__":
    import shared  # noqa: F401  (puts Part 1's package on the path)

    globals()[name]()
