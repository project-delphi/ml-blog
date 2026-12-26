"""Reading, writing and requantising 16-bit PCM audio, with nothing hidden.

A WAV file here is mono, signed 16-bit PCM: one whole number from -32768 to 32767 for
every sample. Floating-point samples are those numbers divided by 32768, so they lie in
[-1, 1).
"""

from __future__ import annotations

import hashlib
import wave
from dataclasses import dataclass
from pathlib import Path

import numpy as np

FULL_SCALE = 32768  # 2**15: the size of the negative half of a signed 16-bit number


@dataclass(frozen=True)
class Wav:
    """One decoded WAV file."""

    pcm: np.ndarray  # int16, shape (T,)
    fs: int  # samples per second
    channels: int
    bits: int
    file_bytes: int

    @property
    def samples(self) -> int:
        """The number of samples, T."""
        return int(self.pcm.shape[0])

    @property
    def seconds(self) -> float:
        """The duration, T / fs."""
        return self.samples / self.fs

    @property
    def payload_bytes(self) -> int:
        """The bytes that hold samples: T x channels x bytes per sample."""
        return self.samples * self.channels * self.bits // 8

    @property
    def header_bytes(self) -> int:
        """What the file holds besides samples."""
        return self.file_bytes - self.payload_bytes


def read_wav(path: Path | str) -> Wav:
    """Decode a mono 16-bit PCM WAV file into whole numbers."""
    path = Path(path)
    with wave.open(str(path), "rb") as w:
        if w.getsampwidth() != 2 or w.getnchannels() != 1:
            raise ValueError(f"{path.name}: expected mono 16-bit PCM")
        pcm = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2")
        return Wav(pcm, w.getframerate(), 1, 16, path.stat().st_size)


def write_wav(path: Path | str, pcm: np.ndarray, fs: int) -> None:
    """Write whole-number samples as a mono 16-bit PCM WAV file."""
    if pcm.dtype != np.int16:
        raise TypeError("write_wav takes int16 samples; convert with float_to_pcm")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(fs)
        w.writeframes(pcm.astype("<i2").tobytes())


def pcm_to_float(pcm: np.ndarray) -> np.ndarray:
    """Map signed 16-bit numbers onto [-1, 1): divide by 32768."""
    return pcm.astype(np.float64) / FULL_SCALE


def float_to_pcm(x: np.ndarray) -> np.ndarray:
    """Map [-1, 1) back onto signed 16-bit numbers, clipping what does not fit."""
    return np.clip(np.round(x * FULL_SCALE), -FULL_SCALE, FULL_SCALE - 1).astype(
        np.int16
    )


def requantise(pcm: np.ndarray, bits: int) -> np.ndarray:
    """Keep only ``bits`` bits per sample, on the same 16-bit scale.

    The step between neighbouring levels is 2**(16 - bits). Each sample moves to the
    nearest level, and a level that would not fit a signed ``bits``-bit number is
    clipped to the largest one that does.
    """
    if not 1 <= bits <= 16:
        raise ValueError("bits must be between 1 and 16")
    step = 2 ** (16 - bits)
    levels = np.floor(pcm.astype(np.int64) / step + 0.5)
    levels = np.clip(levels, -(2 ** (bits - 1)), 2 ** (bits - 1) - 1)
    return (levels * step).astype(np.int16)


def rms(x: np.ndarray) -> float:
    """Root mean square: the square root of the average squared value."""
    return float(np.sqrt(np.mean(np.square(x.astype(np.float64)))))


def db(ratio: float) -> float:
    """An amplitude ratio in decibels: 20 log10."""
    return float(20 * np.log10(ratio)) if ratio > 0 else float("-inf")


def snr_db(clean: np.ndarray, changed: np.ndarray) -> float:
    """Signal-to-noise ratio in decibels: the RMS of the signal over the RMS of the error."""
    error = changed.astype(np.float64) - clean.astype(np.float64)
    noise = rms(error)
    return float("inf") if noise == 0 else db(rms(clean) / noise)


def sha256(path: Path | str) -> str:
    """The SHA-256 of a file's bytes, as hex."""
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()
