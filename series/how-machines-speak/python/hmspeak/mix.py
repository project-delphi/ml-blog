"""Part 6: one sentence, many correct outputs. A two-way mixture, and five real renderings.

The mixture is a toy: the pitch at the end of a short sentence, said either as a
statement (low) or as a question (high). The renderings are measured: the same sentence
from one VITS model (Piper), four times with its usual noise and once with the noise off.
"""

from __future__ import annotations

import json
import math

import numpy as np

from hmspeak import paths
from hmspeak.audio import pcm_to_float, read_wav
from hmspeak.prosody import pitch_track

CENTRE = 200.0  # Hz: half-way between the two ways of saying it
SIGMA = 12.0  # Hz: how much one way varies from one utterance to the next
RENDERINGS: tuple[tuple[str, str], ...] = (
    ("recording", "LJ020-0104.wav"),
    ("sample 1", "synth/piper-master-1.wav"),
    ("sample 2", "synth/piper-master-2.wav"),
    ("sample 3", "synth/piper-master-3.wav"),
    ("sample 4", "synth/piper-master-4.wav"),
    ("noise off", "synth/piper-master-still.wav"),
)


def modes(delta: float) -> tuple[float, float]:
    """The two ways, ``delta`` Hz apart around the centre: (low, high)."""
    return CENTRE - delta / 2, CENTRE + delta / 2


def mean(delta: float, weight: float) -> float:
    """The average pitch when the low way has probability ``weight``."""
    low, high = modes(delta)
    return weight * low + (1 - weight) * high


def normal_pdf(y: float, mu: float, sigma: float = SIGMA) -> float:
    """Density of a normal distribution."""
    return math.exp(-0.5 * ((y - mu) / sigma) ** 2) / (sigma * math.sqrt(2 * math.pi))


def pdf(y: float, delta: float, weight: float) -> float:
    """Density of the mixture at ``y``."""
    low, high = modes(delta)
    return weight * normal_pdf(y, low) + (1 - weight) * normal_pdf(y, high)


def expected_squared_error(c: float, delta: float, weight: float) -> float:
    """Mean of (y - c)^2 when y follows the mixture: what a squared-error loss charges for c."""
    low, high = modes(delta)
    return SIGMA**2 + weight * (low - c) ** 2 + (1 - weight) * (high - c) ** 2


def normal_cdf(y: float, mu: float, sigma: float = SIGMA) -> float:
    """Probability that a normal value is below ``y``."""
    return 0.5 * (1 + math.erf((y - mu) / (sigma * math.sqrt(2))))


def share_within(c: float, delta: float, weight: float, radius: float = SIGMA) -> float:
    """Probability that an utterance lands within ``radius`` Hz of ``c``."""
    low, high = modes(delta)
    return sum(
        w * (normal_cdf(c + radius, mu) - normal_cdf(c - radius, mu))
        for w, mu in ((weight, low), (1 - weight, high))
    )


def common(delta: float, weight: float) -> float:
    """The more common way (the low one when the two are equally common)."""
    low, high = modes(delta)
    return low if weight >= 0.5 else high


def renderings() -> list[dict]:
    """Length and median pitch of the recording and of five renderings by one model."""
    synth = {
        f["file"]: f
        for f in json.loads((paths.CACHE / "synth.json").read_text(encoding="utf-8"))[
            "files"
        ]
    }
    out = []
    for name, file in RENDERINGS:
        wav = read_wav(paths.AUDIO / file)
        track = pitch_track(pcm_to_float(wav.pcm), wav.fs)
        voiced = track.f0[~np.isnan(track.f0)]
        settings = synth[file]["settings"] if file in synth else None
        out.append(
            {
                "name": name,
                "file": file,
                "fs": wav.fs,
                "samples": int(len(wav.pcm)),
                "seconds": round(len(wav.pcm) / wav.fs, 2),
                "pitch": round(float(np.median(voiced))),
                "noise": None if settings is None else settings["noise_scale"],
            }
        )
    return out


def affine_density(z: float, scale: float, shift: float) -> float:
    """Density of z = scale * u + shift at ``z``, when u is standard normal."""
    return normal_pdf((z - shift) / scale, 0.0, 1.0) / abs(scale)
