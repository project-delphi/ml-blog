"""Time two small open speech models on this machine's CPU. Optional, and never run by a render.

    .venv-how-machines-speak-synth/bin/python series/how-machines-speak/python/synth/bench_local.py
    .venv-how-machines-speak-synth/bin/python series/how-machines-speak/python/synth/bench_local.py --add espeak

The second form times the ``espeak-ng`` program, if it is installed, and adds it to the
record that is already there without touching the other two. Part 11 reads it.

Each system is timed in its own fresh process, so that the cold start (importing the
package, loading the model, the first sentence) is measured and not hidden by an earlier
run. Then come warm runs of a short and a long text. The result goes to
``cache/bench.json`` with the machine, the package versions and the load on the machine,
because a timing means nothing without them.

What is measured, in the words of Part 10:

- load seconds: from a fresh process to a model that is ready;
- first seconds: the first sentence after loading (the cold run);
- warm seconds: the same sentence again, ``REPEATS`` times;
- RTF, the real-time factor: wall time / seconds of audio made. Below 1 is faster than speech;
- peak memory of the process.

Both packages return a whole sentence at once here, so the time to the first audio of a
sentence is the whole time for that sentence.
"""

from __future__ import annotations

import importlib.metadata as metadata
import json
import os
import platform
import resource
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
import wave
from pathlib import Path

SERIES = Path(__file__).resolve().parents[2]
MODELS = SERIES / "data" / "models"
RECORD = SERIES / "cache" / "bench.json"
REPEATS = 8
TEXTS = {
    "short": "Master these, and do not let them master you.",
    "long": (
        "The ferry leaves at seven, and the crossing takes a little under an hour. "
        "Bring a coat, because the wind on the upper deck is cold even in summer. "
        "When you arrive, walk past the market and take the second street on the left. "
        "The house has a green door, and the key is under the flowerpot."
    ),
}


def one_system(system: str) -> dict:
    """Load one system in this process and time it. Run in a fresh process."""
    started = time.perf_counter()
    if system == "kokoro":
        from kokoro_onnx import Kokoro

        model = Kokoro(
            str(MODELS / "kokoro-v1.0.onnx"), str(MODELS / "voices-v1.0.bin")
        )
        providers = model.sess.get_providers()

        def speak(text: str) -> float:
            samples, fs = model.create(text, voice="af_heart", speed=1.0, lang="en-us")
            return len(samples) / fs

    else:
        from piper import PiperVoice

        model = PiperVoice.load(str(MODELS / "en_US-ljspeech-high.onnx"))
        providers = model.session.get_providers()

        def speak(text: str) -> float:
            chunks = list(model.synthesize(text))
            return sum(len(c.audio_int16_array) for c in chunks) / chunks[0].sample_rate

    load = time.perf_counter() - started
    out: dict = {"load_seconds": round(load, 3), "providers": providers, "texts": {}}
    for key, text in TEXTS.items():
        runs = []
        for _ in range(REPEATS + 1):
            t0 = time.perf_counter()
            audio = speak(text)
            runs.append((time.perf_counter() - t0, audio))
        (first_wall, first_audio), warm = runs[0], runs[1:]
        rtf = [w / a for w, a in warm]
        out["texts"][key] = {
            "characters": len(text),
            "first_seconds": round(first_wall, 3),
            "first_rtf": round(first_wall / first_audio, 4),
            "warm_seconds": [round(w, 3) for w, _ in warm],
            "audio_seconds": [round(a, 3) for _, a in warm],
            "rtf_median": round(statistics.median(rtf), 4),
            "rtf_min": round(min(rtf), 4),
            "rtf_max": round(max(rtf), 4),
        }
    # ru_maxrss is in bytes on macOS and in kilobytes on Linux
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    out["peak_memory_mb"] = round(peak / (1e6 if sys.platform == "darwin" else 1e3))
    return out


def espeak_system() -> dict:
    """Time the ``espeak-ng`` program. Every call is a fresh process, as it is in use.

    There is no model to keep loaded, so there is no load time and no warm state: the
    first run and the later ones differ only by what the disk has cached.
    """
    program = shutil.which("espeak-ng")
    if program is None:
        raise SystemExit("espeak-ng is not installed; nothing was changed")
    version = subprocess.run(
        [program, "--version"], capture_output=True, text=True, check=True
    ).stdout.strip()
    data = Path(version.split("Data at:")[-1].strip())
    size = sum(f.stat().st_size for f in data.rglob("*") if f.is_file())
    out: dict = {
        "made": time.strftime("%Y-%m-%d"),
        "version": version.split("Data at:")[0].strip(),
        "data_megabytes": round(size / 1e6, 1),
        "load_average_before": [round(v, 2) for v in os.getloadavg()],
        "voice": "en-us",
        "texts": {},
    }
    with tempfile.TemporaryDirectory() as folder:
        target = str(Path(folder) / "out.wav")
        for key, text in TEXTS.items():
            runs = []
            for _ in range(REPEATS + 1):
                t0 = time.perf_counter()
                subprocess.run([program, "-v", "en-us", "-w", target, text], check=True)
                wall = time.perf_counter() - t0
                with wave.open(target, "rb") as w:
                    runs.append((wall, w.getnframes() / w.getframerate()))
            (first_wall, first_audio), warm = runs[0], runs[1:]
            rtf = [w / a for w, a in warm]
            out["texts"][key] = {
                "characters": len(text),
                "first_seconds": round(first_wall, 4),
                "first_rtf": round(first_wall / first_audio, 5),
                "warm_seconds": [round(w, 4) for w, _ in warm],
                "audio_seconds": [round(a, 3) for _, a in warm],
                "rtf_median": round(statistics.median(rtf), 5),
                "rtf_min": round(min(rtf), 5),
                "rtf_max": round(max(rtf), 5),
            }
    peak = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    out["peak_memory_mb"] = round(peak / (1e6 if sys.platform == "darwin" else 1e3))
    return out


def main() -> None:
    """Time both systems, one after the other, and write the record."""
    if len(sys.argv) == 3 and sys.argv[1] == "--system":
        print(json.dumps(one_system(sys.argv[2])))
        return
    if sys.argv[1:] == ["--add", "espeak"]:
        record = json.loads(RECORD.read_text(encoding="utf-8"))
        record["systems"]["espeak"] = espeak_system()
        RECORD.write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
        print(json.dumps(record["systems"]["espeak"], indent=1))
        return
    record: dict = {
        "made": time.strftime("%Y-%m-%d"),
        "machine": {
            "platform": platform.platform(),
            "processor": platform.processor(),
            "cpus": os.cpu_count(),
            "chip": subprocess.run(
                ["sysctl", "-n", "machdep.cpu.brand_string"],
                capture_output=True,
                text=True,
            ).stdout.strip()
            if sys.platform == "darwin"
            else "",
            "python": platform.python_version(),
        },
        "versions": {
            p: metadata.version(p) for p in ("kokoro-onnx", "piper-tts", "onnxruntime")
        },
        "repeats": REPEATS,
        "load_average_before": [round(v, 2) for v in os.getloadavg()],
        "systems": {},
    }
    for system in ("kokoro", "piper"):
        done = subprocess.run(
            [sys.executable, __file__, "--system", system],
            capture_output=True,
            text=True,
            check=True,
        )
        record["systems"][system] = json.loads(done.stdout.strip().splitlines()[-1])
    record["load_average_after"] = [round(v, 2) for v in os.getloadavg()]
    RECORD.write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(record, indent=1))


if __name__ == "__main__":
    main()
