// Checks the lab of Part 1.5 (ridekit.js): its game against a plain count of every pair of tosses,
// its chances against every path and against bounds that hold for certain, and every number that
// the page writes about it.
//   node series/favorable-games/widgets/check_ridelab.mjs
import fs from "node:fs";
import * as R from "./ridekit.js";
import { chanceDown } from "./nkit.js";
import { coinGrowth, growthStar } from "./favkit.js";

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
const page = fs.readFileSync(new URL("../../../posts/favorable-games-the-ride/index.qmd", import.meta.url), "utf8").replace(/\s+/g, " ");
const says = (s) => ok(page.includes(s), `the page says: ${s}`);

// --- the game -------------------------------------------------------------------------------------
const lists = [R.FIRST, ...[1, 2, 3, 1961, 40000001].map((s) => R.newDraws(s))];
for (const draws of lists) {
  ok(draws.length === 100 && draws.every((u) => Number.isInteger(u) && u >= 0 && u < 10000), "100 draws, whole numbers from 0 to 9,999");
  for (const p of [0.55, 0.6, 0.7, 0.75]) {
    const heads = draws.map((u) => u / 10000 < p - 1e-9);
    ok(R.headsOf(draws, p).join() === heads.join(), `heads are the draws below p = ${p}`);
    for (const f of [0, 0.05, 0.1, 0.2, 0.3, 0.6]) {
      const g = R.play(draws, p, f);
      // the money, from the number of heads so far
      let h = 0;
      const money = [1, ...heads.map((x, i) => ((h += x ? 1 : 0), Math.pow(1 + f, h) * Math.pow(1 - f, i + 1 - h)))];
      ok(g.money.every((v, k) => near(v, money[k], 1e-10)), `money at p = ${p}, f = ${f}`);
      ok(g.most.every((v, k) => near(v, Math.max(...money.slice(0, k + 1)), 1e-10)), "the most held so far");
      // the deepest fall, over every pair of tosses
      let share = 1;
      for (let j = 0; j <= 100; j++) for (let k = j; k <= 100; k++) share = Math.min(share, money[k] / money[j]);
      ok(near(g.deepest.share, share, 1e-10), `the deepest fall at p = ${p}, f = ${f}`);
      ok(near(g.money[g.deepest.at] / g.money[g.deepest.from], g.deepest.share, 1e-10) && g.deepest.from <= g.deepest.at, "... runs from its top to its bottom");
      ok(g.count === heads.filter(Boolean).length && near(g.end, money[100], 1e-10), "the heads and the end");
    }
  }
  // a shuffle keeps the heads on every coin, and so the money at the end
  const other = R.shuffled(draws, 7);
  ok(other.join() !== draws.join() && other.slice().sort((a, b) => a - b).join() === draws.slice().sort((a, b) => a - b).join(), "a shuffle is the same draws in another order");
  for (const p of [0.55, 0.6, 0.75]) ok(near(R.play(other, p, 0.2).end, R.play(draws, p, 0.2).end, 1e-10), "a shuffled game ends where the first one did");
}
const seeds = Array.from({ length: 3000 }, (_, i) => R.headsOf(R.newDraws(977 * i + 5), 0.6).filter(Boolean).length);
ok(Math.abs(seeds.reduce((a, b) => a + b, 0) / 3000 - 60) < 4 * Math.sqrt(24 / 3000), "new coins throw 60 heads in 100 on average");

// --- the chance of ever being down ------------------------------------------------------------------
for (let c = 55; c <= 75; c += 5)
  for (const f of [0.02, 0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.6]) {
    const p = c / 100;
    const best = 2 * p - 1;
    for (const x of [0.5, 0.25, 0.1]) {
      const ever = R.everDown(f, p, x);
      const tag = `ever down to ${x} at p = ${p}, f = ${f}`;
      if (coinGrowth(f, p) <= 0) {
        ok(ever.p === 1, `${tag}: certain, past the brink`);
        continue;
      }
      const t = R.fallPower(f, p);
      ok(near(p * Math.pow(1 + f, -t) + (1 - p) * Math.pow(1 - f, -t), 1, 1e-10) && t > 0, `${tag}: the mean of Z^-t stays 1`);
      // no game overshoots the line by more than one tail, so the chance lies between these two
      ok(ever.p <= Math.pow(x, t) * (1 + 1e-9) && ever.p >= Math.pow(x * (1 - f), t) * (1 - 1e-9), `${tag}: between its bounds`);
      // a tile shows two digits, so one part in a thousand is close enough
      ok(ever.p >= chanceDown(10000, f, p, x).p * (1 - 1e-3), `${tag}: at least the chance within 10,000 tosses`);
      // the page's two rules
      if (f <= best + 1e-9) ok(ever.p <= x + 1e-12, `${tag}: at most x up to the best stake`);
      if (f <= best / 2 + 1e-9) ok(ever.p <= x * x * x + 1e-12, `${tag}: at most x cubed up to half of it`);
      // a larger N changes nothing that a tile shows
      ok(Math.abs(ever.p - R.everDown(f, p, x, 6000).p) < 3e-4, `${tag}: the same from 6,000 tosses`);
    }
  }

// --- what the page writes ------------------------------------------------------------------------------
const at = (f, p = 0.6) => {
  const t = R.tiles(R.FIRST, p, f);
  return [t.fall.value, t.most.value, t.start.value, t.growth.value, t.fall.hint];
};
const reads = (f, want) => ok(at(f).slice(0, want.length).join("|") === want.join("|"), `at a stake of ${f} the tiles read ${at(f).join("|")}, the page needs ${want.join("|")}`);
reads(0.2, ["to 22%", "0.99", "0.46", "100%", "of the most held, from toss 27 to toss 61"]);
reads(0.1, ["to 52%", "0.43", "0.10", "75%"]);
reads(0.3, ["to 5.7%", "above 0.99", "0.77", "73%"]);
reads(0.14, ["to 39%", "0.81", "0.24", "91%"]);
reads(0, ["none", "0", "0", "0%"]);
reads(0.4, ["to 0.78%", "above 0.99", "1", "it shrinks"]);
says("At 10% the deepest fall of this game is to 52% of the most held, and at 30% it is to 5.7%.");
says("The chance of ever being down to half of the start goes from 0.10 to 0.77, and yet the growth rate is about the same: 75% of the best at a stake of 10%, and 73% at 30%.");
says("(It is a stake of 14%. The chance is 0.24, and the growth rate is still 91% of the best.)");
ok(R.everDown(0.14, 0.6, 0.5).p <= 0.25 && R.everDown(0.15, 0.6, 0.5).p > 0.25, "14% is the largest whole percent with a chance of at most one in four");
const first = R.play(R.FIRST, 0.6, 0.2);
ok(first.count === 60 && first.money[27].toFixed(2) === "5.36" && first.money[61].toFixed(2) === "1.19" && first.end.toFixed(2) === "7.49", "the lab opens with the game of the figure");
ok(first.money.findIndex((v, k) => k > 27 && v > first.money[27]) === 92, "it passes $5.36 again on toss 92");
says("Only after 92 tosses do they hold more than \\$5.36 again.");
// shuffles of 60 heads and 40 tails: how deep the deepest fall is
const falls = Array.from({ length: 4000 }, (_, i) => R.play(R.shuffled(R.FIRST, 7919 * i + 3), 0.6, 0.2)).map((g) => {
  if (g.count !== 60 || g.end.toFixed(2) !== "7.49") ok(false, "a shuffled game ends at $7.49");
  return g.deepest.share;
});
const between = falls.filter((v) => v >= 0.095 && v <= 0.405).length / falls.length;
ok(between > 0.85 && falls.filter((v) => v > 0.405).length > 0 && falls.filter((v) => v < 0.095).length > 0, `most shuffles fall to between 10% and 40% (${between.toFixed(3)})`);
says("But the deepest fall jumps about, mostly between 10% and 40% of the most held.");
says("The 60 heads and 40 tails stay and only their order changes, so every game ends at \\$7.49.");
// five heads and five tails, in turn and in a row
const deep = (s) => {
  let m = 1;
  let top = 1;
  let low = 1;
  for (const c of s) {
    m *= c === "H" ? 1.2 : 0.8;
    top = Math.max(top, m);
    low = Math.min(low, m / top);
  }
  return [m.toFixed(2), low.toFixed(2)].join();
};
ok(["HTHTHTHTHT", "THTHTHTHTH"].every((s) => deep(s) === "0.82,0.68"), "in turn: 0.82 at the end, never below 0.68 of the most");
ok(["HHHHHTTTTT", "TTTTTHHHHH", "HHTTTTTHHH"].every((s) => deep(s) === "0.82,0.33"), "five tails in a row: 0.82 at the end, 0.33 on the way");
says("If heads and tails take turns, you never fall below 0.68 of the most that you have held. If the five tails come in a row, you fall to $0.8^5 = 0.33$ of it.");
ok(near(coinGrowth(0.1, 0.6) / growthStar(0.6), 0.747, 1e-3) && near(coinGrowth(0.3, 0.6) / growthStar(0.6), 0.7325, 1e-3), "the shares of the best growth rate");
says("rideLab()");

console.log(`${checks - fails}/${checks} checks passed`);
process.exit(fails ? 1 : 0);
