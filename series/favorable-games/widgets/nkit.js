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

import { coinGrowth, criticalFraction, kellyFraction, growthStar, fmtMultiple, logFactorial, mulberry32, growthAt, kellyAtOdds, growthAtOdds, criticalAtOdds } from "./favkit.js";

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
// A stake f turns h wins in n bets into g(h) = (1 + (o - 1)f)^h (1 - f)^(n - h). You are ahead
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
    "Top: what a dollar becomes after n bets, on a log scale: the mean, [1 + (po − 1)f]^n, the gambler in the middle at your stake, e^(nμ(f)), and, dashed, the gambler in the middle at the best stake, f* = (po − 1)/(o − 1). The money axis fits the curves up to the n that you choose, and the dotted line, once the curves reach it, is what the whole world produced in 2025. Bottom: the chance that you end ahead of the dollar that you started with, and the chance that you end at or above the mean. The bets run on a log scale.",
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
      label: "Drag, gain − μ(f)",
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

SPECS["3.1"] = {
  title: "As n grows: who holds the mean of your ratio to Kelly",
  note:
    "Your ratio to Kelly at a steady stake f, on a coin at even money. Top, on a log scale: the mean of the ratio, which is 1 at every n; the gambler in the middle of the crowd, who throws a share p of heads; and, dashed, a gambler who throws a share (1 + f)/2 of heads, where most of the mean sits. Bottom: the share of the crowd that holds at least as much as Kelly, and, dashed, the share of the mean that those gamblers hold. The tosses run on a log scale.",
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

// Part 3.2: a crowd that doubles the bet after every loss, on credit, and stops at the first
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

SPECS["3.2"] = {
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

// Part 3.3: three ways to compare yourself with Kelly. The mean of your money over the mean of
// Kelly's, the mean of your ratio (1), and the ratio of the gambler in the middle.
const logMeanEven = (n, f, p) => n * Math.log1p((2 * p - 1) * f);
const logMiddleEven = (n, f, p) => logMiddle(n, f, p);
const fmtRate4 = (v) => (v === -Infinity ? "−∞" : Math.abs(v) < 5e-5 ? "0" : (v < 0 ? "−" : "+") + Math.abs(v).toFixed(4));

SPECS["3.3"] = {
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
      hint: (P) => `your μ(f) minus Kelly's μ(f*), which is ${coinGrowth(kellyEven(P.p), P.p).toFixed(4)}`,
    },
    {
      label: "The gambler in the middle's ratio",
      value: (n, P) => fmtMoney(middleRatio(n, P.f, P.p)),
      limit: (P) => (isKelly(P.f, P.p) ? "stays 1" : P.f >= 1 ? "is 0 from the first n with pⁿ < ½" : "shrinks toward 0"),
    },
  ],
};

// Part 3.4: the chance of holding at least r times as much as Kelly, against Markov's bound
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

SPECS["3.4"] = {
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
// For every n up to N4: the chance of having quit $1 ahead, the mean of the winnings, and the
// average loss of those who are not ahead.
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
  const out = { won: new Float64Array(N + 1), mean: new Float64Array(N + 1), rest: new Float64Array(N + 1) };
  for (let n = 1; n <= N; n++) {
    won += p * dist[N];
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
    out.won[n] = won;
    out.mean[n] = won + sum;
    out.rest[n] = mass > 0 ? -sum / mass : 0;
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
      value: (n, P) => fmtChance(chanceOf(quitterCurve(P.p).won[n])),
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

export { coinGrowth, criticalFraction, kellyFraction, growthStar, mulberry32, growthAt, kellyAtOdds, growthAtOdds, criticalAtOdds };
