// The metrics of the series, in JavaScript, for the widgets to compute live.
//
// Each function mirrors one in src/ts_metrics_eval (metrics.py, diagnostics.py,
// aggregate.py). tests/test_widgets.py runs both on the same numbers and compares.
// Nothing here touches the page, so Node can import this file.

export const sum = (values) => values.reduce((a, b) => a + b, 0);
export const mean = (values) => sum(values) / values.length;

export function median(values) {
  const sorted = [...values].sort((a, b) => a - b);
  const mid = sorted.length >> 1;
  return sorted.length % 2 ? sorted[mid] : (sorted[mid - 1] + sorted[mid]) / 2;
}

/** The q-th quantile by linear interpolation, as numpy.quantile does it. */
export function quantile(values, q) {
  const sorted = [...values].sort((a, b) => a - b);
  const at = q * (sorted.length - 1);
  const low = Math.floor(at), high = Math.ceil(at);
  return sorted[low] + (at - low) * (sorted[high] - sorted[low]);
}

// ------------------------------------------------------------------ point

export const mae = (y, f) => mean(y.map((v, i) => Math.abs(v - f[i])));
export const mse = (y, f) => mean(y.map((v, i) => (v - f[i]) ** 2));
export const rmse = (y, f) => Math.sqrt(mse(y, f));

/** Mean absolute percentage error, in percent. Infinite when an outcome of 0 is missed. */
export function mape(y, f) {
  return (
    100 *
    mean(
      y.map((v, i) => {
        const gap = Math.abs(v - f[i]);
        return gap === 0 ? 0 : v === 0 ? Infinity : gap / Math.abs(v);
      }),
    )
  );
}

/** Symmetric MAPE as in the M4 competition, 0 to 200. A pair of zeros counts 0. */
export function smape(y, f) {
  return 200 * mean(y.map((v, i) => (v === f[i] ? 0 : Math.abs(v - f[i]) / (Math.abs(v) + Math.abs(f[i])))));
}

// -------------------------------------------------------------- the normal

export const pdf = (z) => Math.exp((-z * z) / 2) / Math.sqrt(2 * Math.PI);

/** Standard normal distribution function, to about 1e-15 (W. J. Cody's erfc). */
export function cdf(z) {
  return 0.5 * erfc(-z / Math.SQRT2);
}

function erfc(x) {
  const a = Math.abs(x);
  let out;
  if (a < 0.5) {
    // erf by its series
    let term = a, total = a;
    for (let n = 1; n < 60; n++) {
      term *= (-a * a) / n;
      const add = term / (2 * n + 1);
      total += add;
      if (Math.abs(add) < 1e-17) break;
    }
    out = 1 - (2 / Math.sqrt(Math.PI)) * total;
  } else {
    // erfc by a continued fraction (Lentz), accurate for a >= 0.5
    const tiny = 1e-300;
    let f = tiny, c = f, d = 0;
    for (let n = 0; n < 500; n++) {
      const an = n === 0 ? 1 : n / 2;
      const bn = a;
      d = bn + an * d;
      if (d === 0) d = tiny;
      c = bn + an / c;
      if (c === 0) c = tiny;
      d = 1 / d;
      const delta = c * d;
      f *= delta;
      if (Math.abs(delta - 1) < 1e-16) break;
    }
    out = (Math.exp(-a * a) / Math.sqrt(Math.PI)) * f;
  }
  return x >= 0 ? out : 2 - out;
}

/** Standard normal quantile (P. J. Acklam's rational fit, then one Newton step). */
export function quantileNormal(p) {
  if (p <= 0) return -Infinity;
  if (p >= 1) return Infinity;
  if (p > 0.5) return -quantileNormal(1 - p); // 1 - p is exact here
  const a = [-39.69683028665376, 220.9460984245205, -275.9285104469687, 138.357751867269, -30.66479806614716, 2.506628277459239];
  const b = [-54.47609879822406, 161.5858368580409, -155.6989798598866, 66.80131188771972, -13.28068155288572];
  const c = [-0.007784894002430293, -0.3223964580411365, -2.400758277161838, -2.549732539343734, 4.374664141464968, 2.938163982698783];
  const d = [0.007784695709041462, 0.3224671290700398, 2.445134137142996, 3.754408661907416];
  let x;
  if (p < 0.02425) {
    const q = Math.sqrt(-2 * Math.log(p));
    x = (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1);
  } else if (p > 1 - 0.02425) {
    const q = Math.sqrt(-2 * Math.log(1 - p));
    x = -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1);
  } else {
    const q = p - 0.5, r = q * q;
    x = ((((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q) / (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1);
  }
  const step = (cdf(x) - p) / pdf(x);
  return x - step / (1 + (x * step) / 2);
}

// ----------------------------------------------------- quantiles, intervals

/** Pinball loss of the forecast q of the tau-quantile, for one outcome. */
export const pinballEach = (y, q, tau) => (y >= q ? tau * (y - q) : (1 - tau) * (q - y));
export const pinball = (y, q, tau) => mean(y.map((v, i) => pinballEach(v, q[i], tau)));

export const coverage = (y, lower, upper) => mean(y.map((v, i) => (v >= lower[i] && v <= upper[i] ? 1 : 0)));
export const width = (lower, upper) => mean(lower.map((l, i) => upper[i] - l));

/** Interval score of a central (1 - alpha) interval: width plus 2/alpha times each miss. */
export function intervalScore(y, lower, upper, alpha) {
  return mean(
    y.map((v, i) => {
      const below = Math.max(lower[i] - v, 0), above = Math.max(v - upper[i], 0);
      return upper[i] - lower[i] + (2 / alpha) * (below + above);
    }),
  );
}

// ------------------------------------------------------------ distributions

/** CRPS of a normal forecast for one outcome. */
export function crpsGaussianEach(y, mu, sd) {
  const z = (y - mu) / sd;
  return sd * (z * (2 * cdf(z) - 1) + 2 * pdf(z) - 1 / Math.sqrt(Math.PI));
}
export const crpsGaussian = (y, mu, sd) => mean(y.map((v, i) => crpsGaussianEach(v, mu[i], sd[i])));

/** Negative log density of a normal forecast at the outcome, in nats. */
export function logScoreGaussianEach(y, mu, sd) {
  const z = (y - mu) / sd;
  return 0.5 * Math.log(2 * Math.PI) + Math.log(sd) + (z * z) / 2;
}
export const logScoreGaussian = (y, mu, sd) => mean(y.map((v, i) => logScoreGaussianEach(v, mu[i], sd[i])));

/** Counts of PIT values in equal bins of [0, 1]. */
export function pitHistogram(pit, bins = 10) {
  const counts = new Array(bins).fill(0);
  for (const u of pit) counts[Math.min(bins - 1, Math.floor(u * bins))] += 1;
  return counts;
}

// -------------------------------------------------------------- residuals

/** Autocorrelations at lags 1..maxLag. */
export function acf(x, maxLag) {
  const centre = mean(x);
  const e = x.map((v) => v - centre);
  const total = sum(e.map((v) => v * v));
  const out = [];
  for (let k = 1; k <= maxLag; k++) {
    let s = 0;
    for (let t = k; t < e.length; t++) s += e[t] * e[t - k];
    out.push(s / total);
  }
  return out;
}

/** Ljung-Box statistic over the first `lags` autocorrelations, and its p-value. */
export function ljungBox(x, lags, fitted = 0) {
  const n = x.length;
  const r = acf(x, lags);
  const q = n * (n + 2) * sum(r.map((v, i) => (v * v) / (n - i - 1)));
  return {q, p: chiSquareTail(q, lags - fitted)};
}

/** Chance that a chi-squared variable with `df` degrees of freedom exceeds x. */
export function chiSquareTail(x, df) {
  if (df <= 0) return NaN;
  if (x <= 0) return 1;
  return 1 - lowerGamma(df / 2, x / 2);
}

/** Regularised lower incomplete gamma function P(a, x). */
function lowerGamma(a, x) {
  const logGammaA = logGamma(a);
  if (x < a + 1) {
    let term = 1 / a, total = term;
    for (let n = 1; n < 1000; n++) {
      term *= x / (a + n);
      total += term;
      if (Math.abs(term) < Math.abs(total) * 1e-16) break;
    }
    return total * Math.exp(-x + a * Math.log(x) - logGammaA);
  }
  const tiny = 1e-300;
  let b = x + 1 - a, c = 1 / tiny, d = 1 / b, h = d;
  for (let n = 1; n < 1000; n++) {
    const an = -n * (n - a);
    b += 2;
    d = an * d + b;
    if (Math.abs(d) < tiny) d = tiny;
    c = b + an / c;
    if (Math.abs(c) < tiny) c = tiny;
    d = 1 / d;
    const delta = d * c;
    h *= delta;
    if (Math.abs(delta - 1) < 1e-16) break;
  }
  return 1 - Math.exp(-x + a * Math.log(x) - logGammaA) * h;
}

function logGamma(z) {
  const g = [76.18009172947146, -86.50532032941677, 24.01409824083091, -1.231739572450155, 0.001208650973866179, -0.000005395239384953];
  let x = z, y = z, tmp = x + 5.5;
  tmp -= (x + 0.5) * Math.log(tmp);
  let series = 1.000000000190015;
  for (const coefficient of g) series += coefficient / ++y;
  return -tmp + Math.log((2.5066282746310005 * series) / x);
}

// ------------------------------------------------------------- many series

/** Rank of each value in a row, 1 for the smallest; ties share the mean rank. */
export function ranks(row) {
  const order = row.map((v, i) => [v, i]).sort((a, b) => a[0] - b[0]);
  const out = new Array(row.length);
  for (let i = 0; i < order.length; ) {
    let j = i;
    while (j + 1 < order.length && order[j + 1][0] === order[i][0]) j++;
    for (let k = i; k <= j; k++) out[order[k][1]] = (i + j) / 2 + 1;
    i = j + 1;
  }
  return out;
}

/** Rules under which a higher number is better. */
const HIGHER = {best: true};

/** Rows in which every method has a finite (and, for ratios, positive) error. */
export function completeRows(errors, rule) {
  const ok = (row) => row.every((v) => v !== null && Number.isFinite(v) && (rule !== "gmean" || v > 0));
  return errors.filter(ok);
}

/** One number per method from complete rows, under a rule. */
function apply(rows, rule, baseline) {
  const each = [...Array(rows[0].length).keys()];
  if (rule === "mean") return each.map((j) => mean(rows.map((row) => row[j])));
  if (rule === "median") return each.map((j) => median(rows.map((row) => row[j])));
  if (rule === "gmean") return each.map((j) => Math.exp(mean(rows.map((row) => Math.log(row[j] / row[baseline])))));
  if (rule === "rank") {
    const ranked = rows.map(ranks);
    return each.map((j) => mean(ranked.map((row) => row[j])));
  }
  if (rule === "best") {
    // The share of series on which the method has the lowest error; ties are split.
    const won = each.map(() => 0);
    for (const row of rows) {
      const low = Math.min(...row);
      const tied = row.filter((v) => v === low).length;
      row.forEach((v, j) => {
        if (v === low) won[j] += 1 / tied;
      });
    }
    return won.map((v) => v / rows.length);
  }
  throw new Error(rule);
}

/** The method a rule puts first. A tie goes to the method listed first. */
export function first(values, higher) {
  let best = 0;
  for (let j = 1; j < values.length; j++) if (higher ? values[j] > values[best] : values[j] < values[best]) best = j;
  return best;
}

/**
 * One number per method from a table of errors with a row per series.
 * Rows with an undefined entry are left out; `used` says how many were kept, and
 * `order` lists the methods from best to worst.
 */
export function aggregate(errors, rule, baseline = 0) {
  const rows = completeRows(errors, rule);
  const values = apply(rows, rule, baseline);
  const higher = Boolean(HIGHER[rule]);
  const order = values.map((v, j) => j).sort((a, b) => (higher ? values[b] - values[a] : values[a] - values[b]) || a - b);
  return {values, used: rows.length, order, higher};
}

/** The generator of seeds.py: the same numbers in the page and in the widget. */
export function mulberry32(seed) {
  let state = seed >>> 0;
  return () => {
    state = (state + 0x6d2b79f5) >>> 0;
    let t = state;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/**
 * The bootstrap over series: draw them again with repeats, and apply the rule.
 * `first`: the share of samples in which each method came first. `low`, `high`:
 * the 5% and 95% points of each method's number.
 */
export function bootstrap(errors, rule, baseline = 0, draws = 1000, seed = 1) {
  const rows = completeRows(errors, rule);
  const n = rows.length, methods = rows[0].length;
  const higher = Boolean(HIGHER[rule]);
  const draw = mulberry32(seed);
  const wins = new Array(methods).fill(0);
  const values = [];
  for (let b = 0; b < draws; b++) {
    const picked = Array.from({length: n}, () => rows[Math.floor(draw() * n)]);
    const got = apply(picked, rule, baseline);
    values.push(got);
    wins[first(got, higher)] += 1;
  }
  const column = (j) => values.map((row) => row[j]).sort((a, b) => a - b);
  const ordered = [...Array(methods).keys()].map(column);
  return {
    first: wins.map((w) => w / draws),
    low: ordered.map((c) => c[Math.floor(0.05 * (draws - 1))]),
    high: ordered.map((c) => c[Math.ceil(0.95 * (draws - 1))]),
  };
}

/** The share of a sum that its `count` largest entries carry. */
export function topShare(values, count) {
  const sorted = [...values].sort((a, b) => b - a);
  return sum(sorted.slice(0, count)) / sum(sorted);
}
