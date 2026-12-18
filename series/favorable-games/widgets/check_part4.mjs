// Checks Part 4's widget, "Buy low, sell high": the exact average upcrossing count against
// brute force and simulation, the upcrossing inequality at every band the sliders offer,
// the highlighted rival's trace, and the numbers the prose quotes from the widget.
//   node series/favorable-games/widgets/check_part4.mjs
import * as K from "./favkit.js";

let fails = 0;
let checks = 0;
function ok(cond, what) {
  checks++;
  if (!cond) {
    fails++;
    if (fails <= 30) console.log(`FAIL ${what}`);
  }
}
const near = (a, b, tol) => Math.abs(a - b) <= tol;
const N = 2000; // the lab's horizon
const P = 0.6;

const BANDS = [];
for (const a of K.BAND_BOTTOMS) for (const b of K.BAND_TOPS) if (b > a) BANDS.push([a, b]);

// --- the slider lists ---------------------------------------------------------------------
const ascending = (xs) => xs.every((v, i) => i === 0 || v > xs[i - 1]);
ok(ascending(K.BAND_BOTTOMS) && ascending(K.BAND_TOPS), "band lists ascend");
ok(K.BAND_BOTTOMS.indexOf(0.5) >= 0 && K.BAND_TOPS.indexOf(1) >= 0, "default band 0.5 to 1 is on the sliders");
for (const v of [0.8, 2]) ok(K.BAND_BOTTOMS.includes(v), `bottom ${v} on the slider`);
for (const v of [1, 4]) ok(K.BAND_TOPS.includes(v), `top ${v} on the slider`);
for (const a of K.BAND_BOTTOMS) ok(K.BAND_TOPS.some((b) => b > a), `some top above ${a}`);
for (const b of K.BAND_TOPS) ok(K.BAND_BOTTOMS.some((a) => a < b), `some bottom below ${b}`);

// --- the switch, written out a second time, for brute force -------------------------------
function countSwitch(logPath, a, b) {
  const la = Math.log(a);
  const lb = Math.log(b);
  let on = logPath[0] <= la;
  let count = 0;
  const completions = [];
  for (let k = 1; k < logPath.length; k++) {
    if (on && logPath[k] >= lb) {
      count++;
      completions.push(k);
      on = false;
    } else if (!on && logPath[k] <= la) on = true;
  }
  return { count, completions };
}

// --- exact average against all 2^n toss sequences ------------------------------------------
const SMALL = 12;
const STAKES = [0, 0.1, 0.2, 0.3, 0.5, 0.6, 0.8, 1];
const SMALL_BANDS = [[0.5, 1], [0.8, 1], [2, 4], [0.5, 0.6], [1, 1.1], [0.05, 8], [0.9, 1], [0.25, 0.3]];
for (const f of STAKES) {
  const { u, d } = K.ratioSteps(f, P);
  for (const [a, b] of SMALL_BANDS) {
    const exact = K.averageUpcrossings(f, a, b, SMALL, P);
    const brute = new Float64Array(SMALL + 1);
    for (let mask = 0; mask < 1 << SMALL; mask++) {
      const path = new Float64Array(SMALL + 1);
      let h = 0;
      let chance = 1;
      for (let k = 1; k <= SMALL; k++) {
        const head = (mask >> (k - 1)) & 1;
        h += head;
        chance *= head ? P : 1 - P;
        path[k] = K.logRatio(h, k, u, d);
      }
      const { completions } = countSwitch(path, a, b);
      for (const c of completions) for (let n = c; n <= SMALL; n++) brute[n] += chance;
      ok(K.upcrossingTrace(path, a, b).count === completions.length, `trace count f=${f} [${a},${b}] mask ${mask}`);
    }
    for (let n = 0; n <= SMALL; n++) ok(near(exact[n], brute[n], 1e-12), `exact = brute force at f=${f} [${a},${b}] n=${n}`);
  }
}

// --- the upcrossing inequality at every band, for a spread of stakes ------------------------
const SWEEP = [0, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.6, 0.8, 1];
let tightest = 0;
for (const f of SWEEP) {
  for (const [a, b] of BANDS) {
    const avg = K.averageUpcrossings(f, a, b, N, P);
    const bound = a / (b - a);
    let rises = avg[0] === 0;
    let under = true;
    for (let n = 1; n <= N; n++) {
      if (avg[n] < avg[n - 1] - 1e-15) rises = false;
      if (avg[n] > bound + 1e-9) under = false;
      if (!Number.isFinite(avg[n])) under = false;
    }
    ok(rises, `average rises with n at f=${f} [${a},${b}]`);
    ok(under, `average stays under a/(b - a) at f=${f} [${a},${b}]`);
    if (f === 0.2) ok(avg[N] === 0, `Kelly's own stake never crosses [${a},${b}]`);
    // a band above the start: every crossing needs a climb to b, the first from 1 (Ville)
    if (a >= 1) ok(avg[N] <= 1 / (b - a) + 1e-9, `band above the start under 1/(b - a) at f=${f} [${a},${b}]`);
    tightest = Math.max(tightest, avg[N] / bound);
  }
}
console.log(`closest approach to the bound over the sweep: ${(100 * tightest).toFixed(1)}% of it`);

// --- simulation agrees with the exact average ---------------------------------------------
{
  const M = 20000;
  const paths = K.ratioPaths(0.3, N, M, 424242, P);
  const counts = paths.map((p) => K.upcrossingTrace(p, 0.5, 1).count);
  const mean = counts.reduce((s, c) => s + c, 0) / M;
  const sd = Math.sqrt(counts.reduce((s, c) => s + (c - mean) ** 2, 0) / (M - 1));
  const exact = K.averageUpcrossings(0.3, 0.5, 1, N, P)[N];
  ok(Math.abs(mean - exact) < 4 * sd / Math.sqrt(M), `simulation ${mean.toFixed(4)} vs exact ${exact.toFixed(4)}`);
  // the band from 2 to 4: a first crossing needs a climb from 1 to 4, chance at most 1/4
  const counts24 = paths.map((p) => K.upcrossingTrace(p, 2, 4).count);
  const anyCross = counts24.filter((c) => c > 0).length / M;
  ok(anyCross <= 0.25 + 4 * Math.sqrt(0.25 * 0.75 / M), `share crossing [2,4] at least once ${anyCross.toFixed(4)} <= 1/4`);
}

// --- the highlighted rival's trace holds together at every setting -------------------------
for (const f of [0, 0.15, 0.3, 0.45, 0.6, 0.8, 1]) {
  const paths = K.ratioPaths(f, N, 12, 1962, P);
  for (const [a, b] of BANDS) {
    const la = Math.log(a);
    const lb = Math.log(b);
    const t = K.upcrossingTrace(paths[0], a, b);
    ok(t.count === t.completions.length && t.count === t.stretches.filter((s) => s[2]).length, `trace tallies at f=${f} [${a},${b}]`);
    let lastEnd = -1;
    t.stretches.forEach(([s, e, sold], i) => {
      const p = paths[0];
      ok(p[s] <= la && s > lastEnd, `stretch buys at or below a at f=${f} [${a},${b}]`);
      if (sold) ok(p[e] >= lb, `stretch sells at or above b at f=${f} [${a},${b}]`);
      else ok(i === t.stretches.length - 1 && e === N, `only the last stretch is open at f=${f} [${a},${b}]`);
      for (let k = s + 1; k < e; k++) if (p[k] >= lb) ok(false, `held past b at f=${f} [${a},${b}] k=${k}`);
      // after a sale the next buy is the first visit at or below a
      if (lastEnd >= 0) for (let k = lastEnd + 1; k < s; k++) if (p[k] <= la) ok(false, `missed a buy at f=${f} [${a},${b}] k=${k}`);
      lastEnd = e;
    });
  }
}

// --- the stakes the slider offers never produce NaN ------------------------------------------
for (let i = 0; i <= 100; i++) {
  const f = i / 100;
  const { u, d } = K.ratioSteps(f, P);
  for (const [h, k] of [[0, 0], [0, 1], [1, 1], [5, 9], [2000, 2000], [0, 2000], [1000, 2000]]) {
    ok(!Number.isNaN(K.logRatio(h, k, u, d)), `logRatio(${h}, ${k}) at f=${f}`);
  }
}

// --- the numbers the prose quotes ------------------------------------------------------------
{
  const lab = K.upcrossingLab(0.3, 0.5, 1, { N, nPaths: 12, seed: 1962 });
  ok(lab.tiles.bound === "1.00", `default bound tile ${lab.tiles.bound}`);
  ok(lab.tiles.average === "0.82", `default average tile ${lab.tiles.average}`);
  ok(lab.tiles.path === "2", `highlighted rival crosses twice (${lab.tiles.path})`);
  const [s3, e3, sold3] = lab.trace.stretches[2] || [];
  ok(lab.trace.stretches.length === 3 && !sold3 && e3 === N && s3 >= 280 && s3 <= 320,
    `third purchase near toss 300 and still held at 2,000 (${JSON.stringify(lab.trace.stretches)})`);
  // "then sinks out of the panel without climbing back to 1": ends below the panel's floor of 0.001
  const p0 = lab.paths[0];
  ok(p0[N] < Math.log(0.001) && Math.max(...p0.slice(s3)) < 0,
    `highlighted rival ends at ${(p0[N] / Math.LN10).toFixed(2)} in log10, never back to 1 after the third buy`);
  // "Every rival now starts below the band, so the trader buys at once"
  const aboveTrace = K.upcrossingLab(0.3, 2, 4, { N, nPaths: 12, seed: 1962 }).trace;
  ok(aboveTrace.stretches.length > 0 && aboveTrace.stretches[0][0] === 0, "band 2 to 4: the trader buys at toss 0");
  // "climbs quickly over the first few hundred tosses, then more and more slowly"
  const avg = lab.average;
  const gains = [0, 500, 1000, 1500].map((n) => avg[n + 500] - avg[n]);
  ok(gains.every((g, i) => i === 0 || g < gains[i - 1]), `each 500 tosses adds less: ${gains.map((g) => g.toFixed(3))}`);
  ok(avg[300] > 0.4 * avg[N], `most of the climb is early: ${avg[300].toFixed(3)} at toss 300`);
  const narrow = K.upcrossingLab(0.3, 0.8, 1, { N, nPaths: 12, seed: 1962 });
  ok(narrow.tiles.bound === "4.00" && narrow.tiles.average === "2.60", `band 0.8 to 1: ${narrow.tiles.bound}, ${narrow.tiles.average}`);
  const above = K.upcrossingLab(0.3, 2, 4, { N, nPaths: 12, seed: 1962 });
  ok(above.tiles.bound === "1.00" && above.tiles.average === "0.43", `band 2 to 4: ${above.tiles.bound}, ${above.tiles.average}`);
  for (const [a, b] of BANDS) {
    const kelly = K.upcrossingLab(0.2, a, b, { N, nPaths: 12, seed: 1962 });
    ok(kelly.tiles.average === "0.00" && kelly.tiles.path === "0", `Kelly's stake crosses nothing in [${a},${b}]`);
  }
}

console.log(`${checks - fails}/${checks} checks pass`);
if (fails) process.exit(1);
