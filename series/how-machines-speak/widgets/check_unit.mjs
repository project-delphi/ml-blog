// Checks the lab of Part 4 (unitkit.js) against the Python reference in checks/ref/unit.json
// and against hand calculations.
//   node series/how-machines-speak/widgets/check_unit.mjs
import fs from "node:fs";
import * as U from "./unitkit.js";
import { parseWav, toFloat } from "./speakmath.js";

let fails = 0;
let checks = 0;
function ok(cond, what) {
  checks++;
  if (!cond) {
    fails++;
    console.log(`FAIL ${what}`);
  }
}
const near = (a, b, tol = 1e-9) => Math.abs(a - b) <= tol * Math.max(1, Math.abs(b));
const here = (p) => new URL(p, import.meta.url);
const ref = JSON.parse(fs.readFileSync(here("../checks/ref/unit.json"), "utf8"));

// --- the constants are the same in both languages ----------------------------------------------
ok(JSON.stringify(U.UNITS) === JSON.stringify(ref.units) && JSON.stringify(U.CUTS) === JSON.stringify(ref.cuts), "the same cuts");
ok(JSON.stringify(U.TARGET) === JSON.stringify(ref.target) && JSON.stringify(U.JOIN) === JSON.stringify(ref.join), "the same made-up costs");
for (const k of U.NAMES) U.MEASURED[k].forEach((m, i) => ok(m.ms === ref.measured[k][i].ms && m.db === ref.measured[k][i].db && m.pitch === ref.measured[k][i].pitch, `measured piece ${k}${i}`));

// --- by hand -----------------------------------------------------------------------------------
ok(U.allPaths().length === 8 && new Set(U.allPaths()).size === 8, "eight different paths");
ok(U.cost("AAB", 0.5).total === 4.5 && U.cost("AAB", 0.5).target === 4 && U.cost("AAB", 0.5).join === 1, "AAB at w = 0.5: 1 + 2 + 1 + 0.5 × 1 = 4.5");
ok(U.cost("ABB", 2).total === 11 && U.cost("BBB", 2).total === 5 && U.cost("AAA", 2).total === 7 && U.cost("AAB", 2).total === 6, "four totals at w = 2");
ok(U.cheapest(0.5).length === 1 && U.cheapest(0.5)[0].path === "AAB", "cheapest at w = 0.5 is AAB");
ok(U.cheapest(2).length === 1 && U.cheapest(2)[0].path === "BBB", "cheapest at w = 2 is BBB");
ok(U.cheapest(0.2)[0].path === "ABB" && near(U.cheapest(0.2)[0].total, 3.8), "cheapest at w = 0.2 is ABB at 3.8");
ok(U.cheapest(1).length === 2 && U.cheapest(1).map((p) => p.path).join() === "AAB,BBB", "a tie at w = 1");
ok(U.greedy(2) === "AAB" && U.greedy(0.5) === "AAB" && U.greedy(3) === "AAA", "one piece at a time: AAB at 0.5 and 2, AAA at 3");
const v2 = U.viterbi(2);
ok(JSON.stringify(v2.best) === JSON.stringify([[1, 3], [3, 4], [7, 5]]) && v2.path === "BBB" && v2.total === 5, "the search table at w = 2");
const sB = v2.steps.find((s) => s.i === 1 && s.k === "B");
ok(sB.options[0] === 9 && sB.options[1] === 3 && sB.from === "B" && sB.value === 4, "one cell by hand at w = 2: min(1 + 8, 3 + 0) + 1 = 4");
ok(U.joins("AAA") === 0 && U.joins("ABA") === 2 && U.joins("AAB") === 1, "joins counted");
ok(near(U.expectedFrames(0.9), 10) && near(U.expectedFrames(0.9), ref.hmm.frames), "a state that repeats with chance 0.9 lasts 10 frames on average");

// --- against Python, at six weights -------------------------------------------------------------
for (const r of ref.weights) {
  for (const p of U.allPaths()) ok(near(U.cost(p, r.w).total, r.totals[p]), `total of ${p} at w = ${r.w}`);
  ok(U.ranked(r.w).map((p) => p.path).join() === r.ranked.join(), `ranking at w = ${r.w}`);
  const v = U.viterbi(r.w);
  ok(v.path === r.viterbi.path && near(v.total, r.viterbi.total) && v.best.flat().every((x, i) => near(x, r.viterbi.best.flat()[i])), `search table at w = ${r.w}`);
  ok(v.path === U.ranked(r.w)[0].path || U.cheapest(r.w).some((p) => p.path === v.path), `the search agrees with trying all eight at w = ${r.w}`);
  ok(U.greedy(r.w) === r.greedy, `one piece at a time at w = ${r.w}`);
}
// the search equals brute force on a fine grid, ties included
for (let w = 0; w <= 3.0001; w += 0.05) ok(near(U.viterbi(w).total, U.ranked(w)[0].total), `search = brute force at w = ${w.toFixed(2)}`);

// --- the sound ---------------------------------------------------------------------------------
const wav = parseWav(fs.readFileSync(here("../audio/LJ020-0104.wav")).buffer.slice(0));
const x = toFloat(wav.pcm);
for (const p of U.allPaths()) {
  const hard = U.concatenate(x, wav.fs, p, 0);
  const soft = U.concatenate(x, wav.fs, p, 5);
  let sum = 0;
  for (const s of soft.samples) sum += Math.abs(s);
  ok(hard.samples.length === ref.audio[p].samples && soft.samples.length === ref.audio[p].faded && near(sum, ref.audio[p].sum, 1e-5), `path ${p}: the same samples as Python, cut and cross-faded`);
}
const aaa = U.concatenate(x, wav.fs, "AAA", 5).samples;
const start = Math.round(0.02 * wav.fs);
ok(aaa.every((s, i) => s === x[start + i]), "AAA is the recording itself, sample for sample");
ok(U.concatenate(x, wav.fs, "ABA", 0).marks.length === 2, "two marks for three pieces");

console.log(`${checks - fails} of ${checks} checks passed`);
process.exit(fails ? 1 : 0);
