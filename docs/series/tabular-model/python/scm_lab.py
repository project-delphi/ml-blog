"""A miniature structural causal model and a one-weight reader. Python 3.9+, no packages.

Run python3 scm_lab.py. All rows are invented bits or unitless coordinates.
This teaching example is independent of the market experiment and of released models.
"""

from __future__ import annotations

from itertools import product
from math import exp, isclose, log, log1p
from random import Random
from typing import NamedTuple

Pair = tuple[int, int]
Context = tuple[Pair, ...]


class Row(NamedTuple):
    """Private trace of a generated row, including the unobserved variables."""

    h: int
    e: int
    x: int
    y: int


class Inputs(NamedTuple):
    """Everything the reader can see."""

    context: Context
    x_star: int


def generate(h: int, e: int, b: int, set_x: int | None = None) -> Row:
    """Apply two structural equations. A forced X replaces only its equation."""
    x = h ^ e if set_x is None else set_x
    return Row(h, e, x, h ^ b)


def split(rows: tuple[Row, ...]) -> tuple[Inputs, int]:
    """Hold back the last label and discard hidden state from the reader input."""
    context = tuple((r.x, r.y) for r in rows[:-1])
    return Inputs(context, rows[-1].x), rows[-1].y


def sample(rng: Random, n: int = 2, redraw: bool = False) -> tuple[Inputs, int]:
    """Generate n context rows and one query. Redraw deliberately breaks sharing."""
    b = rng.randrange(2)
    rows = []
    for _ in range(n + 1):
        h = rng.randrange(2)
        e = int(rng.random() < 0.25)
        rows.append(generate(h, e, rng.randrange(2) if redraw else b))
    return split(tuple(rows))


def sigmoid(z: float) -> float:
    """Convert a logit into a probability stably."""
    if z >= 0:
        return 1 / (1 + exp(-z))
    return exp(z) / (1 + exp(z))


def evidence(context: Context) -> int:
    """Count agreements minus disagreements between X and Y."""
    return sum(1 if x == y else -1 for x, y in context)


def bayes(data: Inputs, prior: float = 0.5) -> tuple[float, float]:
    """Return posterior P(B=0|context) and predictive P(Y*=1|context,X*)."""
    if not 0 < prior < 1:
        raise ValueError("Use a prior strictly between zero and one.")
    post = sigmoid(log(prior / (1 - prior)) + evidence(data.context) * log(3))
    p_match = post * 0.75 + (1 - post) * 0.25
    return post, p_match if data.x_star == 1 else 1 - p_match


def statistic(data: Inputs) -> int:
    """Orient agreement evidence towards predicting class one."""
    return (2 * data.x_star - 1) * evidence(data.context)


def predict(data: Inputs, w: float) -> float:
    """One learned weight acts on a hand-designed context statistic."""
    return sigmoid(w * statistic(data))


def loss(q: float, y: int) -> float:
    """Score a binary prediction with natural logarithms."""
    return -log(q) if y else -log1p(-q)


def update(data: Inputs, y: int, w: float, rate: float) -> float:
    """Use the held-out answer only after the prediction has been computed."""
    gradient = (predict(data, w) - y) * statistic(data)
    return w - rate * gradient


def train(seed: int, redraw: bool = False, steps: int = 15000) -> float:
    """Train over fresh synthetic tables, each with two labelled examples."""
    rng = Random(seed)
    w = 0.0
    for i in range(steps):
        data, y = sample(rng, redraw=redraw)
        w = update(data, y, w, rate=0.15 / (1 + i / 160))
    return w


def evaluate(w: float, redraw: bool, seed: int = 91, count: int = 10000) -> list[float]:
    """Compare learned, exact and fixed predictions on fresh tables."""
    rng = Random(seed)
    scores = [0.0, 0.0, 0.0]
    for _ in range(count):
        data, y = sample(rng, redraw=redraw)
        oracle = 0.5 if redraw else bayes(data)[1]
        for j, q in enumerate((predict(data, w), oracle, 0.5)):
            scores[j] += loss(q, y)
    return [score / count for score in scores]


def causal_check() -> tuple[float, float]:
    """Enumerate all noise outcomes under B=0 for observation and intervention."""
    joint = mass = forced = 0.0
    for h, e in product((0, 1), repeat=2):
        prob = 0.5 * (0.25 if e else 0.75)
        row = generate(h, e, 0)
        joint += prob * row.x * row.y
        mass += prob * row.x
        forced += prob * generate(h, e, 0, set_x=1).y
    return joint / mass, forced


def vector_row(u: int, v: int, draw: float, direct: bool = True) -> dict[str, object]:
    """An invented example of several readouts from vector-valued nodes."""
    h0 = (u, v)
    h1 = (2 * u + v, u - v)
    h2 = h1[0] - 3 * v + u if direct else h1[0]
    prob_b = 0.5 + 0.2 * h1[1]
    return dict(
        h0=h0,
        h1=h1,
        h2=h2,
        x1=h1[0] / 2,
        prob_b=prob_b,
        x2="blue" if draw < prob_b else "amber",
        y=int(h2 > 0),
    )


def enumerate_predictions() -> dict[Inputs, float]:
    """Sum the masses of all 128 hidden worlds, ignoring the hidden recipe at prediction."""
    total: dict[Inputs, float] = {}
    positive: dict[Inputs, float] = {}
    for b in (0, 1):
        for bits in product((0, 1), repeat=6):
            mass = 0.5
            rows = []
            for h, e in zip(bits[::2], bits[1::2]):
                mass *= 0.5 * (0.25 if e else 0.75)
                rows.append(generate(h, e, b))
            visible, y = split(tuple(rows))
            total[visible] = total.get(visible, 0.0) + mass
            positive[visible] = positive.get(visible, 0.0) + mass * y
    assert isclose(sum(total.values()), 1.0)
    return {key: positive[key] / value for key, value in total.items()}


def main() -> None:
    """Verify hand calculations, run the control experiment and print the trace."""
    # Fixed illustration where B=0. The two labelled examples both agree.
    rows = tuple(generate(h, e, 0) for h, e in [(0, 0), (1, 0), (1, 0)])
    data, target = split(rows)
    opposite = Inputs(((0, 1), (1, 0)), 1)
    print("Private rows:", rows)
    print("Reader input:", data)
    print("Posterior and forecast:", bayes(data))
    assert isclose(bayes(data)[0], 0.9) and isclose(bayes(data)[1], 0.7)
    assert isclose(bayes(opposite)[1], 0.3)
    assert isclose(bayes(Inputs(data.context, 0))[1], 0.3)
    assert isclose(bayes(Inputs(((0, 0), (1, 0)), 1))[1], 0.5)
    assert bayes(Inputs((), 1))[1] == 0.5
    # Same visible query, opposite outcome. A blind reader must return the same q.
    other, other_y = split(rows[:-1] + (generate(0, 1, 0),))
    assert other == data and other_y != target
    w = update(data, target, w=0.0, rate=0.1)
    assert isclose(w, 0.1)
    assert isclose(predict(data, w), 0.549833997312478)
    assert isclose(predict(opposite, w), 0.4501660026875221)
    assert predict(other, w) == predict(data, w)
    assert loss(predict(other, w), other_y) != loss(predict(data, w), target)
    eps = 1e-6
    derivative = (
        loss(predict(data, eps), target) - loss(predict(data, -eps), target)
    ) / (2 * eps)
    assert isclose(derivative, -1.0, abs_tol=1e-8)
    print(
        "After one step, frozen w, two forecasts:",
        w,
        predict(data, w),
        predict(opposite, w),
    )
    assert causal_check() == (0.75, 0.5)
    print("Observe X=1 vs set X=1 at B=0:", causal_check())
    a, b = vector_row(1, 0, 0.6), vector_row(1, 0, 0.8)
    assert (a["x1"], a["x2"], a["y"], b["x2"]) == (1, "blue", 1, "amber")
    assert vector_row(1, 0, 0.7)["x2"] == "amber"
    assert vector_row(0, 1, 0.2)["h2"] == -2
    assert vector_row(0, 1, 0.2, direct=False)["h2"] == 1
    print("Unitless vector example:", a)
    for redraw in [False, True]:
        weight = train(17, redraw)
        scores = evaluate(weight, redraw)
        print(
            "Resample rule per row:",
            redraw,
            "w:",
            round(weight, 5),
            "q for two agreements:",
            round(predict(data, weight), 5),
        )
        print(
            "Fresh-task log losses (learned, exact, constant):",
            [round(s, 5) for s in scores],
        )
    # For two context rows only, the exact rule has a one-weight representation.
    exact_w = log(0.7 / 0.3) / 2
    worlds = enumerate_predictions()
    assert len(worlds) == 32
    for bits in product((0, 1), repeat=5):
        case = Inputs(((bits[0], bits[1]), (bits[2], bits[3])), bits[4])
        assert isclose(predict(case, exact_w), bayes(case)[1])
        assert isclose(worlds[case], bayes(case)[1])
    print("128 hidden worlds checked across all 32 possible visible inputs.")
    final = Inputs(((0, 0), (0, 1), (1, 1)), 0)
    assert isclose(bayes(final)[1], 0.375)
    longer = Inputs(((1, 1),) * 6, 1)
    print(
        "Six agreements (two-row formula vs Bayes):",
        predict(longer, exact_w),
        bayes(longer)[1],
    )


if __name__ == "__main__":
    main()
