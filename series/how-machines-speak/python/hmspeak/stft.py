"""From a waveform to a log-mel spectrogram, one transparent step at a time.

Conventions, the same in every part and in the labs' JavaScript:

- No centring and no padding at the ends. A frame is kept only if it fits entirely
  inside the signal, so there are ``1 + (T - win) // hop`` frames.
- The window is a periodic Hann window (``scipy.signal.get_window("hann", win)``).
- A frame shorter than the FFT length is padded with zeros on the right.
- Frames are rows: a spectrogram has shape (frames, bins).
- The mel scale is the HTK formula, ``2595 log10(1 + f / 700)``, and a filter is a
  triangle of height 1.
"""

from __future__ import annotations

import numpy as np


def frame_count(samples: int, win: int, hop: int) -> int:
    """How many whole frames of ``win`` samples fit, stepping ``hop`` samples."""
    return 0 if samples < win else 1 + (samples - win) // hop


def hann(win: int) -> np.ndarray:
    """A periodic Hann window: ``0.5 - 0.5 cos(2 pi n / win)``."""
    n = np.arange(win)
    return 0.5 - 0.5 * np.cos(2 * np.pi * n / win)


def dft_bin(x: np.ndarray, k: int) -> complex:
    """One bin of the discrete Fourier transform, written as the sum it is.

    ``X[k] = sum over n of x[n] * exp(-2 pi i k n / N)``.
    """
    n = np.arange(len(x))
    return complex(np.sum(x * np.exp(-2j * np.pi * k * n / len(x))))


def frames(y: np.ndarray, win: int, hop: int) -> np.ndarray:
    """Cut a signal into overlapping frames, shape (frames, win)."""
    count = frame_count(len(y), win, hop)
    starts = hop * np.arange(count)
    return y[starts[:, None] + np.arange(win)[None, :]]


def power_spectrogram(
    y: np.ndarray, win: int, hop: int, n_fft: int | None = None
) -> np.ndarray:
    """Squared magnitudes of the windowed frames, shape (frames, n_fft // 2 + 1)."""
    n_fft = n_fft or win
    if n_fft < win:
        raise ValueError("the FFT length must be at least the window length")
    spectra = np.fft.rfft(frames(y, win, hop) * hann(win), n=n_fft, axis=1)
    return np.abs(spectra) ** 2


def bin_hz(n_fft: int, fs: int) -> np.ndarray:
    """The frequency of every one-sided bin: ``k * fs / n_fft``."""
    return np.arange(n_fft // 2 + 1) * fs / n_fft


def hz_to_mel(f: np.ndarray | float) -> np.ndarray | float:
    """Hertz to mels (HTK formula)."""
    return 2595.0 * np.log10(1.0 + np.asarray(f, dtype=np.float64) / 700.0)


def mel_to_hz(m: np.ndarray | float) -> np.ndarray | float:
    """Mels back to hertz."""
    return 700.0 * (10.0 ** (np.asarray(m, dtype=np.float64) / 2595.0) - 1.0)


def mel_filterbank(
    n_mels: int, n_fft: int, fs: int, fmin: float = 0.0, fmax: float | None = None
) -> np.ndarray:
    """Triangular filters equally spaced in mels, shape (n_mels, n_fft // 2 + 1).

    Filter ``j`` rises from centre ``j - 1`` to centre ``j`` and falls to centre
    ``j + 1``, where the ``n_mels + 2`` centres are equally spaced on the mel scale
    between ``fmin`` and ``fmax``.

    When the bins are further apart than a low triangle is wide, no bin falls inside
    it and that filter is all zeros: see :func:`empty_filters`.
    """
    fmax = fs / 2 if fmax is None else fmax
    centres = mel_to_hz(np.linspace(hz_to_mel(fmin), hz_to_mel(fmax), n_mels + 2))
    f = bin_hz(n_fft, fs)
    bank = np.zeros((n_mels, len(f)))
    for j in range(n_mels):
        lo, mid, hi = centres[j], centres[j + 1], centres[j + 2]
        rise = (f - lo) / (mid - lo)
        fall = (hi - f) / (hi - mid)
        bank[j] = np.clip(np.minimum(rise, fall), 0.0, None)
    return bank


def empty_filters(bank: np.ndarray) -> int:
    """How many filters of a bank hold no bin, and so are zero whatever the sound is.

    At 22,050 samples a second, 16 of 80 mel filters are empty for an FFT of 128
    samples, 4 for 256, and none from 512 up.
    """
    return int(np.count_nonzero(bank.sum(axis=1) == 0))


def mel_spectrogram(power: np.ndarray, bank: np.ndarray) -> np.ndarray:
    """Pool a power spectrogram into mel bands: (frames, bins) @ (bins, mels)."""
    return power @ bank.T


def to_db(power: np.ndarray, floor_db: float = -80.0) -> np.ndarray:
    """Power in decibels relative to the largest value, cut off at ``floor_db``."""
    ref = float(power.max())
    if ref <= 0:
        return np.full_like(power, floor_db, dtype=np.float64)
    with np.errstate(divide="ignore"):
        out = 10.0 * np.log10(power / ref)
    return np.maximum(out, floor_db)


def f0_autocorrelation(
    frame: np.ndarray, fs: int, fmin: float = 70.0, fmax: float = 400.0
) -> tuple[float, float]:
    """Estimate the pitch of one frame from its autocorrelation.

    Returns ``(f0 in Hz, strength)``. The search runs over whole lags from ``fs / fmax``
    to ``fs / fmin``, and a best lag at either end of that range counts as no pitch, so
    the pitches it can return lie strictly inside the range: about 90.7 to 393.8 Hz for
    90 to 400 Hz at 22,050 samples a second.

    The strength is the autocorrelation at the best lag over the one at lag 0. It is
    near 0 for noise and high for a steady voiced sound, but it is not 1: fewer samples
    overlap at a long lag, so a low voice scores less than a high one (about 0.7 at
    91 Hz and 0.9 at 200 Hz in a 40 ms frame). Callers treat a frame as unvoiced when
    the strength is low.
    """
    x = frame.astype(np.float64) - float(np.mean(frame))
    if not np.any(x):
        return 0.0, 0.0
    ac = np.correlate(x, x, mode="full")[len(x) - 1 :]
    lo, hi = int(fs / fmax), min(int(fs / fmin), len(x) - 1)
    lag = lo + int(np.argmax(ac[lo:hi]))
    if lag in (lo, hi - 1):
        # the best match sits on the edge of the search range: no cycle was found
        return 0.0, 0.0
    return fs / lag, float(ac[lag] / ac[0])


def frame_near(at: int, win: int, hop: int, count: int) -> int:
    """The index of the frame whose middle is nearest to sample ``at``."""
    return int(np.clip(np.floor((at - win / 2) / hop + 0.5), 0, max(0, count - 1)))


def mel_twin(power: np.ndarray, bank: np.ndarray) -> np.ndarray:
    """A different, non-negative power spectrum with the same mel values.

    Solves ``bank @ q = bank @ power`` for ``q >= 0`` by non-negative least squares.
    The answer has at most ``n_mels`` bins that are not zero, so it looks nothing like
    the spectrum it was made from, yet the filter bank cannot tell the two apart.
    """
    from scipy.optimize import nnls

    twin, _ = nnls(bank, bank @ power, maxiter=20 * bank.shape[1])
    return twin


def band_weights(bank: np.ndarray, band: int) -> list[tuple[int, float]]:
    """The bins that one mel filter listens to, with their weights."""
    return [(int(k), float(bank[band, k])) for k in np.flatnonzero(bank[band])]
