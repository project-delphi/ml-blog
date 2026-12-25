"""CPU seconds from training rows to forecasts, on one split of the `known` question.

From the post's folder, on a machine that is doing as little else as possible:

    caffeinate -i ../../.venv-going-bayesian/bin/python src/run_timing.py

Writes `cache/timing.csv`. Every number is the CPU time of a whole process and its
children, less that of a process which only loads the same libraries and data. The
fastest of three passes counts: other work on the machine can only slow a pass down. The
Stan models are compiled afresh in every pass.
"""

import os

for _name in ("VECLIB_MAXIMUM", "OPENBLAS_NUM", "OMP_NUM", "NUMBA_NUM"):
    os.environ[f"{_name}_THREADS"] = "1"

import argparse  # noqa: E402
import resource  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402
import uuid  # noqa: E402
from pathlib import Path  # noqa: E402

import mixes  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from bayespay import penalised  # noqa: E402

PASSES = 3
PYTHON = {"ridge": "load", "ridge, mix columns": "load", "PyStan, mix": "load stan"}
R = {"lmer": "lmer", "brms, pooled": "pooled", "brms, mix": "mix"}


def here(job):
    """The work itself, inside the timed process."""
    t = mixes.load("known", 0, 0)
    X, X_new = (np.column_stack(pair) for pair in ((t.X, t.mix), (t.X_new, t.mix_new)))
    # numba compiles once per machine, so let it do that before the clock matters
    if job == "ridge":
        mixes.conformal(mixes.ridge, t.X, t, t.X_new)
    if job == "ridge, mix columns":
        mixes.conformal(mixes.TwoDials, X, t, X_new)
    if job == "load stan":
        import stan  # noqa: F401
    if job == "PyStan, mix":
        # a comment nobody has seen before, so that no cached build is reused
        mixes.PROGRAM = f"// {uuid.uuid4()}\n{mixes.PROGRAM}"
        d = penalised.design(t.X, t.y, False, True)
        mixes.predict(
            mixes.sample(d, t, mixes.ridge(t.X, t.y, t.folds).lam, 1), d, t, 1
        )


def cpu(command, env):
    def used():
        u = resource.getrusage(resource.RUSAGE_CHILDREN)
        return u.ru_utime + u.ru_stime

    start = used()
    done = subprocess.run(command, env=env, capture_output=True, text=True)
    if done.returncode:
        raise RuntimeError(done.stderr[-3000:])
    return used() - start


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--job")
    args = parser.parse_args()
    if args.job:
        return here(args.job)
    env = dict(os.environ)
    if sys.platform == "darwin":  # see Part 2's python_tools.find_headers
        sdk = subprocess.check_output(["xcrun", "--show-sdk-path"], text=True).strip()
        env["CPLUS_INCLUDE_PATH"] = f"{sdk}/usr/include/c++/v1"

    def python(job):
        return cpu([sys.executable, "-W", "ignore", __file__, "--job", job], env)

    def rscript(job):
        with tempfile.TemporaryDirectory() as cache:
            there = env | {
                "PATH": f"{mixes.RSCRIPT.parent}:{env['PATH']}",
                "CMDSTAN": str(mixes.RSCRIPT.parent / "cmdstan"),
                "STAN_CACHE": cache,
            }
            there.pop("CPLUS_INCLUDE_PATH", None)
            script = Path(__file__).with_name("mixes.R")
            return cpu([mixes.RSCRIPT, "--vanilla", script, folder, job], there)

    with tempfile.TemporaryDirectory() as scratch:
        folder, t = Path(scratch), mixes.load("known", 0, 0)
        d = penalised.design(t.X, t.y, False, True)
        mixes.write(folder, t, d, mixes.ridge(t.X, t.y, t.folds).lam)
        rows = []
        for models, run, base in ((PYTHON, python, None), (R, rscript, "none")):
            for model, job in models.items():
                idle, job = (job, model) if base is None else (base, job)
                quick = min(run(idle) for _ in range(PASSES))
                full = min(run(job) for _ in range(PASSES))
                rows.append(dict(model=model, seconds=full - quick))
                print(rows[-1], flush=True)
    pd.DataFrame(rows).to_csv(
        mixes.POST / "cache" / "timing.csv", index=False, float_format="%.4g"
    )


if __name__ == "__main__":
    main()
