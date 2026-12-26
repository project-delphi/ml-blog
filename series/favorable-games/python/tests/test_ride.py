"""The ride against every path of a short game, and the two bounds on many coins."""

from itertools import product
from math import isclose, prod

import pytest
from favgames import ride


def games(p, n):
    """Every way that n tosses can land, with its chance and its money after each toss."""
    for way in product((1, 0), repeat=n):
        yield way, prod(p if h else 1 - p for h in way)


def money(way, f):
    path = [1.0]
    for h in way:
        path.append(path[-1] * (1 + f if h else 1 - f))
    return path


@pytest.mark.parametrize("p", [0.51, 0.6, 0.75])
@pytest.mark.parametrize("f", [0.1, 0.2, 0.5, 0.9, 1.0])
@pytest.mark.parametrize("x", [0.8, 0.5, 0.25])
def test_ever_down_matches_every_path(p, f, x):
    exact = ride.ever_down(f, p, x, [3, 7, 10])
    for n, chance in exact.items():
        by_hand = sum(c for w, c in games(p, n) if min(money(w, f)) <= x + 1e-12)
        assert isclose(chance, by_hand, abs_tol=1e-12)


@pytest.mark.parametrize("p", [0.51, 0.6, 0.75])
@pytest.mark.parametrize("f", [0.1, 0.2, 0.5, 1.0])
@pytest.mark.parametrize("x", [0.8, 0.5])
def test_falls_from_most_matches_every_path(p, f, x):
    def deepest(path):
        most, deep = 0.0, 1.0
        for m in path:
            most = max(most, m)
            deep = min(deep, m / most)
        return deep

    exact = ride.falls_from_most(f, p, x, [3, 7, 10])
    for n, chance in exact.items():
        by_hand = sum(c for w, c in games(p, n) if deepest(money(w, f)) <= x + 1e-12)
        assert isclose(chance, by_hand, abs_tol=1e-12)


@pytest.mark.parametrize("length", [1, 2, 4])
def test_run_of_tails_matches_every_path(length):
    n, p = 10, 0.6
    run = "T" * length
    by_hand = sum(
        c for w, c in games(p, n) if run in "".join("H" if h else "T" for h in w)
    )
    assert isclose(ride.run_of_tails(length, p, n), by_hand, abs_tol=1e-12)


@pytest.mark.parametrize("p", [0.505, 0.52, 0.6, 0.7, 0.8, 0.95])
def test_the_two_rules(p):
    """At Kelly's stake at most x, and at half of it at most x^3 (pages 1.5 and 4.2)."""
    kelly = 2 * p - 1
    for x in (0.9, 0.5, 0.25, 0.1):
        assert ride.ever_down(kelly, p, x, [3000])[3000] <= x
        assert ride.ever_down(kelly / 2, p, x, [3000])[3000] <= x**3
    # why: neither 1/S_n at Kelly's stake nor 1/S_n^3 at half of it rises on average
    assert isclose(p / (1 + kelly) + (1 - p) / (1 - kelly), 1)
    t = kelly / 2
    cube = p / (1 + t) ** 3 + (1 - p) / (1 - t) ** 3
    assert isclose(cube, (1 - 3 * t**2 - 2 * t**4) / (1 - t**2) ** 3)
    assert cube < 1


def test_page_15_in_numbers():
    down = {f: ride.ever_down(f, 0.6, 0.5, [100, 5000]) for f in (0.1, 0.2, 0.3)}
    assert [round(down[f][5000], 4) for f in (0.1, 0.2, 0.3)] == [
        0.1047,
        0.4555,
        0.7716,
    ]
    assert round(ride.falls_from_most(0.2, 0.6, 0.5, [100])[100], 4) == 0.9888
