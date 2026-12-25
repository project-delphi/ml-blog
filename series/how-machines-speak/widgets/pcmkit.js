// pcmkit.js: the numbers of the lab on Part 1, "Zoom in until you can count", as pure functions.
// No DOM, so node can check them (check_pcm.mjs). pcmlab.js draws them.

import { requantise, rms, rmsError, snrDb, FULL_SCALE } from "./speakmath.js";

// The lengths that the length slider stops at, in samples, for a clip of `total` samples at
// `fs` samples a second: from 16 samples up to the whole clip.
export function lengthStops(total, fs) {
  const fixed = [16, 32, 48, 64, 128, 256, 512, Math.round(0.04 * fs), Math.round(0.12 * fs), Math.round(0.25 * fs), Math.round(0.5 * fs), fs, 2 * fs];
  return [...fixed.filter((n) => n < total), total];
}

// The stop nearest to a wanted length.
export function nearestStop(stops, length) {
  let best = 0;
  for (let i = 1; i < stops.length; i++) if (Math.abs(stops[i] - length) < Math.abs(stops[best] - length)) best = i;
  return best;
}

// Keep a selection of `length` samples inside the clip.
export function clampSelection(from, length, total) {
  const len = Math.max(1, Math.min(length, total));
  const a = Math.max(0, Math.min(Math.round(from), total - len));
  return { from: a, to: a + len };
}

// The four views that the zoom buttons jump to.
export function presets(clip) {
  const c = clip.landmarks.cycles;
  return {
    sentence: { from: 0, to: clip.samples },
    vowel: { from: clip.landmarks.vowel.from, to: clip.landmarks.vowel.to },
    cycles: { from: c.from, to: c.to },
    samples: { from: c.from, to: c.from + 48 },
  };
}

// Bytes of samples: one number per sample per channel, bits / 8 bytes each.
export const payloadBytes = (samples, bits, channels = 1) => (samples * channels * bits) / 8;

// What a selection [from, to) of the clip looks like at `bits` bits. `pcm` is the recording and
// `q` is requantise(pcm, bits). Values are on the 16-bit scale.
export function selectionStats(pcm, q, fs, from, to, bits) {
  const signal = rms(pcm, from, to);
  const error = rmsError(pcm, q, from, to);
  let peak = 0;
  for (let i = from; i < to; i++) peak = Math.max(peak, Math.abs(pcm[i]));
  return {
    count: to - from,
    startSeconds: from / fs,
    endSeconds: to / fs,
    seconds: (to - from) / fs,
    step: 2 ** (16 - bits),
    levels: 2 ** bits,
    peak,
    signalRms: signal,
    errorRms: error,
    snr: snrDb(pcm, q, from, to),
    // the rule of thumb for a full-scale sine wave: 6.02 dB per bit, plus 1.76 dB
    ruleSnr: 6.02 * bits + 1.76,
  };
}

// The first `rows` samples of a selection, as the lab's table prints them.
export function sampleRows(pcm, q, fs, from, rows) {
  const out = [];
  for (let n = from; n < Math.min(from + rows, pcm.length); n++) out.push({ n, ms: (1000 * n) / fs, value: pcm[n], float: pcm[n] / FULL_SCALE, reduced: q[n], error: q[n] - pcm[n] });
  return out;
}

export { requantise };
