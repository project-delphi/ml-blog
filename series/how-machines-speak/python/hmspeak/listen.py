"""Part 9: a blind listening test, and what a handful of votes can and cannot show.

The listening half pairs stored syntheses of the same text from two systems, plus one
control pair (the recording against a coarser copy of itself), and matches their levels.
The statistics half turns wins, losses and ties into shares, a sign test, a Wilson interval
and an interval for votes that come in groups. The JavaScript twin is
``widgets/listenkit.js``; ``write_listendata`` writes the facts the lab shows on a reveal.
"""

from __future__ import annotations

import json
import math

import numpy as np

from hmspeak import audio as A
from hmspeak import paths
from hmspeak import rows as R

Z95 = 1.959963984540054
TARGET_RMS = 0.07
CEILING = 0.98
CONTROL_BITS = 6

SYSTEMS: dict[str, dict[str, str]] = {
    "piper": {
        "name": "Piper",
        "detail": "a VITS model (Part 6), voice en_US-ljspeech-high, trained on LJ Speech",
    },
    "kokoro": {
        "name": "Kokoro-82M",
        "detail": "version 1.0 run with ONNX Runtime, voice af_heart",
    },
    "recording": {
        "name": "the recording",
        "detail": "LJ020-0104, read by Linda Johnson, as the file stores it",
    },
    "coarse": {
        "name": f"the {CONTROL_BITS}-bit copy",
        "detail": f"the same recording with every sample rounded to {CONTROL_BITS} bits",
    },
}

# The four texts both systems spoke, in the order of the cache, and the Piper sample used.
MATCHED: list[tuple[str, str, str]] = [
    ("master", "synth/piper-master-1.wav", "synth/kokoro-master.wav"),
    ("money", "synth/piper-money-1.wav", "synth/kokoro-money.wav"),
    ("read", "synth/piper-read.wav", "synth/kokoro-read.wav"),
    ("price", "synth/piper-price.wav", "synth/kokoro-price.wav"),
]


# ------------------------------------------------------------------------------ levels
def level(x: np.ndarray) -> dict[str, float]:
    """RMS level and largest sample of a float waveform, as shares of full scale."""
    return {"rms": float(np.sqrt(np.mean(x**2))), "peak": float(np.max(np.abs(x)))}


def match_gains(
    clips: list[dict[str, float]], target: float = TARGET_RMS, ceiling: float = CEILING
) -> tuple[list[float], bool]:
    """Gains that give every clip the RMS level ``target`` without passing ``ceiling``.

    If any clip would clip, all the gains come down by one factor, so the match is kept.
    """
    raw = [target / c["rms"] if c["rms"] > 0 else 1.0 for c in clips]
    room = min(
        [1.0] + [ceiling / (c["peak"] * g) for c, g in zip(clips, raw) if c["peak"] > 0]
    )
    return [g * room for g in raw], room < 1


# ------------------------------------------------------------------------------- votes
def winner(vote: dict) -> str | None:
    """The clip behind the letter the listener chose, or None for a tie or a skip."""
    if vote["choice"] == "A":
        return vote["second"] if vote["flipped"] else vote["first"]
    if vote["choice"] == "B":
        return vote["first"] if vote["flipped"] else vote["second"]
    return None


def tally(votes: list[dict], kind: str) -> dict:
    """Wins by name, ties and skips among the votes of one kind. Skips are in no total."""
    wins: dict[str, int] = {}
    ties = skips = 0
    for v in votes:
        if v["kind"] != kind:
            continue
        wins.setdefault(v["first"], 0)
        wins.setdefault(v["second"], 0)
        if v["choice"] == "skip":
            skips += 1
        elif v["choice"] == "none":
            ties += 1
        else:
            wins[winner(v)] += 1
    decided = sum(wins.values())
    return {
        "wins": wins,
        "ties": ties,
        "skips": skips,
        "decided": decided,
        "judged": decided + ties,
    }


def shares(a: int, b: int, t: int) -> dict[str, float]:
    """A's share with ties left out, with ties in the denominator, and with ties halved."""
    return {
        "decided": a / (a + b),
        "all": a / (a + b + t),
        "half": (a + t / 2) / (a + b + t),
    }


def sign_test(a: int, b: int) -> float:
    """Exact two-sided sign test on the decided votes: twice the fair-coin tail."""
    n, hi = a + b, max(a, b)
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, k) for k in range(hi, n + 1)) / 2**n
    return min(1.0, 2 * tail)


def wilson(share: float, n: float, z: float = Z95) -> tuple[float, float]:
    """The Wilson interval for a share seen in ``n`` votes (``n`` need not be whole)."""
    mid = share + z * z / (2 * n)
    half = z * math.sqrt(share * (1 - share) / n + z * z / (4 * n * n))
    scale = 1 + z * z / n
    return max(0.0, (mid - half) / scale), min(1.0, (mid + half) / scale)


def grouped(n: float, listeners: int, rho: float) -> dict[str, float]:
    """How many separate votes ``n`` votes are worth when each listener casts several.

    ``rho`` is the likeness between two votes of one listener (0: strangers, 1: copies).
    """
    m = max(1.0, n / listeners)
    inflate = 1 + (m - 1) * rho
    return {"perListener": m, "inflate": inflate, "effective": n / inflate}


def coverage(
    listeners: int,
    each: int,
    rho: float,
    seed: int,
    share: float = 0.5,
    runs: int = 20_000,
) -> dict[str, float]:
    """Simulate listening tests with no real preference and count honest intervals.

    Every listener has a private leaning drawn from a beta distribution with mean
    ``share`` and likeness ``rho`` between two of their votes, and casts ``each`` votes.
    Returns the share of ``runs`` tests whose 95% interval holds the true share, for the
    plain Wilson interval and for the one at the effective number of votes.
    """
    rng = np.random.default_rng(seed)
    n = listeners * each
    if rho >= 1:
        # every vote of a listener is the same: the beta distribution has no spread left
        lean = (rng.random((runs, listeners)) < share).astype(np.float64)
    elif rho > 0:
        spread = 1 / rho - 1
        lean = rng.beta(share * spread, (1 - share) * spread, size=(runs, listeners))
    else:
        lean = np.full((runs, listeners), share)
    wins = rng.binomial(each, lean).sum(axis=1)
    seen = wins / n
    eff = grouped(n, listeners, rho)["effective"]

    def held(votes: float) -> float:
        z2 = Z95**2
        mid = seen + z2 / (2 * votes)
        half = Z95 * np.sqrt(seen * (1 - seen) / votes + z2 / (4 * votes**2))
        lo, hi = (mid - half) / (1 + z2 / votes), (mid + half) / (1 + z2 / votes)
        return float(np.mean((lo <= share) & (share <= hi)))

    return {"plain": held(n), "grouped": held(eff)}


# ----------------------------------------------------------------------------- ratings
def elo_expected(ra: float, rb: float) -> float:
    """The share of the points a player rated ``ra`` is expected to take from ``rb``."""
    return 1 / (1 + 10 ** ((rb - ra) / 400))


def elo_update(ra: float, rb: float, score: float, k: float = 32) -> float:
    """The new rating after one game scored 1 (win), 0.5 (draw) or 0 (loss)."""
    return ra + k * (score - elo_expected(ra, rb))


# ------------------------------------------------------------------- the lab's material
def _synth() -> dict:
    return json.loads((paths.CACHE / "synth.json").read_text(encoding="utf-8"))


def _clip(system: str, file: str, text: str, heard: str, said: str = "") -> dict:
    wav = A.read_wav(paths.AUDIO / file)
    lv = level(A.pcm_to_float(wav.pcm))
    counts = R.edit_counts(R.words(text), R.words(heard))
    return {
        "system": system,
        "file": file,
        "fs": wav.fs,
        "seconds": round(wav.samples / wav.fs, 3),
        "rms": round(lv["rms"], 6),
        "peak": round(lv["peak"], 6),
        "said": said,
        "heard": heard,
        "errors": {"s": counts[0], "d": counts[1], "i": counts[2]},
        "words": len(R.words(text)),
        "wer": round(R.wer(text, heard), 4),
    }


def pairs() -> list[dict]:
    """The lab's five pairs: four of two systems on one text, and the control."""
    synth = _synth()
    by_file = {f["file"]: f for f in synth["files"]}
    out = []
    for key, first, second in MATCHED:
        text = synth["texts"][key]
        clips = []
        for file in (first, second):
            f = by_file[file]
            assert f["text"] == text and f["text_key"] == key
            clips.append(
                _clip(f["system"], file, text, f["heard"]["text"], f["phonemes"])
            )
        out.append(
            {
                "id": key,
                "kind": "systems",
                "text": text,
                "first": clips[0],
                "second": clips[1],
            }
        )
    rec = synth["recording"]
    text = synth["texts"]["master"]
    wav = A.read_wav(paths.CLIP)
    coarse = A.requantise(wav.pcm, CONTROL_BITS)
    original = _clip("recording", rec["file"], text, rec["heard"]["text"])
    lv = level(A.pcm_to_float(coarse))
    processed = {
        **original,
        "system": "coarse",
        "bits": CONTROL_BITS,
        "rms": round(lv["rms"], 6),
        "peak": round(lv["peak"], 6),
        "snrDb": round(A.snr_db(wav.pcm, coarse), 2),
        # no recogniser heard the coarse copy, so it has no words and no score
        "heard": "",
        "errors": None,
        "wer": None,
    }
    out.append(
        {
            "id": "control",
            "kind": "control",
            "text": text,
            "first": original,
            "second": processed,
        }
    )
    return out


def listen_data() -> dict:
    """Everything ``widgets/listendata.js`` holds."""
    synth = _synth()
    return {
        "made": synth["made"],
        "recogniser": "faster-whisper, model base.en",
        "systems": SYSTEMS,
        "pairs": pairs(),
    }


def write_listendata() -> None:
    """Write ``widgets/listendata.js`` for the lab of Part 9."""
    text = (
        "// Written by hmspeak.listen.write_listendata(): do not edit by hand.\n"
        "// Four texts spoken by two systems on this series' machine, and one control pair.\n"
        "// Lengths and levels are measured on the stored files; `heard` is one recogniser's output.\n"
        "export const LISTEN = "
        + json.dumps(listen_data(), indent=1, ensure_ascii=False)
        + ";\n"
    )
    (paths.WIDGETS / "listendata.js").write_text(text, encoding="utf-8")
    print("wrote widgets/listendata.js")


if __name__ == "__main__":
    write_listendata()
