"""Draw the landing page's cover from the series' real recording.

    MPLBACKEND=Agg .venv-how-machines-speak/bin/python -m hmspeak.runs.covers

The parts draw their own covers when they render. The landing page runs no Python, so
its cover is drawn here: the sentence as a waveform, and under it the measured pitch
of every word.
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np

from hmspeak import audio as A
from hmspeak import paths
from hmspeak import plot as hp
from hmspeak.clip import RAW_TEXT, WORDS
from hmspeak.prosody import pitch_track


def series_cover() -> None:
    """Write ``series/how-machines-speak/cover.png`` at 1200x630."""
    hp.setup()
    wav = A.read_wav(paths.CLIP)
    track = pitch_track(A.pcm_to_float(wav.pcm), wav.fs)
    t = np.arange(wav.samples) / wav.fs
    fig, (top, low) = plt.subplots(
        2, 1, figsize=(1200 / 140, 630 / 140), sharex=True, height_ratios=[1, 1.25]
    )
    top.plot(t, wav.pcm, color=hp.INK, lw=0.45)
    top.set_yticks([])
    top.spines["left"].set_visible(False)
    low.plot(track.times, track.f0, "o", color=hp.FEATURE, ms=3)
    for w in WORDS:
        voiced = track.between(w.start, w.end)
        mid = (w.start + w.end) / 2
        low.hlines(
            np.median(voiced),
            w.start + 0.01,
            w.end - 0.01,
            color=hp.FEATURE,
            lw=6,
            alpha=0.25,
        )
        low.text(mid, 78, w.name, ha="center", fontsize=11, color=hp.INK)
        low.text(
            mid,
            56,
            f"{np.median(voiced):.0f} Hz",
            ha="center",
            fontsize=8.5,
            color=hp.FEATURE,
        )
    low.set_ylim(40, 360)
    low.set_yticks([150, 250, 350])
    low.set_ylabel("pitch (Hz)")
    low.set_xlabel("seconds")
    low.set_xlim(0, wav.seconds)
    fig.suptitle(
        f"“{RAW_TEXT}” One voice, {wav.samples:,} numbers, and a pitch that no text file holds",
        fontsize=11.5,
        fontweight="bold",
    )
    fig.tight_layout()
    hp.save_cover(fig, paths.SERIES)


if __name__ == "__main__":
    series_cover()
