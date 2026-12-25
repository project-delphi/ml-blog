// listenkit.js: the arithmetic of Part 9's lab, with no page in it, so that node can check it
// (check_listen.mjs) against the same sums in Python (hmspeak/listen.py).
//
// Two halves. The listening test: a seeded order with a coin for which clip is called A,
// gains that bring two clips to one level without clipping, and a tally that keeps ties,
// skips and the control pair apart. The statistics: shares with and without ties, the exact
// sign test, the Wilson interval, the correction for votes that come in groups, the word
// error rate and the expected score behind an Elo table.

import { mulberry32 } from "./speakmath.js";
export { words, editCounts, wer } from "./datakit.js";

export const Z95 = 1.959963984540054; // 95% of a normal curve lies within this many SDs
export const TARGET_RMS = 0.07; // the level both clips are brought to, as a share of full scale
export const CEILING = 0.98; // no sample may pass this after the gain

// ------------------------------------------------------------------------- the listening test
// A seeded order for `n` pairs: a shuffle (Fisher–Yates) and, for each pair, a coin that says
// whether the pair's first clip is played as A (false) or as B (true).
export function order(n, seed) {
  const rand = mulberry32(seed);
  const idx = Array.from({ length: n }, (_, i) => i);
  for (let i = n - 1; i > 0; i--) {
    const j = Math.floor(rand() * (i + 1));
    [idx[i], idx[j]] = [idx[j], idx[i]];
  }
  return idx.map((pair) => ({ pair, flipped: rand() < 0.5 }));
}

export function level(samples) {
  let sum = 0;
  let peak = 0;
  for (let i = 0; i < samples.length; i++) {
    const v = samples[i];
    sum += v * v;
    if (Math.abs(v) > peak) peak = Math.abs(v);
  }
  return { rms: samples.length ? Math.sqrt(sum / samples.length) : 0, peak };
}

// Gains that give every clip the same RMS level. If any clip would pass the ceiling, all the
// gains come down together by the same factor, so the clips stay matched and nothing clips.
//   clips: [{rms, peak}]  ->  {gains: [...], limited: was the common level lowered}
export function matchGains(clips, target = TARGET_RMS, ceiling = CEILING) {
  const raw = clips.map((c) => (c.rms > 0 ? target / c.rms : 1));
  const room = Math.min(1, ...clips.map((c, i) => (c.peak > 0 ? ceiling / (c.peak * raw[i]) : 1)));
  return { gains: raw.map((g) => g * room), limited: room < 1 };
}

// A vote is {kind: "systems" | "control", first, second, flipped, choice}, where `first` and
// `second` name the pair's two clips and choice is "A", "B", "none" or "skip". The winner of
// a vote is the name behind the letter the listener chose.
export const winner = (v) => (v.choice === "A" ? (v.flipped ? v.second : v.first) : v.choice === "B" ? (v.flipped ? v.first : v.second) : null);

// Count the votes of one kind: wins by name, ties and skips. Skips are never in a denominator.
export function tally(votes, kind) {
  const out = { wins: {}, ties: 0, skips: 0, decided: 0, judged: 0 };
  for (const v of votes) {
    if (v.kind !== kind) continue;
    out.wins[v.first] ??= 0;
    out.wins[v.second] ??= 0;
    if (v.choice === "skip") out.skips++;
    else if (v.choice === "none") out.ties++;
    else out.wins[winner(v)]++;
  }
  out.decided = Object.values(out.wins).reduce((a, b) => a + b, 0);
  out.judged = out.decided + out.ties;
  return out;
}

// --------------------------------------------------------------------------- the statistics
// Three ways to turn a wins, b losses and t ties into one share for A.
export function shares(a, b, t) {
  const decided = a + b;
  const all = decided + t;
  return {
    decided: decided ? a / decided : NaN, // ties left out
    all: all ? a / all : NaN, // ties in the denominator, counted against A
    half: all ? (a + t / 2) / all : NaN, // each tie is half a win for each side
  };
}

function logChoose(n, k) {
  let s = 0;
  for (let i = 1; i <= k; i++) s += Math.log(n - k + i) - Math.log(i);
  return s;
}

// The chance of exactly k heads in n fair tosses.
export const fairChance = (n, k) => Math.exp(logChoose(n, k) - n * Math.LN2);

// The exact sign test on the decided votes. If the two systems were equally liked, each
// decided vote would be a fair coin. The two-sided p-value is the chance that a fair coin
// gives a split at least as lopsided as the one seen, in either direction.
export function signTest(a, b) {
  const n = a + b;
  if (n === 0) return 1;
  const hi = Math.max(a, b);
  let tail = 0;
  for (let k = hi; k <= n; k++) tail += fairChance(n, k);
  return Math.min(1, 2 * tail);
}

// The Wilson interval for a share p̂ seen in n votes. n need not be whole: the grouped
// interval below uses the same formula with fewer, "effective" votes.
export function wilson(share, n, z = Z95) {
  if (!(n > 0) || !Number.isFinite(share)) return [0, 1];
  const z2 = z * z;
  const mid = share + z2 / (2 * n);
  const half = z * Math.sqrt((share * (1 - share)) / n + z2 / (4 * n * n));
  return [Math.max(0, (mid - half) / (1 + z2 / n)), Math.min(1, (mid + half) / (1 + z2 / n))];
}

// Votes come in groups: one listener casts several, and they agree with each other more than
// with a stranger's. With m votes from each listener and a likeness rho between two votes of
// the same listener, n votes carry as much information as n / (1 + (m − 1) rho) separate ones.
export function grouped(n, listeners, rho) {
  const m = listeners > 0 ? Math.max(1, n / listeners) : 1;
  const inflate = 1 + (m - 1) * rho;
  return { perListener: m, inflate, effective: n / inflate };
}

// Everything the statistics panel shows for one set of counts.
export function analyse({ a, b, ties, listeners, rho }) {
  const n = a + b;
  const sh = shares(a, b, ties);
  const g = grouped(n, Math.min(listeners, Math.max(1, n)), rho);
  const plain = wilson(sh.decided, n);
  const wide = wilson(sh.decided, g.effective);
  const clear = (iv) => n > 0 && (iv[0] > 0.5 || iv[1] < 0.5);
  return { n, all: n + ties, shares: sh, p: signTest(a, b), plain, wide, group: g, plainClear: clear(plain), wideClear: clear(wide) };
}

// ----------------------------------------------------------------------------------- ratings
// The share of the points a player rated ra is expected to take from one rated rb.
export const eloExpected = (ra, rb) => 1 / (1 + 10 ** ((rb - ra) / 400));
// The new rating after one game: score 1 for a win, 0.5 for a draw, 0 for a loss.
export const eloUpdate = (ra, rb, score, k = 32) => ra + k * (score - eloExpected(ra, rb));
