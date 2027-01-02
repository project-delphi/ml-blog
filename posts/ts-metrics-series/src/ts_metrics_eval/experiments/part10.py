"""Part 10: which metric notices which fault.

A made-up series has a known best forecast: the generator's own. A fault is
planted in a copy of that forecast, and every metric of the series scores the copy.
The question is not whether the copy is worse, which is known, but whether the
metric would tell.

- **The series.** 720 hours, forecast one hour ahead: a daily pattern and a slow
  trend, a jump of 4 calm standard deviations that was announced, and a loud last
  third with 3 times the noise.
- **The clean forecast** is normal, centred on the true mean, with the true spread.
- **Six faults**, each at seven sizes: the centre is shifted; the spread is too
  narrow, too wide, or one number for calm and loud hours alike; the centre learns
  the jump late; the centre leans on an input unrelated to the series.
- **Eight metrics**, each on the whole test and on three parts of it.

A metric raises an alarm when it is worse than 95% of the clean forecasts of
20,000 series. Its power against a fault is the share of the 20,000 damaged
forecasts that raise it. 5% is blind, 100% is certain.

The scores of a normal forecast depend on the series only through the outcome
minus the clean centre, which is the shock of that hour (``synth.oracle_steps``).
So the 20,000 series are drawn as shocks, and one full series is generated for
the picture.
"""

from __future__ import annotations

import numpy as np
from scipy import optimize, special, stats

from .. import artifacts, metrics, seeds, synth
from ..synth import Spec

RUNS = 20_000
BLOCKS = 5  # the runs are split into blocks to see how far a share moves
CHUNK = 2_500  # runs scored at a time, to keep the memory small
HISTORY, TEST, PERIOD = 480, 720, 24
JUMP_AT, AFTER, LOUD_AT = 240, 48, 480  # hours of the test
NOISE = 0.02  # sd of a calm shock, as a share of the level
JUMP = 4.0  # the jump, in calm sds
LOUD = 3.0  # noise of the loud stretch over the calm one
LEARN = 0.3  # share of what is left of the jump that the late forecast learns an hour
LEVEL = 0.8  # of the interval
ALARM = 0.05  # share of clean forecasts that raise an alarm

METRICS = {
    "mae": "MAE",
    "rmse": "RMSE",
    "bias": "Mean error",
    "coverage": "Coverage",
    "interval": "Interval score",
    "crps": "CRPS",
    "log": "Log score",
    "pit": "PIT",
}
REGIMES = {
    "whole": "Whole test",
    "calm": "Calm hours",
    "after": "After the jump",
    "loud": "Loud hours",
}
# sizes: what the slider of the widget steps through. shown: the size in the tables.
FAULTS = {
    "shift": {
        "label": "Shifted",
        "about": "the centre is too high by a share of the spread",
        "sizes": (0.05, 0.1, 0.15, 0.2, 0.3, 0.5, 1.0),
        "shown": 0.2,
        "size": "{} sd too high",
    },
    "narrow": {
        "label": "Too narrow",
        "about": "the spread is multiplied by a number below 1",
        "sizes": (0.95, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4),
        "shown": 0.8,
        "size": "spread × {}",
    },
    "wide": {
        "label": "Too wide",
        "about": "the spread is multiplied by a number above 1",
        "sizes": (1.05, 1.1, 1.25, 1.5, 1.75, 2.0, 3.0),
        "shown": 1.25,
        "size": "spread × {}",
    },
    "one": {
        "label": "One spread",
        "about": "one spread for calm and loud hours, set so that the 80% interval "
        "holds 80% of the whole test",
        "sizes": (1.1, 1.25, 1.5, 2.0, 3.0, 4.0, 6.0),
        "shown": LOUD,
        "size": "loud noise × {}",
    },
    "late": {
        "label": "Late at the jump",
        "about": "the centre learns the jump from the data, 30% of what is left "
        "each hour",
        "sizes": (0.5, 1.0, 2.0, 3.0, 4.0, 6.0, 8.0),
        "shown": JUMP,
        "size": "jump of {} sd",
    },
    "input": {
        "label": "Irrelevant input",
        "about": "the centre moves with an input that has nothing to do with the "
        "series",
        "sizes": (0.1, 0.2, 0.3, 0.5, 0.7, 1.0, 1.5),
        "shown": 0.3,
        "size": "weight of {} sd",
    },
}


def spec(loud: float = LOUD, jump: float = JUMP) -> Spec:
    """The made-up series: history, then a test with a jump and a loud stretch."""
    n = HISTORY + TEST
    return Spec(
        n=n,
        period=PERIOD,
        level=100.0,
        trend=0.0001,
        season=0.1,
        changepoints=(((HISTORY + JUMP_AT) / n, jump * NOISE),),
        noise=NOISE,
        ar=0.6,
        hetero=loud,
        loud=(((HISTORY + LOUD_AT) / n, 1.0),),
        n_irrelevant=1,
    )


def spread(loud: float = LOUD) -> np.ndarray:
    """The sd of the shock at each hour of the test, from the generator."""
    made = spec(loud=loud)
    return synth.sd_of(made, synth.signal_of(made))[HISTORY:]


def regimes() -> dict[str, np.ndarray]:
    """The hours of the test that each part holds."""
    hour = np.arange(TEST)
    after = (hour >= JUMP_AT) & (hour < JUMP_AT + AFTER)
    loud = hour >= LOUD_AT
    return {
        "whole": np.ones(TEST, bool),
        "calm": ~after & ~loud,
        "after": after,
        "loud": loud,
    }


def inputs() -> np.ndarray:
    """One path a run of an input unrelated to the series: the generator's AR(1)."""
    gen = seeds.rng("part10", "input")
    x = np.empty((RUNS, TEST))
    x[:, 0] = gen.standard_normal(RUNS)
    shocks = gen.standard_normal((RUNS, TEST)) * np.sqrt(1 - synth.INPUT_AR**2)
    for t in range(1, TEST):
        x[:, t] = synth.INPUT_AR * x[:, t - 1] + shocks[:, t]
    return x


def one_spread(sd: np.ndarray) -> float:
    """The single spread whose 80% interval holds 80% of all the hours.

    A forecaster that sets one spread from all of its errors arrives here: right
    on the whole, too wide where the noise is calm and too narrow where it is loud.
    """
    if sd.min() == sd.max():
        return float(sd.min())  # one noise level: the true spread is the answer
    z = special.ndtri(0.5 + LEVEL / 2)

    def held(c: float) -> float:
        return float(np.mean(2 * stats.norm.cdf(z * c / sd) - 1)) - LEVEL

    return float(optimize.brentq(held, sd.min(), sd.max()))


def damage(
    fault: str, size: float, sd: np.ndarray, x: np.ndarray
) -> tuple[np.ndarray | float, np.ndarray]:
    """What a fault does to the clean forecast: its centre's shift, and its spread.

    ``sd`` is the true spread at each hour and ``x`` the unrelated input, runs by
    hours. The shift is the damaged centre minus the clean one.
    """
    if fault == "shift":
        return size * sd, sd
    if fault in ("narrow", "wide"):
        return 0.0, size * sd
    if fault == "one":
        return 0.0, np.full(len(sd), one_spread(sd))
    if fault == "late":
        since = np.arange(TEST) - JUMP_AT
        left = np.where(since >= 0, (1 - LEARN) ** np.maximum(since, 0), 0.0)
        # The level went up by ``size`` calm sds, and the centre has not followed yet.
        return -size * sd[JUMP_AT - 1] * left, sd
    if fault == "input":
        return size * sd * x, sd
    raise ValueError(f"unknown fault: {fault}")


def scored(
    err: np.ndarray, shift: np.ndarray | float, sd: np.ndarray, where: np.ndarray
) -> dict[str, np.ndarray]:
    """Every metric of one forecast on the hours in ``where``: one value a run.

    ``err`` is the outcome minus the clean centre, runs by hours. The forecast is
    normal, its centre ``shift`` above the clean one, with spread ``sd``. The three
    diagnostics are measured as distances from their targets, so that for every
    metric a larger value is worse: the size of the mean error, the gap between the
    coverage and 80%, and the distance of the PIT values from uniform.
    """
    y = err[:, where]
    centre = np.broadcast_to(shift, err.shape)[:, where]
    width = np.broadcast_to(sd, err.shape)[:, where]
    miss = centre - y
    lower, upper = metrics.gaussian_interval(centre, width, LEVEL)
    inside = np.mean((y >= lower) & (y <= upper), axis=1)
    return {
        "mae": np.mean(np.abs(miss), axis=1),
        "rmse": np.sqrt(np.mean(miss**2, axis=1)),
        "bias": np.abs(np.mean(miss, axis=1)),
        "coverage": np.abs(inside - LEVEL),
        "interval": np.mean(
            metrics.interval_score_each(y, lower, upper, 1 - LEVEL), axis=1
        ),
        "crps": np.mean(metrics.crps_gaussian_each(y, centre, width), axis=1),
        "log": np.mean(metrics.log_score_gaussian_each(y, centre, width), axis=1),
        "pit": metrics.pit_gap(metrics.pit_gaussian(y, centre, width)),
        # Not metrics of the table: the raw coverage, for the reader.
        "inside": inside,
    }


def scored_runs(
    eps: np.ndarray,
    x: np.ndarray,
    fault: str | None,
    size: float,
    sd: np.ndarray,
    where: dict[str, np.ndarray],
) -> dict[str, dict[str, np.ndarray]]:
    """``scored`` for every run and every part of the test; no fault is the clean one."""
    pieces: dict[str, list[dict]] = {name: [] for name in where}
    for start in range(0, len(eps), CHUNK):
        rows = slice(start, start + CHUNK)
        shift, width = (0.0, sd) if fault is None else damage(fault, size, sd, x[rows])
        for name, mask in where.items():
            pieces[name].append(scored(sd * eps[rows], shift, width, mask))
    return {
        name: {m: np.concatenate([piece[m] for piece in found]) for m in found[0]}
        for name, found in pieces.items()
    }


def power(damaged: np.ndarray, clean: np.ndarray) -> float:
    """Share of damaged forecasts that a metric scores worse than 95% of clean ones."""
    return float(np.mean(damaged > np.quantile(clean, 1 - ALARM)))


def compare(clean: dict, damaged: dict) -> dict:
    """One fault of one size on one part of the test, against the clean forecast."""
    blocks = np.array_split(np.arange(RUNS), BLOCKS)
    by_block = np.array(
        [[power(damaged[m][b], clean[m][b]) for m in METRICS] for b in blocks]
    )
    return {
        "power": [power(damaged[m], clean[m]) for m in METRICS],
        # Half the range of the share over the blocks: how far it moves by chance.
        "moves": (by_block.max(axis=0) - by_block.min(axis=0)) / 2,
        "false": [power(clean[m], clean[m]) for m in METRICS],
        "coverage": float(damaged["inside"].mean()),
        "clean_coverage": float(clean["inside"].mean()),
        # Mean score of the damaged forecast over the clean one's, less one; for
        # the log score, the nats it adds.
        "change": {
            m: float(damaged[m].mean() / clean[m].mean() - 1)
            for m in ("mae", "rmse", "interval", "crps")
        }
        | {"log": float(damaged["log"].mean() - clean["log"].mean())},
    }


def example() -> dict:
    """One generated series, with the clean forecast and two damaged ones."""
    series = synth.generate(spec(), "part10")
    centre, sd = synth.oracle_steps(series, HISTORY, HISTORY + TEST)
    half = special.ndtri(0.5 + LEVEL / 2)
    late, _ = damage("late", JUMP, sd, np.zeros(TEST))
    return {
        "y": series.y[HISTORY:],
        "centre": centre,
        "half": half * sd,  # half the width of the clean 80% interval
        "one": half * one_spread(sd),  # and of the one-spread interval
        "late": late,  # the late centre minus the clean one
    }


def build() -> dict[str, dict]:
    """Run the part. Returns its two artifacts."""
    eps = seeds.rng("part10", "shocks").standard_normal((RUNS, TEST))
    x = inputs()
    where = regimes()
    clean_at: dict[float, dict] = {}

    def clean(loud: float) -> dict:
        if loud not in clean_at:
            clean_at[loud] = scored_runs(eps, x, None, 0.0, spread(loud), where)
        return clean_at[loud]

    found = {}
    for fault, setting in FAULTS.items():
        found[fault] = []
        for size in setting["sizes"]:
            loud = size if fault == "one" else LOUD
            damaged = scored_runs(eps, x, fault, size, spread(loud), where)
            found[fault].append(
                {name: compare(clean(loud)[name], damaged[name]) for name in where}
            )

    def shown(fault: str) -> int:
        return FAULTS[fault]["sizes"].index(FAULTS[fault]["shown"])

    def label(fault: str, size: float) -> str:
        return FAULTS[fault]["size"].format(f"{size:g}")

    proper = all(
        cell["whole"]["change"][m] > 0
        for cells in found.values()
        for cell in cells
        for m in ("crps", "log")
    )
    moves = np.array(
        [cell[name]["moves"] for cells in found.values() for cell in cells for name in where]
    )  # fmt: skip
    false = np.array(
        [cell[name]["false"] for cells in found.values() for cell in cells for name in where]
    )  # fmt: skip
    sd = spread()
    page = {
        "meta": artifacts.describe(),
        "setup": {
            "runs": RUNS,
            "blocks": BLOCKS,
            "history": HISTORY,
            "test": TEST,
            "period": PERIOD,
            "jump_at": JUMP_AT,
            "jump": JUMP,
            "loud_at": LOUD_AT,
            "loud": LOUD,
            "learn": LEARN,
            "level": LEVEL,
            "alarm": ALARM,
            "calm_sd": float(sd[0]),
            "loud_sd": float(sd[-1]),
            "one_spread": one_spread(sd) / float(sd[0]),
            "parts": {name: int(mask.sum()) for name, mask in where.items()},
        },
        "metrics": METRICS,
        "regimes": REGIMES,
        "faults": {
            fault: {
                "label": setting["label"],
                "about": setting["about"],
                "shown": shown(fault),
                "size": label(fault, setting["shown"]),
                # At the size shown: the change of each score and the coverage.
                "change": {
                    name: found[fault][shown(fault)][name]["change"] for name in where
                },
                "coverage": {
                    name: found[fault][shown(fault)][name]["coverage"] for name in where
                },
            }
            for fault, setting in FAULTS.items()
        },
        "proper": proper,
        "moves": {"largest": float(moves.max()), "typical": float(np.median(moves))},
        "false": {"least": float(false.min()), "most": float(false.max())},
        "example": example(),
    }
    widget = {
        "alarm": ALARM,
        "runs": RUNS,
        "level": LEVEL,
        "metrics": list(METRICS),
        "metric_labels": METRICS,
        "regimes": {
            name: {"label": REGIMES[name], "n": int(mask.sum())}
            for name, mask in where.items()
        },
        "faults": {
            fault: {
                "label": setting["label"],
                "sizes": [label(fault, size) for size in setting["sizes"]],
                "shown": shown(fault),
                "power": {
                    name: [cell[name]["power"] for cell in found[fault]]
                    for name in where
                },
                "coverage": {
                    name: [cell[name]["coverage"] for cell in found[fault]]
                    for name in where
                },
            }
            for fault, setting in FAULTS.items()
        },
    }
    return {"part10": page, "widgets/part10": widget}
