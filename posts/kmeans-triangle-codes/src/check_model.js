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

// ------------------------------------------ the threshold explorer
// Each reading the post's "Threshold explorer" bullets quote, asserted at the
// precision the prose prints.
{
  const C = D.centroids["8"];
  const read = (p) => {
    const z = M.distances(p, C), code = M.triangle(z);
    return { z, code, mu: M.mu(z), a: M.activeCount(z, "mean"), l1: M.l1(z) };
  };
  const near = (x, want, d) => assert.strictEqual(f(x, d), want, `${f(x, d)} != ${want}`);
  console.log("\nThreshold explorer, K = 8 (centroid numbers are 1-based)");

  const st = read(M.PROBE);
  console.log(`  start: z1 = z6 = ${f(st.z[0], 2)}, mu = ${f(st.mu, 2)}, f1 = f6 = ${f(st.code[0], 2)}, a = ${st.a}`);
  near(st.z[0], "0.54", 2); near(st.z[5], "0.54", 2); near(st.mu, "1.29", 2);
  near(st.code[0], "0.75", 2); near(st.code[5], "0.75", 2);
  assert.strictEqual(st.a, 2);

  // 0.05 either side of the boundary, along the line from centroid 6 to centroid 1
  const u = [C[0][0] - C[5][0], C[0][1] - C[5][1]], n = Math.hypot(u[0], u[1]);
  const side = (t) => read([M.PROBE[0] + t * u[0] / n, M.PROBE[1] + t * u[1] / n]);
  const to1 = side(0.05), to6 = side(-0.05);
  console.log(`  0.05 towards centroid 1: (f1, f6) = (${f(to1.code[0], 2)}, ${f(to1.code[5], 2)}); ` +
    `towards centroid 6: (${f(to6.code[0], 2)}, ${f(to6.code[5], 2)})`);
  near(to1.code[0], "0.80", 2); near(to1.code[5], "0.70", 2);
  near(to6.code[0], "0.70", 2); near(to6.code[5], "0.80", 2);

  const on6 = read(C[5]);
  console.log(`  on centroid 6: z6 = ${f(on6.z[5], 2)}, f6 = mu = ${f(on6.mu, 2)}, a = ${on6.a}, ||f||_1 = ${f(on6.l1)}`);
  assert.strictEqual(on6.z[5], 0); near(on6.code[5], f(on6.mu, 2), 2);
  near(on6.mu, "1.36", 2); assert.strictEqual(on6.a, 4); near(on6.l1, "1.885", 3);

  const corner = read([bounds[1], bounds[3]]);
  console.log(`  top-right corner: a = ${corner.a}, ||f||_1 = ${f(corner.l1)}`);
  assert.strictEqual(corner.a, 3); near(corner.l1, "2.425", 3);
  assert(corner.l1 > on6.l1, "the corner's code should outweigh the code on centroid 6");

  // a/K over the plot, on the widget's own 40 x 40 background grid, and over the points
  const g = M.grid(C, 40, 40, bounds, (x, y, z) => M.activeCount(z, "mean") / 8);
  const flat = g.values.flat();
  const overPts = stats(pts.map((p) => M.activeCount(M.distances(p, C), "mean") / 8));
  console.log(`  a/K over the plot: ${Math.min(...flat)} to ${Math.max(...flat)}; mean over the 400 points ${f(overPts.mean)}`);
  assert.strictEqual(Math.min(...flat), 0.25); assert.strictEqual(Math.max(...flat), 0.625);
  near(overPts.mean, "0.502", 3);
}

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
