// Checks the play labs ("the table, live"): the model in playkit.js, and every number that
// a post quotes from its play lab.
//   node series/favorable-games/widgets/check_play.mjs [-v]
// Three kinds of check:
//   1. every formula in a lab's table against a large simulation of the same game;
//   2. every corner of every lab's sliders, for a NaN where a number should be;
//   3. the sentences of the posts about their play labs, on the coins that a reader sees
//      (100 gamblers, seed 1961), in the order in which each post makes them.
import { readFileSync } from "node:fs";
import * as P from "./playkit.js";
import { bestChance } from "./favkit.js";

// Part 9's lab draws from the bag of days, which the page loads from sp500-lab.json.
const bag = JSON.parse(readFileSync(new URL("./sp500-lab.json", import.meta.url), "utf8"));
const DATA = { part9: { extra: bag.extra.map((v) => v / 1e5), bill: bag.bill.map((v) => v / 1e7) } };

const VERBOSE = process.argv.includes("-v");
let fails = 0;
let checks = 0;
function ok(cond, what) {
  checks++;
  if (!cond) fails++;
  if (!cond || VERBOSE) console.log(`${cond ? "ok  " : "FAIL"} ${what}`);
}
const near = (a, b, tol) => Math.abs(a - b) <= tol;
// agrees with a number as a post prints it: half a unit in its last digit
const prints = (value, printed) => {
  const s = String(printed);
  const digits = s.includes(".") ? s.split(".")[1].length : 0;
  return Math.abs(value - Number(printed)) <= 0.5000001 * 10 ** -digits;
};

const defaults = (spec) => Object.fromEntries(spec.controls.map((c) => [c.key, c.value]));

// --- 1. the formulas against a simulation ------------------------------------------------------
// 20,000 gamblers. The mean must lie within five standard errors of the formula's mean, and
// the variance within a fifth of the formula's variance.
for (const [name, spec] of Object.entries(P.PLAY)) {
  const game = spec.build(defaults(spec), DATA[name]);
  for (const n of spec.checkRounds || [1, 5]) {
    const G = 20000;
    const values = P.snapshot(game, P.luck(G, n, 7), n);
    const theory = game.theory(n);
    game.rows.forEach((row, j) => {
      const t = theory[j];
      if (!t) return;
      const c = P.crowdOf(values[j], row.log);
      if (!c) return; // a race that not everybody has finished
      const se = Math.sqrt(t.variance / G);
      ok(near(c.mean, t.mean, 5 * se + 1e-12), `${name}, ${row.key}, n = ${n}: mean ${t.mean} against ${c.mean}`);
      ok(
        near(c.variance, t.variance, 0.2 * t.variance + 1e-12),
        `${name}, ${row.key}, n = ${n}: variance ${t.variance} against ${c.variance}`,
      );
    });
  }
}

// The length of a race, when every gambler has had time to finish it.
for (const d of [1, 10]) {
  const game = P.PLAY.part6.build({ p: 2 / 3, d });
  const j = game.rows.findIndex((r) => r.key === "T");
  const G = 20000;
  const c = P.crowdOf(P.snapshot(game, P.luck(G, 500, 7), 500)[j], false);
  const t = game.theory(500)[j];
  ok(c && near(c.mean, t.mean, 5 * Math.sqrt(t.variance / G)), `part6, T for ${d} doublings: mean ${t.mean} against ${c && c.mean}`);
  ok(c && near(c.variance, t.variance, 0.2 * t.variance), `part6, T for ${d} doublings: variance ${t.variance} against ${c && c.variance}`);
  ok(near(t.mean, 3 * d, 1e-9) && near(t.variance, 24 * d, 1e-9), `part6, T for ${d} doublings: the table's 3 and 24, times d`);
}

// --- 2. every corner of the sliders ---------------------------------------------------------------
for (const [name, spec] of Object.entries(P.PLAY)) {
  const corners = [{}];
  for (const c of spec.controls) {
    const next = [];
    for (const base of corners) for (const v of [c.min, c.value, c.max]) next.push({ ...base, [c.key]: v });
    corners.length = 0;
    corners.push(...next);
  }
  const lucky = P.luck(3, spec.rounds, 1961);
  let bad = 0;
  for (const params of corners) {
    const game = spec.build(params, DATA[name]);
    const sim = P.simulate(game, lucky);
    for (const n of [0, 1, spec.rounds]) {
      const theory = game.theory(n);
      game.rows.forEach((row, j) => {
        const t = theory[j];
        if (t && (Number.isNaN(t.mean) || Number.isNaN(t.variance) || t.variance < -1e-9)) bad++;
        const v = sim.values[j][0][n];
        // before the first round, a variable of one round has no value yet
        if (Number.isNaN(v) && row.kind !== "hit" && !(n === 0 && (row.kind === "round" || row.kind === "average"))) bad++;
        ok(typeof P.fmtNumber(v) === "string", `${name}: a value prints`);
      });
    }
    ok(sim.values[game.trackIndex][0][0] === (params.m ?? 0), `${name}: the drawn path starts where it should`);
  }
  ok(bad === 0, `${name}: no NaN at any of ${corners.length} corners of the sliders (${bad} found)`);
}

// --- 3. what the posts say about their labs ---------------------------------------------------------
// A lab as a reader has it: 100 gamblers on the coins of seed 1961.
function lab(name, params) {
  const spec = P.PLAY[name];
  const game = spec.build({ ...defaults(spec), ...params }, DATA[name]);
  const lucky = P.luck(100, spec.rounds, spec.seed || 1961);
  const sim = P.simulate(game, lucky);
  const index = (key) => game.rows.findIndex((r) => r.key === key);
  return {
    spec,
    game,
    sim,
    you: (key, n) => sim.values[index(key)][0][n],
    theory: (key, n) => game.theory(n)[index(key)],
    crowd: (key, n) => P.crowd(sim, game, index(key), n),
    tosses: (from, to) => Array.from(sim.outcomes[0].slice(from, to + 1), (i) => game.outcomes[i].name),
    below: (n) => sim.values[game.trackIndex].filter((path) => path[n] < -1e-12).length,
  };
}

// One slider swept over its range, for one row after n rounds: [value, formula, hundred, you],
// with a log row given by its natural log.
function sweep(name, key, rowKey, n, params = {}) {
  const spec = P.PLAY[name];
  const c = spec.controls.find((x) => x.key === key);
  const lucky = P.luck(100, spec.rounds, spec.seed || 1961);
  const out = [];
  for (let i = 0; i <= Math.round((c.max - c.min) / c.step); i++) {
    const v = Number((c.min + i * c.step).toFixed(6));
    const game = spec.build({ ...defaults(spec), ...params, [key]: v }, DATA[name]);
    const j = game.rows.findIndex((r) => r.key === rowKey);
    const row = game.rows[j];
    const mid = (m) => (m ? (row.log ? m.logMean : m.mean) : NaN);
    const col = P.snapshot(game, lucky, n)[j];
    const t = game.theory(n)[j];
    out.push({ v, formula: mid(t), sd: t && !row.log ? Math.sqrt(t.variance) : NaN, hundred: mid(P.crowdOf(col, row.log)), you: col[0] });
  }
  return out;
}
const top = (rows, field) => rows.reduce((best, r) => (r[field] > best[field] ? r : best), rows[0]).v;
const firstBelow = (rows, field, level = 0) => {
  for (let i = 1; i < rows.length; i++) if (rows[i][field] < level && rows[i - 1][field] >= level) return rows[i].v;
  return null;
};

// ---- Part 1 ----
{
  const L = lab("part1", {});
  // "Press One step five times. Your tosses land tails, tails, heads, heads, tails."
  ok(L.tosses(1, 5).join(" ") === "tails tails heads heads tails", "part 1: the first five tosses");
  // "H jumps between 0 and 1, V between 0.8 and 1.2, and W between -0.223 and +0.182"
  ok(prints(L.you("V", 1), "0.8") && prints(L.you("V", 3), "1.2"), "part 1: the two factors");
  ok(prints(L.you("W", 1), "-0.223") && prints(L.you("W", 3), "0.182"), "part 1: the two log factors");
  ok(L.theory("H", 1).mean === L.theory("H", 400).mean, "part 1: the mean of a toss does not move");
  // "after five tosses the number of heads has the mean 3 and the variance 1.2"
  ok(near(L.theory("heads", 5).mean, 3, 1e-12) && near(L.theory("heads", 5).variance, 1.2, 1e-12), "part 1: heads after five tosses");
  // "close in on the amber line at 0.0201 ... 0.0395 after one toss and 0.000395 after 100"
  ok(prints(L.theory("Wbar", 100).mean, "0.0201"), "part 1: the mean of the average step");
  ok(prints(L.theory("Wbar", 1).variance, "0.0395") && prints(L.theory("Wbar", 100).variance, "0.000395"), "part 1: its variance");
  const spread = (n) => {
    const col = L.sim.values[L.game.rows.findIndex((r) => r.key === "Wbar")].map((path) => path[n]);
    return Math.max(...col) - Math.min(...col);
  };
  ok(spread(500) < spread(100) && spread(100) < spread(5), "part 1: the hundred average steps close in");
  // "3.95 after 100 tosses and 19.7 after 500 ... 10.07, give or take 4.44"
  ok(prints(L.theory("L", 100).variance, "3.95") && prints(L.theory("L", 500).variance, "19.7"), "part 1: variance of the total growth");
  ok(prints(L.theory("L", 500).mean, "10.07") && prints(Math.sqrt(L.theory("L", 500).variance), "4.44"), "part 1: total growth after 500");
  ok(L.theory("L", 500).mean - Math.sqrt(L.theory("L", 500).variance) > 5, "part 1: the band has left the dashed line");
  // "a mean of 3.3 x 10^8 dollars. You hold $79,551, and the hundred hold $14 million on average"
  ok(P.fmtFromLog(L.theory("S", 500).logMean) === "3.3 × 10⁸", "part 1: the mean of the fortune after 500");
  ok(Math.round(Math.exp(L.you("S", 500))) === 79551, "part 1: your fortune after 500");
  ok(prints(L.crowd("S", 500).mean / 1e6, "14"), "part 1: the hundred's average fortune");
  ok(prints(L.crowd("L", 500).mean, "10.12"), "part 1: the hundred's average total growth");
  // the tile of Part 1's first lab says the same of these gamblers: two below the start
  ok(L.below(500) === 2, "part 1: two of the hundred are below the start after 500");

  // "The amber curve ... with its top at 20%, and it goes below 0 at the brink of 39%."
  const hill = sweep("part1", "f", "L", 100);
  ok(top(hill, "formula") === 0.2 && firstBelow(hill, "formula") === 0.39, "part 1, stake sweep: the top and the brink of the mean");
  // "The purple dots, the hundred's average, lie close to it."
  ok(hill.every((r) => Math.abs(r.hundred - r.formula) < 0.35 * r.sd + 1e-9), "part 1, stake sweep: the hundred lie close to the mean");
  // "Your own green dots make a lower hill with its top at 16%: you threw 58 heads"
  ok(top(hill, "you") === 0.16 && L.you("heads", 100) === 58, "part 1, stake sweep: your own top");
  ok(hill.filter((r) => r.v > 0).every((r) => r.you < r.formula), "part 1, stake sweep: your hill is lower");
  // "Its mean climbs all the way to the right ... keeps up with it as far as a stake of 50%,
  // then turns down, and at a stake of 82% it is below $1. You are below $1 from 32% on."
  const fortune = sweep("part1", "f", "S", 100);
  ok(fortune.every((r, i) => i === 0 || r.formula > fortune[i - 1].formula), "part 1, fortune sweep: the mean climbs");
  ok(fortune.filter((r) => r.v <= 0.5).every((r) => r.hundred > r.formula - 0.1), "part 1, fortune sweep: the hundred keep up to 50%");
  const turn = top(fortune, "hundred");
  ok(turn >= 0.5 && turn <= 0.55, `part 1, fortune sweep: the hundred turn down just past 50% (${turn})`);
  ok(firstBelow(fortune, "hundred") === 0.82, "part 1, fortune sweep: the hundred are below $1 at 82%");
  ok(firstBelow(fortune, "you") === 0.32, "part 1, fortune sweep: you are below $1 from 32%");
}

// The rest of the posts. Helpers for their sentences.
const sdOf = (t) => Math.sqrt(t.variance);
const count = (L, key, n, test) => L.sim.values[L.game.rows.findIndex((r) => r.key === key)].filter((path) => test(path[n])).length;
const names = (L, to) => L.tosses(1, to).join(", ");
const at = (rows, v) => rows.find((r) => Math.abs(r.v - v) < 1e-9);
const tile = (name, i, params, ctx) => P.PLAY[name].tiles[i].value({ ...defaults(P.PLAY[name]), ...params }, ctx);
const summary = (p, o, f) => P.betSummary(p, o, f);

// ---- Part 2 ----
{
  const L = lab("part2", {});
  // "You lose five times in a row ... one gambler in thirteen. D is $0, V is 0.9 and W is -0.105"
  ok(L.tosses(1, 5).every((x) => x === "a loss"), "part 2: five losses in a row");
  ok(Math.round(1 / 0.6 ** 5) === 13, "part 2: one gambler in thirteen");
  ok(L.you("D", 5) === 0 && prints(L.you("V", 5), "0.9") && prints(L.you("W", 5), "-0.105"), "part 2: your values on a loss");
  ok(prints(L.theory("D", 5).mean, "1.20") && prints(L.theory("D", 5).variance, "2.16"), "part 2: the dollar's mean and variance");
  // "After 500 tosses its mean is 4.86, give or take 3.15. Yours is 3.42 ... $30.50 ... 5 below"
  ok(prints(L.theory("L", 500).mean, "4.86") && prints(sdOf(L.theory("L", 500)), "3.15"), "part 2: total growth after 500");
  ok(prints(L.you("L", 500), "3.42") && prints(Math.exp(L.you("S", 500)), "30.50") && L.below(500) === 5, "part 2: you after 500, and 5 below");
  // "falls from 4.86, and from a cut of 11% on it is below 0 ... best stake 5.3%, brink 10.6%"
  const cut = sweep("part2", "c", "L", 500);
  ok(cut.every((r, i) => i === 0 || r.formula < cut[i - 1].formula) && cut.every((r) => r.formula < 0 === r.v >= 0.11 - 1e-9), "part 2, cut sweep: below 0 from 11% on");
  const s = summary(0.4, 3 / 1.1, 0.1);
  ok(prints(100 * s.best, "5.3") && prints(100 * s.brink, "10.6") && s.growth > 0 && s.growth < 0.001, "part 2: best stake and brink at a cut of 10%");
  // "Its top is at a stake of 10%, and from 21% on it is below 0, just past the brink of 20.4%"
  const hill = sweep("part2", "f", "L", 500);
  ok(top(hill, "formula") === 0.1 && hill.every((r) => r.formula < 0 === r.v >= 0.21 - 1e-9), "part 2, stake sweep: top at 10%, below 0 from 21%");
  ok(prints(100 * summary(0.4, 3, 0.1).brink, "20.4"), "part 2: the brink of 20.4%");
}

// ---- Part 3 ----
{
  const L = lab("part3", {});
  ok(names(L, 5) === "tails, tails, heads, heads, tails", "part 3: the first five tosses");
  ok(prints(L.you("R1", 1), "0.625") && prints(L.you("R1", 3), "1.25"), "part 3: the two factors of the ratio");
  ok(near(L.theory("R1", 1).mean, 1, 1e-12) && prints(L.theory("R1", 1).variance, "0.0937"), "part 3: their mean and variance");
  ok(near(L.theory("R", 500).mean, 1, 1e-9), "part 3: the mean of the ratio stays at 1");
  ok(L.below(100) === 92 && L.below(500) === 100, "part 3: 92 behind after 100, all after 500");
  ok(P.fmtFromLog(L.you("R", 500)) === "1.4 × 10⁻¹¹", "part 3: your ratio after 500");
  ok(prints(L.theory("R", 10).variance, "1.45") && Math.round(L.theory("R", 100).variance) === 7794, "part 3: the variance after 10 and 100");
  // the one line that stays high belongs to gambler number 14
  const ratios = L.sim.values[L.game.rows.findIndex((r) => r.key === "R")];
  const highest = (n) => ratios.reduce((best, path, g) => (path[n] > ratios[best][n] ? g : best), 0) + 1;
  ok(highest(100) === 14 && Math.round(Math.exp(ratios[13][100])) === 293, "part 3: gambler 14 has 293 times Kelly's money after 100");
  ok(prints(L.crowd("R", 100).mean, "3.3"), "part 3: the hundred's average after 100 is 3.3");
  ok(L.below(400) === 100 && prints(L.crowd("R", 400).mean, "0.00005"), "part 3: all behind by toss 400, with an average of about 0.00005");
  ok(L.below(10) === 53, "part 3: 53 of the hundred are behind after ten tosses");
  // all in
  const A = lab("part3", { f: 1 });
  ok(A.tosses(1, 1)[0] === "tails" && A.you("R", 1) === -Infinity, "part 3, all in: your first toss is a tail and the ratio is 0");
  ok(count(A, "R", 10, (v) => v > -Infinity) === 2 && count(A, "R", 10, (v) => prints(Math.exp(v), "165")) === 2, "part 3, all in: two with 165 after ten");
  ok(near(A.theory("R", 10).mean, 1, 1e-9) && prints(A.theory("R", 10).variance, "164.4"), "part 3, all in: mean 1 and variance 164.4");
  ok(prints(A.crowd("R", 10).mean, "3.3") && prints(100 * 0.6 ** 10, "0.6"), "part 3, all in: the hundred's average 3.3, and the chance of ten heads");
  ok(count(A, "R", 12, (v) => v > -Infinity) === 2 && count(A, "R", 13, (v) => v > -Infinity) === 0, "part 3, all in: gone three tosses later");
  // the stake sweep at 100 tosses
  const s = sweep("part3", "f", "R", 100);
  ok(s.every((r) => near(r.formula, 0, 1e-9)), "part 3, stake sweep: the mean is 1 at every stake");
  const above = s.filter((r) => r.you > 1e-12).map((r) => r.v);
  ok(above[0] === 0.12 && above[above.length - 1] === 0.19 && above.length === 8, "part 3, stake sweep: you are above 1 from 12% to 19%");
  ok(prints(Math.exp(Math.max(...s.map((r) => r.you))), "1.09"), "part 3, stake sweep: 1.09 at the most");
  ok(s.filter((r) => r.v >= 0.7 - 1e-9).every((r) => Math.exp(r.hundred) < 0.2) && at(s, 1).hundred === -Infinity, "part 3, stake sweep: the hundred from 70% on");
}

// ---- Part 4 ----
{
  const L = lab("part4", {});
  const reached = (n, r = 2) => count(L, "peak", n, (v) => v >= Math.log(r) - 1e-12);
  ok(reached(10) === 25 && reached(500) === 44, "part 4: 25 have been at 2 after ten tosses, 44 after 500");
  ok(prints(100 * L.theory("F", 10).stopped, "25.3") && prints(100 * L.theory("F", 500).stopped, "43.0"), "part 4: the chances 25.3% and 43.0%");
  let rising = true;
  for (let n = 1; n <= 500; n++) if (L.theory("F", n).stopped < L.theory("F", n - 1).stopped - 1e-15 || L.theory("F", n).stopped > 0.5) rising = false;
  ok(rising, "part 4: the chance rises and stays below 1/2");
  let one = true;
  for (let n = 0; n <= 500; n += 25) if (!near(L.theory("F", n).mean, 1, 1e-9)) one = false;
  ok(one, "part 4: the mean of the frozen ratio is 1 at every toss");
  ok(count(L, "F", 500, (v) => v >= Math.log(2) - 1e-12) === 44 && L.sim.values[3].every((path) => path[500] < Math.log(2.5)), "part 4: a frozen gambler holds 2 or a little more");
  const lv = sweep("part4", "r", "F", 500);
  const row = (r) => {
    const g = P.PLAY.part4.build({ p: 0.6, f: 0.5, r });
    const peaks = P.snapshot(g, P.luck(100, 500, P.PLAY.part4.seed), 500)[2];
    return Array.from(peaks).filter((v) => v >= Math.log(r) - 1e-12).length;
  };
  ok(row(1.25) === 76 && row(3) === 29 && row(8) === 7, "part 4, level sweep: 76, 29 and 7 gamblers");
  ok(lv.every((r) => row(r.v) <= 100 / r.v + 1e-9), "part 4, level sweep: the hundred never pass 100/r at any level of the slider");
  ok(prints(L.crowd("M", 500).mean, "0.59"), "part 4: 0.59 climbs on average");
}

// ---- Part 5 ----
{
  const L = lab("part5", {});
  ok(prints(L.theory("L", 100).mean, "0.54") && prints(sdOf(L.theory("L", 100)), "1.05") && L.below(100) === 36, "part 5: the log gap after 100, and 36 ahead");
  ok(prints(L.theory("L", 500).mean, "2.69") && prints(sdOf(L.theory("L", 500)), "2.34") && L.below(500) === 10, "part 5: the log gap after 500, and 10 ahead");
  ok(tile("part5", 1, {}) === "377", "part 5: level after 377 tosses");
  ok(prints(L.theory("Gn", 100).variance, "0.0023") && prints(L.theory("Gn", 500).variance, "0.00048"), "part 5: the variance of the guess");
  ok(prints(L.you("Gn", 100), "0.578") && prints(L.you("Gn", 500), "0.606"), "part 5: your guess");
  const s = sweep("part5", "f", "L", 500);
  const bottom = s.reduce((best, r) => (r.formula < best.formula ? r : best), s[0]);
  ok(bottom.v === 0.2 && near(bottom.formula, 0, 1e-12), "part 5, stake sweep: the bottom of the valley at 20%");
  ok(prints(at(s, 0.1).formula, "2.55") && prints(at(s, 0.5).formula, "27"), "part 5, stake sweep: 2.55 at 10% and 27 at 50%");
}

// ---- Part 6 ----
{
  const L = lab("part6", {});
  ok(L.tosses(1, 2).every((x) => x === "a halving") && prints(Math.exp(L.you("S", 2)), "0.25"), "part 6: two halvings, $0.25");
  ok(L.you("T", 100) === 9 && Number.isNaN(L.you("T", 8)), "part 6: you arrive on play 9");
  ok(count(L, "T", 1, (v) => !Number.isNaN(v)) === 65 && Math.max(...L.sim.values[3].map((path) => path[100])) === 21, "part 6: 65 on the first play, the last on play 21");
  ok(near(L.theory("T", 1).mean, 3, 1e-9) && near(L.theory("T", 1).variance, 24, 1e-9), "part 6: T(2) has the mean 3 and the variance 24");
  const X = lab("part6", { d: 10 });
  const all = X.sim.values[3].map((path) => path[100]);
  ok(Math.min(...all) === 10 && Math.max(...all) === 84 && X.you("T", 100) === 58, "part 6: ten doublings, first on 10, last on 84, you on 58");
  ok(prints(X.crowd("T", 100).mean, "26.8") && near(X.theory("T", 1).mean, 30, 1e-9) && near(X.theory("T", 1).variance, 240, 1e-9), "part 6: the average 26.8 against 30, variance 240");
  const d = sweep("part6", "d", "T", 100);
  ok(d.every((r) => near(r.formula, 3 * r.v, 1e-9)), "part 6, doublings sweep: the mean is 3d");
  const p = sweep("part6", "p", "T", 100, { d: 10 });
  ok(prints(at(p, 0.9).formula, "12.5") && near(at(p, 0.6).formula, 50, 1e-9) && Number.isNaN(at(p, 0.5).formula), "part 6, chance sweep: 12.5, 50, and no mean at 0.5");
}

// ---- Part 7 ----
{
  const L = lab("part7", {});
  ok(names(L, 3) === "tails, tails, heads", "part 7: the first three tosses");
  ok(L.you("B", 1) === 250 && L.you("B", 2) === 0 && L.you("B", 3) === 0, "part 7: $250, then nothing");
  ok(prints(L.you("K", 1), "400") && prints(L.you("K", 2), "320") && prints(L.you("K", 3), "384"), "part 7: Kelly's money");
  ok(P.PLAY.part7.below(L.sim, L.game, 3) === "65 best, 0 Kelly" && count(L, "B", 3, (v) => v === 0) === 35, "part 7: 65 at the goal, 35 with nothing");
  ok(prints(500 * 1.2 ** 3, "864") && tile("part7", 0, {}) === "64.8%" && tile("part7", 1, {}) === "0.0%", "part 7: $864, 64.8% and 0%");
  ok(prints(L.theory("B", 3).mean, "648") && Math.round(L.theory("B", 3).variance) === 228096, "part 7: the mean and variance of S_3");
  const means = [1, 2, 3, 4, 5].map((t) => {
    const X = lab("part7", { t });
    const ends = X.sim.values[1].map((path) => path[5]);
    return { mean: X.theory("B", 5).mean, clean: ends.every((v) => v === 0 || v === 1000) };
  });
  ok(means.every((m) => m.clean), "part 7, deadline sweep: everybody ends with $1,000 or nothing");
  ok(prints(means[0].mean, "600") && prints(means[1].mean, "600") && prints(means[2].mean, "648") && prints(means[3].mean, "648") && prints(means[4].mean, "683"), "part 7, deadline sweep: 600, 600, 648, 648, 683");
  // The plan that the lab plays has the chance that the tile promises, from every start and for
  // every deadline. (A bet that was not in whole cents once left $499.99999999999994. That buys no
  // ticket, so the plan stopped betting: found in the review of PR 352.)
  const spec = P.PLAY.part7;
  const range = (key) => {
    const c = spec.controls.find((x) => x.key === key);
    return Array.from({ length: Math.round((c.max - c.min) / c.step) + 1 }, (_, i) => c.min + i * c.step);
  };
  const reach = (game, state, left) => {
    if (left === 0) return Number(game.read(state)[game.rows.findIndex((r) => r.key === "B")] >= 1000);
    return game.outcomes.reduce((sum, o, i) => {
      const next = structuredClone(state);
      game.step(next, i);
      return sum + o.chance * reach(game, next, left - 1);
    }, 0);
  };
  for (const p of [0.5, 0.6, 0.75, 0.9])
    for (const t of range("t")) {
      const short = range("m").filter((m) => {
        const game = spec.build({ p, m, t });
        return Math.abs(reach(game, game.start(), t) - bestChance(p, t, m)) > 1e-12;
      });
      ok(short.length === 0, `part 7, p = ${p}, ${t} tosses: the plan has the best chance from every start, but not from: ${short.join(", ")}`);
    }
}

// ---- Part 8 ----
{
  const L = lab("part8", {});
  ok(names(L, 5) === "Cobol wins, Cobol wins, Ada wins, Byte wins, Cobol wins", "part 8: the first five winners");
  ok(prints(L.you("V", 1), "0.8") && prints(L.you("V", 3), "1.0") && prints(L.you("V", 4), "1.2"), "part 8: the three factors");
  ok(prints(L.theory("L", 500).mean, "5.03") && prints(sdOf(L.theory("L", 500)), "3.15"), "part 8: total growth after 500");
  ok(prints(L.you("L", 500), "5.70") && Math.abs(Math.exp(L.you("S", 500)) - 300) < 1 && L.below(500) === 4, "part 8: yours, about $300, and 4 below");
  const a = sweep("part8", "a", "L", 100);
  const positive = a.filter((r) => r.formula > 0).map((r) => r.v);
  ok(top(a, "formula") === 0.5 && positive[0] === 0.45 && positive[positive.length - 1] === 0.55 && positive.length === 11, "part 8, Ada sweep: top at 50%, above 0 from 45% to 55%");
  ok(tile("part8", 1, { a: 0.6, b: 0.2 }) === "−0.0204" && tile("part8", 1, {}) === "+0.0101", "part 8: growth at 60/20/20");
}

// ---- Part 9 ----
{
  const L = lab("part9", {});
  ok(names(L, 3) === "+0.07%, +0.27%, +1.45%", "part 9: the first three days");
  ok(prints(L.theory("Y", 1).mean, "0.00037") && prints(L.theory("Y", 1).variance, "0.000137"), "part 9: the mean and variance of a day");
  ok(prints(L.theory("L", 1260).mean, "0.51") && prints(sdOf(L.theory("L", 1260)), "0.42"), "part 9: total growth after 1,260 days");
  ok(prints(L.you("L", 1260), "0.97") && prints(Math.exp(L.you("S", 1260)), "2.64") && L.below(1260) === 11, "part 9: yours, $2.64, and 11 below");
  ok(P.bagBest(DATA.part9) === 2.65, "part 9: the best stake of the bag is 265%");
  const fine = sweep("part9", "f", "L", 1260);
  ok(top(fine, "formula") === 2.65 && fine.every((r) => r.formula < 0 === r.v >= 5.55 - 1e-9), "part 9, stake sweep: top at 265%, below 0 from 555% on");
  const dots = fine.filter((r) => Math.abs(r.v * 10 - Math.round(r.v * 10)) < 1e-9);
  ok(top(dots, "hundred") === 2.5 && top(dots, "you") === 5.7, "part 9, stake sweep: the hundred's top at 250%, yours at 570%");
}

// ---- Part 10 ----
{
  const L = lab("part10", {});
  ok(names(L, 4) === "stocks fall, stocks fall, stocks rise, stocks stay", "part 10: the first four years");
  ok(prints(L.you("V", 1), "0.725") && prints(L.you("V", 3), "1.325") && prints(L.you("V", 4), "0.90"), "part 10: the three factors");
  const o = sweep("part10", "o", "L", 50);
  ok(top(o, "formula") === 0.14 && o.every((r) => r.formula < 0 === r.v >= 0.4 - 1e-9), "part 10, option sweep: top at 14%, below 0 from 40% on");
  const alone = sweep("part10", "o", "L", 50, { s: 0 });
  ok(top(alone, "formula") === 0.25 && alone.every((r) => r.formula < 0 === r.v >= 0.5 - 1e-9), "part 10, the option alone: top at 25%, below 0 at 50%");
  ok(near(0.55 * 2.5 - 1, 0.375, 1e-12) && near(0.375 / 1.5, 0.25, 1e-12), "part 10: edge 0.375 over profit 1.5 is 25%");
}

// ---- Part 11 ----
{
  const L = lab("part11", {});
  ok(tile("part11", 0, {}) === "79.2%" && tile("part11", 1, {}) === "+0.0087", "part 11: 79.2% in your pocket, +0.0087 a match");
  ok(tile("part11", 1, { h: 0.05 }) === "+0.0059" && tile("part11", 1, { h: 0, d: 0, a: 0 }) === "+0.0000", "part 11: a back of home next to the lay falls to +0.0059");
  ok(tile("part11", 1, { c: 0.05 }) === "+0.0058", "part 11: a commission of 5% at 20.8%: +0.0058");
  ok(prints(P.matchFactors(0, 0.208, 0, 0)[0], "1.08") && prints(P.matchFactors(0, 0.208, 0, 0)[1], "0.792"), "part 11: the factors 1.08 and 0.792");
  ok([1, 2, 3, 4, 5, 6, 7, 8, 9, 10].every((k) => [0, 3.6 / 2.6].some((x) => near(L.you("Dd", k), x, 1e-12))), "part 11: the lay of the draw pays 1.385 or nothing");
  ok(prints(L.theory("L", 100).mean, "0.87"), "part 11: total growth after 100 matches, 100 times 0.0087");
  const d = sweep("part11", "d", "L", 100);
  ok(near(top(d, "formula"), 0.208, 1e-9) && d.every((r) => r.formula < 0 === r.v >= 0.394 - 1e-9), "part 11, lay sweep: top at 20.8%, below 0 from about 39% on");
  const c = sweep("part11", "d", "L", 100, { c: 0.05 });
  ok(near(top(c, "formula"), 0.178, 1e-9) && prints(at(c, 0.178).formula / 100, "0.0060"), "part 11, lay sweep with a commission of 5%: top at 17.8%, +0.0060");
  let alone = { g: -Infinity };
  for (let h = 0; h <= 250; h++) {
    const g = P.moments(P.matchFactors(h / 1000, 0, 0, 0).map(Math.log), P.MATCH.chances).mean;
    if (g > alone.g) alone = { g, h: h / 1000 };
  }
  ok(near(alone.h, 0.045, 1e-9) && near(0.5 * 2.1, 1.05, 1e-12), "part 11: alone, the back of home is worth 4.5%");
}

// ---- Many Horses ----
{
  const L = lab("horses", {});
  ok(names(L, 4) === "Cobol wins, Cobol wins, Ada wins, Byte wins", "horses: the first four winners");
  ok(prints(L.you("V", 1), "0.893") && prints(L.you("V", 3), "0.975") && prints(L.you("V", 4), "1.14"), "horses: the three factors");
  ok(tile("horses", 0, {}) === "89.3%", "horses: the reserve");
  ok(L.you("N", 500) === 150 && near(L.theory("N", 500).mean, 150, 1e-9) && near(L.theory("N", 500).variance, 105, 1e-9), "horses: Byte wins 150 of 500");
  ok(prints(L.theory("L", 500).mean, "1.98") && prints(sdOf(L.theory("L", 500)), "2.00") && L.below(500) === 12, "horses: total growth after 500, and 12 below");
  const b = sweep("horses", "b", "L", 500);
  ok(top(b, "formula") === 0.065 && b.every((r) => r.formula > 0 === (r.v >= 0.012 - 1e-9 && r.v <= 0.121 + 1e-9)), "horses, Byte sweep: top at 6.5%, above 0 from 1.2% to 12.1%");
  ok(P.moments(P.horseFactors(0.042, 0).map(Math.log), P.RACE.chances).mean < 0, "horses: the bet on Ada alone loses");
  const a = sweep("horses", "a", "L", 500);
  ok(top(a, "formula") === 0.042 && prints(at(a, 0).formula, "1.56") && prints(at(a, 0.042).formula, "1.98") && prints(100 * 0.5 * 1.95, "97.5"), "horses, Ada sweep: from 1.56 to 1.98 at 4.2%");
}

// ---- Where the Cut Hides ----
{
  const L = lab("cut", {});
  ok(prints(L.theory("L", 500).mean, "2.50") && prints(sdOf(L.theory("L", 500)), "2.23") && L.below(500) === 10, "cut: total growth after 500 at odds of 2");
  const fair = summary(0.55, 2, 0.1);
  const book = summary(0.55, 1.91, 0.1);
  ok(prints(fair.growth, "0.0050") && prints(book.growth, "0.0005") && prints(100 * book.best, "5.5") && prints(100 * book.brink, "11.1") && prints(100 * fair.best, "10.0"), "cut: the tiles at odds of 2 and of 1.91");
  ok(lab("cut", { o: 1.91 }).below(500) === 48, "cut: 48 below at odds of 1.91 and a stake of 10%");
  ok(prints(summary(0.55, 1.91, 0.055).growth, "0.0014") && lab("cut", { o: 1.91, f: 0.055 }).below(500) === 28, "cut: at a stake of 5.5%");
  const o = sweep("cut", "o", "L", 500);
  ok(o.every((r) => r.formula < 0 === r.v < 1.91 - 1e-9), "cut, odds sweep: below 0 for all odds under 1.91");
}

// ---- Bets That Overlap ----
{
  const L = lab("overlap", {});
  ok(L.tosses(1, 3).every((x) => x.endsWith("Byte")) && L.tosses(4, 4)[0].startsWith("Byte"), "overlap: Byte last three times, then first");
  ok(L.you("Dw", 4) === 3.8 && L.you("Dp", 4) === 1.6 && L.you("Dw", 3) === 0 && L.you("Dp", 3) === 0, "overlap: what the bets pay");
  ok(prints(L.theory("Dw", 1).variance, "3.03") && prints(L.theory("Dp", 1).variance, "0.56") && prints(L.theory("both", 1).variance, "4.78") && near(3.03 + 0.56, 3.59, 1e-9), "overlap: the three variances");
  let best = { g: -Infinity };
  for (let w = 0; w <= 60; w++) for (let l = 0; l <= 120; l++) {
    const g = P.moments(P.overlapFactors(w / 200, l / 200, 0).map(Math.log), P.ORDERS.chances).mean;
    if (g > best.g) best = { g, w: w / 200, l: l / 200 };
  }
  ok(best.w === 0.025 && best.l === 0.11, "overlap: 2.5% and 11% is the best split of these two bets");
  const l = sweep("overlap", "l", "L", 100);
  ok(top(l, "formula") === 0.11 && l.every((r) => r.formula < 0 === r.v >= 0.245 - 1e-9), "overlap, place sweep: top at 11%, below 0 from 24.5% on");
  const c = sweep("overlap", "c", "L", 100);
  ok(prints(at(c, 0).formula, "0.62") && prints(at(c, 0.05).formula, "0.36") && c.every((r) => r.formula < 0 === r.v >= 0.13 - 1e-9), "overlap, commission sweep: 0.62, 0.36, below 0 from 13% on");
}

// ---- Kelly and Markowitz ----
{
  ok(prints(summary(0.6, 2, 0.2).growth, "0.0201") && tile("meanvar", 0, {}) === "+0.0200", "mean-variance: 0.0201 against 0.0200");
  ok(prints(summary(0.6, 2, 0.5).growth, "-0.0340") && tile("meanvar", 0, { f: 0.5 }) === "−0.0250", "mean-variance: at a stake of 50%");
  const f = sweep("meanvar", "f", "L", 100);
  ok(top(f, "formula") === 0.2 && f.every((r) => r.v === 0 || r.formula < 0 === r.v >= 0.39 - 1e-9), "mean-variance, stake sweep: top at 20%, below 0 from 39% on");
}

console.log(`\n${checks - fails}/${checks} checks passed`);
process.exit(fails ? 1 : 0);
