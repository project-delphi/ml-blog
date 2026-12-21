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

import { coinGrowth, criticalFraction, kellyFraction, growthStar, fmtMultiple, logFactorial, mulberry32 } from "./favkit.js";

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
  if (Math.abs(logValue / Math.LN10) >= 6) return fmtMultiple(logValue);
  const v = Math.exp(logValue);
  return "×" + (v >= 100 ? Math.round(v).toLocaleString("en-US") : v.toPrecision(3));
}

export { fmtMultiple };

const pct = (v) => (Math.round(v * 1000) / 10).toFixed(Math.abs(v * 100 - Math.round(v * 100)) < 1e-9 ? 0 : 1) + "%";
const two = (v) => v.toFixed(2);

// --- Part 1: the coin at even money ----------------------------------------------------

// A stake f turns h heads in n tosses into (1 + f)^h (1 - f)^(n - h). You are ahead of your
// start when the share of heads is above aheadShare(f), and at or above the mean when it is
// at least meanShare(f, p). Betting everything needs every toss to land heads.
export function aheadShare(f) {
  if (f >= 1) return 1;
  if (f <= 0) return Infinity;
  return -Math.log1p(-f) / (Math.log1p(f) - Math.log1p(-f));
}

export function meanShare(f, p) {
  if (f >= 1) return 1;
  if (f <= 0) return 0;
  return (Math.log1p((2 * p - 1) * f) - Math.log1p(-f)) / (Math.log1p(f) - Math.log1p(-f));
}

// P(S_n > S_0): more than aheadShare(f) * n heads. All in, that is n heads out of n.
export function chanceAhead(n, f, p) {
  if (f <= 0) return { p: 0, q: 1, logp: -Infinity, logq: 0 };
  if (f >= 1) return headsAtLeast(n, n, p);
  return headsAtLeast(n, Math.floor(aheadShare(f) * n + 1e-9) + 1, p);
}

// P(S_n >= E[S_n]): at least meanShare(f, p) * n heads.
export function chanceAtMean(n, f, p) {
  if (f <= 0) return { p: 1, q: 0, logp: 0, logq: -Infinity };
  if (f >= 1) return headsAtLeast(n, n, p);
  return headsAtLeast(n, Math.ceil(meanShare(f, p) * n - 1e-9), p);
}

// The logs of the mean fortune and of the fortune of the gambler in the middle, per dollar.
export const logMean = (n, f, p) => n * Math.log1p((2 * p - 1) * f);
// All in, the middle holds 2^n while more than half the crowd still has money (p^n > 1/2),
// and 0 from then on; at any other stake it is the share-p-of-heads rule, e^(n mu(f)).
export const logMiddle = (n, f, p) => (f >= 1 ? (n * Math.log(p) > -Math.LN2 ? n * Math.LN2 : -Infinity) : n * coinGrowth(f, p));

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
export const coinSigma = (f, p) => Math.sqrt(p * (1 - p)) * (Math.log1p(f) - Math.log1p(-f));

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
export function chanceKellyAhead(n, f, p) {
  const fs = kellyFraction(p);
  if (Math.abs(f - fs) < 1e-12) return { p: 0, q: 1, logp: -Infinity, logq: 0 };
  if (f >= 1) return headsAtLeast(n, 0, p); // all in, you are broke at the first tail, and Kelly never is
  const a = Math.log1p(fs) - Math.log1p(f);
  const b = Math.log1p(-fs) - Math.log1p(-f);
  const share = -b / (a - b);
  if (f < fs) return headsAtLeast(n, Math.floor(share * n + 1e-9) + 1, p);
  const t = headsAtLeast(n, Math.ceil(share * n - 1e-9), p);
  return { p: t.q, q: t.p, logp: t.logq, logq: t.logp };
}

// P(S_n < S_0): no more than aheadShare(f) * n heads.
export function chanceBehind(n, f, p) {
  const t = chanceAhead(n, f, p);
  if (f <= 0) return { p: 0, q: 1, logp: -Infinity, logq: 0 };
  return { p: t.q, q: t.p, logp: t.logq, logq: t.logp };
}

const fmtRate = (v) => (v < 0 ? "−" : "+") + Math.abs(v).toFixed(4);
const fmtLog = (v) => (v < 0 ? "−" : "") + (Math.abs(v) >= 10 ? Math.abs(v).toFixed(1) : Math.abs(v).toPrecision(3));

SPECS["1.2"] = {
  title: "As n grows: twenty average steps settle on the growth rate",
  note:
    "Top: the average step of twenty gamblers, each with coins of their own. The solid line is the growth rate μ(f), and the dashed line is the log of the mean factor, log[1 + (p − q)f], which they do not close in on. Bottom: the chance that your share of heads lies within one percentage point of p. It jumps about while n is small, because the share of heads moves in steps of 1/n. The tosses run on a log scale.",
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
        { label: "the growth rate μ(f)", colour: "c2", f: (n, P) => coinGrowth(P.f, P.p) },
        { label: "log of the mean factor", colour: "c3", dash: true, f: (n, P) => Math.log1p((2 * P.p - 1) * P.f) },
      ],
    },
    {
      kind: "prob",
      label: "chance",
      series: [{ label: "share of heads within one point of p", colour: "c2", f: (n, P) => chanceShareNear(n, P.p).p }],
    },
  ],
  tiles: [
    { label: "The growth rate, μ(f)", value: (n, P) => fmtRate(coinGrowth(P.f, P.p)), limit: () => "stays put" },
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
    "Top: what a dollar becomes for the gambler in the middle, at the best stake f* = p − q and at your stake, on a log scale. The money axis fits the curves up to the n that you choose, and the dotted line, once the curves reach it, is what the whole world produced in 2025. Bottom: the chance that Kelly is ahead of you after n tosses, when you both bet on the same coin, and the chance that you are ahead of your start. The tosses run on a log scale.",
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
  title: "As n grows: growth against luck",
  note:
    "Top: the gambler in the middle, e^(nμ), and the band of luck, e^(nμ ± σ√n), which holds about two gamblers in three, on a log scale. The dashed line is the starting dollar. The money axis fits the band up to the n that you choose, and the dotted line, once the band reaches it, is what the whole world produced in 2025. Bottom: the chance that you are behind where you started. The tosses run on a log scale.",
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
    { label: "Growth, nμ(f)", value: (n, P) => fmtLog(n * coinGrowth(P.f, P.p)), limit: (P) => toward(coinGrowth(P.f, P.p), "grows without limit", "falls without limit", "stays 0") },
    { label: "Luck, σ(f)√n", value: (n, P) => fmtLog(coinSigma(P.f, P.p) * Math.sqrt(n)), limit: (P) => (P.f > 0 ? "grows without limit, more slowly" : "stays 0") },
    {
      label: "Luck over growth",
      value: (n, P) => {
        const r = (coinSigma(P.f, P.p) * Math.sqrt(n)) / Math.abs(n * coinGrowth(P.f, P.p));
        return Number.isFinite(r) ? r.toFixed(2) : "–";
      },
      limit: (P) => (Math.abs(coinGrowth(P.f, P.p)) > 1e-12 ? "shrinks toward 0" : ""),
    },
    {
      label: "Chance of being behind",
      value: (n, P) => fmtChance(chanceBehind(n, P.f, P.p)),
      limit: (P) => (P.f <= 0 ? "stays 0" : toward(coinGrowth(P.f, P.p), "goes to 0", "goes to 1", "stays near ½")),
    },
    {
      label: "Growth and luck are level after",
      value: (n, P) => {
        const v = Math.pow(coinSigma(P.f, P.p) / coinGrowth(P.f, P.p), 2);
        return coinGrowth(P.f, P.p) > 0 ? Math.round(v).toLocaleString("en-US") + " tosses" : "never";
      },
    },
  ],
};

export { coinGrowth, criticalFraction, kellyFraction, growthStar, mulberry32 };
