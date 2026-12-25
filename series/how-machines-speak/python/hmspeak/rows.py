"""Part 3's rows: six real LJ Speech clips, four broken on purpose, and how to judge them.

The real rows are measured (``cache/ljspeech-stats.csv.gz``) and each was heard once by
a speech recogniser (``cache/rows-heard.json``, written by ``python/synth/make_synth.py``).
The broken rows are made from two of the real ones by a stated change, and are marked.
"""

from __future__ import annotations

import csv
import gzip
import hashlib
import json
import re

import numpy as np

from hmspeak import audio as A
from hmspeak import paths
from hmspeak.runs.corpus_stats import silences

REAL = [
    "LJ020-0104",
    "LJ002-0020",
    "LJ008-0198",
    "LJ015-0293",
    "LJ037-0206",
    "LJ013-0230",
]
NUMBER_SOURCE = "LJ009-0160"  # a real clip that is shown only with its label changed
BUNDLED = [
    "LJ020-0104",
    "LJ002-0020",
    "LJ008-0198",
    "LJ015-0293",
    NUMBER_SOURCE,
]  # clips whose audio the site carries
CUT_S, GAP_AT_S, GAP_S = 2.45, 1.045, 2.0
WRONG_YEAR = "In eighteen thirty-three"  # the reader says thirty-two


def words(text: str) -> list[str]:
    """Lower-case words with punctuation removed; digits and apostrophes are kept."""
    return re.sub(r"[^a-z0-9']+", " ", text.lower().replace("’", "'")).split()


def edit_counts(ref: list[str], hyp: list[str]) -> tuple[int, int, int]:
    """Fewest substitutions, deletions and insertions that turn ``ref`` into ``hyp``."""
    rows, cols = len(ref) + 1, len(hyp) + 1
    cost = np.zeros((rows, cols), dtype=int)
    cost[:, 0] = np.arange(rows)
    cost[0, :] = np.arange(cols)
    for i in range(1, rows):
        for j in range(1, cols):
            same = ref[i - 1] == hyp[j - 1]
            cost[i, j] = min(
                cost[i - 1, j - 1] + (not same), cost[i - 1, j] + 1, cost[i, j - 1] + 1
            )
    i, j, s, d, ins = len(ref), len(hyp), 0, 0, 0
    while i > 0 or j > 0:
        if (
            i > 0
            and j > 0
            and cost[i, j] == cost[i - 1, j - 1] + (ref[i - 1] != hyp[j - 1])
        ):
            s += ref[i - 1] != hyp[j - 1]
            i, j = i - 1, j - 1
        elif i > 0 and cost[i, j] == cost[i - 1, j] + 1:
            d, i = d + 1, i - 1
        else:
            ins, j = ins + 1, j - 1
    return s, d, ins


def wer(reference: str, heard: str) -> float:
    """Word error rate: (substitutions + deletions + insertions) / words in the reference."""
    ref, hyp = words(reference), words(heard)
    return sum(edit_counts(ref, hyp)) / len(ref)


def payload_id(pcm: np.ndarray) -> str:
    """A short checksum of the samples: equal audio gives an equal value."""
    return hashlib.sha256(pcm.astype("<i2").tobytes()).hexdigest()[:12]


def load() -> list[dict]:
    """The ten rows, real ones first, with every measure the lab shows."""
    texts = {
        r["id"]: r
        for r in json.loads((paths.CACHE / "rows.json").read_text(encoding="utf-8"))
    }
    heard = json.loads((paths.CACHE / "rows-heard.json").read_text(encoding="utf-8"))[
        "heard"
    ]
    with gzip.open(paths.CACHE / "ljspeech-stats.csv.gz", "rt", encoding="utf-8") as f:
        stats = {r["id"]: r for r in csv.DictReader(f) if r["id"] in REAL}
    out = []
    for clip_id in REAL:
        t, s = texts[clip_id], stats[clip_id]
        row = {
            "id": clip_id,
            "kind": "real",
            "what": "",
            "raw": t["raw"],
            "spoken": t["spoken"],
            "heard": heard[clip_id]["text"],
            "seconds": int(s["samples"]) / 22050,
            "silence": float(s["inner_s"]),
            "audio": {"file": f"rows/{clip_id}.wav"}
            if clip_id in BUNDLED and clip_id != "LJ020-0104"
            else ({"file": "LJ020-0104.wav"} if clip_id == "LJ020-0104" else None),
            "sha": t["payload"],
        }
        out.append(row)
    master = A.read_wav(paths.CLIP)
    number = A.read_wav(paths.AUDIO / "rows" / f"{NUMBER_SOURCE}.wav")
    fs = master.fs
    cut, gap_at, gap = int(CUT_S * fs), int(GAP_AT_S * fs), int(GAP_S * fs)
    gapped = np.concatenate(
        [master.pcm[:gap_at], np.zeros(gap, dtype=np.int16), master.pcm[gap_at:]]
    )
    made = [
        (
            "BROKEN-number",
            f"the label says the wrong year: the reader says “{texts[NUMBER_SOURCE]['spoken']}” ({NUMBER_SOURCE})",
            number.pcm,
            texts[NUMBER_SOURCE]["raw"],
            WRONG_YEAR,
            {"file": f"rows/{NUMBER_SOURCE}.wav"},
        ),
        (
            "BROKEN-clipped",
            f"the sound is cut off at {CUT_S} s, in the middle of a word",
            master.pcm[:cut],
            texts["LJ020-0104"]["raw"],
            texts["LJ020-0104"]["spoken"],
            {"file": "LJ020-0104.wav", "cutAt": cut},
        ),
        (
            "BROKEN-duplicate",
            "the same sound as LJ020-0104 under a second name",
            master.pcm,
            texts["LJ020-0104"]["raw"],
            texts["LJ020-0104"]["spoken"],
            {"file": "LJ020-0104.wav"},
        ),
        (
            "BROKEN-silence",
            f"{GAP_S:.0f} s of silence put into the pause",
            gapped,
            texts["LJ020-0104"]["raw"],
            texts["LJ020-0104"]["spoken"],
            {"file": "LJ020-0104.wav", "gapAt": gap_at, "gap": gap},
        ),
    ]
    for clip_id, what, pcm, raw, spoken, audio in made:
        out.append(
            {
                "id": clip_id,
                "kind": "broken",
                "what": what,
                "raw": raw,
                "spoken": spoken,
                "heard": heard[clip_id]["text"],
                "seconds": len(pcm) / fs,
                "silence": silences(pcm, fs)[2],
                "audio": audio,
                "sha": payload_id(pcm),
            }
        )
    for row in out:
        row["wer"] = wer(row["spoken"], row["heard"])
        row["seconds"] = round(row["seconds"], 3)
        row["silence"] = round(row["silence"], 2)
    return out


def corpus_silence_table() -> list[list[float]]:
    """For every longest-inner-silence value in LJ Speech: [seconds, clips, total seconds]."""
    with gzip.open(paths.CACHE / "ljspeech-stats.csv.gz", "rt", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    groups: dict[float, list[float]] = {}
    for r in rows:
        g = groups.setdefault(float(r["inner_s"]), [0, 0.0])
        g[0] += 1
        g[1] += int(r["samples"]) / 22050
    return [[k, int(v[0]), round(v[1], 2)] for k, v in sorted(groups.items())]


def write_rowsdata() -> None:
    """Write ``widgets/rowsdata.js`` for the lab of Part 3."""
    data = {
        "rows": load(),
        "corpus": corpus_silence_table(),
        "cut": {"cutS": CUT_S, "gapAtS": GAP_AT_S, "gapS": GAP_S},
    }
    text = (
        "// Written by hmspeak.rows.write_rowsdata(): do not edit by hand.\n// Six real LJ Speech rows, four broken on purpose, and the corpus's silences.\nexport const ROWS = "
        + json.dumps(data, indent=1, ensure_ascii=False)
        + ";\n"
    )
    (paths.WIDGETS / "rowsdata.js").write_text(text, encoding="utf-8")
    print("wrote widgets/rowsdata.js")


if __name__ == "__main__":
    write_rowsdata()
