// nkit.js: the maths of the "As n grows" labs, one spec per page, as pure functions.
// No DOM, so node can check every number a lab shows (check_nlab.mjs). nlab.js draws a spec.
//
// A spec is
//   { title, note,
//     n: { label, max, value },                       the number of tosses, on a log slider
//     params: [{ key, label, min, max, step, value, fmt }],
//     panels: [{ kind: "log" | "prob" | "lin", label, series: [{ label, colour, f, dash }],
//                paths, hline }],
//     tiles: [{ label, value: (n, P) => string, limit: (P) => string }] }
// A series' f(n, P) gives the value after n tosses for the settings P. On a "log" panel it
// gives the natural log of the value, so 10^-300 and 10^800 both fit; -Infinity means 0.

import { coinGrowth, criticalFraction, kellyFraction, growthStar, fmtMultiple, logFactorial, mulberry32, growthAt, kellyAtOdds, growthAtOdds, criticalAtOdds, raceBill, fmtGoal } from "./favkit.js";

// --- numbers of tosses --------------------------------------------------------------

// The values the n slider stops at: 1 to 9, then 10, 12, 15, 20, 25, 30, 40, ... in every
// decade, so that a step of the page can name a round number and the reader can set it.
export function niceNs(max) {
  const out = [];
  for (let k = 1; k <= Math.min(9, max); k++) out.push(k);
  for (let d = 10; d <= max; d *= 10)
    for (const m of [1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 7, 8, 9]) {
      const v = Math.round(m * d);
      if (v <= max) out.push(v);
    }
  return out;
}

// The tosses at which a curve is evaluated: about 48 a decade, whole numbers, no repeats.
export function curveNs(max) {
  const out = new Set([1]);
  const steps = Math.ceil(48 * Math.log10(max));
  for (let i = 0; i <= steps; i++) out.add(Math.round(Math.pow(max, i / steps)));
  return [...out].sort((a, b) => a - b);
}

// --- the binomial tail ----------------------------------------------------------------

function logPmf(n, h, p) {
  if (p <= 0) return h === 0 ? 0 : -Infinity;
  if (p >= 1) return h === n ? 0 : -Infinity;
  return logFactorial(n) - logFactorial(h) - logFactorial(n - h) + h * Math.log(p) + (n - h) * Math.log1p(-p);
}

// log of sum_{h=from}^{to} pmf(h), summed away from the mode, so every term is smaller than
// the one before and the sum stops once the terms no longer count.
function logSumAway(n, from, to, p, dir) {
  let h = dir > 0 ? from : to;
  const last = dir > 0 ? to : from;
  const lp = logPmf(n, h, p);
  if (lp === -Infinity) return -Infinity;
  const r = p / (1 - p);
  let term = 1;
  let sum = 1;
  while (h !== last) {
    term *= dir > 0 ? ((n - h) / (h + 1)) * r : (h / (n - h + 1)) / r;
    h += dir;
    sum += term;
    if (term < 1e-17 * sum) break;
  }
  return lp + Math.log(sum);
}

// The chance that n tosses of a coin with chance p of heads give at least k heads, as
// { p, q, logp, logq } with q = 1 - p, each worked out from the small side so that a chance
// of 10^-200, or one that misses 1 by 10^-200, keeps its digits.
export function headsAtLeast(n, k, p) {
  if (k <= 0) return { p: 1, q: 0, logp: 0, logq: -Infinity };
  if (k > n) return { p: 0, q: 1, logp: -Infinity, logq: 0 };
  const mode = Math.floor((n + 1) * p);
  if (k > mode) {
    const logp = logSumAway(n, k, n, p, +1);
    return { p: Math.exp(logp), q: -Math.expm1(logp), logp, logq: Math.log(-Math.expm1(logp)) };
  }
  const logq = logSumAway(n, 0, k - 1, p, -1);
  return { p: -Math.expm1(logq), q: Math.exp(logq), logp: Math.log(-Math.expm1(logq)), logq };
}

// --- formatting -----------------------------------------------------------------------

const SUP = { "-": "⁻", 0: "⁰", 1: "¹", 2: "²", 3: "³", 4: "⁴", 5: "⁵", 6: "⁶", 7: "⁷", 8: "⁸", 9: "⁹" };
const sup = (k) => String(k).split("").map((c) => SUP[c]).join("");

// A number from its log10, as "6.5 × 10⁻²³".
function sci(d) {
  let e = Math.floor(d);
  let mant = Math.pow(10, d - e).toFixed(1);
  if (mant === "10.0") {
    mant = "1.0";
    e += 1;
  }
  return mant + " × 10" + sup(e);
}

// A chance, with two significant figures where it is small, and as "1 − 2.1 × 10⁻⁸" where it
// misses 1 by less than one in a thousand.
export function fmtChance(t) {
  if (t.p === 1 && t.q === 0) return "1";
  if (t.p === 0 && t.logp === -Infinity) return "0";
  if (t.q < 0.0005) return "1 − " + sci(t.logq / Math.LN10);
  if (t.p > 0.99) return t.p.toFixed(4);
  if (t.p >= 0.1) return t.p.toFixed(2);
  if (t.p >= 0.001) return String(Number(t.p.toPrecision(2)));
  return sci(t.logp / Math.LN10);
}

// What a dollar becomes, from the natural log: "×1.02", "×4.50", "×2,200", "×3.4 × 10⁶".
// Three significant figures below 100, so that 1.02 does not read as 1.
export function fmtMoney(logValue) {
  if (logValue === -Infinity) return "0";
  // a million and more, or less than a thousandth, in powers of ten
  if (logValue / Math.LN10 >= 6 || logValue / Math.LN10 < -3) return fmtMultiple(logValue);
  const v = Math.exp(logValue);
  return "×" + (v >= 100 ? Math.round(v).toLocaleString("en-US") : v.toPrecision(3));
}

export { fmtMultiple };

const pct = (v) => (Math.round(v * 1000) / 10).toFixed(Math.abs(v * 100 - Math.round(v * 100)) < 1e-9 ? 0 : 1) + "%";
const two = (v) => v.toFixed(2);

// --- Part 1: the coin at even money ----------------------------------------------------

// Every function from here on takes the odds o last, with even money, o = 2, as the default.
// A stake f turns h wins in n bets into z_n(h; f, o) = (1 + (o - 1)f)^h (1 - f)^(n - h). You are ahead
// of your start when the share of wins is above aheadShare(f, o), and at or above the mean when
// it is at least meanShare(f, p, o). Betting everything needs every bet to win.
export function aheadShare(f, o = 2) {
  if (f >= 1) return 1;
  if (f <= 0) return Infinity;
  return -Math.log1p(-f) / (Math.log1p((o - 1) * f) - Math.log1p(-f));
}

export function meanShare(f, p, o = 2) {
  if (f >= 1) return 1;
  if (f <= 0) return 0;
  return (Math.log1p((p * o - 1) * f) - Math.log1p(-f)) / (Math.log1p((o - 1) * f) - Math.log1p(-f));
}

// P(S_n > S_0): more than aheadShare(f, o) * n wins. All in, that is n wins out of n.
export function chanceAhead(n, f, p, o = 2) {
  if (f <= 0) return { p: 0, q: 1, logp: -Infinity, logq: 0 };
  if (f >= 1) return headsAtLeast(n, n, p);
  return headsAtLeast(n, Math.floor(aheadShare(f, o) * n + 1e-9) + 1, p);
}

// P(S_n >= E[S_n]): at least meanShare(f, p, o) * n wins.
export function chanceAtMean(n, f, p, o = 2) {
  if (f <= 0) return { p: 1, q: 0, logp: 0, logq: -Infinity };
  if (f >= 1) return headsAtLeast(n, n, p);
  return headsAtLeast(n, Math.ceil(meanShare(f, p, o) * n - 1e-9), p);
}

// The logs of the mean fortune and of the fortune of the gambler in the middle, per dollar.
export const logMean = (n, f, p, o = 2) => n * Math.log1p((p * o - 1) * f);
// All in, the middle holds o^n while more than half the crowd still has money (p^n > 1/2),
// and 0 from then on; at any other stake it is g(np) = e^(n mu(f)).
export const logMiddle = (n, f, p, o = 2) => (f >= 1 ? (n * Math.log(p) > -Math.LN2 ? n * Math.log(o) : -Infinity) : n * growthAt(f, p, o));

// The words for where a quantity goes as n grows.
const toward = (rate, up, down, flat) => (rate > 1e-12 ? up : rate < -1e-12 ? down : flat);

// What the whole world produced in 2025, its GDP, in dollars: about $117 trillion. A dollar
// that becomes more than this is a fortune that no one could pay.
export const WORLD_GDP = 1.17e14;

const P_SLIDER = { key: "p", label: "Chance of heads, p", min: 0.5, max: 0.75, step: 0.01, value: 0.6, fmt: two };
const F_SLIDER = (value, max = 1) => ({ key: "f", label: "Stake, f", min: 0, max, step: 0.01, value, fmt: pct });

export const SPECS = {
  // Part 1.1: the mean against the gambler in the middle, and the chances behind them.
  "1.1": {
    title: "As n grows: the mean, the middle, and the chances",
    note:
      "Top: what a dollar becomes after n tosses, on a log scale: the mean, [1 + (p − q)f]^n, and the gambler in the middle, (1 + f)^(pn) × (1 − f)^(qn). The money axis fits the curves up to the n that you choose, so past it they leave through the top. The dotted line, once the curves reach it, is what the whole world produced in 2025. Bottom, in the same colours: the chance that you end ahead of the dollar that you started with, and the chance that you end at or above the mean. The tosses run on a log scale.",
    n: { label: "Tosses, n", max: 10000, value: 100 },
    params: [P_SLIDER, F_SLIDER(0.1)],
    panels: [
      {
        kind: "log",
        label: "a dollar becomes",
        hline: 0,
        world: true,
        series: [
          { label: "the mean", colour: "c3", f: (n, P) => logMean(n, P.f, P.p) },
          { label: "the gambler in the middle", colour: "c1", f: (n, P) => logMiddle(n, P.f, P.p) },
        ],
      },
      {
        kind: "prob",
        label: "chance",
        series: [
          { label: "ahead of the start", colour: "c1", f: (n, P) => chanceAhead(n, P.f, P.p).p },
          { label: "at or above the mean", colour: "c3", dash: true, f: (n, P) => chanceAtMean(n, P.f, P.p).p },
        ],
      },
    ],
    tiles: [
      {
        label: "The mean, per starting dollar",
        value: (n, P) => fmtMoney(logMean(n, P.f, P.p)),
        log: (n, P) => logMean(n, P.f, P.p),
        limit: (P) => toward((2 * P.p - 1) * P.f, "grows without limit", "", "stays 1"),
      },
      {
        label: "The gambler in the middle",
        value: (n, P) => fmtMoney(logMiddle(n, P.f, P.p)),
        log: (n, P) => logMiddle(n, P.f, P.p),
        limit: (P) => (P.f >= 1 ? "is 0 from the first n with pⁿ < ½" : toward(coinGrowth(P.f, P.p), "grows without limit", "shrinks toward 0", "stays 1")),
      },
      {
        label: "Chance of ending ahead",
        value: (n, P) => fmtChance(chanceAhead(n, P.f, P.p)),
        limit: (P) => (P.f <= 0 ? "stays 0" : P.f >= 1 ? "goes to 0" : toward(P.p - aheadShare(P.f), "goes to 1", "goes to 0", "stays near ½")),
      },
      {
        label: "Chance of reaching the mean",
        value: (n, P) => fmtChance(chanceAtMean(n, P.f, P.p)),
        limit: (P) => (P.f <= 0 ? "stays 1" : "goes to 0"),
      },
    ],
  },
};

// sigma(f), the standard deviation of one log factor (Part 1.4).
export const coinSigma = (f, p, o = 2) => Math.sqrt(p * (1 - p)) * (Math.log1p((o - 1) * f) - Math.log1p(-f));

// P(|H/n - p| <= width): the share of heads lands within `width` of p.
export function chanceShareNear(n, p, width = 0.01) {
  const lo = Math.ceil(n * (p - width) - 1e-9);
  const hi = Math.floor(n * (p + width) + 1e-9);
  const a = headsAtLeast(n, lo, p);
  const b = headsAtLeast(n, hi + 1, p);
  const v = a.p - b.p;
  return { p: v, q: a.q + b.p, logp: Math.log(v), logq: Math.log(a.q + b.p) };
}

// The average steps of `count` gamblers at stake f, at the tosses xs. Gambler g tosses with
// mulberry32(seed + 7919 g), as every lab of the series does, so a stake or a coin moved on
// a slider keeps the same draws.
export function averageSteps(p, f, xs, count = 20, seed = 1961) {
  const up = Math.log1p(f);
  const down = Math.log1p(-f);
  const last = xs[xs.length - 1];
  const out = [];
  for (let g = 0; g < count; g++) {
    const rand = mulberry32(seed + 7919 * g);
    const path = [];
    let total = 0;
    let j = 0;
    for (let k = 1; k <= last; k++) {
      total += rand() < p ? up : down;
      if (k === xs[j]) {
        path.push(total / k);
        j++;
      }
    }
    out.push(path);
  }
  return out;
}

// Kelly's stake against yours on the same tosses: with h heads Kelly is ahead when
// h log((1 + f*)/(1 + f)) + (n - h) log((1 - f*)/(1 - f)) > 0.
export function chanceKellyAhead(n, f, p, o = 2) {
  const fs = kellyAtOdds(p, o);
  if (Math.abs(f - fs) < 1e-12) return { p: 0, q: 1, logp: -Infinity, logq: 0 };
  if (f >= 1) return headsAtLeast(n, 0, p); // all in, you are broke at the first loss, and Kelly never is
  const a = Math.log1p((o - 1) * fs) - Math.log1p((o - 1) * f);
  const b = Math.log1p(-fs) - Math.log1p(-f);
  const share = -b / (a - b);
  if (f < fs) return headsAtLeast(n, Math.floor(share * n + 1e-9) + 1, p);
  const t = headsAtLeast(n, Math.ceil(share * n - 1e-9), p);
  return { p: t.q, q: t.p, logp: t.logq, logq: t.logp };
}

// P(S_n < S_0): no more than aheadShare(f) * n heads.
export function chanceBehind(n, f, p, o = 2) {
  const t = chanceAhead(n, f, p, o);
  if (f <= 0) return { p: 0, q: 1, logp: -Infinity, logq: 0 };
  return { p: t.q, q: t.p, logp: t.logq, logq: t.logp };
}

// Part 1.5: the chance that your money has been down to the share x of the start at some time in
// the first n tosses, for every n up to N, as { gone, left } with left = 1 - gone. The chances of
// every number of heads go forward toss by toss, and those that fall to x are taken out. The rest
// is added up on its own, so that a chance close to 1 keeps its digits. For stakes below 1.
let downMemo = { key: "", value: null };
export function downCurve(f, p, x, N = 10000) {
  const key = [f, p, x, N].join();
  if (downMemo.key === key) return downMemo.value;
  const gone = new Float64Array(N + 1);
  const left = new Float64Array(N + 1).fill(1);
  if (f > 0) {
    const a = Math.log1p(f);
    const b = Math.log1p(-f);
    const lx = Math.log(x) + 1e-12;
    const dist = new Float64Array(N + 2);
    dist[0] = 1;
    let lo = 0;
    let hi = 0;
    let fell = 0;
    for (let n = 1; n <= N; n++) {
      // with fewer heads than this in n tosses you are at x or below
      const need = Math.max(0, Math.floor((lx - n * b) / (a - b)) + 1);
      hi += 1;
      let rest = 0;
      for (let h = hi; h >= lo; h--) {
        const chance = p * (h > 0 ? dist[h - 1] : 0) + (1 - p) * dist[h];
        if (h < need) {
          fell += chance;
          dist[h] = 0;
        } else {
          rest += chance;
          dist[h] = chance;
        }
      }
      if (need > lo) lo = need;
      if (hi < lo) hi = lo;
      while (hi > lo && dist[hi] < 1e-300) dist[hi--] = 0;
      gone[n] = fell;
      left[n] = rest;
    }
  }
  downMemo = { key, value: { gone, left } };
  return downMemo.value;
}

export function chanceDown(n, f, p, x) {
  const { gone, left } = downCurve(f, p, x);
  return { p: gone[n], q: left[n], logp: Math.log(gone[n]), logq: Math.log(left[n]) };
}

// Part 1.5: the chance that within the first n tosses the money has fallen to the share x of the
// most that you had held until then, for every n up to N, as { gone, left }. Every new high starts
// the count again, so one stretch is followed toss by toss, from a high until it reaches the next
// high or the line. By k tosses after the high only the number of heads matters. The stretches are
// then put end to end: high[m] is the chance of a new high at toss m, with no fall before it.
let fallMemo = { key: "", value: null };
export function fallCurve(f, p, x, N = 10000) {
  const key = [f, p, x, N].join();
  if (fallMemo.key === key) return fallMemo.value;
  const gone = new Float64Array(N + 1);
  const left = new Float64Array(N + 1).fill(1);
  if (f > 0) {
    const a = Math.log1p(f);
    const b = Math.log1p(-f);
    const lx = Math.log(x) + 1e-12;
    const up = []; // up[k]: the stretch ends at a new high on its toss k
    const fell = [0]; // fell[k]: it has reached the line by toss k
    const live = [1]; // live[k]: it is still going after toss k
    let dist = new Float64Array(N + 2);
    dist[0] = 1;
    let lo = 0;
    let hi = 0;
    let down = 0;
    for (let k = 1; k <= N && live[k - 1] > 1e-80; k++) {
      let rose = 0;
      let rest = 0;
      hi += 1;
      let first = -1;
      let last = -1;
      for (let h = hi; h >= lo; h--) {
        const chance = p * (h > 0 ? dist[h - 1] : 0) + (1 - p) * dist[h];
        const money = h * a + (k - h) * b;
        dist[h] = 0;
        if (money >= -1e-12) rose += chance;
        else if (money <= lx) down += chance;
        else {
          dist[h] = chance;
          rest += chance;
          if (last < 0) last = h;
          first = h;
        }
      }
      up[k] = rose;
      fell[k] = down;
      live[k] = rest;
      if (last < 0) break;
      lo = first;
      hi = last;
    }
    const K = live.length - 1;
    const high = new Float64Array(N + 1);
    const highs = new Float64Array(N + 1); // highs[m] = high[0] + ... + high[m]
    high[0] = 1;
    highs[0] = 1;
    for (let n = 1; n <= N; n++) {
      let s = 0;
      for (let k = 1; k <= Math.min(n, K); k++) s += up[k] * high[n - k];
      high[n] = s;
      highs[n] = highs[n - 1] + s;
      // a stretch older than K tosses is over: it rose, and is counted in high, or it fell
      let g = n > K ? fell[K] * highs[n - K - 1] : 0;
      let l = 0;
      for (let k = 0; k <= Math.min(n, K); k++) {
        l += live[k] * high[n - k];
        g += fell[k] * high[n - k];
      }
      gone[n] = g;
      left[n] = l;
    }
  }
  fallMemo = { key, value: { gone, left } };
  return fallMemo.value;
}

export function chanceFall(n, f, p, x) {
  const { gone, left } = fallCurve(f, p, x);
  // past this a double has lost its digits
  if (left[n] < 1e-290) return { p: 1, q: 0, logp: 0, logq: -Infinity };
  return { p: gone[n], q: left[n], logp: Math.log(gone[n]), logq: Math.log(left[n]) };
}

// --- Part 1.3: a stake moves the money, never the coin -----------------------------------

// The coin of the mean: each count's part of the mean, binom(n, h, p) z_n(h; f) / E[Z_n], is
// binom(n, h, t) with t = p(1 + f) / (1 + (p - q)f), because p(1 + f) + q(1 - f) = 1 + (p - q)f.
export const meanCoinOf = (f, p) => (p * (1 + f)) / (1 + (2 * p - 1) * f);

// After n tosses at the stake f on a coin with chance p: the chance of each count of heads h,
// which no stake moves; what h heads are worth, log z_n(h; f); and each count's part of the
// mean. m is the middle count, the same at every stake. The gamblers with `half` heads or more
// hold at least half of the mean, and `crowd` is their share of all gamblers.
export function countView(n, f, p) {
  const t = meanCoinOf(f, p);
  const chance = [];
  const part = [];
  const worth = [];
  for (let h = 0; h <= n; h++) {
    chance.push(Math.exp(logPmf(n, h, p)));
    part.push(Math.exp(logPmf(n, h, t)));
    worth.push(f >= 1 ? (h === n ? n * Math.LN2 : -Infinity) : h * Math.log1p(f) + (n - h) * Math.log1p(-f));
  }
  const m = medianHeads(n, p);
  const half = medianHeads(n, t);
  return { t, chance, part, worth, m, half, crowd: headsAtLeast(n, half, p), logMean: logMean(n, f, p), logMiddle: worth[m] };
}

// The middle's money against the stake, (1 + f)^m (1 - f)^(n - m), as a log; its top is at
// the stake 2m/n - 1, which is p - q when the middle count is np.
export const middleAt = (n, m, f) => (f >= 1 ? (m === n ? n * Math.LN2 : -Infinity) : m * Math.log1p(f) + (n - m) * Math.log1p(-f));
export const middleTop = (n, m) => Math.max(0, (2 * m) / n - 1);

// What the four tiles of the count lab read, and the line under each.
export function countTiles(n, f, p) {
  const v = countView(n, f, p);
  return {
    view: v,
    values: [`${v.m} heads`, fmtMoney(v.logMiddle), fmtMoney(v.logMean), fmtChance(v.crowd)],
    hints: [
      "the same at every stake",
      `largest at a stake of ${pct(middleTop(n, v.m))}`,
      p > 0.5 ? "largest at a stake of 100%" : "the same at every stake",
      v.half === n ? "those who throw nothing but heads" : `those with ${v.half.toLocaleString("en-US")} heads or more`,
    ],
  };
}

const fmtRate = (v) => (v < 0 ? "−" : "+") + Math.abs(v).toFixed(4);
const fmtLog = (v) => (v < 0 ? "−" : "") + (Math.abs(v) >= 10 ? Math.abs(v).toFixed(1) : Math.abs(v).toPrecision(3));

SPECS["1.2"] = {
  title: "As n grows: twenty average steps settle on the growth rate",
  note:
    "Top: the average step of twenty gamblers, each with coins of their own. The solid line is the growth rate μ(f; p), and the dashed line is the log of the mean factor, log[1 + (p − q)f], which they do not close in on. Bottom: the chance that your share of heads lies within one percentage point of p. It jumps about while n is small, because the share of heads moves in steps of 1/n. The tosses run on a log scale.",
  n: { label: "Tosses, n", max: 10000, value: 100 },
  params: [P_SLIDER, F_SLIDER(0.1, 0.6)],
  panels: [
    {
      kind: "lin",
      label: "average step after n tosses",
      paths: (P, xs) => averageSteps(P.p, P.f, xs),
      range: (P) => {
        const m = coinGrowth(P.f, P.p);
        const s = coinSigma(P.f, P.p) / Math.sqrt(10);
        return [m - 2.6 * s, Math.max(m, Math.log1p((2 * P.p - 1) * P.f)) + 2.6 * s];
      },
      hline: 0,
      series: [
        { label: "the growth rate μ(f; p)", colour: "c3", f: (n, P) => coinGrowth(P.f, P.p) },
        { label: "log of the mean factor", colour: "c2", dash: true, f: (n, P) => Math.log1p((2 * P.p - 1) * P.f) },
      ],
    },
    {
      kind: "prob",
      label: "chance",
      series: [{ label: "share of heads within one point of p", colour: "c2", f: (n, P) => chanceShareNear(n, P.p).p }],
    },
  ],
  tiles: [
    { label: "The growth rate, μ(f; p)", value: (n, P) => fmtRate(coinGrowth(P.f, P.p)), limit: () => "stays put" },
    {
      label: "Share of heads within one point of p",
      value: (n, P) => fmtChance(chanceShareNear(n, P.p)),
      limit: () => "goes to 1",
    },
    {
      label: "The middle over the mean",
      value: (n, P) => fmtMoney(logMiddle(n, P.f, P.p) - logMean(n, P.f, P.p)),
      limit: (P) => (P.f > 0 ? "shrinks toward 0" : "stays 1"),
    },
  ],
};

SPECS["1.3"] = {
  title: "As n grows: Kelly against your stake, on the same tosses",
  note:
    "Top: what a dollar becomes for the gambler in the middle, at the best stake f*(p) = p − q and at your stake, on a log scale. The money axis fits the curves up to the n that you choose, and the dotted line, once the curves reach it, is what the whole world produced in 2025. Bottom: the chance that Kelly is ahead of you after n tosses, when you both bet on the same coin, and the chance that you are ahead of your start. The tosses run on a log scale.",
  n: { label: "Tosses, n", max: 10000, value: 100 },
  params: [P_SLIDER, F_SLIDER(0.1, 0.95)],
  panels: [
    {
      kind: "log",
      label: "a dollar becomes, for the gambler in the middle",
      hline: 0,
      world: true,
      series: [
        { label: "at the best stake", colour: "c2", f: (n, P) => n * growthStar(P.p) },
        { label: "at your stake", colour: "c1", f: (n, P) => logMiddle(n, P.f, P.p) },
      ],
    },
    {
      kind: "prob",
      label: "chance",
      series: [
        { label: "Kelly is ahead of you", colour: "c2", f: (n, P) => chanceKellyAhead(n, P.f, P.p).p },
        { label: "you are ahead of your start", colour: "c1", dash: true, f: (n, P) => chanceAhead(n, P.f, P.p).p },
      ],
    },
  ],
  tiles: [
    {
      label: "Kelly's middle over yours",
      value: (n, P) => fmtMoney(n * (growthStar(P.p) - coinGrowth(P.f, P.p))),
      limit: (P) => (Math.abs(P.f - kellyFraction(P.p)) < 1e-9 ? "stays 1" : "grows without limit"),
    },
    {
      label: "Chance that Kelly is ahead of you",
      value: (n, P) => fmtChance(chanceKellyAhead(n, P.f, P.p)),
      limit: (P) => (Math.abs(P.f - kellyFraction(P.p)) < 1e-9 ? "stays 0: you are Kelly" : "goes to 1"),
    },
    {
      label: "Chance that you are ahead of your start",
      value: (n, P) => fmtChance(chanceAhead(n, P.f, P.p)),
      limit: (P) => (P.f <= 0 ? "stays 0" : P.f >= 1 ? "goes to 0" : toward(P.p - aheadShare(P.f), "goes to 1", "goes to 0", "stays near ½")),
    },
  ],
};

SPECS["1.4"] = {
  title: "As n grows: growth pulls away from luck",
  note:
    "Top: the gambler in the middle, e^(nμ), and the band of luck, e^(nμ ± σ√n), which holds about two gamblers in three, on a log scale. The dashed line is the starting dollar. The money axis fits the band up to the n that you choose, and the dotted line, once the band reaches it, is what the whole world produced in 2025. Bottom: the chance that you are behind where you started after n tosses. The tosses run on a log scale.",
  n: { label: "Tosses, n", max: 10000, value: 100 },
  params: [P_SLIDER, F_SLIDER(0.2, 0.6)],
  panels: [
    {
      kind: "log",
      label: "a dollar becomes",
      hline: 0,
      world: true,
      band: { colour: "c1", f: (n, P) => [n * coinGrowth(P.f, P.p) - coinSigma(P.f, P.p) * Math.sqrt(n), n * coinGrowth(P.f, P.p) + coinSigma(P.f, P.p) * Math.sqrt(n)] },
      series: [{ label: "the gambler in the middle", colour: "c1", f: (n, P) => logMiddle(n, P.f, P.p) }],
    },
    {
      kind: "prob",
      label: "chance",
      series: [{ label: "behind the start", colour: "c1", f: (n, P) => chanceBehind(n, P.f, P.p).p }],
    },
  ],
  tiles: [
    {
      label: "Growth and luck are level after",
      value: (n, P) => {
        const v = Math.pow(coinSigma(P.f, P.p) / coinGrowth(P.f, P.p), 2);
        return coinGrowth(P.f, P.p) > 0 ? Math.round(v).toLocaleString("en-US") + " tosses" : "never";
      },
      hint: (P) => (coinGrowth(P.f, P.p) > 0 ? "from then on growth is ahead" : "this stake does not grow"),
    },
    {
      label: "Luck over growth",
      value: (n, P) => {
        const r = (coinSigma(P.f, P.p) * Math.sqrt(n)) / Math.abs(n * coinGrowth(P.f, P.p));
        return Number.isFinite(r) ? r.toFixed(2) : "–";
      },
      limit: (P) => (Math.abs(coinGrowth(P.f, P.p)) > 1e-12 ? "shrinks toward 0" : "you don't bet, so nothing moves"),
    },
    {
      label: "Chance of being behind",
      value: (n, P) => fmtChance(chanceBehind(n, P.f, P.p)),
      limit: (P) => (P.f <= 0 ? "stays 0" : toward(coinGrowth(P.f, P.p), "goes to 0", "goes to 1", "stays near ½")),
    },
  ],
};

SPECS["1.5"] = {
  title: "As n grows: two ways to be down",
  note:
    "The chance that at some time in the first n tosses you have been down to the share x of the money that you started with, and the chance that your money has fallen to the share x of the most that you had held until then. Neither can ever go down, because what has happened has happened. The tosses run on a log scale.",
  n: { label: "Tosses, n", max: 10000, value: 100 },
  params: [P_SLIDER, F_SLIDER(0.2, 0.6), { key: "x", label: "Down to a share, x", min: 0.05, max: 0.95, step: 0.05, value: 0.5, fmt: two }],
  panels: [
    {
      kind: "prob",
      label: "chance",
      series: [
        { label: "down to x of the start", colour: "c1", f: (n, P) => chanceDown(n, P.f, P.p, P.x).p },
        { label: "down to x of the most held", colour: "c3", dash: true, f: (n, P) => chanceFall(n, P.f, P.p, P.x).p },
      ],
    },
  ],
  tiles: [
    {
      label: "Chance of having been down to x of the start",
      value: (n, P) => fmtChance(chanceDown(n, P.f, P.p, P.x)),
      limit: (P) => (P.f <= 0 ? "stays 0" : toward(coinGrowth(P.f, P.p), "rises, then levels off", "goes to 1", "goes to 1")),
    },
    {
      label: "Chance of a fall to x of the most held",
      value: (n, P) => fmtChance(chanceFall(n, P.f, P.p, P.x)),
      limit: (P) => (P.f <= 0 ? "stays 0" : "goes to 1"),
    },
  ],
};

// --- Part 2: any odds ------------------------------------------------------------------------

const PW_SLIDER = { key: "p", label: "Chance of a win, p", min: 0.05, max: 0.95, step: 0.01, value: 0.4, fmt: two };
const O_SLIDER = { key: "o", label: "Odds, o", min: 1.1, max: 10, step: 0.1, value: 3, fmt: (v) => v.toFixed(1) };
const fmtEdge = (v) => (v < 0 ? "−" : "+") + Math.abs(v).toFixed(2);
// a stake to two decimals of a percent, without trailing zeros: 10%, 6.25%
const pctBest = (v) => String(Number((v * 100).toFixed(2))) + "%";
const pct1 = (v) => (v * 100).toFixed(1) + "%";

// Where the chance of ending ahead goes: to 1 when the bet wins more often than the share of
// wins that leaves you where you started, and to 0 when it wins less often.
const aheadLimit = (P) =>
  P.f <= 0 ? "stays 0" : P.f >= 1 ? "goes to 0" : toward(P.p - aheadShare(P.f, P.o), "goes to 1", "goes to 0", "stays near ½");

SPECS["2.1"] = {
  title: "As n grows: any chance, any odds",
  note:
    "Top: what a dollar becomes after n bets, on a log scale: the mean, [1 + (po − 1)f]^n, the gambler in the middle at your stake, e^(nμ(f; p, o)), and, dashed, the gambler in the middle at the best stake, f* = (po − 1)/(o − 1). The money axis fits the curves up to the n that you choose, and the dotted line, once the curves reach it, is what the whole world produced in 2025. Bottom: the chance that you end ahead of the dollar that you started with, and the chance that you end at or above the mean. The bets run on a log scale.",
  n: { label: "Bets, n", max: 10000, value: 100 },
  params: [PW_SLIDER, O_SLIDER, F_SLIDER(0.1, 0.95)],
  panels: [
    {
      kind: "log",
      label: "a dollar becomes",
      hline: 0,
      world: true,
      series: [
        { label: "the mean", colour: "c3", f: (n, P) => logMean(n, P.f, P.p, P.o) },
        { label: "the middle, at your stake", colour: "c1", f: (n, P) => logMiddle(n, P.f, P.p, P.o) },
        { label: "the middle, at the best stake", colour: "c2", dash: true, f: (n, P) => n * growthAtOdds(P.p, P.o) },
      ],
    },
    {
      kind: "prob",
      label: "chance",
      series: [
        { label: "ahead of the start", colour: "c1", f: (n, P) => chanceAhead(n, P.f, P.p, P.o).p },
        { label: "at or above the mean", colour: "c3", dash: true, f: (n, P) => chanceAtMean(n, P.f, P.p, P.o).p },
      ],
    },
  ],
  tiles: [
    { label: "Your edge, po − 1", value: (n, P) => fmtEdge(P.p * P.o - 1), hint: (P) => (P.p * P.o > 1 ? "a good bet" : "no edge: the best stake is nothing") },
    { label: "The best stake, f*", value: (n, P) => pctBest(kellyAtOdds(P.p, P.o)), hint: () => "your edge over o − 1" },
    {
      label: "Share of wins that you need to end ahead",
      value: (n, P) => (P.f <= 0 ? "–" : P.f >= 1 ? "100%" : pct1(aheadShare(P.f, P.o))),
      hint: (P) => "the bet wins " + pct1(P.p) + " of the time",
    },
    {
      label: "The gambler in the middle",
      value: (n, P) => fmtMoney(logMiddle(n, P.f, P.p, P.o)),
      log: (n, P) => logMiddle(n, P.f, P.p, P.o),
      limit: (P) => (P.f >= 1 ? "is 0 from the first n with pⁿ < ½" : toward(growthAt(P.f, P.p, P.o), "grows without limit", "shrinks toward 0", "stays 1")),
    },
    { label: "Chance of ending ahead", value: (n, P) => fmtChance(chanceAhead(n, P.f, P.p, P.o)), limit: aheadLimit },
    {
      label: "Chance of reaching the mean",
      value: (n, P) => fmtChance(chanceAtMean(n, P.f, P.p, P.o)),
      // the mean needs a larger share of wins than p at every stake, edge or none (Jensen)
      limit: (P) => (P.f <= 0 ? "stays 1" : "goes to 0"),
    },
  ],
};

// Part 2.2: the stake as a multiple m of the best stake, to see the brink at about m = 2.
const stakeOf = (P) => Math.min(0.99, P.m * kellyAtOdds(P.p, P.o));
const withStake = (P) => ({ ...P, f: stakeOf(P) });

SPECS["2.2"] = {
  title: "As n grows: below the brink, at it, and past it",
  note:
    "The stake is a multiple m of the best stake: m = 1 is the best stake, and m = 2 is twice it. Top: what a dollar becomes after n bets, on a log scale: the mean, the gambler in the middle at your stake, and, dashed, the gambler in the middle at the best stake. The money axis fits the curves up to the n that you choose, and the dotted line, once the curves reach it, is what the whole world produced in 2025. Bottom: the chance that you end ahead of the dollar that you started with. The bets run on a log scale.",
  n: { label: "Bets, n", max: 10000, value: 100 },
  params: [
    { ...PW_SLIDER, value: 0.6 },
    { ...O_SLIDER, value: 2 },
    { key: "m", label: "Stake, as a multiple of the best stake", min: 0, max: 3, step: 0.05, value: 2, fmt: (v) => v.toFixed(2) + " × f*" },
  ],
  panels: [
    {
      kind: "log",
      label: "a dollar becomes",
      hline: 0,
      world: true,
      series: [
        { label: "the mean", colour: "c3", f: (n, P) => logMean(n, stakeOf(P), P.p, P.o) },
        { label: "the middle, at your stake", colour: "c1", f: (n, P) => logMiddle(n, stakeOf(P), P.p, P.o) },
        { label: "the middle, at the best stake", colour: "c2", dash: true, f: (n, P) => n * growthAtOdds(P.p, P.o) },
      ],
    },
    {
      kind: "prob",
      label: "chance",
      series: [{ label: "ahead of the start", colour: "c1", f: (n, P) => chanceAhead(n, stakeOf(P), P.p, P.o).p }],
    },
  ],
  tiles: [
    {
      label: "Your stake, f",
      value: (n, P) => pctBest(stakeOf(P)),
      hint: (P) => (kellyAtOdds(P.p, P.o) > 0 ? "the best stake is " + pctBest(kellyAtOdds(P.p, P.o)) : "no edge: the best stake is nothing"),
    },
    {
      label: "The brink, f_c",
      value: (n, P) => (kellyAtOdds(P.p, P.o) > 0 ? pct1(criticalAtOdds(P.p, P.o)) : "–"),
      hint: (P) => (kellyAtOdds(P.p, P.o) > 0 ? (criticalAtOdds(P.p, P.o) / kellyAtOdds(P.p, P.o)).toFixed(2) + " times the best stake" : ""),
    },
    { label: "Gain, (po − 1)f", value: (n, P) => ((P.p * P.o - 1) * stakeOf(P)).toFixed(4), hint: () => "per bet" },
    {
      label: "Drag, gain − μ(f; p, o)",
      value: (n, P) => ((P.p * P.o - 1) * stakeOf(P) - growthAt(stakeOf(P), P.p, P.o)).toFixed(4),
      hint: (P) => "so the growth rate is " + fmtRate(growthAt(stakeOf(P), P.p, P.o)),
    },
    {
      label: "The gambler in the middle",
      value: (n, P) => fmtMoney(logMiddle(n, stakeOf(P), P.p, P.o)),
      log: (n, P) => logMiddle(n, stakeOf(P), P.p, P.o),
      limit: (P) => toward(growthAt(stakeOf(P), P.p, P.o), "grows without limit", "shrinks toward 0", "stays 1"),
    },
    { label: "Chance of ending ahead", value: (n, P) => fmtChance(chanceAhead(n, stakeOf(P), P.p, P.o)), limit: (P) => aheadLimit(withStake(P)) },
  ],
};

// Part 2.3: two coins tossed in turn, coin 1 on tosses 1, 3, 5, ... and coin 2 on tosses
// 2, 4, 6, ..., each at even money with a stake of its own. After n tosses coin 1 has had
// m1 = ceil(n/2) of them and coin 2 m2 = floor(n/2). With A wins on coin 1 and B on coin 2
// the log of your multiple is A a1 + (m1 - A) b1 + B a2 + (m2 - B) b2, with a = log(1 + f)
// and b = log(1 - f). The number of wins A + B is not binomial, so the chance of ending ahead
// is a sum over A of P(A) P(B above the line that A leaves), worked out in logs.
const lae = (x, y) => (x === -Infinity ? y : y === -Infinity ? x : Math.max(x, y) + Math.log1p(Math.exp(-Math.abs(x - y))));
function lse(arr) {
  let m = -Infinity;
  for (const v of arr) if (v > m) m = v;
  if (m === -Infinity) return -Infinity;
  let t = 0;
  for (const v of arr) t += Math.exp(v - m);
  return m + Math.log(t);
}
const tosses = (n) => [Math.ceil(n / 2), Math.floor(n / 2)];

export function twoCoinAhead(n, p1, f1, p2, f2) {
  const [m1, m2] = tosses(n);
  if (f1 <= 0 && f2 <= 0) return { p: 0, q: 1, logp: -Infinity, logq: 0 };
  if (f2 <= 0 || m2 === 0) return chanceAhead(m1, f1, p1);
  if (f1 <= 0) return chanceAhead(m2, f2, p2);
  const a1 = Math.log1p(f1);
  const b1 = Math.log1p(-f1);
  const a2 = Math.log1p(f2);
  const b2 = Math.log1p(-f2);
  const surv = new Array(m2 + 2).fill(-Infinity); // log P(B >= k)
  const cdf = new Array(m2 + 1).fill(-Infinity); // log P(B <= k)
  for (let k = m2; k >= 0; k--) surv[k] = lae(surv[k + 1], logPmf(m2, k, p2));
  for (let k = 0; k <= m2; k++) cdf[k] = lae(k > 0 ? cdf[k - 1] : -Infinity, logPmf(m2, k, p2));
  const up = [];
  const down = [];
  for (let A = 0; A <= m1; A++) {
    const la = logPmf(m1, A, p1);
    const t = -(A * a1 + (m1 - A) * b1 + m2 * b2) / (a2 - b2); // ahead when B > t
    const k = Math.floor(t + 1e-9) + 1;
    up.push(la + (k <= 0 ? 0 : k > m2 ? -Infinity : surv[k]));
    down.push(la + (k <= 0 ? -Infinity : k > m2 ? 0 : cdf[k - 1]));
  }
  const logp = lse(up);
  const logq = lse(down);
  return { p: Math.exp(logp), q: Math.exp(logq), logp, logq };
}

const fmtRate5 = (v) => (Math.abs(v) < 5e-6 ? "0" : (v < 0 ? "−" : "+") + Math.abs(v).toFixed(5));
const twoMu = (P) => [coinGrowth(P.f1, P.p1), coinGrowth(P.f2, P.p2)];
const twoMiddle = (n, P) => {
  const [m1, m2] = tosses(n);
  const [u1, u2] = twoMu(P);
  return m1 * u1 + m2 * u2;
};
const twoMean = (n, P) => {
  const [m1, m2] = tosses(n);
  return m1 * Math.log1p((2 * P.p1 - 1) * P.f1) + m2 * Math.log1p((2 * P.p2 - 1) * P.f2);
};
const twoBest = (n, P) => {
  const [m1, m2] = tosses(n);
  return m1 * growthStar(P.p1) * (P.p1 > 0.5) + m2 * growthStar(P.p2) * (P.p2 > 0.5);
};
const coinSlider = (i, value) => ({ key: "p" + i, label: `Coin ${i}: chance of heads, p${i === 1 ? "₁" : "₂"}`, min: 0.05, max: 0.95, step: 0.01, value, fmt: two });
const stakeSlider = (i, value) => ({ key: "f" + i, label: `Coin ${i}: stake, f${i === 1 ? "₁" : "₂"}`, min: 0, max: 0.95, step: 0.01, value, fmt: pct });

SPECS["2.3"] = {
  title: "As n grows: two coins in turn, a stake for each",
  note:
    "Coin 1 is tossed first, then coin 2, then coin 1 again, and so on, both at even money. Top: what a dollar becomes after n tosses, on a log scale: the mean, the gambler in the middle at your two stakes, who wins a share p₁ of coin 1's tosses and p₂ of coin 2's, and, dashed, the gambler in the middle at each coin's best stake. The money axis fits the curves up to the n that you choose, and the dotted line, once the curves reach it, is what the whole world produced in 2025. Bottom: the chance that you end ahead of the dollar that you started with. The tosses run on a log scale.",
  n: { label: "Tosses, n", max: 10000, value: 200 },
  params: [coinSlider(1, 0.6), stakeSlider(1, 0.2), coinSlider(2, 0.45), stakeSlider(2, 0)],
  panels: [
    {
      kind: "log",
      label: "a dollar becomes",
      hline: 0,
      world: true,
      series: [
        { label: "the mean", colour: "c3", f: twoMean },
        { label: "the middle, at your stakes", colour: "c1", f: twoMiddle },
        { label: "the middle, at the best stakes", colour: "c2", dash: true, f: twoBest },
      ],
    },
    {
      kind: "prob",
      label: "chance",
      series: [{ label: "ahead of the start", colour: "c1", f: (n, P) => twoCoinAhead(n, P.p1, P.f1, P.p2, P.f2).p }],
    },
  ],
  tiles: [
    {
      label: "Your strategy's growth rate, μ̄",
      value: (n, P) => fmtRate5((twoMu(P)[0] + twoMu(P)[1]) / 2),
      hint: (P) => "the average of " + fmtRate5(twoMu(P)[0]) + " and " + fmtRate5(twoMu(P)[1]),
    },
    {
      label: "The best stakes",
      value: (n, P) => pctBest(Math.max(0, 2 * P.p1 - 1)) + " and " + pctBest(Math.max(0, 2 * P.p2 - 1)),
      hint: () => "each coin's own edge, or nothing",
    },
    {
      label: "The mean",
      value: (n, P) => fmtMoney(twoMean(n, P)),
      log: twoMean,
      limit: (P) => toward(Math.log1p((2 * P.p1 - 1) * P.f1) + Math.log1p((2 * P.p2 - 1) * P.f2), "grows without limit", "shrinks toward 0", "stays 1"),
    },
    {
      label: "The gambler in the middle",
      value: (n, P) => fmtMoney(twoMiddle(n, P)),
      log: twoMiddle,
      limit: (P) => toward(twoMu(P)[0] + twoMu(P)[1], "grows without limit", "shrinks toward 0", "stays 1"),
    },
    {
      label: "Chance of ending ahead",
      value: (n, P) => fmtChance(twoCoinAhead(n, P.p1, P.f1, P.p2, P.f2)),
      limit: (P) => (P.f1 <= 0 && P.f2 <= 0 ? "stays 0" : toward(twoMu(P)[0] + twoMu(P)[1], "goes to 1", "goes to 0", "stays near ½")),
    },
  ],
};

// --- Part 3: the ratio to Kelly ----------------------------------------------------------
// A steady stake f against Kelly's f* = p - q on a coin at even money with p >= 1/2. After h
// heads in n tosses your money is (1 + f)^h (1 - f)^(n - h), Kelly's is (2p)^h (2q)^(n - h),
// and your ratio to Kelly is r(h) = e^(h a + (n - h) b), with a and b below. Its mean is 1 at
// every n: binom(n, h, p) r(h) = binom(n, h, s) with s = (1 + f)/2, which sums to 1. So the
// terms of the mean are the chances of a coin with chance s of heads.

const kellyEven = (p) => Math.max(0, 2 * p - 1);
// what a head and a tail do to the log of your ratio to Kelly
function ratioSteps(f, p) {
  const k = kellyEven(p);
  return { a: Math.log1p(f) - Math.log1p(k), b: f >= 1 ? -Infinity : Math.log1p(-f) - Math.log1p(-k) };
}
const isKelly = (f, p) => Math.abs(f - kellyEven(p)) < 1e-9;
export const meanCoin = (f) => (1 + f) / 2;

// The share of heads at which your ratio to Kelly is 1. Above Kelly's stake you are at or
// above Kelly with at least this share; below it, with at most this share.
export function levelShare(f, p) {
  if (isKelly(f, p)) return NaN;
  if (f >= 1) return 1;
  const { a, b } = ratioSteps(f, p);
  return -b / (a - b);
}

// P(r(N_n) >= r) when N_n counts the heads of a coin with chance `coin` (the real coin, p, or
// the coin s whose chances are the terms of the mean).
export function ratioAtLeast(n, f, p, r = 1, coin = p) {
  const lr = Math.log(r);
  if (isKelly(f, p)) return lr <= 1e-12 ? headsAtLeast(n, 0, coin) : headsAtLeast(n, n + 1, coin);
  const { a, b } = ratioSteps(f, p);
  if (f >= 1) return n * a >= lr - 1e-12 ? headsAtLeast(n, n, coin) : headsAtLeast(n, n + 1, coin);
  const t = (lr - n * b) / (a - b);
  if (a > b) return headsAtLeast(n, Math.ceil(t - 1e-9), coin);
  // fewer heads is better: at most floor(t) heads, the other side of the same tail
  const above = headsAtLeast(n, Math.floor(t + 1e-9) + 1, coin);
  return { p: above.q, q: above.p, logp: above.logq, logq: above.logp };
}

// The log of the ratio of the gambler in the middle, who throws a share p of heads. All in,
// the middle has thrown only heads while p^n > 1/2, and holds nothing from then on.
export function middleRatio(n, f, p) {
  if (isKelly(f, p)) return 0;
  const { a, b } = ratioSteps(f, p);
  if (f >= 1) return n * Math.log(p) > -Math.LN2 ? n * a : -Infinity;
  return n * (p * a + (1 - p) * b);
}

// The log of the ratio of a gambler who throws a share s = (1 + f)/2 of heads, where the
// terms of the mean are largest: a typical holder of the mean.
export function holderRatio(n, f, p) {
  const { a, b } = ratioSteps(f, p);
  const s = meanCoin(f);
  return f >= 1 ? n * a : n * (s * a + (1 - s) * b);
}

// The growth rate of your ratio, mu(f) - mu(f*).
export const ratioRate = (f, p) => (f >= 1 ? -Infinity : coinGrowth(f, p) - coinGrowth(kellyEven(p), p));

const P3_SLIDER = { ...P_SLIDER, min: 0.5, max: 0.75 };
// a share to one decimal of a percent, without a trailing ".0": 67.8%, 75%, 100%
const pctTrim = (v) => String(Number((v * 100).toFixed(1))) + "%";
const atLeastWord = (P) => (P.f > kellyEven(P.p) ? "at least" : "at most");

SPECS["3.3"] = {
  title: "As n grows: who holds the mean of your ratio to Kelly",
  note:
    "Your ratio to Kelly at a steady stake f, on a coin at even money. Top, on a log scale: the mean of the ratio, which is 1 at every n; the gambler in the middle of the crowd, who throws a share p of heads; and, dashed, a gambler who throws a share (1 + f)/2 of heads, the chance of the coin of the ratio's mean, where most of the mean sits. Bottom: the share of the crowd that holds at least as much as Kelly, and, dashed, the share of the mean that those gamblers hold. The tosses run on a log scale.",
  n: { label: "Tosses, n", max: 10000, value: 100 },
  params: [P3_SLIDER, F_SLIDER(0.5)],
  panels: [
    {
      kind: "log",
      label: "ratio to Kelly",
      hline: 0,
      series: [
        { label: "the mean", colour: "c3", f: () => 0 },
        { label: "the gambler in the middle", colour: "c1", f: (n, P) => middleRatio(n, P.f, P.p) },
        { label: "a typical holder of the mean", colour: "c2", dash: true, f: (n, P) => holderRatio(n, P.f, P.p) },
      ],
    },
    {
      kind: "prob",
      label: "share",
      series: [
        { label: "of the crowd, at or above Kelly", colour: "c1", f: (n, P) => ratioAtLeast(n, P.f, P.p).p },
        { label: "of the mean, that they hold", colour: "c3", dash: true, f: (n, P) => ratioAtLeast(n, P.f, P.p, 1, meanCoin(P.f)).p },
      ],
    },
  ],
  tiles: [
    { label: "Kelly's stake, f*", value: (n, P) => pctBest(kellyEven(P.p)), hint: () => "the edge, p − q" },
    {
      label: "Share of heads that leaves you level with Kelly",
      value: (n, P) => (isKelly(P.f, P.p) ? "any" : pctTrim(levelShare(P.f, P.p))),
      hint: (P) =>
        isKelly(P.f, P.p)
          ? "you are Kelly"
          : `you need ${atLeastWord(P)} this share; the crowd throws about ${pctTrim(P.p)}, and the mean sits at ${pctTrim(meanCoin(P.f))}`,
    },
    { label: "Mean of your ratio to Kelly", value: () => "1", limit: () => "stays 1" },
    {
      label: "The gambler in the middle",
      value: (n, P) => fmtMoney(middleRatio(n, P.f, P.p)),
      limit: (P) => (isKelly(P.f, P.p) ? "stays 1" : P.f >= 1 ? "is 0 from the first n with pⁿ < ½" : "shrinks toward 0"),
    },
    {
      label: "Share of the crowd at or above Kelly",
      value: (n, P) => fmtChance(ratioAtLeast(n, P.f, P.p)),
      limit: (P) => (isKelly(P.f, P.p) ? "stays 1" : "goes to 0"),
    },
    {
      label: "Share of the mean that they hold",
      value: (n, P) => fmtChance(ratioAtLeast(n, P.f, P.p, 1, meanCoin(P.f))),
      limit: (P) => (isKelly(P.f, P.p) ? "stays 1" : "goes to 1"),
    },
  ],
};

// Part 3.4: a crowd that doubles the bet after every loss, on credit, and stops at the first
// win. Its money after n tosses depends only on T, the toss of the first head: $1 ahead if
// T <= n, and 2^n - 1 dollars in debt if T > n, which has the chance q^n.
const logOwed = (n) => n * Math.LN2 + Math.log1p(-Math.pow(2, -n));
const logStillLosing = (n, p) => n * Math.log1p(-p);
export const doublingMean = (n, p) => -Math.expm1(n * Math.log(2 * (1 - p)));
const chanceFromLog = (logp) => ({ p: Math.exp(logp), q: -Math.expm1(logp), logp, logq: Math.log(-Math.expm1(logp)) });
// dollars from the natural log: cents below $100, as "$0.50" and "$1,023", and powers of ten
// past a million or below a tenth of a cent
const dollars = (logValue) => {
  const v = Math.exp(logValue);
  return v >= 0.001 && v < 100 ? "$" + v.toFixed(2) : fmtMoney(logValue).replace("×", "$");
};
// a signed amount of dollars, "−$13,780", "$0.89", "$0"
function fmtSignedDollars(v) {
  if (Math.abs(v) < 0.005) return "$0";
  return (v < 0 ? "−" : "") + dollars(Math.log(Math.abs(v)));
}

SPECS["3.4"] = {
  title: "As n grows: doubling the bet on credit",
  note:
    "Every gambler bets $1 on heads at even money, doubles the bet after every loss, and stops at the first win. Top, in dollars on a log scale: what each gambler who is still losing owes, 2^n − 1; those debts shared over the whole crowd, q^n × (2^n − 1); and, dashed, the winnings shared over the whole crowd, 1 − q^n. The mean is the winnings minus the debts. The dotted line, once the debts reach it, is what the whole world produced in 2025. Bottom: the chance of still losing after n tosses, and, dashed, the chance of being $1 ahead. The tosses run on a log scale.",
  n: { label: "Tosses, n", max: 1000, value: 10 },
  params: [{ key: "p", label: "Chance of heads, p", min: 0.3, max: 0.7, step: 0.01, value: 0.5, fmt: two }],
  panels: [
    {
      kind: "log",
      label: "dollars",
      hline: 0,
      world: true,
      series: [
        { label: "each debtor owes", colour: "c1", f: (n) => logOwed(n) },
        { label: "debts over the crowd", colour: "c3", f: (n, P) => logStillLosing(n, P.p) + logOwed(n) },
        { label: "winnings over the crowd", colour: "c2", dash: true, f: (n, P) => Math.log(-Math.expm1(logStillLosing(n, P.p))) },
      ],
    },
    {
      kind: "prob",
      label: "chance",
      series: [
        { label: "still losing", colour: "c1", f: (n, P) => Math.exp(logStillLosing(n, P.p)) },
        { label: "$1 ahead", colour: "c2", dash: true, f: (n, P) => -Math.expm1(logStillLosing(n, P.p)) },
      ],
    },
  ],
  tiles: [
    { label: "Chance of still losing", value: (n, P) => fmtChance(chanceFromLog(logStillLosing(n, P.p))), limit: () => "goes to 0" },
    { label: "What each of them owes", value: (n) => dollars(logOwed(n)), log: (n) => logOwed(n), limit: () => "grows without limit" },
    {
      label: "The mean, per gambler",
      value: (n, P) => fmtSignedDollars(doublingMean(n, P.p)),
      limit: (P) => toward(P.p - 0.5, "goes to $1", "falls without limit", "stays $0"),
    },
    {
      label: "The debts, shared over the crowd",
      value: (n, P) => dollars(logStillLosing(n, P.p) + logOwed(n)),
      limit: (P) => toward(P.p - 0.5, "shrink toward 0", "grow without limit", "go to $1"),
    },
  ],
};

// Part 3.1: three ways to compare yourself with Kelly. The mean of your money over the mean of
// Kelly's, the mean of your ratio (1), and the ratio of the gambler in the middle.
const logMeanEven = (n, f, p) => n * Math.log1p((2 * p - 1) * f);
const logMiddleEven = (n, f, p) => logMiddle(n, f, p);
const fmtRate4 = (v) => (v === -Infinity ? "−∞" : Math.abs(v) < 5e-5 ? "0" : (v < 0 ? "−" : "+") + Math.abs(v).toFixed(4));

SPECS["3.1"] = {
  title: "As n grows: three ways to compare yourself with Kelly",
  note:
    "A steady stake f against Kelly's f* = p − q, on a coin at even money. Top: what a dollar becomes, on a log scale: the mean and the gambler in the middle at your stake, and, dashed, the same two for Kelly. The money axis fits the curves up to the n that you choose. Bottom: three ways to compare yourself with Kelly, as multiples of Kelly's money: your mean divided by Kelly's mean; the mean of your ratio to Kelly, which is 1 at every n; and the ratio of the gambler in the middle. The tosses run on a log scale.",
  n: { label: "Tosses, n", max: 10000, value: 100 },
  params: [P3_SLIDER, F_SLIDER(0.5)],
  panels: [
    {
      kind: "log",
      label: "a dollar becomes",
      hline: 0,
      world: true,
      series: [
        { label: "your mean", colour: "c3", f: (n, P) => logMeanEven(n, P.f, P.p) },
        { label: "Kelly's mean", colour: "c3", dash: true, f: (n, P) => logMeanEven(n, kellyEven(P.p), P.p) },
        { label: "your middle", colour: "c1", f: (n, P) => logMiddleEven(n, P.f, P.p) },
        { label: "Kelly's middle", colour: "c1", dash: true, f: (n, P) => logMiddleEven(n, kellyEven(P.p), P.p) },
      ],
    },
    {
      kind: "log",
      label: "multiple of Kelly's money",
      hline: 0,
      series: [
        { label: "mean ÷ Kelly's mean", colour: "c3", f: (n, P) => logMeanEven(n, P.f, P.p) - logMeanEven(n, kellyEven(P.p), P.p) },
        { label: "mean of the ratio", colour: "c2", f: () => 0 },
        { label: "the middle's ratio", colour: "c1", f: (n, P) => middleRatio(n, P.f, P.p) },
      ],
    },
  ],
  tiles: [
    {
      label: "Your mean ÷ Kelly's mean",
      value: (n, P) => fmtMoney(logMeanEven(n, P.f, P.p) - logMeanEven(n, kellyEven(P.p), P.p)),
      limit: (P) => (isKelly(P.f, P.p) || P.p <= 0.5 ? "stays 1" : toward(P.f - kellyEven(P.p), "grows without limit", "shrinks toward 0", "stays 1")),
    },
    { label: "Mean of your ratio to Kelly", value: () => "1", limit: () => "stays 1" },
    {
      label: "Growth rate of your ratio",
      value: (n, P) => (isKelly(P.f, P.p) ? "0" : fmtRate4(ratioRate(P.f, P.p))),
      hint: (P) => `your μ(f; p) minus Kelly's μ(f*; p), which is ${coinGrowth(kellyEven(P.p), P.p).toFixed(4)}`,
    },
    {
      label: "The gambler in the middle's ratio",
      value: (n, P) => fmtMoney(middleRatio(n, P.f, P.p)),
      limit: (P) => (isKelly(P.f, P.p) ? "stays 1" : P.f >= 1 ? "is 0 from the first n with pⁿ < ½" : "shrinks toward 0"),
    },
  ],
};

// Part 3.2: the chance of holding at least r times as much as Kelly, against Markov's bound
// 1/r, and the most that chance gets at any n up to the end of the slider.
let peakMemo = { key: "", value: null };
export function peakChance(f, p, r, upto = 10000) {
  const key = [f, p, r, upto].join();
  if (peakMemo.key === key) return peakMemo.value;
  let best = { p: 0, n: 0 };
  for (let n = 1; n <= upto; n++) {
    const c = ratioAtLeast(n, f, p, r).p;
    if (c > best.p + 1e-15) best = { p: c, n };
  }
  peakMemo = { key, value: best };
  return best;
}
const fmtBound = (r) => String(Number((1 / r).toPrecision(3)));
const fmtPeak = (v) => (v === 0 ? "0" : v >= 0.1 ? v.toFixed(2) : String(Number(v.toPrecision(2))));

SPECS["3.2"] = {
  title: "As n grows: the chance of a big lead over Kelly",
  note:
    "A steady stake f against Kelly, on a coin at even money. The solid line is the chance that you hold at least r times as much as Kelly after n tosses, worked out exactly from the number of heads. The dashed line is Markov's bound, 1/r, which no strategy can pass. The chances run on a log scale from 1 down to one in ten thousand, and the tosses on a log scale too.",
  n: { label: "Tosses, n", max: 10000, value: 100 },
  params: [P3_SLIDER, F_SLIDER(0.5), { key: "r", label: "Lead over Kelly, r", min: 1, max: 20, step: 0.5, value: 10, fmt: (v) => "×" + v }],
  panels: [
    {
      kind: "log",
      label: "chance",
      range: () => [-4, 0],
      series: [
        { label: "r times Kelly's money or more", colour: "c1", f: (n, P) => ratioAtLeast(n, P.f, P.p, P.r).logp },
        { label: "the bound, 1/r", colour: "c3", dash: true, f: (n, P) => -Math.log(P.r) },
      ],
    },
  ],
  tiles: [
    { label: "The bound, 1/r", value: (n, P) => fmtBound(P.r), hint: () => "no strategy's chance can pass it" },
    {
      label: "Chance of r times Kelly's money or more",
      value: (n, P) => fmtChance(ratioAtLeast(n, P.f, P.p, P.r)),
      limit: (P) => (isKelly(P.f, P.p) ? (P.r <= 1 ? "stays 1" : "stays 0") : "goes to 0"),
    },
    {
      label: "The most it gets, at any n up to 10,000",
      value: (n, P) => {
        const best = peakChance(P.f, P.p, P.r);
        return best.n ? `${fmtPeak(best.p)} at n = ${best.n.toLocaleString("en-US")}` : "0";
      },
      hint: (P) => `the bound is ${fmtBound(P.r)}`,
    },
  ],
};

// --- Part 4: folds, freezes, climbs and settling ----------------------------------------------
// Each of these follows the chances of a whole game, toss by toss, on a tree whose boxes merge:
// the quitter's money depends only on their winnings so far, and a steady stake's ratio to Kelly
// only on the number of heads so far. So n tosses need about n^2/2 boxes, not 2^n.

const N4 = 10000;
const TINY = 1e-30; // chances below this are dropped from the edges of the merged tree

// Part 4.1: bet $1 on every toss of a coin with chance p, and quit as soon as you are $1 ahead.
// For every n up to N4: the chance of having quit $1 ahead, the log of the chance of not being
// ahead, the mean of the winnings, and the average loss of those who are not ahead. On a coin with
// an edge hardly anyone is left after a while, so their chances are kept as shares of what is left,
// and the log of what is left is carried along.
let quitMemo = { key: "", value: null };
export function quitterCurve(p, N = N4) {
  const key = [p, N].join();
  if (quitMemo.key === key) return quitMemo.value;
  const q = 1 - p;
  // dist[i] is the chance of winnings i - N, for i from 0 to N (winnings -N to 0)
  const dist = new Float64Array(N + 1);
  dist[N] = 1;
  let lo = N;
  let won = 0;
  let left = 0; // the log of the chance of not being ahead yet
  const out = { won: new Float64Array(N + 1), left: new Float64Array(N + 1), mean: new Float64Array(N + 1), rest: new Float64Array(N + 1) };
  for (let n = 1; n <= N; n++) {
    won += Math.exp(left) * p * dist[N];
    // a head moves i to i + 1 (from N it quits), a tail moves i to i - 1
    const newLo = Math.max(0, lo - 1);
    let prev = 0; // the old value of dist[i - 1]
    for (let i = newLo; i <= N; i++) {
      const here = dist[i];
      dist[i] = p * prev + q * (i < N ? dist[i + 1] : 0);
      prev = here;
    }
    lo = newLo;
    while (lo < N && dist[lo] < TINY) dist[lo++] = 0;
    let mass = 0;
    let sum = 0;
    for (let i = lo; i <= N; i++) {
      mass += dist[i];
      sum += dist[i] * (i - N);
    }
    for (let i = lo; i <= N; i++) dist[i] /= mass;
    left += Math.log(mass);
    out.won[n] = won;
    out.left[n] = left;
    out.rest[n] = -sum / mass;
    out.mean[n] = won - Math.exp(left) * out.rest[n];
  }
  quitMemo = { key, value: out };
  return out;
}

// Part 4.2: a steady stake f against Kelly. For every n up to N4, the chance that the ratio has
// been r or more at some time in the first n tosses. The chances of every number of heads go
// forward toss by toss, and those that reach r go into a pile that has been there.
let everMemo = { key: "", value: null };
export function everCurve(f, p, r, N = N4) {
  const key = [f, p, r, N].join();
  if (everMemo.key === key) return everMemo.value;
  const out = new Float64Array(N + 1);
  const lr = Math.log(r);
  if (isKelly(f, p)) {
    out.fill(lr <= 1e-12 ? 1 : 0);
    everMemo = { key, value: out };
    return out;
  }
  const { a, b } = ratioSteps(f, p);
  const dist = new Float64Array(N + 2);
  dist[0] = 1;
  let lo = 0;
  let hi = 0;
  let reached = 0;
  for (let n = 1; n <= N; n++) {
    // a head moves h to h + 1, a tail keeps h
    for (let h = Math.min(hi + 1, n); h >= lo; h--) dist[h] = p * (h > 0 ? dist[h - 1] : 0) + (1 - p) * dist[h];
    hi = Math.min(hi + 1, n);
    for (let h = lo; h <= hi; h++) {
      const at = f >= 1 ? (h === n ? n * a : -Infinity) : h * a + (n - h) * b;
      if (at >= lr - 1e-12 && dist[h] > 0) {
        reached += dist[h];
        dist[h] = 0;
      }
    }
    while (lo < hi && dist[lo] < TINY) dist[lo++] = 0;
    while (hi > lo && dist[hi] < TINY) dist[hi--] = 0;
    out[n] = reached;
  }
  everMemo = { key, value: out };
  return out;
}

// Part 4.3: the trader of a rival with a steady stake f, with the levels a and 1. For every n up
// to N4, the chance of at least 1, 2 and 3 climbs in the first n tosses.
// The state of a box is the number of heads, whether the trader waits or copies, and the climbs
// so far (3 meaning 3 or more).
const MOST = 3;
let climbMemo = { key: "", value: null };
export function climbCurve(f, p, low, N = N4) {
  const key = [f, p, low, N].join();
  if (climbMemo.key === key) return climbMemo.value;
  const { a, b } = ratioSteps(f, p);
  const la = Math.log(low) + 1e-12;
  const lb = -1e-12; // the upper level is 1
  const layers = Array.from({ length: 2 * (MOST + 1) }, () => new Float64Array(N + 2)); // 2m waiting, 2m + 1 copying
  layers[0][0] = 1;
  let lo = 0;
  let hi = 0;
  const out = { one: new Float64Array(N + 1), two: new Float64Array(N + 1), three: new Float64Array(N + 1) };
  for (let n = 1; n <= N; n++) {
    const top = Math.min(hi + 1, n);
    for (const L of layers) for (let h = top; h >= lo; h--) L[h] = p * (h > 0 ? L[h - 1] : 0) + (1 - p) * L[h];
    hi = top;
    for (let h = lo; h <= hi; h++) {
      const at = f >= 1 ? (h === n ? n * a : -Infinity) : h * a + (n - h) * b;
      for (let m = MOST; m >= 0; m--) {
        const waiting = layers[2 * m];
        const copying = layers[2 * m + 1];
        if (at >= lb && copying[h] > 0) {
          layers[2 * Math.min(m + 1, MOST)][h] += copying[h];
          copying[h] = 0;
        }
        if (at <= la && waiting[h] > 0) {
          copying[h] += waiting[h];
          waiting[h] = 0;
        }
      }
    }
    while (lo < hi && layers.every((L) => L[lo] < TINY)) {
      for (const L of layers) L[lo] = 0;
      lo++;
    }
    while (hi > lo && layers.every((L) => L[hi] < TINY)) {
      for (const L of layers) L[hi] = 0;
      hi--;
    }
    const byM = [0, 0, 0, 0];
    for (let m = 0; m <= MOST; m++) for (let h = lo; h <= hi; h++) byM[m] += layers[2 * m][h] + layers[2 * m + 1][h];
    const total = byM.reduce((sum, v) => sum + v, 0);
    out.one[n] = (byM[1] + byM[2] + byM[3]) / total;
    out.two[n] = (byM[2] + byM[3]) / total;
    out.three[n] = byM[3] / total;
  }
  climbMemo = { key, value: out };
  return out;
}

// Part 4.4: after toss n, the chance that the ratio ever again reaches eps is at most
// E[min(1, R_n / eps)] (Ville's inequality, started again at toss n). With the coin of the mean
// that is P(R_n >= eps) + P_s(R_n < eps) / eps, two binomial tails.
export function settleBound(n, f, p, eps) {
  const now = ratioAtLeast(n, f, p, eps);
  const rest = ratioAtLeast(n, f, p, eps, meanCoin(f));
  return Math.min(1, now.p + rest.q / eps);
}

const chanceOf = (v) => ({ p: v, q: 1 - v, logp: Math.log(v), logq: Math.log1p(-v) });
const supK = (k) => "10⁻" + sup(k);

SPECS["4.1"] = {
  title: "As n grows: quit when you are $1 ahead",
  note:
    "Bet $1 on every toss of a coin at even money, and quit as soon as you are $1 ahead, or after n tosses. Top: the chance that you have quit $1 ahead. Bottom, in dollars: the mean of your winnings, and the average winnings of those who are not ahead, which is a loss. The tosses run on a log scale.",
  n: { label: "Tosses, n", max: N4, value: 100 },
  params: [{ key: "p", label: "Chance of heads, p", min: 0.4, max: 0.6, step: 0.01, value: 0.5, fmt: two }],
  panels: [
    { kind: "prob", label: "chance", series: [{ label: "quit $1 ahead", colour: "c1", f: (n, P) => quitterCurve(P.p).won[n] }] },
    {
      kind: "lin",
      label: "dollars",
      hline: 0,
      series: [
        { label: "the mean of the winnings", colour: "c3", f: (n, P) => quitterCurve(P.p).mean[n] },
        { label: "the average of those not ahead", colour: "c1", dash: true, f: (n, P) => -quitterCurve(P.p).rest[n] },
      ],
    },
  ],
  tiles: [
    {
      label: "Chance of quitting $1 ahead",
      value: (n, P) => {
        const { won, left } = quitterCurve(P.p);
        return fmtChance({ p: won[n], q: Math.exp(left[n]), logp: Math.log(won[n]), logq: left[n] });
      },
      limit: (P) => (P.p >= 0.5 - 1e-9 ? "goes to 1" : `levels off at p/q = ${(P.p / (1 - P.p)).toFixed(2)}`),
    },
    {
      label: "Mean of your winnings",
      value: (n, P) => fmtSignedDollars(quitterCurve(P.p).mean[n]),
      limit: (P) => toward(P.p - 0.5, "goes to $1", "falls without limit", "stays $0"),
    },
    {
      label: "Average loss of those not ahead",
      value: (n, P) => dollars(Math.log(quitterCurve(P.p).rest[n])),
      limit: (P) => (P.p > 0.5 + 1e-9 ? "they become rarer and rarer" : "grows without limit"),
    },
  ],
};

const R4_SLIDER = { key: "r", label: "Lead over Kelly, r", min: 1.5, max: 10, step: 0.5, value: 2, fmt: (v) => "×" + v };

SPECS["4.2"] = {
  title: "As n grows: a lead at some time, and a lead at the end",
  note:
    "A steady stake f against Kelly, on a coin at even money. Solid: the chance that your ratio to Kelly is r or more right after toss n, and the chance that it has been r or more at some time in the first n tosses. Dashed: Ville's bound, 1/r, which no strategy passes, at the end or at any time. The tosses run on a log scale.",
  n: { label: "Tosses, n", max: N4, value: 100 },
  params: [P3_SLIDER, F_SLIDER(0.5), R4_SLIDER],
  panels: [
    {
      kind: "prob",
      label: "chance",
      series: [
        { label: "right after toss n", colour: "c1", f: (n, P) => ratioAtLeast(n, P.f, P.p, P.r).p },
        { label: "at some time", colour: "c2", f: (n, P) => everCurve(P.f, P.p, P.r)[n] },
        { label: "the bound, 1/r", colour: "c3", dash: true, f: (n, P) => 1 / P.r },
      ],
    },
  ],
  tiles: [
    { label: "The bound, 1/r", value: (n, P) => fmtBound(P.r), hint: () => "no strategy passes it, at the end or at any time" },
    {
      label: "Chance of r times Kelly's money right after toss n",
      value: (n, P) => fmtChance(ratioAtLeast(n, P.f, P.p, P.r)),
      limit: (P) => (isKelly(P.f, P.p) ? "stays 0" : "goes to 0"),
    },
    {
      label: "Chance of r times Kelly's money at some time",
      value: (n, P) => fmtChance(chanceOf(everCurve(P.f, P.p, P.r)[n])),
      limit: (P) => (isKelly(P.f, P.p) ? "stays 0" : `rises, and never past ${fmtBound(P.r)}`),
    },
    {
      label: "At some time in 10,000 tosses",
      value: (n, P) => fmtChance(chanceOf(everCurve(P.f, P.p, P.r)[N4])),
      hint: () => "where the lab's last toss leaves it",
    },
  ],
};

SPECS["4.3"] = {
  title: "As n grows: the trader's climbs",
  note:
    "A rival stakes f on every toss of a coin at even money. The trader waits until the rival's ratio to Kelly is a or less, and then copies the rival until it is 1 or more: that is one climb. Solid: the chance of at least one climb in the first n tosses, and of at least two. Dashed, in the same colours: their bounds, a and a². The tosses run on a log scale.",
  n: { label: "Tosses, n", max: N4, value: 100 },
  params: [P3_SLIDER, { ...F_SLIDER(0.5), label: "Rival's stake, f" }, { key: "a", label: "Lower level, a", min: 0.1, max: 0.9, step: 0.05, value: 0.5, fmt: two }],
  panels: [
    {
      kind: "prob",
      label: "chance",
      series: [
        { label: "1 climb or more", colour: "c1", f: (n, P) => climbCurve(P.f, P.p, P.a).one[n] },
        { label: "its bound, a", colour: "c1", dash: true, f: (n, P) => P.a },
        { label: "2 or more", colour: "c2", f: (n, P) => climbCurve(P.f, P.p, P.a).two[n] },
        { label: "its bound, a²", colour: "c2", dash: true, f: (n, P) => P.a * P.a },
      ],
    },
  ],
  tiles: [
    {
      label: "Chance of 1 climb or more",
      value: (n, P) => fmtChance(chanceOf(climbCurve(P.f, P.p, P.a).one[n])),
      limit: (P) => isKelly(P.f, P.p) || P.f >= 1 ? "stays 0" : `rises, and never past a = ${two(P.a)}`,
    },
    {
      label: "Chance of 2 climbs or more",
      value: (n, P) => fmtChance(chanceOf(climbCurve(P.f, P.p, P.a).two[n])),
      limit: (P) => isKelly(P.f, P.p) || P.f >= 1 ? "stays 0" : `rises, and never past a² = ${String(Number((P.a * P.a).toFixed(4)))}`,
    },
    {
      label: "Chance of 3 climbs or more",
      value: (n, P) => fmtChance(chanceOf(climbCurve(P.f, P.p, P.a).three[n])),
      limit: (P) => isKelly(P.f, P.p) || P.f >= 1 ? "stays 0" : `rises, and never past a³ = ${String(Number((P.a ** 3).toFixed(4)))}`,
    },
  ],
};

SPECS["4.4"] = {
  title: "As n grows: the ratio settles",
  note:
    "A steady stake f against Kelly, on a coin at even money, and a small level ε. Solid: the chance that your ratio to Kelly is ε or more right after toss n. Dashed: a bound on the chance that it is ever ε or more again, after toss n, from Ville's inequality started again at toss n. Once the bound is small, the ratio has settled below ε for good, all but surely. The tosses run on a log scale.",
  n: { label: "Tosses, n", max: N4, value: 500 },
  params: [P3_SLIDER, F_SLIDER(0.5), { key: "k", label: "Level, ε", min: 1, max: 6, step: 1, value: 3, fmt: supK }],
  panels: [
    {
      kind: "prob",
      label: "chance",
      series: [
        { label: "ε or more, right after toss n", colour: "c1", f: (n, P) => ratioAtLeast(n, P.f, P.p, Math.pow(10, -P.k)).p },
        { label: "ε or more ever again, at most", colour: "c3", dash: true, f: (n, P) => settleBound(n, P.f, P.p, Math.pow(10, -P.k)) },
      ],
    },
  ],
  tiles: [
    {
      label: "Chance of ε or more right after toss n",
      value: (n, P) => fmtChance(ratioAtLeast(n, P.f, P.p, Math.pow(10, -P.k))),
      limit: (P) => (isKelly(P.f, P.p) ? "stays 1" : "goes to 0"),
    },
    {
      label: "Chance of ε or more ever again, at most",
      value: (n, P) => fmtChance(chanceOf(settleBound(n, P.f, P.p, Math.pow(10, -P.k)))),
      limit: (P) => (isKelly(P.f, P.p) ? "stays 1" : "goes to 0"),
    },
    {
      label: "Growth rate of the ratio",
      value: (n, P) => (isKelly(P.f, P.p) ? "0" : fmtRate4(ratioRate(P.f, P.p))),
      hint: () => "what one toss adds to the log of the ratio, on average",
    },
    {
      label: "The gambler in the middle's ratio",
      value: (n, P) => fmtMoney(middleRatio(n, P.f, P.p)),
      limit: (P) => (isKelly(P.f, P.p) ? "stays 1" : P.f >= 1 ? "is 0 from the first n with pⁿ < ½" : "shrinks toward 0"),
    },
  ],
};
// --- Part 5: the gap, and what it costs not to know the coin ---------------------------------
// The gap is Kelly's money divided by yours, S*_n / S_n. For most gamblers of Part 5 it depends
// only on the number of heads N_n, which is binomial, so its middle, its mean and its chances are
// sums over the binomial distribution. The gamblers of Part 5.5 stake differently on every toss,
// so their gap depends on which tosses were heads, and it is followed on a grid instead.

const N5 = 100000;
const shortfall = (f, p) => coinGrowth(kellyEven(p), p) - coinGrowth(f, p);
// a gap, from its natural log: 1.22, 219, 2,190, 3.4 × 10⁶
const fmtGap = (lv) => fmtMoney(lv).replace(/^×/, "");
const notAhead = { p: 0, q: 1, logp: -Infinity, logq: 0 };
const flip = (t) => ({ p: t.q, q: t.p, logp: t.logq, logq: t.logp });
// a stake as a percentage, to two decimals at most: 24%, 20.4%, 20.04%
const pct2 = (v) => String(Number((v * 100).toFixed(2))) + "%";

// The middle number of heads: the smallest h with P(N_n <= h) >= 1/2.
export function medianHeads(n, p) {
  const upTo = (k) => headsAtLeast(n, k + 1, p).q; // P(N_n <= k)
  let h = Math.floor(n * p);
  while (h > 0 && upTo(h - 1) >= 0.5) h--;
  while (upTo(h) < 0.5) h++;
  return h;
}

// The heads that matter: within 12 standard deviations of np. The others have chances below
// 10^-31 together.
function heldHeads(n, p) {
  const sd = Math.sqrt(n * p * (1 - p));
  return [Math.max(0, Math.floor(n * p - 12 * sd) - 2), Math.min(n, Math.ceil(n * p + 12 * sd) + 2)];
}

// A gap that is a function of the number of heads, given by its log, lg(h). Returns the typical
// gap (line the games up by their gap and take the one in the middle), the log of the mean gap,
// the mean of the log, and the chance that the gap is below each level.
function gapStats(n, p, lg, levels = []) {
  const [lo, hi] = heldHeads(n, p);
  const rows = [];
  for (let h = lo; h <= hi; h++) rows.push([lg(h), logPmf(n, h, p), h]);
  const logMean = lse(rows.map(([g, w]) => g + w));
  let meanLog = 0;
  for (const [g, w] of rows) if (w > -745) meanLog += Math.exp(w) * g;
  // a chance below a level that every game is below is exactly 1, not a sum that rounds past it
  const below = levels.map((c) => {
    if (rows.every(([g]) => g < Math.log(c) - 1e-12)) return 1;
    return Math.min(1, rows.reduce((s, [g, w]) => (g < Math.log(c) - 1e-12 ? s + Math.exp(w) : s), 0));
  });
  rows.sort((x, y) => y[0] - x[0]);
  let mass = 0;
  let [middle, , middleH] = rows[rows.length - 1];
  for (const [g, w, h] of rows) {
    mass += Math.exp(w);
    if (mass >= 0.5) {
      middle = g;
      middleH = h;
      break;
    }
  }
  return { middle, middleH, logMean, meanLog, below };
}

// a small cache for the sums over the heads, which several series and tiles share
const statCache = new Map();
function cached(key, make) {
  if (!statCache.has(key)) {
    if (statCache.size > 4000) statCache.clear();
    statCache.set(key, make());
  }
  return statCache.get(key);
}

// Part 5.1: two gamblers against Kelly. You stake f on every toss. The sitter-out plays like
// Kelly but sits out tosses 1, 2, 4, 8, ..., which by toss n makes floor(log2 n) + 1 tosses.
export function missesBy(n) {
  let m = 0;
  while (2 ** m <= n) m++;
  return m;
}
export function sitter(n, p) {
  return cached(`sit ${n} ${p}`, () => {
    const m = missesBy(n);
    const q = 1 - p;
    // the gap is Kelly's money on the missed tosses alone, (2p)^h (2q)^(m - h) after h heads
    const lg = (h) => h * Math.log(2 * p) + (m - h) * Math.log(2 * q);
    const typical = lg(medianHeads(m, p));
    const logMean = m * Math.log(2 * p * p + 2 * q * q);
    if (p <= 0.5 + 1e-12) return { m, typical, logMean, ahead: notAhead };
    // ahead of Kelly: the gap is below 1, which takes fewer than a share s of heads
    const t = (m * -Math.log(2 * q)) / (Math.log(2 * p) - Math.log(2 * q));
    return { m, typical, logMean, ahead: flip(headsAtLeast(m, Math.ceil(t - 1e-9), p)) };
  });
}
// A gap as tosses behind Kelly: so many tosses does a Kelly gambler need, in the typical game, to
// multiply their money by the gap. lg is the log of the gap.
export const tossesBehind = (lg, p) => (p > 0.5 + 1e-12 ? lg / growthStar(p) : 0);
const fmtBehind = (v) => {
  const a = Math.abs(v);
  if (a < 0.005) return "0";
  return (v < 0 ? "−" : "") + (a >= 100 ? Math.round(a).toLocaleString("en-US") : String(Number(a.toPrecision(2))));
};
export function steady(n, f, p) {
  return cached(`std ${n} ${f} ${p}`, () => {
    const q = 1 - p;
    const lg = (h) => h * Math.log((2 * p) / (1 + f)) + (n - h) * Math.log((2 * q) / (1 - f));
    const typical = lg(medianHeads(n, p));
    const logMean = n * Math.log((2 * p * p) / (1 + f) + (2 * q * q) / (1 - f));
    const ahead = isKelly(f, p) ? notAhead : ratioAtLeast(n, f, p, 1);
    return { typical, logMean, ahead };
  });
}

SPECS["5.1"] = {
  title: "As n grows: a stake that is off on every toss, and a gambler who sits out a few",
  note:
    "Two gamblers against Kelly, on a coin at even money. You stake f on every toss. The sitter-out plays like Kelly, but sits out tosses 1, 2, 4, 8 and so on. Top, on a log scale: the typical gap of each. The gap is Kelly's money divided by theirs, and the typical gap is that of the game in the middle. Bottom: the chance that each one is ahead of Kelly, with a gap below 1. The tosses run on a log scale, up to a million.",
  n: { label: "Tosses, n", max: 1000000, value: 1000 },
  params: [P3_SLIDER, F_SLIDER(0.3, 0.9)],
  panels: [
    {
      kind: "log",
      label: "the typical gap",
      hline: 0,
      series: [
        { label: "you", colour: "c1", f: (n, P) => steady(n, P.f, P.p).typical },
        { label: "sitter-out", colour: "c2", f: (n, P) => sitter(n, P.p).typical },
      ],
    },
    {
      kind: "prob",
      label: "chance of being ahead of Kelly",
      series: [
        { label: "you", colour: "c1", f: (n, P) => steady(n, P.f, P.p).ahead.p },
        { label: "sitter-out", colour: "c2", f: (n, P) => sitter(n, P.p).ahead.p },
      ],
    },
  ],
  tiles: [
    { label: "Tosses that the sitter-out has missed", value: (n) => String(missesBy(n)), limit: () => "grows without limit, by 1 each time n doubles" },
    {
      label: "The sitter-out's typical gap",
      value: (n, P) => fmtGap(sitter(n, P.p).typical),
      limit: (P) => (P.p > 0.5 + 1e-9 ? `grows without limit, about like n to the power ${(growthStar(P.p) / Math.LN2).toFixed(3)}` : "stays 1"),
    },
    {
      label: "The sitter-out's chance of being ahead of Kelly",
      value: (n, P) => fmtChance(sitter(n, P.p).ahead),
      limit: (P) => (P.p > 0.5 + 1e-9 ? "goes to 0, very slowly" : "stays 0"),
    },
    {
      label: "Your typical gap",
      value: (n, P) => fmtGap(steady(n, P.f, P.p).typical),
      limit: (P) => (isKelly(P.f, P.p) ? "stays 1" : `grows without limit, by about ×${Math.exp(shortfall(P.f, P.p)).toFixed(4)} a toss`),
    },
    {
      label: "Tosses that you are behind Kelly",
      value: (n, P) => fmtBehind(tossesBehind(steady(n, P.f, P.p).typical, P.p)),
      limit: (P) =>
        P.p <= 0.5 + 1e-9
          ? "Kelly does not play this coin"
          : isKelly(P.f, P.p)
            ? "stays 0"
            : `grows without limit, by about ${Number((shortfall(P.f, P.p) / growthStar(P.p)).toPrecision(2))} a toss`,
    },
    {
      label: "Your chance of being ahead of Kelly",
      value: (n, P) => fmtChance(steady(n, P.f, P.p).ahead),
      limit: (P) => (isKelly(P.f, P.p) ? "stays 0" : "goes to 0"),
    },
  ],
};

// Part 5.5: a gambler who stakes f* + 0.4/k^a on toss k. The slow gambler of the page has a = 1/2,
// and the fast one a = 1. The log of the gap is a sum of independent steps, one a toss, so its mean
// and variance are sums, and the mean gap is a product of one mean a toss. The stakes differ from
// toss to toss, so the gap depends on which tosses were heads, and the chance that its log is below
// 0 needs its whole distribution. The first 12 tosses are taken exactly, all 4,096 ways that they
// can land, and so are the next 8 up to toss 20. From toss 21 on, the steps after toss 12 are many
// and small, and their sum is close to a normal distribution, with a correction for its skew
// (Edgeworth's).
const START5 = 0.4;
const EXACT = 12;
const powerStake = (k, p, a) => kellyEven(p) + START5 / Math.pow(k, a);
// the normal distribution: its density, and its chance below z, from erfc (Numerical Recipes'
// erfcc, with a relative error below 1.2 × 10⁻⁷)
const normalDensity = (z) => Math.exp(-z * z / 2) / Math.sqrt(2 * Math.PI);
function normalBelow(z) {
  const x = Math.abs(z) / Math.SQRT2;
  const t = 1 / (1 + 0.5 * x);
  const r =
    t *
    Math.exp(
      -x * x - 1.26551223 + t * (1.00002368 + t * (0.37409196 + t * (0.09678418 + t * (-0.18628806 + t * (0.27886807 + t * (-1.13520398 + t * (1.48851587 + t * (-0.82215223 + t * 0.17087277)))))))),
    );
  return z < 0 ? r / 2 : 1 - r / 2;
}
let powerMemo = { key: "", value: null };
export function powerCurve(p, a, N = N4) {
  const key = [p, a, N].join();
  if (powerMemo.key === key) return powerMemo.value;
  const q = 1 - p;
  const sum = new Float64Array(N + 1);
  const sd = new Float64Array(N + 1);
  const logMean = new Float64Array(N + 1);
  // the mean, variance and third cumulant of the steps after toss 12
  const rest = { m: new Float64Array(N + 1), v: new Float64Array(N + 1), k3: new Float64Array(N + 1) };
  let atoms = [[0, 1]];
  const early = [0];
  const steps = [];
  let s = 0;
  let vr = 0;
  let lm = 0;
  for (let k = 1; k <= N; k++) {
    const f = powerStake(k, p, a);
    const A = Math.log((2 * p) / (1 + f));
    const B = Math.log((2 * q) / (1 - f));
    s += shortfall(f, p);
    vr += p * q * (A - B) ** 2;
    lm += Math.log(p * Math.exp(A) + q * Math.exp(B));
    if (k <= 2 * EXACT) steps.push([A, B]);
    sum[k] = s;
    sd[k] = Math.sqrt(vr);
    logMean[k] = lm;
    if (k <= EXACT) {
      atoms = atoms.flatMap(([x, w]) => [
        [x + A, w * p],
        [x + B, w * q],
      ]);
      early.push(atoms.reduce((t, [x, w]) => (x < -1e-12 ? t + w : t), 0));
    }
    rest.m[k] = (k > EXACT ? rest.m[k - 1] : 0) + (k > EXACT ? p * A + q * B : 0);
    rest.v[k] = (k > EXACT ? rest.v[k - 1] : 0) + (k > EXACT ? p * q * (A - B) ** 2 : 0);
    rest.k3[k] = (k > EXACT ? rest.k3[k - 1] : 0) + (k > EXACT ? p * q * (q - p) * (A - B) ** 3 : 0);
  }
  const memo = new Map();
  const ahead = (n) => {
    if (n <= EXACT) return early[n];
    if (!memo.has(n) && n <= 20) {
      // too few steps after toss 12 for the normal curve: take them exactly too
      let later = [[0, 1]];
      for (const [A, B] of steps.slice(EXACT, n))
        later = later.flatMap(([x, w]) => [
          [x + A, w * p],
          [x + B, w * q],
        ]);
      let below = 0;
      for (const [x, w] of atoms) for (const [y, u] of later) if (x + y < -1e-12) below += w * u;
      memo.set(n, below);
    }
    if (!memo.has(n)) {
      const sR = Math.sqrt(rest.v[n]);
      const g = rest.k3[n] / sR ** 3;
      let below = 0;
      for (const [x, w] of atoms) {
        const z = (-x - rest.m[n]) / sR;
        below += w * (normalBelow(z) - (normalDensity(z) * g * (z * z - 1)) / 6);
      }
      memo.set(n, Math.min(1, Math.max(0, below)));
    }
    return memo.get(n);
  };
  const out = { sum, sd, logMean, ahead };
  powerMemo = { key, value: out };
  return out;
}

// Where the sums stop, for a > 1/2: the first million terms, and the rest from the shortfall near
// Kelly's stake, (f - f*)^2/(8pq), summed as an integral.
let limitMemo = { key: "", value: null };
export function powerLimits(p, a) {
  const key = [p, a].join();
  if (limitMemo.key === key) return limitMemo.value;
  const q = 1 - p;
  const K = 1000000;
  let sum = 0;
  let vr = 0;
  let lm = 0;
  for (let k = 1; k <= K; k++) {
    const f = powerStake(k, p, a);
    const A = Math.log((2 * p) / (1 + f));
    const B = Math.log((2 * q) / (1 - f));
    sum += shortfall(f, p);
    vr += p * q * (A - B) ** 2;
    lm += Math.log(p * Math.exp(A) + q * Math.exp(B));
  }
  // sum over k > K of k^-2a, as the integral from K, less half the first term
  const tail = Math.pow(K, 1 - 2 * a) / (2 * a - 1) - Math.pow(K, -2 * a) / 2;
  const c = START5 * START5 * tail;
  const out = { sum: sum + c / (8 * p * q), sd: Math.sqrt(vr + c / (4 * p * q)), logMean: lm + c / (4 * p * q) };
  limitMemo = { key, value: out };
  return out;
}

const fmtCost = (v) => (v <= 0 ? "0" : v >= 0.001 ? String(Number(v.toPrecision(2))) : sci(Math.log10(v)));
const settles = (P) => P.a > 0.5 + 1e-9;

// what a tenfold longer game costs the slow gambler: the shortfall of toss k is about START5²/(8pq k)
const tenfoldCost = (p) => (START5 * START5 * Math.LN10) / (8 * p * (1 - p));

SPECS["5.5"] = {
  title: "As n grows: stakes that close in on Kelly's, slowly or fast",
  note:
    "On toss k you stake what Kelly stakes, f*(p) = p − q, plus 40% divided by k to the power on the slider. With the power 0.5 you are the slow gambler of the page, who adds 40%/√k, and with the power 1 the fast one, who adds 40%/k. Top: the log of the gap. The line is its mean, which is what your costs have added up to, and the band reaches one standard deviation either side. Below the line at 0 you are ahead of Kelly. Bottom: the chance of that. The tosses run on a log scale.",
  n: { label: "Tosses, n", max: N4, value: 100 },
  params: [P3_SLIDER, { key: "a", label: "The power of k in your stake", min: 0.4, max: 1.5, step: 0.05, value: 0.5, fmt: two }],
  panels: [
    {
      kind: "lin",
      label: "the log of the gap",
      hline: 0,
      band: { colour: "c1", f: (n, P) => [powerCurve(P.p, P.a).sum[n] - powerCurve(P.p, P.a).sd[n], powerCurve(P.p, P.a).sum[n] + powerCurve(P.p, P.a).sd[n]] },
      series: [{ label: "its mean: what your costs add up to", colour: "c1", f: (n, P) => powerCurve(P.p, P.a).sum[n] }],
    },
    { kind: "prob", label: "chance of being ahead of Kelly", series: [{ label: "you", colour: "c1", f: (n, P) => powerCurve(P.p, P.a).ahead(n) }] },
  ],
  tiles: [
    {
      label: "Your stake on toss n",
      value: (n, P) => pct2(powerStake(n, P.p, P.a)),
      limit: (P) => `closes in on Kelly's ${pct2(kellyEven(P.p))}`,
    },
    {
      label: "What toss n costs you",
      value: (n, P) => fmtCost(shortfall(powerStake(n, P.p, P.a), P.p)),
      limit: (P) => {
        const b = (2 * P.a).toFixed(1);
        return `goes to 0, about like ${b === "1.0" ? "1/n" : b === "2.0" ? "1/n²" : `1/n to the power ${b}`}`;
      },
    },
    {
      label: "What your costs add up to",
      value: (n, P) => powerCurve(P.p, P.a).sum[n].toFixed(3),
      limit: (P) =>
        settles(P)
          ? `stops at ${powerLimits(P.p, P.a).sum.toFixed(3)}`
          : P.a > 0.5 - 1e-9
            ? `grows without limit, by about ${tenfoldCost(P.p).toFixed(2)} each time n grows tenfold`
            : "grows without limit",
    },
    {
      label: "The same in tosses",
      value: (n, P) => fmtBehind(tossesBehind(powerCurve(P.p, P.a).sum[n], P.p)),
      limit: (P) =>
        settles(P)
          ? `stops at ${fmtBehind(tossesBehind(powerLimits(P.p, P.a).sum, P.p))}`
          : P.a > 0.5 - 1e-9
            ? `grows without limit, by about ${fmtBehind(tossesBehind(tenfoldCost(P.p), P.p))} each time n grows tenfold`
            : "grows without limit",
    },
    {
      label: "Your chance of being ahead of Kelly",
      value: (n, P) => fmtChance(chanceOf(powerCurve(P.p, P.a).ahead(n))),
      limit: (P) => (settles(P) ? "levels off above 0" : "goes to 0, very slowly"),
    },
  ],
};

// a factor to four significant figures, so that an interest of ×1.0016 does not read as ×1.00
const fmtFactor = (lv) => (Math.abs(lv / Math.LN10) < 2 ? "×" + String(Number(Math.exp(lv).toPrecision(4))) : fmtMoney(lv));

// Part 5.6: you stake f on every toss, and the helper stakes h = (f + f*)/2. Toss by toss,
// (the helper's ratio to Kelly)^2 = your ratio to Kelly × the interest, and after n tosses each
// of the three is a power of the heads times a power of the tails.
function helperSteps(f, p) {
  const k = kellyEven(p);
  const h = (f + k) / 2;
  return {
    h,
    iH: 2 * Math.log1p(h) - Math.log1p(f) - Math.log1p(k),
    iT: 2 * Math.log1p(-h) - Math.log1p(-f) - Math.log1p(-k),
    hH: 2 * (Math.log1p(h) - Math.log1p(k)),
    hT: 2 * (Math.log1p(-h) - Math.log1p(-k)),
  };
}
// All three in the typical game. Each moves one way with the heads, so the typical game for each
// is the game with the middle number of heads, and the line holds there too.
export function helperAt(n, f, p) {
  return cached(`hlp ${n} ${f} ${p}`, () => {
    const s = helperSteps(f, p);
    const { a, b } = ratioSteps(f, p);
    const m = medianHeads(n, p);
    return {
      ...s,
      sure: n * Math.min(s.iH, s.iT),
      interest: m * s.iH + (n - m) * s.iT,
      helper2: m * s.hH + (n - m) * s.hT,
      ratio: isKelly(f, p) ? 0 : m * a + (n - m) * b,
      level: ratioAtLeast(n, f, p, 1),
      // Your ratio is the helper's squared ratio divided by the interest, which is at least
      // e^(sure) from toss n on. So a ratio of 1 or more at some toss after n needs the helper's
      // ratio to reach e^(sure/2), and by Ville's inequality that has a chance of at most e^(-sure/2).
      everAgain: Math.min(1, Math.exp((-n * Math.min(s.iH, s.iT)) / 2)),
    };
  });
}

SPECS["5.6"] = {
  title: "As n grows: the interest, the helper and your ratio",
  note:
    "You stake f on every toss of a coin at even money, Kelly stakes f*, and the helper stakes halfway between. Top, on a log scale: the three parts of the line in the typical game, the one with the middle number of heads. They are all the interest so far, the helper's ratio to Kelly, squared, and your ratio to Kelly, which is the second divided by the first. Dashed: the interest that is sure to come in, however the coin lands. Bottom: the chance that you are level with Kelly or ahead right after toss n. Dashed: the most that the chance can be that you ever are again, at any later toss. The tosses run on a log scale.",
  n: { label: "Tosses, n", max: N4, value: 1000 },
  params: [P3_SLIDER, F_SLIDER(0.3, 0.95)],
  panels: [
    {
      kind: "log",
      label: "in the typical game",
      hline: 0,
      series: [
        { label: "the interest", colour: "c3", f: (n, P) => helperAt(n, P.f, P.p).interest },
        { label: "sure interest", colour: "c3", dash: true, f: (n, P) => helperAt(n, P.f, P.p).sure },
        { label: "helper's ratio, squared", colour: "c2", f: (n, P) => helperAt(n, P.f, P.p).helper2 },
        { label: "your ratio", colour: "c1", f: (n, P) => helperAt(n, P.f, P.p).ratio },
      ],
    },
    {
      kind: "prob",
      label: "chance of being level with Kelly or ahead",
      series: [
        { label: "after toss n", colour: "c1", f: (n, P) => helperAt(n, P.f, P.p).level.p },
        { label: "ever again, at most", colour: "c1", dash: true, f: (n, P) => helperAt(n, P.f, P.p).everAgain },
      ],
    },
  ],
  tiles: [
    {
      label: "The interest of a head, and of a tail",
      value: (n, P) => {
        const s = helperSteps(P.f, P.p);
        return `×${Math.exp(s.iH).toFixed(4)} and ×${Math.exp(s.iT).toFixed(4)}`;
      },
      hint: () => "more than 1 either way, unless you stake what Kelly stakes",
    },
    {
      label: "All the interest so far, at least",
      value: (n, P) => fmtFactor(helperAt(n, P.f, P.p).sure),
      limit: (P) => (isKelly(P.f, P.p) ? "stays 1" : "grows without limit"),
    },
    {
      label: "Your ratio to Kelly, in the typical game",
      value: (n, P) => fmtFactor(helperAt(n, P.f, P.p).ratio),
      limit: (P) => (isKelly(P.f, P.p) ? "stays 1" : "sinks to 0"),
    },
    {
      label: "Chance that you are level with Kelly or ahead",
      value: (n, P) => fmtChance(helperAt(n, P.f, P.p).level),
      limit: (P) => (isKelly(P.f, P.p) ? "stays 1" : "goes to 0"),
    },
    {
      label: "Chance that you ever are again, after toss n, at most",
      value: (n, P) => fmtChance(chanceOf(helperAt(n, P.f, P.p).everAgain)),
      limit: (P) => (isKelly(P.f, P.p) ? "stays 1" : "goes to 0"),
    },
  ],
};

// Part 5.2: the splitter, with the true coin p and one other candidate p2. The other candidate's
// Kelly gambler holds R times what Kelly holds, with log R = h log(p2/p) + t log(q2/q) after h
// heads and t tails, and the gap is 2/(1 + R).
const softplus = (x) => (x > 0 ? x + Math.log1p(Math.exp(-x)) : Math.log1p(Math.exp(x)));
const otherLogRatio = (n, h, p, p2) => h * Math.log(p2 / p) + (n - h) * Math.log((1 - p2) / (1 - p));
export function splitterAt(n, p, p2) {
  return cached(`spl ${n} ${p} ${p2}`, () => {
    if (Math.abs(p - p2) < 1e-9) return { same: true, typical: 0, typicalUnder2: 0, logMean: 0, meanUnder2: 0, meanLog: 0, stake: kellyEven(p), level: chanceOf(1) };
    const lR = otherLogRatio(n, medianHeads(n, p), p, p2);
    const share = 1 / (1 + Math.exp(-lR)); // the other gambler's share of your money
    // the gap is 2/(1 + R), and 2 minus the gap is 2R/(1 + R)
    const under2 = (x) => Math.LN2 + x - softplus(x);
    const stats = gapStats(n, p, (h) => Math.LN2 - softplus(otherLogRatio(n, h, p, p2)));
    const [lo, hi] = heldHeads(n, p);
    const rows = [];
    for (let h = lo; h <= hi; h++) rows.push(under2(otherLogRatio(n, h, p, p2)) + logPmf(n, h, p));
    // level with Kelly or ahead: R >= 1
    const slope = Math.log(p2 / p) - Math.log((1 - p2) / (1 - p));
    const t = (-n * Math.log((1 - p2) / (1 - p))) / slope;
    const level = slope > 0 ? headsAtLeast(n, Math.ceil(t - 1e-9), p) : flip(headsAtLeast(n, Math.floor(t + 1e-9) + 1, p));
    return {
      same: false,
      typical: Math.LN2 - softplus(lR),
      typicalUnder2: under2(lR),
      logMean: stats.logMean,
      meanUnder2: lse(rows),
      meanLog: stats.meanLog,
      stake: (2 * p - 1) * (1 - share) + (2 * p2 - 1) * share,
      level,
    };
  });
}
// a gap just below 2, given by the log of 2 minus it: 1.385, or 2 − 1.0 × 10⁻⁶
const fmtUnder2 = (lu) => (Math.exp(lu) < 0.0005 ? "2 − " + sci(lu / Math.LN10) : (2 - Math.exp(lu)).toFixed(3));
const onSide = (v) => (Math.abs(v) < 5e-5 ? "nothing" : pct2(Math.abs(v)) + (v > 0 ? " on heads" : " on tails"));

SPECS["5.2"] = {
  title: "As n grows: the splitter's gap closes in on 2",
  note:
    "The coin lands heads with chance p, and you know only that p is one of two candidates. You give half of your dollar to a Kelly gambler for each. Top: your typical gap to Kelly, who knows the coin. It never gets to the dashed line at 2. Bottom: the chance that you are level with Kelly or ahead, which happens when the other candidate's gambler holds at least as much as the right one. The tosses run on a log scale.",
  n: { label: "Tosses, n", max: N4, value: 100 },
  params: [P3_SLIDER, { key: "p2", label: "The other candidate's chance of heads", min: 0.25, max: 0.75, step: 0.01, value: 0.4, fmt: two }],
  panels: [
    {
      kind: "lin",
      label: "the typical gap",
      hline: 2,
      series: [{ label: "you", colour: "c1", f: (n, P) => Math.exp(splitterAt(n, P.p, P.p2).typical) }],
    },
    { kind: "prob", label: "chance of being level with Kelly or ahead", series: [{ label: "you", colour: "c1", f: (n, P) => splitterAt(n, P.p, P.p2).level.p }] },
  ],
  tiles: [
    {
      label: "Your typical gap",
      value: (n, P) => fmtUnder2(splitterAt(n, P.p, P.p2).typicalUnder2),
      limit: (P) => (Math.abs(P.p - P.p2) < 1e-9 ? "stays 1" : "closes in on 2, from below"),
    },
    {
      label: "Tosses that you are behind Kelly",
      value: (n, P) => fmtBehind(tossesBehind(splitterAt(n, P.p, P.p2).typical, P.p)),
      limit: (P) =>
        P.p <= 0.5 + 1e-9
          ? "Kelly does not play this coin"
          : Math.abs(P.p - P.p2) < 1e-9
            ? "stays 0"
            : `closes in on ${fmtBehind(tossesBehind(Math.LN2, P.p))}, from below`,
    },
    {
      label: "Your stake, in the typical game",
      value: (n, P) => onSide(splitterAt(n, P.p, P.p2).stake),
      limit: (P) => `closes in on Kelly's ${onSide(2 * P.p - 1)}`,
    },
    {
      label: "Chance that you are level with Kelly or ahead",
      value: (n, P) => fmtChance(splitterAt(n, P.p, P.p2).level),
      limit: (P) => (Math.abs(P.p - P.p2) < 1e-9 ? "stays 1" : "goes to 0"),
    },
  ],
};

// Part 5.3: the learner, with Laplace's rule. After h heads in n tosses the gap is (n + 1) times
// the binomial chance of h heads.
const learnerLog = (n, h, p) => Math.log(n + 1) + logPmf(n, h, p);
export function learnerAt(n, p) {
  return cached(`lrn ${n} ${p}`, () => {
    const s = gapStats(n, p, (h) => learnerLog(n, h, p), [10, 1]);
    const mode = Math.min(n, Math.floor((n + 1) * p));
    return { typical: s.middle, logMean: s.logMean, meanLog: s.meanLog, largest: learnerLog(n, mode, p), below10: s.below[0], below1: s.below[1] };
  });
}
const rootRule = (c, p) => `${(c / Math.sqrt(p * (1 - p))).toFixed(2)}√n`;

SPECS["5.3"] = {
  title: "As n grows: the learner, and a gambler with a steady stake",
  note:
    "The learner knows nothing about the coin, guesses the chance of a head with Laplace's rule, and stakes as if the guess were right. The steady gambler stakes f on heads on every toss. Top, on a log scale: the typical gap of each, which is Kelly's money divided by theirs in the game in the middle. Bottom: the chance that each one is ahead of Kelly. The tosses run on a log scale, up to 100,000.",
  n: { label: "Tosses, n", max: N5, value: 1000 },
  params: [P3_SLIDER, { ...F_SLIDER(0.3, 0.9), label: "The steady stake, f" }],
  panels: [
    {
      kind: "log",
      label: "the typical gap",
      hline: 0,
      series: [
        { label: "learner", colour: "c1", f: (n, P) => learnerAt(n, P.p).typical },
        { label: "steady stake", colour: "c2", f: (n, P) => steady(n, P.f, P.p).typical },
      ],
    },
    {
      kind: "prob",
      label: "chance of being ahead of Kelly",
      series: [
        { label: "learner", colour: "c1", f: (n, P) => learnerAt(n, P.p).below1 },
        { label: "steady stake", colour: "c2", f: (n, P) => steady(n, P.f, P.p).ahead.p },
      ],
    },
  ],
  tiles: [
    { label: "The learner's typical gap", value: (n, P) => fmtGap(learnerAt(n, P.p).typical), limit: (P) => `grows without limit, like ${rootRule(0.318, P.p)}` },
    {
      label: "Tosses that the learner is behind Kelly",
      value: (n, P) => fmtBehind(tossesBehind(learnerAt(n, P.p).typical, P.p)),
      limit: (P) =>
        P.p <= 0.5 + 1e-9 ? "Kelly does not play this coin" : `grows without limit, by about ${fmtBehind(tossesBehind(Math.LN2 / 2, P.p))} each time n doubles`,
    },
    {
      label: "The steady gambler's typical gap",
      value: (n, P) => fmtGap(steady(n, P.f, P.p).typical),
      limit: (P) => (isKelly(P.f, P.p) ? "stays 1" : `grows without limit, by about ×${Math.exp(shortfall(P.f, P.p)).toFixed(4)} a toss`),
    },
    {
      label: "Tosses that the steady gambler is behind Kelly",
      value: (n, P) => fmtBehind(tossesBehind(steady(n, P.f, P.p).typical, P.p)),
      limit: (P) =>
        P.p <= 0.5 + 1e-9
          ? "Kelly does not play this coin"
          : isKelly(P.f, P.p)
            ? "stays 0"
            : `grows without limit, by about ${Number((shortfall(P.f, P.p) / growthStar(P.p)).toPrecision(2))} a toss`,
    },
    { label: "Chance that the learner is ahead of Kelly", value: (n, P) => fmtChance(chanceOf(learnerAt(n, P.p).below1)), limit: () => "goes to 0, slowly" },
    { label: "Chance that the steady gambler is ahead of Kelly", value: (n, P) => fmtChance(steady(n, P.f, P.p).ahead), limit: (P) => (isKelly(P.f, P.p) ? "stays 0" : "goes to 0") },
  ],
};

// Part 5.4: a splitter with a list of K + 1 candidates, the coins with j/K heads for j = 0 to K.
// After h heads in n tosses the gap is (K + 1) p^h q^t divided by the sum over the list of
// θ^h (1 - θ)^t. The learner is the splitter whose list is every number between 0 and 1.
export const LIST_KS = [2, 4, 5, 10, 20, 100, 1000];
const powLog = (h, t, th) => (h === 0 ? 0 : h * Math.log(th)) + (t === 0 ? 0 : t * Math.log1p(-th));
// The terms rise and then fall along the list, with the top near θ = h/n. They are added outward
// from there until they are too small to count in double precision. With `under`, it returns the
// log of the length of the list minus the gap instead, for a true coin on the list: that is the
// share of the bottom that the other candidates hold, times the length.
export function listLog(n, h, p, K, under = false) {
  const t = n - h;
  const j0 = Math.round((K * h) / n);
  const jTrue = Math.round(p * K);
  let top = -Infinity;
  const terms = [];
  const others = [];
  for (const dir of [-1, 1])
    for (let j = dir < 0 ? j0 : j0 + 1; j >= 0 && j <= K; j += dir) {
      const v = powLog(h, t, j / K);
      if (v > top) top = v;
      terms.push(v);
      if (j !== jTrue) others.push(v);
      if (v < top - 745) break;
    }
  if (under) return Math.log(K + 1) + lse(others) - lse(terms);
  return Math.log(K + 1) + powLog(h, t, p) - lse(terms);
}
// a gap just below its bound, given by the log of the bound minus it: 21.1, 101 − 0.066,
// 101 − 7.0 × 10⁻⁶
function fmtNear(bound, lu, lg) {
  const d = Math.exp(lu);
  const b = bound.toLocaleString("en-US");
  return d < 0.001 ? `${b} − ${sci(lu / Math.LN10)}` : d < 0.5 ? `${b} − ${String(Number(d.toPrecision(2)))}` : fmtGap(lg);
}
export const onList = (p, K) => Math.abs(p * K - Math.round(p * K)) < 1e-9;
export function listAt(n, p, K) {
  return cached(`lst ${n} ${p} ${K}`, () => {
    const s = gapStats(n, p, (h) => listLog(n, h, p, K));
    const [lo, hi] = heldHeads(n, p);
    let better = 0;
    for (let h = lo; h <= hi; h++) if (listLog(n, h, p, K) < learnerLog(n, h, p) - 1e-12) better += Math.exp(logPmf(n, h, p));
    // Gaps a hair below the length tie in double precision, so the games are lined up by how far
    // below the length they are: the larger the gap, the smaller that distance.
    const under = onList(p, K) ? listLog(n, gapStats(n, p, (h) => -listLog(n, h, p, K, true)).middleH, p, K, true) : NaN;
    return { typical: s.middle, under, better };
  });
}

SPECS["5.4"] = {
  title: "As n grows: a list with an end, and the learner",
  note:
    "A splitter's list holds coins spread evenly from 0% to 100% heads (with 101 candidates, the coins with 0%, 1%, 2% and so on), and the splitter gives each candidate's Kelly gambler the same share of a dollar. The learner follows Laplace's rule. Top, on a log scale: the typical gap of each, and, dashed, the length of the list, which the splitter's gap never passes when the true coin is on the list. Bottom: the chance that the splitter's gap is smaller than the learner's, in the same game. The tosses run on a log scale, up to 100,000.",
  n: { label: "Tosses, n", max: N5, value: 1000 },
  params: [
    P3_SLIDER,
    { key: "K", label: "Candidates on the list", min: 0, max: LIST_KS.length - 1, step: 1, value: 5, fmt: (i) => (LIST_KS[i] + 1).toLocaleString("en-US") },
  ],
  panels: [
    {
      kind: "log",
      label: "the gap",
      hline: 0,
      series: [
        { label: "with the list", colour: "c3", f: (n, P) => listAt(n, P.p, LIST_KS[P.K]).typical },
        { label: "the learner", colour: "c1", f: (n, P) => learnerAt(n, P.p).typical },
        { label: "the length of the list", colour: "c3", dash: true, f: (n, P) => Math.log(LIST_KS[P.K] + 1) },
      ],
    },
    { kind: "prob", label: "chance", series: [{ label: "the list does better than the learner", colour: "c3", f: (n, P) => listAt(n, P.p, LIST_KS[P.K]).better }] },
  ],
  tiles: [
    {
      label: "The typical gap with the list",
      value: (n, P) => {
        const a = listAt(n, P.p, LIST_KS[P.K]);
        return Number.isNaN(a.under) ? fmtGap(a.typical) : fmtNear(LIST_KS[P.K] + 1, a.under, a.typical);
      },
      limit: (P) =>
        onList(P.p, LIST_KS[P.K])
          ? `closes in on ${(LIST_KS[P.K] + 1).toLocaleString("en-US")}, the length of the list`
          : `grows without limit: ${pct2(P.p)} is not on the list`,
    },
    { label: "The learner's typical gap", value: (n, P) => fmtGap(learnerAt(n, P.p).typical), limit: (P) => `grows without limit, like ${rootRule(0.318, P.p)}` },
    {
      label: "Chance that the list does better than the learner",
      value: (n, P) => fmtChance(chanceOf(listAt(n, P.p, LIST_KS[P.K]).better)),
      limit: (P) => (onList(P.p, LIST_KS[P.K]) ? "goes to 1" : "goes to 0"),
    },
    {
      label: "The most that the gap with the list can be",
      value: (n, P) => (onList(P.p, LIST_KS[P.K]) ? (LIST_KS[P.K] + 1).toLocaleString("en-US") : "no limit"),
      hint: (P) => (onList(P.p, LIST_KS[P.K]) ? "the length of the list: the true coin is on it" : "the true coin is not on the list"),
    },
  ],
};


// --- Part 6: the race to a goal -------------------------------------------------------------

// A coin on which one tail takes back exactly two heads: 2p is the golden ratio, 2q = 1/(2p)^2.
export const GOLDEN = (1 + Math.sqrt(5)) / 4;
const isGolden = (p) => Math.abs(p - GOLDEN) < 1e-9;

// Gamblers as the race wants them: the log of the money after h heads and t tails from $1, and
// the shortfall of the stake they choose next. On the golden coin Kelly's climb is kept on its
// lattice, so that a goal on it is hit exactly and not missed by a rounding.
export function kellyBettor(p) {
  const up = Math.log(2 * p);
  if (isGolden(p)) return { climb: (h, t) => up * (h - 2 * t), short: () => 0 };
  const down = Math.log(2 * (1 - p));
  return { climb: (h, t) => up * h + down * t, short: () => 0 };
}
export function steadyBettor(f, p) {
  const win = Math.log1p(f);
  const lose = Math.log1p(-f);
  const s = shortfall(f, p);
  return { climb: (h, t) => win * h + lose * t, short: () => s };
}

// The crowd of Part 6.2, toss by toss. Everybody starts with $1 and races to the goal e^y. After
// each toss n up to nMax: the chance that the race is over and the chance that it is not; the
// mean number of tosses when a referee stops every race at toss n, which is the sum of the
// chances of still racing before each toss; the mean distance covered by then, where a race that
// is over counts with the place where it landed; and the mean sum of the shortfalls by then.
// racing[i] is the chance of lo + i heads without having reached the goal.
const RACE_TINY = 1e-280;
export function raceCurve({ climb, short }, y, p, nMax) {
  const q = 1 - p;
  const over = new Float64Array(nMax + 1);
  const still = new Float64Array(nMax + 1);
  const sofar = new Float64Array(nMax + 1);
  const covered = new Float64Array(nMax + 1);
  const shorts = new Float64Array(nMax + 1);
  let racing = new Float64Array(64);
  racing[0] = 1;
  let lo = 0;
  let hi = 0;
  let arrived = 0;
  let landed = 0;
  let tosses = 0;
  let shortfalls = 0;
  for (let n = 0; ; n++) {
    let left = 0;
    let climbing = 0;
    let next = 0;
    for (let h = lo; h <= hi; h++) {
      const r = racing[h - lo];
      if (r === 0) continue;
      left += r;
      climbing += r * climb(h, n - h);
      next += r * short(h, n - h);
    }
    over[n] = arrived;
    still[n] = left;
    sofar[n] = tosses;
    covered[n] = landed + climbing;
    shorts[n] = shortfalls;
    if (n === nMax) break;
    if (left === 0) {
      // everybody is home, and nothing changes any more
      over.fill(arrived, n + 1);
      sofar.fill(tosses, n + 1);
      covered.fill(landed, n + 1);
      shorts.fill(shortfalls, n + 1);
      break;
    }
    tosses += left; // everybody who is still racing makes toss n + 1
    shortfalls += next;
    const size = hi - lo + 2;
    if (size > racing.length) {
      const bigger = new Float64Array(2 * size);
      bigger.set(racing.subarray(0, hi - lo + 1));
      racing = bigger;
    }
    racing[size - 1] = 0;
    for (let i = size - 1; i > 0; i--) racing[i] = p * racing[i - 1] + q * racing[i];
    racing[0] *= q;
    hi += 1;
    for (let h = lo; h <= hi; h++) {
      const r = racing[h - lo];
      if (r === 0) continue;
      const c = climb(h, n + 1 - h);
      if (c >= y) {
        arrived += r;
        landed += r * c;
        racing[h - lo] = 0;
      }
    }
    while (hi > lo && racing[hi - lo] <= RACE_TINY) hi -= 1;
    let drop = 0;
    while (drop < hi - lo && racing[drop] <= RACE_TINY) drop += 1;
    if (drop > 0) {
      racing.copyWithin(0, drop, hi - lo + 1);
      lo += drop;
    }
    if (hi === lo && racing[0] <= RACE_TINY) racing[0] = 0;
  }
  return { over, still, sofar, covered, shorts };
}

// The curves are long arrays, so they get a small cache of their own.
const curveCache = new Map();
function curveOf(key, make) {
  if (!curveCache.has(key)) {
    if (curveCache.size > 24) curveCache.delete(curveCache.keys().next().value);
    curveCache.set(key, make());
  }
  return curveCache.get(key);
}
const N6 = 10000;
const kellyRace = (p, e) => curveOf(`k ${p} ${e}`, () => raceCurve(kellyBettor(p), e * Math.LN10, p, N6));
const steadyRace = (f, p, e) => curveOf(`s ${f} ${p} ${e}`, () => raceCurve(steadyBettor(f, p), e * Math.LN10, p, N6));
// The whole race, to the end, for the limits: a referee at toss 10,000 still cuts a sliver off the slow ones.
const kellyBill = (p, e) => curveOf(`kb ${p} ${e}`, () => raceBill(kellyBettor(p), e * Math.LN10, { p, tol: 1e-13 }));
const steadyBill = (f, p, e) => curveOf(`sb ${f} ${p} ${e}`, () => raceBill(steadyBettor(f, p), e * Math.LN10, { p, tol: 1e-13 }));
const overBy = (c, n) => ({ p: c.over[n], q: c.still[n], logp: Math.log(c.over[n]), logq: Math.log(c.still[n]) });

// Kelly's money after n tosses is (2p)^N_n (2q)^(n - N_n). It is at or past the goal e^y when the
// heads are at least (y + n log(1/2q)) / log(p/q), which is this share of the n tosses.
export const goalShare = (n, p, y) => (y - n * Math.log(2 * (1 - p))) / (n * Math.log(p / (1 - p)));
const goalHeads = (n, p, y) => Math.ceil(goalShare(n, p, y) * n - 1e-9);
export const atGoal = (n, p, y) => headsAtLeast(n, goalHeads(n, p, y), p);
// the share of heads that leaves Kelly's money where it started, which goalShare closes in on
const kellyLevel = (p) => -Math.log(2 * (1 - p)) / Math.log(p / (1 - p));
const logKellyMiddle = (n, p) => {
  const h = medianHeads(n, p);
  return h * Math.log(2 * p) + (n - h) * Math.log(2 * (1 - p));
};
const goalOf = (P) => fmtGoal(Math.pow(10, P.e));
const GOAL_SLIDER = (value) => ({ key: "e", label: "The goal, starting from $1", min: 1, max: 12, step: 1, value, fmt: (e) => fmtGoal(Math.pow(10, e)) });
const P6_SLIDER = { key: "p", label: "Chance of heads, p", min: 0.55, max: 0.75, step: 0.01, value: 0.6, fmt: two };
const fmtTosses = (v) => v.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });

SPECS["6.1"] = {
  title: "As n grows: when Kelly's race is over",
  note:
    "Kelly races from $1 to the goal. Top, on a log scale: Kelly's money in the middle game, (2p)^N × (2q)^(n − N) with the middle number of heads N, and the mean, [1 + (p − q)^2]^n. The flat dashed line is the goal, and the dotted line, once the curves reach it, is what the whole world produced in 2025. Bottom: the chance that the race is over by toss n, and the chance that Kelly holds the goal or more at toss n. The first is larger, because a gambler who reached the goal earlier may have fallen back below it. The tosses run on a log scale.",
  n: { label: "Tosses, n", max: N6, value: 100 },
  params: [P6_SLIDER, GOAL_SLIDER(6)],
  panels: [
    {
      kind: "log",
      label: "Kelly's money",
      hlineOf: (P) => P.e * Math.LN10,
      world: true,
      series: [
        { label: "the middle game", colour: "c1", f: (n, P) => logKellyMiddle(n, P.p) },
        { label: "the mean", colour: "c3", dash: true, f: (n, P) => n * Math.log1p((2 * P.p - 1) ** 2) },
      ],
    },
    {
      kind: "prob",
      label: "chance",
      series: [
        { label: "the race is over by toss n", colour: "c1", f: (n, P) => kellyRace(P.p, P.e).over[n] },
        { label: "at or past the goal at toss n", colour: "c3", dash: true, f: (n, P) => atGoal(n, P.p, P.e * Math.LN10).p },
      ],
    },
  ],
  tiles: [
    { label: "Chance that the race is over by toss n", value: (n, P) => fmtChance(overBy(kellyRace(P.p, P.e), n)), limit: () => "goes to 1" },
    { label: "Chance that Kelly holds the goal or more at toss n", value: (n, P) => fmtChance(atGoal(n, P.p, P.e * Math.LN10)), limit: () => "goes to 1" },
    {
      label: "Heads that this takes",
      value: (n, P) => {
        const heads = goalHeads(n, P.p, P.e * Math.LN10);
        const of = n.toLocaleString("en-US");
        return heads > n ? `more than ${of}` : `${heads.toLocaleString("en-US")} of ${of}`;
      },
      limit: (P) => `closes in on ${pct1(kellyLevel(P.p))} of the tosses, and the coin gives ${pct(P.p)}`,
    },
    {
      label: "Kelly's money in the middle game",
      value: (n, P) => dollars(logKellyMiddle(n, P.p)),
      log: (n, P) => logKellyMiddle(n, P.p),
      limit: () => "grows without limit",
    },
    {
      label: "The mean length of the race",
      value: (n, P) => fmtTosses(kellyBill(P.p, P.e).tosses),
      hint: (P) => `${fmtTosses((P.e * Math.LN10) / growthStar(P.p))} to the goal, and the rest is the overshoot`,
    },
  ],
};

// Part 6.2: a referee stops every race at toss n. On the 60% coin, your gambler always stakes f.
const P_RACE = 0.6;
SPECS["6.2"] = {
  title: "As n grows: the bill when a referee stops the race",
  note:
    "Your gambler always stakes f on the 60% coin and races from $1 to the goal. A referee stops every race at toss n, whether it is over or not. Top, in tosses: the mean number of tosses that your gambler has made by then; the mean distance covered by then, divided by Kelly's speed μ*, where a race that is over counts with where it landed; and the mean sum of the shortfalls by then, divided by μ*. The first is always the sum of the other two. Bottom: the share of the crowd that is still racing at toss n, for your gambler and for Kelly. The tosses run on a log scale.",
  n: { label: "The referee stops at toss n", max: N6, value: 500 },
  params: [{ key: "f", label: "Your gambler always stakes", min: 0.1, max: 0.3, step: 0.01, value: 0.3, fmt: pct }, GOAL_SLIDER(6)],
  panels: [
    {
      kind: "lin",
      label: "your gambler, in tosses",
      series: [
        { label: "tosses so far", colour: "c1", f: (n, P) => steadyRace(P.f, P_RACE, P.e).sofar[n] },
        { label: "distance ÷ μ*", colour: "c3", dash: true, f: (n, P) => steadyRace(P.f, P_RACE, P.e).covered[n] / growthStar(P_RACE) },
        { label: "shortfalls ÷ μ*", colour: "c2", dash: true, f: (n, P) => steadyRace(P.f, P_RACE, P.e).shorts[n] / growthStar(P_RACE) },
      ],
    },
    {
      kind: "prob",
      label: "still racing",
      series: [
        { label: "your gambler", colour: "c1", f: (n, P) => steadyRace(P.f, P_RACE, P.e).still[n] },
        { label: "Kelly", colour: "c3", dash: true, f: (n, P) => kellyRace(P_RACE, P.e).still[n] },
      ],
    },
  ],
  tiles: [
    {
      label: "The mean number of tosses so far",
      value: (n, P) => fmtTosses(steadyRace(P.f, P_RACE, P.e).sofar[n]),
      limit: (P) => `closes in on ${fmtTosses(steadyBill(P.f, P_RACE, P.e).tosses)}, the mean length of the race`,
    },
    {
      label: "The mean distance covered so far ÷ μ*",
      value: (n, P) => fmtTosses(steadyRace(P.f, P_RACE, P.e).covered[n] / growthStar(P_RACE)),
      limit: (P) => `closes in on ${fmtTosses((P.e * Math.LN10) / growthStar(P_RACE) + steadyBill(P.f, P_RACE, P.e).past)}: the way to the goal and past it`,
    },
    {
      label: "The mean sum of the shortfalls so far ÷ μ*",
      value: (n, P) => fmtTosses(steadyRace(P.f, P_RACE, P.e).shorts[n] / growthStar(P_RACE)),
      limit: (P) => `closes in on ${fmtTosses(steadyBill(P.f, P_RACE, P.e).short)}`,
    },
    {
      label: "The share still racing",
      value: (n, P) => fmtChance(flip(overBy(steadyRace(P.f, P_RACE, P.e), n))),
      limit: () => "goes to 0",
    },
  ],
};

// Part 6.3: the right side of Breiman's Theorem 1, summed only up to toss n. The mean shortfalls
// of tosses 1 to n add up to the mean log of the gap after n tosses (Part 5.5), and divided by
// mu* they are tosses.
const sumSplitter = (n, p) => splitterAt(n, p, 1 - p).meanLog;
const sumLearner = (n, p) => learnerAt(n, p).meanLog;
const sumSteady = (n, f, p) => n * shortfall(f, p);
const fmtLater = (v) => (v < 0.05 ? "0" : v < 100 ? v.toFixed(1) : Math.round(v).toLocaleString("en-US"));
SPECS["6.3"] = {
  title: "As n grows: Breiman's sum, up to toss n",
  note:
    "The mean shortfalls of tosses 1 to n, added up and divided by Kelly's speed μ*, for three rivals: the splitter, who knows that the chance of heads is p or 1 − p; the learner, who uses Laplace's rule; and your gambler, who always stakes f. Theorem 1 takes this sum over the whole endless game, and that is how many tosses later than Kelly a rival reaches a goal that is far away. The flat dashed line is the splitter's limit, log 2 / μ*. The tosses and the tosses later than Kelly both run on a log scale.",
  n: { label: "Tosses, n", max: N6, value: 100 },
  params: [{ ...P6_SLIDER, step: 0.05 }, { key: "f", label: "Your gambler always stakes", min: 0.1, max: 0.3, step: 0.01, value: 0.3, fmt: pct }],
  panels: [
    {
      kind: "log",
      label: "tosses later than Kelly",
      hlineOf: (P) => Math.log(Math.LN2 / growthStar(P.p)),
      series: [
        { label: "the splitter", colour: "c3", f: (n, P) => Math.log(sumSplitter(n, P.p) / growthStar(P.p)) },
        { label: "the learner", colour: "c1", f: (n, P) => Math.log(sumLearner(n, P.p) / growthStar(P.p)) },
        { label: "your gambler", colour: "c2", dash: true, f: (n, P) => Math.log(sumSteady(n, P.f, P.p) / growthStar(P.p)) },
      ],
    },
  ],
  tiles: [
    { label: "The splitter, in tosses", value: (n, P) => fmtLater(sumSplitter(n, P.p) / growthStar(P.p)), limit: (P) => `closes in on log 2 / μ* = ${(Math.LN2 / growthStar(P.p)).toFixed(1)}` },
    {
      label: "The learner, in tosses",
      value: (n, P) => fmtLater(sumLearner(n, P.p) / growthStar(P.p)),
      limit: (P) => `grows without limit, by about ${(Math.LN10 / (2 * growthStar(P.p))).toFixed(0)} each time n is ten times as large`,
    },
    {
      label: "Your gambler, in tosses",
      value: (n, P) => fmtLater(sumSteady(n, P.f, P.p) / growthStar(P.p)),
      limit: (P) => (shortfall(P.f, P.p) < 1e-12 ? "stays 0: this is Kelly's stake" : `grows without limit, by ${(shortfall(P.f, P.p) / growthStar(P.p)).toFixed(3)} with every toss`),
    },
    {
      label: "The goal of a race whose floor is n tosses",
      value: (n, P) => dollars(n * growthStar(P.p)),
      log: (n, P) => n * growthStar(P.p),
      hint: () => "e to the power n μ*, from $1",
    },
  ],
};

// Part 6.4: the two-thirds game from $14 to $36. A win, with chance 2/3, pays two dollars for every
// dollar bet. The first bet is b dollars, and after it comes the threshold rule at $20: stake half
// below $20, and from $20 on bet to the goal. Every amount here is a whole number of dollars divided
// by a power of 2. A double holds it exactly, except on paths far too rare to count, so each amount is kept
// apart under its own key.
export const HAYES6 = { p: 2 / 3, start: 14, goal: 36, threshold: 20 };
export function firstBetRace(b, nMax = 1000) {
  const { p, start, goal, threshold } = HAYES6;
  const q = 1 - p;
  const over = new Float64Array(nMax + 1);
  const still = new Float64Array(nMax + 1);
  const sofar = new Float64Array(nMax + 1);
  let now = new Map([[start, 1]]);
  let arrived = 0;
  let tosses = 0;
  still[0] = 1;
  for (let n = 1; n <= nMax; n++) {
    let left = 0;
    for (const w of now.values()) left += w;
    tosses += left;
    const next = new Map();
    const add = (a, w) => {
      if (a >= goal - 1e-9) arrived += w;
      else if (w > RACE_TINY) next.set(a, (next.get(a) || 0) + w);
    };
    for (const [a, w] of now) {
      const bet = n === 1 ? b : a < threshold ? a / 2 : (goal - a) / 2;
      add(a + 2 * bet, p * w);
      add(a - bet, q * w);
    }
    now = next;
    let rest = 0;
    for (const w of now.values()) rest += w;
    over[n] = arrived;
    still[n] = rest;
    sofar[n] = tosses;
  }
  return { over, still, sofar };
}
const N64 = 1000;
const betRace = (b) => curveOf(`b ${b}`, () => firstBetRace(b, N64));
const fmtPlays = (v) => v.toFixed(2);
SPECS["6.4"] = {
  title: "As n grows: your first bet from $14",
  note:
    "The two-thirds game: a win, with chance 2/3, brings two dollars for every dollar that you bet. You hold $14, and the goal is $36. You choose the first bet. After it you play the threshold rule at $20: you stake half below $20, and from $20 on you bet to the goal. Top: the chance that you are at the goal by play n, for your first bet and, dashed, for the bet to the goal at once, $11. Bottom: the mean number of plays so far, if a referee stops every race at play n. The plays run on a log scale.",
  n: { label: "Plays, n", axis: "plays, n", max: N64, value: 2 },
  params: [{ key: "b", label: "Your first bet", min: 1, max: 11, step: 1, value: 5, fmt: (b) => "$" + b }],
  panels: [
    {
      kind: "prob",
      label: "chance of being at $36",
      series: [
        { label: "your first bet", colour: "c1", f: (n, P) => betRace(P.b).over[n] },
        { label: "the bet to the goal, $11", colour: "c3", dash: true, f: (n) => betRace(11).over[n] },
      ],
    },
    {
      kind: "lin",
      label: "mean plays so far",
      series: [
        { label: "your first bet", colour: "c1", f: (n, P) => betRace(P.b).sofar[n] },
        { label: "the bet to the goal, $11", colour: "c3", dash: true, f: (n) => betRace(11).sofar[n] },
      ],
    },
  ],
  tiles: [
    { label: "Your first bet: chance of being at $36 by play n", value: (n, P) => fmtChance(overBy(betRace(P.b), n)), limit: () => "goes to 1" },
    { label: "The bet to the goal: chance of being at $36 by play n", value: (n) => fmtChance(overBy(betRace(11), n)), limit: () => "goes to 1" },
    {
      label: "Your first bet: mean plays so far",
      value: (n, P) => fmtPlays(betRace(P.b).sofar[n]),
      limit: (P) => `closes in on ${fmtPlays(betRace(P.b).sofar[N64])}, the mean number of plays`,
    },
    { label: "The bet to the goal: mean plays so far", value: (n) => fmtPlays(betRace(11).sofar[n]), limit: () => `closes in on ${fmtPlays(betRace(11).sofar[N64])}` },
  ],
};

// Part 6.5: Kelly above the floor, as the goal moves away. A race whose floor is n tosses has the
// goal e^(n mu*). Kelly's mean is the floor plus the mean overshoot divided by mu*, and nobody's
// mean is below the floor, so that is the most that looking at the goal can save.
export const COINS6 = [0.55, 0.6, 0.65, 0.7, 0.75, GOLDEN];
const fmtCoin = (p) => (isGolden(p) ? "0.809, the golden coin" : two(p));
// On the 60% coin a path with exactly 60% heads lands right on the goal e^(n mu*) when 0.6n is a whole
// number. It has reached the goal, S >= x, so a climb that misses y only by a rounding counts.
export const kellyAbove = (n, p) => curveOf(`a ${n} ${p}`, () => raceBill(kellyBettor(p), n * growthStar(p) - 1e-9, { p }).past);
// Where it settles: the mean overshoot far from the start is E[H^2] / (2 E[H]), with H the height
// of a new record, the first climb above 0 (Part 6.3's buses). Undefined on a lattice coin.
export function aboveLimit(p) {
  if (isGolden(p)) return NaN;
  return curveOf(`lim ${p}`, () => {
    const { climb } = kellyBettor(p);
    const q = 1 - p;
    let racing = new Map([[0, 1]]);
    let m1 = 0;
    let m2 = 0;
    for (let n = 0; racing.size > 0 && n < 100000; n++) {
      const next = new Map();
      for (const [h, w] of racing) {
        for (const [h2, w2] of [
          [h + 1, p * w],
          [h, q * w],
        ]) {
          const c = climb(h2, n + 1 - h2);
          if (c > 0) {
            m1 += w2 * c;
            m2 += w2 * c * c;
          } else if (w2 > 1e-18) next.set(h2, (next.get(h2) || 0) + w2);
        }
      }
      racing = next;
    }
    return m2 / (2 * m1) / growthStar(p);
  });
}
SPECS["6.5"] = {
  title: "As n grows: what looking at the goal can save",
  note:
    "A race from $1 whose floor is n tosses: its goal is e to the power n μ*. No strategy needs fewer tosses on average than the floor. The solid line is how many tosses Kelly needs on top of it, which is Kelly's mean overshoot divided by μ*, and so the most that any strategy that looks at the goal can save. The dashed line is where it settles when the goal is far away. On the golden coin one tail takes back exactly two heads, and it never settles. The floors run on a log scale.",
  n: { label: "The floor, n tosses", axis: "the floor, n tosses", max: N64, value: 10 },
  params: [{ key: "c", label: "The coin's chance of heads", min: 0, max: COINS6.length - 1, step: 1, value: 1, fmt: (i) => fmtCoin(COINS6[i]) }],
  panels: [
    {
      kind: "lin",
      label: "Kelly's tosses above the floor",
      series: [
        { label: "Kelly", colour: "c1", f: (n, P) => kellyAbove(n, COINS6[P.c]) },
        { label: "where it settles", colour: "c3", dash: true, f: (n, P) => aboveLimit(COINS6[P.c]) },
      ],
    },
  ],
  tiles: [
    {
      label: "Kelly's mean number of tosses above the floor",
      value: (n, P) => kellyAbove(n, COINS6[P.c]).toFixed(2),
      limit: (P) => (isGolden(COINS6[P.c]) ? "never settles: on this coin a tail takes back exactly two heads" : `settles at ${aboveLimit(COINS6[P.c]).toFixed(2)}`),
    },
    {
      label: "As a share of Kelly's race",
      value: (n, P) => pct2(kellyAbove(n, COINS6[P.c]) / (n + kellyAbove(n, COINS6[P.c]))),
      limit: () => "goes to 0",
    },
    {
      label: "The most that Kelly can be above the floor",
      value: (n, P) => (Math.log(2 * COINS6[P.c]) / growthStar(COINS6[P.c])).toFixed(2),
      hint: () => "log 2p / μ*: Kelly lands less than one head past the goal",
    },
    {
      label: "The goal of this race",
      value: (n, P) => dollars(n * growthStar(COINS6[P.c])),
      log: (n, P) => n * growthStar(COINS6[P.c]),
      hint: () => "e to the power n μ*, from $1",
    },
  ],
};

// --- Part 7: a deadline ------------------------------------------------------------------
// From here n counts the tosses LEFT before the bell, not the tosses made. The goal is $1,000,
// and you hold x dollars. A ticket on one sequence of the n tosses costs $1,000 / 2^n
// (Part 7.1), and the tickets with the fewest tails are the likeliest. Everything is worked out
// in logs, so that 100,000 tosses and chances of 10^-300 keep their digits.
const GOAL7 = 1000;
const N7 = 1000;
const N73 = 10000;
const N74 = 100000;

// The allowance that x dollars buy with n tosses left: the most tails j for which all the
// tickets with at most j tails cost no more than x (j = -1: not even the ticket with no tail).
// logF is the log of the fair coin's chance of at most j tails, which is the price of these
// tickets as a share of the goal, and logExtra the log of the number of tickets with j + 1
// tails that the rest of the money buys. Up to 60 tosses the tickets are counted exactly.
export function allowance(n, x) {
  if (n <= 60) {
    const kappa = (BigInt(Math.round(x)) << BigInt(n)) / 1000n; // floor(x 2^n / 1000)
    let c = 1n;
    let total = 0n;
    let j = -1;
    for (let t = 0; t <= n; t++) {
      if (total + c > kappa) break;
      total += c;
      j = t;
      c = (c * BigInt(n - t)) / BigInt(t + 1);
    }
    const extra = Number(kappa - total);
    return {
      j,
      logF: total === 0n ? -Infinity : Math.log(Number(total)) - n * Math.LN2,
      logExtra: extra > 0 ? Math.log(extra) : -Infinity,
      kappa,
    };
  }
  const xi = x / GOAL7;
  const lxi = Math.log(xi);
  let lp = -n * Math.LN2; // the fair coin's chance of t tails, from t = 0
  let lF = -Infinity;
  let j = -1;
  for (let t = 0; t <= n; t++) {
    const next = lae(lF, lp);
    if (next > lxi + 1e-12) break;
    lF = next;
    j = t;
    lp += Math.log((n - t) / (t + 1));
  }
  const rest = xi - Math.exp(lF);
  return { j, logF: lF, logExtra: rest > 0 ? n * Math.LN2 + Math.log(rest) : -Infinity, kappa: null };
}

// The best chance to hold $1,000 at the bell from x dollars: every sequence with at most j
// tails, and the tickets with j + 1 tails that the rest of the money buys.
export function bestChance7(n, x, p) {
  if (x >= GOAL7) return { p: 1, q: 0, logp: 0, logq: -Infinity, j: n };
  const a = allowance(n, x);
  const base = headsAtLeast(n, n - a.j, p);
  const logTicket = (n - a.j - 1) * Math.log(p) + (a.j + 1) * Math.log1p(-p);
  const L = a.j < n ? Math.exp(a.logExtra + logTicket) : 0;
  if (!(L > 0)) return { ...base, j: a.j };
  const share = Math.min(1, L / base.q);
  return {
    p: base.p + L,
    q: Math.max(0, base.q - L),
    logp: Math.log(base.p + L),
    logq: share < 1 ? base.logq + Math.log1p(-share) : -Infinity,
    j: a.j,
  };
}

// The fewest heads in n tosses that carry Kelly from x to $1,000 or more at the bell. Kelly
// plays on to the bell, and a tie counts as there.
export function kellyNeeds(n, x, p) {
  const up = Math.log(2 * p);
  const down = Math.log(2 * (1 - p));
  return Math.max(0, Math.ceil((Math.log(GOAL7 / x) - n * down) / (up - down) - 1e-12));
}
export const kellyChance7 = (n, x, p) => headsAtLeast(n, kellyNeeds(n, x, p), p);

// Kelly who stops at the goal: for every n up to `max`, the log of the chance that Kelly has not
// held $1,000 after any of the first n tosses, starting from half of it. The recursion keeps the
// chance of every number of heads that has not been enough so far, drops the numbers that no
// longer count, and scales the rest, so that 100,000 tosses neither take long nor run into 0.
export function stopsLogMiss(p, max = N74, need = Math.LN2) {
  const q = 1 - p;
  const up = Math.log(2 * p);
  const down = Math.log(2 * q);
  const out = new Float64Array(max + 1);
  const way = new Float64Array(max + 2);
  way[0] = 1;
  let lo = 0;
  let hi = 0;
  let scale = 0;
  for (let n = 1; n <= max; n++) {
    const top = Math.ceil((need - n * down) / (up - down) - 1e-12) - 1; // the most heads that are not enough
    way[hi + 1] = 0;
    hi = Math.min(hi + 1, top);
    let sum = 0;
    for (let h = hi; h > lo; h--) {
      const v = way[h] * q + way[h - 1] * p;
      way[h] = v;
      sum += v;
    }
    way[lo] *= q;
    sum += way[lo];
    while (lo < hi && way[lo] < 1e-18 * sum) way[lo++] = 0;
    out[n] = scale + Math.log(sum);
    if (sum < 1e-200) {
      for (let h = lo; h <= hi; h++) way[h] /= sum;
      scale += Math.log(sum);
    }
  }
  return out;
}
const stopsCurve = (p) => cached(`stops7-${p}`, () => stopsLogMiss(p));
export function kellyStops7(n, p) {
  const logq = stopsCurve(p)[n];
  const chance = logq > -1e-12 ? 0 : -Math.expm1(logq); // the sum of a chance that is 1 may miss it by rounding
  return { p: chance, q: Math.exp(logq), logp: chance > 0 ? Math.log(chance) : -Infinity, logq };
}

// The best bet with n tosses left: just enough to land on the nearest stepping stone of the
// next row, which is the side of a triangle on the row's interval that holds x (Part 7.3).
export function bestBet(n, x) {
  if (n < 1 || x <= 0 || x >= GOAL7) return 0;
  const m = n - 1;
  const xi = x / GOAL7;
  let lp = -m * Math.LN2;
  let F = 0;
  for (let t = 0; t <= m; t++) {
    const next = F + Math.exp(lp);
    if (next >= xi) return nearZero(GOAL7 * Math.min(xi - F, next - xi));
    F = next;
    lp += Math.log((m - t) / (t + 1));
  }
  return nearZero(GOAL7 * Math.min(xi - F, 1 - xi));
}
// On a stone the bet is 0; the sum of the fair chances misses it by rounding, by up to 10^-9
// dollars at 10,000 tosses. No best bet from whole dollars is that small anywhere else.
const nearZero = (bet) => (bet < 1e-6 ? 0 : bet);

// The tallest triangle with n tosses left: half the widest interval of the next row,
// C(n - 1, (n - 1)/2) / 2^n of the goal. It is about $399/sqrt(n).
export const tallestTriangle = (n) => (GOAL7 / 2) * Math.exp(logPmf(n - 1, Math.floor((n - 1) / 2), 0.5));

// Breiman's largest difference sup_x [best chance - Kelly's chance] over every start, as in
// favgames.dp.sup_gap. Kelly's chance jumps at x_h = (2p)^-h (2q)^-(n-h), where h heads become
// enough; between jumps it is flat while the best chance keeps rising. So the largest
// difference is the largest over h of best(x_h) - P(H >= h + 1), to within p^n.
export function supGap(n, p) {
  const q = 1 - p;
  const up = Math.log(2 * p);
  const down = Math.log(2 * q);
  const logFair = new Float64Array(n + 1); // log P(at most t tails), fair coin
  const cdf = new Float64Array(n + 1); // P(at most t tails), on the coin
  let lf = -n * Math.LN2;
  let lc = n * Math.log(p);
  let accF = -Infinity;
  let accC = 0;
  for (let t = 0; t <= n; t++) {
    accF = lae(accF, lf);
    logFair[t] = accF;
    accC += Math.exp(lc);
    cdf[t] = Math.min(1, accC);
    const r = Math.log((n - t) / (t + 1));
    lf += r;
    lc += r + Math.log(q / p);
  }
  let gap = 0;
  let J = n + 1;
  for (let h = 0; h <= n; h++) {
    const lx = -(h * up + (n - h) * down);
    if (lx >= 0) continue;
    if (n <= 60) {
      // whole tickets: just below x_h the money buys floor(x_h 2^n) of them. With fractions of
      // tickets, as below, 3 tosses would give 71.5 points and not 64.8.
      const best = topSum(n, BigInt(Math.floor(Math.exp(lx + n * Math.LN2))), p);
      gap = Math.max(gap, best - (n - h - 1 >= 0 ? cdf[n - h - 1] : 0));
      continue;
    }
    while (J > 0 && logFair[J - 1] > lx) J--;
    let best = J > 0 ? cdf[J - 1] : 0;
    if (J <= n) {
      const each = (n - J) * up + J * down;
      best += Math.exp(lx + each) - (J > 0 ? Math.exp(logFair[J - 1] + each) : 0);
    }
    gap = Math.max(gap, Math.min(1, best) - (n - h - 1 >= 0 ? cdf[n - h - 1] : 0));
  }
  let hEnd = 0;
  while (hEnd <= n && hEnd * up + (n - hEnd) * down <= 0) hEnd++;
  return Math.max(gap, 1 - Math.pow(q, n) - (n - hEnd >= 0 ? cdf[n - hEnd] : 0));
}

// The chance of the kappa likeliest sequences of n tosses: those with the fewest tails.
function topSum(n, kappa, p) {
  let total = 0;
  let left = kappa;
  let c = 1n;
  for (let j = 0; j <= n && left > 0n; j++) {
    const take = left < c ? left : c;
    total += Number(take) * Math.exp((n - j) * Math.log(p) + j * Math.log1p(-p));
    left -= take;
    c = (c * BigInt(n - j)) / BigInt(j + 1);
  }
  return total;
}

// The hard start of Part 7.5: the money with which the best plan is allowed exactly the
// usual number of tails, nq rounded. What Kelly is allowed from there, how many numbers of tails
// lie between the two allowances, the chance of the likeliest number of tails, and the two
// chances from there.
export function hardStart(n, p) {
  const q = 1 - p;
  const j0 = Math.round(n * q);
  let lp = -n * Math.LN2;
  let lF = -Infinity;
  for (let t = 0; t <= j0; t++) {
    lF = lae(lF, lp);
    lp += Math.log((n - t) / (t + 1));
  }
  const logMoney = Math.log(GOAL7) + lF;
  const up = Math.log(2 * p);
  const down = Math.log(2 * q);
  const needs = Math.max(0, Math.ceil((-lF - n * down) / (up - down) - 1e-12));
  const kellyJ = Math.max(-1, n - needs); // -1: Kelly can't make it even with every toss a head
  const best = headsAtLeast(n, n - j0, p);
  const kelly = headsAtLeast(n, needs, p);
  const top = Math.exp(logPmf(n, Math.min(n, Math.floor((n + 1) * q)), q));
  return { j0, logMoney, kellyJ, between: j0 - kellyJ, top, bound: (j0 - kellyJ) * top, best, kelly };
}

// --- formats and sliders of Part 7 ---
// dollars and cents, and less than a cent with two significant figures
function fmtCash(v) {
  if (v === 0) return "$0";
  if (v >= 1000) return "$" + Math.round(v).toLocaleString("en-US");
  if (v >= 0.01) return "$" + v.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  if (v >= 0.001) return "$" + v.toPrecision(2);
  return "$" + sci(Math.log10(v));
}
const fmtCashLog = (lv) => (lv / Math.LN10 >= 6 || lv / Math.LN10 < -3 ? "$" + sci(lv / Math.LN10) : fmtCash(Math.exp(lv)));
// a chance in percent, as the pages print it, and in powers of ten near 0 and near 1
function fmtPct7(t) {
  // a miss of less than 10^-308 is still printed from its log
  if (t.q < 0.0005 && t.logq > -Infinity) return "1 − " + sci(t.logq / Math.LN10);
  if (t.p < 0.001 && t.logp > -Infinity) return sci(t.logp / Math.LN10);
  if (t.q < 0.0005 || t.p < 0.001) return fmtChance(t);
  return (t.p > 0.999 ? (t.p * 100).toFixed(2) : (t.p * 100).toFixed(1)) + "%";
}
const fmtCount = (lv) => (lv / Math.LN10 < 15 ? Math.round(Math.exp(lv)).toLocaleString("en-US") : sci(lv / Math.LN10));
const fmtTails = (j) => (j < 0 ? "no ticket" : j === 0 ? "no tail" : j === 1 ? "1 tail" : j.toLocaleString("en-US") + " tails");
const P7_SLIDER = { key: "p", label: "Chance of heads, p", min: 0.51, max: 0.75, step: 0.01, value: 0.6, fmt: two };
const X7_SLIDER = { key: "x", label: "Your money, for a goal of $1,000", min: 1, max: 999, step: 1, value: 500, fmt: (x) => "$" + x };
const logTicketsBought = (n, x) => {
  const a = allowance(n, x);
  return a.kappa !== null ? (a.kappa > 0n ? Math.log(Number(a.kappa)) : -Infinity) : Math.log(x / GOAL7) + n * Math.LN2;
};

// Part 7.1: the best chance as the deadline moves away.
SPECS["7.1"] = {
  title: "As n grows: the best chance before the bell",
  note:
    "You hold x dollars, the goal is $1,000, and n tosses are left. Top: the best chance to hold $1,000 when the bell rings, which buys the likeliest tickets, those with the fewest tails. Bottom: the most tails that your tickets allow, as a share of the n tosses. The flat dashed line is the share of tails that the coin brings, q. The tosses left run on a log scale.",
  n: { label: "Tosses left, n", axis: "tosses left, n", max: N7, value: 3 },
  params: [P7_SLIDER, X7_SLIDER],
  panels: [
    { kind: "prob", label: "chance", series: [{ label: "the best chance", colour: "c1", f: (n, P) => bestChance7(n, P.x, P.p).p }] },
    {
      kind: "lin",
      label: "share of the tosses",
      hlineOf: (P) => 1 - P.p,
      series: [{ label: "the tails your tickets allow, ÷ n", colour: "c1", f: (n, P) => { const j = allowance(n, P.x).j; return j < 0 ? NaN : j / n; } }],
    },
  ],
  tiles: [
    { label: "A ticket costs", value: (n) => fmtCashLog(Math.log(GOAL7) - n * Math.LN2), limit: () => "goes to $0" },
    { label: "Tickets that your money buys", value: (n, P) => fmtCount(logTicketsBought(n, P.x)), limit: () => "grows without limit" },
    {
      label: "The most tails that your tickets allow",
      value: (n, P) => fmtTails(allowance(n, P.x).j),
      limit: () => "closes in on half of the tosses",
    },
    { label: "The best chance", value: (n, P) => fmtPct7(bestChance7(n, P.x, P.p)), limit: () => "goes to 1, from any money above $0" },
  ],
};

// Part 7.2: what an allowance of tails costs, and what it is worth.
const S7_SLIDER = { key: "s", label: "The tails that you allow, as a share of n, τ", min: 0.3, max: 0.6, step: 0.01, value: 0.45, fmt: pct };
const allowed = (n, P) => Math.floor(P.s * n + 1e-9);
function fairAtMost(n, j) {
  // log of the fair coin's chance of at most j tails
  if (j < 0) return -Infinity;
  if (j >= n) return 0;
  const k = headsAtLeast(n, n - j, 0.5);
  return k.logp;
}
const limitOfPrice = (P) => (P.s < 0.5 ? "goes to $0" : P.s > 0.5 ? "closes in on $1,000" : "closes in on $500");
const limitOfChance = (P) => (P.s > 1 - P.p + 1e-9 ? "goes to 1" : P.s < 1 - P.p - 1e-9 ? "goes to 0" : "closes in on one half");
SPECS["7.2"] = {
  title: "As n grows: what an allowance of tails costs, and what it is worth",
  note:
    "With n tosses left you allow the share τ of them to be tails: j = τ × n, rounded down. The stepping stone of this allowance, all the tickets with at most j tails, costs $1,000 times the chance of at most j tails on a fair coin. It wins with the chance of at most j tails on your coin. The chart draws both chances; the dashed one is the price ÷ $1,000. The tosses left run on a log scale.",
  n: { label: "Tosses left, n", axis: "tosses left, n", max: N7, value: 100 },
  params: [P7_SLIDER, S7_SLIDER],
  panels: [
    {
      kind: "prob",
      label: "chance of at most j tails",
      series: [
        { label: "your coin: the chance to win", colour: "c1", f: (n, P) => headsAtLeast(n, n - allowed(n, P), P.p).p },
        { label: "a fair coin: the price ÷ $1,000", colour: "c3", dash: true, f: (n, P) => Math.exp(fairAtMost(n, allowed(n, P))) },
      ],
    },
  ],
  tiles: [
    { label: "The allowance, j", value: (n, P) => fmtTails(allowed(n, P)), limit: (P) => `grows like ${pct(P.s)} of n` },
    { label: "Its price, the stepping stone", value: (n, P) => fmtCashLog(Math.log(GOAL7) + fairAtMost(n, allowed(n, P))), limit: limitOfPrice },
    { label: "The chance that it wins", value: (n, P) => fmtPct7(headsAtLeast(n, n - allowed(n, P), P.p)), limit: limitOfChance },
    {
      label: "The tails that the coin brings",
      value: (n, P) => `${fmtLog1(n * (1 - P.p))} ± ${fmtLog1(Math.sqrt(n * P.p * (1 - P.p)))}`,
      hint: (P) => `n × ${two(1 - P.p)}, give or take the square root of n × ${two(P.p)} × ${two(1 - P.p)}`,
    },
  ],
};
function fmtLog1(v) {
  return v >= 100 ? Math.round(v).toLocaleString("en-US") : String(Number(v.toFixed(1)));
}

// Part 7.3: the triangles get lower as the deadline moves away.
SPECS["7.3"] = {
  title: "As n grows: the tallest triangle",
  note:
    "With n tosses left the best bets make n triangles over the money from $0 to $1,000, and none of them depends on the coin. The solid line is the tallest triangle, the largest best bet from any money. The flat dashed line is Kelly's bet from your money, which is (p − q) times it, whatever n is. The tosses left run on a log scale.",
  n: { label: "Tosses left, n", axis: "tosses left, n", max: N73, value: 3 },
  params: [P7_SLIDER, X7_SLIDER],
  panels: [
    {
      kind: "lin",
      label: "dollars",
      hlineOf: (P) => (2 * P.p - 1) * P.x,
      series: [{ label: "the tallest triangle", colour: "c1", f: (n) => tallestTriangle(n) }],
    },
  ],
  tiles: [
    { label: "Your best bet now", value: (n, P) => fmtCash(bestBet(n, P.x)), hint: () => "the same on every coin" },
    { label: "The tallest triangle", value: (n) => fmtCash(tallestTriangle(n)), limit: () => "goes to $0, like $399 ÷ √n" },
    { label: "Kelly's bet", value: (n, P) => fmtCash((2 * P.p - 1) * P.x), hint: (P) => `${pct(2 * P.p - 1)} of your money, whatever n is` },
    { label: "The number of triangles", value: (n) => n.toLocaleString("en-US"), limit: () => "grows without limit" },
  ],
};

// Part 7.4: Kelly, who plays on or stops at the goal, against the best plan from $500, as the
// deadline moves away.
const kellyAllows = (n, p) => n - kellyNeeds(n, 500, p);
const cushion = (n, p) => (kellyAllows(n, p) - n * (1 - p)) / Math.sqrt(n * p * (1 - p));
const kellyShare = (p) => Math.log(2 * p) / Math.log(p / (1 - p));
SPECS["7.4"] = {
  title: "As n grows: Kelly catches up",
  note:
    "Everybody starts with $500, the goal is $1,000, and n tosses are left. Kelly stakes p − q on every toss. Top: the chance of Kelly who stops at the goal, the chance of Kelly who plays on until the bell rings, and the best chance. Bottom: Kelly's cushion, the tails that Kelly can stand beyond the usual number, measured in give-or-takes. The flat dashed line is 2: with that much, Kelly who plays on has a chance of about 98%. The tosses left run on a log scale.",
  n: { label: "Tosses left, n", axis: "tosses left, n", max: N74, value: 100 },
  params: [P7_SLIDER],
  panels: [
    {
      kind: "prob",
      label: "chance",
      series: [
        { label: "Kelly, stops at the goal", colour: "c1", f: (n, P) => kellyStops7(n, P.p).p },
        { label: "Kelly, plays on", colour: "c2", f: (n, P) => kellyChance7(n, 500, P.p).p },
        { label: "the best plan", colour: "c3", dash: true, f: (n, P) => bestChance7(n, 500, P.p).p },
      ],
    },
    { kind: "lin", label: "give-or-takes", hline: 2, series: [{ label: "Kelly's cushion", colour: "c1", f: (n, P) => cushion(n, P.p) }] },
  ],
  tiles: [
    { label: "Kelly allows", value: (n, P) => (kellyAllows(n, P.p) < 0 ? "none: not even all heads are enough" : fmtTails(kellyAllows(n, P.p))), limit: (P) => `closes in on ${pct1(kellyShare(P.p))} of the tosses` },
    { label: "The best plan allows", value: (n, P) => fmtTails(allowance(n, 500).j), limit: () => "closes in on half of the tosses" },
    {
      label: "Kelly's cushion, in give-or-takes",
      value: (n, P) => (cushion(n, P.p) < 0 ? "−" : "") + Math.abs(cushion(n, P.p)).toFixed(1),
      limit: () => "grows like √n",
    },
    { label: "Kelly, who stops at the goal", value: (n, P) => (kellyStops7(n, P.p).p > 0 ? fmtPct7(kellyStops7(n, P.p)) : "0%"), limit: () => "goes to 1" },
    { label: "Kelly, who plays on", value: (n, P) => (kellyChance7(n, 500, P.p).p > 0 ? fmtPct7(kellyChance7(n, 500, P.p)) : "0%"), limit: () => "goes to 1" },
    { label: "The best chance", value: (n, P) => fmtPct7(bestChance7(n, 500, P.p)), limit: () => "goes to 1" },
  ],
};

// Part 7.5: Breiman's last theorem, and the hard start.
const gapCurve = (p) => cached(`gap7-${p}`, () => new Map());
const gapAt = (n, p) => {
  const m = gapCurve(p);
  if (!m.has(n)) m.set(n, supGap(n, p));
  return m.get(n);
};
SPECS["7.5"] = {
  title: "As n grows: the largest difference",
  note:
    "Solid: the largest difference between the best chance and Kelly's chance, over every amount of money that you could start with (Breiman's last theorem says that it goes to 0). Dashed: the difference from the hard start, where the best plan is allowed exactly the usual number of tails, nq rounded. The tosses left run on a log scale.",
  n: { label: "Tosses left, n", axis: "tosses left, n", max: N74, value: 100 },
  params: [P7_SLIDER],
  panels: [
    {
      kind: "prob",
      label: "difference",
      series: [
        { label: "the largest difference", colour: "c1", f: (n, P) => gapAt(n, P.p) },
        { label: "from the hard start", colour: "c3", dash: true, f: (n, P) => { const h = hardStart(n, P.p); return h.best.p - h.kelly.p; } },
      ],
    },
  ],
  tiles: [
    { label: "The largest difference", value: (n, P) => pct1(gapAt(n, P.p)), limit: () => "goes to 0" },
    { label: "The hard start", value: (n, P) => fmtCashLog(hardStart(n, P.p).logMoney), limit: () => "goes to $0" },
    {
      label: "Numbers of tails between the two allowances",
      value: (n, P) => {
        const h = hardStart(n, P.p);
        const upto = h.j0.toLocaleString("en-US");
        return h.between === 1 ? `1: ${upto} tails` : `${h.between}: ${(h.kellyJ + 1).toLocaleString("en-US")} to ${upto} tails`;
      },
      limit: () => "grows like log n",
    },
    { label: "The chance of the likeliest number of tails", value: (n, P) => pct2(hardStart(n, P.p).top), limit: () => "shrinks like 1 ÷ √n" },
    { label: "All of them together, at most", value: (n, P) => pct2(Math.min(1, hardStart(n, P.p).bound)), limit: () => "goes to 0" },
  ],
};

// --- Part 8: horses, and forecasts against a Market -----------------------------------------
// In Part 8.1 n counts races of three horses; from Part 8.2 on it counts bets against a Market.
// Rounds with three outcomes (8.1's horses, 8.6's three kinds of bet) share one exact sum.

const LSE8 = (a, b) => (a === -Infinity ? b : b === -Infinity ? a : Math.max(a, b) + Math.log1p(Math.exp(-Math.abs(a - b))));
const SURE8 = (yes) => (yes ? { logp: 0, logq: -Infinity } : { logp: -Infinity, logq: 0 });
const TOL8 = 1e-9;

// Three outcomes with the chances pr, each multiplying your money by a factor whose log is lf
// (-Infinity for a factor of 0). In n rounds outcome i comes N_i times, the counts have the
// multinomial distribution, and the log of your multiple is N_1 lf_1 + N_2 lf_2 + N_3 lf_3.
// The chance that it ends above 0, as { p, q, logp, logq }: N_1 = k is binomial, and in the
// other n - k rounds outcome 2 against outcome 3 is a coin with the chance pr_2 / (pr_2 + pr_3).
export function threeAhead(n, pr, lf) {
  const [a, b, c] = lf;
  const p23 = pr[1] / (pr[1] + pr[2]);
  let lp = -Infinity;
  let lq = -Infinity;
  // a factor of 0 on outcome 1: every round that it wins leaves you with nothing
  if (a === -Infinity) lq = Math.log(-Math.expm1(n * Math.log1p(-pr[0])));
  const kMax = a === -Infinity ? 0 : n;
  for (let k = 0; k <= kMax; k++) {
    const w = logPmf(n, k, pr[0]);
    if (w === -Infinity) continue;
    const m = n - k;
    const base = k > 0 ? k * a : 0;
    let t;
    if (m === 0) t = SURE8(base > TOL8);
    else if (b === -Infinity && c === -Infinity) t = SURE8(false);
    else if (b === -Infinity || c === -Infinity) {
      // only the rounds that all go to the outcome with a factor above 0 keep any money
      const l0 = b === -Infinity ? m * Math.log1p(-p23) : m * Math.log(p23);
      t = base + m * (b === -Infinity ? c : b) > TOL8 ? { logp: l0, logq: Math.log(-Math.expm1(l0)) } : SURE8(false);
    } else if (Math.abs(b - c) < 1e-15) t = SURE8(base + m * b > TOL8);
    else {
      // J rounds of outcome 2: ahead when J (b - c) > -base - m c
      const th = (-base - m * c) / (b - c);
      if (b > c) {
        const h = headsAtLeast(m, Math.floor(th + TOL8) + 1, p23);
        t = { logp: h.logp, logq: h.logq };
      } else {
        const h = headsAtLeast(m, Math.ceil(th - TOL8), p23);
        t = { logp: h.logq, logq: h.logp };
      }
    }
    lp = LSE8(lp, w + t.logp);
    lq = LSE8(lq, w + t.logq);
  }
  return { p: Math.exp(lp), q: Math.exp(lq), logp: lp, logq: lq };
}

// The words for a chance of ending ahead, from the growth rate per round.
const aheadWords8 = (mu, still) => (still ? "stays 0: your money never moves" : mu > 1e-12 ? "goes to 1" : mu < -1e-12 ? "goes to 0" : "stays near ½");
const signed4 = (v) => (v === -Infinity ? "−∞" : (v < -5e-5 ? "−" : v > 5e-5 ? "+" : "") + Math.abs(v).toFixed(4));
const round2 = (v) => Math.round(v * 100) / 100;

// Part 8.1: three horses, Ada, Byte and Cobol, win with the chances 0.5, 0.3 and 0.2 at odds of
// 2, 4 and 4. You put the share a of your money on Ada and b on Byte, and Cobol gets the rest.
export const RACE8 = { pr: [0.5, 0.3, 0.2], o: [2, 4, 4] };
export function split8(P) {
  const a = round2(P.a);
  const b = round2(Math.min(P.b, 1 - a));
  return [a, b, round2(1 - a - b)];
}
const raceLogs8 = (lam) => lam.map((l, i) => (l > 0 ? Math.log(l * RACE8.o[i]) : -Infinity));
export const raceGrowth8 = (lam) => raceLogs8(lam).reduce((s, x, i) => s + RACE8.pr[i] * x, 0);
export const raceMean8 = (lam) => lam.reduce((s, l, i) => s + RACE8.pr[i] * l * RACE8.o[i], 0);
export const raceAhead8 = (n, lam) => threeAhead(n, RACE8.pr, raceLogs8(lam));
// all three factors are 1: you only bet pocket money, and nothing ever moves
const raceStill8 = (lam) => raceLogs8(lam).every((x) => x === 0);
SPECS["8.1"] = {
  title: "As n grows: how you split, race after race",
  note:
    "Ada, Byte and Cobol win with the chances 0.5, 0.3 and 0.2, at odds of 2, 4 and 4. You choose the shares of your money on Ada and on Byte, and Cobol gets what is left; if the two add up to more than 100%, Byte gets what Ada leaves. Top: what a dollar becomes after n races, on a log scale: the mean, and the gambler in the middle, with whom every horse wins its share of the races. The dotted line, once the curves reach it, is what the whole world produced in 2025. Bottom: the chance that you end ahead of the dollar that you started with. The races run on a log scale.",
  n: { label: "Races, n", axis: "races, n", max: 10000, value: 100 },
  params: [
    { key: "a", label: "Share on Ada, λ₁", min: 0, max: 1, step: 0.01, value: 0.5, fmt: pct },
    { key: "b", label: "Share on Byte, λ₂", min: 0, max: 1, step: 0.01, value: 0.3, fmt: pct },
  ],
  panels: [
    {
      kind: "log",
      label: "a dollar becomes",
      hline: 0,
      world: true,
      series: [
        { label: "the mean", colour: "c3", f: (n, P) => n * Math.log(raceMean8(split8(P))) },
        { label: "the gambler in the middle", colour: "c1", f: (n, P) => n * raceGrowth8(split8(P)) },
      ],
    },
    { kind: "prob", label: "chance", series: [{ label: "ahead of the start", colour: "c1", f: (n, P) => raceAhead8(n, split8(P)).p }] },
  ],
  tiles: [
    {
      label: "Your split: Ada, Byte, Cobol",
      value: (n, P) => split8(P).map(pct).join(", "),
      hint: () => "Cobol gets what is left",
    },
    { label: "Growth rate per race, μ", value: (n, P) => signed4(raceGrowth8(split8(P))), hint: () => "the mean of the log of one race's factor" },
    {
      label: "The mean, per starting dollar",
      value: (n, P) => fmtMoney(n * Math.log(raceMean8(split8(P)))),
      log: (n, P) => n * Math.log(raceMean8(split8(P))),
      limit: (P) => toward(raceMean8(split8(P)) - 1, "grows without limit", "shrinks toward 0", "stays 1"),
    },
    {
      label: "The gambler in the middle",
      value: (n, P) => fmtMoney(n * raceGrowth8(split8(P))),
      log: (n, P) => n * raceGrowth8(split8(P)),
      limit: (P) => {
        const mu = raceGrowth8(split8(P));
        return mu === -Infinity ? "is 0: a horse with none of your money wins its share" : toward(mu, "grows without limit", "shrinks toward 0", "stays 1");
      },
    },
    {
      label: "Chance of ending ahead",
      value: (n, P) => fmtChance(raceAhead8(n, split8(P))),
      limit: (P) => aheadWords8(raceGrowth8(split8(P)), raceStill8(split8(P))),
    },
  ],
};

// Part 8.2: a coin that lands heads with the chance p, a Market that always says 50%, and a model
// that always says g. Against odds of 2 the model stakes f = 2g - 1 on heads, so a dollar becomes
// (2g)^N_n (2(1 - g))^(n - N_n), and the log-loss over n tosses is a straight-line function of
// N_n: the Market's log 2 minus the average step.
export const logLoss8 = (g, p) => -p * Math.log(g) - (1 - p) * Math.log1p(-g);
export const lossSd8 = (g, p) => Math.sqrt(p * (1 - p)) * Math.abs(Math.log(g / (1 - g)));
// the log-loss after n tosses with h heads
const lossAt8 = (n, h, g) => -(h * Math.log(g) + (n - h) * Math.log1p(-g)) / n;
// the smallest h with P(N_n <= h) >= u, by bisection on the binomial tail
export function heads8(n, p, u) {
  let lo = 0;
  let hi = n;
  while (lo < hi) {
    const mid = Math.floor((lo + hi) / 2);
    if (1 - headsAtLeast(n, mid + 1, p).p >= u) hi = mid;
    else lo = mid + 1;
  }
  return lo;
}
// the middle 95% of the log-loss after n tosses: from the 2.5% and the 97.5% points of N_n
export function lossBand8(n, g, p) {
  const a = lossAt8(n, heads8(n, p, 0.025), g);
  const b = lossAt8(n, heads8(n, p, 0.975), g);
  return [Math.min(a, b), Math.max(a, b)];
}
export const belowMarket8 = (n, g, p) => chanceAhead(n, 2 * g - 1, p);
const G8_SLIDER = { key: "g", label: "Your model's chance of heads, g", min: 0.5, max: 0.8, step: 0.01, value: 0.55, fmt: (v) => pct(v) };
SPECS["8.2"] = {
  title: "As n grows: your log-loss against the Market's",
  note:
    "A coin lands heads with the chance p. The Market always says 50%, so its log-loss is log 2 = 0.6931 on every toss, the dashed line. Your model always says g, so it stakes 2g − 1 on heads. Top: your log-loss after n tosses. The solid line is where it settles, and the band holds the middle 95% of the log-losses that the coin can give you. Bottom: the chance that your log-loss is below the Market's, which is the chance that you end ahead. The tosses run on a log scale.",
  n: { label: "Tosses, n", max: 100000, value: 100 },
  params: [P_SLIDER, G8_SLIDER],
  panels: [
    {
      kind: "lin",
      label: "log-loss",
      hline: Math.LN2,
      band: { colour: "c1", f: (n, P) => lossBand8(n, P.g, P.p) },
      series: [{ label: "your log-loss, where it settles", colour: "c1", f: (n, P) => logLoss8(P.g, P.p) }],
    },
    { kind: "prob", label: "chance", series: [{ label: "your log-loss is below the Market's", colour: "c1", f: (n, P) => belowMarket8(n, P.g, P.p).p }] },
  ],
  tiles: [
    { label: "Your stake on heads, 2g − 1", value: (n, P) => pct(2 * P.g - 1), hint: () => "the share of your money that is a real bet" },
    {
      label: "Your log-loss after n tosses",
      value: (n, P) => `${logLoss8(P.g, P.p).toFixed(4)} ± ${(lossSd8(P.g, P.p) / Math.sqrt(n)).toFixed(4)}`,
      limit: (P) => `settles at ${logLoss8(P.g, P.p).toFixed(4)}; the Market's is 0.6931`,
    },
    { label: "Your growth rate per toss", value: (n, P) => signed4(Math.LN2 - logLoss8(P.g, P.p)), hint: () => "the Market's log-loss minus yours" },
    {
      label: "Chance that your log-loss is below the Market's",
      value: (n, P) => fmtChance(belowMarket8(n, P.g, P.p)),
      limit: (P) => (P.g <= 0.5 ? "stays 0: you bet nothing" : toward(P.p - aheadShare(2 * P.g - 1), "goes to 1", "goes to 0", "stays near ½")),
    },
  ],
};

// Part 8.3: the 27,263 bets of 100 trees on electricity. A stretch is n bets in a row; the lab
// takes every stretch of n bets and asks what it did to a dollar.
// n, the median and the worst log of what $1 became over a stretch of n bets, and the share
// of the stretches that shrank (scratchpad/mk83.py, from cache/elec-bets.csv.gz)
const STRETCH8 = [
  [1, 0.0097, -3.0663, 0.420863],
  [2, 0.019, -3.7396, 0.426785],
  [3, 0.029, -4.3282, 0.426764],
  [4, 0.0424, -4.7253, 0.425348],
  [5, 0.0565, -5.4345, 0.423493],
  [6, 0.0749, -5.9172, 0.420317],
  [7, 0.0949, -6.4371, 0.417104],
  [8, 0.1179, -6.7458, 0.414001],
  [9, 0.1435, -7.1512, 0.409906],
  [10, 0.1719, -7.4642, 0.406252],
  [11, 0.2027, -7.7256, 0.402451],
  [12, 0.2333, -7.9163, 0.397952],
  [13, 0.265, -7.9035, 0.393637],
  [14, 0.2984, -8.2497, 0.388477],
  [15, 0.3352, -8.9253, 0.384454],
  [16, 0.3722, -9.0249, 0.378853],
  [17, 0.4054, -8.9933, 0.373326],
  [18, 0.4409, -8.9462, 0.368605],
  [19, 0.475, -9.0123, 0.36425],
  [20, 0.5083, -9.0077, 0.359749],
  [21, 0.5418, -8.9919, 0.355321],
  [22, 0.5741, -9.7118, 0.352984],
  [23, 0.6078, -9.5872, 0.351162],
  [24, 0.6458, -9.4111, 0.347907],
  [25, 0.6781, -9.3059, 0.34513],
  [26, 0.7063, -9.3398, 0.342463],
  [27, 0.7337, -9.4984, 0.339538],
  [28, 0.7654, -10.0183, 0.33632],
  [30, 0.8365, -10.3212, 0.329515],
  [31, 0.8703, -10.7386, 0.326589],
  [33, 0.9401, -11.4492, 0.320701],
  [34, 0.9749, -11.4114, 0.31906],
  [36, 1.0517, -11.1566, 0.314309],
  [38, 1.1251, -11.6881, 0.308235],
  [40, 1.1998, -11.6908, 0.30418],
  [42, 1.2727, -11.6829, 0.300051],
  [44, 1.3265, -12.6494, 0.296253],
  [46, 1.3835, -12.938, 0.291351],
  [48, 1.4499, -13.3995, 0.285751],
  [50, 1.5158, -13.586, 0.282575],
  [53, 1.5967, -14.4196, 0.280401],
  [55, 1.6482, -14.4477, 0.276636],
  [58, 1.7187, -14.5049, 0.273579],
  [61, 1.7986, -15.0383, 0.270485],
  [64, 1.8839, -15.3757, 0.267059],
  [67, 1.9777, -15.6349, 0.264588],
  [70, 2.0496, -16.4092, 0.261896],
  [74, 2.1662, -16.4811, 0.259875],
  [77, 2.2513, -16.6859, 0.258543],
  [81, 2.3801, -16.6807, 0.25836],
  [85, 2.5129, -16.5801, 0.254903],
  [89, 2.615, -16.5088, 0.251518],
  [93, 2.6995, -16.3708, 0.250892],
  [96, 2.7881, -17.0323, 0.248528],
  [98, 2.8448, -17.1145, 0.245896],
  [103, 2.9601, -17.7174, 0.235816],
  [108, 3.0893, -18.6945, 0.230704],
  [113, 3.2489, -19.4999, 0.227027],
  [119, 3.3792, -19.8275, 0.222177],
  [125, 3.5468, -21.2356, 0.215962],
  [131, 3.7236, -21.4388, 0.211551],
  [137, 3.8352, -22.3894, 0.206436],
  [144, 3.9859, -23.4343, 0.203208],
  [151, 4.1768, -23.544, 0.202228],
  [158, 4.3596, -25.7928, 0.198665],
  [166, 4.5968, -26.9606, 0.193852],
  [168, 4.6542, -26.971, 0.193756],
  [174, 4.8006, -26.7971, 0.1921],
  [182, 5.0864, -26.7081, 0.191123],
  [191, 5.389, -26.2768, 0.190596],
  [201, 5.6012, -26.1085, 0.186454],
  [211, 5.9076, -26.1772, 0.179426],
  [221, 6.0972, -26.0318, 0.173206],
  [232, 6.4176, -25.9566, 0.161697],
  [243, 6.735, -27.0076, 0.155176],
  [255, 7.0769, -29.3465, 0.149802],
  [267, 7.4234, -29.1656, 0.147498],
  [280, 7.806, -27.7902, 0.146346],
  [294, 8.2403, -27.7307, 0.14416],
  [309, 8.4598, -27.6508, 0.138638],
  [324, 8.8857, -27.1776, 0.135746],
  [336, 9.1438, -26.5202, 0.133021],
  [340, 9.2173, -26.4623, 0.131927],
  [356, 9.5741, -27.3602, 0.126394],
  [374, 10.1084, -27.8569, 0.120454],
  [392, 10.6498, -27.4154, 0.114283],
  [411, 11.2304, -26.8666, 0.106729],
  [431, 11.8227, -29.1382, 0.102001],
  [452, 12.2292, -32.6711, 0.091713],
  [474, 12.6543, -32.4869, 0.086525],
  [498, 13.1867, -31.0634, 0.080662],
  [522, 13.7762, -31.9893, 0.079912],
  [547, 14.3848, -35.0616, 0.078564],
  [574, 14.8832, -33.7127, 0.074185],
  [602, 15.3678, -33.4662, 0.06935],
  [632, 15.9963, -32.0798, 0.06571],
  [663, 16.9909, -33.2829, 0.061539],
  [672, 17.2907, -32.8461, 0.060845],
  [695, 17.6887, -31.5723, 0.058414],
  [729, 18.3397, -29.5751, 0.049783],
  [765, 19.0646, -28.1045, 0.050153],
  [802, 20.0603, -26.1228, 0.044668],
  [841, 21.0824, -26.1906, 0.046058],
  [883, 22.4198, -26.5181, 0.047496],
  [926, 23.3474, -27.2622, 0.046245],
  [971, 24.9673, -27.0982, 0.040049],
  [1000, 25.7457, -27.9684, 0.038151],
  [1019, 26.4529, -28.3982, 0.035588],
  [1068, 28.0095, -27.0618, 0.031951],
  [1121, 29.5698, -26.447, 0.033776],
  [1176, 31.265, -24.9475, 0.03423],
  [1233, 33.0316, -21.4596, 0.033921],
  [1293, 34.2105, -20.1218, 0.031997],
  [1357, 36.1581, -21.3494, 0.030648],
  [1423, 37.2012, -20.7795, 0.026044],
  [1440, 37.6229, -21.2973, 0.025325],
  [1493, 38.9366, -20.1875, 0.025843],
  [1566, 40.7943, -15.3649, 0.025372],
  [1642, 42.75, -12.2349, 0.020568],
  [1723, 45.7803, -8.6321, 0.011746],
  [1807, 48.0924, -9.6172, 0.005342],
  [1895, 50.5472, -5.9818, 0.004297],
  [1988, 53.0532, -0.6235, 0.000356],
  [2000, 53.3284, 0.794, 0.0],
  [2085, 56.6329, 8.7471, 0.0],
  [2187, 60.449, 10.6014, 0.0],
  [2295, 63.9444, 10.1199, 0.0],
  [2407, 67.4616, 11.4201, 0.0],
  [2525, 69.9251, 14.3426, 0.0],
  [2648, 72.9255, 16.5938, 0.0],
  [2778, 74.9872, 16.7533, 0.0],
  [2913, 78.1182, 17.1039, 0.0],
  [3000, 80.6515, 19.1025, 0.0],
  [3056, 82.5309, 21.4555, 0.0],
  [3206, 86.1732, 22.4099, 0.0],
  [3362, 90.7039, 25.2852, 0.0],
  [3527, 95.5802, 29.8433, 0.0],
  [3699, 100.8338, 27.1878, 0.0],
  [3880, 105.4408, 27.0258, 0.0],
  [4070, 112.0346, 29.218, 0.0],
  [4269, 114.5524, 33.3054, 0.0],
  [4478, 119.4344, 36.2197, 0.0],
  [4697, 127.8601, 40.5426, 0.0],
  [4927, 134.0884, 41.8534, 0.0],
  [5000, 134.7967, 42.17, 0.0],
  [5168, 135.326, 45.9017, 0.0],
  [5421, 140.5751, 43.7894, 0.0],
  [5686, 149.7462, 47.3912, 0.0],
  [5965, 154.8238, 50.3296, 0.0],
  [6257, 167.9798, 56.168, 0.0],
  [6563, 175.9211, 59.9888, 0.0],
  [6884, 184.6791, 61.6242, 0.0],
  [7000, 186.3765, 64.9669, 0.0],
  [7221, 189.0278, 62.1282, 0.0],
  [7574, 196.2178, 72.1542, 0.0],
  [7944, 200.9776, 85.306, 0.0],
  [8333, 212.9301, 89.6917, 0.0],
  [8741, 244.9737, 102.3315, 0.0],
  [9168, 268.2601, 112.0083, 0.0],
  [9617, 279.2662, 123.0571, 0.0],
  [10000, 288.2478, 125.4143, 0.0],
  [10088, 290.9244, 131.1775, 0.0],
  [10581, 300.7965, 132.0061, 0.0],
  [11099, 308.9485, 138.4907, 0.0],
  [11642, 313.9611, 156.0757, 0.0],
  [12211, 325.7762, 177.3632, 0.0],
  [12809, 332.4072, 199.1455, 0.0],
  [13436, 341.966, 205.1459, 0.0],
  [14093, 353.1161, 230.3184, 0.0],
  [14782, 364.2689, 249.2912, 0.0],
  [15000, 369.9495, 252.5209, 0.0],
  [15506, 382.5379, 268.4265, 0.0],
  [16264, 405.3757, 298.5386, 0.0],
  [17060, 429.3919, 321.0086, 0.0],
  [17895, 450.2765, 371.438, 0.0],
  [18770, 480.6134, 405.2974, 0.0],
  [19689, 528.1319, 424.9493, 0.0],
  [20000, 537.8151, 429.6017, 0.0],
  [20652, 567.3448, 446.7456, 0.0],
  [21662, 610.5287, 492.4821, 0.0],
  [22722, 659.441, 550.5941, 0.0],
  [23834, 715.9117, 626.1786, 0.0],
  [25000, 757.8701, 678.5334, 0.0],
];
const STEP8 = { mean: 0.031013, sd: 0.353780, bets: 27263, none: 1995 };
const stretchAt8 = new Map(STRETCH8.map((r) => [r[0], r]));
export const stretch8 = (n) => stretchAt8.get(n);
// if the steps were drawn from a bag, independently: the chance that n of them add up to less
// than 0, by the bell curve
export const bagShrinks8 = (n) => normalBelow((-STEP8.mean * Math.sqrt(n)) / STEP8.sd);
export { STEP8 };
// a share in percent with two digits, and in powers of ten below a thousandth
const fmtShare8 = (v) => (v < 0.001 ? sci(Math.log10(v)) : String(Number((v * 100).toPrecision(2))) + "%");
const STOPS83 = [1, 2, 4, 6, 12, 24, 48, 96, 168, 336, 672, 1000, 1440, 2000, 3000, 5000, 7000, 10000, 15000, 20000, 25000];
const NAMED83 = { 2: "an hour", 48: "a day", 336: "a week", 1440: "30 days" };
SPECS["8.3"] = {
  title: "As n grows: stretches of n half-hours",
  note:
    "Your 100 trees bet 27,263 times against the Market. A stretch is n bets in a row, and the lab looks at every stretch of n bets. Top: what a dollar became in the stretch in the middle, and in the worst stretch, on a log scale. The dashed line grows by the average step, 0.0310, in every bet. The dotted line, once the curves reach it, is what the whole world produced in 2025. Bottom: the share of the stretches in which your money shrank, and what the bell curve says if every step were drawn from a bag, independently of the others. The half-hours run on a log scale.",
  n: { label: "Half-hours in a stretch, n", axis: "half-hours in a stretch, n", max: 25000, value: 336, stops: STOPS83, fmt: (n) => n.toLocaleString("en-US") + (NAMED83[n] ? `, ${NAMED83[n]}` : "") },
  params: [],
  panels: [
    {
      kind: "log",
      label: "a dollar became",
      hline: 0,
      world: true,
      series: [
        { label: "the middle stretch", colour: "c1", f: (n) => stretch8(n)[1] },
        { label: "the worst stretch", colour: "c3", f: (n) => stretch8(n)[2] },
        { label: "0.0310 a bet", colour: "c2", dash: true, f: (n) => n * STEP8.mean },
      ],
    },
    {
      kind: "prob",
      label: "share",
      series: [
        { label: "stretches that shrank", colour: "c1", f: (n) => stretch8(n)[3] },
        { label: "the bell curve, for a bag", colour: "c3", dash: true, f: (n) => bagShrinks8(n) },
      ],
    },
  ],
  tiles: [
    { label: "In the middle stretch, $1 became", value: (n) => fmtMoney(stretch8(n)[1]), log: (n) => stretch8(n)[1], hint: () => "half of the stretches did better" },
    { label: "In the worst stretch, $1 became", value: (n) => fmtMoney(stretch8(n)[2]), log: (n) => stretch8(n)[2], hint: () => `from ${STEP8.none.toLocaleString("en-US")} half-hours on, even the worst stretch grows` },
    { label: "Stretches in which your money shrank", value: (n) => pct(stretch8(n)[3]), hint: () => `none from ${STEP8.none.toLocaleString("en-US")} half-hours on` },
    {
      label: "If every step came from a bag",
      value: (n) => fmtShare8(bagShrinks8(n)),
      limit: () => "goes to 0, like the tail of the bell curve",
    },
  ],
};

// Part 8.4: a Market that says 50% every time, and you are right with the chance p. You give
// the side that you believe in the chance g, so a bet multiplies your money by 2g when you are
// right and by 2(1 - g) when you are not: the coin of Part 1 with the stake 2g - 1, where N_n
// counts the bets that you get right.
export const OTHER8 = [0.5, 0.4, 0.3, 0.2, 0.1, 0.05, 0.02, 0.01, 0.005, 0.002, 0.001, 0.0005, 0.0002, 0.0001, 0.00001];
const sure8 = (P) => 1 - OTHER8[P.e];
export const sureGrowth8 = (g, p) => p * Math.log(2 * g) + (1 - p) * Math.log(2 * (1 - g));
// the smallest chance for the other side that still grows, x = 1 - g, by bisection on log x, so
// that a brink of 10^-30 (p = 0.99) keeps its digits
export function brink8(p) {
  const q = 1 - p;
  const f = (lx) => p * Math.log(2 * -Math.expm1(lx)) + q * (Math.LN2 + lx);
  let lo = -700;
  let hi = Math.log(q);
  if (f(lo) >= 0) return 0;
  for (let i = 0; i < 200; i++) {
    const mid = (lo + hi) / 2;
    if (f(mid) > 0) hi = mid;
    else lo = mid;
  }
  return Math.exp(hi);
}
const fmtOther8 = (v) => (v < 1e-5 ? sci(Math.log10(v * 100)) : String(Number((v * 100).toPrecision(2)))) + "%";
const R8_SLIDER = { key: "p", label: "How often you are right, p", min: 0.5, max: 0.99, step: 0.01, value: 0.9, fmt: two };
const E8_SLIDER = { key: "e", label: "The chance that you give the other side, 1 − g", min: 0, max: OTHER8.length - 1, step: 1, value: 10, fmt: (i) => fmtOther8(OTHER8[i]) };
SPECS["8.4"] = {
  title: "As n grows: right often, and too sure",
  note:
    "The Market says 50% before every bet. You are right with the chance p, and you give the side that you believe in the chance g, so the other side gets 1 − g. A bet multiplies your money by 2g when you are right and by 2(1 − g) when you are wrong. Top: what a dollar becomes after n bets, for the gambler in the middle, as you bet (solid) and if you were calibrated, g = p (dashed). The dotted line, once the curves reach it, is what the whole world produced in 2025. Bottom: the chance that you end ahead, in the same two ways. The bets run on a log scale.",
  n: { label: "Bets, n", axis: "bets, n", max: 100000, value: 10 },
  params: [R8_SLIDER, E8_SLIDER],
  panels: [
    {
      kind: "log",
      label: "a dollar becomes",
      hline: 0,
      world: true,
      series: [
        { label: "you, in the middle", colour: "c1", f: (n, P) => n * sureGrowth8(sure8(P), P.p) },
        { label: "calibrated, g = p", colour: "c3", dash: true, f: (n, P) => n * sureGrowth8(P.p, P.p) },
      ],
    },
    {
      kind: "prob",
      label: "chance",
      series: [
        { label: "you end ahead", colour: "c1", f: (n, P) => chanceAhead(n, 2 * sure8(P) - 1, P.p).p },
        { label: "calibrated", colour: "c3", dash: true, f: (n, P) => chanceAhead(n, 2 * P.p - 1, P.p).p },
      ],
    },
  ],
  tiles: [
    { label: "Your growth rate per bet", value: (n, P) => signed4(sureGrowth8(sure8(P), P.p)), hint: (P) => `calibrated, g = p: ${signed4(sureGrowth8(P.p, P.p))}` },
    {
      label: "The gambler in the middle",
      value: (n, P) => fmtMoney(n * sureGrowth8(sure8(P), P.p)),
      log: (n, P) => n * sureGrowth8(sure8(P), P.p),
      limit: (P) => toward(sureGrowth8(sure8(P), P.p), "grows without limit", "shrinks toward 0", "stays 1"),
    },
    {
      label: "Chance of ending ahead",
      value: (n, P) => fmtChance(chanceAhead(n, 2 * sure8(P) - 1, P.p)),
      limit: (P) => (sure8(P) <= 0.5 ? "stays 0: you bet nothing" : toward(P.p - aheadShare(2 * sure8(P) - 1), "goes to 1", "goes to 0", "stays near ½")),
    },
    {
      label: "The surest that still grows",
      value: (n, P) => "1 − g = " + fmtOther8(brink8(P.p)),
      hint: () => "give the other side less, and your money shrinks",
    },
  ],
};

// Part 8.5: a group of n bets in which a forecaster names the chance g, while the thing really
// comes with the chance t. Its dot sits at N/n, with N ~ Binomial(n, t).
export const wobble8 = (n, g) => Math.sqrt((g * (1 - g)) / n);
// the chance that the dot sits more than two give-or-takes off the diagonal
export function caught8(n, g, t) {
  const w = 2 * Math.sqrt(n * g * (1 - g));
  const above = headsAtLeast(n, Math.floor(n * g + w + TOL8) + 1, t); // N > ng + w
  const below = headsAtLeast(n, Math.ceil(n * g - w - TOL8), t); // N >= ng - w is not below
  const p = above.p + below.q;
  // the chance of landing inside, from whichever side loses no digits
  const q = above.q < below.p ? above.q - below.q : below.p - above.p;
  return { p, q, logp: Math.log(p), logq: Math.log(q) };
}
// the middle 95% of the dot
export const dotBand8 = (n, t) => [heads8(n, t, 0.025) / n, heads8(n, t, 0.975) / n];
const pts1 = (v) => (v * 100).toFixed(1) + " points";
SPECS["8.5"] = {
  title: "As n grows: where one dot of a calibration plot lands",
  note:
    "A forecaster names the chance g in a group of n bets, and the thing really comes with the chance p. Top: the dot's height, the share of the bets in which it came. The band holds the middle 95% of the heights that luck can give, and the dashed line is the diagonal, g. Bottom: the chance that the dot sits more than two give-or-takes off the diagonal, so that the test of this page says: not luck. The bets run on a log scale.",
  n: { label: "Bets in the group, n", axis: "bets in the group, n", max: 10000, value: 100 },
  params: [
    { key: "g", label: "The chance that the forecaster names, g", min: 0.01, max: 0.99, step: 0.005, value: 0.145, fmt: (v) => String(Number((v * 100).toFixed(1))) + "%" },
    { key: "p", label: "How often it really comes, p", min: 0.01, max: 0.99, step: 0.005, value: 0.275, fmt: (v) => String(Number((v * 100).toFixed(1))) + "%" },
  ],
  panels: [
    {
      kind: "lin",
      label: "the dot's height",
      hlineOf: (P) => P.g,
      band: { colour: "c1", f: (n, P) => dotBand8(n, P.p) },
      series: [{ label: "how often it really comes, p", colour: "c1", f: (n, P) => P.p }],
    },
    { kind: "prob", label: "chance", series: [{ label: "more than two give-or-takes off", colour: "c1", f: (n, P) => caught8(n, P.g, P.p).p }] },
  ],
  tiles: [
    { label: "The give-or-take of a calibrated dot", value: (n, P) => pts1(wobble8(n, P.g)), limit: () => "shrinks like 1 ÷ √n" },
    {
      label: "Where the dot lands, 95% of the time",
      value: (n, P) => dotBand8(n, P.p).map((v) => (v * 100).toFixed(1) + "%").join(" to "),
      limit: (P) => `closes in on p, ${String(Number((P.p * 100).toFixed(1)))}%`,
    },
    {
      label: "The miss, in give-or-takes",
      value: (n, P) => {
        const m = (P.p - P.g) / wobble8(n, P.g);
        return Math.abs(m) < 1e-12 ? "0" : (m < 0 ? "−" : "") + Math.abs(m).toFixed(1);
      },
      limit: (P) => (Math.abs(P.p - P.g) < 1e-12 ? "stays 0: the forecaster is calibrated" : "grows like √n"),
    },
    {
      label: "Chance that the test says: not luck",
      value: (n, P) => fmtChance(caught8(n, P.g, P.p)),
      limit: (P) => (Math.abs(P.p - P.g) < 1e-12 ? "closes in on 4.6%, the bell curve's chance beyond two give-or-takes" : "goes to 1"),
    },
  ],
};

// Part 8.6: the ten bets of Part 8.4 as a game. The Market says 80% for UP every time, and the
// model gives 99.9% to its side. A bet is UP as the model said (chance 0.8), DOWN as it said
// (0.1), or DOWN when it said UP (0.1). With the share theta of the full bet a factor F becomes
// 1 + theta (F - 1).
export const TEN8 = { pr: [0.8, 0.1, 0.1], F: [0.999 / 0.8, 0.999 / 0.2, 0.001 / 0.2] };
const tenLogs8 = (th) => TEN8.F.map((F) => Math.log1p(th * (F - 1)));
export const tenGrowth8 = (th) => tenLogs8(th).reduce((s, x, i) => s + TEN8.pr[i] * x, 0);
export const tenMean8 = (th) => TEN8.F.reduce((s, F, i) => s + TEN8.pr[i] * (1 + th * (F - 1)), 0);
export const tenAhead8 = (n, th) => (th <= 0 ? { p: 0, q: 1, logp: -Infinity, logq: 0 } : threeAhead(n, TEN8.pr, tenLogs8(th)));
// the top of the hill, by golden-section search
export function tenTop8() {
  let lo = 0;
  let hi = 1;
  const r = (Math.sqrt(5) - 1) / 2;
  for (let i = 0; i < 200; i++) {
    const a = hi - r * (hi - lo);
    const b = lo + r * (hi - lo);
    if (tenGrowth8(a) < tenGrowth8(b)) lo = a;
    else hi = b;
  }
  return (lo + hi) / 2;
}
const T8_SLIDER = { key: "th", label: "Your share of the full bet, θ", min: 0, max: 1, step: 0.05, value: 1, fmt: pct };
SPECS["8.6"] = {
  title: "As n grows: the ten bets, with a share of the full bet",
  note:
    "The ten bets of Part 8.4, played again and again: the Market says 80% for UP, UP comes 80% of the time, and the model gives 99.9% to its side and sees half of the DOWNs coming. You bet the share θ of what the model wants and keep the rest in your pocket. Top: what a dollar becomes after n bets, on a log scale: the mean, and the gambler in the middle, with whom each kind of bet comes its share of the time. The dotted line, once the curves reach it, is what the whole world produced in 2025. Bottom: the chance that you end ahead. The bets run on a log scale.",
  n: { label: "Bets, n", axis: "bets, n", max: 10000, value: 10 },
  params: [T8_SLIDER],
  panels: [
    {
      kind: "log",
      label: "a dollar becomes",
      hline: 0,
      world: true,
      series: [
        { label: "the mean", colour: "c3", f: (n, P) => n * Math.log(tenMean8(P.th)) },
        { label: "the gambler in the middle", colour: "c1", f: (n, P) => n * tenGrowth8(P.th) },
      ],
    },
    { kind: "prob", label: "chance", series: [{ label: "ahead of the start", colour: "c1", f: (n, P) => tenAhead8(n, P.th).p }] },
  ],
  tiles: [
    {
      label: "When the model says UP, you bet as if UP had",
      value: (n, P) => pct2(P.th * 0.999 + (1 - P.th) * 0.8),
      hint: () => "θ × 99.9% + (1 − θ) × 80%, the Market's",
    },
    { label: "Growth rate per bet", value: (n, P) => signed4(tenGrowth8(P.th)), hint: () => `the top of the hill is at θ = ${pct(tenTop8())}` },
    {
      label: "The mean, per starting dollar",
      value: (n, P) => fmtMoney(n * Math.log(tenMean8(P.th))),
      log: (n, P) => n * Math.log(tenMean8(P.th)),
      limit: (P) => toward(tenMean8(P.th) - 1, "grows without limit", "shrinks toward 0", "stays 1"),
    },
    {
      label: "The gambler in the middle",
      value: (n, P) => fmtMoney(n * tenGrowth8(P.th)),
      log: (n, P) => n * tenGrowth8(P.th),
      limit: (P) => toward(tenGrowth8(P.th), "grows without limit", "shrinks toward 0", "stays 1"),
    },
    {
      label: "Chance of ending ahead",
      value: (n, P) => fmtChance(tenAhead8(n, P.th)),
      limit: (P) => (P.th <= 0 ? "stays 0: you bet nothing" : aheadWords8(tenGrowth8(P.th), false)),
    },
  ],
};

// --- Part 9: the S&P 500, where a day is a toss ----------------------------------------
// The real pages (9.1, 9.5, 9.6) read tables that scratchpad/mk9.py wrote from
// cache/sp500-days.csv.gz; 9.2 is the coin that looks like the market; 9.3 and 9.4 use the
// numbers of a year; 9.7 reads the bag of days stake by stake.

const YEAR9 = 252;
const signed3 = (v) => (v < -5e-4 ? "−" : v > 5e-4 ? "+" : "") + Math.abs(v).toFixed(3);
// a chance from the bell curve, with both sides kept, for fmtChance
const bell9 = (z) => {
  const p = normalBelow(z);
  const q = normalBelow(-z);
  return { p, q, logp: Math.log(p), logq: Math.log(q) };
};
const yearsFmt9 = (named) => (n) => n.toLocaleString("en-US") + (named[n] ? `, ${named[n]}` : "");

// n, the median and the worst log of what $1 in stocks became over a stretch of n days, and
// the share of the stretches in which stocks did worse than the savings account
// (scratchpad/mk9.py, from cache/sp500-days.csv.gz)
const STRETCH9 = [
  [1, 0.000678, -0.115886, 0.463481],
  [2, 0.001707, -0.150545, 0.441104],
  [3, 0.002448, -0.143732, 0.43082],
  [4, 0.003237, -0.196009, 0.425819],
  [5, 0.003705, -0.220563, 0.424107],
  [6, 0.00454, -0.24655, 0.41887],
  [7, 0.005037, -0.271104, 0.413278],
  [8, 0.005699, -0.270501, 0.402633],
  [9, 0.006231, -0.286992, 0.400447],
  [10, 0.006954, -0.311547, 0.398966],
  [11, 0.007516, -0.311051, 0.392782],
  [12, 0.008444, -0.307045, 0.392357],
  [13, 0.009137, -0.332945, 0.3877],
  [14, 0.010067, -0.315346, 0.378807],
  [15, 0.010763, -0.338246, 0.376029],
  [16, 0.011127, -0.329569, 0.37125],
  [17, 0.012043, -0.339921, 0.371882],
  [18, 0.012749, -0.344038, 0.372161],
  [19, 0.013505, -0.339295, 0.370322],
  [20, 0.013896, -0.370872, 0.3666],
  [21, 0.014136, -0.396773, 0.36323],
  [22, 0.014519, -0.407124, 0.364097],
  [23, 0.015633, -0.411241, 0.362727],
  [25, 0.016725, -0.409051, 0.365285],
  [26, 0.01699, -0.40745, 0.364268],
  [27, 0.017343, -0.408518, 0.36066],
  [28, 0.017896, -0.402096, 0.358582],
  [30, 0.01866, -0.392927, 0.357134],
  [31, 0.019258, -0.401003, 0.35482],
  [33, 0.019898, -0.383429, 0.352192],
  [34, 0.020585, -0.380096, 0.34964],
  [36, 0.021384, -0.430637, 0.347129],
  [38, 0.021863, -0.4151, 0.343083],
  [40, 0.023445, -0.470584, 0.337266],
  [41, 0.023489, -0.455065, 0.334002],
  [42, 0.02411, -0.451865, 0.335693],
  [44, 0.025169, -0.497779, 0.330107],
  [46, 0.026312, -0.429594, 0.329241],
  [48, 0.027667, -0.459, 0.324241],
  [50, 0.02874, -0.503144, 0.319948],
  [53, 0.030692, -0.514866, 0.316517],
  [55, 0.032054, -0.491282, 0.310329],
  [58, 0.033296, -0.528942, 0.309847],
  [61, 0.03527, -0.518012, 0.310667],
  [63, 0.036476, -0.535597, 0.309203],
  [64, 0.037329, -0.521225, 0.310659],
  [67, 0.038607, -0.525831, 0.312189],
  [70, 0.040361, -0.527232, 0.310288],
  [74, 0.041705, -0.515024, 0.307237],
  [77, 0.04296, -0.498992, 0.30628],
  [81, 0.044936, -0.50926, 0.307373],
  [85, 0.045967, -0.524116, 0.30325],
  [89, 0.047405, -0.500671, 0.301495],
  [93, 0.048936, -0.489749, 0.303775],
  [98, 0.050402, -0.509498, 0.29671],
  [103, 0.053726, -0.524584, 0.283456],
  [108, 0.056508, -0.566739, 0.28089],
  [113, 0.058614, -0.566962, 0.28189],
  [119, 0.062737, -0.593168, 0.278161],
  [124, 0.064885, -0.602399, 0.275468],
  [126, 0.066157, -0.606032, 0.272554],
  [130, 0.068968, -0.628964, 0.271372],
  [137, 0.073136, -0.613764, 0.266826],
  [144, 0.07673, -0.638001, 0.261555],
  [151, 0.080814, -0.60936, 0.257471],
  [158, 0.084842, -0.612979, 0.250867],
  [166, 0.088314, -0.601015, 0.247276],
  [174, 0.090201, -0.636302, 0.240321],
  [182, 0.094691, -0.669519, 0.232154],
  [191, 0.101145, -0.687429, 0.230123],
  [201, 0.107663, -0.715083, 0.228716],
  [210, 0.111976, -0.704388, 0.228964],
  [221, 0.118264, -0.68685, 0.225651],
  [231, 0.124174, -0.678697, 0.217234],
  [243, 0.1308, -0.658208, 0.208968],
  [252, 0.134662, -0.641582, 0.207864],
  [255, 0.136327, -0.655568, 0.207577],
  [267, 0.140844, -0.696703, 0.213576],
  [280, 0.148406, -0.707507, 0.208207],
  [294, 0.155471, -0.72078, 0.203575],
  [308, 0.159539, -0.746146, 0.200146],
  [323, 0.16664, -0.720515, 0.198682],
  [339, 0.177295, -0.790964, 0.20225],
  [356, 0.189686, -0.793354, 0.203529],
  [373, 0.197732, -0.748409, 0.202358],
  [391, 0.204137, -0.719799, 0.205759],
  [411, 0.210811, -0.778768, 0.203059],
  [431, 0.216381, -0.768816, 0.201583],
  [452, 0.222835, -0.767406, 0.19876],
  [474, 0.231299, -0.742159, 0.197563],
  [497, 0.236858, -0.683837, 0.195885],
  [504, 0.24047, -0.683722, 0.194309],
  [521, 0.24816, -0.703599, 0.192471],
  [547, 0.260987, -0.690308, 0.183061],
  [573, 0.275684, -0.675391, 0.187185],
  [602, 0.28632, -0.648528, 0.181049],
  [631, 0.299226, -0.629486, 0.183617],
  [662, 0.311632, -0.586556, 0.187906],
  [694, 0.323992, -0.587759, 0.186629],
  [728, 0.333859, -0.579627, 0.188984],
  [756, 0.345926, -0.570281, 0.195078],
  [764, 0.349489, -0.578917, 0.200439],
  [801, 0.367034, -0.561751, 0.202307],
  [840, 0.385458, -0.515168, 0.209457],
  [881, 0.411425, -0.526809, 0.221713],
  [925, 0.431864, -0.504724, 0.229584],
  [970, 0.45089, -0.464719, 0.228038],
  [1008, 0.465464, -0.511478, 0.228792],
  [1017, 0.469193, -0.480329, 0.2312],
  [1067, 0.49426, -0.477176, 0.236107],
  [1119, 0.516916, -0.400605, 0.236145],
  [1174, 0.532449, -0.405261, 0.236688],
  [1231, 0.543407, -0.420238, 0.24252],
  [1260, 0.542263, -0.438893, 0.241146],
  [1292, 0.556823, -0.419984, 0.247197],
  [1355, 0.576777, -0.324206, 0.231779],
  [1421, 0.607503, -0.277857, 0.223647],
  [1491, 0.639881, -0.149715, 0.22189],
  [1563, 0.676383, -0.160085, 0.168105],
  [1640, 0.710286, -0.256476, 0.144394],
  [1720, 0.719908, -0.344427, 0.132706],
  [1764, 0.703532, -0.410162, 0.137124],
  [1804, 0.655359, -0.410504, 0.147624],
  [1893, 0.641428, -0.401697, 0.144475],
  [1985, 0.670925, -0.438897, 0.12523],
  [2082, 0.728462, -0.544498, 0.117016],
  [2184, 0.740713, -0.612453, 0.112269],
  [2291, 0.762385, -0.581484, 0.110504],
  [2403, 0.802942, -0.524186, 0.109094],
  [2520, 0.842134, -0.428466, 0.114724],
  [2644, 0.894818, -0.271243, 0.136217],
  [2773, 0.957084, -0.258518, 0.148503],
  [2909, 0.993453, -0.129614, 0.16102],
  [3024, 1.015319, 0.007435, 0.176042],
  [3051, 1.017543, -0.005526, 0.167581],
  [3200, 1.054331, 0.103572, 0.097423],
  [3357, 1.101073, 0.196002, 0.039341],
  [3521, 1.174841, 0.358484, 0.0004],
  [3528, 1.17824, 0.363969, 0.0],
  [3693, 1.221125, 0.479464, 0.0],
  [3780, 1.214256, 0.507412, 0.0],
  [3874, 1.198243, 0.49943, 0.0],
  [4063, 1.240127, 0.551168, 0.0],
  [4262, 1.303902, 0.667641, 0.0],
  [4471, 1.383242, 0.814713, 0.0],
  [4689, 1.502833, 0.855746, 0.0],
  [4919, 1.640643, 0.769773, 0.0],
  [5040, 1.692407, 0.839714, 0.0],
  [5159, 1.707503, 0.895469, 0.0],
  [5412, 1.778196, 1.177072, 0.0],
  [5676, 1.884721, 1.260887, 0.0],
  [5954, 1.986953, 1.437672, 0.0],
  [6245, 2.162941, 1.632688, 0.0],
  [6300, 2.185649, 1.653251, 0.0],
  [6551, 2.155324, 1.819788, 0.0],
  [6871, 2.40807, 2.110713, 0.0],
  [7207, 2.687053, 2.330542, 0.0],
  [7560, 2.944416, 2.696301, 0.0],
];
const DAY9 = { gap: 0.00030127, gapSd: 0.01169293, growth: 0.00040122, meanFactor: 1.00046964, days: 8516, none: 3569 };

// Part 9.4: the bag with every day moved by the same amount, so that its edge per year is e.
// For each e: the mean and the SD of a day's log over the savings account for the stakes
// 265%, 132.5% and 100% (scratchpad/mk9.py)
const BELIEF9 = [
  [0.0, -0.00048295, 0.0311669, -0.0001201, 0.0155095, -6.8355e-05, 0.0116973],
  [0.01, -0.00037771, 0.0311636, -6.7513e-05, 0.0155087, -2.8671e-05, 0.0116968],
  [0.02, -0.00027248, 0.0311603, -1.493e-05, 0.0155079, 1.101e-05, 0.0116963],
  [0.03, -0.00016725, 0.031157, 3.765e-05, 0.015507, 5.069e-05, 0.0116959],
  [0.04, -6.2041e-05, 0.0311537, 9.0227e-05, 0.0155062, 9.0369e-05, 0.0116954],
  [0.05, 4.316e-05, 0.0311504, 0.0001428, 0.0155054, 0.00013005, 0.0116949],
  [0.06, 0.00014835, 0.031147, 0.00019537, 0.0155046, 0.00016972, 0.0116945],
  [0.07, 0.00025353, 0.0311437, 0.00024794, 0.0155038, 0.00020939, 0.011694],
  [0.08, 0.0003587, 0.0311404, 0.00030051, 0.015503, 0.00024907, 0.0116935],
  [0.09, 0.00046385, 0.0311371, 0.00035307, 0.0155021, 0.00028874, 0.0116931],
  [0.0931604, 0.00049708, 0.0311361, 0.00036968, 0.0155019, 0.00030127, 0.0116929],
  [0.1, 0.000569, 0.0311338, 0.00040563, 0.0155013, 0.00032841, 0.0116926],
  [0.11, 0.00067413, 0.0311305, 0.00045819, 0.0155005, 0.00036807, 0.0116921],
  [0.12, 0.00077925, 0.0311272, 0.00051074, 0.0154997, 0.00040774, 0.0116917],
  [0.13, 0.00088437, 0.0311239, 0.0005633, 0.0154989, 0.0004474, 0.0116912],
  [0.14, 0.00098947, 0.0311205, 0.00061585, 0.0154981, 0.00048707, 0.0116908],
  [0.15, 0.0010946, 0.0311172, 0.00066839, 0.0154972, 0.00052673, 0.0116903],
];

// Part 9.5: n, and the average penalty over the 8,495 days with 21 days before them, if the
// forecast of each day is a bell curve with the usual move of the n days before it (or of all
// the days so far, if there are fewer) (scratchpad/mk9.py)
const LOOK9 = [
  [1, null],
  [2, 14990.214135],
  [3, 0.341746],
  [4, -2.565539],
  [5, -2.822109],
  [6, -2.976595],
  [7, -3.079656],
  [8, -3.126514],
  [9, -3.157401],
  [10, -3.171571],
  [11, -3.182229],
  [12, -3.188332],
  [13, -3.19164],
  [14, -3.196963],
  [15, -3.197326],
  [16, -3.2017],
  [17, -3.202995],
  [18, -3.203899],
  [19, -3.206537],
  [20, -3.205682],
  [21, -3.20661],
  [22, -3.207599],
  [24, -3.20805],
  [25, -3.207216],
  [26, -3.204072],
  [27, -3.205009],
  [29, -3.206328],
  [30, -3.205579],
  [31, -3.205091],
  [33, -3.205483],
  [35, -3.204176],
  [36, -3.203905],
  [38, -3.202945],
  [40, -3.20345],
  [42, -3.202473],
  [44, -3.20173],
  [46, -3.200697],
  [48, -3.200301],
  [51, -3.199912],
  [53, -3.198932],
  [56, -3.197482],
  [59, -3.195548],
  [61, -3.195014],
  [63, -3.193246],
  [64, -3.192419],
  [68, -3.189304],
  [71, -3.187646],
  [74, -3.18557],
  [78, -3.183616],
  [82, -3.180539],
  [86, -3.175924],
  [90, -3.172106],
  [95, -3.169239],
  [99, -3.16751],
  [104, -3.166302],
  [109, -3.164578],
  [114, -3.162079],
  [120, -3.160601],
  [126, -3.158002],
  [132, -3.156337],
  [139, -3.15404],
  [145, -3.153161],
  [153, -3.152761],
  [160, -3.151489],
  [168, -3.148663],
  [176, -3.147428],
  [185, -3.145283],
  [194, -3.142072],
  [203, -3.139323],
  [213, -3.136755],
  [224, -3.13347],
  [235, -3.129471],
  [246, -3.125904],
  [252, -3.124085],
  [258, -3.121308],
  [271, -3.116564],
  [284, -3.113331],
  [298, -3.112385],
  [313, -3.11152],
  [328, -3.109472],
  [344, -3.106707],
  [361, -3.103812],
  [379, -3.098906],
  [397, -3.096209],
  [417, -3.094692],
  [437, -3.089982],
  [459, -3.08463],
  [481, -3.080089],
  [504, -3.077436],
  [505, -3.077315],
  [530, -3.076241],
  [556, -3.074503],
  [583, -3.072517],
  [612, -3.071241],
  [642, -3.07025],
  [673, -3.06688],
  [706, -3.063667],
  [741, -3.060644],
  [777, -3.055843],
  [815, -3.05058],
  [855, -3.044169],
  [897, -3.037056],
  [941, -3.030724],
  [987, -3.024655],
  [1036, -3.021071],
  [1086, -3.017018],
  [1140, -3.014517],
  [1196, -3.011205],
  [1254, -3.006795],
  [1260, -3.006769],
  [1316, -3.005892],
  [1380, -3.0023],
  [1448, -3.000252],
  [1519, -3.000047],
  [1594, -3.004303],
  [1672, -3.004562],
  [1754, -3.004343],
  [1840, -3.005164],
  [1930, -3.004249],
  [2025, -3.004456],
  [2124, -3.004537],
  [2228, -3.010738],
  [2337, -3.01024],
  [2452, -3.010733],
  [2520, -3.013196],
  [2572, -3.016304],
  [2698, -3.017536],
  [2831, -3.025673],
  [2970, -3.037908],
  [3115, -3.036285],
  [3268, -3.033278],
  [3428, -3.032836],
  [3597, -3.030621],
  [3773, -3.025244],
  [3958, -3.019611],
  [4152, -3.019698],
  [4356, -3.018318],
  [4569, -3.020355],
  [4793, -3.021416],
  [5029, -3.023769],
  [5040, -3.023911],
  [5275, -3.025116],
  [5534, -3.026578],
  [5805, -3.027596],
  [6090, -3.027339],
  [6389, -3.026678],
  [6702, -3.025755],
  [7031, -3.025501],
  [7376, -3.025817],
  [7737, -3.026408],
  [8117, -3.026675],
  [8515, -3.026807],
];

// Part 9.6: n, the share of the real stretches of n days in which the follower with the steady
// gambler's ride (179% on average) grew faster than the steady gambler (132.5%), the same share
// in 200,000 pasts made of quarters (63 days in a row) drawn from the 34 years, and the log of
// the follower's money over the steady gambler's in the worst real stretch (scratchpad/mk9.py)
const FOLLOW9 = [
  [1, 0.517496, 0.5186, -0.11818, 7e-05],
  [2, 0.518262, 0.519, -0.121386, 0.000139],
  [3, 0.52584, 0.5271, -0.164524, 0.000267],
  [4, 0.521673, 0.5207, -0.168217, 0.000284],
  [5, 0.519502, 0.5204, -0.180687, 0.000263],
  [6, 0.515568, 0.5166, -0.188001, 0.000283],
  [7, 0.518096, 0.5175, -0.148923, 0.000362],
  [8, 0.519215, 0.5175, -0.150081, 0.000414],
  [9, 0.510578, 0.5115, -0.149051, 0.000297],
  [10, 0.505113, 0.5052, -0.176489, 0.000185],
  [11, 0.503644, 0.5047, -0.188933, 0.000128],
  [12, 0.500059, 0.5019, -0.212774, 4e-06],
  [13, 0.500118, 0.499, -0.228897, 1.6e-05],
  [14, 0.496883, 0.4968, -0.219047, -0.000147],
  [15, 0.498353, 0.497, -0.2491, -6.1e-05],
  [16, 0.499235, 0.4985, -0.226935, -2.7e-05],
  [17, 0.497412, 0.4981, -0.231586, -0.000125],
  [18, 0.490411, 0.4897, -0.256806, -0.000436],
  [19, 0.493881, 0.4942, -0.240092, -0.000323],
  [20, 0.491232, 0.4922, -0.212714, -0.000496],
  [21, 0.488701, 0.4871, -0.231073, -0.000643],
  [22, 0.484285, 0.4845, -0.231004, -0.000736],
  [23, 0.486226, 0.4859, -0.242705, -0.000731],
  [25, 0.484338, 0.4821, -0.251061, -0.000842],
  [26, 0.484984, 0.4848, -0.271163, -0.000875],
  [27, 0.484452, 0.4847, -0.263828, -0.000918],
  [28, 0.48392, 0.4847, -0.242747, -0.001009],
  [30, 0.482856, 0.4811, -0.251487, -0.001018],
  [31, 0.479142, 0.4802, -0.246563, -0.001429],
  [33, 0.471711, 0.4732, -0.262947, -0.001826],
  [34, 0.470117, 0.4717, -0.263052, -0.00189],
  [36, 0.468459, 0.4693, -0.24222, -0.002138],
  [38, 0.466682, 0.4664, -0.250716, -0.002276],
  [40, 0.473045, 0.4716, -0.260153, -0.002122],
  [41, 0.472275, 0.4732, -0.268464, -0.002292],
  [44, 0.466895, 0.468, -0.271105, -0.00263],
  [46, 0.467949, 0.4677, -0.276141, -0.002618],
  [48, 0.465935, 0.4672, -0.27919, -0.002802],
  [50, 0.462738, 0.4632, -0.283965, -0.002964],
  [53, 0.459712, 0.46, -0.291071, -0.003718],
  [55, 0.458993, 0.4599, -0.28787, -0.003742],
  [58, 0.457383, 0.4591, -0.283378, -0.003874],
  [61, 0.460974, 0.4618, -0.291334, -0.003931],
  [63, 0.458718, 0.4576, -0.291568, -0.003948],
  [64, 0.459245, 0.4627, -0.293746, -0.004232],
  [67, 0.453964, 0.4718, -0.274205, -0.004586],
  [70, 0.459571, 0.4746, -0.293313, -0.004936],
  [74, 0.454341, 0.4788, -0.303124, -0.004801],
  [77, 0.453436, 0.4814, -0.300718, -0.00509],
  [81, 0.454244, 0.4829, -0.304502, -0.005718],
  [85, 0.450427, 0.4848, -0.305027, -0.006384],
  [89, 0.44803, 0.4849, -0.300608, -0.006366],
  [93, 0.446344, 0.4864, -0.29534, -0.006479],
  [98, 0.450053, 0.4867, -0.292327, -0.006561],
  [103, 0.45044, 0.4876, -0.280133, -0.006984],
  [108, 0.451421, 0.4857, -0.264799, -0.00655],
  [113, 0.451809, 0.4884, -0.266873, -0.00689],
  [119, 0.454989, 0.4879, -0.266523, -0.006728],
  [124, 0.457524, 0.4872, -0.267412, -0.006882],
  [126, 0.458229, 0.487, -0.268874, -0.006258],
  [130, 0.458925, 0.4927, -0.27139, -0.006672],
  [137, 0.456921, 0.4937, -0.271303, -0.00722],
  [144, 0.452407, 0.4971, -0.28006, -0.007735],
  [151, 0.447765, 0.4999, -0.277669, -0.008318],
  [158, 0.443953, 0.4986, -0.283009, -0.008852],
  [166, 0.447252, 0.5029, -0.299122, -0.008969],
  [174, 0.445523, 0.5045, -0.300413, -0.008891],
  [182, 0.44907, 0.5035, -0.302483, -0.007957],
  [191, 0.448835, 0.5036, -0.301081, -0.008358],
  [201, 0.448413, 0.5083, -0.281987, -0.008912],
  [210, 0.443963, 0.5099, -0.26967, -0.010519],
  [221, 0.451302, 0.5115, -0.288188, -0.009996],
  [231, 0.464398, 0.5137, -0.290187, -0.008175],
  [243, 0.478487, 0.5132, -0.297608, -0.004713],
  [252, 0.482638, 0.5161, -0.295914, -0.004249],
  [255, 0.483539, 0.5165, -0.289351, -0.004266],
  [267, 0.486303, 0.5187, -0.272533, -0.003642],
  [280, 0.491562, 0.5233, -0.26341, -0.001858],
  [294, 0.501034, 0.5223, -0.278358, 0.000518],
  [308, 0.509806, 0.5253, -0.280816, 0.002383],
  [323, 0.513058, 0.5279, -0.285393, 0.003978],
  [339, 0.517119, 0.5313, -0.254172, 0.004235],
  [356, 0.518441, 0.5303, -0.258015, 0.005882],
  [373, 0.5264, 0.5337, -0.248191, 0.008515],
  [391, 0.535811, 0.5365, -0.27049, 0.010348],
  [411, 0.543795, 0.537, -0.23893, 0.011579],
  [431, 0.55491, 0.539, -0.286774, 0.014927],
  [452, 0.565034, 0.5425, -0.291254, 0.015879],
  [474, 0.571677, 0.5447, -0.294692, 0.016679],
  [497, 0.574813, 0.5444, -0.314964, 0.018538],
  [504, 0.572445, 0.5483, -0.310737, 0.019587],
  [521, 0.578289, 0.5488, -0.312646, 0.02127],
  [547, 0.577164, 0.5513, -0.346801, 0.021956],
  [573, 0.575906, 0.5534, -0.345225, 0.023277],
  [602, 0.586355, 0.555, -0.333986, 0.023923],
  [631, 0.586102, 0.5612, -0.278125, 0.021268],
  [662, 0.570847, 0.5614, -0.285541, 0.020397],
  [694, 0.561549, 0.5643, -0.293868, 0.017826],
  [728, 0.561304, 0.5681, -0.294998, 0.020495],
  [756, 0.560108, 0.5685, -0.30353, 0.019401],
  [764, 0.559654, 0.57, -0.292513, 0.019873],
  [801, 0.57141, 0.5718, -0.294964, 0.019724],
  [840, 0.569363, 0.5771, -0.317652, 0.021205],
  [881, 0.567575, 0.5785, -0.33362, 0.023126],
  [925, 0.557034, 0.5798, -0.327676, 0.027692],
  [970, 0.56698, 0.5839, -0.334685, 0.043613],
  [1017, 0.572, 0.5863, -0.333561, 0.045243],
  [1067, 0.588859, 0.5904, -0.343442, 0.048359],
  [1119, 0.594755, 0.5928, -0.36648, 0.051755],
  [1174, 0.616642, 0.5986, -0.399553, 0.050348],
  [1231, 0.62174, 0.5978, -0.425394, 0.059578],
  [1260, 0.626016, 0.601, -0.426944, 0.062747],
  [1292, 0.622007, 0.6014, -0.439001, 0.079725],
  [1355, 0.630969, 0.6058, -0.461801, 0.089951],
  [1421, 0.647266, 0.6074, -0.420081, 0.08372],
  [1491, 0.670794, 0.6127, -0.437034, 0.079271],
  [1563, 0.669111, 0.6164, -0.437096, 0.099884],
  [1640, 0.653919, 0.6183, -0.435735, 0.100062],
  [1720, 0.661763, 0.6233, -0.436079, 0.118051],
  [1804, 0.66334, 0.6274, -0.412916, 0.128707],
  [1893, 0.675725, 0.6311, -0.407914, 0.140904],
  [1985, 0.70101, 0.6335, -0.425267, 0.153807],
  [2082, 0.717638, 0.6364, -0.414461, 0.169669],
  [2184, 0.74925, 0.6411, -0.438878, 0.174449],
  [2291, 0.790877, 0.6469, -0.444464, 0.17323],
  [2403, 0.80651, 0.6519, -0.455352, 0.185905],
  [2520, 0.829915, 0.6534, -0.426686, 0.198162],
  [2644, 0.846586, 0.6573, -0.421619, 0.204729],
  [2773, 0.849582, 0.6635, -0.404451, 0.204811],
  [2909, 0.816512, 0.6654, -0.415332, 0.207108],
  [3051, 0.830223, 0.672, -0.389649, 0.221371],
  [3200, 0.858003, 0.6764, -0.37027, 0.231279],
  [3357, 0.894574, 0.6799, -0.1853, 0.2413],
  [3521, 0.913531, 0.6842, -0.17274, 0.251419],
  [3693, 0.917496, 0.6893, -0.091091, 0.239253],
  [3780, 0.951868, 0.6913, -0.096469, 0.24902],
  [3874, 0.963386, 0.6937, -0.071163, 0.275718],
  [4063, 0.979793, 0.6973, -0.049986, 0.29609],
  [4262, 0.983314, 0.7034, -0.035294, 0.363233],
  [4471, 0.896194, 0.7085, -0.075295, 0.431006],
  [4689, 0.861024, 0.7127, -0.178361, 0.421724],
  [4919, 0.862702, 0.7192, -0.276685, 0.425087],
  [5040, 0.852747, 0.721, -0.254757, 0.426401],
  [5159, 0.879988, 0.7238, -0.254912, 0.417301],
  [5412, 0.949114, 0.7287, -0.100723, 0.392566],
  [5676, 0.998592, 0.734, -0.008602, 0.356189],
  [5954, 0.99922, 0.7389, -0.012577, 0.391034],
  [6048, 1.0, 0.7418, 0.05856, 0.397975],
  [6245, 1.0, 0.7444, 0.115875, 0.413307],
  [6300, 1.0, 0.746, 0.105238, 0.408266],
  [6551, 1.0, 0.7512, 0.126015, 0.367683],
  [6871, 1.0, 0.7556, 0.13643, 0.303258],
  [7207, 1.0, 0.7608, 0.103073, 0.362459],
  [7560, 1.0, 0.7667, 0.048903, 0.518097],
];
const FOLLOWER9 = { stake: 1.7945, growth: 0.1321, steady: 0.1183, behind: 5958 };

// Part 9.7: for every stake f from 0% to 700%, in steps of 2.5%, a day of the bag: the mean log of the factor, the
// mean and the SD of its log over the holder's (100%), and over the savings account's
// (scratchpad/mk9.py)
const HILL9 = [
  [0.0, 9.994023e-05, -0.000301275, 0.0116929, 0.0, 0.0],
  [0.025, 0.0001091387, -0.000292076, 0.0114008, 9.19851e-06, 0.000292154],
  [0.05, 0.0001182518, -0.000282963, 0.0111088, 1.83116e-05, 0.000584305],
  [0.075, 0.0001272795, -0.000273936, 0.0108167, 2.73392e-05, 0.000876453],
  [0.1, 0.0001362217, -0.000264993, 0.0105246, 3.62814e-05, 0.0011686],
  [0.125, 0.0001450785, -0.000256137, 0.0102325, 4.51382e-05, 0.00146074],
  [0.15, 0.0001538498, -0.000247365, 0.00994038, 5.39096e-05, 0.00175289],
  [0.175, 0.0001625357, -0.000238679, 0.00964828, 6.25955e-05, 0.00204504],
  [0.2, 0.0001711362, -0.000230079, 0.00935617, 7.1196e-05, 0.00233719],
  [0.225, 0.0001796513, -0.000221564, 0.00906405, 7.97111e-05, 0.00262934],
  [0.25, 0.000188081, -0.000213134, 0.00877193, 8.81407e-05, 0.00292149],
  [0.275, 0.0001964252, -0.00020479, 0.0084798, 9.64849e-05, 0.00321366],
  [0.3, 0.000204684, -0.000196531, 0.00818766, 0.000104744, 0.00350582],
  [0.325, 0.0002128573, -0.000188358, 0.00789551, 0.000112917, 0.003798],
  [0.35, 0.0002209452, -0.00018027, 0.00760335, 0.000121005, 0.00409018],
  [0.375, 0.0002289477, -0.000172267, 0.00731118, 0.000129007, 0.00438237],
  [0.4, 0.0002368647, -0.00016435, 0.00701899, 0.000136924, 0.00467458],
  [0.425, 0.0002446963, -0.000156519, 0.00672679, 0.000144756, 0.00496679],
  [0.45, 0.0002524424, -0.000148773, 0.00643457, 0.000152502, 0.00525901],
  [0.475, 0.000260103, -0.000141112, 0.00614234, 0.000160163, 0.00555125],
  [0.5, 0.0002676782, -0.000133537, 0.00585009, 0.000167738, 0.0058435],
  [0.525, 0.0002751679, -0.000126047, 0.00555782, 0.000175228, 0.00613577],
  [0.55, 0.0002825721, -0.000118643, 0.00526553, 0.000182632, 0.00642805],
  [0.575, 0.0002898908, -0.000111324, 0.00497323, 0.000189951, 0.00672035],
  [0.6, 0.000297124, -0.000104091, 0.0046809, 0.000197184, 0.00701267],
  [0.625, 0.0003042716, -9.69435e-05, 0.00438855, 0.000204331, 0.007305],
  [0.65, 0.0003113338, -8.98813e-05, 0.00409617, 0.000211394, 0.00759736],
  [0.675, 0.0003183103, -8.29048e-05, 0.00380378, 0.00021837, 0.00788973],
  [0.7, 0.0003252014, -7.60137e-05, 0.00351135, 0.000225261, 0.00818213],
  [0.725, 0.0003320068, -6.92083e-05, 0.00321891, 0.000232067, 0.00847455],
  [0.75, 0.0003387267, -6.24884e-05, 0.00292643, 0.000238787, 0.00876699],
  [0.775, 0.000345361, -5.58541e-05, 0.00263393, 0.000245421, 0.00905946],
  [0.8, 0.0003519097, -4.93054e-05, 0.0023414, 0.000251969, 0.00935195],
  [0.825, 0.0003583727, -4.28424e-05, 0.00204884, 0.000258433, 0.00964447],
  [0.85, 0.0003647502, -3.64649e-05, 0.00175625, 0.00026481, 0.00993702],
  [0.875, 0.0003710419, -3.01732e-05, 0.00146362, 0.000271102, 0.0102296],
  [0.9, 0.000377248, -2.39671e-05, 0.00117097, 0.000277308, 0.0105222],
  [0.925, 0.0003833683, -1.78468e-05, 0.000878278, 0.000283428, 0.0108148],
  [0.95, 0.000389403, -1.18121e-05, 0.000585554, 0.000289463, 0.0111075],
  [0.975, 0.0003953519, -5.86317e-06, 0.000292795, 0.000295412, 0.0114002],
  [1.0, 0.0004012151, 0.0, 0.0, 0.000301275, 0.0116929],
  [1.025, 0.0004069925, 5.7774e-06, 0.000292833, 0.000307052, 0.0119857],
  [1.05, 0.0004126841, 1.1469e-05, 0.000585704, 0.000312744, 0.0122785],
  [1.075, 0.0004182899, 1.70748e-05, 0.000878614, 0.00031835, 0.0125713],
  [1.1, 0.0004238098, 2.25947e-05, 0.00117156, 0.00032387, 0.0128642],
  [1.125, 0.0004292439, 2.80288e-05, 0.00146456, 0.000329304, 0.0131571],
  [1.15, 0.0004345921, 3.3377e-05, 0.00175759, 0.000334652, 0.0134501],
  [1.175, 0.0004398544, 3.86393e-05, 0.00205067, 0.000339914, 0.0137431],
  [1.2, 0.0004450308, 4.38157e-05, 0.00234379, 0.000345091, 0.0140361],
  [1.225, 0.0004501212, 4.89061e-05, 0.00263696, 0.000350181, 0.0143292],
  [1.25, 0.0004551256, 5.39105e-05, 0.00293017, 0.000355185, 0.0146223],
  [1.275, 0.000460044, 5.88289e-05, 0.00322343, 0.000360104, 0.0149154],
  [1.3, 0.0004648763, 6.36612e-05, 0.00351673, 0.000364936, 0.0152086],
  [1.325, 0.0004696226, 6.84075e-05, 0.00381009, 0.000369682, 0.0155019],
  [1.35, 0.0004742828, 7.30677e-05, 0.0041035, 0.000374343, 0.0157952],
  [1.375, 0.0004788568, 7.76417e-05, 0.00439696, 0.000378917, 0.0160885],
  [1.4, 0.0004833447, 8.21296e-05, 0.00469047, 0.000383404, 0.0163819],
  [1.425, 0.0004877464, 8.65313e-05, 0.00498403, 0.000387806, 0.0166754],
  [1.45, 0.0004920619, 9.08468e-05, 0.00527764, 0.000392122, 0.0169689],
  [1.475, 0.0004962911, 9.5076e-05, 0.00557132, 0.000396351, 0.0172624],
  [1.5, 0.0005004341, 9.9219e-05, 0.00586504, 0.000400494, 0.017556],
  [1.525, 0.0005044907, 0.000103276, 0.00615883, 0.00040455, 0.0178496],
  [1.55, 0.000508461, 0.000107246, 0.00645267, 0.000408521, 0.0181433],
  [1.575, 0.0005123448, 0.00011113, 0.00674657, 0.000412405, 0.0184371],
  [1.6, 0.0005161423, 0.000114927, 0.00704053, 0.000416202, 0.0187309],
  [1.625, 0.0005198533, 0.000118638, 0.00733455, 0.000419913, 0.0190248],
  [1.65, 0.0005234778, 0.000122263, 0.00762864, 0.000423538, 0.0193187],
  [1.675, 0.0005270158, 0.000125801, 0.00792279, 0.000427076, 0.0196127],
  [1.7, 0.0005304672, 0.000129252, 0.008217, 0.000430527, 0.0199068],
  [1.725, 0.000533832, 0.000132617, 0.00851127, 0.000433892, 0.0202009],
  [1.75, 0.0005371101, 0.000135895, 0.00880562, 0.00043717, 0.0204951],
  [1.775, 0.0005403015, 0.000139086, 0.00910003, 0.000440361, 0.0207893],
  [1.8, 0.0005434063, 0.000142191, 0.0093945, 0.000443466, 0.0210836],
  [1.825, 0.0005464242, 0.000145209, 0.00968905, 0.000446484, 0.021378],
  [1.85, 0.0005493553, 0.00014814, 0.00998367, 0.000449415, 0.0216724],
  [1.875, 0.0005521996, 0.000150985, 0.0102784, 0.000452259, 0.0219669],
  [1.9, 0.000554957, 0.000153742, 0.0105731, 0.000455017, 0.0222615],
  [1.925, 0.0005576274, 0.000156412, 0.0108679, 0.000457687, 0.0225562],
  [1.95, 0.0005602109, 0.000158996, 0.0111629, 0.000460271, 0.0228509],
  [1.975, 0.0005627073, 0.000161492, 0.0114578, 0.000462767, 0.0231457],
  [2.0, 0.0005651166, 0.000163901, 0.0117529, 0.000465176, 0.0234405],
  [2.025, 0.0005674388, 0.000166224, 0.012048, 0.000467499, 0.0237355],
  [2.05, 0.0005696738, 0.000168459, 0.0123433, 0.000469734, 0.0240305],
  [2.075, 0.0005718216, 0.000170606, 0.0126385, 0.000471881, 0.0243256],
  [2.1, 0.0005738821, 0.000172667, 0.0129339, 0.000473942, 0.0246207],
  [2.125, 0.0005758553, 0.00017464, 0.0132294, 0.000475915, 0.024916],
  [2.15, 0.0005777411, 0.000176526, 0.0135249, 0.000477801, 0.0252113],
  [2.175, 0.0005795395, 0.000178324, 0.0138205, 0.000479599, 0.0255067],
  [2.2, 0.0005812504, 0.000180035, 0.0141163, 0.00048131, 0.0258022],
  [2.225, 0.0005828738, 0.000181659, 0.0144121, 0.000482934, 0.0260977],
  [2.25, 0.0005844095, 0.000183194, 0.0147079, 0.000484469, 0.0263934],
  [2.275, 0.0005858577, 0.000184643, 0.0150039, 0.000485917, 0.0266891],
  [2.3, 0.0005872181, 0.000186003, 0.0153, 0.000487278, 0.0269849],
  [2.325, 0.0005884908, 0.000187276, 0.0155961, 0.000488551, 0.0272808],
  [2.35, 0.0005896757, 0.000188461, 0.0158924, 0.000489735, 0.0275768],
  [2.375, 0.0005907728, 0.000189558, 0.0161887, 0.000490833, 0.0278729],
  [2.4, 0.0005917819, 0.000190567, 0.0164851, 0.000491842, 0.0281691],
  [2.425, 0.000592703, 0.000191488, 0.0167817, 0.000492763, 0.0284654],
  [2.45, 0.0005935361, 0.000192321, 0.0170783, 0.000493596, 0.0287617],
  [2.475, 0.000594281, 0.000193066, 0.017375, 0.000494341, 0.0290582],
  [2.5, 0.0005949378, 0.000193723, 0.0176718, 0.000494998, 0.0293547],
  [2.525, 0.0005955064, 0.000194291, 0.0179687, 0.000495566, 0.0296514],
  [2.55, 0.0005959867, 0.000194772, 0.0182658, 0.000496046, 0.0299481],
  [2.575, 0.0005963786, 0.000195164, 0.0185629, 0.000496438, 0.0302449],
  [2.6, 0.0005966822, 0.000195467, 0.0188601, 0.000496742, 0.0305419],
  [2.625, 0.0005968972, 0.000195682, 0.0191574, 0.000496957, 0.0308389],
  [2.65, 0.0005970237, 0.000195809, 0.0194549, 0.000497083, 0.0311361],
  [2.675, 0.0005970615, 0.000195846, 0.0197524, 0.000497121, 0.0314333],
  [2.7, 0.0005970107, 0.000195796, 0.0200501, 0.00049707, 0.0317306],
  [2.725, 0.0005968711, 0.000195656, 0.0203478, 0.000496931, 0.0320281],
  [2.75, 0.0005966427, 0.000195428, 0.0206457, 0.000496703, 0.0323257],
  [2.775, 0.0005963255, 0.00019511, 0.0209437, 0.000496385, 0.0326233],
  [2.8, 0.0005959192, 0.000194704, 0.0212418, 0.000495979, 0.0329211],
  [2.825, 0.0005954239, 0.000194209, 0.02154, 0.000495484, 0.033219],
  [2.85, 0.0005948395, 0.000193624, 0.0218383, 0.000494899, 0.033517],
  [2.875, 0.0005941659, 0.000192951, 0.0221368, 0.000494226, 0.0338151],
  [2.9, 0.000593403, 0.000192188, 0.0224353, 0.000493463, 0.0341133],
  [2.925, 0.0005925508, 0.000191336, 0.022734, 0.000492611, 0.0344117],
  [2.95, 0.0005916092, 0.000190394, 0.0230328, 0.000491669, 0.0347101],
  [2.975, 0.0005905781, 0.000189363, 0.0233317, 0.000490638, 0.0350087],
  [3.0, 0.0005894575, 0.000188242, 0.0236308, 0.000489517, 0.0353074],
  [3.025, 0.0005882472, 0.000187032, 0.0239299, 0.000488307, 0.0356062],
  [3.05, 0.0005869471, 0.000185732, 0.0242292, 0.000487007, 0.0359051],
  [3.075, 0.0005855573, 0.000184342, 0.0245286, 0.000485617, 0.0362042],
  [3.1, 0.0005840775, 0.000182862, 0.0248282, 0.000484137, 0.0365034],
  [3.125, 0.0005825078, 0.000181293, 0.0251279, 0.000482568, 0.0368027],
  [3.15, 0.000580848, 0.000179633, 0.0254277, 0.000480908, 0.0371021],
  [3.175, 0.0005790981, 0.000177883, 0.0257276, 0.000479158, 0.0374017],
  [3.2, 0.0005772579, 0.000176043, 0.0260277, 0.000477318, 0.0377014],
  [3.225, 0.0005753274, 0.000174112, 0.0263279, 0.000475387, 0.0380012],
  [3.25, 0.0005733065, 0.000172091, 0.0266283, 0.000473366, 0.0383012],
  [3.275, 0.0005711952, 0.00016998, 0.0269288, 0.000471255, 0.0386013],
  [3.3, 0.0005689932, 0.000167778, 0.0272294, 0.000469053, 0.0389015],
  [3.325, 0.0005667005, 0.000165485, 0.0275302, 0.00046676, 0.0392018],
  [3.35, 0.0005643171, 0.000163102, 0.0278311, 0.000464377, 0.0395023],
  [3.375, 0.0005618428, 0.000160628, 0.0281321, 0.000461903, 0.039803],
  [3.4, 0.0005592776, 0.000158062, 0.0284333, 0.000459337, 0.0401038],
  [3.425, 0.0005566213, 0.000155406, 0.0287347, 0.000456681, 0.0404047],
  [3.45, 0.0005538738, 0.000152659, 0.0290362, 0.000453934, 0.0407058],
  [3.475, 0.0005510351, 0.00014982, 0.0293378, 0.000451095, 0.041007],
  [3.5, 0.0005481051, 0.00014689, 0.0296396, 0.000448165, 0.0413083],
  [3.525, 0.0005450836, 0.000143868, 0.0299416, 0.000445143, 0.0416098],
  [3.55, 0.0005419705, 0.000140755, 0.0302437, 0.00044203, 0.0419115],
  [3.575, 0.0005387658, 0.000137551, 0.030546, 0.000438826, 0.0422133],
  [3.6, 0.0005354694, 0.000134254, 0.0308484, 0.000435529, 0.0425153],
  [3.625, 0.0005320811, 0.000130866, 0.031151, 0.000432141, 0.0428174],
  [3.65, 0.0005286008, 0.000127386, 0.0314537, 0.000428661, 0.0431196],
  [3.675, 0.0005250284, 0.000123813, 0.0317566, 0.000425088, 0.0434221],
  [3.7, 0.0005213639, 0.000120149, 0.0320597, 0.000421424, 0.0437247],
  [3.725, 0.0005176071, 0.000116392, 0.0323629, 0.000417667, 0.0440274],
  [3.75, 0.0005137579, 0.000112543, 0.0326663, 0.000413818, 0.0443303],
  [3.775, 0.0005098161, 0.000108601, 0.0329699, 0.000409876, 0.0446334],
  [3.8, 0.0005057818, 0.000104567, 0.0332736, 0.000405842, 0.0449366],
  [3.825, 0.0005016547, 0.00010044, 0.0335775, 0.000401714, 0.04524],
  [3.85, 0.0004974347, 9.62196e-05, 0.0338816, 0.000397494, 0.0455436],
  [3.875, 0.0004931218, 9.19067e-05, 0.0341859, 0.000393182, 0.0458474],
  [3.9, 0.0004887157, 8.75006e-05, 0.0344903, 0.000388776, 0.0461513],
  [3.925, 0.0004842165, 8.30014e-05, 0.0347949, 0.000384276, 0.0464554],
  [3.95, 0.0004796239, 7.84088e-05, 0.0350997, 0.000379684, 0.0467596],
  [3.975, 0.0004749379, 7.37228e-05, 0.0354047, 0.000374998, 0.0470641],
  [4.0, 0.0004701583, 6.89432e-05, 0.0357099, 0.000370218, 0.0473687],
  [4.025, 0.000465285, 6.40699e-05, 0.0360152, 0.000365345, 0.0476735],
  [4.05, 0.0004603179, 5.91028e-05, 0.0363208, 0.000360378, 0.0479785],
  [4.075, 0.0004552568, 5.40417e-05, 0.0366265, 0.000355317, 0.0482837],
  [4.1, 0.0004501016, 4.88865e-05, 0.0369324, 0.000350161, 0.048589],
  [4.125, 0.0004448522, 4.36371e-05, 0.0372385, 0.000344912, 0.0488946],
  [4.15, 0.0004395085, 3.82934e-05, 0.0375449, 0.000339568, 0.0492003],
  [4.175, 0.0004340702, 3.28551e-05, 0.0378514, 0.00033413, 0.0495063],
  [4.2, 0.0004285374, 2.73223e-05, 0.0381581, 0.000328597, 0.0498124],
  [4.225, 0.0004229098, 2.16947e-05, 0.038465, 0.00032297, 0.0501187],
  [4.25, 0.0004171873, 1.59721e-05, 0.0387721, 0.000317247, 0.0504252],
  [4.275, 0.0004113697, 1.01546e-05, 0.0390794, 0.000311429, 0.0507319],
  [4.3, 0.000405457, 4.24187e-06, 0.039387, 0.000305517, 0.0510389],
  [4.325, 0.0003994489, -1.76619e-06, 0.0396947, 0.000299509, 0.051346],
  [4.35, 0.0003933454, -7.86971e-06, 0.0400027, 0.000293405, 0.0516533],
  [4.375, 0.0003871463, -1.40688e-05, 0.0403108, 0.000287206, 0.0519609],
  [4.4, 0.0003808514, -2.03637e-05, 0.0406192, 0.000280911, 0.0522686],
  [4.425, 0.0003744605, -2.67546e-05, 0.0409278, 0.00027452, 0.0525766],
  [4.45, 0.0003679737, -3.32414e-05, 0.0412367, 0.000268033, 0.0528847],
  [4.475, 0.0003613906, -3.98245e-05, 0.0415457, 0.00026145, 0.0531931],
  [4.5, 0.0003547111, -4.6504e-05, 0.041855, 0.000254771, 0.0535017],
  [4.525, 0.0003479351, -5.328e-05, 0.0421645, 0.000247995, 0.0538106],
  [4.55, 0.0003410624, -6.01527e-05, 0.0424742, 0.000241122, 0.0541196],
  [4.575, 0.0003340928, -6.71223e-05, 0.0427842, 0.000234153, 0.0544289],
  [4.6, 0.0003270262, -7.41889e-05, 0.0430944, 0.000227086, 0.0547384],
  [4.625, 0.0003198625, -8.13526e-05, 0.0434048, 0.000219922, 0.0550481],
  [4.65, 0.0003126013, -8.86138e-05, 0.0437155, 0.000212661, 0.0553581],
  [4.675, 0.0003052427, -9.59724e-05, 0.0440264, 0.000205302, 0.0556683],
  [4.7, 0.0002977864, -0.000103429, 0.0443375, 0.000197846, 0.0559787],
  [4.725, 0.0002902322, -0.000110983, 0.0446489, 0.000190292, 0.0562894],
  [4.75, 0.00028258, -0.000118635, 0.0449606, 0.00018264, 0.0566003],
  [4.775, 0.0002748295, -0.000126386, 0.0452725, 0.000174889, 0.0569115],
  [4.8, 0.0002669807, -0.000134234, 0.0455847, 0.00016704, 0.0572229],
  [4.825, 0.0002590333, -0.000142182, 0.0458971, 0.000159093, 0.0575346],
  [4.85, 0.0002509871, -0.000150228, 0.0462098, 0.000151047, 0.0578465],
  [4.875, 0.000242842, -0.000158373, 0.0465227, 0.000142902, 0.0581587],
  [4.9, 0.0002345977, -0.000166617, 0.0468359, 0.000134657, 0.0584711],
  [4.925, 0.0002262541, -0.000174961, 0.0471494, 0.000126314, 0.0587838],
  [4.95, 0.000217811, -0.000183404, 0.0474631, 0.000117871, 0.0590967],
  [4.975, 0.0002092682, -0.000191947, 0.0477771, 0.000109328, 0.05941],
  [5.0, 0.0002006254, -0.00020059, 0.0480914, 0.000100685, 0.0597234],
  [5.025, 0.0001918826, -0.000209333, 0.048406, 9.19423e-05, 0.0600372],
  [5.05, 0.0001830394, -0.000218176, 0.0487209, 8.30992e-05, 0.0603512],
  [5.075, 0.0001740957, -0.000227119, 0.049036, 7.41554e-05, 0.0606655],
  [5.1, 0.0001650512, -0.000236164, 0.0493514, 6.5111e-05, 0.0609801],
  [5.125, 0.0001559058, -0.000245309, 0.0496672, 5.59656e-05, 0.061295],
  [5.15, 0.0001466593, -0.000254556, 0.0499832, 4.6719e-05, 0.0616101],
  [5.175, 0.0001373113, -0.000263904, 0.0502995, 3.73711e-05, 0.0619256],
  [5.2, 0.0001278618, -0.000273353, 0.0506161, 2.79216e-05, 0.0622413],
  [5.225, 0.0001183105, -0.000282905, 0.050933, 1.83702e-05, 0.0625574],
  [5.25, 0.0001086571, -0.000292558, 0.0512503, 8.71684e-06, 0.0628737],
  [5.275, 9.89014e-05, -0.000302314, 0.0515678, -1.03884e-06, 0.0631903],
  [5.3, 8.904322e-05, -0.000312172, 0.0518857, -1.0897e-05, 0.0635073],
  [5.325, 7.90823e-05, -0.000322133, 0.0522038, -2.08579e-05, 0.0638245],
  [5.35, 6.90184e-05, -0.000332197, 0.0525223, -3.09218e-05, 0.0641421],
  [5.375, 5.885128e-05, -0.000342364, 0.0528411, -4.1089e-05, 0.06446],
  [5.4, 4.858069e-05, -0.000352634, 0.0531603, -5.13595e-05, 0.0647781],
  [5.425, 3.82064e-05, -0.000363009, 0.0534798, -6.17338e-05, 0.0650967],
  [5.45, 2.772813e-05, -0.000373487, 0.0537996, -7.22121e-05, 0.0654155],
  [5.475, 1.714565e-05, -0.000384069, 0.0541198, -8.27946e-05, 0.0657347],
  [5.5, 6.45869e-06, -0.000394756, 0.0544403, -9.34815e-05, 0.0660542],
  [5.525, -4.33301e-06, -0.000405548, 0.0547611, -0.000104273, 0.066374],
  [5.55, -1.522972e-05, -0.000416445, 0.0550823, -0.00011517, 0.0666942],
  [5.575, -2.62317e-05, -0.000427447, 0.0554039, -0.000126172, 0.0670148],
  [5.6, -3.733923e-05, -0.000438554, 0.0557258, -0.000137279, 0.0673357],
  [5.625, -4.855259e-05, -0.000449768, 0.0560481, -0.000148493, 0.0676569],
  [5.65, -5.987206e-05, -0.000461087, 0.0563708, -0.000159812, 0.0679785],
  [5.675, -7.129792e-05, -0.000472513, 0.0566938, -0.000171238, 0.0683005],
  [5.7, -8.283046e-05, -0.000484046, 0.0570172, -0.000182771, 0.0686228],
  [5.725, -9.446999e-05, -0.000495685, 0.057341, -0.00019441, 0.0689455],
  [5.75, -0.0001062168, -0.000507432, 0.0576652, -0.000206157, 0.0692685],
  [5.775, -0.0001180712, -0.000519286, 0.0579897, -0.000218011, 0.069592],
  [5.8, -0.0001300334, -0.000531249, 0.0583147, -0.000229974, 0.0699158],
  [5.825, -0.0001421039, -0.000543319, 0.0586401, -0.000242044, 0.0702401],
  [5.85, -0.0001542829, -0.000555498, 0.0589659, -0.000254223, 0.0705647],
  [5.875, -0.0001665707, -0.000567786, 0.0592921, -0.000266511, 0.0708897],
  [5.9, -0.0001789677, -0.000580183, 0.0596187, -0.000278908, 0.0712151],
  [5.925, -0.0001914742, -0.000592689, 0.0599457, -0.000291414, 0.071541],
  [5.95, -0.0002040906, -0.000605306, 0.0602732, -0.000304031, 0.0718672],
  [5.975, -0.0002168171, -0.000618032, 0.060601, -0.000316757, 0.0721939],
  [6.0, -0.0002296542, -0.000630869, 0.0609294, -0.000329594, 0.072521],
  [6.025, -0.0002426021, -0.000643817, 0.0612582, -0.000342542, 0.0728485],
  [6.05, -0.0002556613, -0.000656876, 0.0615874, -0.000355602, 0.0731765],
  [6.075, -0.0002688321, -0.000670047, 0.0619171, -0.000368772, 0.0735049],
  [6.1, -0.0002821149, -0.00068333, 0.0622472, -0.000382055, 0.0738337],
  [6.125, -0.00029551, -0.000696725, 0.0625778, -0.00039545, 0.074163],
  [6.15, -0.000309018, -0.000710233, 0.0629089, -0.000408958, 0.0744928],
  [6.175, -0.000322639, -0.000723854, 0.0632405, -0.000422579, 0.074823],
  [6.2, -0.0003363736, -0.000737589, 0.0635726, -0.000436314, 0.0751537],
  [6.225, -0.0003502221, -0.000751437, 0.0639051, -0.000450162, 0.0754849],
  [6.25, -0.000364185, -0.0007654, 0.0642382, -0.000464125, 0.0758166],
  [6.275, -0.0003782627, -0.000779478, 0.0645717, -0.000478203, 0.0761487],
  [6.3, -0.0003924556, -0.000793671, 0.0649058, -0.000492396, 0.0764814],
  [6.325, -0.0004067642, -0.000807979, 0.0652404, -0.000506704, 0.0768146],
  [6.35, -0.0004211888, -0.000822404, 0.0655756, -0.000521129, 0.0771483],
  [6.375, -0.00043573, -0.000836945, 0.0659112, -0.00053567, 0.0774825],
  [6.4, -0.0004503882, -0.000851603, 0.0662475, -0.000550328, 0.0778172],
  [6.425, -0.0004651639, -0.000866379, 0.0665843, -0.000565104, 0.0781525],
  [6.45, -0.0004800575, -0.000881273, 0.0669216, -0.000579998, 0.0784883],
  [6.475, -0.0004950695, -0.000896285, 0.0672595, -0.00059501, 0.0788246],
  [6.5, -0.0005102005, -0.000911416, 0.067598, -0.000610141, 0.0791616],
  [6.525, -0.000525451, -0.000926666, 0.0679371, -0.000625391, 0.0794991],
  [6.55, -0.0005408214, -0.000942036, 0.0682768, -0.000640762, 0.0798371],
  [6.575, -0.0005563123, -0.000957527, 0.0686171, -0.000656252, 0.0801758],
  [6.6, -0.0005719242, -0.000973139, 0.068958, -0.000671864, 0.0805151],
  [6.625, -0.0005876577, -0.000988873, 0.0692995, -0.000687598, 0.0808549],
  [6.65, -0.0006035133, -0.00100473, 0.0696417, -0.000703454, 0.0811954],
  [6.675, -0.0006194917, -0.00102071, 0.0699845, -0.000719432, 0.0815365],
  [6.7, -0.0006355934, -0.00103681, 0.070328, -0.000735534, 0.0818782],
  [6.725, -0.0006518189, -0.00105303, 0.0706722, -0.000751759, 0.0822206],
  [6.75, -0.000668169, -0.00106938, 0.071017, -0.000768109, 0.0825637],
  [6.775, -0.0006846442, -0.00108586, 0.0713625, -0.000784584, 0.0829074],
  [6.8, -0.0007012452, -0.00110246, 0.0717088, -0.000801185, 0.0832518],
  [6.825, -0.0007179726, -0.00111919, 0.0720557, -0.000817913, 0.0835969],
  [6.85, -0.0007348272, -0.00113604, 0.0724034, -0.000834767, 0.0839427],
  [6.875, -0.0007518095, -0.00115302, 0.0727518, -0.00085175, 0.0842892],
  [6.9, -0.0007689203, -0.00117014, 0.073101, -0.00086886, 0.0846364],
  [6.925, -0.0007861602, -0.00118738, 0.0734509, -0.0008861, 0.0849844],
  [6.95, -0.0008035302, -0.00120475, 0.0738016, -0.00090347, 0.0853331],
  [6.975, -0.0008210308, -0.00122225, 0.0741532, -0.000920971, 0.0856826],
  [7.0, -0.0008386629, -0.00123988, 0.0745055, -0.000938603, 0.0860329],
];

// Part 9.1: every stretch of n days in a row, stocks against the savings account.
const stretchAt9 = new Map(STRETCH9.map((r) => [r[0], r]));
export const stretch9 = (n) => stretchAt9.get(n);
// if the days came from a bag, independently: the chance that the log of stocks over savings
// after n days is below 0, by the bell curve
export const bagBehind9 = (n) => normalBelow((-DAY9.gap * Math.sqrt(n)) / DAY9.gapSd);
export { DAY9 };
const STOPS91 = [1, 2, 5, 10, 21, 42, 63, 126, 252, 504, 756, 1008, 1260, 1764, 2520, 3024, 3528, 3780, 5040, 6300, 7560];
const NAMED_DAYS9 = { 1: "a day", 5: "a week", 21: "a month", 63: "a quarter", 126: "half a year", 252: "a year", 504: "2 years", 756: "3 years", 1008: "4 years", 1260: "5 years", 1764: "7 years", 2520: "10 years", 3024: "12 years", 3528: "14 years", 3780: "15 years", 5040: "20 years", 6048: "24 years", 6300: "25 years", 7560: "30 years" };
SPECS["9.1"] = {
  title: "As n grows: stretches of n days on the stock market",
  note:
    "A dollar in stocks from February 1993 to November 2026, 8,516 trading days. A stretch is n days in a row, and the lab looks at every stretch of n days. Top: what a dollar in stocks became in the stretch in the middle and in the worst stretch, on a log scale. The dashed line grows at the growth rate of all 34 years, 0.101 a year. Bottom: the share of the stretches in which stocks did worse than the savings account, and what the bell curve says if every day were drawn from a bag, independently of the others. The days run on a log scale.",
  n: { label: "Trading days in a stretch, n", axis: "trading days in a stretch, n", max: 7560, value: 252, stops: STOPS91, fmt: yearsFmt9(NAMED_DAYS9) },
  params: [],
  panels: [
    {
      kind: "log",
      label: "a dollar in stocks became",
      hline: 0,
      series: [
        { label: "the middle stretch", colour: "c1", f: (n) => stretch9(n)[1] },
        { label: "the worst stretch", colour: "c3", f: (n) => stretch9(n)[2] },
        { label: "0.101 a year", colour: "c2", dash: true, f: (n) => n * DAY9.growth },
      ],
    },
    {
      kind: "prob",
      label: "share",
      series: [
        { label: "stretches behind savings", colour: "c1", f: (n) => stretch9(n)[3] },
        { label: "the bell curve, for a bag", colour: "c3", dash: true, f: (n) => bagBehind9(n) },
      ],
    },
  ],
  tiles: [
    { label: "In the middle stretch, $1 in stocks became", value: (n) => fmtMoney(stretch9(n)[1]), log: (n) => stretch9(n)[1], hint: () => "half of the stretches did better" },
    { label: "In the worst stretch, $1 in stocks became", value: (n) => fmtMoney(stretch9(n)[2]), log: (n) => stretch9(n)[2], hint: () => `from ${DAY9.none.toLocaleString("en-US")} days on, even the worst stretch beat the savings account` },
    { label: "Stretches in which stocks did worse than savings", value: (n) => pct(stretch9(n)[3]), hint: () => `none from ${DAY9.none.toLocaleString("en-US")} days, about 14 years, on` },
    { label: "If every day came from a bag", value: (n) => fmtShare8(bagBehind9(n)), limit: () => "goes to 0, like the tail of the bell curve" },
  ],
};

// Part 9.2: the coin that looks like the stock market. Counted against the savings account, a
// head multiplies your money by 1 + f s and a tail by 1 - f s: Part 1's coin with the stake f s.
// So your money over the savings account's is z_n(N_n; f s) = (1 + f s)^N_n (1 - f s)^(n - N_n).
export const COIN9 = { p: 0.5158077938, s: 0.0116930997 };
const coinShare9 = (f) => {
  const a = f * COIN9.s;
  return Math.log(1 / (1 - a)) / Math.log((1 + a) / (1 - a));
};
export const coinGrowth9 = (f) => COIN9.p * Math.log1p(f * COIN9.s) + (1 - COIN9.p) * Math.log1p(-f * COIN9.s);
export const coinMean9 = (f) => Math.log1p((2 * COIN9.p - 1) * f * COIN9.s);
// more than the share c(f s) of heads, so more than c n heads
export const coinAhead9 = (n, f) => headsAtLeast(n, Math.floor(coinShare9(f) * n) + 1, COIN9.p);
export { coinShare9 };
const STOPS92 = [1, 5, 21, 63, 252, 504, 1260, 2520, 5040, 8568, 12600, 25200, 50400, 100800];
const NAMED92 = { 1: "a day", 5: "a week", 21: "a month", 63: "a quarter", 252: "a year", 504: "2 years", 1260: "5 years", 2520: "10 years", 5040: "20 years", 8568: "34 years", 12600: "50 years", 25200: "100 years", 50400: "200 years", 100800: "400 years" };
const F9_SLIDER = { key: "f", label: "Your stake, f", min: 0.05, max: 8, step: 0.05, value: 2.7, fmt: (v) => Math.round(v * 100) + "%" };
SPECS["9.2"] = {
  title: "As n grows: the coin that looks like the stock market",
  note:
    "Every day is a toss of a coin that lands heads 51.6% of the time. Counted against the savings account, a head moves your stocks up by 1.17% and a tail down by as much, so your money is multiplied by 1 + 1.17% × f or by 1 − 1.17% × f. Top: your money divided by what the savings account would have made of it, on a log scale: the mean, and the gambler in the middle, with whom heads come their share of the time. Bottom: the chance that you are ahead of the savings account. The days run on a log scale.",
  n: { label: "Trading days, n", axis: "trading days, n", max: 100800, value: 2520, stops: STOPS92, fmt: yearsFmt9(NAMED92) },
  params: [F9_SLIDER],
  panels: [
    {
      kind: "log",
      label: "your money ÷ savings",
      hline: 0,
      series: [
        { label: "the mean", colour: "c3", f: (n, P) => n * coinMean9(P.f) },
        { label: "the gambler in the middle", colour: "c1", f: (n, P) => n * coinGrowth9(P.f) },
      ],
    },
    { kind: "prob", label: "chance", series: [{ label: "ahead of the savings account", colour: "c1", f: (n, P) => coinAhead9(n, P.f).p }] },
  ],
  tiles: [
    { label: "Share of heads that keeps you level with savings", value: (n, P) => pct2(coinShare9(P.f)), hint: () => `the coin gives ${pct2(COIN9.p)}` },
    { label: "The mean, against the savings account", value: (n, P) => fmtMoney(n * coinMean9(P.f)), limit: () => "grows without limit, like (1 + f × edge)ⁿ" },
    { label: "The gambler in the middle", value: (n, P) => fmtMoney(n * coinGrowth9(P.f)), limit: (P) => toward(coinGrowth9(P.f), "grows without limit", "shrinks toward 0", "stays 1") },
    {
      label: "Chance of being ahead of the savings account",
      value: (n, P) => fmtChance(coinAhead9(n, P.f)),
      limit: (P) => (coinShare9(P.f) < COIN9.p ? "goes to 1: you need fewer heads than the coin gives" : "goes to 0: you need more heads than the coin gives"),
    },
  ],
};

// Part 9.3: the best stake that n years of the past show, by the hill as a formula of 9.2:
// growth rate = interest + stake × edge − stake² × variance / 2, with the numbers of a year.
export const BOX9 = { edge: 0.0931604229, sd: 0.1856222029, interest: 0.0251849386 }; // sd: the root-mean-square move of a year
const VAR9 = BOX9.sd * BOX9.sd;
export const best9 = BOX9.edge / VAR9;
export const top9 = BOX9.interest + (BOX9.edge * BOX9.edge) / (2 * VAR9);
export const holder9 = BOX9.interest + BOX9.edge - VAR9 / 2;
// n years show an edge that is off by sd / sqrt(n), so a best stake off by 1 / (sd sqrt(n))
export const pastSd9 = (n) => 1 / (BOX9.sd * Math.sqrt(n));
// it says 0% or less, or more than twice the best stake, with the same chance each
export const pastWrong9 = (n) => 2 * normalBelow((-BOX9.edge * Math.sqrt(n)) / BOX9.sd);
// the mean of the growth rate over all the pasts that you might have seen
export const pastGrowth9 = (n) => top9 - 1 / (2 * n);
const STOPS93 = [1, 2, 3, 4, 5, 7, 10, 15, 20, 25, 34, 50, 75, 100, 150, 200, 300, 400, 600, 1000];
const NAMED93 = { 7: "the seven years before 2000", 34: "our 34 years" };
SPECS["9.3"] = {
  title: "As n grows: the best stake that n years of the past show",
  note:
    "You ask for the best stake with n years of the past. The years are drawn from a market with an edge of 9.3% a year and a usual move of 18.6% a year, so the best stake is 270% by the hill as a formula. Top: the stake that the past shows, with the band that holds it in 95 pasts out of 100, in %. Bottom: the growth rate per year that you can expect with it, the mean over all the pasts that you might have seen, against the holder's 100% and the savings account. The years run on a log scale.",
  n: { label: "Years of the past, n", axis: "years of the past, n", max: 1000, value: 7, stops: STOPS93, fmt: yearsFmt9(NAMED93) },
  params: [],
  panels: [
    {
      kind: "lin",
      label: "stake, %",
      hline: 0,
      range: () => [-400, 1000],
      band: { colour: "c1", f: (n) => [100 * (best9 - 1.96 * pastSd9(n)), 100 * (best9 + 1.96 * pastSd9(n))] },
      series: [{ label: "the best stake, 270%", colour: "c1", f: () => 100 * best9 }],
    },
    {
      kind: "lin",
      label: "growth per year",
      range: () => [-0.1, 0.18],
      series: [
        { label: "with the past's stake", colour: "c1", f: (n) => pastGrowth9(n) },
        { label: "the holder", colour: "c2", dash: true, f: () => holder9 },
        { label: "the savings account", colour: "c3", dash: true, f: () => BOX9.interest },
      ],
    },
  ],
  tiles: [
    { label: "The past's best stake is 270%", value: (n) => `give or take ${Math.round(100 * pastSd9(n))}%`, limit: () => "shrinks like 539% ÷ √n" },
    { label: "Chance that it grows no faster than savings", value: (n) => fmtShare8(pastWrong9(n)), hint: () => "it says 0% or less, or more than 540%" },
    { label: "Growth rate you can expect with it", value: (n) => signed3(pastGrowth9(n)), limit: () => `climbs to ${top9.toFixed(3)}, the top of the hill, short by 1/(2n)` },
    { label: "Against the holder's 0.101", value: (n) => signed3(pastGrowth9(n) - holder9), hint: () => "ahead on average from 10 years of the past on" },
  ],
};

// Part 9.4: the bag moved to another edge, and three gamblers who believe in 9.3%.
const beliefRow9 = (i) => BELIEF9[i];
export const EDGES9 = BELIEF9.map((r) => r[0]);
const WHO9 = [
  { name: "the believer", stake: "265%" },
  { name: "the doubter", stake: "132.5%" },
  { name: "the holder", stake: "100%" },
];
// the chance that gambler j is ahead of the savings account after n years, by the bell curve
export const beliefAhead9 = (n, i, j) => {
  const r = beliefRow9(i);
  return bell9((r[1 + 2 * j] * Math.sqrt(YEAR9 * n)) / r[2 + 2 * j]);
};
export const beliefGrowth9 = (i, j) => YEAR9 * beliefRow9(i)[1 + 2 * j];
const E9_SLIDER = { key: "e", label: "The true edge per year", min: 0, max: BELIEF9.length - 1, step: 1, value: 3, fmt: (i) => (Math.abs(EDGES9[i] - 0.0931604) < 1e-6 ? "9.3%, as it was" : pct(EDGES9[i])) };
const STOPS94 = [1, 2, 3, 5, 7, 10, 15, 20, 25, 34, 50, 75, 100, 150, 200, 300, 500, 1000];
SPECS["9.4"] = {
  title: "As n grows: three gamblers who believe in an edge of 9.3%",
  note:
    "The believer stakes 265%, the doubter half of that, 132.5%, and the holder 100%. You choose the true edge: every day of the bag is moved by the same amount, so that its edge per year is the one that you choose. Top: each gambler's money divided by what the savings account would have made of it, for the gambler in the middle, on a log scale. Bottom: the chance that each one is ahead of the savings account, by the bell curve. The years run on a log scale.",
  n: { label: "Years, n", axis: "years, n", max: 1000, value: 34, stops: STOPS94 },
  params: [E9_SLIDER],
  panels: [
    {
      kind: "log",
      label: "money ÷ savings, in the middle",
      hline: 0,
      series: WHO9.map((w, j) => ({ label: `${w.name}, ${w.stake}`, colour: ["c1", "c3", "c2"][j], dash: j === 2, f: (n, P) => n * beliefGrowth9(P.e, j) })),
    },
    {
      kind: "prob",
      label: "chance",
      series: WHO9.map((w, j) => ({ label: w.name, colour: ["c1", "c3", "c2"][j], dash: j === 2, f: (n, P) => beliefAhead9(n, P.e, j).p })),
    },
  ],
  tiles: [
    ...WHO9.map((w, j) => ({
      label: `Chance that ${w.name}, at ${w.stake}, is ahead of savings`,
      value: (n, P) => fmtChance(beliefAhead9(n, P.e, j)),
      limit: (P) => toward(beliefGrowth9(P.e, j), "goes to 1", "goes to 0", "stays ½"),
    })),
    { label: "For this edge, savings win from a stake of", value: (n, P) => Math.round((200 * EDGES9[P.e]) / VAR9) + "%", hint: () => "twice the edge ÷ the variance, by the hill as a formula" },
  ],
};

// Part 9.5: the forecast of the risk from the last n days, scored by its log-loss; and the
// guess of the edge from the same n days.
const lookAt9 = new Map(LOOK9.map((r) => [r[0], r[1]]));
export const look9 = (n) => lookAt9.get(n);
export const LOOK_ALL9 = look9(8515);
export const edgeOff9 = (n) => BOX9.sd * Math.sqrt(YEAR9 / n);
const STOPS95 = [5, 10, 15, 21, 30, 42, 63, 126, 252, 504, 1260, 2520, 5040, 8515];
const NAMED95 = { 5: "a week", 21: "a month", 63: "a quarter", 252: "a year", 1260: "5 years", 2520: "10 years", 5040: "20 years", 8515: "all the days so far" };
const fmtPen9 = (v) => (v < 0 ? "−" : "") + Math.abs(v).toFixed(3);
SPECS["9.5"] = {
  title: "As n grows: a forecast of the risk from the last n days",
  note:
    "Before every day the forecaster says: tomorrow's move is spread like a bell curve around 0, with the usual move of the last n days as its standard deviation (or of all the days so far, if there are fewer). The penalty of a day is minus the log of the curve's height at the move that came, and small is good. The line is the average penalty over the 8,495 days that have 21 days before them. The dashed line is the forecaster who uses all the days so far, and the grey line the month of this page, 21 days. The days of the look-back run on a log scale.",
  n: { label: "Days that the forecast looks back, n", axis: "days that the forecast looks back, n", max: 8515, value: 21, stops: STOPS95, fmt: yearsFmt9(NAMED95) },
  params: [],
  panels: [
    {
      kind: "lin",
      label: "average penalty",
      hline: look9(21),
      range: () => [-3.25, -2.75],
      series: [
        { label: "the last n days", colour: "c1", f: (n) => look9(n) },
        { label: "all the days so far", colour: "c3", dash: true, f: () => LOOK_ALL9 },
      ],
    },
  ],
  tiles: [
    { label: "Average penalty, with the last n days", value: (n) => fmtPen9(look9(n)), hint: () => "small is good" },
    { label: "Against the month, 21 days", value: (n) => signed3(look9(n) - look9(21)), hint: () => "above 0 is worse than the month" },
    { label: "Against all the days so far", value: (n) => signed3(look9(n) - LOOK_ALL9), limit: () => `the look-back becomes all the days, ${fmtPen9(LOOK_ALL9)}` },
    { label: "The same n days guess the edge per year, give or take", value: (n) => (100 * edgeOff9(n)).toFixed(1) + " points", limit: () => "shrinks like 1/√n: to a tenth of the edge in 400 years" },
  ],
};

// Part 9.6: the follower with the steady gambler's ride against the steady gambler, over every
// stretch of n days, and over pasts made of quarters drawn from the 34 years.
const followAt9 = new Map(FOLLOW9.map((r) => [r[0], r]));
export const follow9 = (n) => followAt9.get(n);
export { FOLLOWER9 };
// the raw tables of 9.4 and 9.7, for the checks
export { BELIEF9, HILL9 };
const STOPS96 = [21, 63, 126, 252, 504, 756, 1260, 2520, 3780, 5040, 6048, 6300, 7560];
SPECS["9.6"] = {
  title: "As n grows: the follower against the steady gambler",
  note:
    "The follower stakes 179% on average, less when it is wild and more when it is quiet, so that their money moves as far in a day as the steady gambler's, who stakes 132.5% on every day. Top: the follower's money divided by the steady gambler's, in the worst stretch of n days and in the one in the middle, on a log scale. The dashed line grows by the difference of their growth rates, 0.014 a year. Bottom: the share of the stretches in which the follower grew faster, and the same share in 200,000 pasts made of quarters, 63 days in a row, drawn from the 34 years. The days run on a log scale.",
  n: { label: "Trading days in a stretch, n", axis: "trading days in a stretch, n", max: 7560, value: 252, stops: STOPS96, fmt: yearsFmt9(NAMED_DAYS9) },
  params: [],
  panels: [
    {
      kind: "log",
      label: "follower ÷ steady",
      hline: 0,
      series: [
        { label: "the middle stretch", colour: "c1", f: (n) => follow9(n)[4] },
        { label: "the worst stretch", colour: "c3", f: (n) => follow9(n)[3] },
        { label: "0.014 a year", colour: "c2", dash: true, f: (n) => (n * (FOLLOWER9.growth - FOLLOWER9.steady)) / YEAR9 },
      ],
    },
    {
      kind: "prob",
      label: "share",
      series: [
        { label: "real stretches", colour: "c1", f: (n) => follow9(n)[1] },
        { label: "drawn pasts", colour: "c3", dash: true, f: (n) => follow9(n)[2] },
      ],
    },
  ],
  tiles: [
    { label: "Real stretches in which the follower grew faster", value: (n) => pct(follow9(n)[1]), hint: () => `every one from ${(FOLLOWER9.behind + 1).toLocaleString("en-US")} days, about 24 years, on` },
    { label: "Drawn pasts in which the follower grew faster", value: (n) => `${Math.round(100 * follow9(n)[2])}%`, limit: () => "goes to 1, but slowly" },
    { label: "In the worst stretch, the follower's money ÷ the steady gambler's", value: (n) => fmtMoney(follow9(n)[3]), hint: () => `above 1 from ${(FOLLOWER9.behind + 1).toLocaleString("en-US")} days on` },
    { label: "In the middle stretch", value: (n) => fmtMoney(follow9(n)[4]), hint: () => `0.132 against 0.118 a year, over all 34 years` },
  ],
};

// Part 9.7: any stake on the bag of days, against the holder (100%) and the savings account.
const hillRow9 = (f) => HILL9[Math.round(f / 0.025)];
export const hillGrowth9 = (f) => YEAR9 * hillRow9(f)[1];
// the chance that stake f is ahead of the holder after n years, by the bell curve
export const aheadHolder9 = (n, f) => {
  const r = hillRow9(f);
  return bell9((r[2] * Math.sqrt(YEAR9 * n)) / r[3]);
};
export const aheadSaver9 = (n, f) => {
  const r = hillRow9(f);
  return bell9((r[4] * Math.sqrt(YEAR9 * n)) / r[5]);
};
// the years until stake f is ahead of the holder with a chance of 95%
export const sureYears9 = (f) => {
  const r = hillRow9(f);
  return r[2] > 0 ? ((1.6449 * r[3]) / r[2]) ** 2 / YEAR9 : Infinity;
};
const STOPS97 = [1, 2, 5, 10, 20, 34, 50, 80, 100, 106, 150, 200, 250, 300, 400, 600, 1000];
const NAMED97 = { 34: "our 34 years", 80: "a life" };
const S9_SLIDER = { key: "f", label: "Your stake, f", min: 0, max: 7, step: 0.025, value: 2.65, fmt: (v) => Number((v * 100).toFixed(1)) + "%" };
SPECS["9.7"] = {
  title: "As n grows: any stake against the holder, with days from the bag",
  note:
    "Every day is drawn from the bag of 8,516 days, so you know your edge. Top: what a dollar becomes for the gambler in the middle, for you, the holder with 100% and the savings account, on a log scale. The dotted line, once the curves reach it, is what the whole world produced in 2025. Bottom: the chance that you are ahead of the holder, and of the savings account, by the bell curve. The years run on a log scale.",
  n: { label: "Years, n", axis: "years, n", max: 1000, value: 34, stops: STOPS97, fmt: yearsFmt9(NAMED97) },
  params: [S9_SLIDER],
  panels: [
    {
      kind: "log",
      label: "a dollar becomes",
      hline: 0,
      world: true,
      series: [
        { label: "you", colour: "c1", f: (n, P) => n * hillGrowth9(P.f) },
        { label: "the holder", colour: "c2", dash: true, f: (n) => n * hillGrowth9(1) },
        { label: "the savings account", colour: "c3", dash: true, f: (n) => n * hillGrowth9(0) },
      ],
    },
    {
      kind: "prob",
      label: "chance",
      series: [
        { label: "ahead of the holder", colour: "c1", f: (n, P) => (Math.abs(P.f - 1) < 1e-9 ? NaN : aheadHolder9(n, P.f).p) },
        { label: "ahead of the savings account", colour: "c3", f: (n, P) => (P.f < 1e-9 ? NaN : aheadSaver9(n, P.f).p) },
      ],
    },
  ],
  tiles: [
    { label: "The gambler in the middle: $1 became", value: (n, P) => fmtMoney(n * hillGrowth9(P.f)), log: (n, P) => n * hillGrowth9(P.f), hint: (P) => `a growth rate of ${hillGrowth9(P.f).toFixed(3)} a year` },
    {
      label: "Chance of being ahead of the holder",
      value: (n, P) => (Math.abs(P.f - 1) < 1e-9 ? "–" : fmtChance(aheadHolder9(n, P.f))),
      limit: (P) => (Math.abs(P.f - 1) < 1e-9 ? "you are the holder" : toward(hillRow9(P.f)[2], "goes to 1", "goes to 0", "stays ½")),
    },
    {
      label: "Chance of being ahead of the savings account",
      value: (n, P) => (P.f < 1e-9 ? "–" : fmtChance(aheadSaver9(n, P.f))),
      limit: (P) => (P.f < 1e-9 ? "you are the saver" : toward(hillRow9(P.f)[4], "goes to 1", "goes to 0", "stays ½")),
    },
    {
      label: "Years until you are 95% sure to be ahead of the holder",
      value: (n, P) => (Math.abs(P.f - 1) < 1e-9 ? "–" : Number.isFinite(sureYears9(P.f)) ? Math.round(sureYears9(P.f)).toLocaleString("en-US") : "never"),
      hint: () => "never below 100%, and never from about 430% on, where you grow more slowly than the holder",
    },
  ],
};

// --- Part 10: options on the S&P 500, where a year is a slip from a bag ---------------------
// The real pages read the 18 Januaries of cache/leaps-bets.csv: the option bought on the first
// trading day of January with the strike nearest the price of the fund, kept to its last day.

// the year, and what $1 became in the option, in stocks and in the savings account
export const JAN10 = [
  [2008, 0, 0.656851, 1.01384],
  [2009, 1.434209, 1.247349, 1.001484],
  [2010, 1.195841, 1.143071, 1.00137],
  [2011, 0, 1.024595, 1.000514],
  [2012, 1.34821, 1.170971, 1.000864],
  [2013, 4.294134, 1.277651, 1.000568],
  [2014, 2.209808, 1.145001, 1.000317],
  [2015, 0, 0.998722, 1.000521],
  [2016, 1.62446, 1.144546, 1.003215],
  [2017, 3.078406, 1.216459, 1.009478],
  [2018, 0, 0.948512, 1.019743],
  [2019, 3.514232, 1.323134, 1.020975],
  [2020, 2.434287, 1.156392, 1.003619],
  [2021, 3.495893, 1.31261, 1.000447],
  [2022, 0, 0.810112, 1.020912],
  [2023, 2.169296, 1.260002, 1.052624],
  [2024, 2.827663, 1.252807, 1.051887],
  [2025, 1.867806, 1.182253, 1.04203],
];
const avg10 = (g) => JAN10.reduce((s, r) => s + g(r), 0) / JAN10.length;
// E[O_k], the chance p that the option pays anything, E[V_k] and mu = E[log V_k]
export const BAG10 = { option: avg10((r) => r[1]), pays: avg10((r) => (r[1] > 0 ? 1 : 0)), stocks: avg10((r) => r[2]), mu: avg10((r) => Math.log(r[2])) };
// Part 10.1: all in the option every year, a dollar keeps anything only if every option paid,
// so P(Z_n > 0) = P(N_n = n) = p^n. The gambler in the middle: the middle of all 18^n products
// for n = 1 and 2; from n = 3 on fewer than half hold anything, since p^3 < 1/2.
export function optionMiddle10(n) {
  if (Math.pow(BAG10.pays, n) < 0.5) return -Infinity;
  let all = [1];
  for (let k = 0; k < n; k++) all = all.flatMap((v) => JAN10.map((r) => v * r[1]));
  all.sort((a, b) => a - b);
  const m = all.length / 2;
  const mid = all.length % 2 ? all[Math.floor(m)] : (all[m - 1] + all[m]) / 2;
  return mid > 0 ? Math.log(mid) : -Infinity;
}
export const holdsAnything10 = (n) => chanceFromLog(n * Math.log(BAG10.pays));
const STOPS101 = [1, 2, 3, 4, 5, 7, 10, 15, 18, 25, 30, 40, 50, 58, 75, 100];
const NAMED101 = { 1: "a year", 18: "as many as the real Januaries", 58: "the mean passes the world's GDP" };
SPECS["10.1"] = {
  title: "As n grows: all in the option, or all in stocks, year after year",
  note:
    "Every year is a slip drawn from the bag of the 18 Januaries from 2008 to 2025, independently of the other years, and you put all your money into the option, or all of it into stocks. Top: the mean of what a dollar becomes in the option and in stocks, and the gambler in the middle in stocks, on a log scale. The dotted line, once the curves reach it, is what the whole world produced in 2025. Bottom: the chance that you still hold anything. The years run on a log scale.",
  n: { label: "Years, n", axis: "years, n", max: 100, value: 1, stops: STOPS101, fmt: yearsFmt9(NAMED101) },
  params: [],
  panels: [
    {
      kind: "log",
      label: "a dollar becomes",
      hline: 0,
      world: true,
      series: [
        { label: "option: the mean", colour: "c3", f: (n) => n * Math.log(BAG10.option) },
        { label: "stocks: the mean", colour: "c2", dash: true, f: (n) => n * Math.log(BAG10.stocks) },
        { label: "stocks: the gambler in the middle", colour: "c1", f: (n) => n * BAG10.mu },
      ],
    },
    {
      kind: "prob",
      label: "chance",
      series: [
        { label: "all in the option: holds anything", colour: "c3", f: (n) => holdsAnything10(n).p },
        { label: "all in stocks: holds anything", colour: "c1", dash: true, f: () => 1 },
      ],
    },
  ],
  tiles: [
    { label: "All in the option: the mean of what $1 becomes", value: (n) => fmtMoney(n * Math.log(BAG10.option)), log: (n) => n * Math.log(BAG10.option), limit: () => "grows without limit, like 1.75ⁿ" },
    { label: "All in the option: the chance of holding anything", value: (n) => fmtChance(holdsAnything10(n)), limit: () => "goes to 0, like (13/18)ⁿ" },
    { label: "All in the option: the gambler in the middle", value: (n) => fmtMoney(optionMiddle10(n)), hint: () => "$0 from 3 years on, when fewer than half hold anything" },
    { label: "All in stocks: the gambler in the middle", value: (n) => fmtMoney(n * BAG10.mu), log: (n) => n * BAG10.mu, limit: () => "grows without limit, like 1.11ⁿ" },
  ],
};

// Part 10.2: a long shot, bet again and again. You decide the stake f; the bet gives p and o.
// A win multiplies your money by 1 + (o - 1) f and a loss by 1 - f, so Z_n = z_n(N_n; f, o), with the
// functions of Part 2.1: logMean, logMiddle, chanceAhead. No win yet: P(N_n = 0) = q^n.
export const PRIZES10 = [2, 3, 5, 11, 20, 50, 100, 1000, 10000, 1000000];
const prize10 = (P) => PRIZES10[P.oi];
export const noWinYet10 = (n, p) => chanceFromLog(n * Math.log1p(-p));
const fmtKelly10 = (v) => (v <= 0 ? "0%, no edge" : String(Number((v * 100).toPrecision(6))) + "%");
SPECS["10.2"] = {
  title: "As n grows: a long shot, bet again and again",
  note:
    "Every bet wins with the chance p, and then a dollar that you staked becomes o dollars; if it loses, the dollar is gone. You stake the share f of your money every time. Top: the mean of what a dollar becomes, the gambler in the middle, and the gambler in the middle at Kelly's stake, on a log scale. The dotted line, once the curves reach it, is what the whole world produced in 2025. Bottom: the chance of being ahead of your starting dollar, and the chance that no bet has won yet. The bets run on a log scale.",
  n: { label: "Bets, n", axis: "bets, n", max: 10000, value: 10 },
  params: [
    { key: "p", label: "Chance of a win, p", min: 0.01, max: 0.5, step: 0.01, value: 0.1, fmt: two },
    { key: "oi", label: "A winning $1 becomes o dollars", min: 0, max: PRIZES10.length - 1, step: 1, value: 6, fmt: (i) => "$" + PRIZES10[i].toLocaleString("en-US") },
    { key: "f", label: "Your stake, f", min: 0.01, max: 0.99, step: 0.01, value: 0.09, fmt: pct },
  ],
  panels: [
    {
      kind: "log",
      label: "a dollar becomes",
      hline: 0,
      world: true,
      series: [
        { label: "the mean", colour: "c3", f: (n, P) => logMean(n, P.f, P.p, prize10(P)) },
        { label: "the gambler in the middle", colour: "c1", f: (n, P) => logMiddle(n, P.f, P.p, prize10(P)) },
        { label: "the middle, at Kelly's stake", colour: "c2", dash: true, f: (n, P) => n * growthAtOdds(P.p, prize10(P)) },
      ],
    },
    {
      kind: "prob",
      label: "chance",
      series: [
        { label: "ahead of your dollar", colour: "c1", f: (n, P) => chanceAhead(n, P.f, P.p, prize10(P)).p },
        { label: "no win yet", colour: "c3", dash: true, f: (n, P) => noWinYet10(n, P.p).p },
      ],
    },
  ],
  tiles: [
    {
      label: "The mean of what $1 becomes",
      value: (n, P) => fmtMoney(logMean(n, P.f, P.p, prize10(P))),
      log: (n, P) => logMean(n, P.f, P.p, prize10(P)),
      limit: (P) => toward(P.p * prize10(P) - 1, "grows without limit, like [1 + (po − 1)f]ⁿ", "shrinks toward 0, like [1 + (po − 1)f]ⁿ", "stays 1"),
    },
    {
      label: "The gambler in the middle",
      value: (n, P) => fmtMoney(logMiddle(n, P.f, P.p, prize10(P))),
      log: (n, P) => logMiddle(n, P.f, P.p, prize10(P)),
      limit: (P) => `${toward(growthAt(P.f, P.p, prize10(P)), "grows without limit", "shrinks toward 0", "stays 1")}. Kelly's stake: ${fmtKelly10(kellyAtOdds(P.p, prize10(P)))}`,
    },
    { label: "Chance of being ahead of your dollar", value: (n, P) => fmtChance(chanceAhead(n, P.f, P.p, prize10(P))), limit: (P) => aheadLimit({ ...P, o: prize10(P) }) },
    { label: "Chance that no bet has won yet", value: (n, P) => fmtChance(noWinYet10(n, P.p)), limit: () => "goes to 0, like qⁿ" },
  ],
};

// Part 10.3: the small world played year after year. The fund ends a year at $120 or $80, and
// the option with the strike $100 costs $10, so a dollar in options becomes $2 or $0. A stake f
// in options multiplies your money by 1 + f or 1 - f: Part 1's coin, and the same as 5f in
// stocks, whose year multiplies it by 1 + 0.2 (5f) or 1 - 0.2 (5f). So Z_n = z_n(N_n; f) at even money.
const brink10 = (p) => criticalAtOdds(p, 2);
SPECS["10.3"] = {
  title: "As n grows: the small world, year after year",
  note:
    "Every year the fund starts at $100 and ends at $120, with the chance p, or at $80. The option with the strike $100 costs $10, so a dollar in options becomes $2 or nothing. You put the share f of your money into options every year. Top: the mean of what a dollar becomes, the gambler in the middle, and the gambler in the middle at Kelly's stake, on a log scale. Bottom: the chance of being ahead of your starting dollar. The years run on a log scale.",
  n: { label: "Years, n", axis: "years, n", max: 10000, value: 10 },
  params: [
    { key: "p", label: "Chance that the fund rises, p", min: 0.4, max: 0.75, step: 0.01, value: 0.6, fmt: two },
    { key: "f", label: "Your stake in options, f", min: 0.01, max: 0.99, step: 0.01, value: 0.2, fmt: pct },
  ],
  panels: [
    {
      kind: "log",
      label: "a dollar becomes",
      hline: 0,
      world: true,
      series: [
        { label: "the mean", colour: "c3", f: (n, P) => logMean(n, P.f, P.p) },
        { label: "the gambler in the middle", colour: "c1", f: (n, P) => logMiddle(n, P.f, P.p) },
        { label: "the middle, at Kelly's stake", colour: "c2", dash: true, f: (n, P) => n * growthAtOdds(P.p, 2) },
      ],
    },
    { kind: "prob", label: "chance", series: [{ label: "ahead of your dollar", colour: "c1", f: (n, P) => chanceAhead(n, P.f, P.p).p }] },
  ],
  tiles: [
    {
      label: "The same bet in stocks",
      value: (n, P) => pct(5 * P.f),
      hint: (P) => (brink10(P.p) > 0 ? `the brink: about ${Math.round(100 * brink10(P.p))}% in options, ${5 * Math.round(100 * brink10(P.p))}% in stocks` : P.p < 0.5 - 1e-9 ? "stocks lose on average: every stake shrinks the gambler in the middle" : "no edge: every stake shrinks the gambler in the middle"),
    },
    { label: "The mean of what $1 becomes", value: (n, P) => fmtMoney(logMean(n, P.f, P.p)), log: (n, P) => logMean(n, P.f, P.p), limit: (P) => toward(2 * P.p - 1, "grows without limit", "shrinks toward 0", "stays 1") },
    { label: "The gambler in the middle", value: (n, P) => fmtMoney(logMiddle(n, P.f, P.p)), log: (n, P) => logMiddle(n, P.f, P.p), limit: (P) => toward(growthAt(P.f, P.p, 2), "grows without limit", "shrinks toward 0", "stays 1") },
    { label: "Chance of being ahead of your dollar", value: (n, P) => fmtChance(chanceAhead(n, P.f, P.p)), limit: (P) => aheadLimit({ ...P, o: 2 }) },
  ],
};

// Part 10.4: the seller of the option, year after year. A quiet year moves the fund by $10 and a
// wild year by $40. Selling for the price c and building the option, the seller is left with
// c - |x - 100| / 2: c - 5 in a quiet year and c - 20 in a wild one. With N_n wild years out of
// n, they hold (c - 5) n - 15 N_n dollars, and they are ahead when N_n < n (c - 5) / 15.
const QUIET10 = 10;
const WILD10 = 40;
export const sellerYear10 = (P) => P.c - QUIET10 / 2 - ((WILD10 - QUIET10) / 2) * P.w;
// P(N_n < n (c - 5) / 15), with N_n ~ Binomial(n, w)
export function sellerAhead10(n, P) {
  const lim = (n * (P.c - QUIET10 / 2)) / ((WILD10 - QUIET10) / 2);
  if (lim <= 0) return { p: 0, q: 1, logp: -Infinity, logq: 0 };
  const k = Math.ceil(lim - 1e-9); // ahead when N_n <= k - 1
  if (k > n) return { p: 1, q: 0, logp: 0, logq: -Infinity };
  const t = headsAtLeast(n, k, P.w);
  return { p: t.q, q: t.p, logp: t.logq, logq: t.logp };
}
// the middle 95% of the seller's dollars per year, from the 2.5% and 97.5% points of N_n
const sellerBand10 = (n, P) => [P.c - QUIET10 / 2 - (15 * heads8(n, P.w, 0.975)) / n, P.c - QUIET10 / 2 - (15 * heads8(n, P.w, 0.025)) / n];
const moneyFmt10 = (v) => "$" + (Number.isInteger(v) ? String(v) : v.toFixed(2));
SPECS["10.4"] = {
  title: "As n grows: the seller of the option, year after year",
  note:
    "Every year is quiet, and moves the fund by $10, or wild, with the chance p_wild, and moves it by $40. The seller sells the option with the strike $100 every January at the Market's price, builds it with half a piece of the fund and a loan, and puts aside what is left at the end of the year. Top: the seller's dollars per year, averaged over the n years, with the band that holds the middle 95%. Bottom: the chance that the seller is ahead after n years. The years run on a log scale.",
  n: { label: "Years, n", axis: "years, n", max: 10000, value: 1 },
  params: [
    { key: "c", label: "The Market's price of the option", min: 5, max: 20, step: 0.5, value: 10, fmt: moneyFmt10 },
    { key: "w", label: "Chance of a wild year, p_wild", min: 0.01, max: 0.99, step: 0.01, value: 0.25, fmt: two },
  ],
  panels: [
    {
      kind: "lin",
      label: "the seller's dollars per year",
      hline: 0,
      band: { colour: "c1", f: (n, P) => sellerBand10(n, P) },
      series: [{ label: "the mean", colour: "c1", f: (n, P) => sellerYear10(P) }],
    },
    { kind: "prob", label: "chance", series: [{ label: "the seller is ahead", colour: "c1", f: (n, P) => sellerAhead10(n, P).p }] },
  ],
  tiles: [
    { label: "How far the fund moves in a year, on average", value: (n, P) => moneyFmt10(QUIET10 + (WILD10 - QUIET10) * P.w), hint: (P) => `the price of ${moneyFmt10(P.c)} pays for a move of ${moneyFmt10(2 * P.c)}` },
    { label: "The seller's mean in a year", value: (n, P) => fmtSignedDollars(sellerYear10(P)), hint: () => "the same in every year" },
    { label: "The seller's mean after n years", value: (n, P) => fmtSignedDollars(n * sellerYear10(P)), limit: (P) => toward(sellerYear10(P), "grows like n", "falls like n", "stays $0") },
    { label: "Chance that the seller is ahead", value: (n, P) => fmtChance(sellerAhead10(n, P)), limit: (P) => toward(sellerYear10(P), "goes to 1", "goes to 0", "closes in on ½") },
  ],
};

// Part 10.5: the small world with three ends, $75, $100 or $125, year after year. Your belief e
// is the edge of stocks: the chances are p = (0.4 - 2e, 0.2, 0.4 + 2e). One gambler holds the
// share s in stocks, the other s/5 in options, and both keep the rest in savings: the same mean,
// since the option magnifies the edge five times. N_{n,i} counts the years that ended in end i,
// so each multiple is a function of the counts: Z_n = v_1^N_{n,1} v_2^N_{n,2} v_3^N_{n,3}.
export function world10(P) {
  const p = [0.4 - 2 * P.e, 0.2, 0.4 + 2 * P.e];
  const t = P.s / 5;
  const stocks = [1 - 0.25 * P.s, 1, 1 + 0.25 * P.s];
  const option = [1 - t, 1 - t, 1 + 1.5 * t];
  const mean = p[0] * stocks[0] + p[1] * stocks[1] + p[2] * stocks[2];
  const mu = (v) => p.reduce((acc, pi, i) => acc + pi * Math.log(v[i]), 0);
  return { p, stocks, option, mean, muStocks: mu(stocks), muOption: mu(option) };
}
// P(the stocks gambler is ahead of the options gambler after n years): the log of the ratio is
// l_1 N_{n,1} + l_2 N_{n,2} + l_3 N_{n,3}, with l_i = log(stocks_i / option_i). With N_{n,3} = n -
// N_{n,1} - N_{n,2}, it is above 0 when N_{n,1} < (l_3 n + (l_2 - l_3) N_{n,2}) / (l_3 - l_1). Given
// N_{n,2} = y, N_{n,1} is binomial with n - y tries and the chance p_1 / (p_1 + p_3).
export function stocksAhead10(n, P) {
  const W = world10(P);
  const l = W.stocks.map((v, i) => Math.log(v / W.option[i]));
  const D = l[2] - l[0];
  const q1 = W.p[0] / (W.p[0] + W.p[2]);
  const sd = Math.sqrt(n * W.p[1] * (1 - W.p[1]));
  const lo = Math.max(0, Math.floor(n * W.p[1] - 9 * sd - 1));
  const hi = Math.min(n, Math.ceil(n * W.p[1] + 9 * sd + 1));
  let sum = 0;
  for (let y = lo; y <= hi; y++) {
    const py = Math.exp(logPmf(n, y, W.p[1]));
    if (py < 1e-300) continue;
    const k = Math.ceil((l[2] * n + (l[1] - l[2]) * y) / D - 1e-9); // ahead when N_{n,1} <= k - 1
    const below = k <= 0 ? 0 : k > n - y ? 1 : headsAtLeast(n - y, k, q1).q;
    sum += py * below;
  }
  return Math.min(1, sum);
}
const ahead10 = (n, P) => chanceFromLog(Math.log(Math.max(stocksAhead10(n, P), 1e-300)));
const EDGE10 = { key: "e", label: "Your belief: the edge of stocks", min: 0, max: 0.1, step: 0.005, value: 0.025, fmt: (v) => String(Number((v * 100).toFixed(1))) + "%" };
const S10 = { key: "s", label: "Stake in stocks, s (in options: s/5)", min: 0.05, max: 1, step: 0.05, value: 0.5, fmt: pct };
SPECS["10.5"] = {
  title: "As n grows: stocks against options, with the same mean",
  note:
    "Every year the fund ends at $75, $100 or $125, and a dollar in options becomes $2.50 or nothing. One gambler holds the share s in stocks, the other s/5 in options, and both keep the rest in the savings account, so both have the same mean. Top: the mean, and the two gamblers in the middle, on a log scale. Bottom: the chance that the gambler with stocks is ahead of the gambler with options, worked out exactly from the counts of the three ends. The years run on a log scale.",
  n: { label: "Years, n", axis: "years, n", max: 10000, value: 10 },
  params: [EDGE10, S10],
  panels: [
    {
      kind: "log",
      label: "a dollar becomes",
      hline: 0,
      world: true,
      series: [
        { label: "the mean, for both", colour: "c3", f: (n, P) => n * Math.log(world10(P).mean) },
        { label: "the middle, with stocks", colour: "c1", f: (n, P) => n * world10(P).muStocks },
        { label: "the middle, with options", colour: "c2", dash: true, f: (n, P) => n * world10(P).muOption },
      ],
    },
    { kind: "prob", label: "chance", series: [{ label: "stocks ahead of options", colour: "c1", f: (n, P) => stocksAhead10(n, P) }] },
  ],
  tiles: [
    { label: "The mean, for both", value: (n, P) => fmtMoney(n * Math.log(world10(P).mean)), log: (n, P) => n * Math.log(world10(P).mean), limit: (P) => toward(P.e, "grows without limit", "shrinks", "stays 1") },
    { label: "The gambler in the middle, with stocks", value: (n, P) => fmtMoney(n * world10(P).muStocks), log: (n, P) => n * world10(P).muStocks, hint: (P) => `a growth rate of ${fmtRate4(world10(P).muStocks)} a year` },
    { label: "The gambler in the middle, with options", value: (n, P) => fmtMoney(n * world10(P).muOption), log: (n, P) => n * world10(P).muOption, hint: (P) => `a growth rate of ${fmtRate4(world10(P).muOption)} a year` },
    { label: "Chance that stocks are ahead of options", value: (n, P) => fmtChance(ahead10(n, P)), limit: (P) => toward(world10(P).muStocks - world10(P).muOption, "goes to 1, slowly", "goes to 0", "closes in on ½") },
  ],
};

// Part 10.6: the bag of 8,264 years of Part 10.6, made wilder by t (every log moved t times as far
// from the mean log, and the mean kept), with an edge of 4.7% and the option at $8. For every t:
// t, the right price of the option for a fund of $100, the growth rates of 100% in stocks, of 95%
// in stocks with 5% in options, and of 20% in options with 80% in savings, and the mean and the
// standard deviation of the yearly log lead of 100% in stocks over 20% in options
// (scratchpad/mk10.py, from cache/sp500-days.csv.gz)
export const WILDER10 = [
  [1.0, 5.5675, 0.033677, 0.029173, -0.004157, 0.037834, 0.124583],
  [1.01, 5.6201, 0.033438, 0.029129, -0.003246, 0.036683, 0.125567],
  [1.02, 5.6728, 0.033197, 0.029081, -0.002338, 0.035535, 0.126552],
  [1.03, 5.7254, 0.032954, 0.029030, -0.001433, 0.034387, 0.127537],
  [1.04, 5.7779, 0.032709, 0.028976, -0.000532, 0.033240, 0.128522],
  [1.05, 5.8304, 0.032461, 0.028919, 0.000367, 0.032095, 0.129507],
  [1.06, 5.8828, 0.032212, 0.028860, 0.001262, 0.030950, 0.130492],
  [1.07, 5.9352, 0.031960, 0.028797, 0.002154, 0.029806, 0.131477],
  [1.08, 5.9875, 0.031706, 0.028732, 0.003043, 0.028663, 0.132462],
  [1.09, 6.0398, 0.031451, 0.028664, 0.003930, 0.027520, 0.133445],
  [1.1, 6.0920, 0.031192, 0.028593, 0.004815, 0.026378, 0.134427],
  [1.11, 6.1441, 0.030932, 0.028520, 0.005695, 0.025237, 0.135411],
  [1.12, 6.1962, 0.030670, 0.028443, 0.006572, 0.024098, 0.136395],
  [1.13, 6.2483, 0.030406, 0.028363, 0.007446, 0.022960, 0.137380],
  [1.14, 6.3003, 0.030139, 0.028281, 0.008316, 0.021823, 0.138365],
  [1.15, 6.3523, 0.029870, 0.028196, 0.009184, 0.020686, 0.139349],
  [1.16, 6.4042, 0.029600, 0.028108, 0.010049, 0.019551, 0.140334],
  [1.17, 6.4561, 0.029327, 0.028017, 0.010911, 0.018416, 0.141318],
  [1.18, 6.5079, 0.029052, 0.027923, 0.011770, 0.017282, 0.142301],
  [1.19, 6.5596, 0.028775, 0.027826, 0.012625, 0.016149, 0.143286],
  [1.2, 6.6113, 0.028495, 0.027727, 0.013478, 0.015018, 0.144270],
  [1.21, 6.6630, 0.028214, 0.027625, 0.014327, 0.013888, 0.145255],
  [1.22, 6.7146, 0.027931, 0.027520, 0.015173, 0.012758, 0.146240],
  [1.23, 6.7661, 0.027645, 0.027412, 0.016016, 0.011629, 0.147225],
  [1.24, 6.8176, 0.027358, 0.027301, 0.016857, 0.010500, 0.148208],
  [1.25, 6.8690, 0.027068, 0.027188, 0.017695, 0.009373, 0.149193],
  [1.26, 6.9204, 0.026776, 0.027071, 0.018529, 0.008247, 0.150178],
  [1.27, 6.9717, 0.026483, 0.026952, 0.019361, 0.007122, 0.151163],
  [1.28, 7.0230, 0.026187, 0.026831, 0.020189, 0.005997, 0.152148],
  [1.29, 7.0742, 0.025889, 0.026706, 0.021015, 0.004874, 0.153133],
  [1.3, 7.1254, 0.025589, 0.026579, 0.021837, 0.003752, 0.154119],
  [1.31, 7.1766, 0.025287, 0.026448, 0.022655, 0.002632, 0.155106],
  [1.32, 7.2276, 0.024983, 0.026315, 0.023471, 0.001512, 0.156094],
  [1.33, 7.2787, 0.024677, 0.026179, 0.024283, 0.000394, 0.157081],
  [1.34, 7.3297, 0.024369, 0.026040, 0.025092, -0.000724, 0.158069],
  [1.35, 7.3806, 0.024058, 0.025899, 0.025898, -0.001840, 0.159058],
  [1.36, 7.4315, 0.023746, 0.025754, 0.026701, -0.002954, 0.160048],
  [1.37, 7.4823, 0.023432, 0.025607, 0.027499, -0.004068, 0.161039],
  [1.38, 7.5331, 0.023115, 0.025457, 0.028295, -0.005180, 0.162030],
  [1.39, 7.5838, 0.022797, 0.025304, 0.029088, -0.006291, 0.163022],
  [1.4, 7.6345, 0.022477, 0.025148, 0.029877, -0.007400, 0.164015],
  [1.41, 7.6851, 0.022154, 0.024990, 0.030663, -0.008509, 0.165009],
  [1.42, 7.7357, 0.021830, 0.024829, 0.031445, -0.009615, 0.166004],
  [1.43, 7.7863, 0.021503, 0.024664, 0.032225, -0.010721, 0.166999],
  [1.44, 7.8367, 0.021175, 0.024498, 0.033001, -0.011827, 0.167994],
  [1.45, 7.8872, 0.020844, 0.024328, 0.033775, -0.012931, 0.168990],
  [1.46, 7.9376, 0.020512, 0.024156, 0.034545, -0.014034, 0.169987],
  [1.47, 7.9879, 0.020177, 0.023981, 0.035313, -0.015136, 0.170984],
  [1.48, 8.0382, 0.019841, 0.023804, 0.036079, -0.016238, 0.171980],
  [1.49, 8.0885, 0.019502, 0.023623, 0.036841, -0.017339, 0.172977],
  [1.5, 8.1387, 0.019161, 0.023440, 0.037600, -0.018439, 0.173975],
  [1.51, 8.1889, 0.018819, 0.023255, 0.038356, -0.019537, 0.174974],
  [1.52, 8.2390, 0.018474, 0.023066, 0.039109, -0.020634, 0.175974],
  [1.53, 8.2890, 0.018128, 0.022875, 0.039860, -0.021732, 0.176973],
  [1.54, 8.3391, 0.017779, 0.022682, 0.040608, -0.022829, 0.177971],
  [1.55, 8.3890, 0.017429, 0.022486, 0.041353, -0.023924, 0.178971],
  [1.56, 8.4390, 0.017077, 0.022287, 0.042096, -0.025019, 0.179971],
  [1.57, 8.4888, 0.016722, 0.022085, 0.042835, -0.026112, 0.180973],
  [1.58, 8.5387, 0.016366, 0.021881, 0.043571, -0.027205, 0.181975],
  [1.59, 8.5885, 0.016007, 0.021674, 0.044304, -0.028297, 0.182977],
  [1.6, 8.6382, 0.015647, 0.021464, 0.045035, -0.029388, 0.183981],
];
export const wildRow10 = (t) => WILDER10[Math.round((t - 1) * 100)];
// P(100% in stocks is ahead of 20% in options after n years), by the bell curve
export const stocksOverOptions10 = (n, t) => {
  const r = wildRow10(t);
  return bell9((r[5] * Math.sqrt(n)) / r[6]);
};
const STOPS106 = [1, 2, 3, 5, 7, 10, 15, 20, 25, 34, 50, 75, 100, 150, 200, 300, 500, 1000];
SPECS["10.6"] = {
  title: "As n grows: three splits, in years as wild as you choose",
  note:
    "Every year is drawn from the bag of 8,264 years, made wilder by the factor that you choose: at ×1.00 it is the old bag, and at ×1.47 the option's right price is $8. Your edge is 4.7%, and the option costs $8. Top: what a dollar becomes for the gambler in the middle with each of three splits, counted against the savings account, on a log scale; the split with 20% in options keeps the other 80% in savings. Bottom: the chance that 100% in stocks is ahead of 20% in options, by the bell curve. The years run on a log scale.",
  n: { label: "Years, n", axis: "years, n", max: 1000, value: 10, stops: STOPS106, fmt: yearsFmt9({ 34: "as long as our data" }) },
  params: [{ key: "t", label: "How wild the years are", min: 1, max: 1.6, step: 0.01, value: 1, fmt: (v) => "×" + v.toFixed(2) }],
  panels: [
    {
      kind: "log",
      label: "a dollar becomes, against savings",
      hline: 0,
      world: true,
      series: [
        { label: "100% in stocks", colour: "c1", f: (n, P) => n * wildRow10(P.t)[2] },
        { label: "95% in stocks, 5% in options", colour: "c2", dash: true, f: (n, P) => n * wildRow10(P.t)[3] },
        { label: "20% in options", colour: "c3", f: (n, P) => n * wildRow10(P.t)[4] },
      ],
    },
    { kind: "prob", label: "chance", series: [{ label: "100% in stocks ahead of 20% in options", colour: "c1", f: (n, P) => stocksOverOptions10(n, P.t).p }] },
  ],
  tiles: [
    { label: "The right price of the option in these years", value: (n, P) => "$" + wildRow10(P.t)[1].toFixed(2), hint: () => "it costs $8" },
    { label: "The gambler in the middle, 100% in stocks", value: (n, P) => fmtMoney(n * wildRow10(P.t)[2]), log: (n, P) => n * wildRow10(P.t)[2], hint: (P) => `a growth rate of ${fmtRate4(wildRow10(P.t)[2])} a year` },
    { label: "The gambler in the middle, 20% in options", value: (n, P) => fmtMoney(n * wildRow10(P.t)[4]), log: (n, P) => n * wildRow10(P.t)[4], hint: (P) => `a growth rate of ${fmtRate4(wildRow10(P.t)[4])} a year` },
    { label: "Chance that 100% in stocks is ahead of 20% in options", value: (n, P) => fmtChance(stocksOverOptions10(n, P.t)), limit: (P) => toward(wildRow10(P.t)[5], "goes to 1", "goes to 0", "stays ½") },
  ],
};

// Part 10.7: the four games of the test, with the coming years drawn from a game's own 18. For
// each game: its month, the mean and the standard deviation of a year's log lead of the believer
// over the holder, the growth rates of the believer and of the holder, and the number of years in
// which the believer lost more than half (from cache/leaps.json, test, the paths)
export const GAMES10 = [
  ["January", 0.074954, 0.322425, 0.179647, 0.104693, 1],
  ["April", 0.023423, 0.260058, 0.128959, 0.105536, 0],
  ["July", 0.029239, 0.236667, 0.145282, 0.116043, 0],
  ["October", 0.077377, 0.28823, 0.200183, 0.122806, 0],
];
export const believerAhead10 = (n, g) => bell9((GAMES10[g][1] * Math.sqrt(n)) / GAMES10[g][2]);
export const sureYears10 = (g) => Math.pow((1.645 * GAMES10[g][2]) / GAMES10[g][1], 2);
export const deepYear10 = (n, g) => (GAMES10[g][5] === 0 ? { p: 0, q: 1, logp: -Infinity, logq: 0 } : chanceFromLog(Math.log(-Math.expm1(n * Math.log1p(-GAMES10[g][5] / 18)))));
const STOPS107 = [1, 2, 3, 5, 7, 10, 15, 18, 25, 34, 50, 75, 100, 150, 200, 300, 500, 1000];
SPECS["10.7"] = {
  title: "As n grows: the believer against the holder",
  note:
    "Every coming year is drawn from the 18 years of the game that you choose, with the believer's split and the holder's result of that year. Top: what a dollar becomes for the believer in the middle and for the holder in the middle, on a log scale. The dotted line, once the curves reach it, is what the whole world produced in 2025. Bottom: the chance that the believer is ahead of the holder, by the bell curve, and the chance of at least one year in which the believer loses more than half. The years run on a log scale.",
  n: { label: "Years, n", axis: "years, n", max: 1000, value: 18, stops: STOPS107, fmt: yearsFmt9({ 18: "as long as the test" }) },
  params: [{ key: "g", label: "The game starts in", min: 0, max: 3, step: 1, value: 0, fmt: (i) => GAMES10[i][0] }],
  panels: [
    {
      kind: "log",
      label: "a dollar becomes",
      hline: 0,
      world: true,
      series: [
        { label: "the believer in the middle", colour: "c3", f: (n, P) => n * GAMES10[P.g][3] },
        { label: "the holder in the middle", colour: "c1", f: (n, P) => n * GAMES10[P.g][4] },
      ],
    },
    {
      kind: "prob",
      label: "chance",
      series: [
        { label: "the believer is ahead", colour: "c3", f: (n, P) => believerAhead10(n, P.g).p },
        { label: "a year that loses more than half", colour: "c2", dash: true, f: (n, P) => deepYear10(n, P.g).p },
      ],
    },
  ],
  tiles: [
    { label: "A year's lead of the believer, in logs", value: (n, P) => "+" + GAMES10[P.g][1].toFixed(3), hint: (P) => `give or take ${GAMES10[P.g][2].toFixed(3)}` },
    { label: "The believer in the middle, for every $1 of the holder", value: (n, P) => fmtMoney(n * GAMES10[P.g][1]), limit: () => "grows without limit" },
    { label: "Chance that the believer is ahead", value: (n, P) => fmtChance(believerAhead10(n, P.g)), limit: () => "goes to 1" },
    { label: "Years until the believer is 95% sure to be ahead", value: (n, P) => Math.round(sureYears10(P.g)).toLocaleString("en-US"), hint: () => "by the bell curve" },
  ],
};

export { coinGrowth, criticalFraction, kellyFraction, growthStar, mulberry32, growthAt, kellyAtOdds, growthAtOdds, criticalAtOdds };

// --- Part 11: both sides of the market --------------------------------------------------

// Part 11.1: the lay of a long shot, again and again. You decide the share f of your money that
// you put up as liability. A lay at the odds oL is a back of the other side at o = oL/(oL - 1),
// and the other side wins with the chance 1 - p. So Z_n = z_n(N_n; f, o), where N_n counts the
// lays that you win, and the functions of Part 2.1 apply with the chance 1 - p. No loss yet:
// P(N_n = n) = (1 - p)^n.
// Kelly's share to one decimal, as "7.4%", or "0%, no edge".
const fmtShare11 = (v) => (v <= 0 ? "0%, no edge" : String(Number((v * 100).toFixed(1))) + "%");
export const LAYS11 = [1.5, 2, 3, 4, 5, 6, 8, 10, 15, 20, 50, 100];
const layAsBack11 = (P) => LAYS11[P.li] / (LAYS11[P.li] - 1);
export const noLossYet11 = (n, p) => chanceFromLog(n * Math.log1p(-p));
SPECS["11.1"] = {
  title: "As n grows: the lay of a long shot, again and again",
  note:
    "The long shot wins with the chance p. You lay it at the lay odds: a dollar that you put up as liability becomes lay odds / (lay odds − 1) dollars if the long shot loses, and nothing if it wins. You put up the share f of your money every time. Top: the mean of what a dollar becomes, the gambler in the middle, and the gambler in the middle at Kelly's share, on a log scale. The dotted line, once the curves reach it, is what the whole world produced in 2025. Bottom: the chance of being ahead of your starting dollar, and the chance that you have won every lay so far. The bets run on a log scale.",
  n: { label: "Bets, n", axis: "bets, n", max: 10000, value: 10 },
  params: [
    { key: "p", label: "Your chance that the long shot wins, p", min: 0.01, max: 0.5, step: 0.01, value: 0.1, fmt: two },
    { key: "li", label: "Lay odds", min: 0, max: LAYS11.length - 1, step: 1, value: 6, fmt: (i) => String(LAYS11[i]) },
    { key: "f", label: "Your share, f", min: 0.01, max: 0.99, step: 0.01, value: 0.2, fmt: pct },
  ],
  panels: [
    {
      kind: "log",
      label: "a dollar becomes",
      hline: 0,
      world: true,
      series: [
        { label: "the mean", colour: "c3", f: (n, P) => logMean(n, P.f, 1 - P.p, layAsBack11(P)) },
        { label: "the gambler in the middle", colour: "c1", f: (n, P) => logMiddle(n, P.f, 1 - P.p, layAsBack11(P)) },
        { label: "the middle, at Kelly's share", colour: "c2", dash: true, f: (n, P) => n * growthAtOdds(1 - P.p, layAsBack11(P)) },
      ],
    },
    {
      kind: "prob",
      label: "chance",
      series: [
        { label: "ahead of your dollar", colour: "c1", f: (n, P) => chanceAhead(n, P.f, 1 - P.p, layAsBack11(P)).p },
        { label: "no loss yet", colour: "c3", dash: true, f: (n, P) => noLossYet11(n, P.p).p },
      ],
    },
  ],
  tiles: [
    {
      label: "The mean of what $1 becomes",
      value: (n, P) => fmtMoney(logMean(n, P.f, 1 - P.p, layAsBack11(P))),
      log: (n, P) => logMean(n, P.f, 1 - P.p, layAsBack11(P)),
      limit: (P) => toward((1 - P.p) * layAsBack11(P) - 1, "grows without limit", "shrinks toward 0", "stays 1"),
    },
    {
      label: "The gambler in the middle",
      value: (n, P) => fmtMoney(logMiddle(n, P.f, 1 - P.p, layAsBack11(P))),
      log: (n, P) => logMiddle(n, P.f, 1 - P.p, layAsBack11(P)),
      limit: (P) =>
        `${toward(growthAt(P.f, 1 - P.p, layAsBack11(P)), "grows without limit", "shrinks toward 0", "stays 1")}. Kelly's share: ${fmtShare11(kellyAtOdds(1 - P.p, layAsBack11(P)))}`,
    },
    {
      label: "Chance of being ahead of your dollar",
      value: (n, P) => fmtChance(chanceAhead(n, P.f, 1 - P.p, layAsBack11(P))),
      limit: (P) => aheadLimit({ f: P.f, p: 1 - P.p, o: layAsBack11(P) }),
    },
    { label: "Chance that you have won every lay so far", value: (n, P) => fmtChance(noLossYet11(n, P.p)), limit: () => "goes to 0, like (1 − p)ⁿ" },
  ],
};

// Part 11.2: one side of a match on an exchange that keeps the share δ of what you win. A back of
// Ana at 1.80 wins with the chance p and turns a dollar into 1 + (1 - δ)(1.80 - 1). A lay of Ana at
// 2.00 is a back of Bea, which wins with the chance 1 - p and turns a dollar of liability into
// 1 + (1 - δ)/(2.00 - 1). Either way Z_n = z_n(N_n; f, o) at the odds after the commission. The band
// is the chances of Ana for which neither side has an edge.
export const BACK11 = 1.8;
export const LAY11 = 2.0;
export const side11 = (P) => (P.side === 0 ? { p: P.p, o: 1 + (1 - P.d) * (BACK11 - 1) } : { p: 1 - P.p, o: 1 + (1 - P.d) / (LAY11 - 1) });
export const band11 = (d) => [(1 - d) / (LAY11 - d), 1 / (1 + (1 - d) * (BACK11 - 1))];
SPECS["11.2"] = {
  title: "As n grows: one side of the match, with a commission",
  note:
    "Ana wins each match with the chance p₁. The exchange shows 1.80 to back her and 2.00 to lay her, and keeps the share δ of what you win. A lay of Ana is a back of Bea. You choose a side and stake the share f of your money on it in every match. Top: the mean of what a dollar becomes, the gambler in the middle, and the gambler in the middle at Kelly's share for that side, on a log scale. Bottom: the chance of being ahead of your starting dollar. The matches run on a log scale.",
  n: { label: "Matches, n", axis: "matches, n", max: 10000, value: 1000 },
  params: [
    { key: "p", label: "Your chance that Ana wins, p₁", min: 0.3, max: 0.75, step: 0.01, value: 0.6, fmt: two },
    { key: "d", label: "Commission, δ", min: 0, max: 0.1, step: 0.01, value: 0, fmt: pct },
    { key: "side", label: "Your side", min: 0, max: 1, step: 1, value: 0, fmt: (i) => (i === 0 ? "back Ana at 1.80" : "lay Ana at 2.00") },
    { key: "f", label: "Your share, f", min: 0.01, max: 0.5, step: 0.01, value: 0.1, fmt: pct },
  ],
  panels: [
    {
      kind: "log",
      label: "a dollar becomes",
      hline: 0,
      world: true,
      series: [
        { label: "the mean", colour: "c3", f: (n, P) => logMean(n, P.f, side11(P).p, side11(P).o) },
        { label: "the gambler in the middle", colour: "c1", f: (n, P) => logMiddle(n, P.f, side11(P).p, side11(P).o) },
        { label: "the middle, at Kelly's share", colour: "c2", dash: true, f: (n, P) => n * growthAtOdds(side11(P).p, side11(P).o) },
      ],
    },
    { kind: "prob", label: "chance", series: [{ label: "ahead of your dollar", colour: "c1", f: (n, P) => chanceAhead(n, P.f, side11(P).p, side11(P).o).p }] },
  ],
  tiles: [
    {
      label: "The gambler in the middle",
      value: (n, P) => fmtMoney(logMiddle(n, P.f, side11(P).p, side11(P).o)),
      log: (n, P) => logMiddle(n, P.f, side11(P).p, side11(P).o),
      limit: (P) => toward(growthAt(P.f, side11(P).p, side11(P).o), "grows without limit", "shrinks toward 0", "stays 1"),
    },
    {
      label: "Kelly's share for this side",
      value: (n, P) => fmtShare11(kellyAtOdds(side11(P).p, side11(P).o)),
      hint: (P) => `a dollar on this side brings back ${(side11(P).p * side11(P).o).toFixed(3)} on average`,
    },
    {
      label: "The band, where neither side has an edge",
      value: (n, P) => `${pct1(band11(P.d)[0])} to ${pct1(band11(P.d)[1])}`,
      hint: (P) => (P.p > band11(P.d)[0] && P.p < band11(P.d)[1] ? "your chance is inside it: do nothing" : "your chance is outside it"),
    },
    {
      label: "Chance of being ahead of your dollar",
      value: (n, P) => fmtChance(chanceAhead(n, P.f, side11(P).p, side11(P).o)),
      limit: (P) => aheadLimit({ f: P.f, p: side11(P).p, o: side11(P).o }),
    },
  ],
};

// Part 11.3: a football match with seven bets: keep, back home, draw or away, lay home, draw or
// away. Each bet is a column of what $1 becomes in each outcome, and Cover's update finds the
// best split: each share becomes the mean of the part that its bet makes up at the end. The home
// team wins with the chance 0.5, and you choose the chance of a draw. With the split fixed, your
// factor in outcome i is v_i, so Z_n = v_1^N1 v_2^N2 v_3^N3, a function of the three counts.
export const BACK113 = [2.1, 3.4, 3.8];
export const LAY113 = [2.2, 3.6, 4.0];
export const NAMES113 = ["keep", "back home", "back draw", "back away", "lay home", "lay draw", "lay away"];
export const MENU113 = [0, 1, 2].map((i) => [
  1,
  ...BACK113.map((o, j) => (i === j ? o : 0)),
  ...LAY113.map((o, j) => (i === j ? 0 : o / (o - 1))),
]);
export function coverSplit(menu, chances, rounds = 20000) {
  const J = menu[0].length;
  let split = new Array(J).fill(1 / J);
  for (let r = 0; r < rounds; r++) {
    const factor = menu.map((row) => row.reduce((s, x, j) => s + x * split[j], 0));
    split = split.map((s, j) => s * menu.reduce((t, row, i) => t + (chances[i] / factor[i]) * row[j], 0));
  }
  return split;
}
const MATCH113 = new Map();
export function match113(d) {
  const key = d.toFixed(2);
  if (!MATCH113.has(key)) {
    const chances = [0.5, d, 0.5 - d];
    const both = coverSplit(MENU113, chances);
    const backsMenu = MENU113.map((row) => row.slice(0, 4));
    const backs = coverSplit(backsMenu, chances);
    const vBoth = MENU113.map((row) => row.reduce((s, x, j) => s + x * both[j], 0));
    const vBacks = backsMenu.map((row) => row.reduce((s, x, j) => s + x * backs[j], 0));
    const mu = (v) => v.reduce((s, x, i) => s + chances[i] * Math.log(x), 0);
    const mean = (v) => v.reduce((s, x, i) => s + chances[i] * x, 0);
    MATCH113.set(key, { chances, both, backs, vBoth, vBacks, muBoth: mu(vBoth), muBacks: mu(vBacks), meanBoth: mean(vBoth), meanBacks: mean(vBacks) });
  }
  return MATCH113.get(key);
}
export const splitWords113 = (split) =>
  split
    .map((s, j) => [NAMES113[j], s])
    .filter(([, s]) => s >= 0.0005)
    .map(([name, s]) => `${name} ${pct1(s)}`)
    .join(", ");
// The chance that both sides are ahead of backs only after n matches: the log of the lead is
// H r1 + D r2 + (m - H) r3 with D draws, m = n - D, and H home wins out of m, which is binomial
// with the chance 0.5/(0.5 + away) given D. So the chance is a sum over D of P(D) times a tail of H.
// The sum walks out from the commonest D in both directions. A term is at most P(D), so a walk
// stops once P(D) is e^46 times smaller than the largest term of both sums: a chance of 10^-30
// keeps its digits.
const AHEAD113 = new Map();
export function bothAhead113(n, d) {
  const key = `${n}|${d.toFixed(2)}`;
  if (AHEAD113.has(key)) return AHEAD113.get(key);
  const M = match113(d);
  const r = M.vBoth.map((v, i) => Math.log(v / M.vBacks[i]));
  const [p1, p2, p3] = M.chances;
  const q = p1 / (p1 + p3);
  const slope = r[0] - r[2];
  const up = [];
  const down = [];
  let maxUp = -Infinity;
  let maxDown = -Infinity;
  const add = (D) => {
    const lD = logPmf(n, D, p2);
    if (lD < Math.min(maxUp, maxDown) - 46) return false;
    const m = n - D;
    const rest = D * r[1] + m * r[2];
    let a;
    let b;
    if (Math.abs(slope) < 1e-15) {
      [a, b] = rest > 0 ? [lD, -Infinity] : [-Infinity, lD];
    } else {
      // slope > 0: ahead when H >= k; slope < 0: ahead when H < k
      const t = -rest / slope;
      const k = slope > 0 ? Math.floor(t + 1e-9) + 1 : Math.ceil(t - 1e-9);
      const tail = headsAtLeast(m, k, q);
      [a, b] = slope > 0 ? [lD + tail.logp, lD + tail.logq] : [lD + tail.logq, lD + tail.logp];
    }
    up.push(a);
    down.push(b);
    maxUp = Math.max(maxUp, a);
    maxDown = Math.max(maxDown, b);
    return true;
  };
  const mode = Math.min(n, Math.floor((n + 1) * p2));
  for (let D = mode; D <= n && add(D); D++);
  for (let D = mode - 1; D >= 0 && add(D); D--);
  // the two sums add to 1 up to rounding, so divide by their total
  const total = lae(lse(up), lse(down));
  const logp = lse(up) - total;
  const logq = lse(down) - total;
  const out = { p: Math.exp(logp), q: Math.exp(logq), logp, logq };
  AHEAD113.set(key, out);
  return out;
}
SPECS["11.3"] = {
  title: "As n grows: both sides of a football match, against backs only",
  note:
    "The home team wins with the chance 0.5, and you choose the chance of a draw; the away team wins otherwise. The exchange shows 2.10, 3.40 and 3.80 to back home, the draw and away, and 2.20, 3.60 and 4.00 to lay them. One gambler holds the best split of the seven bets, the other the best split of the money kept and the three backs, both found with Cover's update. Top: what a dollar becomes, on a log scale: the mean with both sides, and the gambler in the middle with each. Bottom: the chance that the gambler with both sides is ahead of the one with backs only. The matches run on a log scale.",
  n: { label: "Matches, n", axis: "matches, n", max: 10000, value: 10 },
  params: [{ key: "d", label: "Your chance of a draw", min: 0.18, max: 0.3, step: 0.01, value: 0.22, fmt: pct }],
  panels: [
    {
      kind: "log",
      label: "a dollar becomes",
      hline: 0,
      world: true,
      series: [
        { label: "both sides: the mean", colour: "c3", f: (n, P) => n * Math.log(match113(P.d).meanBoth) },
        { label: "both sides: the middle", colour: "c1", f: (n, P) => n * match113(P.d).muBoth },
        { label: "backs only: the middle", colour: "c2", dash: true, f: (n, P) => n * match113(P.d).muBacks },
      ],
    },
    { kind: "prob", label: "chance", series: [{ label: "both sides ahead of backs only", colour: "c1", f: (n, P) => bothAhead113(n, P.d).p }] },
  ],
  tiles: [
    { label: "Both sides: the best split", value: (n, P) => splitWords113(match113(P.d).both) },
    {
      label: "Both sides: the gambler in the middle",
      value: (n, P) => fmtMoney(n * match113(P.d).muBoth),
      log: (n, P) => n * match113(P.d).muBoth,
      limit: () => "grows without limit",
    },
    {
      label: "Backs only: the gambler in the middle",
      value: (n, P) => fmtMoney(n * match113(P.d).muBacks),
      log: (n, P) => n * match113(P.d).muBacks,
      hint: (P) => "with " + splitWords113(match113(P.d).backs),
    },
    { label: "Chance that both sides are ahead of backs only", value: (n, P) => fmtChance(bothAhead113(n, P.d)), limit: () => "goes to 1" },
  ],
};
