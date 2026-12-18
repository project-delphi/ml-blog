// Checks Part 3's widget, "Where did the average go?": every average the tiles report,
// the long run at every point the u slider allows, Fatou's verdicts, and the numbers the
// prose quotes from the widget.
//   node series/favorable-games/widgets/check_part3.mjs
// The analytic answers in favkit.js are compared with brute force: areas by the midpoint
// rule, long runs by following each point for 20,000 steps.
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
const KINDS = ["bump", "block", "below"];
const NMAX = 60; // the step slider runs 1..60
const US = Array.from({ length: 99 }, (_, i) => Number(((i + 1) / 100).toFixed(2))); // 0.01..0.99

// --- the average is the area under the graph ---------------------------------------------
// Midpoint rule: exact away from the jumps, off by at most one cell's height per jump.
const GRID = 200000;
function area(kind, n) {
  let s = 0;
  for (let i = 0; i < GRID; i++) s += K.seqValue(kind, n, (i + 0.5) / GRID);
  return s / GRID;
}
for (const kind of KINDS) {
  for (let n = 1; n <= NMAX; n++) {
    ok(near(area(kind, n), K.seqMean(kind, n), 2 * n / GRID + 1e-12), `area of ${kind} at n=${n}`);
  }
}

// --- the sliding block passes over every point exactly once per level ---------------------
for (let k = 1; k <= 12; k++) {
  for (const u of US) {
    let hits = 0;
    for (let j = 0; j < k; j++) hits += K.seqValue("block", (k * (k - 1)) / 2 + j + 1, u);
    ok(hits === 1, `block level ${k} covers u=${u} once`);
  }
}
for (let n = 1; n <= 200; n++) {
  const { k, j } = K.blockStep(n);
  ok(j >= 0 && j < k && (k * (k - 1)) / 2 + j + 1 === n, `blockStep(${n})`);
}

// --- the long run at every point the slider allows ----------------------------------------
const H = 20000;
for (const kind of KINDS) {
  for (const u of US) {
    let lo = Infinity;
    let hi = -Infinity;
    for (let n = H / 2; n <= H; n++) {
      const v = K.seqValue(kind, n, u);
      lo = Math.min(lo, v);
      hi = Math.max(hi, v);
    }
    const lim = K.seqLimits(kind);
    ok(lo === lim.inf && hi === lim.sup, `${kind} at u=${u}: tail range [${lo}, ${hi}]`);
  }
}

// --- the averages in the long run, and Fatou's verdict -------------------------------------
ok(K.seqMean("bump", NMAX) === 1 && K.meanLiminf("bump") === 1, "the bump's average stays 1");
ok(K.seqMean("below", NMAX) === -1 && K.meanLiminf("below") === -1, "the upside-down bump's stays -1");
ok(near(K.seqMean("block", 5050), 1 / 100, 1e-15) && K.meanLiminf("block") === 0, "the block's falls like 1/k");
ok(K.fatouCheck("bump").holds && K.fatouCheck("bump").right === 1, "Fatou: bump 0 <= 1 holds");
ok(K.fatouCheck("block").holds && K.fatouCheck("block").right === 0, "Fatou: block 0 <= 0 holds");
ok(!K.fatouCheck("below").holds && K.fatouCheck("below").right === -1, "Fatou: below 0 <= -1 fails");

// --- what the prose tells the reader they will see ------------------------------------------
const path = (kind, u) => K.seqPath(kind, u, NMAX);
const eq = (a, b) => JSON.stringify(a) === JSON.stringify(b);
// "At u = 0.30 the lower panel climbs 1, 2, 3 and drops to 0 at step 4 for good."
ok(eq(path("bump", 0.3).slice(0, 4), [1, 2, 3, 0]) && path("bump", 0.3).slice(3).every((v) => v === 0), "bump at u = 0.30");
// "at u = 0.05 the path reaches 19 and drops to 0 at step 20"
const p05 = path("bump", 0.05);
ok(p05[18] === 19 && Math.max(...p05) === 19 && p05.slice(19).every((v) => v === 0), "bump at u = 0.05");
// the climb always ends inside the 60 steps the panel shows, at every u the slider allows
for (let i = 5; i <= 95; i++) {
  const u = i / 100;
  ok(path("bump", u)[NMAX - 1] === 0 && path("below", u)[NMAX - 1] === 0, `the bumps leave u=${u} by step 60`);
  // the block comes back to 1 in every sweep the panel shows: levels 1..10 end at step 55
  let hits = 0;
  for (let n = 1; n <= 55; n++) hits += K.seqValue("block", n, u);
  ok(hits === 10, `the block passes u=${u} once a sweep`);
}
// the tiles, at every setting of the three controls
for (const kind of KINDS) {
  for (let n = 1; n <= NMAX; n++) {
    for (let i = 5; i <= 95; i++) {
      const t = K.fatouTiles(kind, n, i / 100);
      ok(Object.values(t).every((s) => typeof s === "string" && s.length > 0 && s.length <= 18 && !/NaN|Infinity|undefined/.test(s)), `tiles ${kind} n=${n} u=${i / 100}: ${JSON.stringify(t)}`);
    }
  }
}
// "The last tile reads 0 ≤ 1", "holds with nothing to spare, 0 ≤ 0", and the bump below zero breaks it
ok(K.fatouTiles("bump", 5, 0.3).fatou === "0 ≤ 1: holds", "verdict, bump");
ok(K.fatouTiles("block", 5, 0.3).fatou === "0 ≤ 0: holds", "verdict, block");
ok(K.fatouTiles("below", 5, 0.3).fatou === "0 ≤ −1: fails", "verdict, below");
ok(K.fatouTiles("bump", 37, 0.3).average === "1" && K.fatouTiles("below", 37, 0.3).average === "−1", "the bumps' averages stay ±1");
ok(K.fatouTiles("block", 60, 0.3).average === "1/11", "the block's average at step 60");
ok(K.fatouTiles("bump", 3, 0.3).value === "3" && K.fatouTiles("below", 3, 0.3).value === "−3", "X_3(0.3)");

console.log(`${checks - fails}/${checks} checks passed`);
process.exit(fails ? 1 : 0);
