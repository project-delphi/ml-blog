// node series/favorable-games/widgets/check_headslab.mjs
//
// Checks headskit.js, the model of the lab on the page "Count the Heads", over the whole range of
// its buttons, and every number and comparing sentence that the page writes. The lab's drawing
// (headslab.js) only shows what the kit returns.

import fs from "node:fs";
import * as K from "./headskit.js";
import { logBinomPmf, coinGrowth, mulberry32 } from "./favkit.js";

let checks = 0;
let fails = 0;
function ok(cond, msg) {
  checks++;
  if (!cond) {
    fails++;
    if (fails <= 40) console.log("FAIL " + msg);
  }
}
const near = (a, b, tol) => Math.abs(a - b) <= tol * Math.max(1, Math.abs(a), Math.abs(b));
const lead = (n, h, g) => Math.exp(K.logLead(n, h, g));

// --- the learner's lead is what the two gamblers' money gives, toss by toss --------------------------
// You stake 2p - 1 on heads at even money. The learner guesses g = (h + 1)/(n + 2), and stakes 2g - 1
// on heads, or 1 - 2g on tails when g is below one half.
for (const g of K.BELIEFS) {
  const f = 2 * g - 1;
  const rand = mulberry32(7 + Math.round(100 * g));
  for (let game = 0; game < 60; game++) {
    let you = 0; // logs of the money
    let learner = 0;
    let byFactor = 0;
    let h = 0;
    let fine = true;
    for (let n = 0; n < 300; n++) {
      const guessed = K.guess(n, h);
      const head = rand() < (game % 3 === 0 ? 0.5 : game % 3 === 1 ? g : 0.3);
      const stake = Math.abs(2 * guessed - 1);
      const onHeads = guessed >= 0.5;
      learner += Math.log(head === onHeads ? 1 + stake : 1 - stake);
      you += Math.log(head ? 1 + f : 1 - f);
      byFactor += Math.log(K.leadFactor(n, h, g, head));
      if (head) h++;
      if (!near(learner - you, K.logLead(n + 1, h, g), 1e-9) || !near(byFactor, K.logLead(n + 1, h, g), 1e-9)) fine = false;
    }
    ok(fine, `g = ${g}, game ${game}: the learner's money over yours is 1/((n + 1) binom(n, h, g)) after every toss`);
  }
  // the order of the tosses makes no difference, and the guess is Laplace's rule
  ok(K.guess(0, 0) === 0.5 && near(K.guess(1, 1), 2 / 3, 1e-15) && near(K.guess(100, 60), 61 / 102, 1e-15), "the guess: 1/2 before the first toss, 2/3 after a head, 61/102 after 60 heads in 100");
}

// --- if you are right, the lead is a fair game: its mean is 1 after any number of tosses ---------------
for (const g of K.BELIEFS)
  for (const n of [1, 2, 3, 10, 50, 200, 1000]) {
    let mean = 0;
    for (let h = 0; h <= n; h++) mean += Math.exp(logBinomPmf(n, h, g) + K.logLead(n, h, g));
    ok(near(mean, 1, 1e-9), `g = ${g}, n = ${n}: the mean of the learner's lead is 1 on the coin that you believe in (${mean})`);
  }

// --- the counts that stop a game are two ends of the row, for both rules -----------------------------
for (const g of K.BELIEFS)
  for (const bar of K.BARS)
    for (const [name, rule] of [
      ["the learner's test", K.learnerRule(g, bar)],
      ["the two-SD rule", K.sdRule(g)],
    ]) {
      let fine = true;
      for (let n = 1; n <= K.TOSSES; n++) {
        const { low, high } = K.stopCounts(n, g, rule);
        for (let h = 0; h <= n; h++) if (rule(n, h) !== (h <= low || h >= high)) fine = false;
        if (!(low < n * g && high > n * g)) fine = false;
      }
      ok(fine, `g = ${g}, bar ${bar}, ${name}: at every toss the stopping counts are "low or fewer" and "high or more", on the two sides of np`);
    }

// --- the exact chance of a stop, against a plain count of every way that the tosses can land ----------
function plain(p, rule, tosses) {
  // every sequence of heads and tails, with its chance and the first toss at which the rule stops it
  const out = new Float64Array(tosses + 1);
  const walk = (n, h, chance) => {
    if (n > 0 && rule(n, h)) {
      for (let m = n; m <= tosses; m++) out[m] += chance;
      return;
    }
    if (n === tosses) return;
    walk(n + 1, h + 1, chance * p);
    walk(n + 1, h, chance * (1 - p));
  };
  walk(0, 0, 1);
  return out;
}
for (const g of K.BELIEFS)
  for (const p of [0.4, 0.5, g])
    for (const [name, rule] of [
      ["learner, bar 10", K.learnerRule(g, 10)],
      ["learner, bar 20", K.learnerRule(g, 20)],
      ["two SD", K.sdRule(g)],
      ["money down to a tenth", K.moneyRule(2 * g - 1, 10)],
    ]) {
      const a = K.stoppedBy(p, rule, 16);
      const b = plain(p, rule, 16);
      let fine = true;
      for (let n = 0; n <= 16; n++) if (!near(a[n], b[n], 1e-12)) fine = false;
      ok(fine, `g = ${g}, coin ${p}, ${name}: the chance of a stop by toss n is the plain count, for n up to 16`);
    }

// --- every setting of the buttons ---------------------------------------------------------------------
let settings = 0;
const sums = new Map();
for (const g of K.BELIEFS)
  for (const p of K.TRUTHS)
    for (const bar of K.BARS) {
      settings++;
      const tag = `g = ${g}, coin ${p}, bar ${bar}`;
      const s = K.summary(g, p, bar);
      sums.set(`${g}|${p}|${bar}`, s);
      for (const [name, curve] of [
        ["learner", s.learner],
        ["two SD", s.sd],
      ]) {
        let fine = curve.length === K.TOSSES + 1 && curve[0] === 0;
        for (let n = 1; n <= K.TOSSES; n++) if (!(curve[n] >= curve[n - 1] - 1e-15 && curve[n] <= 1 + 1e-12)) fine = false;
        ok(fine, `${tag}: the chance of a stop by toss n (${name}) starts at 0, never falls and never passes 1`);
      }
      ok(s.right === (g === p) && s.bound === 1 / bar, `${tag}: right or wrong, and the bound`);
      // THE THEOREM: if you are right, the learner's test stops at most 1 game in `bar`, however long the game
      if (s.right) ok(s.learner.every((v) => v <= 1 / bar + 1e-12), `${tag}: you are right, so the chance of a stop is never above 1/${bar} (${s.learnerEnd})`);
      ok(s.learnerHalf === K.tossOfShare(s.learner) && (s.learnerHalf === 0 ? s.learnerEnd < 0.5 : s.learner[s.learnerHalf] >= 0.5 && s.learner[s.learnerHalf - 1] < 0.5), `${tag}: the toss by which half of the games have stopped`);
      // the hundred games of the picture
      const played = K.games(g, p, bar);
      ok(played.length === K.GAMES, `${tag}: a hundred games`);
      const learner = K.learnerRule(g, bar);
      const sd = K.sdRule(g);
      let fine = true;
      for (const game of played) {
        let firstL = 0;
        let firstS = 0;
        for (let n = 1; n <= K.TOSSES; n++) {
          const d = game.heads[n] - game.heads[n - 1];
          if (d !== 0 && d !== 1) fine = false;
          if (!firstL && learner(n, game.heads[n])) firstL = n;
          if (!firstS && sd(n, game.heads[n])) firstS = n;
        }
        if (game.heads[0] !== 0 || firstL !== game.byLearner || firstS !== game.bySd) fine = false;
      }
      ok(fine, `${tag}: every game counts its heads toss by toss, and stops at the first toss at which the rule holds`);
      // a hundred games are a sample: their count of stops is within 5 standard deviations of the exact chance
      for (const [name, count, exact] of [
        ["learner", played.filter((x) => x.byLearner).length, s.learnerEnd],
        ["two SD", played.filter((x) => x.bySd).length, s.sdEnd],
      ])
        ok(Math.abs(count - 100 * exact) <= 5 * Math.sqrt(100 * exact * (1 - exact)) + 1, `${tag}: ${count} of the hundred games stop (${name}), and the exact chance is ${(100 * exact).toFixed(1)} in 100`);
      // what the lab prints
      for (const v of [s.learnerEnd, s.sdEnd, s.bound]) ok(/^(\d+(\.\d)?|more than 99\.9|fewer than 0\.1)$/.test(K.fmtIn100(v)), `${tag}: ${v} prints as ${K.fmtIn100(v)}`);
    }
// what you believe moves the lines and never the tosses
for (const p of K.TRUTHS) {
  const a = K.games(0.55, p, 20);
  const b = K.games(0.7, p, 100);
  ok(a.every((game, i) => game.heads.every((h, n) => h === b[i].heads[n])), `coin ${p}: the tosses are the same whatever you believe`);
}
// a coin with more heads turns tails into heads, and never a head into a tail
for (let i = 1; i < K.TRUTHS.length; i++) {
  const a = K.games(0.6, K.TRUTHS[i - 1], 20);
  const b = K.games(0.6, K.TRUTHS[i], 20);
  ok(a.every((game, j) => game.heads.every((h, n) => h <= b[j].heads[n])), `coin ${K.TRUTHS[i]} has at least the heads of coin ${K.TRUTHS[i - 1]}, game by game`);
}
// new games are other games
ok(K.games(0.6, 0.6, 20, { seed: 1962 })[0].heads.some((h, n) => h !== K.games(0.6, 0.6, 20)[0].heads[n]), "a new seed gives other tosses");

// --- the bound, in a much longer game ---------------------------------------------------------------
for (const g of K.BELIEFS)
  for (const bar of K.BARS) {
    const far = K.stoppedBy(g, K.learnerRule(g, bar), 5000);
    ok(far[5000] <= 1 / bar && far[5000] > 0.6 / bar, `g = ${g}, bar ${bar}: within 5,000 tosses of the coin that you believe in, the learner's test stops ${(100 * far[5000]).toFixed(2)} games in 100, under the ceiling of ${100 / bar}`);
  }

// --- how the kit prints ---------------------------------------------------------------------------------
ok(K.fmtIn100(0.0362) === "3.6" && K.fmtIn100(0.496) === "50" && K.fmtIn100(0.999) === "99.9" && K.fmtIn100(0.99996) === "more than 99.9" && K.fmtIn100(1) === "100" && K.fmtIn100(0.05) === "5" && K.fmtIn100(0.0004) === "fewer than 0.1", "games in 100, as the tiles print them");
ok(K.fmtLeadOf(Math.log(0.4608)) === "×0.46" && K.fmtLeadOf(Math.log(22.29)) === "×22.3" && K.fmtLeadOf(Math.log(1940.2)) === "×1,940" && K.fmtLeadOf(Math.log(0.0388)) === "×0.039" && K.fmtLeadOf(Math.log(3.14e7)) === "×3.1 × 10⁷", "the learner's lead, as the lab prints it");

// --- what the page writes -------------------------------------------------------------------------------
const read = (file) => fs.readFileSync(new URL(file, import.meta.url), "utf8").replace(/\s+/g, " ");
const page = read("../count-the-heads/index.qmd");
const says = (s) => ok(page.includes(s), `the page says: ${s}`);
export { says, page, lead, ok, near, sums };

console.log(`${checks - fails}/${checks} checks passed, over ${settings} settings`);
process.exit(fails ? 1 : 0);
