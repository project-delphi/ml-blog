"""The one real recording that every part follows, and where its sounds are.

The clip is ``LJ020-0104`` of the LJ Speech Dataset (public domain): Linda Johnson
reading a sentence of Marion Harland's *Cookery for Beginners* (1893) for LibriVox.

The word boundaries are **estimates**. They were placed by eye on the waveform and a
spectrogram of the clip (10 ms steps), not by a forced aligner, so read each one as
"within about 10 ms". The dataset itself ships no boundaries.
"""

from __future__ import annotations

import json
from dataclasses import dataclass

import numpy as np

from . import paths
from .audio import pcm_to_float, read_wav
from .prosody import pitch_track

RAW_TEXT = "Master these, and do not let them master you."
NORMALISED_TEXT = "Master these, and do not let them master you."
SPEAKER = "Linda Johnson"
SOURCE = "LJ Speech Dataset 1.1, clip LJ020-0104"
BOOK = "Marion Harland, Marion Harland's Cookery for Beginners (1893)"


@dataclass(frozen=True)
class Span:
    """A stretch of the clip, in seconds from its start."""

    name: str
    start: float
    end: float

    def samples(self, fs: int) -> tuple[int, int]:
        """The stretch as sample indices [from, to)."""
        return round(self.start * fs), round(self.end * fs)


#: Estimated word boundaries. The /m/ between "them" and "master" is one long sound,
#: so the boundary sits in its middle.
WORDS: tuple[Span, ...] = (
    Span("Master", 0.020, 0.475),
    Span("these,", 0.475, 0.915),
    Span("and", 1.165, 1.355),
    Span("do", 1.355, 1.490),
    Span("not", 1.490, 1.710),
    Span("let", 1.710, 1.935),
    Span("them", 1.935, 2.195),
    Span("master", 2.195, 2.700),
    Span("you.", 2.700, 3.030),
)

#: Estimated stretches that the parts return to.
LANDMARKS: dict[str, Span] = {
    # the comma: nobody speaks between "these," and "and" for 250 ms; this is the
    # quiet middle of that gap, after the last hiss of "these" has died away
    "pause": Span("the pause after the comma", 0.950, 1.140),
    # the long "ee" of "these": steady, voiced, about 130 cycles a second
    "vowel": Span('the "ee" in "these"', 0.580, 0.700),
    # four or five cycles in the middle of that vowel
    "cycles": Span('a few cycles of the "ee"', 0.600, 0.640),
    # the hiss in the first "Master": no cycles at all
    "hiss": Span('the "s" in the first "Master"', 0.235, 0.315),
    # the same vowel twice: the "a" of the first and of the second "master"
    "a1": Span('the "a" in the first "Master"', 0.070, 0.210),
    "a2": Span('the "a" in the second "master"', 2.285, 2.415),
}


def clip_summary() -> dict:
    """What the labs need to know about the clip, for ``widgets/clipdata.js``."""
    wav = read_wav(paths.CLIP)
    fs = wav.fs

    def span(s: Span) -> dict:
        a, b = s.samples(fs)
        return {"name": s.name, "from": a, "to": b}

    return {
        "id": paths.CLIP_ID,
        "file": paths.CLIP.name,
        "fs": fs,
        "samples": wav.samples,
        "text": RAW_TEXT,
        "speaker": SPEAKER,
        "source": SOURCE,
        "book": BOOK,
        "licence": "Public domain",
        "words": [span(s) for s in WORDS],
        "landmarks": {k: span(s) for k, s in LANDMARKS.items()},
        "pitch": pitch_summary(),
    }


def pitch_summary() -> dict:
    """The measured pitch of the clip: one value every 10 ms, and the median per word."""
    wav = read_wav(paths.CLIP)
    track = pitch_track(pcm_to_float(wav.pcm), wav.fs)
    return {
        "win": track.win,
        "hop": track.hop,
        "f0": [None if np.isnan(v) else round(float(v), 1) for v in track.f0],
        "wordMedian": [
            round(float(np.median(track.between(s.start, s.end)))) for s in WORDS
        ],
    }


def write_clipdata() -> None:
    """Write ``widgets/clipdata.js``, the ES module the labs import."""
    body = json.dumps(clip_summary(), indent=2, ensure_ascii=False)
    text = (
        "// clipdata.js: the real clip's facts and its estimated word boundaries.\n"
        "// Written by python/hmspeak/clip.py (python -m hmspeak.runs.prepare_audio); do not edit.\n"
        "// The boundaries were placed by eye, not by a forced aligner: within about 10 ms.\n"
        f"export const CLIP = {body};\n"
    )
    (paths.WIDGETS / "clipdata.js").write_text(text, encoding="utf-8")
