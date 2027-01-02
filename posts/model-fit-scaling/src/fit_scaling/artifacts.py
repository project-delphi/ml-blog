"""Save sweep results, check them, and turn them into the files that the pages read.

``artifacts/sweeps/<data set>/*.parquet`` hold one row per seed, size, family and split.
``recalibrated.parquet`` has no splits: it learns from the dev rows and scores the test rows.
``artifacts/explorer/<data set>.json`` hold averages over the seeds for the widget.
``artifacts/run.json`` says which code and which data made them, and whether the run was a
smoke run. ``artifacts/schemas/*.json`` say what the JSON files must look like.
"""

from __future__ import annotations

import ast
import hashlib
import json
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas as pd

from .data import HOME, read_manifest
from .diagnostics import first_perfect, second_descent

ARTIFACTS = HOME / "artifacts"
KEY = ["labels", "path", "order", "kind"]
CURVE = [*KEY, "p", "family", "split"]
SHARED = (
    "metrics",
    "criteria",
    "glm",
    "models",
    "features",
    "splits",
    "oracle",
    "diagnostics",
    "sweeps",
)
LIBRARIES = ("numpy", "scipy", "scikit-learn", "lightgbm")
SPLITS = {
    "train": "Training rows",
    "cv5": "Dev rows, 5-fold",
    "cv2": "Dev rows, 2-fold",
    "test": "Test rows",
    "expanding": "Walk-forward, expanding",
    "rolling": "Walk-forward, rolling",
    "purged": "Purged 5-fold",
    "shuffled": "Shuffled 5-fold (leaks)",
}


# ---- what made a result ----------------------------------------------------------------------


def fingerprint(dataset: str) -> str:
    """A hash of the code and the data behind one data set's sweep."""
    monthly = dataset.startswith("ff")
    source = "finance" if monthly else dataset
    modules = (*SHARED, "finance" if monthly else "draws")
    return _hash(modules, str(read_manifest()["tables"].get(source)))


def recalibration_print(dataset: str, smoke: bool) -> str | None:
    """The same for the losses that are recalibrated after the sweep, where there are any.

    It is kept apart, so that a change there does not ask for the whole sweep again.
    """
    from .experiments import recalibrated

    pieces = recalibrated(dataset, smoke)
    return _hash(("recalibration",), repr(pieces)) if pieces else None


def _hash(modules: tuple[str, ...], more: str) -> str:
    """A hash of some modules of this package and of whatever else decides a result.

    Comments, docstrings and layout do not count, so tidying a module leaves it alone.
    """
    digest = hashlib.sha256()
    for name in modules:
        tree = ast.parse((Path(__file__).parent / f"{name}.py").read_text())
        for node in ast.walk(tree):
            body = getattr(node, "body", None)
            if isinstance(body, list) and body and _is_docstring(body[0]):
                body[:] = body[1:] or [ast.Pass()]
        digest.update(ast.dump(tree).encode())
    digest.update(more.encode())
    return digest.hexdigest()[:16]


def _is_docstring(node: ast.AST) -> bool:
    return (
        isinstance(node, ast.Expr)
        and isinstance(node.value, ast.Constant)
        and isinstance(node.value.value, str)
    )


def recorded() -> dict[str, dict]:
    """How the artifacts of every data set were made."""
    path = ARTIFACTS / "run.json"
    return json.loads(path.read_text()) if path.exists() else {}


def note_run(dataset: str, smoke: bool, **facts: object) -> None:
    """Record how the artifacts of one data set were made."""
    from .experiments import plan

    entry = {
        "fingerprint": fingerprint(dataset),
        "plan": plan(dataset, smoke),
        "smoke": smoke,
        "versions": {name: version(name) for name in LIBRARIES},
        **facts,
    }
    if again := recalibration_print(dataset, smoke):
        entry["recalibration"] = again
    record = {**recorded(), dataset: entry}
    check(record, "run")
    text = json.dumps(record, indent=2, sort_keys=True) + "\n"
    (ARTIFACTS / "run.json").write_text(text)


def state(datasets: list[str]) -> dict[str, str]:
    """For every data set: missing, out of date, smoke or full."""
    from .experiments import plan

    record, out = recorded(), {}
    for dataset in datasets:
        entry = record.get(dataset)
        if entry is None:
            out[dataset] = "missing"
        elif entry["fingerprint"] != fingerprint(dataset):
            out[dataset] = "out of date: the code or the data changed since it was made"
        elif entry["plan"] != plan(dataset, entry["smoke"]):
            out[dataset] = "out of date: the list of experiments changed"
        elif entry.get("recalibration") != recalibration_print(dataset, entry["smoke"]):
            out[dataset] = "out of date: the recalibration changed since it was made"
        else:
            out[dataset] = "smoke run" if entry["smoke"] else "full run"
    return out


# ---- tables -------------------------------------------------------------------------------------


def _short(x: np.ndarray, digits: int = 4) -> np.ndarray:
    """Keep four significant digits, which is more than the noise allows."""
    x = np.asarray(x, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        scale = 10.0 ** (digits - 1 - np.floor(np.log10(np.abs(x))))
        short = np.round(x * scale) / scale
    return np.where(np.isfinite(short), short, x).astype(np.float32)


def pool_curves(rows: list[dict]) -> list[dict]:
    """Add up the reliability curves of the seeds, bin by bin."""
    together: dict[tuple, np.ndarray] = {}
    for row in rows:
        key = tuple(row[name] for name in CURVE)
        sums = together.setdefault(key, np.zeros((10, 3)))
        count = np.asarray(row["count"], dtype=float)
        sums[row["bin"]] += np.column_stack(
            [row["forecast"] * count, row["outcome"] * count, count]
        )
    out = []
    for key, sums in together.items():
        used = np.flatnonzero(sums[:, 2])
        forecast, outcome, count = sums[used].T
        out.append(
            {
                **dict(zip(CURVE, key, strict=True)),
                "bin": used.astype(np.int8),
                "forecast": _short(forecast / count),
                "outcome": _short(outcome / count),
                "count": count.astype(np.int32),
            }
        )
    return out


def save_tables(dataset: str, tables: dict[str, list[dict]]) -> None:
    """Write the result tables of one data set."""
    folder = ARTIFACTS / "sweeps" / dataset
    folder.mkdir(parents=True, exist_ok=True)
    for name, rows in tables.items():
        frame = pd.DataFrame(pool_curves(rows) if name == "curves" else rows)
        for column in frame.columns:
            kind = frame[column].dtype.kind
            if column in ("bin", "forecast", "outcome", "count"):
                continue
            if kind == "f":
                frame[column] = _short(frame[column].to_numpy())
            elif kind == "i":
                frame[column] = frame[column].astype(np.int32)
            else:
                frame[column] = frame[column].astype("category")
        frame.to_parquet(folder / f"{name}.parquet", compression="zstd", index=False)


def save_theory(dataset: str, frame: pd.DataFrame) -> None:
    """Write what large-sample theory predicts for a data set."""
    numbers = frame.select_dtypes("float").columns
    frame = frame.assign(**{name: _short(frame[name].to_numpy()) for name in numbers})
    path = ARTIFACTS / "sweeps" / dataset / "theory.parquet"
    frame.to_parquet(path, compression="zstd", index=False)


def load(dataset: str, table: str = "scores", **keep: object) -> pd.DataFrame:
    """One result table, cut down to the rows whose columns equal ``keep``."""
    frame = pd.read_parquet(ARTIFACTS / "sweeps" / dataset / f"{table}.parquet")
    for column in frame.columns:
        if isinstance(frame[column].dtype, pd.CategoricalDtype):
            frame[column] = frame[column].astype(object)
    for column, value in keep.items():
        frame = frame[frame[column] == value]
    return frame.reset_index(drop=True)


# ---- the widget's files ---------------------------------------------------------------------------


def _list(values: np.ndarray, digits: int = 4) -> list:
    """Numbers for JSON: few digits, and null where there is no finite number."""
    out = []
    for value in np.asarray(values, dtype=float).ravel():
        out.append(float(f"{value:.{digits}g}") if np.isfinite(value) else None)
    return out


def _bins(cells: pd.DataFrame, chances: bool) -> list[float]:
    """One reliability curve as a flat list: forecast, outcome and share of every bin.

    Shares are in thousandths, and so are chances, which keeps the files small.
    """
    if cells.empty:
        return []
    row, out = cells.iloc[0], []
    total = row["count"].sum()
    for f, y, count in zip(row["forecast"], row["outcome"], row["count"], strict=True):
        pair = [round(1000 * v) for v in (f, y)] if chances else _list([f, y], 3)
        out += [*pair, round(1000 * count / total)]
    return out


def _peak(ps: list[int], loss: pd.Series) -> int | None:
    """Where a held-out loss peaks, if it falls by a tenth or more from there."""
    known = np.isfinite(loss.to_numpy())
    if not known.any():
        return None
    p, loss = np.asarray(ps)[known], loss.to_numpy()[known]
    turn = second_descent(p, loss)
    return int(turn["peak"]) if turn["fall"] > 0.1 * loss.max() else None


def explorer(dataset: str, title: str, smoke: bool, n: int) -> dict:
    """Averages over the seeds, arranged for the widget."""
    scores, fits, designs, curves = (
        load(dataset, name) for name in ("scores", "fits", "designs", "curves")
    )
    task = "regression" if "rmse" in scores else "classification"
    shown = (
        ["rmse", "log_score", "crps", "r2", "mse"]
        if task == "regression"
        else ["log_loss", "brier", "log_loss_repaired", "auc", "accuracy", "ece_width"]
    ) + ["alpha", "beta", "reliability", "resolution", "uncertainty", "within"]
    # Markers of double descent: a perfect fit to the training rows, a peak on the others.
    loss, fitted = ("mse", "r2") if task == "regression" else ("log_loss", "accuracy")
    charges = [
        c for c in ("d", "aic", "aicc", "bic", "cp", "waic", "loo", "oob") if c in fits
    ]
    sweeps = []
    for key, design in designs.groupby(KEY, sort=False):
        chosen = dict(zip(KEY, key, strict=True))
        average = design.groupby("p").mean(numeric_only=True)
        ps = list(average.index)
        bests = [
            c for c in average if c.startswith("best_") and average[c].notna().any()
        ]
        here = {
            name: frame[(frame[KEY] == pd.Series(chosen)).all(axis=1)]
            for name, frame in (("scores", scores), ("fits", fits), ("curves", curves))
        }
        families = {}
        for family, fit in here["fits"].groupby("family", sort=False):
            fit = fit.groupby("p").mean(numeric_only=True).reindex(ps)
            rows = here["scores"][here["scores"]["family"] == family]
            bins = here["curves"][here["curves"]["family"] == family]
            inside = rows[rows["split"] == "train"].groupby("p")[fitted].mean()
            perfect = first_perfect(inside.index, inside)
            splits = {}
            for split, part in rows.groupby("split", sort=False):
                mean = part.groupby("p").mean(numeric_only=True).reindex(ps)
                cells = bins[bins["split"] == split]
                splits[split] = {
                    **{c: _list(mean[c]) for c in shown if c in mean},
                    "peak": None if split == "train" else _peak(ps, mean[loss]),
                    "curve": [
                        _bins(cells[cells["p"] == p], task != "regression") for p in ps
                    ],
                }
            families[family] = {
                "charges": {c: _list(fit[c]) for c in charges if fit[c].notna().any()},
                "perfect": int(perfect) if np.isfinite(perfect) else None,
                "splits": splits,
            }
        sweeps.append(
            {
                **chosen,
                "seeds": int(design["seed"].nunique()),
                "p": [int(p) for p in ps],
                "real": [int(v) for v in average["real"]],
                "noise": [int(v) for v in average["noise"]],
                "condition": _list(average["condition"], 3),
                "best": {c.removeprefix("best_"): _list(average[c]) for c in bests},
                "families": families,
            }
        )
    names = {split: SPLITS[split] for split in SPLITS if split in set(scores["split"])}
    classes = {"mnist": 10, "fashion": 10}.get(dataset, 2)
    return {
        "dataset": dataset,
        "title": title,
        "task": task,
        "classes": 0 if task == "regression" else classes,
        "curve_scale": 1 if task == "regression" else 1000,
        "smoke": smoke,
        "n": n,
        "splits": names,
        "sweeps": sweeps,
    }


def save_explorer(dataset: str, title: str, smoke: bool, n: int) -> Path:
    """Write the widget's file of one data set, after checking it against its schema."""
    content = explorer(dataset, title, smoke, n)
    check(content, "explorer")
    path = ARTIFACTS / "explorer" / f"{dataset}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(content, separators=(",", ":"), allow_nan=False) + "\n")
    return path


def check(content: dict, schema: str) -> None:
    """Raise when a JSON document does not match its schema."""
    import jsonschema

    rules = json.loads((ARTIFACTS / "schemas" / f"{schema}.schema.json").read_text())
    jsonschema.validate(content, rules)
