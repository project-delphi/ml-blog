"""Make the series' synthesised speech with two small open models, on a laptop CPU.

Optional. Nothing on the site needs this at render time: the WAV files and the record
of how they were made are committed. It runs in its own environment, because the
packages are large and the posts' environment does not need them:

    uv venv --python 3.12 .venv-how-machines-speak-synth
    uv pip install --python .venv-how-machines-speak-synth/bin/python \
        kokoro-onnx piper-tts faster-whisper soundfile numpy scipy
    # the model files go in series/how-machines-speak/data/models/ (see the series README)
    .venv-how-machines-speak-synth/bin/python series/how-machines-speak/python/synth/make_synth.py

With ``--rows-only`` it keeps the synthesised files as they are and only listens again to
the rows of Part 3.

Systems:

- Piper, voice ``en_US-ljspeech-high``: a VITS model trained on the LJ Speech recordings,
  so it speaks with the voice of the clip that the series follows. Its noise is drawn
  inside the model, so two runs give two different readings; the committed files are the
  ones the pages measure.
- Kokoro-82M v1.0 through the ``kokoro-onnx`` package, voice ``af_heart``.

Every file is mono 16-bit PCM at the model's own sampling rate. ``cache/synth.json``
records, for each file, the system, the text, the phonemes the system worked from, the
settings, a checksum, and what a speech recogniser (faster-whisper, ``base.en``) heard.
"""

from __future__ import annotations

import hashlib
import json
import os
import platform
import sys
import time
import wave
from pathlib import Path

import numpy as np

SERIES = Path(__file__).resolve().parents[2]
MODELS = SERIES / "data" / "models"
OUT = SERIES / "audio" / "synth"
RECORD = SERIES / "cache" / "synth.json"
CLIP = SERIES / "audio" / "LJ020-0104.wav"

TEXTS = {
    "master": "Master these, and do not let them master you.",
    "money": "I didn't say she stole the money.",
    "money-caps": "I didn't say SHE stole the money.",
    "read": "I read it yesterday, and I read every day.",
    "price": "Dr. Lee paid £3.50 at 10 St. James St.",
}
# (file stem, system, text key, settings)
PLAN = [
    ("piper-master-1", "piper", "master", {}),
    ("piper-master-2", "piper", "master", {}),
    ("piper-master-3", "piper", "master", {}),
    ("piper-master-4", "piper", "master", {}),
    (
        "piper-master-still",
        "piper",
        "master",
        {"noise_scale": 0.0, "noise_w_scale": 0.0},
    ),
    ("piper-money-1", "piper", "money", {}),
    ("piper-money-2", "piper", "money", {}),
    ("piper-money-3", "piper", "money", {}),
    ("piper-money-caps", "piper", "money-caps", {}),
    ("piper-read", "piper", "read", {}),
    ("piper-price", "piper", "price", {}),
    ("kokoro-master", "kokoro", "master", {}),
    ("kokoro-money", "kokoro", "money", {}),
    ("kokoro-money-caps", "kokoro", "money-caps", {}),
    ("kokoro-read", "kokoro", "read", {}),
    ("kokoro-price", "kokoro", "price", {}),
]
KOKORO_VOICE = "af_heart"
# The real LJ Speech rows that Part 3 shows.
ROWS_REAL = [
    "LJ020-0104",
    "LJ002-0020",
    "LJ008-0198",
    "LJ015-0293",
    "LJ037-0206",
    "LJ013-0230",
]
NUMBER_SOURCE = "LJ009-0160"  # the real clip whose label Part 3 changes to a wrong year


def sha256(path: Path) -> str:
    """The SHA-256 of a file, as hex."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_wav(path: Path, pcm: np.ndarray, fs: int) -> None:
    """Write mono 16-bit PCM."""
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(fs)
        f.writeframes(pcm.astype("<i2").tobytes())


def to_pcm(x: np.ndarray) -> np.ndarray:
    """Float samples in [-1, 1) to 16-bit whole numbers, clipped at the ends."""
    return np.clip(
        np.round(np.asarray(x, dtype=np.float64) * 32768.0), -32768, 32767
    ).astype(np.int16)


def main() -> None:
    """Synthesise every planned file, transcribe each one, and write the record."""
    from faster_whisper import WhisperModel
    from kokoro_onnx import Kokoro
    from piper import PiperVoice, SynthesisConfig

    OUT.mkdir(parents=True, exist_ok=True)
    piper_path = MODELS / "en_US-ljspeech-high.onnx"
    kokoro_path = MODELS / "kokoro-v1.0.onnx"
    voices_path = MODELS / "voices-v1.0.bin"
    piper = PiperVoice.load(str(piper_path))
    kokoro = Kokoro(str(kokoro_path), str(voices_path))
    asr = WhisperModel("base.en", device="cpu", compute_type="int8")

    def load16k(path: Path) -> np.ndarray:
        """A mono 16-bit WAV as float samples at the recogniser's 16,000 samples a second."""
        from scipy.signal import resample_poly

        with wave.open(str(path), "rb") as f:
            fs = f.getframerate()
            x = (
                np.frombuffer(f.readframes(f.getnframes()), dtype="<i2").astype(
                    np.float32
                )
                / 32768.0
            )
        return resample_poly(x, 16000, fs).astype(np.float32) if fs != 16000 else x

    def hear_samples(x16k: np.ndarray) -> dict:
        """What the recogniser heard in float samples at 16 kHz, with a time for every word."""
        segments, _ = asr.transcribe(
            x16k,
            language="en",
            beam_size=5,
            word_timestamps=True,
            condition_on_previous_text=False,
        )
        words = [
            {
                "word": w.word.strip(),
                "start": round(float(w.start), 3),
                "end": round(float(w.end), 3),
            }
            for s in segments
            for w in s.words
        ]
        return {"text": " ".join(w["word"] for w in words), "words": words}

    def hear(path: Path) -> dict:
        """What the recogniser heard in one file."""
        return hear_samples(load16k(path))

    rows_only = "--rows-only" in sys.argv and RECORD.exists()
    files = json.loads(RECORD.read_text(encoding="utf-8"))["files"] if rows_only else []
    for stem, system, key, settings in [] if rows_only else PLAN:
        text = TEXTS[key]
        path = OUT / f"{stem}.wav"
        started = time.perf_counter()
        if system == "piper":
            config = SynthesisConfig(**settings) if settings else None
            chunks = list(piper.synthesize(text, config, include_alignments=True))
            pcm = np.concatenate([c.audio_int16_array for c in chunks])
            fs = chunks[0].sample_rate
            phonemes = [p for c in chunks for p in c.phonemes]
            alignment = [
                {"phoneme": a.phoneme, "samples": int(a.num_samples)}
                for c in chunks
                for a in (c.phoneme_alignments or [])
            ]
            used = {
                "noise_scale": settings.get("noise_scale", piper.config.noise_scale),
                "noise_w_scale": settings.get(
                    "noise_w_scale", piper.config.noise_w_scale
                ),
                "length_scale": settings.get("length_scale", piper.config.length_scale),
            }
        else:
            samples, fs = kokoro.create(
                text, voice=KOKORO_VOICE, speed=1.0, lang="en-us"
            )
            pcm = to_pcm(samples)
            phonemes = list(kokoro.tokenizer.phonemize(text, "en-us"))
            alignment = []
            used = {"voice": KOKORO_VOICE, "speed": 1.0, "lang": "en-us"}
        wall = time.perf_counter() - started
        write_wav(path, pcm, fs)
        files.append(
            {
                "file": f"synth/{stem}.wav",
                "system": system,
                "text_key": key,
                "text": text,
                "phonemes": "".join(phonemes),
                "alignment": alignment,
                "settings": used,
                "fs": int(fs),
                "samples": int(len(pcm)),
                "seconds": round(len(pcm) / fs, 4),
                "peak": int(np.abs(pcm.astype(np.int32)).max()),
                "sha256": sha256(path),
                "wall_seconds_this_run": round(wall, 3),
                "heard": hear(path),
            }
        )
        print(f"{stem}: {len(pcm) / fs:.2f} s of sound in {wall:.2f} s", flush=True)

    record = {
        "made": time.strftime("%Y-%m-%d"),
        "machine": {
            "platform": platform.platform(),
            "processor": platform.processor(),
            "cpus": os.cpu_count(),
            "python": platform.python_version(),
        },
        "systems": {
            "piper": {
                "package": "piper-tts",
                "model": piper_path.name,
                "model_sha256": sha256(piper_path),
                "source": "https://huggingface.co/rhasspy/piper-voices/tree/main/en/en_US/ljspeech/high",
                "trained_on": "LJ Speech (public domain)",
                "architecture": "VITS",
            },
            "kokoro": {
                "package": "kokoro-onnx",
                "model": kokoro_path.name,
                "model_sha256": sha256(kokoro_path),
                "voices_sha256": sha256(voices_path),
                "source": "https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0",
                "voice": KOKORO_VOICE,
            },
            "recogniser": {
                "package": "faster-whisper",
                "model": "base.en",
                "compute_type": "int8",
                "beam_size": 5,
            },
        },
        "texts": TEXTS,
        "recording": {"file": CLIP.name, "heard": hear(CLIP)},
        "files": files,
    }
    # Part 3's rows: six real clips and four that are broken on purpose, each heard once.
    archive = SERIES / "data" / "raw" / "extract" / "LJSpeech-1.1" / "wavs"
    if archive.exists():

        def clip16k(clip_id: str) -> np.ndarray:
            return load16k(archive / f"{clip_id}.wav")

        master = clip16k("LJ020-0104")
        cut = int(2.45 * 16000)
        gap_at = int(1.045 * 16000)
        heard_rows = {clip_id: hear_samples(clip16k(clip_id)) for clip_id in ROWS_REAL}
        heard_rows["BROKEN-number"] = hear_samples(clip16k(NUMBER_SOURCE))
        heard_rows["BROKEN-clipped"] = hear_samples(master[:cut])
        heard_rows["BROKEN-duplicate"] = hear_samples(master)
        heard_rows["BROKEN-silence"] = hear_samples(
            np.concatenate(
                [
                    master[:gap_at],
                    np.zeros(2 * 16000, dtype=np.float32),
                    master[gap_at:],
                ]
            )
        )
        (SERIES / "cache" / "rows-heard.json").write_text(
            json.dumps(
                {
                    "recogniser": record["systems"]["recogniser"],
                    "made": record["made"],
                    "clipped_at_s": 2.45,
                    "silence_at_s": 1.045,
                    "silence_s": 2.0,
                    "heard": heard_rows,
                },
                indent=1,
                ensure_ascii=False,
            )
            + "\n",
            encoding="utf-8",
        )
        print("wrote cache/rows-heard.json")

    if rows_only:
        return
    RECORD.parent.mkdir(parents=True, exist_ok=True)
    RECORD.write_text(
        json.dumps(record, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(
        f"wrote {RECORD.relative_to(SERIES)} and {len(files)} files in {OUT.relative_to(SERIES)}"
    )


if __name__ == "__main__":
    main()
