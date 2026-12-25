"""Regression checks for the numbers the series quotes.

Every expected value here was worked out by hand from the rule in the post, not copied
from the module under test. Run them with the series venv, from the repository root:

    .venv-how-machines-speak/bin/python -m pytest series/how-machines-speak/python/tests -q
"""

from __future__ import annotations

import json
import math

import numpy as np
import pytest
from hmspeak import align, audio, codes, cost, fit, flow, listen, mix, rows, stft, units
from hmspeak.runs import corpus_stats, refs


# ------------------------------------------------------------------ Part 2: frame counts
@pytest.mark.parametrize(
    ("samples", "win", "hop", "frames"),
    [
        (24_000, 600, 240, 98),  # the toy second: 25 ms windows every 10 ms
        (24_000, 1024, 256, 90),
        (600, 600, 240, 1),  # exactly one window
        (839, 600, 240, 1),  # one sample short of a second window
        (840, 600, 240, 2),
        (599, 600, 240, 0),  # shorter than a window
    ],
)
def test_frame_count(samples: int, win: int, hop: int, frames: int) -> None:
    assert stft.frame_count(samples, win, hop) == frames


def test_toy_second_is_7840_mel_numbers() -> None:
    assert stft.frame_count(24_000, 600, 240) * 80 == 7_840


def test_empty_mel_filters_at_short_windows() -> None:
    # Bins are 22,050 / n_fft Hz apart; the lowest of 80 triangles are narrower than
    # that at 128 and 256 samples, so some hold no bin at all.
    empty = {
        n: stft.empty_filters(stft.mel_filterbank(80, n, 22_050))
        for n in (128, 256, 512, 1024, 2048)
    }
    assert empty == {128: 16, 256: 4, 512: 0, 1024: 0, 2048: 0}


# ------------------------------------------------------- Part 1: fewer bits per sample
def test_requantise_by_hand() -> None:
    # 8 bits: levels are 256 apart, and the largest that fits is 127 * 256 = 32,512.
    pcm = np.array([1000, -1000, 127, 128, 32_767, -32_768], dtype=np.int16)
    assert audio.requantise(pcm, 8).tolist() == [1024, -1024, 0, 256, 32_512, -32_768]
    assert audio.requantise(pcm, 16).tolist() == pcm.tolist()


def test_snr_by_hand() -> None:
    # signal (3, 4): RMS sqrt(12.5); error (0, -3): RMS sqrt(4.5); ratio 5 / 3
    clean, changed = np.array([3, 4]), np.array([3, 1])
    assert audio.snr_db(clean, changed) == pytest.approx(20 * math.log10(5 / 3))
    assert audio.snr_db(clean, clean) == float("inf")


# ------------------------------------------------- Part 3: how long a silence lasts
def test_silence_is_counted_in_frames_of_220_samples() -> None:
    # 10 loud frames, 226 silent ones, 10 loud ones. A frame is 220 samples at 22,050
    # samples a second, so the silence lasts 226 * 220 / 22,050 = 2.2549 s, not 2.26 s.
    loud = np.full(10 * 220, 3000, dtype=np.int16)
    pcm = np.concatenate([loud, np.zeros(226 * 220, dtype=np.int16), loud])
    lead, trail, inner = corpus_stats.silences(pcm, 22_050)
    assert (lead, trail) == (0.0, 0.0)
    assert inner == pytest.approx(49_720 / 22_050)
    assert round(inner, 2) == 2.25


# ---------------------------------------------------- Part 4: the cheapest path of pieces
@pytest.mark.parametrize(
    ("w", "path", "total"),
    [
        (0.0, "ABB", 3.0),  # joins are free: take the best-fitting piece each time
        (0.5, "AAB", 4.5),  # one cheap join is worth it, the dear one is not
        (2.0, "BBB", 5.0),  # joins are dear: stay in one recording
    ],
)
def test_path_optimum_moves_with_the_join_penalty(
    w: float, path: str, total: float
) -> None:
    found = units.viterbi(w)
    assert found["path"] == path
    assert found["total"] == pytest.approx(total)
    # The search over all eight paths must agree with the dynamic programme.
    assert units.ranked(w)[0] == (path, pytest.approx(total))


def test_path_costs_by_hand() -> None:
    assert units.cost("AAA", 1.0) == {"target": 7, "join": 0, "total": 7}
    assert units.cost("ABA", 1.0) == {"target": 6, "join": 5, "total": 11}
    assert len(units.all_paths()) == 8


# -------------------------------------------------------------- Part 5: lengths add up
def test_durations_sum_to_frames() -> None:
    a = align.alignment((2, 3, 1))
    assert a.shape == (6, 3)
    assert a.sum(axis=1).tolist() == [1.0] * 6  # every frame has one owner
    assert a.sum(axis=0).tolist() == [2.0, 3.0, 1.0]  # every sound gets its length
    assert align.expand((2, 3, 1)) == [0, 0, 1, 1, 1, 2]


def test_speed_rounds_halves_up() -> None:
    assert align.scale((2, 3, 1), 1.5) == [3, 5, 2]
    assert align.scale((3, 1, 4, 2), 1.5) == [5, 2, 6, 3]
    assert sum(align.scale((3, 1, 4, 2), 1.5)) == 16
    assert align.scale((2, 3, 1), 1.0) == [2, 3, 1]


def test_frame_length() -> None:
    assert align.frame_ms(240, 24_000) == pytest.approx(10.0)
    assert align.frame_ms(256, 22_050) == pytest.approx(11.61, abs=0.005)


# ------------------------------------------------------- Part 6: what an average costs
def test_average_beats_either_way_on_squared_error() -> None:
    # Two ways 80 Hz apart, each with a spread of 12 Hz, used half the time each.
    assert mix.expected_squared_error(200, 80, 0.5) == pytest.approx(40**2 + 12**2)
    assert mix.expected_squared_error(160, 80, 0.5) == pytest.approx(
        0.5 * 80**2 + 12**2
    )
    assert mix.mean(80, 0.5) == pytest.approx(200)


def test_one_way_makes_the_average_ordinary() -> None:
    # With the two ways on top of each other, 68% of utterances are within one spread.
    assert mix.share_within(200, 0, 0.5) == pytest.approx(0.6827, abs=1e-4)
    assert mix.share_within(200, 80, 0.5) < 0.01


# ---------------------------------------------- Part 7: codes, bit rate, logits and loss
def test_two_stage_codes_by_hand() -> None:
    out = codes.rvq((0.4, 0.7))
    assert out["codes"] == [3, 2]
    assert out["recon"] == pytest.approx([0.45, 0.65])
    assert out["errors"] == pytest.approx(
        [math.hypot(0.2, 0.3), math.hypot(0.05, 0.05)]
    )


def test_a_second_code_can_make_a_frame_worse() -> None:
    out = codes.rvq((0.60, 0.45))
    assert out["errors"][0] == pytest.approx(0.05)
    assert out["errors"][1] > out["errors"][0]


@pytest.mark.parametrize(
    ("fps", "books", "entries", "bits"),
    [
        (12.5, 16, 2048, 2_200),
        (75, 8, 1024, 6_000),
        (50, 4, 1024, 2_000),
        (12.5, 1, 2048, 137.5),
    ],
)
def test_codec_bit_rate(fps: float, books: int, entries: int, bits: float) -> None:
    assert codes.bitrate(fps, books, entries) == pytest.approx(bits)


def test_logits_to_probabilities() -> None:
    e = [math.e**2, math.e**1, math.e**0.1]
    assert codes.softmax((2.0, 1.0, 0.1)) == pytest.approx([x / sum(e) for x in e])
    assert codes.softmax((2.0, 1.0, 0.1)) == pytest.approx(
        [0.659, 0.242, 0.099], abs=5e-4
    )
    assert codes.softmax((1.0, 1.0, 0.0)) == pytest.approx(
        [0.4223, 0.4223, 0.1554], abs=5e-5
    )


def test_cross_entropy() -> None:
    p = codes.softmax((2.0, 1.0, 0.1))
    assert codes.cross_entropy(p, 0) == pytest.approx(0.417, abs=5e-4)
    assert codes.cross_entropy(p, 2) == pytest.approx(2.317, abs=5e-4)
    assert codes.cross_entropy([1 / 3] * 3, 1) == pytest.approx(math.log(3))
    assert codes.cross_entropy([0.25, 0.75], 0) == pytest.approx(1.386, abs=5e-4)


def test_temperature_changes_draws_not_order() -> None:
    scores = (2.0, 1.0, 0.1)
    # tau = 0.5 doubles every score: e^4, e^2, e^0.2 over their sum, 63.209
    cold = codes.softmax(scores, tau=0.5)
    assert cold == pytest.approx([0.8638, 0.1169, 0.0193], abs=5e-5)
    # tau = 2 halves every score: e^1, e^0.5, e^0.05 over their sum, 5.4183
    warm = codes.softmax(scores, tau=2.0)
    assert warm == pytest.approx([0.5017, 0.3043, 0.1940], abs=5e-5)
    plain = codes.softmax(scores)
    for p in (cold, warm):
        assert np.argsort(p).tolist() == np.argsort(plain).tolist() == [2, 1, 0]


# -------------------------------------------------------------- Part 8: flow endpoints
def test_one_step_lands_on_the_average_answer() -> None:
    z = np.array([-0.5, 0.3])
    assert flow.velocity(z, 0.0, "A") == pytest.approx([2.0, -0.3])
    assert flow.euler(z, 1, "A")[-1] == pytest.approx([1.5, 0.0])
    # Any noise point, either text: one step ends at the mean of the two answers.
    for start in ([1.0, -1.0], [0.0, 0.0], [2.5, 1.7]):
        assert flow.euler(np.array(start), 1, "B")[-1] == pytest.approx([-0.95, -0.4])


def test_velocity_halfway_by_hand() -> None:
    # Text A, the point (0, 0) at t = 0.5. The two answers are (1.5, 1) and (1.5, -1),
    # equally far from the point, so each weighs a half and the up-and-down parts cancel.
    # s2 = 0.5^2 + (0.5 * 0.15)^2 = 0.255625
    # k  = (0.5 * 0.15^2 - 0.5) / s2 = -0.48875 / 0.255625 = -1.91198
    # across: 1.5 + k * (0 - 0.5 * 1.5) = 1.5 + 1.43399 = 2.93399
    assert flow.velocity(np.array([0.0, 0.0]), 0.5, "A") == pytest.approx(
        [2.93399, 0.0], abs=1e-5
    )


def test_velocity_at_the_end_is_the_point_itself() -> None:
    # At t = 1 the point is the answer, a = m, and the noise is unknown with mean 0, so
    # the average of a - z is m, whatever the text.
    for cond in ("A", "B"):
        for m in ([1.4, 0.9], [-0.4, -1.4], [0.3, 0.2]):
            assert flow.velocity(np.array(m), 1.0, cond) == pytest.approx(m)


def test_many_steps_arrive_at_an_answer() -> None:
    # Text A's answers mirror each other in the horizontal axis, so a point that starts
    # above it must end near the upper answer.
    end = flow.euler(np.array([-0.5, 0.3]), 64, "A")[-1]
    assert math.hypot(end[0] - 1.5, end[1] - 1.0) < 3 * flow.SPREAD
    rng = np.random.default_rng(11)
    ends = np.array([flow.euler(z, 64, "A")[-1] for z in rng.standard_normal((400, 2))])
    near = np.minimum(
        np.hypot(ends[:, 0] - 1.5, ends[:, 1] - 1.0),
        np.hypot(ends[:, 0] - 1.5, ends[:, 1] + 1.0),
    )
    assert (near < 3 * flow.SPREAD).mean() > 0.95
    assert 0.4 < (ends[:, 1] > 0).mean() < 0.6  # each answer gets about half the points


def test_path_starts_at_the_noise() -> None:
    z = np.array([0.7, -1.1])
    path = flow.euler(z, 8, "B")
    assert path.shape == (9, 2)
    assert path[0] == pytest.approx(z)


# ------------------------------------------------------ Part 9: votes, ties and luck
def _vote(choice: str, flipped: bool, kind: str = "systems") -> dict:
    return {
        "kind": kind,
        "first": "p",
        "second": "k",
        "choice": choice,
        "flipped": flipped,
    }


def test_tally_follows_the_coin_and_keeps_ties_apart() -> None:
    votes = [
        _vote("A", False),  # A was the first clip: a win for p
        _vote("A", True),  # the coin swapped them: a win for k
        _vote("B", True),  # swapped: B is the first clip, a win for p
        _vote("none", False),
        _vote("none", True),
        _vote("skip", False),
        _vote("A", False, kind="control"),  # another kind: not counted here
    ]
    t = listen.tally(votes, "systems")
    assert t["wins"] == {"p": 2, "k": 1}
    assert (t["ties"], t["skips"], t["decided"], t["judged"]) == (2, 1, 3, 5)


def test_tally_of_nothing() -> None:
    t = listen.tally([], "systems")
    assert (t["wins"], t["ties"], t["decided"], t["judged"]) == ({}, 0, 0, 0)


def test_shares_on_each_denominator() -> None:
    s = listen.shares(62, 38, 20)
    assert s["decided"] == pytest.approx(0.62)
    assert s["all"] == pytest.approx(62 / 120)
    assert s["half"] == pytest.approx(72 / 120)
    assert listen.shares(30, 18, 12)["decided"] == pytest.approx(0.625)
    assert listen.shares(30, 18, 12)["all"] == pytest.approx(0.5)


def test_sign_test() -> None:
    assert listen.sign_test(4, 0) == pytest.approx(0.125)
    assert listen.sign_test(0, 4) == pytest.approx(0.125)
    assert listen.sign_test(62, 38) == pytest.approx(0.021, abs=5e-4)
    assert listen.sign_test(5, 5) == 1.0
    assert listen.sign_test(0, 0) == 1.0


def test_interval_widens_when_listeners_repeat() -> None:
    lo, hi = listen.wilson(0.62, 100)
    assert (round(100 * lo), round(100 * hi)) == (52, 71)
    worth = listen.grouped(100, 20, 0.3)
    assert worth["perListener"] == pytest.approx(5)
    assert worth["effective"] == pytest.approx(100 / 2.2)
    lo, hi = listen.wilson(0.62, worth["effective"])
    assert (round(100 * lo), round(100 * hi)) == (47, 75)
    assert listen.grouped(48, 8, 0.2)["effective"] == pytest.approx(24)
    assert listen.grouped(100, 20, 0.0)["effective"] == pytest.approx(100)


def test_rating_gap_of_100_points() -> None:
    assert listen.elo_expected(1100, 1000) == pytest.approx(0.64, abs=5e-4)
    assert listen.elo_expected(1000, 1000) == pytest.approx(0.5)


def test_word_error_rate_by_hand() -> None:
    ref, hyp = (
        rows.words("do not let them master you"),
        rows.words("do not let the master"),
    )
    assert rows.edit_counts(ref, hyp) == (1, 1, 0)  # one swap, one word dropped
    assert rows.wer(
        "do not let them master you", "do not let the master"
    ) == pytest.approx(2 / 6)
    assert rows.wer("master these", "master these") == 0.0


def test_coverage_when_a_listener_always_votes_one_way() -> None:
    # rho = 1: twenty listeners with five votes each are twenty votes, not a hundred.
    out = listen.coverage(20, 5, 1.0, seed=1, runs=4_000)
    assert out["plain"] < 0.75  # the plain interval is far too narrow
    assert out["grouped"] > 0.90


# ----------------------------------------------------- Part 10: the capacity boundary
def _inputs(hours: float, **more: object) -> cost.Inputs:
    """A month of ``hours`` audio hours, at one audio hour per 50,000 characters."""
    kw: dict = {
        "amount": hours * 50_000,
        "own_rate": 20.0,
        "P": 16.0,
        "g": 1.0,
        "rtf": 0.25,
        "streams": 1,
        "T": 730.0,
        "busy": 50.0,
        "starts": 30.0,
        "start_minutes": 6.0,
    }
    kw.update(more)
    return cost.Inputs(**kw)


CAPACITY = 4 * 730 * 0.5  # 4 audio hours an hour, 730 hours a month, half of them busy


def test_cost_at_zero() -> None:
    p = cost.plan(_inputs(0))
    assert p["H"] == 0
    assert p["api"] == 0
    assert p["batch"] == {"work": 0, "startup": 0.0, "total": 0}
    assert p["always"] == {"instances": 0, "total": 0}
    warm = cost.plan(_inputs(0, warm=True))
    assert warm["always"] == {"instances": 1, "total": 730.0}


@pytest.mark.parametrize(
    ("hours", "instances"),
    [
        (CAPACITY - 0.5, 1),  # just below the boundary
        (CAPACITY, 1),  # on it
        (CAPACITY + 0.5, 2),  # just above
        (2 * CAPACITY + 0.5, 3),
    ],
)
def test_cost_around_a_capacity_boundary(hours: float, instances: int) -> None:
    p = cost.plan(_inputs(hours))
    assert p["capacity"] == pytest.approx(CAPACITY)
    assert p["H"] == pytest.approx(hours)
    assert p["always"]["instances"] == instances
    assert p["always"]["total"] == pytest.approx(730.0 * instances)
    # The service charges by the character: 16 a million, 20 audio hours a million.
    assert p["api"] == pytest.approx(hours * 16 / 20)
    # A batch pays for the machine hours the work takes, plus thirty six-minute starts.
    assert p["batch"]["work"] == pytest.approx(hours / 4)
    assert p["batch"]["startup"] == pytest.approx(30 * 6 / 60)


def test_crossing_and_staircase() -> None:
    p = cost.plan(_inputs(100))
    # One always-on machine costs 730 a month; the service costs 0.8 an audio hour.
    assert p["crossing"]["H"] == pytest.approx(730 / 0.8)
    assert p["crossing"]["fits"] is True
    first, second = cost.steps(_inputs(100), count=2)
    assert (first["from"], first["to"], first["bill"]) == (
        0,
        pytest.approx(CAPACITY),
        730.0,
    )
    assert first["cheaperFrom"] == pytest.approx(912.5)
    assert second["cheaperFrom"] == pytest.approx(1825.0)


def test_hours_in_a_million_characters() -> None:
    assert cost.hours_per_million(6, 150) == pytest.approx(1e6 / 54_000)
    assert cost.instances_for(0, 100, warm=False) == 0
    assert cost.instances_for(100, 100, warm=False) == 1
    assert cost.instances_for(100.001, 100, warm=False) == 2


# ------------------------------------------------------- Part 11: one verdict by hand
def _option(name: str, wait: float | None) -> dict:
    yes = fit._fact(True, "measured", "")
    facts = {k: yes for k in ("offline", "keep", "nogpu", "person", "fix", "sell")}
    facts["space"] = fit._fact(100, "measured", "")
    facts["language"] = {"en": yes, "es": fit._fact(None, "unverified", "")}
    facts["wait"] = fit._fact(
        wait, "measured" if wait is not None else "unverified", ""
    )
    return {"id": name, "facts": facts}


def test_verdicts_fail_beats_unknown_beats_match() -> None:
    table = [_option("slow", 500), _option("untimed", None), _option("quick", 100)]
    needs = dict.fromkeys(("offline", "keep", "nogpu", "person", "fix", "sell"), False)
    needs.update(wait=150, space=None, language="en")
    out = fit.explore(needs, table=table)
    assert [(r["id"], r["verdict"]) for r in out["rows"]] == [
        ("quick", "match"),
        ("untimed", "unverified"),
        ("slow", "excluded"),
    ]
    # "At most": a wait equal to the limit passes, and one millisecond less excludes.
    assert fit.explore({**needs, "wait": 100}, table=table)["counts"]["match"] == 1
    assert fit.explore({**needs, "wait": 99}, table=table)["counts"]["match"] == 0
    # With no limit the untimed option has nothing left to answer for.
    assert fit.explore({**needs, "wait": None}, table=table)["counts"]["match"] == 3
    # One failure excludes even where another answer is unknown.
    spanish = fit.explore({**needs, "wait": 99, "language": "es"}, table=table)
    assert spanish["counts"] == {"match": 0, "unverified": 1, "excluded": 2}


# -------------------------------------------- the references the browser checks compare
def _same(a: object, b: object) -> bool:
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(_same(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(_same(x, y) for x, y in zip(a, b, strict=True))
    if isinstance(a, float) or isinstance(b, float):
        if a is None or b is None:
            return a is b
        return a == pytest.approx(b, rel=1e-9, abs=1e-12)
    return a == b


def test_committed_references_match_the_python(tmp_path, monkeypatch) -> None:
    """The JSON that the node checks read must be what the package computes today."""
    committed = refs.REF
    monkeypatch.setattr(refs, "REF", tmp_path)
    refs.main()
    names = sorted(p.name for p in committed.glob("*.json"))
    assert names == sorted(p.name for p in tmp_path.glob("*.json"))
    assert len(names) == 12
    for name in names:
        old = json.loads((committed / name).read_text())
        new = json.loads((tmp_path / name).read_text())
        assert _same(old, new), name
