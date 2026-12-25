"""Measure every clip of the LJ Speech archive once, and keep a small table of the result.

    .venv-how-machines-speak/bin/python -I -m hmspeak.runs.corpus_stats

Needs the unpacked archive in ``data/raw/extract/LJSpeech-1.1`` (git-ignored; see the
series README for the download). Writes ``cache/ljspeech-stats.csv.gz``: one row per clip
with its length, level, silences and the size of its two transcripts. Part 3 reads that
file, so the page renders without the 2.7 GB archive.
"""

from __future__ import annotations

import csv
import gzip
import io

import numpy as np

from hmspeak import audio as A
from hmspeak import paths

ARCHIVE = paths.RAW / "extract" / "LJSpeech-1.1"
OUT = paths.CACHE / "ljspeech-stats.csv.gz"
FRAME_S = (
    0.010  # the frame asked for; a frame is a whole number of samples (see silences)
)
SILENT_DB = -45.0  # a frame quieter than this, against full scale, counts as silence


def silences(pcm: np.ndarray, fs: int) -> tuple[float, float, float]:
    """Leading, trailing and longest inner silence of a clip, in seconds.

    A frame is ``int(FRAME_S * fs)`` samples: 220 at 22,050 samples a second, which is
    9.98 ms and not 10. Lengths are counted in frames and turned into seconds with the
    length a frame really has, so 226 quiet frames are 2.25 s and not 2.26.
    """
    hop = int(FRAME_S * fs)
    step = hop / fs  # seconds in one frame
    count = len(pcm) // hop
    frames = pcm[: count * hop].astype(np.float64).reshape(count, hop) / 32768.0
    level = 10 * np.log10(np.mean(frames**2, axis=1) + 1e-12)
    quiet = level < SILENT_DB
    if quiet.all():
        return count * step, count * step, count * step
    loud = np.flatnonzero(~quiet)
    lead, trail = int(loud[0]), int(count - 1 - loud[-1])
    inner = quiet[loud[0] : loud[-1] + 1]
    longest = run = 0
    for q in inner:
        run = run + 1 if q else 0
        longest = max(longest, run)
    return lead * step, trail * step, longest * step


def rows() -> list[dict]:
    """One measured row per line of metadata.csv."""
    out = []
    with open(ARCHIVE / "metadata.csv", encoding="utf-8") as f:
        lines = [line.rstrip("\n").split("|") for line in f]
    for clip_id, raw, spoken in lines:
        wav = A.read_wav(ARCHIVE / "wavs" / f"{clip_id}.wav")
        lead, trail, inner = silences(wav.pcm, wav.fs)
        level = A.db(A.rms(wav.pcm) / 32768.0) if wav.samples else float("-inf")
        out.append(
            {
                "id": clip_id,
                "samples": wav.samples,
                "peak": int(np.abs(wav.pcm.astype(np.int32)).max()),
                "rms_db": round(float(level), 2),
                "lead_s": round(lead, 2),
                "trail_s": round(trail, 2),
                "inner_s": round(inner, 2),
                "raw_chars": len(raw),
                "spoken_chars": len(spoken),
                "spoken_words": len(spoken.split()),
                "differs": int(raw != spoken),
            }
        )
    return out


def main() -> None:
    """Scan the archive and write the table."""
    table = rows()
    paths.CACHE.mkdir(parents=True, exist_ok=True)
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=list(table[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(table)
    # mtime=0 keeps the file byte-identical from run to run
    with open(OUT, "wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as gz:
        gz.write(buffer.getvalue().encode("utf-8"))
    seconds = sum(r["samples"] for r in table) / 22050
    print(
        f"wrote {OUT.relative_to(paths.SERIES)}: {len(table)} clips, {seconds / 3600:.2f} hours"
    )


if __name__ == "__main__":
    main()
