"""The ride: how deep a gambler's money falls on the way up.

A gambler stakes the same share f on every toss of a coin at even money, and starts with one
dollar. Two chances describe the ride:

- `ever_down`: at some time in the first n tosses the money has been at x or below, so the
  gambler has been down to the share x of the start.
- `falls_from_most`: at some time in the first n tosses the money has been at the share x, or
  below it, of the most that the gambler had held until then.

Both are exact. The chances go forward toss by toss, and the games that reach the line are
taken out and added up. Page 1.5 prints them, page 4.2 proves the bounds x and x^3, and
`widgets/nkit.js` works out the first one again for the lab.
"""

from __future__ import annotations

from collections.abc import Iterable
from math import inf, log, log1p

import numpy as np

# A value this close to the line counts as on it: 0.5 staked and lost is exactly a half.
TOLERANCE = 1e-12


def ever_down(f: float, p: float, x: float, tosses: Iterable[int]) -> dict[int, float]:
    """The chance of having been down to x or less within n tosses, for each n in `tosses`."""
    wanted = set(tosses)
    up, down, line = log1p(f), log1p(-f) if f < 1 else -inf, log(x) + TOLERANCE
    alive = np.array([1.0])  # by the number of heads: the chance that the game goes on
    fell, out = 0.0, {}
    for n in range(1, max(wanted) + 1):
        after = np.zeros(n + 1)
        after[1:] += p * alive
        after[:-1] += (1 - p) * alive
        heads = np.arange(n + 1)
        tails = n - heads
        with np.errstate(invalid="ignore"):
            money = heads * up + np.where(tails > 0, tails * down, 0.0)
        reached = money <= line
        fell += float(after[reached].sum())
        after[reached] = 0.0
        alive = after
        if n in wanted:
            out[n] = fell
    return out


def falls_from_most(
    f: float, p: float, x: float, tosses: Iterable[int]
) -> dict[int, float]:
    """The chance that the money has fallen to the share x of its highest value, within n tosses.

    The state of a game is the number of heads and tails since the money was last at its
    highest. A new high starts the count again.
    """
    wanted = set(tosses)
    up, down, line = log1p(f), log1p(-f) if f < 1 else -inf, log(x) + TOLERANCE
    states = {(0, 0): 1.0}
    fell, out = 0.0, {}
    for n in range(1, max(wanted) + 1):
        after: dict[tuple[int, int], float] = {}
        for (heads, tails), chance in states.items():
            for h, t, c in (
                (heads + 1, tails, p * chance),
                (heads, tails + 1, (1 - p) * chance),
            ):
                below = h * up + (t * down if t else 0.0)
                if below <= line:
                    fell += c
                    continue
                key = (0, 0) if below >= -TOLERANCE else (h, t)
                after[key] = after.get(key, 0.0) + c
        states = {key: c for key, c in after.items() if c > 1e-18}
        if n in wanted:
            out[n] = fell
    return out


def run_of_tails(length: int, p: float, tosses: int) -> float:
    """The chance that `tosses` tosses hold at least one run of `length` tails."""
    # by the number of tails in a row so far
    state = [1.0] + [0.0] * (length - 1)
    found = 0.0
    for _ in range(tosses):
        found += state[-1] * (1 - p)
        state = [sum(state) * p] + [s * (1 - p) for s in state[:-1]]
    return found
