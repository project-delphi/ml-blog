"""Both questions, 25 splits each: with the offset per mix, without it, and the rivals.

From the post's folder:

    caffeinate -i ../../.venv-going-bayesian/bin/python src/run_benchmark.py --workers 6

Writes `cache/cells.csv`, one row per question, split, kind of row and model. A finished
split is kept in `cache/parts/`, in a folder named after the code and the data, so an
interrupted run picks up where it stopped.
"""

import os

for _name in ("VECLIB_MAXIMUM", "OPENBLAS_NUM", "OMP_NUM", "NUMBA_NUM"):
    os.environ[f"{_name}_THREADS"] = "1"

import argparse  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import shutil  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ThreadPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import mixes  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from bayespay import evaluate, penalised  # noqa: E402
from bayespay.posterior import Draws, split_rhat  # noqa: E402

CACHE = mixes.POST / "cache"


def fingerprint():
    """A short name for the code, the data and the tool versions behind a result."""
    here, part1 = Path(__file__).parent, mixes.POST.parent / "does-going-bayesian-pay"
    files = [
        *(here / f for f in ("run_benchmark.py", "mixes.py", "mixes.R")),
        *part1.glob("src/bayespay/*.py"), part1 / "data" / "concrete.csv",
        *(mixes.ROOT / "series" / "going-bayesian").glob("*/*.*"),  # tool versions
    ]  # fmt: skip
    digest = hashlib.sha256()
    for f in sorted(files):
        digest.update(f.read_bytes())
    return digest.hexdigest()[:12]


class Some:
    """The same forecast for some of the rows."""

    def __init__(self, pred, keep):
        self.pred, self.keep, self.mean = pred, keep, pred.mean[keep]

    def quantile(self, q):
        return self.pred.quantile(q)[self.keep]

    def interval(self, level):
        lo, hi = self.pred.interval(level)
        return lo[self.keep], hi[self.keep]


def find_headers():
    """PyStan's compiler needs the Mac SDK's C++ headers; see Part 2's python_tools.py."""
    if sys.platform == "darwin":
        sdk = subprocess.check_output(["xcrun", "--show-sdk-path"], text=True).strip()
        os.environ["CPLUS_INCLUDE_PATH"] = f"{sdk}/usr/include/c++/v1"


def run_r(folder, stan_cache):
    env = os.environ | {
        "PATH": f"{mixes.RSCRIPT.parent}:{os.environ['PATH']}",
        "CMDSTAN": str(mixes.RSCRIPT.parent / "cmdstan"),
        "STAN_CACHE": str(stan_cache),
    }
    env.pop("CPLUS_INCLUDE_PATH", None)  # R's compiler must not see PyStan's setting
    script = Path(__file__).with_name("mixes.R")
    done = subprocess.run(
        [str(mixes.RSCRIPT), "--vanilla", str(script), str(folder)],
        env=env, capture_output=True, text=True,
    )  # fmt: skip
    if done.returncode:
        raise RuntimeError(done.stderr[-3000:])
    return json.loads((folder / "r.json").read_text())


def forecasts(t, folder, stan_cache):
    """Yield (model, forecast, extras); a bare array is a forecast with no spread.

    `lam_mix` is the penalty on the offsets: tuned by the ridge, and learned as
    sigma^2 / tau^2 by the models that estimate both.
    """
    fit, pred = mixes.conformal(mixes.ridge, t.X, t, t.X_new)
    yield "ridge", pred, dict(lam=fit.lam)
    X, X_new = (np.column_stack(pair) for pair in ((t.X, t.mix), (t.X_new, t.mix_new)))
    two, pred = mixes.conformal(mixes.TwoDials, X, t, X_new)
    yield "ridge, mix columns", pred, dict(lam=two.lam, lam_mix=two.lam_mix)
    if t.known.any():  # the same fit, with bounds measured on whole mixes left out
        whole = mixes.hold_out_mixes(t)
        _, bounds = mixes.conformal(mixes.TwoDials, X, whole, X_new)
        yield "ridge, bounds from new mixes", bounds, {}

    d = penalised.design(t.X, t.y, False, True)
    post = mixes.sample(d, t, fit.lam, 2026)
    # PyStan stores draw 1 of every chain, then draw 2 of every chain
    chains = np.vstack([post[k] for k in ("a", "b", "sigma", "tau", "u")])
    extras = dict(
        lam=fit.lam,
        tau=d.scale * post["tau"].mean(),
        sigma=d.scale * post["sigma"].mean(),
        lam_mix=np.median((post["sigma"] / post["tau"]) ** 2),
        rhat=split_rhat(chains.reshape(len(chains), -1, 4).T).max(),
        divergent=int(post["divergent__"].sum()),
    )
    yield "PyStan, mix", Draws(*mixes.predict(post, d, t, 2026)), extras

    mixes.write(folder, t, d, fit.lam)
    info = run_r(folder, stan_cache)
    for extras in info.values():  # standardised units, so back to MPa
        extras |= {k: d.scale * extras[k] for k in ("tau", "sigma") if k in extras}
    for name in ("mix", "pooled"):
        mean = np.fromfile(folder / f"brms_{name}_mean.bin", "<f8")
        draws = np.fromfile(folder / f"brms_{name}_draws.bin", "<f8")
        draws = draws.reshape((-1, len(mean)), order="F")
        pred = Draws(d.centre + d.scale * mean, d.centre + d.scale * draws)
        yield f"brms, {name}", pred, info[name] | {"lam": fit.lam}
    mean = np.fromfile(folder / "lmer_mean.bin", "<f8")
    yield "lmer", d.centre + d.scale * mean, info["lmer"]


def folders():
    parts, stan_cache = CACHE / "parts" / fingerprint(), CACHE / "parts" / "stan"
    for folder in (parts, stan_cache):
        folder.mkdir(parents=True, exist_ok=True)
    return parts, stan_cache


def one_split(task, r, f):
    parts, stan_cache = folders()
    done = parts / f"{task}-{r}-{f}.csv"
    if done.exists():
        return
    start, folder, cells = time.time(), parts / f"{task}-{r}-{f}", []
    t = mixes.load(task, r, f)
    for model, pred, extras in forecasts(t, folder, stan_cache):
        for kind, keep in (("known", t.known), ("unseen", ~t.known)):
            if not keep.any():
                continue
            y = t.y_new[keep]
            if isinstance(pred, np.ndarray):
                scores = {"score": np.sqrt(((y - pred[keep]) ** 2).mean())}
            else:
                scores = evaluate.score(mixes.DATA, Some(pred, keep), y)
            row = dict(task=task, repeat=r, fold=f, rows=kind, model=model, m=len(y))
            cells.append(row | scores | extras)
    temp = done.with_suffix(".tmp")
    pd.DataFrame(cells).to_csv(temp, index=False)
    temp.rename(done)
    shutil.rmtree(folder)
    print(f"{task} repeat {r} fold {f}: {time.time() - start:.0f} s")


def launch(job):
    """One split in a process of its own; see Part 2's run_benchmark.py for the reason."""
    command = [sys.executable, "-W", "ignore", __file__, "--one", *map(str, job)]
    done = subprocess.run(command, capture_output=True, text=True)
    last = (done.stdout.splitlines() or [f"{job}: kept from an earlier run"])[-1]
    print(done.stderr[-3000:] if done.returncode else last, flush=True)
    return done.returncode


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--splits", type=int, default=mixes.REPEATS * mixes.FOLDS)
    parser.add_argument("--one", nargs=3, metavar=("QUESTION", "REPEAT", "FOLD"))
    args = parser.parse_args()
    find_headers()
    if args.one:
        return one_split(args.one[0], *map(int, args.one[1:]))
    parts, _ = folders()
    jobs = [
        (t, *divmod(k, mixes.FOLDS)) for k in range(args.splits) for t in mixes.TASKS
    ]
    with ThreadPoolExecutor(args.workers) as pool:  # the first alone, to compile
        failed = launch(jobs[0]) or sum(pool.map(launch, jobs[1:]))
    if failed:
        raise SystemExit("A split failed. Run this again to retry the missing ones.")
    cells = pd.concat(
        [pd.read_csv(parts / f"{t}-{r}-{f}.csv") for t, r, f in sorted(jobs)]
    )
    columns = [
        "score",
        "cost10",
        "cover",
        "width",
        "lam_mix",
        "tau",
        "sigma",
        "rhat",
        "divergent",
    ]
    print(cells.groupby(["task", "rows", "model"])[columns].mean().round(3).to_string())
    if args.splits < mixes.REPEATS * mixes.FOLDS:
        print("Partial run: the cache file is left as it was.")
        return
    cells.to_csv(CACHE / "cells.csv", index=False, float_format="%.6g")


if __name__ == "__main__":
    main()
