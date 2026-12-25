"""Write the reference numbers that the labs' JavaScript is checked against.

    .venv-how-machines-speak/bin/python -m hmspeak.runs.refs

Each ``checks/ref/*.json`` holds values computed here with NumPy. The node checks
(``widgets/check_*.mjs``) compute the same values with the labs' own code and compare.
"""

from __future__ import annotations

import json

import numpy as np

from hmspeak import audio as A
from hmspeak import paths
from hmspeak import stft as S
from hmspeak.clip import LANDMARKS, WORDS

REF = paths.SERIES / "checks" / "ref"


def _write(name: str, data: dict) -> None:
    REF.mkdir(parents=True, exist_ok=True)
    (REF / name).write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    print(f"wrote checks/ref/{name}")


def pcm_reference() -> dict:
    """Part 1: the clip's size, and what requantising does to three stretches of it."""
    wav = A.read_wav(paths.CLIP)
    fs = wav.fs
    spans = {"clip": (0, wav.samples)}
    spans.update({k: LANDMARKS[k].samples(fs) for k in ("vowel", "hiss", "pause")})
    spans["master1"] = WORDS[0].samples(fs)
    out = {
        "fs": fs,
        "samples": wav.samples,
        "file_bytes": wav.file_bytes,
        "payload_bytes": wav.payload_bytes,
        "first16": wav.pcm[:16].tolist(),
        "spans": {k: list(v) for k, v in spans.items()},
        "bits": {},
    }
    for bits in (2, 4, 6, 8, 10, 12, 16):
        q = A.requantise(wav.pcm, bits)
        row = {"first16": q[:16].tolist(), "max": int(q.max()), "min": int(q.min())}
        for name, (a, b) in spans.items():
            snr = A.snr_db(wav.pcm[a:b], q[a:b])
            row[name] = {
                "signal_rms": A.rms(wav.pcm[a:b]),
                "error_rms": A.rms(q[a:b].astype(np.float64) - wav.pcm[a:b]),
                "snr_db": None if np.isinf(snr) else snr,
            }
        out["bits"][str(bits)] = row
    return out


def stft_reference() -> dict:
    """Part 2: frame counts, one frame's spectrum, and the mel pooling of the toy case."""
    wav = A.read_wav(paths.CLIP)
    y = A.pcm_to_float(wav.pcm)
    fs = wav.fs
    a, _ = LANDMARKS["vowel"].samples(fs)
    win, n_fft = 1024, 1024
    frame = y[a : a + win] * S.hann(win)
    power = np.abs(np.fft.rfft(frame, n_fft)) ** 2
    bank = S.mel_filterbank(80, n_fft, fs)
    toy = np.sin(2 * np.pi * 440 * np.arange(24000) / 24000)
    toy_power = S.power_spectrogram(toy, 600, 240, 600)
    toy_bank = S.mel_filterbank(80, 600, 24000)
    toy_mel = S.mel_spectrogram(toy_power, toy_bank)
    return {
        "frame_counts": [
            {"samples": t, "win": w, "hop": h, "frames": S.frame_count(t, w, h)}
            for t, w, h in [
                (24000, 600, 240),
                (24000, 1024, 256),
                (wav.samples, 1024, 256),
                (wav.samples, 256, 64),
                (599, 600, 240),
                (600, 600, 240),
            ]
        ],
        "four_samples": {
            "x": [1.0, 0.0, -1.0, 0.0],
            "abs": [
                abs(S.dft_bin(np.array([1.0, 0.0, -1.0, 0.0]), k)) for k in range(4)
            ],
        },
        "vowel_frame": {
            "start": a,
            "win": win,
            "n_fft": n_fft,
            "power_first12": power[:12].tolist(),
            "power_sum": float(power.sum()),
            "peak_bin": int(power.argmax()),
            "mel_first8": (power @ bank.T)[:8].tolist(),
            "mel_sum": float((power @ bank.T).sum()),
        },
        "toy": {
            "power_shape": list(toy_power.shape),
            "bank_shape": list(toy_bank.shape),
            "mel_shape": list(toy_mel.shape),
            "power_row0_peak_bin": int(toy_power[0].argmax()),
            "power_row0_peak": float(toy_power[0].max()),
            "mel_row0_argmax": int(toy_mel[0].argmax()),
            "mel_row0_max": float(toy_mel[0].max()),
            "bank_row_sums_first5": toy_bank.sum(axis=1)[:5].tolist(),
            "mel_centres_hz_first5": S.mel_to_hz(
                np.linspace(S.hz_to_mel(0.0), S.hz_to_mel(12000.0), 82)
            )[1:6].tolist(),
        },
    }


def spec_lab_reference() -> dict:
    """Part 2's lab: frame counts at every setting, and three frames at the default."""
    wav = A.read_wav(paths.CLIP)
    y = A.pcm_to_float(wav.pcm)
    fs, total = wav.fs, wav.samples
    counts = [
        {"win": w, "div": d, "frames": S.frame_count(total, w, w // d)}
        for w in (128, 256, 512, 1024, 2048)
        for d in (8, 4, 2, 1)
    ]
    win, hop = 512, 128
    power = S.power_spectrogram(y, win, hop)
    bank = S.mel_filterbank(80, win, fs)
    mel = S.mel_spectrogram(power, bank)
    places = {}
    for name in ("vowel", "hiss", "pause"):
        a, b = LANDMARKS[name].samples(fs)
        frame = S.frame_near((a + b) // 2, win, hop, len(power))
        places[name] = {
            "middle": (a + b) // 2,
            "frame": frame,
            "loudest_bin": int(power[frame].argmax()),
            "loudest_bin_power": float(power[frame].max()),
            "loudest_band": int(mel[frame].argmax()),
            "loudest_band_power": float(mel[frame].max()),
            "share_above_4khz": float(
                power[frame][S.bin_hz(win, fs) >= 4000].sum() / power[frame].sum()
            ),
        }
    twin = S.mel_twin(power[places["vowel"]["frame"]], bank)
    return {
        "counts": counts,
        "default": {
            "win": win,
            "hop": hop,
            "frames": len(power),
            "bins": power.shape[1],
        },
        "max_power": float(power.max()),
        "max_mel": float(mel.max()),
        "places": places,
        "mel_centres": S.mel_to_hz(
            np.linspace(S.hz_to_mel(0.0), S.hz_to_mel(fs / 2), 82)
        )[1:-1].tolist(),
        "twin_nonzero": int(np.count_nonzero(twin)),
        "twin_mel_error": float(
            np.abs(bank @ twin - mel[places["vowel"]["frame"]]).max()
            / mel[places["vowel"]["frame"]].max()
        ),
    }


def neighbour_leak(seeds: int = 20, test_share: float = 0.05) -> dict:
    """Split LJ Speech at random by clip and count test clips with a neighbour in training.

    Two clips are neighbours when their IDs differ by one inside the same reading
    (``LJ020-0103`` and ``LJ020-0104``): they are consecutive sentences of one book.
    The count moves a little from one draw to the next, so the split is drawn once for
    each seed from 1 to ``seeds`` and the smallest and largest counts are returned.
    """
    import csv
    import gzip

    with gzip.open(paths.CACHE / "ljspeech-stats.csv.gz", "rt", encoding="utf-8") as f:
        ids = [r["id"] for r in csv.DictReader(f)]
    index = {clip_id: i for i, clip_id in enumerate(ids)}
    size = round(test_share * len(ids))
    counts = []
    for seed in range(1, seeds + 1):
        rng = np.random.default_rng(seed)
        test = set(rng.choice(len(ids), size=size, replace=False).tolist())
        leaked = 0
        for i in test:
            group, number = ids[i].split("-")
            near = [f"{group}-{int(number) + step:04d}" for step in (-1, 1)]
            leaked += any(n in index and index[n] not in test for n in near)
        counts.append(leaked)
    return {
        "seeds": seeds,
        "clips": len(ids),
        "test": size,
        "fewest": min(counts),
        "most": max(counts),
    }


def data_lab_reference() -> dict:
    """Part 3's lab: the ten rows, what three pairs of limits keep, and the corpus."""
    from hmspeak import rows as R

    table = R.load()
    corpus = R.corpus_silence_table()

    def kept_under(limit: float) -> dict:
        keep = [(c, t) for s, c, t in corpus if s <= limit + 1e-9]
        return {
            "limit": limit,
            "clips": sum(c for c, _ in keep),
            "hours": sum(t for _, t in keep) / 3600,
        }

    return {
        "rows": [
            {
                "id": r["id"],
                "wer": r["wer"],
                "seconds": r["seconds"],
                "silence": r["silence"],
                "sha": r["sha"],
            }
            for r in table
        ],
        "corpus": [kept_under(x) for x in (0.3, 0.5, 0.7, 1.0, 1.5, 3.0)],
        "corpus_clips": sum(c for _, c, _ in corpus),
        "corpus_hours": sum(t for _, _, t in corpus) / 3600,
        "leak": neighbour_leak(),
    }


def unit_reference() -> dict:
    """Part 4's lab: every path's cost at six weights, the search table, the cut pieces."""
    from hmspeak import units as U

    wav = A.read_wav(paths.CLIP)
    y = A.pcm_to_float(wav.pcm)
    weights = [0, 0.2, 0.5, 1.5, 2, 3]
    return {
        "units": list(U.UNITS),
        "cuts": {k: [list(c) for c in v] for k, v in U.CUTS.items()},
        "target": {k: list(v) for k, v in U.TARGET.items()},
        "join": list(U.JOIN),
        "measured": U.measured(),
        "weights": [
            {
                "w": w,
                "totals": {p: U.cost(p, w)["total"] for p in U.all_paths()},
                "ranked": [p for p, _ in U.ranked(w)],
                "viterbi": U.viterbi(w),
                "greedy": U.greedy(w),
            }
            for w in weights
        ],
        "audio": {
            p: {
                "samples": int(len(U.concatenate(y, wav.fs, p))),
                "faded": int(len(U.concatenate(y, wav.fs, p, 5.0))),
                "sum": float(np.abs(U.concatenate(y, wav.fs, p, 5.0)).sum()),
            }
            for p in U.all_paths()
        },
        "hmm": {
            "stay": 0.9,
            "frames": U.hmm_expected_frames(0.9),
            "ms": 5 * U.hmm_expected_frames(0.9),
        },
    }


def align_reference() -> dict:
    """Part 5's lab: expanded rows at several settings, and three attention patterns."""
    from hmspeak import align as G

    cases = []
    for d, alpha in [
        ((2, 3, 1), 1.0),
        ((2, 5, 1), 1.0),
        ((2, 0, 1), 1.0),
        ((2, 3, 1), 1.5),
        ((2, 3, 1), 0.5),
        ((0, 0, 0), 1.0),
        ((6, 6, 6), 2.0),
    ]:
        eff = G.scale(d, alpha)
        a = G.alignment(eff)
        cases.append(
            {
                "d": list(d),
                "alpha": alpha,
                "eff": eff,
                "frames": int(sum(eff)),
                "ms": {k: sum(eff) * G.frame_ms(**v) for k, v in G.HOPS.items()},
                "expand": G.expand(eff),
                "h": (a @ G.E).tolist(),
            }
        )
    soft = {
        k: {
            "rows": v.sum(axis=1).tolist(),
            "cols": v.sum(axis=0).tolist(),
            "focus": G.focus(v),
            "verdict": G.verdict(G.focus(v)),
            "h": (v @ G.E).tolist(),
        }
        for k, v in G.SOFT.items()
    }
    return {"tokens": list(G.TOKENS), "e": G.E.tolist(), "cases": cases, "soft": soft}


def mix_reference() -> dict:
    """Part 6's lab: the mixture at a grid of settings, and the six renderings."""
    from hmspeak import mix as X

    grid = []
    for delta in (0, 20, 80, 120):
        for weight in (0.05, 0.3, 0.5, 0.8):
            m, c = X.mean(delta, weight), X.common(delta, weight)
            grid.append(
                {
                    "delta": delta,
                    "weight": weight,
                    "mean": m,
                    "common": c,
                    "mse_mean": X.expected_squared_error(m, delta, weight),
                    "mse_common": X.expected_squared_error(c, delta, weight),
                    "near_mean": X.share_within(m, delta, weight),
                    "near_common": X.share_within(c, delta, weight),
                    "pdf_mean": X.pdf(m, delta, weight),
                    "pdf_common": X.pdf(c, delta, weight),
                }
            )
    return {
        "centre": X.CENTRE,
        "sigma": X.SIGMA,
        "grid": grid,
        "renderings": X.renderings(),
        "affine": {
            "z": 1,
            "scale": 2,
            "shift": 1,
            "density": X.affine_density(1, 2, 1),
        },
    }


def code_reference() -> dict:
    """Part 7's lab: codes and errors on a grid of points, bit rates, and softmax cases."""
    from hmspeak import codes as C

    points = [
        (round(x, 2), round(y, 2))
        for x in np.arange(-1, 1.01, 0.25)
        for y in np.arange(-1, 1.01, 0.25)
    ] + [C.START_Z]
    soft = []
    for logits in [C.START_LOGITS, (0.0, 0.0, 0.0), (-2.0, 4.0, 1.5)]:
        for tau in (0.2, 0.5, 1.0, 2.0):
            p = C.softmax(logits, tau)
            soft.append(
                {
                    "logits": list(logits),
                    "tau": tau,
                    "p": p,
                    "loss": [C.cross_entropy(p, k) for k in range(3)],
                }
            )
    return {
        "books": [b.tolist() for b in C.BOOKS],
        "points": [
            {"z": list(z), "one": C.rvq(z, 1), "two": C.rvq(z, 2)} for z in points
        ],
        "rates": {k: C.bitrate(**v) for k, v in C.PRESETS.items()}
        | {"pcm": C.PCM_RATE, "toy": C.bitrate(100, 2, 4)},
        "softmax": soft,
    }


def flow_reference() -> dict:
    """Part 8's lab: the velocity on a grid, Euler endpoints for fixed noise, a simulation check."""
    from hmspeak import flow as F

    grid = []
    for cond in "AB":
        for tt in (0.0, 0.25, 0.5, 0.9, 1.0):
            for m in [(-1.0, 0.5), (0.0, 0.0), (0.7, -0.3), (1.4, 0.9)]:
                grid.append(
                    {
                        "cond": cond,
                        "t": tt,
                        "m": list(m),
                        "v": F.velocity(np.array(m), tt, cond).tolist(),
                    }
                )
    zs = [(-0.5, 0.3), (0.2, 0.01), (1.1, -0.8), (-1.3, -1.2), (0.0, 0.0)]
    paths = [
        {
            "cond": cond,
            "steps": n,
            "z": list(z),
            "end": F.euler(np.array(z), n, cond)[-1].tolist(),
        }
        for cond in "AB"
        for n in (1, 2, 8, 32)
        for z in zs
    ]
    sim, kept = F.monte_carlo_velocity(np.array([1.0, 0.5]), 0.6, "A")
    return {
        "spread": F.SPREAD,
        "targets": {
            k: {
                "modes": v["modes"].tolist(),
                "weights": v["weights"].tolist(),
                **F.target_stats(k),
            }
            for k, v in F.TARGETS.items()
        },
        "grid": grid,
        "paths": paths,
        "simulation": {
            "m": [1.0, 0.5],
            "t": 0.6,
            "cond": "A",
            "mean": sim.tolist(),
            "pairs": kept,
            "formula": F.velocity(np.array([1.0, 0.5]), 0.6, "A").tolist(),
        },
    }


def listen_reference() -> dict:
    """Part 9: levels and gains, a tally with ties and skips, and the vote statistics."""
    from scipy.stats import binomtest

    from hmspeak import listen as L
    from hmspeak import rows as R

    pairs = L.pairs()
    gains = []
    for p in pairs:
        g, limited = L.match_gains([p["first"], p["second"]])
        gains.append({"id": p["id"], "gains": g, "limited": limited})
    hot = [{"rms": 0.01, "peak": 0.9}, {"rms": 0.02, "peak": 0.5}]
    hot_gains, hot_limited = L.match_gains(hot)
    votes = [
        {
            "kind": "systems",
            "first": "piper",
            "second": "kokoro",
            "flipped": f,
            "choice": c,
        }
        for f, c in [
            (False, "A"),
            (True, "A"),
            (True, "B"),
            (False, "B"),
            (False, "none"),
            (True, "skip"),
            (True, "A"),
        ]
    ] + [
        {
            "kind": "control",
            "first": "recording",
            "second": "coarse",
            "flipped": True,
            "choice": "B",
        },
        {
            "kind": "control",
            "first": "recording",
            "second": "coarse",
            "flipped": False,
            "choice": "none",
        },
    ]
    stats = []
    for a, b, t, listeners, rho in [
        (62, 38, 20, 20, 0.3),
        (60, 40, 20, 20, 0.3),
        (4, 0, 0, 1, 0.3),
        (3, 1, 1, 1, 0.0),
        (0, 5, 2, 5, 0.5),
        (50, 50, 0, 10, 1.0),
        (120, 80, 40, 100, 0.15),
        (7, 13, 30, 4, 0.6),
    ]:
        n = a + b
        sh = L.shares(a, b, t)
        g = L.grouped(n, min(listeners, n), rho)
        exact = binomtest(a, n, 0.5)
        ci = exact.proportion_ci(confidence_level=0.95, method="wilson")
        stats.append(
            {
                "a": a,
                "b": b,
                "ties": t,
                "listeners": listeners,
                "rho": rho,
                "shares": sh,
                "p": L.sign_test(a, b),
                "p_scipy": float(exact.pvalue),
                "wilson": list(L.wilson(sh["decided"], n)),
                "wilson_scipy": [float(ci.low), float(ci.high)],
                "grouped": g,
                "wide": list(L.wilson(sh["decided"], g["effective"])),
            }
        )
    return {
        "target": L.TARGET_RMS,
        "ceiling": L.CEILING,
        "bits": L.CONTROL_BITS,
        "levels": [
            {
                "id": p["id"],
                "first": [p["first"]["rms"], p["first"]["peak"]],
                "second": [p["second"]["rms"], p["second"]["peak"]],
            }
            for p in pairs
        ],
        "gains": gains,
        "hot": {"clips": hot, "gains": hot_gains, "limited": hot_limited},
        "votes": votes,
        "tally": {k: L.tally(votes, k) for k in ("systems", "control")},
        "stats": stats,
        "wer": [
            {
                "id": p["id"],
                "system": c["system"],
                "text": p["text"],
                "heard": c["heard"],
                "errors": c["errors"],
                "words": c["words"],
                "wer": R.wer(p["text"], c["heard"]),
            }
            for p in pairs
            if p["kind"] == "systems"
            for c in (p["first"], p["second"])
        ],
        "elo": {
            "expected_100": L.elo_expected(1600, 1500),
            "expected_0": L.elo_expected(1500, 1500),
            "expected_400": L.elo_expected(1900, 1500),
            "upset": L.elo_update(1500, 1600, 1),
            "draw": L.elo_update(1600, 1500, 0.5),
        },
        "coverage": [
            {
                "seed": seed,
                "listeners": 20,
                "each": 5,
                "rho": rho,
                **L.coverage(20, 5, rho, seed),
            }
            for rho in (0.0, 0.3)
            for seed in range(1, 6)
        ],
    }


def cost_reference() -> dict:
    """Part 10: the three bills for a grid of inputs, with a capacity boundary and zero demand."""
    from dataclasses import asdict

    from hmspeak import cost as C

    # a server with a round capacity: RTF 0.5, one stream, 720 hours at half busy = 720 audio hours
    edge = {
        "own_rate": 20.0,
        "rtf": 0.5,
        "T": 720,
        "busy": 50,
        "P": 16,
        "g": 1.0,
        "starts": 0,
    }
    cases = {
        "default": C.Inputs(),
        "generative": C.Inputs(P=30),
        "words": C.Inputs(amount=2_000_000, unit="words"),
        "six streams": C.Inputs(amount=400_000_000, rtf=0.463, streams=6, peak=9),
        "fixed costs": C.Inputs(
            amount=30_000_000, fixed=120, starts=4, start_minutes=10
        ),
        "slow model": C.Inputs(amount=50_000_000, rtf=1.25, busy=100),
        "zero, all off": C.Inputs(amount=0),
        "zero, one warm": C.Inputs(amount=0, warm=True),
        "just below a step": C.Inputs(amount=35_999_000, **edge),
        "exactly on a step": C.Inputs(amount=36_000_000, **edge),
        "just above a step": C.Inputs(amount=36_001_000, **edge),
        "two steps exactly": C.Inputs(amount=72_000_000, **edge),
        "free service": C.Inputs(P=0),
    }
    out = []
    for name, i in cases.items():
        p = C.plan(i)
        if p["crossing"]["H"] == float("inf"):
            p["crossing"]["H"] = None
        out.append(
            {
                "name": name,
                "inputs": asdict(i),
                "plan": p,
                "steps": C.steps(i) if i.P > 0 else [],
            }
        )
    return {
        "rule_6_150": C.hours_per_million(6, 150),
        "polly_example": C.POLLY_EXAMPLE_HOURS,
        "kokoro_rule": C.KOKORO_RULE_HOURS,
        "corpus": C.corpus_rates(),
        "clip": C.clip_rate(),
        "cases": out,
    }


def fit_reference() -> dict:
    """Part 11: the explorer's verdicts for each workload and for edits at the boundaries."""
    from hmspeak import fit as F

    table = F.options()
    by_id = {o["id"]: o for o in table}
    piper_wait = by_id["piper"]["facts"]["wait"]["v"]
    kokoro_space = by_id["kokoro"]["facts"]["space"]["v"]

    def needs(**over: object) -> dict:
        return {**F.START_NEEDS, **over}

    cases: list[tuple[str, dict, str]] = [
        (f"workload {w['id']}", w["needs"], "listed") for w in F.workloads()
    ]
    cases += [(f"asr, order {o['id']}", needs(), o["id"]) for o in F.ORDERS]
    home = next(w for w in F.workloads() if w["id"] == "home")["needs"]
    cases += [(f"home, order {o['id']}", home, o["id"]) for o in F.ORDERS]
    cases += [
        ("wait exactly at Piper's time", needs(wait=piper_wait), "listed"),
        ("wait 1 ms under Piper's time", needs(wait=piper_wait - 1), "listed"),
        ("space exactly at Kokoro's size", needs(space=kokoro_space), "listed"),
        ("space just under Kokoro's size", needs(space=kokoro_space - 0.1), "listed"),
        ("space of zero", needs(space=0), "listed"),
        ("wait of zero", needs(wait=0), "listed"),
        ("Yoruba", needs(language="yo"), "listed"),
        ("Yoruba, for sale", needs(language="yo", sell=True), "listed"),
        ("a named person's voice", needs(person=True), "listed"),
        ("Japanese, text stays", needs(language="ja", keep=True), "wait"),
        (
            "everything on",
            needs(
                offline=True,
                keep=True,
                nogpu=True,
                wait=100,
                space=100,
                person=True,
                fix=True,
                sell=True,
            ),
            "evidence",
        ),
    ]
    out = []
    for name, n, order in cases:
        r = F.explore(n, order, table)
        out.append(
            {
                "name": name,
                "needs": n,
                "order": order,
                "counts": r["counts"],
                "on": r["on"],
                "rows": [
                    {
                        "id": x["id"],
                        "verdict": x["verdict"],
                        "measured": x["measured"],
                        "states": {c["key"]: c["state"] for c in x["checks"]},
                    }
                    for x in r["rows"]
                ],
            }
        )
    return {
        "cases": out,
        "piper_wait": piper_wait,
        "kokoro_space": kokoro_space,
        "timings": {k: F.timings(k) for k in ("espeak", "piper", "kokoro")},
    }


def main() -> None:
    """Write every reference file."""
    _write("pcm.json", pcm_reference())
    _write("stft.json", stft_reference())
    _write("speclab.json", spec_lab_reference())
    _write("data.json", data_lab_reference())
    _write("unit.json", unit_reference())
    _write("align.json", align_reference())
    _write("mix.json", mix_reference())
    _write("code.json", code_reference())
    _write("flow.json", flow_reference())
    _write("listen.json", listen_reference())
    _write("cost.json", cost_reference())
    _write("fit.json", fit_reference())


if __name__ == "__main__":
    main()
