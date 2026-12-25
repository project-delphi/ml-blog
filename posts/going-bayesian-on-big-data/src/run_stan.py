"""Full posteriors for one round of each choice, next to the quick fit, with their compute.

From the post's folder, after src/fetch_data.py, on a machine doing little else:

    caffeinate -i ../../.venv-going-bayesian/bin/python src/run_stan.py

Writes `cache/stan.csv`: k with its spread, the largest gap between a posterior forecast and
the quick fit's in any group, and CPU seconds. Stan's seconds are those of a whole process
and its children, compiling included, less those of a process that only loads the same
libraries. The fastest of three passes counts.
"""

import argparse
import json
import os
import resource
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path

import choices
import numpy as np
import pandas as pd
import pool

ROOT = choices.DATA.parents[2]
RSCRIPT = ROOT / ".renv-going-bayesian" / "bin" / "Rscript"
PASSES = 3
NAMES = {"films": ("liked", "ratings"), "flights": ("late", "trips")}


def last_round(name):
    """The counts of the last year or month, as yes, n and near."""
    d = choices.load(name)
    if name == "films":
        g = d[d.year < choices.YEARS[-1]].groupby("film")[["yes", "n"]].sum()
        return g.yes.to_numpy(), g.n.to_numpy(), np.zeros(len(g), int)
    month = choices.MONTHS[-1]
    key = ["origin", "dest", "airline", "number"]
    known = d[d.month.between(month - 3, month - 1)].sort_values("month").groupby(key)
    g = known.agg(yes=("yes", "sum"), n=("n", "sum"), hour=("hour", "last"))
    return g.yes.to_numpy(), g.n.to_numpy(), g.hour.to_numpy() - 5


def stories():
    """The first half of every story's views, as clicks, shares of views and stories."""
    story, y, m, *_ = choices.split_views(choices.load("headlines"), 0)
    _, share, _, _ = choices.by_story(story, y, m)
    whole = np.bincount(story, m == 0)[story] == 0
    some = np.bincount(story, y)[story] > 0
    use = whole & some
    return y[use], share[use], np.unique(story[use], return_inverse=True)[1]


# ---- inside a process of its own ----------------------------------------------


def here(job, folder):
    import stan

    if job == "none":
        return
    data = json.loads((folder / f"{job}.json").read_text())
    start = data.pop("start")
    program = pool.SPLIT if job == "headlines" else pool.PROGRAM
    # a comment nobody has seen before, so that no cached build is reused
    model = stan.build(f"// {uuid.uuid4()}\n{program}", data=data, random_seed=2026)
    # [start]
    fit = model.sample(num_chains=4, num_samples=1000, init=[start] * 4)
    # [end]
    np.savez(
        folder / f"{job}.npz",
        k=fit["k"],
        rate=fit["rate"] if "rate" in fit else np.ones((1, 1)),
        divergent=fit["divergent__"].sum(),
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


def python(job, folder):
    env = dict(os.environ)
    if sys.platform == "darwin":  # see Part 2's python_tools.find_headers
        sdk = subprocess.check_output(["xcrun", "--show-sdk-path"], text=True).strip()
        env["CPLUS_INCLUDE_PATH"] = f"{sdk}/usr/include/c++/v1"
    script = [sys.executable, "-W", "ignore", __file__, "--job", job]
    return cpu([*script, "--folder", str(folder)], env)


def rscript(job, folder):
    with tempfile.TemporaryDirectory() as cache:  # so that brms compiles every time
        env = os.environ | {
            "PATH": f"{RSCRIPT.parent}:{os.environ['PATH']}",
            "CMDSTAN": str(RSCRIPT.parent / "cmdstan"),
            "STAN_CACHE": cache,
        }
        script = Path(__file__).with_name("pool.R")
        return cpu([RSCRIPT, "--vanilla", script, folder, job], env)


def split_rhat(chains):
    """Split R-hat of one quantity, draws x chains."""
    half = len(chains) // 2
    x = np.concatenate([chains[:half], chains[half : 2 * half]], axis=1)
    within, between = x.var(0, ddof=1).mean(), half * x.mean(0).var(ddof=1)
    return np.sqrt((half - 1) / half + between / half / within)


# ---- the comparison -------------------------------------------------------------


def write(folder, name, yes, n, near, quick):
    t = pool.tally(yes, n, near)
    columns = dict(zip(("yes", "n"), NAMES[name]))
    t.rename(columns=columns | {"near": "hour"}).to_csv(
        folder / f"{name}.csv", index=False
    )
    data = {"J": len(t), "H": int(t.near.max()) + 1, "hour": (t.near + 1).tolist()}
    data |= {c: t[c].tolist() for c in ("yes", "n", "copies")}
    average = yes.sum() / n.sum()
    data["start"] = {"rate": [average] * data["H"], "k": 10.0}
    (folder / f"{name}.json").write_text(json.dumps(data))
    return len(t)


def best(run, *args):
    return min(run(*args) for _ in range(PASSES))


def timed(work):
    seconds = []
    for _ in range(PASSES):
        start = time.process_time()
        out = work()
        seconds.append(time.process_time() - start)
    return out, min(seconds)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--job")
    parser.add_argument("--folder", type=Path)
    args = parser.parse_args()
    if args.job:
        return here(args.job, args.folder)
    rows = []

    def add(**row):
        rows.append(row)
        print(row, flush=True)

    with tempfile.TemporaryDirectory() as scratch:
        folder = Path(scratch)
        idle = {
            "PyStan": best(python, "none", folder),
            "brms": best(rscript, "none", folder),
        }
        for name in NAMES:
            yes, n, near = last_round(name)
            (rate, k), seconds = timed(lambda: pool.fit(yes, n, near))
            size = dict(choice=name, rows=n.sum(), groups=len(n))
            size["distinct"] = write(folder, name, yes, n, near, (rate, k))
            add(**size, model="quick", k=k, seconds=seconds)
            quick = pool.forecast(n, yes / n, rate[near], k)

            def rival():
                lam = pool.tune(yes, n, near, choices.rng(5))
                return pool.ridge(yes, n, near, lam)

            add(**size, model="ridge", seconds=timed(rival)[1])

            seconds = best(python, name, folder) - idle["PyStan"]
            f = np.load(folder / f"{name}.npz")
            draws = f["k"][0], f["rate"]
            mean = np.zeros(len(n))
            for i in range(0, 4000, 20):  # every twentieth draw of the posterior
                mean += pool.forecast(n, yes / n, draws[1][near, i], draws[0][i]) / 200
            # PyStan stores draw 1 of every chain, then draw 2 of every chain
            rhat = max(split_rhat(v.reshape(-1, 4)) for v in (draws[0], *draws[1]))
            add(**size, model="PyStan", k=draws[0].mean(), sd=draws[0].std(), rhat=rhat,
                divergent=int(f["divergent"]), gap=np.abs(mean - quick).max(),
                seconds=seconds)  # fmt: skip

            seconds = best(rscript, name, folder) - idle["brms"]
            t = pd.read_csv(folder / f"{name}-brms.csv").set_index("what")
            at = t["mean"].drop("k").to_numpy()
            mean = pool.forecast(n, yes / n, at[near], t["mean"]["k"])
            add(**size, model="brms", k=t["mean"]["k"], sd=t.sd["k"], rhat=t.rhat.max(),
                divergent=int(t.divergent.max()), gap=np.abs(mean - quick).max(),
                seconds=seconds)  # fmt: skip

        yes, share, story = stories()
        k, seconds = timed(lambda: pool.fit_split(yes, share, story))
        versions = np.bincount(story)
        size = dict(choice="headlines", rows=yes.sum(), groups=len(yes))
        size["distinct"] = len(yes)
        add(**size, model="quick", k=k, seconds=seconds)
        data = {"S": len(versions), "V": len(yes), "versions": versions.tolist()}
        data |= {"yes": yes.tolist(), "share": share.tolist(), "start": {"k": 10.0}}
        (folder / "headlines.json").write_text(json.dumps(data))
        seconds = best(python, "headlines", folder) - idle["PyStan"]
        f = np.load(folder / "headlines.npz")
        draws = f["k"][0]
        add(**size, model="PyStan", k=draws.mean(), sd=draws.std(),
            rhat=split_rhat(draws.reshape(-1, 4)), divergent=int(f["divergent"]),
            seconds=seconds)  # fmt: skip
    pd.DataFrame(rows).to_csv(
        choices.DATA.parent / "cache" / "stan.csv", index=False, float_format="%.6g"
    )


if __name__ == "__main__":
    main()
