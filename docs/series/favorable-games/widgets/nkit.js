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
// --- Part 5: the gap, and what it costs not to know the coin ---------------------------------
// The gap is Kelly's money divided by yours, S*_n / S_n. For most gamblers of Part 5 it depends
// only on the number of heads N_n, which is binomial, so its middle, its mean and its chances are
// sums over the binomial distribution. The gamblers of Part 5.2 stake differently on every toss,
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
    "Two gamblers against Kelly, on a coin at even money. You stake f on every toss. The sitter-out plays like Kelly, but sits out tosses 1, 2, 4, 8 and so on. Top, on a log scale: the gap of each, which is Kelly's money divided by theirs. Solid is the typical gap, the gap of the game in the middle, and dashed is the mean gap. Bottom: the chance that each one is ahead of Kelly, with a gap below 1. The tosses run on a log scale, up to a million.",
  n: { label: "Tosses, n", max: 1000000, value: 1000 },
  params: [P3_SLIDER, F_SLIDER(0.3, 0.9)],
  panels: [
    {
      kind: "log",
      label: "the gap",
      hline: 0,
      series: [
        { label: "you", colour: "c1", f: (n, P) => steady(n, P.f, P.p).typical },
        { label: "your mean", colour: "c1", dash: true, f: (n, P) => steady(n, P.f, P.p).logMean },
        { label: "sitter-out", colour: "c2", f: (n, P) => sitter(n, P.p).typical },
        { label: "sitter-out's mean", colour: "c2", dash: true, f: (n, P) => sitter(n, P.p).logMean },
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
    { label: "Tosses sat out so far", value: (n) => String(missesBy(n)), limit: () => "grows without limit, by 1 each time n doubles" },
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
      label: "Your mean gap",
      value: (n, P) => fmtGap(steady(n, P.f, P.p).logMean),
      limit: (P) => {
        const q = 1 - P.p;
        const c = (2 * P.p * P.p) / (1 + P.f) + (2 * q * q) / (1 - P.f);
        return isKelly(P.f, P.p) ? "stays 1" : `grows without limit, by ×${c.toFixed(4)} a toss`;
      },
    },
    {
      label: "Your chance of being ahead of Kelly",
      value: (n, P) => fmtChance(steady(n, P.f, P.p).ahead),
      limit: (P) => (isKelly(P.f, P.p) ? "stays 0" : "goes to 0"),
    },
  ],
};

// Part 5.2: a gambler who stakes f* + 0.4/k^a on toss k. The slow gambler of the page has a = 1/2,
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

SPECS["5.2"] = {
  title: "As n grows: stakes that close in on Kelly's, slowly or fast",
  note:
    "On toss k you stake Kelly's stake f* = p − q, plus 40% divided by k to the power on the slider. With the power 0.5 you are the slow gambler of the page, who adds 40%/√k, and with the power 1 the fast one, who adds 40%/k. Top: the log of the gap. The line is its mean, which is the sum of your shortfalls so far, and the band reaches one standard deviation either side. Dashed: the log of the mean gap. Bottom: the chance that you are ahead of Kelly, with a gap below 1. The tosses run on a log scale.",
  n: { label: "Tosses, n", max: N4, value: 100 },
  params: [P3_SLIDER, { key: "a", label: "The power of k in your stake", min: 0.4, max: 1.5, step: 0.05, value: 0.5, fmt: two }],
  panels: [
    {
      kind: "lin",
      label: "the log of the gap",
      hline: 0,
      band: { colour: "c1", f: (n, P) => [powerCurve(P.p, P.a).sum[n] - powerCurve(P.p, P.a).sd[n], powerCurve(P.p, P.a).sum[n] + powerCurve(P.p, P.a).sd[n]] },
      series: [
        { label: "its mean: the sum of the shortfalls", colour: "c1", f: (n, P) => powerCurve(P.p, P.a).sum[n] },
        { label: "the log of the mean gap", colour: "c3", dash: true, f: (n, P) => powerCurve(P.p, P.a).logMean[n] },
      ],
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
      label: "The shortfall of toss n",
      value: (n, P) => fmtCost(shortfall(powerStake(n, P.p, P.a), P.p)),
      limit: (P) => `goes to 0, about like 1/n to the power ${(2 * P.a).toFixed(1)}`,
    },
    {
      label: "The sum of your shortfalls: the mean of the log of the gap",
      value: (n, P) => powerCurve(P.p, P.a).sum[n].toFixed(3),
      limit: (P) =>
        settles(P)
          ? `stops at ${powerLimits(P.p, P.a).sum.toFixed(3)}`
          : P.a > 0.5 - 1e-9
            ? `grows without limit, by about ${((START5 * START5 * Math.LN10) / (8 * P.p * (1 - P.p))).toFixed(2)} each time n grows tenfold`
            : "grows without limit",
    },
    {
      label: "The standard deviation of the log of the gap",
      value: (n, P) => powerCurve(P.p, P.a).sd[n].toFixed(3),
      limit: (P) => (settles(P) ? `stops at ${powerLimits(P.p, P.a).sd.toFixed(3)}` : "grows without limit, more slowly than the mean"),
    },
    {
      label: "Your mean gap",
      value: (n, P) => fmtGap(powerCurve(P.p, P.a).logMean[n]),
      limit: (P) => (settles(P) ? `stops at ${fmtGap(powerLimits(P.p, P.a).logMean)}` : "grows without limit"),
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

// Part 5.3: you stake f on every toss, and the helper stakes h = (f + f*)/2. Toss by toss,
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
      helperLevel: ratioAtLeast(n, s.h, p, 1),
      // Your ratio is the helper's squared ratio divided by the interest, which is at least
      // e^(sure) from toss n on. So a ratio of 1 or more at some toss after n needs the helper's
      // ratio to reach e^(sure/2), and by Ville's inequality that has a chance of at most e^(-sure/2).
      everAgain: Math.min(1, Math.exp((-n * Math.min(s.iH, s.iT)) / 2)),
    };
  });
}

SPECS["5.3"] = {
  title: "As n grows: the interest, the helper and your ratio",
  note:
    "You stake f on every toss of a coin at even money, Kelly stakes f*, and the helper stakes halfway between. Top, on a log scale, in the typical game, the one with the middle number of heads: all the interest so far, the helper's ratio to Kelly squared, and your ratio to Kelly, which is the second divided by the first. Dashed: the interest that is sure to come in, however the coin lands. Bottom: the chance that your ratio to Kelly is 1 or more right after toss n, and the chance that the helper's is. Dashed: a bound on the chance that yours is ever 1 or more again after toss n. The tosses run on a log scale.",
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
      label: "chance of a ratio to Kelly of 1 or more",
      series: [
        { label: "yours", colour: "c1", f: (n, P) => helperAt(n, P.f, P.p).level.p },
        { label: "yours, ever again, at most", colour: "c1", dash: true, f: (n, P) => helperAt(n, P.f, P.p).everAgain },
        { label: "the helper's", colour: "c2", f: (n, P) => helperAt(n, P.f, P.p).helperLevel.p },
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
      label: "All the interest, in the typical game",
      value: (n, P) => fmtFactor(helperAt(n, P.f, P.p).interest),
      limit: (P) => (isKelly(P.f, P.p) ? "stays 1" : "grows without limit"),
    },
    {
      label: "Your ratio to Kelly, in the typical game",
      value: (n, P) => fmtFactor(helperAt(n, P.f, P.p).ratio),
      limit: (P) => (isKelly(P.f, P.p) ? "stays 1" : "sinks to 0"),
    },
    {
      label: "Chance that your ratio to Kelly is 1 or more",
      value: (n, P) => fmtChance(helperAt(n, P.f, P.p).level),
      limit: (P) => (isKelly(P.f, P.p) ? "stays 1" : "goes to 0"),
    },
    {
      label: "Chance that it is ever 1 or more again, after toss n, at most",
      value: (n, P) => fmtChance(chanceOf(helperAt(n, P.f, P.p).everAgain)),
      limit: (P) => (isKelly(P.f, P.p) ? "stays 1" : "goes to 0"),
    },
  ],
};

// Part 5.4: the splitter, with the true coin p and one other candidate p2. The other candidate's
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
const wrongRate = (p, p2) => p * Math.log(p / p2) + (1 - p) * Math.log((1 - p) / (1 - p2));
const onSide = (v) => (Math.abs(v) < 5e-5 ? "nothing" : pct2(Math.abs(v)) + (v > 0 ? " on heads" : " on tails"));

SPECS["5.4"] = {
  title: "As n grows: the splitter's gap closes in on 2",
  note:
    "The coin lands heads with chance p, and you know only that p is one of two candidates. You give half of your dollar to a Kelly gambler for each. Top: your gap to Kelly, who knows the coin, in the typical game, and the mean gap. Neither ever gets to the dashed line at 2. Bottom: the chance that you are level with Kelly or ahead, which happens when the other candidate's gambler holds at least as much as the right one. The tosses run on a log scale.",
  n: { label: "Tosses, n", max: N4, value: 100 },
  params: [P3_SLIDER, { key: "p2", label: "The other candidate's chance of heads", min: 0.25, max: 0.75, step: 0.01, value: 0.4, fmt: two }],
  panels: [
    {
      kind: "lin",
      label: "the gap",
      hline: 2,
      series: [
        { label: "typical", colour: "c1", f: (n, P) => Math.exp(splitterAt(n, P.p, P.p2).typical) },
        { label: "mean", colour: "c3", dash: true, f: (n, P) => Math.exp(splitterAt(n, P.p, P.p2).logMean) },
      ],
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
      label: "Your mean gap",
      value: (n, P) => fmtUnder2(splitterAt(n, P.p, P.p2).meanUnder2),
      limit: (P) => (Math.abs(P.p - P.p2) < 1e-9 ? "stays 1" : "closes in on 2, from below"),
    },
    {
      label: "The mean of the log of the gap",
      value: (n, P) => splitterAt(n, P.p, P.p2).meanLog.toFixed(3),
      limit: (P) => (Math.abs(P.p - P.p2) < 1e-9 ? "stays 0" : "closes in on log 2 = 0.693"),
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
    {
      label: "The shortfall of the other candidate's Kelly stake",
      value: (n, P) => wrongRate(P.p, P.p2).toFixed(4),
      hint: () => "how fast, in logs a toss, the money leaves the wrong gambler",
    },
  ],
};

// Part 5.5: the learner, with Laplace's rule. After h heads in n tosses the gap is (n + 1) times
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

SPECS["5.5"] = {
  title: "As n grows: the gap to the learner",
  note:
    "The learner guesses the chance of a head with Laplace's rule and stakes as if the guess were right. After h heads in n tosses, the gap to Kelly is n + 1 times the binomial chance of h heads, so it depends on the number of heads alone. Top, on a log scale: the typical gap, the mean gap, and the largest gap that any game can have after n tosses. Bottom: the chance that the gap is below 10, and the chance that it is below 1, with the learner ahead of Kelly. The tosses run on a log scale, up to 100,000.",
  n: { label: "Tosses, n", max: N5, value: 1000 },
  params: [P3_SLIDER],
  panels: [
    {
      kind: "log",
      label: "the gap",
      hline: 0,
      series: [
        { label: "typical", colour: "c1", f: (n, P) => learnerAt(n, P.p).typical },
        { label: "mean", colour: "c2", dash: true, f: (n, P) => learnerAt(n, P.p).logMean },
        { label: "largest", colour: "c3", dash: true, f: (n, P) => learnerAt(n, P.p).largest },
      ],
    },
    {
      kind: "prob",
      label: "chance",
      series: [
        { label: "gap below 10", colour: "c1", f: (n, P) => learnerAt(n, P.p).below10 },
        { label: "below 1: ahead of Kelly", colour: "c2", f: (n, P) => learnerAt(n, P.p).below1 },
      ],
    },
  ],
  tiles: [
    { label: "The typical gap", value: (n, P) => fmtGap(learnerAt(n, P.p).typical), limit: (P) => `grows without limit, like ${rootRule(0.318, P.p)}` },
    { label: "The mean gap", value: (n, P) => fmtGap(learnerAt(n, P.p).logMean), limit: (P) => `grows without limit, like ${rootRule(0.282, P.p)}` },
    { label: "The largest gap of any game", value: (n, P) => fmtGap(learnerAt(n, P.p).largest), limit: (P) => `grows without limit, like ${rootRule(0.399, P.p)}` },
    {
      label: "The mean of the log of the gap",
      value: (n, P) => learnerAt(n, P.p).meanLog.toFixed(2),
      limit: () => "grows like ½ log n: by 1.15 each time n grows tenfold",
    },
    { label: "Chance that the gap is below 10", value: (n, P) => fmtChance(chanceOf(learnerAt(n, P.p).below10)), limit: () => "goes to 0" },
    { label: "Chance that the learner is ahead of Kelly", value: (n, P) => fmtChance(chanceOf(learnerAt(n, P.p).below1)), limit: () => "goes to 0, slowly" },
  ],
};

// Part 5.6: a splitter with a list of K + 1 candidates, the coins with j/K heads for j = 0 to K.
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

SPECS["5.6"] = {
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
export const atGoal = (n, p, y) => headsAtLeast(n, Math.ceil(goalShare(n, p, y) * n - 1e-9), p);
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
const fmtShare = (v) => (v > 1 ? "more than 100%" : pct1(v));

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
      label: "The share of heads that this takes",
      value: (n, P) => fmtShare(goalShare(n, P.p, P.e * Math.LN10)),
      limit: (P) => `closes in on ${pct1(kellyLevel(P.p))}, below the coin's ${pct(P.p)}`,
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
      hint: (P) => `the floor is ${fmtTosses((P.e * Math.LN10) / growthStar(P.p))} tosses, and the rest is the overshoot`,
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
// of tosses 1 to n add up to the mean log of the gap after n tosses (Part 5.2), and divided by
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

// The hard start of Part 7.5: the money with which the best strategy is allowed exactly the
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

// Part 7.4: Kelly against the best strategy from $500, as the deadline moves away.
const kellyAllows = (n, p) => n - kellyNeeds(n, 500, p);
const cushion = (n, p) => (kellyAllows(n, p) - n * (1 - p)) / Math.sqrt(n * p * (1 - p));
const kellyShare = (p) => Math.log(2 * p) / Math.log(p / (1 - p));
SPECS["7.4"] = {
  title: "As n grows: Kelly catches up",
  note:
    "Both start with $500, the goal is $1,000, and n tosses are left. Kelly stakes p − q on every toss and plays on to the bell. Top: Kelly's chance to hold $1,000 or more when the bell rings, and the best chance. Bottom: Kelly's cushion, the tails that Kelly can stand beyond the usual number, measured in give-or-takes. The flat dashed line is 2, where the deadline counts as far away. The tosses left run on a log scale.",
  n: { label: "Tosses left, n", axis: "tosses left, n", max: N74, value: 100 },
  params: [P7_SLIDER],
  panels: [
    {
      kind: "prob",
      label: "chance",
      series: [
        { label: "Kelly", colour: "c1", f: (n, P) => kellyChance7(n, 500, P.p).p },
        { label: "the best strategy", colour: "c3", dash: true, f: (n, P) => bestChance7(n, 500, P.p).p },
      ],
    },
    { kind: "lin", label: "give-or-takes", hline: 2, series: [{ label: "Kelly's cushion", colour: "c1", f: (n, P) => cushion(n, P.p) }] },
  ],
  tiles: [
    { label: "Kelly allows", value: (n, P) => (kellyAllows(n, P.p) < 0 ? "none: not even all heads are enough" : fmtTails(kellyAllows(n, P.p))), limit: (P) => `closes in on ${pct1(kellyShare(P.p))} of the tosses` },
    { label: "The best strategy allows", value: (n, P) => fmtTails(allowance(n, 500).j), limit: () => "closes in on half of the tosses" },
    {
      label: "Kelly's cushion, in give-or-takes",
      value: (n, P) => (cushion(n, P.p) < 0 ? "−" : "") + Math.abs(cushion(n, P.p)).toFixed(1),
      limit: () => "grows like √n",
    },
    { label: "Kelly's chance", value: (n, P) => fmtPct7(kellyChance7(n, 500, P.p)), limit: () => "goes to 1" },
    { label: "The best chance", value: (n, P) => fmtPct7(bestChance7(n, 500, P.p)), limit: () => "goes to 1" },
    {
      label: "Kelly's money at the bell, in the middle game",
      value: (n, P) => fmtCashLog(Math.log(500) + logMiddle(n, 2 * P.p - 1, P.p)),
      log: (n, P) => Math.log(500) + logMiddle(n, 2 * P.p - 1, P.p),
      limit: () => "grows without limit",
    },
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
    "Solid: the largest difference between the best chance and Kelly's chance, over every amount of money that you could start with (Breiman's last theorem says that it goes to 0). Dashed: the difference from the hard start, where the best strategy is allowed exactly the usual number of tails, nq rounded. The tosses left run on a log scale.",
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

export { coinGrowth, criticalFraction, kellyFraction, growthStar, mulberry32, growthAt, kellyAtOdds, growthAtOdds, criticalAtOdds };
