"""Run the sweeps and write the artifacts that the pages read.

    python -m fit_scaling.run_sweeps --dataset synth-logit mnist
    python -m fit_scaling.run_sweeps --smoke --replace  # everything, at toy size
    python -m fit_scaling.run_sweeps --list             # what there is, and its state
    python -m fit_scaling.run_sweeps --export           # rebuild the widget files only

Finished pieces are kept in ``artifacts/parts/``, so an interrupted run carries on where it
stopped. A piece is computed again when its settings, the code or the data have changed.

The pages read one set of results, so a smoke run takes the place of a full one. It stops
before it does that, unless ``--replace`` says that this is fine.
"""

from __future__ import annotations

import os

# One thread per process: the pieces already keep every core busy. These must be set before
# NumPy is first imported, here and in every worker.
for _name in (
    "VECLIB_MAXIMUM_THREADS",
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
):
    os.environ[_name] = "1"

import argparse  # noqa: E402
import hashlib  # noqa: E402
import pickle  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
from dataclasses import asdict  # noqa: E402
from multiprocessing import get_context  # noqa: E402
from pathlib import Path  # noqa: E402

import pandas as pd  # noqa: E402

from . import (  # noqa: E402
    artifacts,
    data,
    draws,
    experiments,
    finance,
    recalibration,
    theory,
)
from .sweeps import Piece, grow  # noqa: E402

PARTS = artifacts.ARTIFACTS / "parts"
ZOO = experiments.ZOO


def source(dataset: str) -> str | None:
    """The downloaded table behind a data set, or nothing for the synthetic ones."""
    if dataset.startswith("synth"):
        return None
    return "finance" if dataset.startswith("ff") else dataset


def run_piece(piece: Piece, smoke: bool) -> dict[str, list[dict]]:
    """Compute one piece from scratch."""
    if piece.dataset.startswith("ff"):
        draw = finance.make_draw(piece, step=120 if smoke else finance.STEP)
    else:
        draw = draws.make_draw(piece, test_rows=500 if smoke else 4000)
    return asdict(grow(piece, draw))


def run_zoo(seed: int, smoke: bool) -> list[dict]:
    """Compute one seed of the strategy zoo."""
    size = ZOO[smoke]
    return finance.zoo(seed, size["sizes"], size["models"])


def run_recalibration(piece: Piece, smoke: bool) -> list[dict]:
    """Recalibrate the models of one piece on the dev set."""
    draw = draws.make_draw(piece, test_rows=500 if smoke else 4000)
    return recalibration.run(piece, draw)


def _stored(path: Path, work: object, *arguments: object) -> tuple[Path, float]:
    """Compute and store one result unless it is stored already."""
    if path.exists():
        return path, 0.0
    start = time.time()
    result = work(*arguments)
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_suffix(".part")
    part.write_bytes(pickle.dumps(result))
    part.rename(path)
    return path, time.time() - start


def _place(dataset: str, *facts: object) -> Path:
    """Where a result is kept: the name changes with its settings, the code and the data."""
    text = repr((facts, artifacts.fingerprint(dataset)))
    name = hashlib.sha256(text.encode()).hexdigest()[:20]
    return PARTS / dataset / f"{name}.pkl"


def _finish(dataset: str, jobs: list[tuple], workers: int) -> list:
    """Run the jobs whose results are not stored yet, and load all the results."""
    start, done, paths = time.time(), 0, []
    with ProcessPoolExecutor(workers, mp_context=get_context("spawn")) as pool:
        waiting = [
            pool.submit(_stored, path, work, *rest) for work, *rest, path in jobs
        ]
        for finished in as_completed(waiting):
            path, seconds = finished.result()
            paths.append(path)
            done += 1
            minutes = (time.time() - start) / 60
            print(
                f"{dataset}: {done}/{len(jobs)} after {minutes:.1f} min "
                f"(this piece took {seconds:.0f} s)",
                flush=True,
            )
    return [pickle.loads(path.read_bytes()) for path in sorted(paths)]


def sweep(dataset: str, smoke: bool, workers: int) -> None:
    """Run every missing piece of one data set and write its artifacts."""
    if table := source(dataset):
        data.table(table)  # download and check before the workers start
    zoo = dataset == "ff-zoo"
    if zoo:
        jobs = [
            (run_zoo, seed, smoke, _place("ff-zoo", seed, ZOO[smoke]))
            for seed in range(ZOO[smoke]["seeds"])
        ]
    else:
        listed = sorted(experiments.pieces(dataset, smoke), key=experiments.cost)[::-1]
        jobs = [
            (run_piece, piece, smoke, _place(dataset, piece, smoke)) for piece in listed
        ]
    results = _finish(dataset, jobs, workers)
    if zoo:
        rows = [row for result in results for row in result]
        tables = {"zoo": _sorted(rows, ["seed", "how", "p"])}
        facts = {"seeds": ZOO[smoke]["seeds"]}
    else:
        order = ["labels", "path", "order", "kind", "seed", "p", "family", "split"]
        tables = {
            name: _sorted([row for result in results for row in result[name]], order)
            for name in ("scores", "curves", "fits", "designs")
        }
        facts = {"pieces": len(listed), "seeds": max(p.seed for p in listed) + 1}
        if again := experiments.recalibrated(dataset, smoke):
            code = artifacts.recalibration_print(dataset, smoke)
            jobs = [
                (run_recalibration, piece, smoke, _place(dataset, piece, smoke, code))
                for piece in again
            ]
            rows = [row for rows in _finish(dataset, jobs, workers) for row in rows]
            tables["recalibrated"] = _sorted(rows, order)
    artifacts.save_tables(dataset, tables)
    artifacts.note_run(dataset, smoke=smoke, **facts)
    if not zoo:
        export(dataset, smoke)


def _sorted(rows: list[dict], by: list[str]) -> list[dict]:
    """The same order of rows whichever worker finished first."""
    frame = pd.DataFrame({name: [row.get(name) for row in rows] for name in by})
    keep = [name for name in by if frame[name].notna().all()]
    return [rows[i] for i in frame.sort_values(keep, kind="stable").index]


def export(dataset: str, smoke: bool) -> None:
    """Rebuild the widget's file from the stored tables, and the theory beside them."""
    n = experiments.pieces(dataset, smoke)[0].n
    if not n:
        n = len(finance.make_draw(experiments.pieces(dataset, True)[0]).y[0])
    if dataset in theory.DATASETS:
        artifacts.save_theory(dataset, theory.table(dataset, n))
    title = experiments.TITLES[dataset]
    path = artifacts.save_explorer(dataset, title, smoke, n)
    print(
        f"{dataset}: {path.relative_to(data.HOME)}, {path.stat().st_size / 1e3:.0f} kB"
    )


def main() -> None:
    """Read the command line and run."""
    everything = [*experiments.TITLES, "ff-zoo"]
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dataset", nargs="+", choices=everything, default=everything)
    parser.add_argument("--smoke", action="store_true", help="toy sizes, a few minutes")
    parser.add_argument(
        "--replace", action="store_true", help="let a smoke run replace full results"
    )
    parser.add_argument(
        "--workers", type=int, default=max(1, (os.cpu_count() or 2) - 2)
    )
    parser.add_argument(
        "--export", action="store_true", help="only rebuild widget files"
    )
    parser.add_argument("--list", action="store_true", help="show the state and stop")
    options = parser.parse_args()
    if options.list:
        for dataset, state in artifacts.state(everything).items():
            print(f"{dataset:14s} {state}")
        return
    if options.smoke and not (options.replace or options.export):
        record = artifacts.recorded()
        full = [d for d in options.dataset if d in record and not record[d]["smoke"]]
        if full:
            parser.error(
                f"a smoke run would replace the full results of {', '.join(full)}. Add "
                "--replace (make smoke REPLACE=1) to let it. Afterwards, "
                "`git restore artifacts` brings the committed results back"
            )
    for dataset in options.dataset:
        if options.export:
            if dataset != "ff-zoo":
                export(dataset, artifacts.recorded()[dataset]["smoke"])
        else:
            sweep(dataset, options.smoke, options.workers)


if __name__ == "__main__":
    main()
