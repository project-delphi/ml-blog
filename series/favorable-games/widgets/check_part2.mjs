// Checks Part 2's widget, "Kelly's fraction and the critical fraction over the chance and
// the odds": the numbers the prose quotes from it, the tiles at every slider setting, and
// every point the scene draws, for NaN, Infinity and heights off the box.
//   node series/favorable-games/widgets/check_part2.mjs
// The widget computes every tile and every height with the favkit.js functions called
// here, so this script sees exactly what a reader sees.
import * as K from "./favkit.js";

let fails = 0;
let checks = 0;
function ok(cond, what) {
  checks++;
  if (!cond) {
    fails++;
    console.log(`FAIL ${what}`);
  }
}
const near = (a, b, tol) => Math.abs(a - b) <= tol;

// The tiles show oddsAfterCut(o, c) and, from those odds, breakEvenChance, kellyAtOdds,
// criticalAtOdds and growthAtOdds, at these digits.
function tilesAt(p, o, c) {
  const oc = K.oddsAfterCut(o, c);
  const g = K.growthAtOdds(p, oc);
  const fc = K.criticalAtOdds(p, oc);
  return {
    odds: oc.toFixed(3),
    even: oc >= 1 ? K.breakEvenChance(oc).toFixed(3) : "above 1",
    f: K.kellyAtOdds(p, oc).toFixed(3),
    fc: fc > 0.9995 ? "above 0.999" : fc.toFixed(3),
    g: g > 0 ? "+" + g.toFixed(4) : "0",
  };
}
const tileCase = (p, o, c, want, what) => {
  const t = tilesAt(p, o, c);
  const good = Object.keys(want).every((k) => t[k] === want[k]);
  console.log(`p=${p} o=${o} c=${c}: odds ${t.odds}, break-even ${t.even}, f* ${t.f}, f_c ${t.fc}, growth ${t.g}`);
  ok(good, what);
};

// --- the claims in the prose, in the order the post makes them ---------------------------

// "At even money ... the Kelly fraction is the edge itself, f*(p, 2) = 2p - 1 = p - q", and
// f*(p, o) = (po - 1)/(o - 1) = p - q/(o - 1)
for (const p of [0.51, 0.6, 0.75, 0.95]) {
  ok(near(K.kellyAtOdds(p, 2), K.kellyFraction(p), 1e-12), `at even money f*(p, 2) is p - q (p=${p})`);
  for (const o of [1.5, 2.5, 3, 4.25]) {
    if (p * o > 1) ok(near(K.kellyAtOdds(p, o), p - (1 - p) / (o - 1), 1e-12), `(po - 1)/(o - 1) = p - q/(o - 1) at p=${p} o=${o}`);
  }
}
// "At two to one the same coin deserves (3 x 0.6 - 1)/2 = 0.4, twice as much."
ok(near((3 * 0.6 - 1) / 2, 0.4, 1e-12) && near(K.kellyAtOdds(0.6, 3), 0.4, 1e-12), "the 60% coin at two to one: 0.4");
// "At even money it is 1/2, but at two to one it is 1/3 ... (3 x 0.4 - 1)/2 = 0.1"
ok(near(K.breakEvenChance(2), 0.5, 1e-12) && near(K.breakEvenChance(3), 1 / 3, 1e-12), "break-even 1/2 and 1/3");
ok(near(K.kellyAtOdds(0.4, 3), 0.1, 1e-12), "the 40% coin at two to one: 0.1");
// "On the 60% coin it is 0.0201 per toss at even money and 0.1483 at two to one."
ok(K.growthAtOdds(0.6, 2).toFixed(4) === "0.0201" && K.growthAtOdds(0.6, 3).toFixed(4) === "0.1483", "mu* 0.0201 and 0.1483");
// mu*(p, o) = p log(po) + q log(qo/(o - 1)) is the growth at f*
for (const [p, o] of [[0.6, 2], [0.6, 3], [0.4, 3], [0.25, 5], [0.9, 1.5]]) {
  const q = 1 - p;
  ok(near(K.growthAtOdds(p, o), p * Math.log(p * o) + q * Math.log((q * o) / (o - 1)), 1e-12), `mu* closed form at p=${p} o=${o}`);
}
// "A 5% cut turns even money into odds of 2/1.05 = 1.905."
ok((2 / 1.05).toFixed(3) === "1.905" && K.oddsAfterCut(2, 0.05).toFixed(3) === "1.905", "a 5% cut: odds 1.905");
// "On the 60% coin the critical fraction is 0.389 at even money and 0.746 at two to one;
// the 40% coin at two to one has 0.1 and 0.204; and the 45% coin at even money has no
// edge, so both fractions are 0."
ok(K.criticalAtOdds(0.6, 2).toFixed(3) === "0.389", "f_c 0.389");
ok(K.criticalAtOdds(0.6, 3).toFixed(3) === "0.746", "f_c 0.746");
ok(K.criticalAtOdds(0.4, 3).toFixed(3) === "0.204", "f_c 0.204");
ok(K.criticalAtOdds(0.45, 2) === 0 && K.kellyAtOdds(0.45, 2) === 0, "no edge, both fractions 0");
ok(near(K.criticalAtOdds(0.6, 2), K.criticalFraction(0.6), 1e-12), "at even money criticalAtOdds is the coin's critical fraction");
// "the bracket equals 1 + po(o - 2), which is o - 1 at break-even"
for (const [p, o] of [[0.6, 2], [0.4, 3], [0.25, 5], [0.7, 1.4]]) {
  const q = 1 - p;
  ok(near(p * (o - 1) ** 2 + q, 1 + p * o * (o - 2), 1e-12), `p(o - 1)^2 + q = 1 + po(o - 2) at p=${p} o=${o}`);
  ok(near(1 + (1 / o) * o * (o - 2), o - 1, 1e-12), `bracket is o - 1 at break-even, o=${o}`);
}
// "At even money the critical fraction is always below twice the Kelly fraction ... At
// longer odds it can sit a little above: 0.204 against twice 0.1."
for (let i = 501; i <= 750; i++) {
  const p = i / 1000;
  if (!(K.criticalAtOdds(p, 2) < 2 * K.kellyAtOdds(p, 2))) ok(false, `f_c < 2 f* at even money, p=${p}`);
}
checks++;
ok(K.criticalAtOdds(0.4, 3) > 2 * K.kellyAtOdds(0.4, 3), "at two to one, the 40% coin's f_c exceeds twice f*");
// "near break-even f_c is close to 2 f*": within 1% of it a hundredth above break-even
for (const o of [1.5, 2, 3, 5]) {
  const p = 1 / o + 0.001;
  const r = K.criticalAtOdds(p, o) / K.kellyAtOdds(p, o);
  ok(near(r, 2, 0.02), `f_c/f* close to 2 near break-even at o=${o} (ratio ${r.toFixed(4)})`);
}

// The paragraph that drives the widget, in order.
tileCase(0.6, 2, 0, {odds: "2.000", even: "0.500", f: "0.200", fc: "0.389", g: "+0.0201"}, "start: break-even 0.5, f* 0.2, f_c 0.389");
tileCase(0.6, 3, 0, {f: "0.400", fc: "0.746"}, "odds of 3: f* 0.4, f_c 0.746");
tileCase(0.4, 3, 0, {f: "0.100", fc: "0.204"}, "the 40% coin at two to one: 0.1 and 0.204");
tileCase(0.6, 2, 0.05, {odds: "1.905", even: "0.525", f: "0.158", fc: "0.309"}, "a 5% cut: odds 1.905, break-even 0.525, 0.158 and 0.309");
tileCase(0.6, 2, 0.2, {even: "0.600", f: "0.000", fc: "0.000", g: "0"}, "a 20% cut: break-even 0.6, both fractions 0");
tileCase(0.95, 1.05, 0.25, {odds: "0.840", even: "above 1", f: "0.000", fc: "0.000", g: "0"}, "lowest odds, largest cut");
tileCase(0.95, 5, 0, {fc: "above 0.999"}, "a near-certain coin at long odds: f_c above 0.999");

// --- every slider setting -----------------------------------------------------------------
// Finite; 0 <= f* < p, zero exactly at or below break-even; the growth tile is the peak of
// the growth curve and the KL divergence of p from break-even; f* <= f_c <= 1, f_c = 0
// exactly when f* = 0, and growth changes sign at f_c.
let settings = 0;
for (let i = 5; i <= 95; i++) {
  const p = i / 100;
  for (let j = 1; j <= 80; j++) {
    const o = 1 + j / 20;
    for (let k = 0; k <= 25; k++) {
      const c = k / 100;
      settings++;
      const oc = K.oddsAfterCut(o, c);
      const f = K.kellyAtOdds(p, oc);
      const g = K.growthAtOdds(p, oc);
      const fc = K.criticalAtOdds(p, oc);
      const where = `p=${p} o=${o} c=${c}`;
      if (![oc, f, g, fc].every(Number.isFinite) || !(oc > 0)) {
        ok(false, `finite numbers at ${where}`);
        continue;
      }
      if (f < 0 || f >= p) ok(false, `0 <= f* < p at ${where}`);
      const above = p > K.breakEvenChance(oc) + 1e-12;
      const below = p < K.breakEvenChance(oc) - 1e-12;
      if (above && !(f > 0)) ok(false, `f* > 0 above break-even at ${where}`);
      if (below && f !== 0) ok(false, `f* = 0 below break-even at ${where}`);
      if ((f === 0) !== (fc === 0)) ok(false, `f_c = 0 exactly when f* = 0 at ${where}`);
      if (fc < f || fc > 1) ok(false, `f* <= f_c <= 1 at ${where}`);
      if (f > 0) {
        if (!near(g, K.klBernoulli(p, K.breakEvenChance(oc)), 1e-12)) ok(false, `growth is the KL divergence at ${where}`);
        const grow = (x) => K.growthAt(x, p, oc);
        if (grow(Math.max(0, f - 1e-3)) > g + 1e-15 || grow(Math.min(0.999999, f + 1e-3)) > g + 1e-15) {
          ok(false, `f* is the peak of the growth curve at ${where}`);
        }
        // At a setting that sits exactly on break-even, rounding can leave an edge of 1e-16,
        // and then both fractions are rounding dust: test the sign change only on a real edge.
        if (1 - fc > 1e-6 && p * oc - 1 > 1e-9) {
          const d = 1e-6 * (1 - fc);
          if (!(grow(fc - d) > 0 && grow(fc + d) < 0)) ok(false, `growth changes sign at f_c, ${where}`);
        }
      } else if (g !== 0) ok(false, `no growth tile without a bet at ${where}`);
    }
  }
}
checks++;

// --- every point the scene draws ----------------------------------------------------------
// The Kelly mesh and its grid run past the sliders, to p = 0 and 1 and o = 1; the critical
// sheet and its lines run from each row's break-even chance to p = 1.
const evenAt = (o, c) => Math.min(1, (1 + c) / o);
for (const c of [0, 0.01, 0.05, 0.12, 0.25]) {
  for (let j = 0; j <= 80; j++) {
    const o = 1 + (4 * j) / 80;
    const oc = K.oddsAfterCut(o, c);
    const pe = evenAt(o, c);
    for (let i = 0; i <= 100; i++) {
      const f = K.kellyAtOdds(i / 100, oc);
      if (!(Number.isFinite(f) && f >= 0 && f <= 1)) ok(false, `Kelly height in [0, 1] at u=${i / 100} o=${o} c=${c}`);
      const q = Math.min(1, pe + ((1 - pe) * i) / 100);  // capped at 1, as the widget does
      const fc = K.criticalAtOdds(q, oc);
      if (!(Number.isFinite(fc) && fc >= 0 && fc <= 1)) ok(false, `critical height in [0, 1] at p=${q} o=${o} c=${c}`);
      if (fc < K.kellyAtOdds(q, oc)) ok(false, `the sheet lies on or above the surface at p=${q} o=${o} c=${c}`);
    }
  }
}
checks++;
console.log(`${checks - fails}/${checks} checks passed over ${settings} slider settings`);
process.exit(fails ? 1 : 0);
