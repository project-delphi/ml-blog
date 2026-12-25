"""Copy the series' real clips out of the LJ Speech archive and write the audio manifest.

    .venv-how-machines-speak/bin/python -I -m hmspeak.runs.prepare_audio

Needs the unpacked archive in ``data/raw/extract/LJSpeech-1.1`` (git-ignored). It copies
four short clips without changing a byte, keeps the text of the six rows that Part 3
shows (``cache/rows.json``), and writes ``audio/manifest.json``: for every audio file on
the site its source, licence, checksum, transcript and what was done to it. The
synthesised files are listed from ``cache/synth.json`` when that record exists.
"""

from __future__ import annotations

import hashlib
import json
import shutil

from hmspeak import audio as A
from hmspeak import paths
from hmspeak.rows import BUNDLED, NUMBER_SOURCE, REAL, payload_id

ARCHIVE = paths.RAW / "extract" / "LJSpeech-1.1"
LJ = {
    "source": "The LJ Speech Dataset, version 1.1",
    "source_url": "https://keithito.com/LJ-Speech-Dataset/",
    "attribution": "Read by Linda Johnson for LibriVox; cut and transcribed by Keith Ito",
    "licence": "Public domain",
    "licence_url": "https://librivox.org/pages/public-domain/",
    "transformation": "none: the file is a byte-for-byte copy from the archive",
}
PIPER_OUT = {
    "attribution": "Synthesised for this series with Piper, voice en_US-ljspeech-high (a VITS model trained on LJ Speech)",
    "licence": "Made for this series, with no separate licence declared for the output. The voice was trained on public-domain recordings, and its model card sets no terms on what it produces",
    "licence_url": "https://huggingface.co/rhasspy/piper-voices/blob/main/en/en_US/ljspeech/high/MODEL_CARD",
}
KOKORO_OUT = {
    "attribution": "Synthesised for this series with Kokoro-82M v1.0 (kokoro-onnx), voice af_heart",
    "licence": "Made for this series, with no separate licence declared for the output. The model weights are Apache 2.0",
    "licence_url": "https://huggingface.co/hexgrad/Kokoro-82M",
}


def sha256(path) -> str:
    """The SHA-256 of a file, as hex."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    """Copy the clips, keep the six rows' text, write the manifest."""
    meta = {}
    with open(ARCHIVE / "metadata.csv", encoding="utf-8") as f:
        for line in f:
            clip_id, raw, spoken = line.rstrip("\n").split("|")
            meta[clip_id] = (raw, spoken)
    (paths.AUDIO / "rows").mkdir(parents=True, exist_ok=True)
    entries = []
    for clip_id in BUNDLED:
        target = (
            paths.CLIP
            if clip_id == paths.CLIP_ID
            else paths.AUDIO / "rows" / f"{clip_id}.wav"
        )
        shutil.copyfile(ARCHIVE / "wavs" / f"{clip_id}.wav", target)
        wav = A.read_wav(target)
        entries.append(
            {
                "file": str(target.relative_to(paths.AUDIO)),
                "id": clip_id,
                **LJ,
                "sha256": sha256(target),
                "sample_rate": wav.fs,
                "samples": wav.samples,
                "seconds": round(wav.seconds, 4),
                "transcript": meta[clip_id][1],
                "transcript_as_printed": meta[clip_id][0],
            }
        )
    rows = [
        {
            "id": c,
            "raw": meta[c][0],
            "spoken": meta[c][1],
            "payload": payload_id(A.read_wav(ARCHIVE / "wavs" / f"{c}.wav").pcm),
        }
        for c in [*REAL, NUMBER_SOURCE]
    ]
    paths.CACHE.mkdir(parents=True, exist_ok=True)
    (paths.CACHE / "rows.json").write_text(
        json.dumps(rows, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    synth = paths.CACHE / "synth.json"
    if synth.exists():
        record = json.loads(synth.read_text(encoding="utf-8"))
        for f in record["files"]:
            base = PIPER_OUT if f["system"] == "piper" else KOKORO_OUT
            entries.append(
                {
                    "file": f["file"],
                    "id": f["file"].split("/")[-1].removesuffix(".wav"),
                    "source": "Made for this series by python/synth/make_synth.py",
                    "source_url": record["systems"][f["system"]]["source"],
                    **base,
                    "transformation": f"text to speech; settings {json.dumps(f['settings'])}",
                    "sha256": sha256(paths.AUDIO / f["file"]),
                    "sample_rate": f["fs"],
                    "samples": f["samples"],
                    "seconds": f["seconds"],
                    "transcript": f["text"],
                }
            )
    (paths.AUDIO / "manifest.json").write_text(
        json.dumps({"files": entries}, indent=1, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(
        f"wrote audio/manifest.json with {len(entries)} files and cache/rows.json with {len(rows)} rows"
    )


if __name__ == "__main__":
    main()
