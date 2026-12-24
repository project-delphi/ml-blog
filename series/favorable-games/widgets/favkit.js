// favkit.js: the maths behind the Favorable Games widgets, as pure functions.
// No DOM and no globals, so node can check every number a widget shows:
// `node series/favorable-games/widgets/check_favkit.mjs <reference.json>` compares these
// against the tested Python package (favgames), and the pytest suite runs it.

// --- randomness: a small seeded generator, so a widget's paths are reproducible ---------

export function mulberry32(seed) {
  let a = seed >>> 0;
  return function () {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// --- the even-money coin (Part 1) -----------------------------------------------------

// The growth rate mu(lam), the mean log factor of a toss that stakes lam on heads at even money.
export function coinGrowth(lam, p) {
  return p * Math.log1p(lam) + (1 - p) * Math.log1p(-lam);
}

export function kellyFraction(p) {
  return 2 * p - 1;
}

// mu* = mu(f*) = log 2 + p log p + q log q, in nats.
export function growthStar(p) {
  const q = 1 - p;
  return Math.LN2 + p * Math.log(p) + q * Math.log(q);
}

export function klBernoulli(a, b) {
  const t1 = a > 0 ? a * Math.log(a / b) : 0;
  const t2 = a < 1 ? (1 - a) * Math.log((1 - a) / (1 - b)) : 0;
  return t1 + t2;
}

// The fraction above Kelly at which growth falls to zero, found by bisection on
// u = log(1 - lam): growth is p log(2 - e^u) + q u, rising in u up to log(2q).
export function criticalFraction(p) {
  const q = 1 - p;
  const f = (u) => p * Math.log(2 - Math.exp(u)) + q * u;
  let lo = -(p * Math.LN2) / q - 1;
  let hi = Math.log(2 * q);
  for (let i = 0; i < 200; i++) {
    const mid = (lo + hi) / 2;
    if (f(mid) < 0) lo = mid;
    else hi = mid;
  }
  return -Math.expm1((lo + hi) / 2);
}

// --- any odds, and the Market's cut (Part 2's Kelly surface) ----------------------------
// Odds count the stake, as Breiman's o_j do: a winning dollar comes back as o dollars, so
// even money is o = 2 and two to one is o = 3. A cut c means the Market pays only 1/(1 + c)
// of what it owes, as in Part 1's horse race, so it divides the odds by 1 + c.

export function oddsAfterCut(o, c) {
  return o / (1 + c);
}

// The chance of heads at which a bet at odds o is fair: the edge po - 1 is zero.
export function breakEvenChance(o) {
  return 1 / o;
}

// Kelly's fraction at odds o, f* = (po - 1)/(o - 1): the edge po - 1 over the profit on a
// win, o - 1. Growth is concave in f, so when the edge is not positive the best fraction
// is 0. A positive edge needs o > 1/p >= 1, so the division is safe.
export function kellyAtOdds(p, o) {
  const edge = p * o - 1;
  return edge > 0 ? edge / (o - 1) : 0;
}

// The growth rate of staking f on heads at odds o, mu(f; p, o) = p log(1 + (o - 1) f) + q log(1 - f).
export function growthAt(f, p, o) {
  const q = 1 - p;
  return p * Math.log1p((o - 1) * f) + (q > 0 ? q * Math.log1p(-f) : 0);
}

// The growth rate at Kelly's fraction, mu* = mu(f*; p, o); 0 when f* is 0.
export function growthAtOdds(p, o) {
  const f = kellyAtOdds(p, o);
  return f === 0 ? 0 : growthAt(f, p, o);
}

// The critical fraction at odds o, f_c(p, o): the fraction above Kelly's at which growth
// falls to zero, and 0 when there is no edge, since then every positive stake shrinks the
// fortune. Bisection on u = log(1 - f), as for criticalFraction: there growth is
// p log(o - (o - 1) e^u) + q u, rising in u up to log(1 - f*), where it is mu* > 0, and
// below zero for u < -p log(o) / q. Near p = 1 the zero lies within float resolution of 1.
export function criticalAtOdds(p, o) {
  const fs = kellyAtOdds(p, o);
  if (fs === 0) return 0;
  const q = 1 - p;
  if (q <= 0) return 1;
  const g = (u) => p * Math.log(o - (o - 1) * Math.exp(u)) + q * u;
  let lo = (-p * Math.log(o)) / q - 1;
  let hi = Math.log1p(-fs);
  for (let i = 0; i < 200; i++) {
    const mid = (lo + hi) / 2;
    if (g(mid) < 0) lo = mid;
    else hi = mid;
  }
  return -Math.expm1((lo + hi) / 2);
}

// A tick step for an axis of the given span, about n steps long: 1, 2 or 5 times a power
// of ten, whichever is nearest span / n (the widget kit's rule for its own ticks).
export function niceStep(span, n = 5) {
  const raw = span / n;
  const mag = 10 ** Math.floor(Math.log10(raw));
  return [1, 2, 5, 10]
    .map((m) => m * mag)
    .reduce((best, s) => (Math.abs(s - raw) < Math.abs(best - raw) ? s : best));
}

// Axes for the Part 1 lab's growth panel at chance p. The y range follows the peak, so a
// thin edge's curve is as legible as a fat one's. The x range runs half as far again as
// the critical fraction, rounded up to a whole tick, so the fractions where growth is
// positive fill most of the panel; it stops at the f slider's top, fTop. A fair coin has
// no positive stretch, so its panel shows the first few hundredths.
export function growthAxes(p, fTop = 0.95) {
  const yMax = Math.max(1.35 * growthStar(p), 2.5e-4);
  const yMin = -1.4 * yMax;
  const want = Math.max(1.5 * criticalFraction(p), 0.04);
  const step = niceStep(want);
  const xMax = Math.min(fTop, Math.ceil(want / step - 1e-9) * step);
  const xTicks = [];
  for (let i = 0; i * step <= xMax + 1e-9; i++) xTicks.push(Number((i * step).toFixed(10)));
  const xDigits = Math.max(0, Math.ceil(-Math.log10(step) - 1e-9));
  return { xMax, yMin, yMax, xTicks, xDigits };
}

// nPaths paths of log-wealth over nSteps plays, staking lam each play; every path
// shares one stream of coin flips per path index, so moving lam keeps the same luck.
export function logWealthPaths(p, lam, nSteps, nPaths, seed) {
  const up = Math.log1p(lam);
  const down = Math.log1p(-lam);
  const paths = [];
  for (let k = 0; k < nPaths; k++) {
    const rand = mulberry32(seed + 7919 * k);
    const path = new Float64Array(nSteps + 1);
    for (let t = 1; t <= nSteps; t++) path[t] = path[t - 1] + (rand() < p ? up : down);
    paths.push(path);
  }
  return paths;
}

// How many heads each of logWealthPaths' gamblers throws, from the same streams.
export function headCounts(p, nSteps, nPaths, seed) {
  const heads = new Int32Array(nPaths);
  for (let k = 0; k < nPaths; k++) {
    const rand = mulberry32(seed + 7919 * k);
    for (let t = 1; t <= nSteps; t++) if (rand() < p) heads[k]++;
  }
  return heads;
}

// Everything the Part 1 lab shows for one setting of its two sliders.
export function labSummary(p, f, nPaths = 100, nSteps = 500, seed = 1961) {
  const paths = logWealthPaths(p, f, nSteps, nPaths, seed);
  // Rank by heads, ties by gambler number. At any f > 0 more heads means a bigger
  // fortune, so this is the ranking by fortune; but gamblers with equal heads hold equal
  // fortunes, and ranking those by their summed logs would let rounding pick a different
  // one at each f. Ranking by heads keeps one median gambler at every f, as Part 1 says.
  const heads = headCounts(p, nSteps, nPaths, seed);
  const order = paths.map((x, k) => k).sort((a, b) => heads[a] - heads[b] || a - b);
  const finals = order.map((k) => paths[k][nSteps]);
  // The median gambler is a real gambler: the 50th of 100 from the bottom. Averaging
  // the 50th and 51st would report a fortune nobody holds, since a fortune moves in
  // jumps of (1 + f)/(1 - f) per extra head.
  const mid = Math.floor((nPaths - 1) / 2);
  return {
    paths,
    medianPath: order[mid],
    growth: coinGrowth(f, p),
    kelly: kellyFraction(p),
    critical: criticalFraction(p),
    medianLog: finals[mid], // natural log of the median gambler's final fortune
    meanLog: nSteps * Math.log1p(f * (2 * p - 1)), // log of the expected final fortune
    belowStart: finals.filter((v) => v < -1e-12).length,
  };
}

// A fortune multiple from its natural log: "×23,600" when ordinary, "×3.3 × 10⁸" when not.
// Two significant figures, never a bare power of ten: rounding 3.3 × 10⁸ to "10⁹" would
// show a reader who works out (1.04)^500 by hand a number three times too big.
export function fmtMultiple(logValue) {
  const d = logValue / Math.LN10;
  if (Math.abs(d) < 6) {
    const v = Math.exp(logValue);
    return "×" + (v >= 100 ? Math.round(v).toLocaleString("en-US") : String(Number(v.toPrecision(2))));
  }
  let e = Math.floor(d);
  let mant = Math.pow(10, d - e).toFixed(1);
  if (mant === "10.0") {
    mant = "1.0";
    e += 1;
  }
  const sup = { "-": "⁻", 0: "⁰", 1: "¹", 2: "²", 3: "³", 4: "⁴", 5: "⁵", 6: "⁶", 7: "⁷", 8: "⁸", 9: "⁹" };
  // no-break spaces keep the number on one line inside a narrow tile
  return "×" + mant + " × 10" + String(e).split("").map((c) => sup[c]).join("");
}

// --- two crowds whose mean escapes (Part 3) -------------------------------------------------
// A crowd of 1,000 gamblers stands in a line, those whose run lasts longest at the front.
//   "allin"     bets everything on every toss of the 60% coin. The value is the ratio to
//               Kelly's money: (5/3)^n while every toss lands heads, and 0 from the first
//               tail on.
//   "doubling"  doubles the bet on a fair coin until the first win. The value is the dollars
//               ahead: 1 - 2^n while every toss loses, and 1 from the first win on.
// A run lasts n tosses with chance stay^n, so after n tosses the first 1000 stay^n gamblers
// are still in theirs. `mean` is the mean of the line after every toss.
const CROWDS = {
  allin: { stay: 0.6, during: (n) => Math.pow(5 / 3, n), after: 0, mean: 1 },
  doubling: { stay: 0.5, during: (n) => 1 - Math.pow(2, n), after: 1, mean: 0 },
};
export const CROWD = 1000;

// The line after n tosses as two blocks, each with its ends as shares of the line and the
// value of everybody in it. Width times value, added up, is the mean.
export function crowdBlocks(kind, n) {
  const c = CROWDS[kind];
  const width = Math.pow(c.stay, n);
  return [
    { from: 0, to: width, value: c.during(n) },
    { from: width, to: 1, value: c.after },
  ];
}

// What gambler number g, counted from the front, holds after n tosses. The half keeps the
// rounding of 1000 * 0.6^3 = 215.99... from passing over number 216.
export function crowdValue(kind, n, g) {
  const c = CROWDS[kind];
  return (g - 0.5) / CROWD < Math.pow(c.stay, n) ? c.during(n) : c.after;
}

export function crowdMean(kind) {
  return CROWDS[kind].mean;
}

// Where every gambler of the crowd ends up, with probability 1.
export function crowdLongRun(kind) {
  return CROWDS[kind].after;
}

// What gambler number g holds after 0, 1, ..., last tosses.
export function crowdPath(kind, g, last) {
  return Array.from({ length: last + 1 }, (_, n) => crowdValue(kind, n, g));
}

// A value as the lab prints it: a ratio with four digits, or dollars with a sign.
export function crowdLabel(kind, v) {
  if (kind === "doubling") return v === 0 ? "$0" : (v > 0 ? "+$" : "−$") + Math.abs(v).toLocaleString("en-US");
  return Number.isInteger(v) ? String(v) : v.toPrecision(4);
}

// The lab's four tiles at one setting, as the reader sees them.
export function crowdTiles(kind, n, g) {
  const label = (v) => crowdLabel(kind, v);
  return {
    mean: label(crowdMean(kind)),
    mine: label(crowdValue(kind, n, g)),
    end: label(crowdLongRun(kind)),
    longRun: label(crowdLongRun(kind)),
  };
}

// --- buy low, sell high (Part 4) -------------------------------------------------------------
// A rival stakes 30% on every toss of the 60% coin, where Kelly stakes 20%. One head
// multiplies the rival's ratio to Kelly by 1.3/1.2 and one tail by 0.7/0.8, so after k tosses
// with h heads the log of that ratio is h u + (k - h) d.
// A trader stakes what Kelly stakes until the rival's ratio is at or below a, copies the
// rival until it is at or above b, and starts again. Each trip from a or less to b or more is
// a climb. It multiplies the trader's ratio by at least b/a, so the chance of m climbs or
// more is at most (a/b)^m.
export const TRADER_LEVELS = { "0.5 to 1": [0.5, 1], "0.8 to 1": [0.8, 1], "0.5 to 2": [0.5, 2] };
export const RIVALS = 200;
export const TRADER_TOSSES = 2000;
export const MOST_CLIMBS = 8; // the bars show 1 to 8 climbs

export function ratioSteps(f, p = 0.6) {
  const q = 1 - p;
  return { u: Math.log((1 + f) / (2 * p)), d: f < 1 ? Math.log((1 - f) / (2 * q)) : -Infinity };
}
const RIVAL = ratioSteps(0.3);

// The log of a rival's ratio to Kelly after 0, 1, ..., N tosses. Every rival has their own
// luck, from a seed, so the same number always shows the same gambler.
export function rivalPath(rival, N = TRADER_TOSSES) {
  const rand = mulberry32(1961 + 7919 * rival);
  const path = new Float64Array(N + 1);
  let h = 0;
  for (let k = 1; k <= N; k++) {
    if (rand() < 0.6) h++;
    path[k] = h * RIVAL.u + (k - h) * RIVAL.d;
  }
  return path;
}

// The trader who follows that path: the log of the trader's ratio after every toss, the
// climbs as [first toss, last toss], and where an unfinished copy began (-1 if none).
export function traderRun(path, a, b) {
  const la = Math.log(a) + 1e-12;
  const lb = Math.log(b) - 1e-12;
  const trader = new Float64Array(path.length);
  const climbs = [];
  let start = path[0] <= la ? 0 : -1;
  for (let k = 1; k < path.length; k++) {
    trader[k] = trader[k - 1] + (start >= 0 ? path[k] - path[k - 1] : 0);
    if (start >= 0 && path[k] >= lb) {
      climbs.push([start, k]);
      start = -1;
    } else if (start < 0 && path[k] <= la) {
      start = k;
    }
  }
  return { trader, climbs, open: start };
}

// The exact chances of at least 0, 1, ..., K climbs within N tosses. A rival's ratio depends
// only on how many tosses were heads, so it is enough to follow the chance of every
// (heads, copying or not, climbs so far): no random numbers.
export function climbChances(a, b, N = TRADER_TOSSES, K = MOST_CLIMBS) {
  const la = Math.log(a) + 1e-12;
  const lb = Math.log(b) - 1e-12;
  const side = K + 1;
  // two layers per count of climbs: 2m waiting, 2m + 1 copying; K means K or more
  let now = Array.from({ length: 2 * side }, () => new Float64Array(N + 2));
  let next = Array.from({ length: 2 * side }, () => new Float64Array(N + 2));
  now[0 <= la ? 1 : 0][0] = 1;
  for (let k = 1; k <= N; k++) {
    // after k tosses the ratio is at or below a for h <= hLow, and at or above b for h >= hHigh
    const hLow = Math.floor((la - k * RIVAL.d) / (RIVAL.u - RIVAL.d));
    const hHigh = Math.ceil((lb - k * RIVAL.d) / (RIVAL.u - RIVAL.d));
    for (let s = 0; s < 2 * side; s++) {
      const from = now[s];
      const to = next[s];
      to[0] = 0.4 * from[0];
      for (let h = 1; h <= k; h++) to[h] = 0.6 * from[h - 1] + 0.4 * from[h];
    }
    for (let m = K; m >= 0; m--) {
      const waiting = next[2 * m];
      const copying = next[2 * m + 1];
      const up = next[2 * Math.min(m + 1, K)];
      for (let h = Math.max(0, hHigh); h <= k; h++) {
        up[h] += copying[h];
        copying[h] = 0;
      }
      for (let h = 0; h <= Math.min(k, hLow); h++) {
        copying[h] += waiting[h];
        waiting[h] = 0;
      }
    }
    [now, next] = [next, now];
  }
  const atLeast = new Float64Array(side);
  let total = 0;
  for (let m = K; m >= 0; m--) {
    for (let h = 0; h <= N; h++) total += now[2 * m][h] + now[2 * m + 1][h];
    atLeast[m] = total;
  }
  return atLeast;
}

const percent = (x) => (x > 0.99995 ? "100%" : `${(100 * x).toFixed(1)}%`);

// Everything the lab shows for one rival and one pair of levels.
export function traderLab(levels, rival, chances) {
  const [a, b] = TRADER_LEVELS[levels];
  const path = rivalPath(rival);
  const run = traderRun(path, a, b);
  const m = run.climbs.length;
  const after = m ? Math.exp(run.trader[run.climbs[m - 1][1]]) : 1;
  return {
    path,
    ...run,
    tiles: {
      climbs: String(m),
      after: !m ? "none yet" : after < 10 ? after.toFixed(2) : after.toFixed(1),
      chance: percent(chances[Math.min(m, MOST_CLIMBS)]),
      bound: percent(Math.pow(a / b, Math.min(m, MOST_CLIMBS))),
    },
  };
}

// --- two learners against Kelly (Part 5) --------------------------------------------------
// Both learners split the fortune by their beliefs, as Kelly would if the beliefs were the
// truth, so each toss multiplies the fortune by 2 x (the chance the learner gave the
// outcome). Over n tosses those chances multiply (the chain rule) to the chance the learner
// gave the whole run, so Kelly's lead S*_n / S_n is the run's true chance divided by the
// learner's. Both depend on the run only through its head count h.
//   plug-in learner (Laplace's rule, backing tails when tails looks likelier): its chance
//     of a run with h heads in n tosses is h! (n - h)! / (n + 1)!, so the lead is
//     (n + 1) C(n, h) p^h q^(n - h) = (n + 1) x P(h heads in n tosses).
//   two-coin learner (knows the coin is p:q or q:p, starts at 50:50, updates by Bayes'
//     rule): its chance is (p^h q^t + q^h p^t) / 2, so the lead is 2 / (1 + (q/p)^(h - t)).
// Leads are natural logs throughout.

const LOG_FACT_SMALL = (() => {
  const t = new Float64Array(256);
  for (let k = 1; k < 256; k++) t[k] = t[k - 1] + Math.log(k);
  return t;
})();

// log k!, from a table below 256 and Stirling's series above (error far below 1e-12).
export function logFactorial(k) {
  if (k < 256) return LOG_FACT_SMALL[k];
  const x2 = k * k;
  return k * Math.log(k) - k + 0.5 * Math.log(2 * Math.PI * k) + 1 / (12 * k) - 1 / (360 * k * x2) + 1 / (1260 * k * x2 * x2);
}

export function logBinomPmf(n, h, p) {
  return logFactorial(n) - logFactorial(h) - logFactorial(n - h) + h * Math.log(p) + (n - h) * Math.log1p(-p);
}

// log(1 + e^x) without overflow
function log1pExp(x) {
  return x > 0 ? x + Math.log1p(Math.exp(-x)) : Math.log1p(Math.exp(x));
}

export function plugInLogLead(n, h, p) {
  return Math.log(n + 1) + logBinomPmf(n, h, p);
}

export function twoCoinLogLead(n, h, p) {
  return Math.LN2 - log1pExp((2 * h - n) * Math.log((1 - p) / p));
}

// Each learner's chance of heads on the next toss, after h heads in k tosses.
export function plugInBelief(k, h) {
  return (h + 1) / (k + 2);
}
export function twoCoinBelief(k, h, p) {
  const w = 1 / (1 + Math.exp((2 * h - k) * Math.log((1 - p) / p))); // weight on the p:q coin
  return p * w + (1 - p) * (1 - w);
}

// The head counts worth summing over after n tosses: all of them when n is small, else
// the mean +- 12 standard deviations, outside which the chances total under 1e-30.
function headWindow(n, p) {
  const sd = Math.sqrt(n * p * (1 - p));
  if (n <= 400) return [0, n];
  return [Math.max(0, Math.floor(n * p - 12 * sd)), Math.min(n, Math.ceil(n * p + 12 * sd))];
}

// Average of f(h) over the head count after n tosses, exactly up to the window.
function averageOverHeads(n, p, f, full = false) {
  const [lo, hi] = full ? [0, n] : headWindow(n, p);
  let s = 0;
  let w = 0;
  for (let h = lo; h <= hi; h++) {
    const b = Math.exp(logBinomPmf(n, h, p));
    s += b * f(h);
    w += b;
  }
  return s / w;
}

// Kelly's average log lead after n tosses, which is also the learner's average summed
// shortfall: log(n + 1) minus the entropy of the head count, for the plug-in learner.
export function averageLogLead(learner, n, p) {
  const f = learner === "plugin" ? (h) => plugInLogLead(n, h, p) : (h) => twoCoinLogLead(n, h, p);
  return averageOverHeads(n, p, f);
}

// The learner's average shortfall on toss k: the average, over the head count after the
// first k - 1 tosses, of KL(p || the learner's belief). Summed over the window for the
// plug-in learner; over every head count for the two-coin learner, whose shortfall lives in
// the rare runs where tails have led.
export function averageShortfall(learner, k, p) {
  const n = k - 1;
  if (learner === "plugin") return averageOverHeads(n, p, (h) => klBernoulli(p, plugInBelief(n, h)));
  return averageOverHeads(n, p, (h) => twoCoinShortfall(n, h, p), true);
}

// KL(p || two-coin belief), accurate when the belief is within a hair of p: the belief
// is p - (p - q)(1 - w), and 1 - w is computed in logs.
function twoCoinShortfall(n, h, p) {
  const q = 1 - p;
  const x = (2 * h - n) * Math.log(q / p);
  const oneMinusW = Math.exp(x - log1pExp(x)); // (q/p)^(h-t) / (1 + (q/p)^(h-t))
  const gap = (p - q) * oneMinusW; // p minus the belief
  if (gap < 1e-6) return (gap * gap) / (2 * p * q); // second order, relative error < 1e-5
  return klBernoulli(p, p - gap);
}

// Median of exp(log lead) over the head count after n tosses.
export function medianLead(learner, n, p) {
  const [lo, hi] = headWindow(n, p);
  const rows = [];
  let total = 0;
  for (let h = lo; h <= hi; h++) {
    const b = Math.exp(logBinomPmf(n, h, p));
    rows.push([learner === "plugin" ? plugInLogLead(n, h, p) : twoCoinLogLead(n, h, p), b]);
    total += b;
  }
  rows.sort((a, b) => a[0] - b[0]);
  let c = 0;
  for (const [v, b] of rows) {
    c += b;
    if (c >= total / 2) return Math.exp(v);
  }
  return Math.exp(rows[rows.length - 1][0]);
}

// The most Kelly can lead the plug-in learner by after n tosses: n + 1 times the chance of
// the likeliest head count.
export function maxPlugInLead(n, p) {
  const mode = Math.min(n, Math.floor((n + 1) * p));
  let best = -Infinity;
  for (let h = Math.max(0, mode - 1); h <= Math.min(n, mode + 1); h++) best = Math.max(best, plugInLogLead(n, h, p));
  return Math.exp(best);
}

// The tosses the lab plots: every toss to 20, then about 40 points per factor of 10.
export function tossGrid(N) {
  const g = [];
  for (let n = 1; n <= Math.min(20, N); n++) g.push(n);
  let x = Math.log10(20);
  while (true) {
    x += 1 / 40;
    const n = Math.round(10 ** x);
    if (n > N) break;
    if (n > g[g.length - 1]) g.push(n);
  }
  if (g[g.length - 1] !== N) g.push(N);
  return g;
}

// Head counts at the grid tosses for nRuns seeded runs: run i uses one stream, so both
// learners face the same tosses, and moving p keeps the same luck.
export function headCountRuns(grid, nRuns, seed, p) {
  const N = grid[grid.length - 1];
  const runs = [];
  for (let i = 0; i < nRuns; i++) {
    const rand = mulberry32(seed + 7919 * i);
    const counts = new Int32Array(grid.length);
    let h = 0;
    let j = 0;
    for (let n = 1; n <= N; n++) {
      if (rand() < p) h++;
      if (n === grid[j]) counts[j++] = h;
    }
    runs.push(counts);
  }
  return runs;
}

// The lab's controls: the coin's chance of heads, and the toss the tiles are read at.
export const LEARNER_PS = Array.from({ length: 40 }, (_, i) => Math.round(51 + i) / 100);
export const READ_TOSSES = [10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000, 50000, 100000];

// A lead for a tile: two significant figures below 10, whole numbers above.
export function fmtLead(x) {
  return x < 9.5 ? x.toPrecision(2) : Math.round(x).toLocaleString("en-US");
}

// The tiles for one p, read at toss n.
export function learnerTiles(p, n) {
  return {
    plugin: fmtLead(medianLead("plugin", n, p)),
    twocoin: fmtLead(medianLead("twocoin", n, p)),
    sumPlugin: averageLogLead("plugin", n, p).toFixed(2),
    sumTwocoin: averageLogLead("twocoin", n, p).toFixed(2),
  };
}

// Everything the Part 5 lab draws for one p: six games over the grid of tosses, the exact
// median lead (the thick curves of the upper panel), the exact mean of the log of the lead
// (the sum of the shortfalls, in the lower panel), and the largest possible lead over the
// learner. The post calls "plugin" the learner and "twocoin" the splitter. Leads are natural
// logs.
export function learnerLab(p, { N = 100000, nRuns = 6, seed = 1961 } = {}) {
  // the read tosses join the grid, so the thick curves pass through the tiles
  const grid = [...new Set([...tossGrid(N), ...READ_TOSSES.filter((n) => n <= N)])].sort((a, b) => a - b);
  const runs = headCountRuns(grid, nRuns, seed, p);
  const lead = (learner, n, h) => (learner === "plugin" ? plugInLogLead(n, h, p) : twoCoinLogLead(n, h, p));
  const paths = {};
  const average = {};
  const median = {};
  for (const learner of ["plugin", "twocoin"]) {
    paths[learner] = runs.map((counts) => grid.map((n, j) => lead(learner, n, counts[j])));
    average[learner] = grid.map((n) => averageLogLead(learner, n, p));
    // the lab's thick curves: the median lead, which the tiles read off at one toss
    median[learner] = grid.map((n) => Math.log(medianLead(learner, n, p)));
  }
  const maxLead = grid.map((n) => Math.log(maxPlugInLead(n, p)));
  return { grid, paths, average, median, maxLead };
}

// --- the race (Part 6)------------------------------------------------------------------

// The lab's stakes for the gambler who never changes it: 10% to 30%. Outside that range the
// bill for $1 trillion leaves the picture.
export const RACE_STAKES = Array.from({ length: 21 }, (_, i) => Math.round(10 + i) / 100);

// A gambler on a coin with chance p of heads, as raceBill wants them: the log of the money
// after h heads and t tails from $1, and the shortfall of the stake they choose next. `who` is
// "kelly", "fixed" (always stakes `stake` on heads), "plugin" (Part 5's learner) or "twocoin"
// (Part 5's splitter).
export function raceBettor(who, stake = 0, p = 0.6) {
  const up = Math.log(2 * p);
  const down = Math.log(2 * (1 - p));
  const kelly = (h, t) => up * h + down * t;
  if (who === "kelly") return { climb: kelly, short: () => 0 };
  if (who === "fixed") {
    const win = Math.log1p(stake);
    const lose = Math.log1p(-stake);
    const s = growthStar(p) - (p * win + (1 - p) * lose);
    return { climb: (h, t) => win * h + lose * t, short: () => s };
  }
  if (who === "plugin")
    return {
      climb: (h, t) => kelly(h, t) - plugInLogLead(h + t, h, p),
      short: (h, t) => klBernoulli(p, plugInBelief(h + t, h)),
    };
  if (who === "twocoin")
    return {
      climb: (h, t) => kelly(h, t) - twoCoinLogLead(h + t, h, p),
      short: (h, t) => twoCoinShortfall(h + t, h, p),
    };
  throw new Error(`no such gambler: ${who}`);
}

// The bill of a race that climbs y (the log of the goal, from $1): the mean number of tosses,
// and its two avoidable items, the way past the goal and the shortfalls, both in tosses. The
// same sums as favgames.race.race: the chance of each head count is spread toss by toss. The
// climb is convex in the head count, so whoever has arrived sits at one of the two ends.
export function raceBill({ climb, short }, y, { p = 0.6, tol = 1e-10 } = {}) {
  const q = 1 - p;
  let racing = new Float64Array(64); // racing[i]: chance of lo + i heads, goal not yet reached
  racing[0] = 1;
  let lo = 0;
  let hi = 0;
  let tosses = 0;
  let past = 0;
  let shortfalls = 0;
  const home = (h, n) => {
    const over = climb(h, n - h) - y;
    if (over < 0) return false;
    past += racing[h - lo] * over;
    racing[h - lo] = 0;
    return true;
  };
  for (let n = 0; ; ) {
    let left = 0;
    for (let h = lo; h <= hi; h++) {
      left += racing[h - lo];
      shortfalls += racing[h - lo] * short(h, n - h);
    }
    if (left < tol) break;
    tosses += left;
    n += 1;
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
    let h = hi;
    while (h >= lo && home(h, n)) h -= 1;
    h = lo;
    while (h <= hi && home(h, n)) h += 1;
    while (hi > lo && racing[hi - lo] <= 1e-20) hi -= 1;
    let drop = 0;
    while (drop < hi - lo && racing[drop] <= 1e-20) drop += 1;
    if (drop > 0) {
      racing.copyWithin(0, drop, hi - lo + 1);
      lo += drop;
    }
  }
  const speed = growthStar(p);
  return { tosses, past: past / speed, short: shortfalls / speed };
}

// The fewest tosses that any strategy needs on average, from $1 to the goal.
export function raceFloor(goal, p = 0.6) {
  return Math.log(goal) / growthStar(p);
}

// The goals on the lab's slider: $10 to $1 trillion, ten a decade, all round numbers.
export const RACE_GOALS = [
  ...Array.from({ length: 11 }, (_, e) => [1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 8].map((m) => Number((m * 10 ** (e + 1)).toPrecision(3)))).flat(),
  1e12,
];

// "$1,000,000", "$2.5 billion": every goal on the slider has at most two significant figures.
export function fmtGoal(dollars) {
  const d = Number(dollars.toPrecision(2));
  if (d <= 1e6) return "$" + d.toLocaleString("en-US");
  const [unit, name] = d < 1e9 ? [1e6, "million"] : d < 1e12 ? [1e9, "billion"] : [1e12, "trillion"];
  return `$${Number((d / unit).toPrecision(2))} ${name}`;
}

// --- the staircase and the tents (Part 7) -------------------------------------------------

export function binomial(n, k) {
  let c = 1;
  for (let i = 1; i <= k; i++) c = (c * (n - k + i)) / i;
  return Math.round(c);
}

// phi_n at x = k / 2^n for k = 0..2^n: the sum of the k most likely n-toss paths.
export function staircase(p, n) {
  const q = 1 - p;
  const out = [0];
  let total = 0;
  for (let j = 0; j <= n; j++) {
    const prob = Math.pow(p, n - j) * Math.pow(q, j);
    const mult = binomial(n, j);
    for (let m = 0; m < mult; m++) {
      total += prob;
      out.push(total);
    }
  }
  out[out.length - 1] = 1; // the last step is the whole probability, exactly
  return out;
}

export function phi(p, n, x) {
  if (x >= 1) return 1;
  return staircase(p, n)[Math.floor(x * 2 ** n + 1e-12)];
}

// Endpoints 0 = e_0 < ... < e_{n+1} = 1 of the binomial intervals I^(n).
export function binomialEndpoints(n) {
  const e = [0];
  for (let k = 0; k <= n; k++) e.push(e[e.length - 1] + binomial(n, k) / 2 ** n);
  e[e.length - 1] = 1;
  return e;
}

// Breiman's z_{n+1}: the side of the 45-degree triangle on the I^(n) interval holding x.
export function tent(n, x) {
  if (x >= 1) return 0;
  const e = binomialEndpoints(n);
  for (let k = 0; k + 1 < e.length; k++) {
    if (x >= e[k] && x <= e[k + 1]) return Math.min(x - e[k], e[k + 1] - x);
  }
  return 0;
}

// phi*_n(x): the chance Kelly (stake p - q every play) reaches 1 within n plays.
export function phiStar(p, n, x) {
  if (x >= 1) return 1;
  if (x <= 0) return 0;
  const q = 1 - p;
  const a = Math.log(2 * p);
  const b = Math.log(2 * q);
  let total = 0;
  for (let h = 0; h <= n; h++) {
    if (Math.log(x) + h * a + (n - h) * b >= -1e-12) {
      total += binomial(n, h) * Math.pow(p, h) * Math.pow(q, n - h);
    }
  }
  return total;
}

// sup_x [phi_n(x) - phi*_n(x)]: both are right-continuous staircases, so check their
// merged breakpoints.
export function supGap(p, n) {
  const q = 1 - p;
  const pts = [];
  for (let k = 0; k < 2 ** n; k++) pts.push(k / 2 ** n);
  for (let h = 0; h <= n; h++) {
    const b = Math.exp(-(h * Math.log(2 * p) + (n - h) * Math.log(2 * q)));
    if (b < 1) pts.push(b);
  }
  const st = staircase(p, n);
  let gap = 0;
  for (const b of pts) {
    const phiN = st[Math.floor(b * 2 ** n + 1e-12)];
    gap = Math.max(gap, phiN - phiStar(p, n, b));
  }
  return gap;
}

// --- Part 7's lab: a goal of $1,000 and a few tosses left ------------------------------------

export const DEADLINE = { goal: 1000, moneyStep: 25, betStep: 0.5, maxTosses: 5 };

// The best chance with n tosses left and this many dollars.
export function bestChance(p, n, money, goal = DEADLINE.goal) {
  if (money >= goal) return 1;
  return staircase(p, n)[Math.floor((money * 2 ** n) / goal)];
}

// The chance if you bet this much now, and play as well as possible afterwards.
export function chanceAfterBet(p, n, money, bet, goal = DEADLINE.goal) {
  return p * bestChance(p, n - 1, money + bet, goal) + (1 - p) * bestChance(p, n - 1, money - bet, goal);
}

// The most that it makes sense to bet: all you have, or all you need.
export function mostToBet(money, goal = DEADLINE.goal) {
  return Math.max(0, Math.min(money, goal - money));
}

// Breiman's bet: the distance to the nearest stepping stone of the next row.
export function stoneBet(n, money, goal = DEADLINE.goal) {
  return goal * tent(n - 1, money / goal);
}

// Money that is paid is in whole cents. A lab that plays Breiman's bet has to round it: a bet that
// is off by a hair leaves $499.99999999999994, and that buys no ticket.
export const cents = (x) => Math.round(100 * x) / 100;

// All the best bets, in steps of 50 cents, as ranges [from, to].
export function bestBets(p, n, money, goal = DEADLINE.goal) {
  const top = bestChance(p, n, money, goal);
  const out = [];
  for (let i = 0; i * DEADLINE.betStep <= mostToBet(money, goal); i++) {
    const bet = i * DEADLINE.betStep;
    if (chanceAfterBet(p, n, money, bet, goal) < top - 1e-9) continue;
    const last = out[out.length - 1];
    if (last && last[1] === bet - DEADLINE.betStep) last[1] = bet;
    else out.push([bet, bet]);
  }
  return out;
}

// Dollars, with cents only where they are needed.
export function fmtDollars(x) {
  const whole = Math.abs(x - Math.round(x)) < 1e-9;
  const digits = { minimumFractionDigits: whole ? 0 : 2, maximumFractionDigits: whole ? 0 : 2 };
  return `$${x.toLocaleString("en-US", digits)}`;
}

// What the lab's tiles show.
export function deadlineTiles(p, n, money, goal = DEADLINE.goal) {
  const percent = (c) => `${(100 * c).toFixed(1)}%`;
  const tickets = Math.min(2 ** n, Math.floor((money * 2 ** n) / goal));
  return {
    tickets: `${tickets} of ${2 ** n}`,
    best: percent(bestChance(p, n, money, goal)),
    rule: fmtDollars(stoneBet(n, money, goal)),
  };
}

// --- boosted trees bet on electricity (Part 8's lab) -----------------------------------------
// The numbers come from elec-lab.json, written by python/favgames/runs/elec_bets.py. For every
// number of trees and every share of the full bet it has the growth rate per bet, how often the
// averaged forecast was right, and what every week adds to the log of your money.
export function elecBet(data, treesAt, shareAt) {
  const growth = data.growth[treesAt][shareAt];
  const path = [0]; // the log of your money after 0, 1, 2, ... weeks, from $1
  for (const step of data.weeks[treesAt][shareAt]) path.push(path[path.length - 1] + step);
  return {
    growth,
    path,
    right: data.right[treesAt][shareAt],
    logLoss: data.market.log_loss - growth,
    end: growth * data.bets, // after the last bet, a little later than the last whole week
  };
}

// A fortune that began with $1, from its log: "$1", "$22", "$3.9 × 10³⁶⁷".
export function fmtFortune(logValue) {
  return "$" + fmtMultiple(logValue).slice(1);
}

export function elecTiles(data, treesAt, shareAt) {
  const bet = elecBet(data, treesAt, shareAt);
  const sign = bet.growth > 5e-5 ? "+" : bet.growth < -5e-5 ? "−" : "";
  return {
    right: `${(100 * bet.right).toFixed(1)}%`,
    loss: bet.logLoss.toFixed(4),
    growth: sign + Math.abs(bet.growth).toFixed(4),
    end: fmtFortune(bet.end),
  };
}

// The part of a broken line that lies between two heights, up to the place where it first leaves them.
export function untilItLeaves(points, low, high) {
  const inside = [];
  for (let i = 0; i < points.length; i++) {
    const [x, y] = points[i];
    if (y >= low && y <= high) {
      inside.push([x, y]);
      continue;
    }
    if (i > 0) {
      const [x0, y0] = points[i - 1], edge = y < low ? low : high;
      inside.push([x0 + ((x - x0) * (edge - y0)) / (y - y0), edge]);
    }
    break;
  }
  return inside;
}

// --- the stock market as a game (Part 9's lab) --------------------------------------------------
// sp500-lab.json holds two numbers for every trading day: what stocks brought more than the
// savings account (extra, in units of 1e-5) and the interest of that day (bill, in units of 1e-7).
// python/favgames/runs/sp500_days.py writes it. A year has 252 trading days.
export function sp500Read(raw) {
  const extra = raw.extra.map((v) => v / 1e5), bill = raw.bill.map((v) => v / 1e7);
  // Twice as wild, half the stake: the weight of a day is 1 divided by the usual move of the 21
  // days before it, and the weights have the mean 1. The first 21 days have no past and weight 0.
  const LOOK_BACK = 21, weight = extra.map(() => 0);
  let total = 0;
  for (let i = LOOK_BACK; i < extra.length; i++) {
    const month = extra.slice(i - LOOK_BACK, i);
    const mean = month.reduce((a, b) => a + b, 0) / LOOK_BACK;
    weight[i] = 1 / Math.sqrt(month.reduce((a, b) => a + (b - mean) ** 2, 0) / (LOOK_BACK - 1));
    total += weight[i];
  }
  const scale = (extra.length - LOOK_BACK) / total;
  return {
    extra, bill,
    weight: weight.map((w) => w * scale),
    years: raw.year_starts.map((_, i) => raw.first_year + i),
    starts: raw.year_starts,
    stakes: raw.stakes,
  };
}

// The days from the beginning of one year to the end of another: [first day, day after the last].
export function sp500Range(market, from, to) {
  const after = market.starts[to - market.years[0] + 1];
  return [market.starts[from - market.years[0]], after === undefined ? market.extra.length : after];
}

// Play these years with $1. The path holds the log of your money after every fifth day.
export function sp500Play(market, { from, to, stake, follow = false }) {
  const [first, end] = sp500Range(market, from, to);
  const path = [[0, 0]];
  let log = 0, high = 0, deepest = 0, broke = null;
  for (let i = first; i < end; i++) {
    const factor = 1 + market.bill[i] + (follow ? stake * market.weight[i] : stake) * market.extra[i];
    if (factor <= 0) {
      broke = market.years[market.starts.filter((s) => s <= i).length - 1];
      log = deepest = -Infinity;
      path.push([i - first + 1, log]);
      break;
    }
    log += Math.log(factor);
    high = Math.max(high, log);
    deepest = Math.min(deepest, log - high);
    if ((i - first + 1) % 5 === 0 || i === end - 1) path.push([i - first + 1, log]);
  }
  return { path, days: end - first, log, growth: (252 * log) / (end - first), fall: 1 - Math.exp(deepest), broke };
}

// The growth rate per year of every stake in these years, and where the largest one stands.
export function sp500Hill(market, { from, to, follow = false }) {
  const [first, end] = sp500Range(market, from, to);
  const rates = market.stakes.map((stake) => {
    let log = 0;
    for (let i = first; i < end; i++) {
      const factor = 1 + market.bill[i] + (follow ? stake * market.weight[i] : stake) * market.extra[i];
      if (factor <= 0) return -Infinity;
      log += Math.log(factor);
    }
    return (252 * log) / (end - first);
  });
  return { rates, top: rates.indexOf(Math.max(...rates)) };
}

// "$12,345", "$161", "$30.47", "$0.15", "$0.00073"
export function fmtMoney(x) {
  if (x >= 100) return "$" + Math.round(x).toLocaleString("en-US");
  if (x >= 0.1) return "$" + x.toFixed(2);
  if (x < 1e-7) return "next to nothing";
  return "$" + x.toFixed(Math.ceil(-Math.log10(x)) + 1);
}

export function sp500Tiles(market, you, hill) {
  const percent = (v) => `${Math.round(100 * v)}%`;
  const best = market.stakes[hill.top];
  return {
    dollar: you.broke ? "nothing: you are broke" : fmtMoney(Math.exp(you.log)),
    growth: you.broke ? "–" : (you.growth < -5e-4 ? "−" : "+") + Math.abs(you.growth).toFixed(3),
    fall: you.fall > 0.995 && you.fall < 1 ? ">99%" : percent(you.fall),
    best: hill.top === market.stakes.length - 1 ? `${percent(best)} or more` : percent(best),
  };
}

// --- 18 years with options (Part 10's lab) ------------------------------------------------------
// leaps-lab.json holds 12 games. "1-100" buys in January, with a strike of 100% of the fund's price.
// Every game has one row for each year: what $1 became in the option, in stocks and in the savings
// account. python/favgames/runs/leaps_years.py writes it.
export function leapsGame(lab, month, strike) {
  const rows = lab.games[`${month}-${strike}`];
  return { rows, years: rows.map((_, i) => lab.first + i) };
}

// Once a year the share goes into the option, and the rest into "savings" or "stocks". The path holds
// the log of your money: at the start, and after every year. It ends when you are broke.
export function leapsPlay(game, { share, rest }) {
  const path = [0];
  let broke = null;
  for (let i = 0; i < game.rows.length && !broke; i++) {
    const [option, stocks, savings] = game.rows[i];
    const factor = share * option + (1 - share) * (rest === "stocks" ? stocks : savings);
    if (factor <= 0) broke = game.years[i];
    path.push(broke ? -Infinity : path[i] + Math.log(factor));
  }
  const log = path[path.length - 1];
  return { path, log, growth: log / game.rows.length, broke };
}

// The growth rate per year of every share in options, from 0% to 100%, and where the largest one stands.
export function leapsHill(game, rest) {
  const rates = Array.from({ length: 101 }, (_, i) => leapsPlay(game, { share: i / 100, rest }).growth);
  return { rates, top: rates.indexOf(Math.max(...rates)) };
}

export function leapsTiles(game, you, hill) {
  const lost = game.rows.filter(([option]) => option === 0).length;
  return {
    dollar: you.broke ? "nothing: you are broke" : fmtMoney(Math.exp(you.log)),
    growth: you.broke ? "–" : (you.growth < -5e-4 ? "−" : "+") + Math.abs(you.growth).toFixed(3),
    lost: `${lost} of ${game.rows.length}`,
    best: `${hill.top}%`,
  };
}
