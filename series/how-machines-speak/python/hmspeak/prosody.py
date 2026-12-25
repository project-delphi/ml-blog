"""Pitch over time, measured from a waveform.

The pitch of a voiced sound is how often its waveform repeats, in cycles a second
(hertz). We find it frame by frame from the autocorrelation: slide the frame along
itself, and the shift at which it best matches itself is one cycle.

This is a plain method with plain failures. It can land on half or double the true
pitch, and it says nothing sensible for hisses and pauses, so a frame counts as voiced
only if it is loud enough and matches itself well, and lone jumps are smoothed away.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .stft import f0_autocorrelation, frame_count


@dataclass(frozen=True)
class PitchTrack:
    """One pitch value per frame; ``nan`` where the frame is not voiced."""

    f0: np.ndarray  # Hz, shape (frames,)
    win: int
    hop: int
    fs: int

    @property
    def times(self) -> np.ndarray:
        """The centre of every frame, in seconds."""
        return (np.arange(len(self.f0)) * self.hop + self.win / 2) / self.fs

    def between(self, start: float, end: float) -> np.ndarray:
        """The voiced pitch values whose frame centre lies in [start, end)."""
        t = self.times
        keep = (t >= start) & (t < end) & ~np.isnan(self.f0)
        return self.f0[keep]


def pitch_track(
    y: np.ndarray,
    fs: int,
    win_s: float = 0.040,
    hop_s: float = 0.010,
    fmin: float = 90.0,
    fmax: float = 400.0,
    min_strength: float = 0.5,
    min_db: float = -45.0,
) -> PitchTrack:
    """Estimate the pitch of every 10 ms of a float waveform in [-1, 1)."""
    win, hop = round(win_s * fs), round(hop_s * fs)
    count = frame_count(len(y), win, hop)
    f0 = np.full(count, np.nan)
    for i in range(count):
        frame = y[i * hop : i * hop + win]
        level = 20 * np.log10(max(float(np.sqrt(np.mean(frame**2))), 1e-9))
        value, strength = f0_autocorrelation(frame, fs, fmin, fmax)
        if level > min_db and strength > min_strength:
            f0[i] = value
    return PitchTrack(_drop_jumps(f0), win, hop, fs)


def _drop_jumps(f0: np.ndarray, ratio: float = 1.35) -> np.ndarray:
    """Remove a voiced frame that is far from the median of its voiced neighbours.

    Autocorrelation sometimes lands on double or half the pitch for one frame. A voice
    cannot jump that far in 10 ms and back, so such a frame is treated as unvoiced.
    """
    out = f0.copy()
    for i in range(len(f0)):
        if np.isnan(f0[i]):
            continue
        near = f0[max(0, i - 3) : i + 4]
        near = near[~np.isnan(near)]
        if len(near) < 3:
            out[i] = np.nan
            continue
        med = float(np.median(near))
        if f0[i] > ratio * med or f0[i] < med / ratio:
            out[i] = np.nan
    return out
