"""Which pieces make up each data set's sweep, in the full run and in the smoke run."""

from __future__ import annotations

import hashlib
from dataclasses import replace

from . import models
from .finance import BASE as MONTHLY_BASE
from .sweeps import CLASSIFIERS, Piece

ROWS = (1, 2, 5, 10, 20, 50, 100, 150, 200, 300, 400, 500, 650, 800, 900, 1000, 1200)
WIDE = (*ROWS, 1500, 2000, 3000, 4000)
PIXELS = (1, 2, 5, 10, 20, 30, 50, 75, 100, 150, 200, 300, 400, 500, 650, 784)
COMPONENTS = (1, 2, 5, 10, 20, 30, 50, 75, 100, 150, 200, 300, 400)
PIXELS_AND_NOISE = (100, 120, 150, 200, 300, 400, 500, 650, 800, 1000, 1500, 2000)
PIXELS_MIXED = (2, 10, 20, 50, 100, 200, 300, 400, 500, 650, 800, 1000, 1500)
TABLE = (1, 2, 5, 10, 20, 50, 100, 150, 200, 300, 400, 500, 650)
TABLE_AND_NOISE = (20, 30, 50, 100, 150, 200, 300, 400, 500, 650, 800, 1000, 1500, 2000)
TABLE_MIXED = (2, 4, 10, 20, 50, 100, 200, 300, 400, 500, 650, 800, 1000, 1300)
MONTHLY = {
    "signal": (1, 2, 3, 6, 11, 16, 30, 63, 110),
    "noise": (6, 10, 20, 50, 100, 150, 200, 300, 400, 600),
    "interleaved": (2, 4, 6, 12, 20, 50, 100, 200),
}

# The smoke run fits small machines, at the sizes that the pages quote.
SMALL = models.Size(trees=20, rounds=20, epochs=10, hidden=16, draws=300)
QUOTED = (
    *(2, 4, 6, 10, 20, 30, 50, 100, 200, 300),
    *(500, 784, 800, 1000, 1300, 2000, 4000),
)
PICTURE_FAMILIES = ("mle", "ridge", "forest", "boost", "mlp")
RECALIBRATED = ("synth-logit", "mnist", "fashion", "adult")
WALKS = ("expanding", "rolling", "purged", "shuffled")

TITLES = {
    "synth-logit": "Synthetic, yes or no",
    "synth-linear": "Synthetic, a number",
    "synth-rbf": "Synthetic, curved",
    "mnist": "MNIST digits",
    "fashion": "Fashion-MNIST",
    "adult": "Adult income",
    "housing": "House prices",
    "ff-direction": "Market up or down",
    "ff-forecast": "Market, next month",
    "ff-annual": "Market, next year",
    "ff-explain": "Industry, same month",
}
# The strategy zoo of the finance part: by smoke, the seeds, the sizes, and models per size.
ZOO = {
    False: {"seeds": 10, "sizes": (2, 5, 10, 20, 50, 100, 200), "models": 100},
    True: {"seeds": 1, "sizes": (2, 20), "models": 10},
}


def _even(ps: tuple[int, ...]) -> tuple[int, ...]:
    """Sizes for the interleaved path: real and noise columns in equal numbers."""
    return tuple(p + p % 2 for p in ps if p > 1)


def _synthetic(dataset: str) -> list[Piece]:
    if dataset == "synth-rbf":
        noise = tuple(p for p in WIDE if p >= 5)
        return [
            *(Piece(dataset, s, (1, 2, 3, 4, 5)) for s in range(10)),
            *(Piece(dataset, s, noise, path="noise") for s in range(10)),
            *(
                Piece(dataset, s, (2, 4, 6, 8, 10), path="interleaved")
                for s in range(10)
            ),
        ]
    noise = tuple(p for p in WIDE if p >= 10)
    return [
        *(Piece(dataset, s, WIDE) for s in range(10)),
        *(Piece(dataset, s, noise, path="noise") for s in range(10)),
        *(Piece(dataset, s, _even(WIDE), path="interleaved") for s in range(10)),
        *(
            Piece(dataset, s, noise, path="noise", kind=kind)
            for kind in ("uniform", "permuted", "knockoff")
            for s in range(5)
        ),
    ]


def _vision(dataset: str) -> list[Piece]:
    common = {"families": PICTURE_FAMILIES}
    out = []
    for s in range(5):
        out += [
            Piece(dataset, s, PIXELS, order="variance", **common),
            Piece(dataset, s, PIXELS, order="random", **common),
            Piece(dataset, s, COMPONENTS, order="pca", **common),
            Piece(
                dataset,
                s,
                PIXELS_MIXED,
                path="interleaved",
                order="variance",
                **common,
            ),
            Piece(dataset, s, PIXELS, order="variance", labels="shuffled", **common),
        ]
        for labels, kind in (
            ("real", "gaussian"),
            ("real", "uniform"),
            ("twin", "gaussian"),
        ):
            out.append(
                Piece(
                    dataset,
                    s,
                    PIXELS_AND_NOISE,
                    path="noise",
                    order="variance",
                    kind=kind,
                    labels=labels,
                    **common,
                )
            )
    return out


def _tabular(dataset: str) -> list[Piece]:
    out = []
    for s in range(10):
        out += [
            Piece(dataset, s, TABLE),
            Piece(dataset, s, TABLE_AND_NOISE, path="noise"),
            Piece(dataset, s, TABLE_MIXED, path="interleaved"),
            Piece(dataset, s, TABLE_AND_NOISE, path="noise", labels="twin"),
        ]
    for s in range(5):
        out += [
            Piece(dataset, s, TABLE_AND_NOISE, path="noise", kind="permuted"),
            Piece(dataset, s, TABLE, labels="shuffled"),
        ]
    return out


def _monthly(dataset: str) -> list[Piece]:
    common = {"schemes": WALKS, "order": "published", "n": 0}

    def grown(path: str, seeds: int, **more: str) -> list[Piece]:
        ps = MONTHLY[path]
        if dataset == "ff-explain" and path == "signal":
            ps = (1, 3, 5, 6, 10, 20, 35, 52)
        if dataset == "ff-annual":
            ps = tuple(p for p in ps if p <= 200)
        return [
            Piece(dataset, s, ps, path=path, **common, **more) for s in range(seeds)
        ]

    if dataset == "ff-annual":
        return [*grown("signal", 3), *grown("noise", 5, kind="walk")]
    out = [*grown("signal", 5), *grown("noise", 5), *grown("interleaved", 5)]
    if dataset == "ff-explain":
        return [*out, *grown("noise", 5, kind="orthogonal")]
    return [*out, *grown("noise", 5, labels="twin")]


def _shrink(piece: Piece) -> Piece | None:
    """The same piece at toy size, or nothing when the first seed already covers it."""
    if piece.seed:
        return None
    ps = tuple(p for p in piece.ps if p in QUOTED)
    n = 0 if piece.dataset in MONTHLY_BASE else 200
    changes = {"ps": ps, "size": SMALL, "n": n}
    kept = {name: getattr(piece, name) for name in piece.__dataclass_fields__}
    return Piece(**{**kept, **changes})


def pieces(dataset: str, smoke: bool = False) -> list[Piece]:
    """All the pieces of one data set."""
    if dataset.startswith("synth"):
        out = _synthetic(dataset)
    elif dataset in ("mnist", "fashion"):
        out = _vision(dataset)
    elif dataset in ("adult", "housing"):
        out = _tabular(dataset)
    elif dataset in MONTHLY_BASE:
        out = _monthly(dataset)
    else:
        raise ValueError(
            f"unknown data set: {dataset}; choose from {', '.join(TITLES)}"
        )
    return [small for small in map(_shrink, out) if small] if smoke else out


def recalibrated(dataset: str, smoke: bool = False) -> list[Piece]:
    """The models that the pages recalibrate on the dev set and score on the test rows."""
    out = []
    for piece in pieces(dataset, smoke) if dataset in RECALIBRATED else []:
        if (piece.labels, piece.kind) != ("real", "gaussian"):
            continue
        if dataset in ("mnist", "fashion"):
            if (piece.path, piece.order) == ("signal", "variance"):
                out.append(replace(piece, ps=(784,), families=PICTURE_FAMILIES[1:]))
        else:
            forest = dataset == "adult" and piece.path == "noise"
            chosen = ("forest", "mlp") if forest else ("mlp",)
            out.append(replace(piece, families=chosen))
    return out


def plan(dataset: str, smoke: bool = False) -> str:
    """A hash of everything that a run of one data set is meant to compute."""
    work = ZOO[smoke] if dataset == "ff-zoo" else pieces(dataset, smoke)
    return hashlib.sha256(repr(work).encode()).hexdigest()[:16]


def cost(piece: Piece) -> float:
    """A rough guess at the work in a piece, so that the longest ones start first."""
    fits = 60 if piece.dataset in MONTHLY_BASE else 8
    classes = 6 if piece.dataset in ("mnist", "fashion") else 1
    return fits * classes * sum(200 + p for p in piece.ps)


assert set(PICTURE_FAMILIES) < set(CLASSIFIERS)
