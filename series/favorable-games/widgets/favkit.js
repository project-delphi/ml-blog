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

// --- limits and averages (Part 3) ---------------------------------------------------------
// Three sequences of random variables, each a rule for turning a point u drawn evenly
// from (0, 1) into a number X_n(u):
//   "bump"  the escaping bump, height n on (0, 1/n) and 0 elsewhere;
//   "block" the sliding block, height 1 on a block of width 1/k that sweeps across (0, 1)
//           in k steps, then narrows: steps 1 | 2, 3 | 4, 5, 6 | ...;
//   "below" the escaping bump turned upside down, height -n on (0, 1/n).

// Level k and position j (0-based) of step n of the sliding block.
export function blockStep(n) {
  let k = 1;
  while ((k * (k + 1)) / 2 < n) k++;
  return { k, j: n - (k * (k - 1)) / 2 - 1 };
}

// X_n(u).
export function seqValue(kind, n, u) {
  if (kind === "bump") return u < 1 / n ? n : 0;
  if (kind === "below") return u < 1 / n ? -n : 0;
  const { k, j } = blockStep(n);
  return u >= j / k && u < (j + 1) / k ? 1 : 0;
}

// The average E X_n, the signed area under the graph of X_n.
export function seqMean(kind, n) {
  if (kind === "bump") return 1;
  if (kind === "below") return -1;
  return 1 / blockStep(n).k;
}

// The long run at one point u in (0, 1): liminf and limsup of X_n(u) as n grows. The bump
// leaves every u > 0 for good once n >= 1/u; the block passes over every u once per level.
export function seqLimits(kind) {
  return kind === "block" ? { inf: 0, sup: 1 } : { inf: 0, sup: 0 };
}

// The long run of the averages, liminf of E X_n: the bump's stays at 1, the block's falls
// like 1/k to 0, and the upside-down bump's stays at -1.
export function meanLiminf(kind) {
  return kind === "bump" ? 1 : kind === "below" ? -1 : 0;
}

// Fatou's lemma for one sequence: E[liminf X_n] <= liminf E X_n. Every u has the same
// liminf here (0), so the left side is 0.
export function fatouCheck(kind) {
  const left = seqLimits(kind).inf;
  const right = meanLiminf(kind);
  return { left, right, holds: left <= right };
}

// X_1(u), ..., X_nmax(u): the path the lab's lower panel draws.
export function seqPath(kind, u, nmax) {
  return Array.from({ length: nmax }, (_, i) => seqValue(kind, i + 1, u));
}

// The lab's four tiles at one setting, as the reader sees them.
export function fatouTiles(kind, n, u) {
  const num = (v) => (v < 0 ? "−" : "") + String(Math.abs(v));
  const k = kind === "block" ? blockStep(n).k : 1;
  const f = fatouCheck(kind);
  return {
    average: k > 1 ? `1/${k}` : num(seqMean(kind, n)),
    value: num(seqValue(kind, n, u)),
    longRun: kind === "block" ? "never settles" : "settles at 0",
    fatou: `${num(f.left)} ≤ ${num(f.right)}: ${f.holds ? "holds" : "fails"}`,
  };
}

// --- fair games and upcrossings (Part 4) ---------------------------------------------------
// A rival stakes the same fraction f of their fortune on heads at every toss of the
// even-money coin that lands heads with chance p, while Kelly stakes p - q. One head
// multiplies the rival's fortune, as a multiple of Kelly's, by (1 + f)/(2p) and one tail by
// (1 - f)/(2q), so after k tosses with h heads the log of that ratio is h u + (k - h) d.
// The ratio is a martingale that starts at 1.

export function ratioSteps(f, p = 0.6) {
  const q = 1 - p;
  return { u: Math.log((1 + f) / (2 * p)), d: f < 1 ? Math.log((1 - f) / (2 * q)) : -Infinity };
}

// log of the ratio after k tosses with h heads; -Infinity once an all-in rival has lost.
// (k - h) d is skipped when there are no tails, so 0 * -Infinity never turns into NaN.
export function logRatio(h, k, u, d) {
  return k > h ? h * u + (k - h) * d : h * u;
}

// The band the lab's sliders offer. The bottom a and the top b come from these lists,
// with a < b; the trader's bound a/(b - a) then runs from about 0.006 (a = 0.05, b = 8)
// to 10 (a = 1, b = 1.1).
export const BAND_BOTTOMS = [0.05, 0.1, 0.2, 0.25, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1, 1.5, 2, 3, 4];
export const BAND_TOPS = [0.1, 0.2, 0.25, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1, 1.1, 1.25, 1.5, 2, 3, 4, 6, 8];

// The trader's switch, read after each toss: it turns on (buy) when the ratio is at or
// below a, and off (sell) when it is at or above b, and each sale completes one upcrossing.
// The exact average number of upcrossings completed by toss n, for n = 0..N. The ratio
// depends only on the number of heads, so the chance of each (heads, switch) state after k
// tosses carries all 2^k toss sequences at once: no sampling noise.
export function averageUpcrossings(f, a, b, N, p = 0.6) {
  const q = 1 - p;
  const { u, d } = ratioSteps(f, p);
  const la = Math.log(a);
  const lb = Math.log(b);
  let on = new Float64Array(N + 2);
  let off = new Float64Array(N + 2);
  let onNext = new Float64Array(N + 2);
  let offNext = new Float64Array(N + 2);
  if (0 <= la) on[0] = 1;
  else off[0] = 1;
  const out = new Float64Array(N + 1);
  let total = 0;
  for (let k = 0; k < N; k++) {
    // toss k + 1 ends with h heads: from h - 1 heads and a head, or h heads and a tail
    for (let h = 0; h <= k + 1; h++) {
      const onIn = (h > 0 ? p * on[h - 1] : 0) + (h <= k ? q * on[h] : 0);
      const offIn = (h > 0 ? p * off[h - 1] : 0) + (h <= k ? q * off[h] : 0);
      const lr = logRatio(h, k + 1, u, d);
      if (lr >= lb) {
        total += onIn;
        onNext[h] = 0;
        offNext[h] = onIn + offIn;
      } else if (lr <= la) {
        onNext[h] = onIn + offIn;
        offNext[h] = 0;
      } else {
        onNext[h] = onIn;
        offNext[h] = offIn;
      }
    }
    [on, onNext] = [onNext, on];
    [off, offNext] = [offNext, off];
    out[k + 1] = total;
  }
  return out;
}

// nPaths rivals' log-ratio paths over N tosses. Rival i's tosses come from one seeded
// stream, so moving f or the band keeps the same luck.
export function ratioPaths(f, N, nPaths, seed, p = 0.6) {
  const { u, d } = ratioSteps(f, p);
  const paths = [];
  for (let i = 0; i < nPaths; i++) {
    const rand = mulberry32(seed + 7919 * i);
    const path = new Float64Array(N + 1);
    let h = 0;
    for (let k = 1; k <= N; k++) {
      if (rand() < p) h++;
      path[k] = logRatio(h, k, u, d);
    }
    paths.push(path);
  }
  return paths;
}

// The switch along one log-ratio path: the stretches it holds, as [buy, end, sold], and the
// tosses at which an upcrossing completes. A stretch still open at the last toss is unsold.
export function upcrossingTrace(path, a, b) {
  const la = Math.log(a);
  const lb = Math.log(b);
  const stretches = [];
  const completions = [];
  let start = path[0] <= la ? 0 : -1;
  for (let k = 1; k < path.length; k++) {
    if (start >= 0 && path[k] >= lb) {
      stretches.push([start, k, true]);
      completions.push(k);
      start = -1;
    } else if (start < 0 && path[k] <= la) {
      start = k;
    }
  }
  if (start >= 0) stretches.push([start, path.length - 1, false]);
  return { count: completions.length, stretches, completions };
}

// Everything the Part 4 lab shows for one setting of its three sliders.
export function upcrossingLab(f, a, b, { N = 2000, nPaths = 12, seed = 1961, p = 0.6 } = {}) {
  const average = averageUpcrossings(f, a, b, N, p);
  const paths = ratioPaths(f, N, nPaths, seed, p);
  const trace = upcrossingTrace(paths[0], a, b);
  const bound = a / (b - a);
  return {
    average,
    paths,
    trace,
    bound,
    tiles: {
      bound: bound.toFixed(2),
      average: average[N].toFixed(2),
      path: String(trace.count),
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

// The two-coin learner's average shortfall at every grid toss. Each is a full sum over the
// head count, since it lives in the rare runs where tails have led. The averages fall as k
// grows (check_part5.mjs asserts it), so once one is below `floor`, far under anything the
// lab draws, the rest are set to 0 rather than summed.
export function twoCoinShortfalls(grid, p, floor = 1e-12) {
  const out = new Float64Array(grid.length);
  for (let j = 0; j < grid.length; j++) {
    out[j] = averageShortfall("twocoin", grid[j], p);
    if (out[j] < floor) break;
  }
  return out;
}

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

// Everything the Part 5 lab draws for one p: six runs per learner over the grid of tosses,
// the exact median lead (the thick curves), the exact average log lead (the summed
// shortfall), the average shortfall per toss, and the largest possible lead over the
// plug-in learner. Leads are natural logs.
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
  const shortfall = {
    plugin: grid.map((k) => averageShortfall("plugin", k, p)),
    twocoin: Array.from(twoCoinShortfalls(grid, p)),
  };
  const maxLead = grid.map((n) => Math.log(maxPlugInLead(n, p)));
  return { grid, paths, average, median, shortfall, maxLead };
}

// --- the race (Part 6)------------------------------------------------------------------

// Coins for the race lab. On the golden one the climb moves by whole multiples of one span
// (log 2q = -2 log 2p), so the overshoot never settles.
export const RACE_GOLDEN = (1 + Math.sqrt(5)) / 4;
export const RACE_PS = [0.6, 0.65, 0.7, 0.75, 0.8, RACE_GOLDEN, 0.85, 0.9];
export const RACE_TOP = Math.log(1e12); // the furthest goal, a climb from $1 to $1 trillion

function kellyClimb(p) {
  const up = Math.log(2 * p);
  if (p === RACE_GOLDEN) return (h, t) => up * (h - 2 * t);
  const down = Math.log(2 * (1 - p));
  return (h, t) => up * h + down * t;
}

// The exact law of Kelly's race to a climb y (favgames.race.race, the same sums): the chance
// of each head count is spread toss by toss, and whatever lands at or above y has finished.
export function kellyRace(p, y, tol = 1e-13) {
  const q = 1 - p;
  const climb = kellyClimb(p);
  let alive = new Float64Array(64); // alive[i]: chance of lo + i heads, goal not yet reached
  alive[0] = 1;
  let lo = 0;
  let hi = 0;
  let n = 0;
  let plays = 0;
  let overshoot = 0;
  const over = [];
  const chance = [];
  for (;;) {
    n += 1;
    const size = hi - lo + 2;
    if (size > alive.length) {
      const bigger = new Float64Array(2 * size);
      bigger.set(alive.subarray(0, hi - lo + 1));
      alive = bigger;
    }
    alive[size - 1] = 0;
    for (let i = size - 1; i > 0; i--) alive[i] = p * alive[i - 1] + q * alive[i];
    alive[0] *= q;
    hi += 1;
    // the climb rises with the head count, so the finishers are the top head counts
    while (hi >= lo) {
      const c = climb(hi, n - hi);
      if (c < y) break;
      const m = alive[hi - lo];
      plays += n * m;
      overshoot += m * (c - y);
      over.push(c - y);
      chance.push(m);
      hi -= 1;
    }
    let left = 0;
    for (let i = 0; i <= hi - lo; i++) left += alive[i];
    if (left < tol) break;
    let drop = 0;
    while (drop < hi - lo && alive[drop] <= 1e-20) drop += 1;
    if (drop > 0) {
      alive.copyWithin(0, drop, hi - lo + 1);
      lo += drop;
    }
    while (hi > lo && alive[hi - lo] <= 1e-20) hi -= 1;
  }
  return { plays, overshoot, over, chance };
}

// The law the overshoot settles on (Breiman's Proposition 4): its density at u is
// P(H > u) / E[H], with H the height at which the climb first gets above 0.
export function overshootLimit(p) {
  const first = kellyRace(p, 1e-12);
  const H = first.over.map((v) => v + 1e-12);
  const mean = H.reduce((s, h, i) => s + h * first.chance[i], 0);
  const square = H.reduce((s, h, i) => s + h * h * first.chance[i], 0);
  return {
    mean: square / (2 * mean),
    density: (u) => H.reduce((s, h, i) => s + (h > u ? first.chance[i] : 0), 0) / mean,
  };
}

export function raceFloor(p, y) {
  return y / growthStar(p);
}

// What overshooting costs Kelly, in tosses, over a grid of climbs: the race time less the floor.
export function raceCosts(p, ys) {
  return ys.map((y) => kellyRace(p, y).plays - raceFloor(p, y));
}

// Climbs for the cost curve. The race time is a step function of the goal, so the curve jumps;
// the jumps shrink as the goal moves away, fast on coins near 0.6 and slowly on lopsided ones,
// and never on the golden coin, whose jumps all come at whole spans. The slider's goals are
// always among the climbs, so the lab's marker sits on the curve as drawn.
export function raceClimbs(p) {
  const ys = RACE_GOALS.map(Math.log);
  if (p === RACE_GOLDEN) {
    const step = Math.log(2 * p) / 24;
    for (let i = 1; i * step <= RACE_TOP; i++) {
      ys.push(i * step - 1e-9);
      if (i % 24 === 0) ys.push(i * step + 1e-6); // just past a rung, where the saw jumps
    }
  } else {
    for (let i = 1; i < 150; i++) ys.push(0.02 * i);
    if (p >= 0.7) for (let y = 3; y < RACE_TOP; y += 0.04) ys.push(y);
  }
  return ys.sort((a, b) => a - b);
}

// The histogram the lab draws: the overshoot's chance in `bins` equal bins of [0, log 2p],
// and, off the golden coin, the limit law's chance in the same bins.
export function overshootBins(p, y, bins = 24) {
  const top = Math.log(2 * p);
  const w = top / bins;
  const r = kellyRace(p, y);
  const total = r.chance.reduce((s, m) => s + m, 0);
  const now = new Float64Array(bins);
  r.over.forEach((v, i) => {
    now[Math.min(bins - 1, Math.floor(v / w))] += r.chance[i] / total;
  });
  let limit = null;
  if (p !== RACE_GOLDEN) {
    const law = overshootLimit(p);
    limit = new Float64Array(bins);
    const steps = 40; // the limit density is a step function; a midpoint rule on 40 slices
    for (let b = 0; b < bins; b++) {
      let s = 0;
      for (let k = 0; k < steps; k++) s += law.density((b + (k + 0.5) / steps) * w);
      limit[b] = (s / steps) * w;
    }
  }
  return { top, width: w, now, limit };
}

// The tiles for one coin and one goal (a climb y from $1).
export function raceTiles(p, y) {
  const r = kellyRace(p, y);
  const floor = raceFloor(p, y);
  const total = r.chance.reduce((s, m) => s + m, 0);
  const past = r.over.reduce((s, v, i) => s + Math.expm1(v) * r.chance[i], 0) / total;
  return {
    plays: r.plays.toFixed(1),
    floor: floor.toFixed(1),
    cost: (r.plays - floor).toFixed(2),
    landing: "+" + (100 * past).toFixed(1) + "%",
  };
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

// A simulated race, used to check the exact law above.
export function firstPassage(p, y, nPaths, seed, maxSteps = 1e6) {
  const up = Math.log(2 * p);
  const down = Math.log(2 * (1 - p));
  const N = new Float64Array(nPaths);
  const over = new Float64Array(nPaths);
  for (let k = 0; k < nPaths; k++) {
    const rand = mulberry32(seed + 104729 * k);
    let pos = 0;
    let n = 0;
    while (pos < y) {
      pos += rand() < p ? up : down;
      n += 1;
      if (n > maxSteps) throw new Error("no passage");
    }
    N[k] = n;
    over[k] = pos - y;
  }
  return { N, over };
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
