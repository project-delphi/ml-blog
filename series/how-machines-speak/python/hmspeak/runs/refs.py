"""Write the reference numbers that the labs' JavaScript is checked against.

    .venv-how-machines-speak/bin/python -m hmspeak.runs.refs

Each ``checks/ref/*.json`` holds values computed here with NumPy. The node checks
(``widgets/check_*.mjs``) compute the same values with the labs' own code and compare.
"""

from __future__ import annotations

import json

import numpy as np

from hmspeak import audio as A
from hmspeak import paths
from hmspeak import stft as S
from hmspeak.clip import LANDMARKS, WORDS

REF = paths.SERIES / "checks" / "ref"


def _write(name: str, data: dict) -> None:
    REF.mkdir(parents=True, exist_ok=True)
    (REF / name).write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    print(f"wrote checks/ref/{name}")


def pcm_reference() -> dict:
    """Part 1: the clip's size, and what requantising does to three stretches of it."""
    wav = A.read_wav(paths.CLIP)
    fs = wav.fs
    spans = {"clip": (0, wav.samples)}
    spans.update({k: LANDMARKS[k].samples(fs) for k in ("vowel", "hiss", "pause")})
    spans["master1"] = WORDS[0].samples(fs)
    out = {
        "fs": fs,
        "samples": wav.samples,
        "file_bytes": wav.file_bytes,
        "payload_bytes": wav.payload_bytes,
        "first16": wav.pcm[:16].tolist(),
        "spans": {k: list(v) for k, v in spans.items()},
        "bits": {},
    }
    for bits in (2, 4, 6, 8, 10, 12, 16):
        q = A.requantise(wav.pcm, bits)
        row = {"first16": q[:16].tolist(), "max": int(q.max()), "min": int(q.min())}
        for name, (a, b) in spans.items():
            snr = A.snr_db(wav.pcm[a:b], q[a:b])
            row[name] = {
                "signal_rms": A.rms(wav.pcm[a:b]),
                "error_rms": A.rms(q[a:b].astype(np.float64) - wav.pcm[a:b]),
                "snr_db": None if np.isinf(snr) else snr,
            }
        out["bits"][str(bits)] = row
    return out


def stft_reference() -> dict:
    """Part 2: frame counts, one frame's spectrum, and the mel pooling of the toy case."""
    wav = A.read_wav(paths.CLIP)
    y = A.pcm_to_float(wav.pcm)
    fs = wav.fs
    a, _ = LANDMARKS["vowel"].samples(fs)
    win, n_fft = 1024, 1024
    frame = y[a : a + win] * S.hann(win)
    power = np.abs(np.fft.rfft(frame, n_fft)) ** 2
    bank = S.mel_filterbank(80, n_fft, fs)
    toy = np.sin(2 * np.pi * 440 * np.arange(24000) / 24000)
    toy_power = S.power_spectrogram(toy, 600, 240, 600)
    toy_bank = S.mel_filterbank(80, 600, 24000)
    toy_mel = S.mel_spectrogram(toy_power, toy_bank)
    return {
        "frame_counts": [
            {"samples": t, "win": w, "hop": h, "frames": S.frame_count(t, w, h)}
            for t, w, h in [
                (24000, 600, 240),
                (24000, 1024, 256),
                (wav.samples, 1024, 256),
                (wav.samples, 256, 64),
                (599, 600, 240),
                (600, 600, 240),
            ]
        ],
        "four_samples": {
            "x": [1.0, 0.0, -1.0, 0.0],
            "abs": [
                abs(S.dft_bin(np.array([1.0, 0.0, -1.0, 0.0]), k)) for k in range(4)
            ],
        },
        "vowel_frame": {
            "start": a,
            "win": win,
            "n_fft": n_fft,
            "power_first12": power[:12].tolist(),
            "power_sum": float(power.sum()),
            "peak_bin": int(power.argmax()),
            "mel_first8": (power @ bank.T)[:8].tolist(),
            "mel_sum": float((power @ bank.T).sum()),
        },
        "toy": {
            "power_shape": list(toy_power.shape),
            "bank_shape": list(toy_bank.shape),
            "mel_shape": list(toy_mel.shape),
            "power_row0_peak_bin": int(toy_power[0].argmax()),
            "power_row0_peak": float(toy_power[0].max()),
            "mel_row0_argmax": int(toy_mel[0].argmax()),
            "mel_row0_max": float(toy_mel[0].max()),
            "bank_row_sums_first5": toy_bank.sum(axis=1)[:5].tolist(),
            "mel_centres_hz_first5": S.mel_to_hz(
                np.linspace(S.hz_to_mel(0.0), S.hz_to_mel(12000.0), 82)
            )[1:6].tolist(),
        },
    }


def main() -> None:
    """Write every reference file."""
    _write("pcm.json", pcm_reference())
    _write("stft.json", stft_reference())


if __name__ == "__main__":
    main()
