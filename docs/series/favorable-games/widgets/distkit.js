// distkit.js: the maths of the distribution lab, "One random variable, and its whole distribution",
// as pure functions. No DOM, so node can check them (check_distlab.mjs). distlab.js draws them.
//
// The game is the bet of Parts 1 and 2. A toss lands heads with chance p. You stake the share f of
// your money at the odds o, which count the stake: a head multiplies your money by 1 + (o - 1) f,
// and a tail by 1 - f. Every random variable of the lab is a function of the number of heads m in
// k tosses (k = 1 for a single toss, k = n for the others), and it does not fall when m rises. So
// its distribution is the binomial distribution of m, carried over to the values.
//
// Money can be far larger than a double can hold (5 to the power 1,000), so a variable in money is
// held by its natural log, and so are its mean, its variance and the like.

import { logBinomPmf } from "./favkit.js";
import { headsAtLeast, fmtChance } from "./nkit.js";
import { fmtFromLog, fmtNumber } from "./playkit.js";

// The fortune S_n starts from the $25 of the game on Part 1.1.
export const START = 25;

export const NS = [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000];
export const PS = [0.25, 0.4, 0.5, 0.55, 0.6, 0.7, 0.9];
export const OS = [1.5, 2, 3, 5];
export const FS = [0.05, 0.1, 0.2, 0.3, 0.4, 0.6, 1];

// The eight random variables of the table on Part 1.6. `one` marks a variable of a single toss,
// `money` one that is held by its log, `unit` what stands before its values.
export const VARS = [
  { key: "H", label: "H", tex: "H", words: "one toss as a number: 1 for heads, 0 for tails", one: true },
  { key: "N", label: "Nₙ", tex: "N_n", words: "the number of heads in n tosses" },
  { key: "V", label: "V", tex: "V", words: "the factor of one toss, the number by which it multiplies your money", one: true, money: true, unit: "×" },
  { key: "W", label: "W", tex: "W = \\log V", words: "the log factor of one toss", one: true, log: true },
  { key: "Wbar", label: "W̅ₙ", tex: "\\overline{W}_n", words: "your average step, the average of the first n log factors", log: true },
  { key: "L", label: "Lₙ", tex: "L_n = \\log Z_n", words: "your total growth, the log of your multiple", log: true },
  { key: "Z", label: "Zₙ", tex: "Z_n", words: "your multiple, what every dollar that you started with has become after n tosses", money: true, unit: "×" },
  { key: "S", label: "Sₙ", tex: "S_n = S_0 Z_n", words: `your fortune after n tosses, the money that you hold, from $${START} at the start`, money: true, unit: "$" },
];
export const varOf = (key) => VARS.find((v) => v.key === key);

// log(e^r - 1), also where e^r is too large for a double.
const logExpm1 = (r) => (r > 30 ? r + Math.log1p(-Math.exp(-r)) : Math.log(Math.expm1(r)));

// A number that is held by its natural log, with its sign.
const held = (log, neg = false) => ({ log, neg });
// A plain number.
const plain = (v) => ({ v });

// The best stake and the brink of the bet, for the line under the picture.
export const edgeOf = (p, o) => p * o - 1;
export const bestStake = (p, o) => Math.max(0, (p * o - 1) / (o - 1));

// Everything that the lab shows about one random variable.
//   points   the values in rising order: x (the value, or its log for money), c (its chance) and
//            m (the largest number of heads that gives it)
//   support, mean, variance, sd, cv, skew, kurt, median, q1, q3, iqr, modes
//            each null where the variable has none, { v } for a plain number, and { log, neg }
//            for a number held by its log
//   atMean   the chance that the variable is at least its mean, as nkit's headsAtLeast gives it
export function describe(key, n, p, o, f) {
  const spec = varOf(key);
  const q = 1 - p;
  const k = spec.one ? 1 : n;
  const lu = Math.log1p((o - 1) * f); // the log factor of a head
  const ld = f >= 1 ? -Infinity : Math.log1p(-f); // the log factor of a tail
  const logZ = (m) => m * lu + (m === k ? 0 : (k - m) * ld);
  const c0 = key === "S" ? Math.log(START) : 0;
  let at;
  if (key === "H" || key === "N") at = (m) => m;
  else if (key === "Wbar") at = (m) => logZ(m) / k;
  else if (spec.money) at = (m) => c0 + logZ(m);
  else at = logZ;

  // the binomial chances, and the points: equal values next to each other become one point
  const x = [];
  const c = [];
  const ms = [];
  for (let m = 0; m <= k; m++) {
    const v = at(m);
    const chance = Math.exp(logBinomPmf(k, m, p));
    const last = x.length - 1;
    if (last >= 0 && (v === x[last] || Math.abs(v - x[last]) < 1e-12)) {
      c[last] += chance;
      ms[last] = m;
    } else {
      x.push(v);
      c.push(chance);
      ms.push(m);
    }
  }
  const count = x.length;
  const wrap = spec.money ? (v) => held(v) : (v) => plain(v);

  // quantiles and modes, on the points
  const quantile = (share) => {
    let cum = 0;
    for (let i = 0; i < count; i++) {
      cum += c[i];
      if (cum >= share - 1e-9) return i;
    }
    return count - 1;
  };
  const [i1, i2, i3] = [0.25, 0.5, 0.75].map(quantile);
  const top = Math.max(...c);
  const modeAt = c.map((v, i) => (v >= top * (1 - 1e-9) ? i : -1)).filter((i) => i >= 0);
  let iqr;
  if (spec.money) iqr = x[i3] === x[i1] ? held(-Infinity) : held(x[i1] === -Infinity ? x[i3] : x[i3] + Math.log1p(-Math.exp(x[i1] - x[i3])));
  else iqr = x[i1] === -Infinity ? (x[i3] === -Infinity ? null : plain(Infinity)) : plain(x[i3] - x[i1]);

  // the mean and the moments around it
  let mean = null;
  let variance = null;
  let sd = null;
  let cv = null;
  let skew = null;
  let kurt = null;
  let m0; // the fewest heads that give the mean or more
  const flat = count === 1;
  if (spec.money) {
    const u = Math.exp(lu);
    const d = f >= 1 ? 0 : Math.exp(ld);
    const ev = p * u + q * d;
    const a1 = c0 + k * Math.log(ev);
    // r_j = log of E[X^j] / E[X]^j, which no start money changes
    const r = (j) => k * Math.log((p * Math.pow(u, j) + q * Math.pow(d, j)) / Math.pow(ev, j));
    const r2 = k * Math.log1p((p * q * (u - d) * (u - d)) / (ev * ev));
    const r3 = r(3);
    const r4 = r(4);
    mean = held(a1);
    if (flat || r2 <= 0) {
      variance = held(-Infinity);
      sd = held(-Infinity);
      cv = plain(0);
    } else {
      const l2 = logExpm1(r2); // log of the squared coefficient of variation
      variance = held(2 * a1 + l2);
      sd = held(a1 + l2 / 2);
      cv = held(l2 / 2);
      // the third and fourth moments around the mean, each divided by the mean to that power
      const big = r4 >= 500;
      const n3 = big ? held(r3 + Math.log1p(-3 * Math.exp(r2 - r3) + 2 * Math.exp(-r3))) : (() => {
        const v = Math.exp(r3) - 3 * Math.exp(r2) + 2;
        return held(Math.log(Math.abs(v)), v < 0);
      })();
      const n4 = big ? r4 + Math.log1p(-4 * Math.exp(r3 - r4) + 6 * Math.exp(r2 - r4) - 3 * Math.exp(-r4)) : Math.log(Math.exp(r4) - 4 * Math.exp(r3) + 6 * Math.exp(r2) - 3);
      skew = held(n3.log - 1.5 * l2, n3.neg);
      kurt = held(n4 - 2 * l2);
      if (k === 1) {
        // One toss has two values, so its shape depends on the chances alone. The closed forms
        // have no rounding noise: on a fair coin the skewness is 0 exactly.
        const s1 = (q - p) / Math.sqrt(p * q);
        skew = s1 === 0 ? held(-Infinity) : held(Math.log(Math.abs(s1)), s1 < 0);
        kurt = held(Math.log(3 + (1 - 6 * p * q) / (p * q)));
      }
    }
    // z(m) is the mean or more when m is at least k times the share of heads that the mean needs
    m0 = flat ? 0 : f >= 1 ? k : Math.ceil((k * (Math.log(ev) - ld)) / (lu - ld) - 1e-9);
  } else if (spec.log && f >= 1) {
    // a tail leaves nothing, and the log of nothing is minus infinity
    mean = plain(-Infinity);
    m0 = 0;
  } else {
    // the value is A + B m, and m is binomial
    const B = key === "H" || key === "N" ? 1 : key === "Wbar" ? (lu - ld) / k : lu - ld;
    const A = key === "H" || key === "N" ? 0 : key === "Wbar" ? ld : k * ld;
    mean = plain(A + B * k * p);
    variance = plain(B * B * k * p * q);
    sd = plain(Math.abs(B) * Math.sqrt(k * p * q));
    if (!spec.log) cv = plain(Math.sqrt(q / (k * p)));
    if (!flat) {
      skew = plain((q - p) / Math.sqrt(k * p * q));
      kurt = plain(3 + (1 - 6 * p * q) / (k * p * q));
    }
    m0 = flat ? 0 : Math.ceil(k * p - 1e-9);
  }
  const atMean = headsAtLeast(k, m0, p);

  return {
    key,
    k,
    points: { x, c, m: ms },
    support: { min: wrap(x[0]), max: wrap(x[count - 1]), count },
    mean,
    variance,
    sd,
    cv,
    skew,
    kurt,
    q1: wrap(x[i1]),
    median: wrap(x[i2]),
    q3: wrap(x[i3]),
    at: { q1: i1, median: i2, q3: i3, modes: modeAt },
    iqr,
    modes: modeAt.map((i) => wrap(x[i])),
    modeChance: top,
    atMean,
    m0,
  };
}

// Does the lab's formula for the mode, the value at floor((n + 1) p) heads, give the most likely
// value? All in, every game with a tail ends at one and the same value, and that value can be the
// most likely one although no single number of heads below n is.
export function modeHolds(d, n, p) {
  const h = d.k === 1 ? (p >= 0.5 ? 1 : 0) : Math.min(n, Math.floor((n + 1) * p + 1e-9));
  const at = d.points.m.findIndex((m) => m >= h); // the point that h heads belong to
  return d.at.modes.includes(at);
}

// Does the formula in letters of this row hold? It can fail only all in. There the log of a tail is
// −∞, so a variable that is a log has no spread and no shape, and the mode can fail as above. The lab
// dims a formula that does not hold.
const NO_LOG = new Set(["variance", "sd", "skew", "kurt", "atMean"]);
export function lettersHold(key, row, d, n, p, f) {
  if (f < 1) return true;
  if (row === "mode") return modeHolds(d, n, p);
  return !(varOf(key).log && NO_LOG.has(row));
}

// --- how the lab prints a number ----------------------------------------------------------------

// A value of the variable, with its unit: "×7.491", "$187.3", "0.0201", "60", "−∞".
export function fmtValue(key, stat) {
  if (stat === null) return "–";
  const unit = varOf(key).unit || "";
  if ("v" in stat) return fmtNumber(stat.v);
  if (stat.log === -Infinity) return unit === "$" ? "$0" : unit + "0";
  return (stat.neg ? "−" : "") + unit + fmtFromLog(stat.log);
}

// A number without a unit: a variance, a coefficient of variation, a skewness, a kurtosis.
export function fmtPure(stat) {
  if (stat === null) return "–";
  if ("v" in stat) return fmtNumber(stat.v);
  return fmtFromLog(stat.log, stat.neg);
}

// The rows under the picture: what the property is called, its value, and a few words.
export function rows(key, n, p, o, f) {
  const d = describe(key, n, p, o, f);
  const spec = varOf(key);
  const val = (s) => fmtValue(key, s);
  const some = d.support.count === 1 ? "1 value" : `${d.support.count.toLocaleString("en-US")} values`;
  // only a variable with a single value is certain, however close to 1 the largest chance is
  const share = (v) => (d.support.count === 1 ? "1" : v >= 0.9995 ? "more than 0.999" : v >= 0.995 ? v.toFixed(3) : v >= 0.01 ? v.toFixed(2) : fmtNumber(v));
  const tie = d.modes.length > 1;
  const why = lettersHold(key, "mode", d, n, p, f) ? "" : ". All in, every game with a tail ends here, so the formula in letters fails";
  const noLog = spec.log && f >= 1;
  return {
    d,
    list: [
      { key: "support", name: "Support", value: d.support.count === 1 ? val(d.support.min) : `${val(d.support.min)} to ${val(d.support.max)}`, words: `the values that it can take: ${some}` },
      { key: "mean", name: "Mean", value: val(d.mean), words: noLog ? "a single tail leaves nothing, and the log of nothing is −∞" : "the average over every way that the tosses can land" },
      { key: "median", name: "Median", value: val(d.median), words: "half of all games end at this value or below it: the gambler in the middle" },
      { key: "mode", name: "Mode", value: d.modes.map(val).join(" and "), words: tie ? `the most likely values, which tie: the chance of each is ${share(d.modeChance)}` : `the most likely value: its chance is ${share(d.modeChance)}${why}` },
      { key: "quartiles", name: "Quartiles", value: `${val(d.q1)} and ${val(d.q3)}`, words: "a quarter of all games end at the first or below it, and three quarters at the second or below it" },
      { key: "iqr", name: "Interquartile range", value: spec.unit === "×" ? fmtPure(d.iqr) : val(d.iqr), words: d.iqr === null ? "none: both quartiles are −∞" : "the second quartile less the first: the width of the middle half" },
      { key: "variance", name: "Variance", value: fmtPure(d.variance), words: noLog ? "none: the mean is −∞" : "the mean of the squared distance from the mean, in squared units" },
      { key: "sd", name: "Standard deviation", value: spec.unit === "×" ? fmtPure(d.sd) : val(d.sd), words: noLog ? "none: the mean is −∞" : "the square root of the variance: the usual distance from the mean" },
      { key: "cv", name: "Coefficient of variation", value: fmtPure(d.cv), words: spec.log ? "not used for a variable that can be negative" : "the standard deviation divided by the mean" },
      { key: "skew", name: "Skewness", value: fmtPure(d.skew), words: d.skew === null ? (noLog ? "none: the mean is −∞" : "none: it needs a spread") : "the mean of the cubed distance from the mean, counted in standard deviations: 0 for a balanced shape, above 0 when the long tail is on the right" },
      { key: "kurt", name: "Kurtosis", value: fmtPure(d.kurt), words: d.kurt === null ? (noLog ? "none: the mean is −∞" : "none: it needs a spread") : "the mean of the fourth power of that distance: 3 for a bell curve, and more when rare values far from the mean carry the variance" },
      { key: "atMean", name: "Chance of the mean or more", value: fmtChance(d.atMean), words: noLog ? "every game: the mean is −∞, and no game ends below that" : "the share of all games that end at the mean or above it" },
    ].map((row) => ({ ...row, holds: lettersHold(key, row.key, d, n, p, f) })),
  };
}

// --- the picture ----------------------------------------------------------------------------------

// The bars of the picture. A variable with more than `whole` values shows the part that holds
// all but a thousandth of the chance, so that the shape fills the picture, and gathers neighbours
// into at most `most` bars. Each bar has the first and the last point that it gathers (lo, hi),
// where they stand (x0, x1) and its chance. With a value of minus infinity (a stake of 100%)
// there are only two points, and `broken` says so.
export function bars(d, most = 121, whole = 21) {
  const { x, c } = d.points;
  const count = x.length;
  if (x[0] === -Infinity) return { broken: true, bars: x.map((v, i) => ({ lo: i, hi: i, x0: v, x1: v, chance: c[i] })), group: 1, from: 0, to: count - 1 };
  let from = 0;
  let to = count - 1;
  if (count > whole) {
    let cum = 0;
    for (from = 0; from < count; from++) {
      cum += c[from];
      if (cum >= 0.0005) break;
    }
    cum = 0;
    for (to = count - 1; to > from; to--) {
      cum += c[to];
      if (cum >= 0.0005) break;
    }
    from = Math.max(0, from - 1);
    to = Math.min(count - 1, to + 1);
  }
  const group = Math.ceil((to - from + 1) / most);
  const out = [];
  for (let i = from; i <= to; i += group) {
    const hi = Math.min(to, i + group - 1);
    let chance = 0;
    for (let j = i; j <= hi; j++) chance += c[j];
    out.push({ lo: i, hi, x0: x[i], x1: x[hi], chance });
  }
  return { broken: false, bars: out, group, from, to };
}
