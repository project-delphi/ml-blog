// speckit.js: the arithmetic of the lab of Part 2, "From a waveform to a picture". No page,
// no drawing: check_spec.mjs runs these functions under node against the Python reference.
//
// The framing convention, the same as python/hmspeak/stft.py: no centring and no padding at
// either end. Frame l holds samples l*hop .. l*hop + win - 1, and a frame that would run past
// the last sample is not made.

import { frameCount, hann, powerSpectrum, melFilterbank, melPool, hzToMel, melToHz, clamp } from "./speakmath.js";

export const WINDOWS = [128, 256, 512, 1024, 2048]; // samples; the FFT has the same length
export const HOP_DIVS = [8, 4, 2, 1]; // hop = window / this
export const N_MELS = 80;

// What comes out of the framing: how many frames, how many bins, what is left over.
export function shape(samples, win, hop, nfft = win, bands = "linear") {
  const frames = frameCount(samples, win, hop);
  const bins = Math.floor(nfft / 2) + 1;
  const covered = frames ? win + (frames - 1) * hop : 0;
  return { frames, bins, columns: bands === "mel" ? N_MELS : bins, covered, left: samples - covered };
}

// The frame whose middle is nearest to sample `at`.
export const frameNear = (at, win, hop, frames) => clamp(Math.round((at - win / 2) / hop), 0, Math.max(0, frames - 1));

// The power of every frame, in linear bins or pooled into mel bands. Rows are frames.
export function analyse(x, win, hop, bands, fs) {
  const count = frameCount(x.length, win, hop);
  const w = hann(win);
  const frame = new Float64Array(win);
  const bank = bands === "mel" ? melFilterbank(N_MELS, win, fs) : null;
  const rows = [];
  let max = 0;
  for (let l = 0; l < count; l++) {
    for (let n = 0; n < win; n++) frame[n] = x[l * hop + n] * w[n];
    const p = powerSpectrum(frame, win);
    const row = bank ? melPool(p, bank) : p;
    for (let k = 0; k < row.length; k++) if (row[k] > max) max = row[k];
    rows.push(row);
  }
  return { rows, max };
}

// How many of the mel bands hold no FFT bin at all. With a short frame the bins are further
// apart than the lowest triangles are wide, and such a band is zero whatever the sound is.
export const emptyBands = (win, fs) => melFilterbank(N_MELS, win, fs).filter((row) => row.every((v) => v === 0)).length;

// Power in decibels under a reference, and never below the floor.
export const toDb = (p, ref, floor) => Math.max(floor, 10 * Math.log10(Math.max(p, 1e-30) / ref));

export const binHz = (k, nfft, fs) => (k * fs) / nfft;

// The centre frequency of every mel band: equal steps in mels between 0 and fs / 2.
export function melCentres(nMels, fs, fmin = 0, fmax = fs / 2) {
  const m0 = hzToMel(fmin);
  const m1 = hzToMel(fmax);
  return Array.from({ length: nMels }, (_, j) => melToHz(m0 + ((m1 - m0) * (j + 1)) / (nMels + 1)));
}

// How far apart two steady tones must be to show as two peaks: two bins of a Hann window of
// this length, which is the distance from the top of its peak to its first zero.
export const resolutionHz = (win, fs) => (2 * fs) / win;

// The largest column of one row, and where it is.
export function loudest(row, bands, nfft, fs) {
  let k = 0;
  for (let i = 1; i < row.length; i++) if (row[i] > row[k]) k = i;
  return { index: k, hz: bands === "mel" ? melCentres(N_MELS, fs)[k] : binHz(k, nfft, fs), power: row[k] };
}

// A dark-to-light colour ramp for the picture: t = 0 is the floor, t = 1 the loudest cell.
const STOPS = [
  [0, 0, 4],
  [59, 15, 112],
  [140, 41, 129],
  [222, 73, 104],
  [254, 159, 109],
  [252, 253, 191],
];
export function ramp(t) {
  const u = clamp(t, 0, 1) * (STOPS.length - 1);
  const i = Math.min(STOPS.length - 2, Math.floor(u));
  const f = u - i;
  return STOPS[i].map((c, j) => Math.round(c + f * (STOPS[i + 1][j] - c)));
}
