// Checks the distribution lab (distkit.js) for every setting of its buttons: 8 random variables,
// 10 numbers of tosses, 7 coins, 4 odds and 7 stakes. Three kinds of check:
//   1. every property against a plain count of every way that the tosses can land (up to 20
//      tosses, where a double holds every value), and against sums in logs (every setting);
//   2. what must hold for any distribution, and what ties the eight variables together;
//   3. every number that a page writes about the lab.
//   node series/favorable-games/widgets/check_distlab.mjs
import fs from "node:fs";
import * as D from "./distkit.js";
import { logBinomPmf, growthAt } from "./favkit.js";
import { chanceAtMean, headsAtLeast, logMean, coinSigma } from "./nkit.js";
import { betSummary } from "./playkit.js";

let fails = 0;
let checks = 0;
function ok(cond, what) {
  checks++;
  if (!cond) {
    fails++;
    if (fails <= 40) console.log(`FAIL ${what}`);
  }
}
const near = (a, b, tol = 1e-9) => a === b || Math.abs(a - b) <= tol * Math.max(1, Math.abs(a), Math.abs(b));
// the value of a statistic as a number (a log for money), or null
const num = (s) => (s === null ? null : "v" in s ? s.v : s.log);

// log of a sum of terms that are given by their logs
const lse = (logs) => {
  const top = Math.max(...logs);
  if (top === -Infinity) return -Infinity;
  return top + Math.log(logs.reduce((s, v) => s + Math.exp(v - top), 0));
};

// --- a plain count: the 2^k ways are gathered by the number of heads -------------------------------
function plainCount(key, n, p, o, f) {
  const spec = D.varOf(key);
  const k = spec.one ? 1 : n;
  const u = 1 + (o - 1) * f;
  const dn = 1 - f;
  const value = (m) => {
    const z = Math.pow(u, m) * Math.pow(dn, k - m);
    if (key === "H" || key === "N") return m;
    if (key === "V" || key === "Z") return z;
    if (key === "S") return D.START * z;
    if (key === "W" || key === "L") return Math.log(z);
    return Math.log(z) / k;
  };
  const pts = [];
  for (let m = 0; m <= k; m++) pts.push({ v: value(m), c: Math.exp(logBinomPmf(k, m, p)) });
  // gather equal values, in rising order
  pts.sort((a, b) => a.v - b.v);
  const merged = [];
  for (const pt of pts) {
    const last = merged[merged.length - 1];
    if (last && (last.v === pt.v || Math.abs(last.v - pt.v) < 1e-12)) last.c += pt.c;
    else merged.push({ ...pt });
  }
  const mean = merged.reduce((s, pt) => s + pt.c * pt.v, 0);
  const mom = (j) => merged.reduce((s, pt) => s + pt.c * Math.pow(pt.v - mean, j), 0);
  const variance = mom(2);
  const at = (share) => {
    let cum = 0;
    for (const pt of merged) {
      cum += pt.c;
      if (cum >= share - 1e-9) return pt.v;
    }
    return merged[merged.length - 1].v;
  };
  const top = Math.max(...merged.map((pt) => pt.c));
  return {
    merged,
    mean,
    variance,
    sd: Math.sqrt(variance),
    skew: variance > 0 ? mom(3) / Math.pow(variance, 1.5) : null,
    kurt: variance > 0 ? mom(4) / (variance * variance) : null,
    q1: at(0.25),
    median: at(0.5),
    q3: at(0.75),
    modes: merged.filter((pt) => pt.c >= top * (1 - 1e-9)).map((pt) => pt.v),
    atMean: merged.filter((pt) => pt.v >= mean - 1e-12 * Math.max(1, Math.abs(mean))).reduce((s, pt) => s + pt.c, 0),
  };
}

let settings = 0;
for (const spec of D.VARS)
  for (const n of D.NS)
    for (const p of D.PS)
      for (const o of D.OS)
        for (const f of D.FS) {
          settings++;
          const key = spec.key;
          const tag = `${key}, n = ${n}, p = ${p}, o = ${o}, f = ${f}`;
          const d = D.describe(key, n, p, o, f);
          const k = spec.one ? 1 : n;
          const { x, c } = d.points;
          // the points
          ok(near(c.reduce((s, v) => s + v, 0), 1, 1e-9), `${tag}: the chances add up to 1`);
          ok(x.every((v, i) => i === 0 || v > x[i - 1]) && c.every((v) => v >= 0), `${tag}: the values rise`);
          const wants = f >= 1 && key !== "H" && key !== "N" ? 2 : k + 1;
          ok(x.length === wants && d.support.count === wants, `${tag}: ${wants} values`);
          // what holds for any distribution
          const [q1, med, q3] = [num(d.q1), num(d.median), num(d.q3)];
          ok(q1 <= med && med <= q3 && x[0] <= q1 && q3 <= x[x.length - 1], `${tag}: the quartiles are in order and in the support`);
          ok(d.modes.length >= 1 && d.modes.length <= 2 && d.modes.every((s) => x.includes(num(s))), `${tag}: the mode is a value`);
          ok(d.atMean.logp > -Infinity && d.atMean.p <= 1, `${tag}: the chance of the mean or more`);
          const mean = num(d.mean);
          if (mean !== -Infinity) ok(mean >= x[0] - 1e-9 && mean <= x[x.length - 1] + 1e-9, `${tag}: the mean lies in the support`);
          if (d.skew !== null && d.kurt !== null) {
            // kurtosis >= skewness^2 + 1, for every distribution
            if ("v" in d.kurt) ok(d.kurt.v >= d.skew.v * d.skew.v + 1 - 1e-6, `${tag}: kurtosis against skewness`);
            else ok(d.kurt.log >= Math.log(Math.exp(2 * d.skew.log - d.kurt.log) + Math.exp(-d.kurt.log)) + d.kurt.log - 1e-6, `${tag}: kurtosis against skewness`);
          }
          // the rows print no hole
          const list = D.rows(key, n, p, o, f).list;
          ok(list.length === 12 && list.every((r) => typeof r.value === "string" && r.value.length > 0 && !/NaN|undefined|Infinity|null/.test(r.value + r.words)), `${tag}: every row prints`);
          // the picture
          const view = D.bars(d);
          const drawn = view.bars.reduce((s, b) => s + b.chance, 0);
          ok(view.bars.length >= 1 && view.bars.length <= 121 && drawn > 0.998 && drawn < 1 + 1e-9, `${tag}: the bars hold all but a thousandth (${drawn})`);
          ok(view.bars.every((b) => b.lo <= b.hi && b.x0 <= b.x1 && b.chance >= 0) && view.group >= 1, `${tag}: the bars are in order`);
          ok(view.broken === (x[0] === -Infinity), `${tag}: a broken axis only for a value of minus infinity`);
          ok(view.broken || view.bars.some((b) => b.lo <= d.at.median && d.at.median <= b.hi), `${tag}: the median is in the picture`);
          ok(view.broken || x.length > 21 || (view.from === 0 && view.to === x.length - 1), `${tag}: up to 21 values are all drawn`);
          ok(view.broken || (view.bars.some((b) => b.lo <= d.at.q1 && d.at.q1 <= b.hi) && view.bars.some((b) => b.lo <= d.at.q3 && d.at.q3 <= b.hi)), `${tag}: the quartiles are in the picture`);

          // a plain count, where a double holds every value
          if (k <= 20 && f < 1) {
            const pc = plainCount(key, n, p, o, f);
            const back = spec.money ? Math.exp : (v) => v;
            ok(pc.merged.length === x.length && pc.merged.every((pt, i) => near(back(x[i]), pt.v, 1e-9) && near(c[i], pt.c, 1e-9)), `${tag}: the values and the chances`);
            ok(near(back(mean), pc.mean, 1e-9), `${tag}: the mean ${back(mean)} against ${pc.mean}`);
            ok(near(back(num(d.variance)), pc.variance, 1e-7), `${tag}: the variance ${back(num(d.variance))} against ${pc.variance}`);
            ok(near(back(num(d.sd)), pc.sd, 1e-7), `${tag}: the standard deviation`);
            if (d.cv !== null) ok(near(back(num(d.cv)), pc.sd / pc.mean, 1e-7), `${tag}: the coefficient of variation`);
            const signed = (s) => ("v" in s ? s.v : (s.neg ? -1 : 1) * Math.exp(s.log));
            ok(near(signed(d.skew), pc.skew, 1e-5), `${tag}: the skewness ${signed(d.skew)} against ${pc.skew}`);
            ok(near(signed(d.kurt), pc.kurt, 1e-5), `${tag}: the kurtosis ${signed(d.kurt)} against ${pc.kurt}`);
            ok(near(back(q1), pc.q1, 1e-9) && near(back(med), pc.median, 1e-9) && near(back(q3), pc.q3, 1e-9), `${tag}: the quartiles`);
            ok(d.modes.length === pc.modes.length && d.modes.every((s, i) => near(back(num(s)), pc.modes[i], 1e-9)), `${tag}: the modes`);
            ok(near(d.atMean.p, pc.atMean, 1e-9), `${tag}: the chance of the mean or more, ${d.atMean.p} against ${pc.atMean}`);
            const iqr = spec.money ? Math.exp(d.iqr.log) : d.iqr.v;
            ok(near(iqr, pc.q3 - pc.q1, 1e-9), `${tag}: the interquartile range`);
          }

          // sums in logs, for money at every setting: E[X^j] from the chances of the points
          if (spec.money) {
            // the chances in logs, straight from the binomial: far out they are too small for a double
            const lp = f >= 1 ? [Math.log1p(-Math.exp(k * Math.log(p))), k * Math.log(p)] : x.map((v, i) => logBinomPmf(k, i, p));
            const m = (j) => lse(x.map((v, i) => (v === -Infinity ? -Infinity : lp[i] + j * v)));
            const [a1, a2, a3, a4] = [1, 2, 3, 4].map(m);
            ok(near(mean, a1, 1e-9), `${tag}: the mean in logs`);
            const r2 = a2 - 2 * a1;
            const r3 = a3 - 3 * a1;
            const r4 = a4 - 4 * a1;
            // where the powers are far apart, the largest one is all that a double can tell apart
            if (r2 > 1e-6) {
              const l2 = r2 > 30 ? r2 : Math.log(Math.expm1(r2));
              ok(near(num(d.variance), 2 * a1 + l2, 1e-7), `${tag}: the variance in logs`);
              ok(near(num(d.cv), l2 / 2, 1e-7), `${tag}: the coefficient of variation in logs`);
              if (r4 > 80) {
                ok(near(d.skew.log, r3 - 1.5 * l2, 1e-7) && !d.skew.neg, `${tag}: the skewness in logs`);
                ok(near(d.kurt.log, r4 - 2 * l2, 1e-7), `${tag}: the kurtosis in logs`);
              }
            }
            // the nLab of Part 1.1 has the same mean and the same chance
            if (key === "Z" && f < 1) {
              ok(near(mean, logMean(n, f, p, o), 1e-9), `${tag}: the mean of nkit`);
              ok(near(d.atMean.p, chanceAtMean(n, f, p, o).p, 1e-9), `${tag}: the chance at the mean of nkit`);
            }
          }
          // the logs: the mean and the SD of the series' own formulas
          if (spec.log && f < 1) {
            const mu = growthAt(f, p, o);
            const sigma = coinSigma(f, p, o);
            const scale = key === "L" ? [n, Math.sqrt(n)] : key === "Wbar" ? [1, 1 / Math.sqrt(n)] : [1, 1];
            ok(near(mean, scale[0] * mu, 1e-9) && near(d.sd.v, scale[1] * sigma, 1e-9), `${tag}: mu and sigma`);
          }
        }

// --- what ties the variables together ---------------------------------------------------------------
for (const n of D.NS)
  for (const p of D.PS)
    for (const o of D.OS)
      for (const f of D.FS) {
        const tag = `n = ${n}, p = ${p}, o = ${o}, f = ${f}`;
        const [N, L, Wb, Z, S, V, W] = ["N", "L", "Wbar", "Z", "S", "V", "W"].map((key) => D.describe(key, n, p, o, f));
        const c = Math.log(D.START);
        // the fortune is 25 times the multiple
        for (const name of ["mean", "median", "q1", "q3", "sd"]) ok(near(num(S[name]), num(Z[name]) + c, 1e-9) || (num(S[name]) === -Infinity && num(Z[name]) === -Infinity), `${tag}: S is ${D.START} Z in its ${name}`);
        ok(near(num(S.variance), num(Z.variance) + 2 * c, 1e-9) || num(Z.variance) === -Infinity, `${tag}: the variance of S`);
        ok(S.cv.log === Z.cv.log && S.skew.log === Z.skew.log && S.kurt.log === Z.kurt.log, `${tag}: no start money changes the shape`);
        ok(near(S.atMean.p, Z.atMean.p, 1e-12), `${tag}: nor the chance of the mean`);
        // the middle of the money is the money of the middle: quartiles go through the log
        for (const name of ["median", "q1", "q3"]) ok(num(Z[name]) === num(L[name]) || near(num(Z[name]), num(L[name]), 1e-12), `${tag}: the ${name} of Z is e to the ${name} of L`);
        if (f < 1) {
          ok(near(num(Wb.mean) * n, num(L.mean), 1e-9) && near(num(Wb.median) * n, num(L.median), 1e-9), `${tag}: L is n times the average step`);
          // the number of heads decides all of them, so they share its median
          const m = num(N.median);
          ok(near(num(L.median), m * Math.log1p((o - 1) * f) + (n - m) * Math.log1p(-f), 1e-9), `${tag}: the median of L from the median of N`);
          ok(near(L.skew.v, N.skew.v, 1e-12) && near(L.kurt.v, N.kurt.v, 1e-12), `${tag}: L has the shape of N`);
        }
        // one toss
        ok(near(Math.exp(num(V.mean)), 1 + (p * o - 1) * f, 1e-12), `${tag}: the mean of V`);
        ok(near(Math.exp(num(V.variance)), o * o * f * f * p * (1 - p), 1e-9), `${tag}: the variance of V`);
        if (f < 1) ok(near(num(W.mean), growthAt(f, p, o), 1e-12), `${tag}: the mean of W`);
      }

// --- one toss of a fair coin has no skewness at all: the row reads 0, and never rounding noise ----------
for (const key of ["H", "V", "W", "Z", "S"])
  for (const o of D.OS)
    for (const f of D.FS) {
      const list = D.rows(key, 1, 0.5, o, f).list;
      const skew = list.find((r) => r.key === "skew").value;
      const kurt = list.find((r) => r.key === "kurt").value;
      ok(key === "W" && f >= 1 ? skew === "–" : skew === "0", `${key}, one toss of a fair coin, o = ${o}, f = ${f}: the skewness reads ${skew}`);
      ok(key === "W" && f >= 1 ? kurt === "–" : kurt === "1", `${key}, one toss of a fair coin, o = ${o}, f = ${f}: the kurtosis reads ${kurt}`);
    }
const dimmed = new Set(); // where the formula for the mode fails, all in
// no skewness or kurtosis is printed as a power of ten below one: that would be noise around 0
for (const key of D.VARS.map((v) => v.key))
  for (const n of D.NS)
    for (const p of D.PS)
      for (const o of D.OS)
        for (const f of D.FS) {
          const list = D.rows(key, n, p, o, f).list;
          for (const name of ["skew", "kurt"]) {
            const value = list.find((r) => r.key === name).value;
            ok(!/10⁻/.test(value), `${key}, n = ${n}, p = ${p}, o = ${o}, f = ${f}: ${name} reads ${value}`);
          }
          // a chance that is not 1 is not printed as 1
          const mode = list.find((r) => r.key === "mode");
          const d = D.describe(key, n, p, o, f);
          ok(!/chance (of each )?is 1(\.0+)?$/.test(mode.words) || d.support.count === 1, `${key}, n = ${n}, p = ${p}, o = ${o}, f = ${f}: the mode's words are "${mode.words}", and its chance is ${d.modeChance}`);
          // "–" always comes with its reason, and a reason only with "–"
          for (const r of list) ok((r.value === "–") === /^(none: |not used )/.test(r.words), `${key}, n = ${n}, p = ${p}, o = ${o}, f = ${f}: ${r.key} reads ${r.value}, with the words "${r.words}"`);
          // the formula for the mode gives the most likely value, and at a tie the larger one. It fails only
          // all in, and then the lab dims it.
          const h = d.k === 1 ? (p >= 0.5 ? 1 : 0) : Math.floor((n + 1) * p + 1e-9);
          const holds = D.modeHolds(d, n, p);
          const isTop = d.points.x.findIndex((v, i) => d.points.m[i] >= h) === Math.max(...d.at.modes);
          ok(holds === isTop, `${key}, n = ${n}, p = ${p}, o = ${o}, f = ${f}: at a tie the letters name the larger value`);
          ok(holds || f >= 1, `${key}, n = ${n}, p = ${p}, o = ${o}, f = ${f}: below 100% the formula for the mode holds`);
          if (!holds) dimmed.add(`n = ${n}, p = ${p}`);
          ok(holds !== /formula in letters fails/.test(mode.words) && mode.holds === holds, `${key}, n = ${n}, p = ${p}, o = ${o}, f = ${f}: the row of the mode says when its formula fails`);
          // the other formulas: for a log all in, each one is worked out in letters and compared with its row
          const spec = D.varOf(key);
          const q = 1 - p;
          const inLetters =
            spec.log && f >= 1
              ? { mean: -Infinity, variance: Infinity, sd: Infinity, skew: (q - p) / Math.sqrt(d.k * p * q), kurt: 3 + (1 - 6 * p * q) / (d.k * p * q), atMean: headsAtLeast(d.k, Math.ceil(d.k * p - 1e-9), p).p }
              : {};
          for (const r of list) {
            if (r.key === "mode") continue;
            const have = r.key === "atMean" ? d.atMean.p : d[r.key] && d[r.key].v;
            const want = r.key in inLetters ? have === inLetters[r.key] : true;
            ok(r.holds === want, `${key}, n = ${n}, p = ${p}, o = ${o}, f = ${f}: the formula for ${r.key} ${want ? "holds" : "fails"}, and the lab ${r.holds ? "shows" : "dims"} it`);
          }
          ok(/tie/.test(mode.words) === d.modes.length > 1, `${key}, n = ${n}, p = ${p}, o = ${o}, f = ${f}: the words say a tie exactly when two values tie`);
        }

ok([...dimmed].join("; ") === "n = 2, p = 0.7", `the formula for the mode fails at: ${[...dimmed].join("; ")}`);

// the letters of the drawing: at one toss of a fair coin they name the larger of the two values that tie
{
  const lab = fs.readFileSync(new URL("./distlab.js", import.meta.url), "utf8");
  ok((lab.match(/\\text\{ if \} p \\ge q/g) || []).length === 3 && !/\{ if \} p > q/.test(lab), "the modes of H, V and W: 'if p >= q', three times");
  ok(lab.includes("When two values tie for the mode, the letters name the larger one."), "the legend says which one the letters name");
  ok(lab.includes('classList.toggle("fg-dist-off", !row.holds)'), "the lab dims a formula exactly when its row does not hold");
  ok(lab.includes('shown.growth.set(f >= 1 ? "−∞" :') && D.rows("W", 1, 0.6, 2, 1).list.find((r) => r.key === "mean").value === "−∞", "all in, the tile for the growth rate reads what the mean of W reads");
}

// --- the bars, when values are gathered ---------------------------------------------------------------
{
  const d = D.describe("N", 1000, 0.5, 2, 0.2);
  for (const most of [10, 25, 60]) {
    const view = D.bars(d, most);
    ok(view.bars.length <= most && view.group === Math.ceil((view.to - view.from + 1) / most), `at most ${most} bars`);
    ok(view.bars.every((b, i) => i === 0 || b.lo === view.bars[i - 1].hi + 1), "gathered bars follow each other");
  }
}

// --- what the pages write ---------------------------------------------------------------------------
const read = (file) => fs.readFileSync(new URL(file, import.meta.url), "utf8").replace(/\s+/g, " ");
const page = read("../variables/index.qmd");
const says = (s) => ok(page.includes(s), `the variables page says: ${s}`);
const row = (key, n, p, o, f) => Object.fromEntries(D.rows(key, n, p, o, f).list.map((r) => [r.key, r.value]));
const reads = (key, n, p, o, f, want) => {
  const have = row(key, n, p, o, f);
  for (const [name, value] of Object.entries(want)) ok(have[name] === value, `${key}, n = ${n}, p = ${p}, o = ${o}, f = ${f}: ${name} reads ${have[name]}, the page needs ${value}`);
};
says("distLab()");
// the lab opens on the multiple after 100 tosses of the 60% coin, at the best stake
reads("Z", 100, 0.6, 2, 0.2, { mean: "×50.5", median: "×7.49", atMean: "0.18", skew: "108", kurt: "110,484" });
says("The mean is ×50.5, and the median is ×7.49.");
says("Only 18 games in 100 end at the mean or above it. The skewness of 108 and the kurtosis of 110,484 say why");
reads("L", 100, 0.6, 2, 0.2, { mean: "2.014", median: "2.014", skew: "−0.0408", kurt: "2.982" });
{
  // "The bars stay where they are": the multiple on its log scale and the total growth have the same bars
  const z = D.describe("Z", 100, 0.6, 2, 0.2);
  const l = D.describe("L", 100, 0.6, 2, 0.2);
  const zv = D.bars(z);
  const lv = D.bars(l);
  ok(zv.from === lv.from && zv.to === lv.to && zv.bars.length === lv.bars.length, "Z and L: the same bars are drawn");
  ok(zv.bars.every((b, i) => b.chance === lv.bars[i].chance && Math.abs(z.points.x[b.lo] - l.points.x[lv.bars[i].lo]) < 1e-12), "Z and L: each bar has the same chance, and stands at the log of the multiple");
  // "What moves is the mean: from the right of the heap onto the median"
  ok(z.mean.log > z.median.log + 1 && Math.abs(l.mean.v - l.median.v) < 5e-4, `the mean of Z is right of its median (${z.mean.log} against ${z.median.log}), and the mean of L is on it`);
  ok(Math.abs(z.median.log - (60 * Math.log(1.2) + 40 * Math.log(0.8))) < 1e-12, "the median of the multiple is the gambler in the middle, at 60 heads");
  // "In a long game the mean says little about your own game": from 20 tosses on, every longer game on the
  // buttons has a smaller chance of the mean or more. (Below 20 the few values make the chance jump about.)
  const long = D.NS.filter((n) => n >= 20);
  const at = long.map((n) => D.describe("Z", n, 0.6, 2, 0.2).atMean.p);
  ok(long.length === 6 && at.every((v, i) => i === 0 || v < at[i - 1]), `from 20 tosses on, the chance of the mean or more falls as n grows: ${at.map((v) => v.toFixed(4)).join(", ")}`);
}
says("The bars stay where they are, because the picture drew $Z_n$ on a log scale already. What moves is the mean: from the right of the heap onto the median.");
says("Both are 2.014. Counted in logs, the game is a bell: the skewness is −0.0408 and the kurtosis 2.982, and a bell curve has 0 and 3.");
reads("Z", 1000, 0.6, 2, 0.2, { mean: "×1.1 × 10¹⁷", median: "×5.6 × 10⁸", atMean: "0.001" });
says("The median is $5.6 \\times 10^8$ and the mean $1.1 \\times 10^{17}$. Now one game in a thousand ends at the mean or above it, and after 100 tosses it was 18 in 100. In a long game the mean says little about your own game.");
{
  const far = D.describe("Z", 1000, 0.6, 2, 0.2).atMean.p;
  ok(far > 0.0009 && far < 0.0011, `one game in a thousand: ${far}`);
}
reads("Z", 10, 0.6, 2, 1, { support: "×0 to ×1,024", mean: "×6.192", median: "×0" });
{
  const d = D.describe("Z", 10, 0.6, 2, 1);
  ok(d.points.c.length === 2 && Math.round(1000 * d.points.c[0]) === 994 && Math.round(1000 * d.points.c[1]) === 6, "all in for ten tosses: 994 games in 1,000 end with nothing");
  ok(d.atMean.p === d.points.c[1] || Math.abs(d.atMean.p - d.points.c[1]) < 1e-12, "and only the six reach the mean");
}
says("994 games in 1,000 end with nothing, and the other six end at ×1,024. The mean is ×6.192, and no game ends there.");
reads("Z", 100, 0.25, 5, 0.05, { median: "×2.036" });
reads("Z", 100, 0.25, 5, 0.2, { median: "×0.13", mean: "×131.5" });
{
  const bet = betSummary(0.25, 5, 0.2);
  ok(Math.abs(0.25 * 5 - 1 - 0.25) < 1e-12 && Math.abs(bet.best - 0.0625) < 1e-12, "the long shot: an edge of 25%, a best stake of 6.25%");
  ok(bet.brink < 0.2 && bet.growth < 0 && betSummary(0.25, 5, 0.05).growth > 0, "20% is past its brink, and 5% is not");
  const lost = 1 - Math.exp(D.describe("Z", 100, 0.25, 5, 0.2).median.log);
  ok(Math.round(100 * lost) === 87, `the gambler in the middle has lost 87% (${lost})`);
  ok(Math.abs(betSummary(0.6, 2, 0.2).best - 0.2) < 1e-12, "20% is the best stake of the 60% coin at even money");
}
says("Its edge is 25%, but its best stake is only 6.25%. At a stake of 5% the median is ×2.036. At 20%, the best stake of the 60% coin at even money, the median is ×0.13, while the mean is ×131.5.");
says("The gambler in the middle has lost 87% of their money on a bet with a large edge, because the stake is past the brink.");

console.log(`${checks - fails}/${checks} checks passed, over ${settings.toLocaleString("en-US")} settings`);
process.exit(fails ? 1 : 0);
