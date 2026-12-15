/* Sweeps the widget controls and prints every number the post quotes from the
 * widget, so the prose can be checked against the model rather than against one
 * screenshot. Run from the repo root:
 *
 *   node posts/kmeans-triangle-codes/src/check_model.js
 *
 * Everything here goes through model.js, the same functions widgets.js calls.
 */
"use strict";
const fs = require("fs");
const path = require("path");
const vm = require("vm");
const assert = require("assert");
const M = require("../model.js");

const DATA = path.join(__dirname, "..", "widget-data", "data.js");
const sandbox = { window: {} };
vm.runInNewContext(fs.readFileSync(DATA, "utf8"), sandbox);
const D = sandbox.window.WK_DATA.triangles;

const f = (x, d = 3) => Number(x).toFixed(d);
const pts = D.points;
const bounds = D.bounds;

function stats(xs) {
  return { mean: xs.reduce((a, b) => a + b, 0) / xs.length,
    min: Math.min(...xs), max: Math.max(...xs) };
}

console.log(`data: ${pts.length} points, K = ${D.ks[0]}..${D.ks[D.ks.length - 1]}, ` +
  `bounds [${bounds.join(", ")}]`);

// ------------------------------------------------- active fraction by K
console.log("\nActive fraction a(x)/K over the 400 points (mean threshold | median threshold)");
console.log("   K   mean      min    max   |  median (must be floor(K/2)/K)   | mean mu-m   | a > K/2 on grid");
for (const K of D.ks) {
  const C = D.centroids[String(K)];
  const zm = pts.map((p) => M.distances(p, C));
  const aMean = zm.map((z) => M.activeCount(z, "mean") / K);
  const aMed = zm.map((z) => M.activeCount(z, "median") / K);
  const expect = Math.floor(K / 2) / K;
  for (const v of aMed) assert(Math.abs(v - expect) < 1e-12,
    `K=${K}: a/K under the median is ${v}, expected ${expect}`);
  const s = stats(aMean), sMed = stats(aMed);
  const gap = zm.map((z) => M.mu(z) - M.median(z)).reduce((a, b) => a + b, 0) / zm.length;
  const g = M.grid(C, 200, 200, bounds, (x, y, z) => (M.activeCount(z, "mean") > K / 2 ? 1 : 0));
  const over = g.values.flat().reduce((a, b) => a + b, 0) / (200 * 200);
  console.log(`  ${String(K).padStart(2)}  ${f(s.mean)}  ${f(s.min, 3)}  ${f(s.max, 3)}  |  ` +
    `${f(sMed.mean, 3)} (${f(sMed.min, 3)}-${f(sMed.max, 3)})` +
    " ".repeat(Math.max(1, 20 - f(sMed.mean, 3).length)) +
    `|  ${f(gap, 4)}  | ${f(over, 4)}`);
}

// ---------------------------------------------------------- the probe
console.log(`\nDefault probe position [${M.PROBE.join(", ")}] (on the Voronoi boundary of two K = 8 centroids)`);
for (const K of [8]) {
  const C = D.centroids[String(K)];
  const z = M.distances(M.PROBE, C);
  const code = M.triangle(z);
  const sigma = M.sigmaFor(pts, C);
  console.log(`  K = ${K}: z = [${z.map((v) => f(v, 2)).join(", ")}]`);
  console.log(`    mu(z) = ${f(M.mu(z))}   m(z) = ${f(M.median(z))}   sigma = ${f(sigma)}`);
  console.log(`    f = [${code.map((v) => f(v, 2)).join(", ")}]`);
  console.log(`    a = ${M.activeCount(z, "mean")} of ${K} (mean), ` +
    `${M.activeCount(z, "median")} of ${K} (median), ` +
    `nearest centroid ${z.indexOf(Math.min(...z)) + 1}`);
  console.log(`    ||f||_1 = ${f(M.l1(z), 4)}   (K/2)*MAD = ${f(M.l1Identity(z), 4)}`);
  console.log(`    rbf (sigma) = [${M.rbf(z, sigma).map((v) => f(v, 2)).join(", ")}]`);
  assert.strictEqual(M.activeCount(z, "mean"), 2, "probe should show two active units at K = 8");
}

// ------------------------------------------- the L1 identity, 1000 points
function mulberry32(a) {
  return function () {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const rng = mulberry32(20261215);
const random = [];
for (let n = 0; n < 1000; n++) {
  random.push([bounds[0] + (bounds[1] - bounds[0]) * rng(),
    bounds[2] + (bounds[3] - bounds[2]) * rng()]);
}
let worstMean = 0, worstMedian = 0;
for (const K of D.ks) {
  const C = D.centroids[String(K)];
  for (const p of random) {
    const z = M.distances(p, C);
    worstMean = Math.max(worstMean, Math.abs(M.l1(z) - M.l1Identity(z)));
    worstMedian = Math.max(worstMedian,
      Math.abs(M.triangleMedian(z).reduce((a, b) => a + b, 0) - M.l1Identity(z)));
  }
}
console.log(`\n||f||_1 = (K/2) MAD over 1000 random points x 15 values of K: ` +
  `max |error| = ${worstMean.toExponential(2)}`);
assert(worstMean < 1e-9, "the mean-threshold identity must hold to 1e-9");
console.log(`  same comparison for the median code (identity does not hold): ` +
  `max |error| = ${worstMedian.toExponential(2)}`);

// --------------------------------------------- sigma and one-hot sanity
console.log("\nRBF sigma (median nearest-centroid distance over the 400 points) by K");
console.log("  " + D.ks.map((K) => `${K}:${f(M.sigmaFor(pts, D.centroids[String(K)]), 2)}`).join("  "));

// ------------------------------------------------- the nudge widget
{
  const C = D.centroids["8"];
  const P = M.PATH;
  const cuts = M.boundaries(C);
  console.log("\nNudge widget: x on the line x2 = " + P.y + ", x1 from " + P.from + " to " + P.to + ", K = 8");
  console.log("  cells along the line: " + [cuts[0].left + 1].concat(cuts.map((c) => c.right + 1)).join(" -> ") +
    "; boundaries at x1 = " + cuts.map((c) => f(c.s, 3)).join(", "));
  assert.deepStrictEqual([cuts[0].left + 1].concat(cuts.map((c) => c.right + 1)), [2, 6, 1, 7]);
  const read = (s, d) => {
    const za = M.distances(M.onPath(s), C), zb = M.distances(M.onPath(s + d), C);
    const fa = M.triangle(za), fb = M.triangle(zb);
    return { cellA: M.nearest(za) + 1, cellB: M.nearest(zb) + 1,
      dh: M.l1Diff(M.onehot(za), M.onehot(zb)), df: M.l1Diff(fa, fb), dk: M.maxDiff(fa, fb),
      l1: fa.reduce((u, v) => u + v, 0), fa, fb };
  };
  const st = read(P.start, P.nudge);
  console.log(`  start x1 = ${P.start}, delta = ${P.nudge}: cell ${st.cellA} -> ${st.cellB}, one-hot entries changed ${st.dh}`);
  console.log(`    f(x)     = [${st.fa.map((v) => f(v, 2)).join(", ")}]`);
  console.log(`    f(x + d) = [${st.fb.map((v) => f(v, 2)).join(", ")}]`);
  console.log(`    ||df||_1 = ${f(st.df)} (${(100 * st.df / st.l1).toFixed(0)}% of ||f||_1 = ${f(st.l1)}), max |df_k| = ${f(st.dk)}`);
  assert(st.cellA === 6 && st.cellB === 1 && st.dh === 2);
  // |f_k(x) - f_k(x')| <= |mu - mu'| + |z_k - z_k'| <= 2 ||x - x'||, at every position and nudge.
  console.log("  nudge   max|df_k|/delta   mean ||df||_1 crossing a boundary | inside one cell");
  for (const d of [0.01, 0.05, 0.1, 0.2, 0.5]) {
    let worst = 0;
    const cross = [], inside = [];
    for (let i = 0; i <= 4000; i++) {
      const s = P.from + (i / 4000) * (P.to - d - P.from);
      const r = read(s, d);
      worst = Math.max(worst, r.dk / d);
      (r.dh > 0 ? cross : inside).push(r.df);
    }
    const mean = (xs) => xs.reduce((u, v) => u + v, 0) / xs.length;
    console.log(`  ${d.toFixed(2).padStart(5)}   ${f(worst).padStart(15)}   ${f(mean(cross)).padStart(32)} | ${f(mean(inside))}`);
    assert(worst <= 2 + 1e-9, `triangle feature moved more than 2 delta at delta = ${d}`);
  }
}

console.log("\nall checks passed");
