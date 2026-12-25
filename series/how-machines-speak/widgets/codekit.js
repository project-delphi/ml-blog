// How Machines Learn to Speak — the arithmetic of Part 7's lab (speech as whole numbers).
//
// Pure functions, no DOM: node checks them (check_code.mjs) against hmspeak/codes.py.
// The codebooks and the logits are constructed, small enough to work by hand.

import { mulberry32 } from "./speakmath.js";

// Two codebooks of four entries each. The second is smaller: it describes what is left over.
export const BOOKS = [
  [[-0.6, -0.4], [0.5, -0.6], [-0.3, 0.6], [0.6, 0.4]],
  [[-0.2, -0.2], [0.25, -0.15], [-0.15, 0.25], [0.2, 0.2]],
];
export const START_Z = [0.4, 0.7];
export const START_LOGITS = [2, 1, 0.1];
export const CONTEXT = [2, 0, 1, 1]; // the true codes of the four frames before, constructed
export const PCM_RATE = 24000 * 16; // bits a second of 16-bit samples at 24,000 a second
export const PRESETS = {
  qwen: { fps: 12.5, books: 16, entries: 2048, name: "Qwen3-TTS 12 Hz tokenizer" },
  encodec: { fps: 75, books: 8, entries: 1024, name: "EnCodec at 6 kbps, as VALL-E uses it" },
};

const sub = (a, b) => [a[0] - b[0], a[1] - b[1]];
const add = (a, b) => [a[0] + b[0], a[1] + b[1]];
export const norm = (a) => Math.hypot(a[0], a[1]);

// The closest entry of a codebook (the first one, on a tie).
export function nearest(v, book) {
  let index = 0;
  let d2 = Infinity;
  book.forEach((e, i) => {
    const d = (v[0] - e[0]) ** 2 + (v[1] - e[1]) ** 2;
    if (d < d2 - 1e-12) { d2 = d; index = i; }
  });
  return { index, d2 };
}

// Residual vector quantisation: code the point, then code what is left, and so on.
export function rvq(z, stages = BOOKS.length) {
  let residual = [...z];
  let recon = [0, 0];
  const codes = [];
  const steps = [];
  for (let s = 0; s < stages; s++) {
    const { index } = nearest(residual, BOOKS[s]);
    const entry = BOOKS[s][index];
    const before = residual;
    residual = sub(residual, entry);
    recon = add(recon, entry);
    codes.push(index);
    steps.push({ stage: s, index, entry, before, residual, recon: [...recon], error: norm(residual) });
  }
  return { codes, steps, recon, error: norm(residual) };
}

// Bits a second: frames a second × codebooks × bits for one code.
export const bitsPerCode = (entries) => Math.log2(entries);
export const bitrate = (fps, books, entries) => fps * books * bitsPerCode(entries);

export function softmax(logits, tau = 1) {
  const m = Math.max(...logits.map((l) => l / tau));
  const e = logits.map((l) => Math.exp(l / tau - m));
  const total = e.reduce((s, v) => s + v, 0);
  return e.map((v) => v / total);
}
// The charge for giving probability p[k] to the code that was really next.
export const crossEntropy = (p, k) => -Math.log(p[k]);

export function sampleCounts(p, n, seed) {
  const rand = mulberry32(seed);
  const counts = p.map(() => 0);
  for (let i = 0; i < n; i++) {
    const u = rand();
    let acc = 0;
    let k = p.length - 1;
    for (let j = 0; j < p.length; j++) { acc += p[j]; if (u < acc) { k = j; break; } }
    counts[k]++;
  }
  return counts;
}

// Mean error over a 41 × 41 grid of the square, with one codebook and with two, and the
// number of grid points where the second code makes the error larger.
export function gridErrors() {
  let one = 0;
  let two = 0;
  let worse = 0;
  let points = 0;
  for (let i = 0; i <= 40; i++) for (let j = 0; j <= 40; j++) {
    const z = [-1 + i * 0.05, -1 + j * 0.05];
    const a = rvq(z, 1).error;
    const b = rvq(z, 2).error;
    one += a; two += b; points++;
    if (b > a + 1e-9) worse++;
  }
  return { points, one: one / points, two: two / points, worse };
}
