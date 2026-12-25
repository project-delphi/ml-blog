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
        ok(Math.abs(count - 100 * exact) <= 5 * Math.sqrt(Math.max(0, 100 * exact * (1 - exact))) + 1, `${tag}: ${count} of the hundred games stop (${name}), and the exact chance is ${(100 * exact).toFixed(1)} in 100`);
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

// --- the picture's axis holds every line: within the lab's tosses the learner never falls below the floor ----
for (const g of K.BELIEFS) {
  let lowest = Infinity;
  for (let n = 1; n <= K.TOSSES; n++) for (let h = 0; h <= n; h++) lowest = Math.min(lowest, K.logLead(n, h, g));
  ok(Math.exp(lowest) > K.FLOOR, `g = ${g}: the learner never holds less than ${K.FLOOR} times your money within ${K.TOSSES} tosses (${Math.exp(lowest)})`);
}
ok(K.fmtIn100(0.99898) === "99.9" && K.fmtIn100(0.9951) === "99.5" && K.fmtIn100(0.99949) === "99.9", "games in 100 are rounded, not cut, between 99.5 and 99.95");

// --- how the kit prints ---------------------------------------------------------------------------------
ok(K.fmtIn100(0.0362) === "3.6" && K.fmtIn100(0.496) === "50" && K.fmtIn100(0.999) === "99.9" && K.fmtIn100(0.99996) === "more than 99.9" && K.fmtIn100(1) === "100" && K.fmtIn100(0.05) === "5" && K.fmtIn100(0.0004) === "fewer than 0.1", "games in 100, as the tiles print them");
ok(K.fmtTiny(1.04e-11) === "1.0 × 10⁻¹¹" && K.fmtTiny(9.97e-12) === "1.0 × 10⁻¹¹" && K.fmtTiny(1.6e-93) === "1.6 × 10⁻⁹³" && K.raised(-11) === "⁻¹¹", "a tiny chance, as the lab prints it");
ok(K.fmtLeadOf(Math.log(0.4608)) === "×0.46" && K.fmtLeadOf(Math.log(22.29)) === "×22.3" && K.fmtLeadOf(Math.log(1940.2)) === "×1,940" && K.fmtLeadOf(Math.log(0.0388)) === "×0.039" && K.fmtLeadOf(Math.log(3.14e7)) === "×3.1 × 10⁷", "the learner's lead, as the lab prints it");

// --- what the page writes -------------------------------------------------------------------------------
const read = (file) => fs.readFileSync(new URL(file, import.meta.url), "utf8").replace(/\s+/g, " ");
const page = read("../count-the-heads/index.qmd");
const says = (s) => ok(page.includes(s), `the page says: ${s}`);
// a page without the addresses of its links: [words](address) becomes words
const unlinked = (text) => text.replace(/\[([^\]]+)\]\([^)]*\)/g, "$1");
const sum = (g, p, bar = 20) => sums.get(`${g}|${p}|${bar}`);
const cents = (v) => Math.round(100 * v);
// six tails in a row, on a belief of 60%
{
  const f = 0.2;
  ok(cents((1 - f) ** 6) === 26, "six tails at a stake of 20% leave 26 cents of a dollar");
  says("which is 26 cents");
  ok((0.4 ** 6).toFixed(4) === "0.0041" && Math.round(1000 * 0.4 ** 6) === 4, "six tails on a 60% coin: 0.0041, about 4 games in 1,000");
  says("$0.4^6 = 0.0041$: about 4 games in 1,000");
  ok(Math.round(100 * Math.exp(logBinomPmf(100, 60, 0.6))) === 8, "60 heads in 100 tosses of a 60% coin has a chance of 8%");
  let top = 0;
  for (let h = 0; h <= 100; h++) if (logBinomPmf(100, h, 0.6) > logBinomPmf(100, top, 0.6)) top = h;
  ok(top === 60, "60 heads is the most likely count in 100 tosses of a 60% coin");
  says("even the most likely count, 60 heads, has a chance of only 8%");
  // the learner's bets, toss by toss: the guesses fall from 1/2 to 1/7, and every bet from the second on is on tails
  let money = 1;
  const guesses = [];
  for (let n = 0; n < 6; n++) {
    const guessed = K.guess(n, 0);
    guesses.push(guessed);
    money *= 1 + (1 - 2 * guessed); // the stake on tails wins
  }
  ok(guesses.every((v, n) => near(v, 1 / (n + 2), 1e-15)) && guesses[0] === 0.5 && guesses.slice(1).every((v, n) => v < 0.5 && 1 - 2 * v > 1 - 2 * guesses[n]), "the learner's guesses through six tails are 1/2 to 1/7, and the stake on tails grows from the second toss on");
  says("$1/2$, $1/3$, $1/4$, $1/5$, $1/6$, $1/7$");
  ok(money.toFixed(2) === "9.14" && near(money / 0.8 ** 6, lead(6, 0, 0.6), 1e-12) && Math.round(lead(6, 0, 0.6)) === 35, "the learner's dollar becomes $9.14, which is 35 times your 26 cents");
  says("Their dollar becomes \\$9.14");
  says("**The learner now holds 35 times your money.**");
  ok((7 * 0.4 ** 6).toFixed(5) === "0.02867" && lead(6, 0, 0.6).toFixed(1) === "34.9" && (0.4 ** 6).toFixed(6) === "0.004096", "7 x 0.004096 = 0.02867, and one over that is 34.9");
  says("So $7 \\times 0.004096 = 0.02867$, and one over that is 34.9.");
  ok(lead(6, 0, 0.6) >= 20 && lead(5, 0, 0.6) < 20, "six tails pass the bar of 20, and five do not");
  says("After six tails the learner holds 35 times your money.");
}
// the rule, and the sentence of Part 4.2 that it rests on
says("**If the learner ever holds 20 times your money, stop believing your number.**");
says("> No strategy has more than a chance of $1/r$ of *ever* holding $r$ times as much as Kelly, not even for a moment.");
ok(read("../../../posts/favorable-games-freeze-a-lead/index.qmd").includes("**No strategy has more than a chance of $1/r$ of *ever* holding $r$ times as much as Kelly, not even for a moment.**"), "Part 4.2 has the sentence that the page quotes");
ok(unlinked(read("../../../posts/favorable-games-the-ride/index.qmd")).includes("If you doubt the chances, count the heads, and not your money.") && read("../../../posts/favorable-games-press-play-11/index.qmd").includes("**Work out Kelly's stake, and if you are not sure of your chances, bet half of it.**"), "Part 1.5 and the last page of the series have the two sentences that the page quotes");
says('"If you doubt the chances, count the heads, and not your money."');
says('"Work out Kelly\'s stake, and if you are not sure of your chances, bet half of it."');
ok(read("../../../posts/favorable-games-the-learner/index.qmd").includes("{#exact-gap ") && read("../../../posts/favorable-games-the-ride/index.qmd").includes("{#what-to-do}") && read("../../../posts/favorable-games-press-play-11/index.qmd").includes("{#farewell}"), "the three anchors that the page links to exist");
// a higher bar stops later, and never more often
for (const g of K.BELIEFS)
  for (const p of K.TRUTHS) {
    const [a, b, c] = K.BARS.map((bar) => sum(g, p, bar).learner);
    let fine = true;
    for (let n = 0; n <= K.TOSSES; n++) if (!(a[n] >= b[n] - 1e-12 && b[n] >= c[n] - 1e-12)) fine = false;
    ok(fine, `g = ${g}, coin ${p}: a higher bar never stops more games by any toss`);
  }
says("With 100 in its place you are stopped wrongly in at most 1 game in 100, and you wait longer for the test to speak.");
// whose money: the ceiling belongs to Kelly's full stake. A gambler who is right and stakes half of it is passed by the learner.
{
  const g = 0.6;
  const full = 2 * g - 1;
  const half = full / 2;
  // the log of what the full stake holds over the half stake, after h heads in n tosses
  const over = (n, h) => h * (Math.log1p(full) - Math.log1p(half)) + (n - h) * (Math.log1p(-full) - Math.log1p(-half));
  const passed = K.stoppedBy(g, (n, h) => K.logLead(n, h, g) + over(n, h) >= Math.log(20) - 1e-12, 1000);
  ok(near(half, 0.1, 1e-12) && Math.round(100 * passed[1000]) === 52 && passed[1000] > 10 * sum(g, g).learnerEnd, `right about the 60% coin at a stake of 10%: the learner holds 20 times that money in 52 games in 100 within 1,000 tosses (${passed[1000]})`);
  ok(coinGrowth(half, g) < coinGrowth(full, g), "at half the stake you grow more slowly than at Kelly's stake, which is the learner's rate in the long run");
  says("Within 1,000 tosses the learner holds 20 times *your* money in 52 games in 100, though your number is right.");
  says("**\"Your money\" is the money of Kelly's full stake.**");
  says("it compares the learner with a gambler on paper who stakes the whole 20%, and not with you");
}
// the table of stopping counts for a belief of 60%
{
  const rows = [
    [20, 12, 5, 19],
    [50, 30, 19, 41],
    [100, 60, 44, 76],
    [200, 120, 96, 143],
    [500, 300, 262, 338],
    [1000, 600, 544, 655],
  ];
  for (const [n, mid, low, high] of rows) {
    const got = K.stopCounts(n, 0.6, K.learnerRule(0.6, 20));
    ok(got.low === low && got.high === high && Math.round(0.6 * n) === mid, `belief 60%, ${n} tosses: stop at ${low} heads or fewer, or ${high} or more (${got.low}, ${got.high})`);
    ok((n + 1) * Math.exp(logBinomPmf(n, low, 0.6)) <= 0.05 && (n + 1) * Math.exp(logBinomPmf(n, low + 1, 0.6)) > 0.05 && (n + 1) * Math.exp(logBinomPmf(n, high, 0.6)) <= 0.05 && (n + 1) * Math.exp(logBinomPmf(n, high - 1, 0.6)) > 0.05, `belief 60%, ${n} tosses: (n + 1) binom is 0.05 or less exactly from these counts outward`);
    says(`| ${n.toLocaleString("en-US")} | ${mid} | ${low} | ${high} |`);
  }
  ok(lead(100, 52, 0.6).toFixed(2) === "0.46" && lead(100, 52, 0.6) < 0.5 && Math.round(lead(100, 44, 0.6)) === 22 && lead(100, 44, 0.6).toFixed(1) === "22.3", "100 tosses: 52 heads give 0.46 times, 44 heads give 22 times");
  says("With 52 heads the learner holds 0.46 times your money, less than half of it, and you play on. With 44 heads the learner holds 22 times your money, and you stop.");
  says("# 34.9");
  says("# 0.46");
  says("# 22.3");
}
// two standard deviations
{
  const g = 0.6;
  ok(Math.sqrt(100 * g * (1 - g)).toFixed(1) === "4.9", "the standard deviation of the count after 100 tosses is 4.9 heads");
  says("$\\sqrt{100 \\times 0.6 \\times 0.4} = 4.9$ heads");
  const two = K.stopCounts(100, g, K.sdRule(g));
  ok(two.low === 50 && two.high === 70, "the two-standard-deviation rule after 100 tosses: 50 heads or fewer, 70 or more");
  says("So that rule stops you at 50 heads or fewer, and at 70 or more.");
  ok(Math.round(100 * K.oneLook(100, g, K.sdRule(g))) === 5, "one look after 100 tosses stops about 5 games in 100");
  says("that happens in about 5 games in 100");
  const s = sum(g, g);
  ok(Math.round(100 * s.sd[100]) === 34 && Math.round(100 * s.sdEnd) === 50, "looked at after every toss: 34 in 100 by toss 100, 50 in 100 by toss 1,000");
  says("Then the same rule stops 34 games in 100 within the first 100 tosses, and 50 in 100 within 1,000");
  const late = K.stoppedBy(g, K.sdRule(g, K.SDS, 100));
  ok(Math.round(100 * late[1000]) === 30, `looking from toss 100 on, it stops 30 games in 100 by toss 1,000 (${late[1000]})`);
  says("If you start to look only at toss 100, it still stops 30 games in 100 by toss 1,000.");
  ok(K.fmtIn100(s.learnerEnd) === "3.6" && s.learnerEnd <= 0.05, "the learner's test stops 3.6 games in 100 within 1,000 tosses");
  says("it stops 3.6 games in 100 within 1,000 tosses, and never more than 5 in 100, however long you play");
  says("After 100 tosses the learner's test wants 44 heads or fewer, where the two-standard-deviation rule wants 50.");
}
// the four steps of the lab, on the games that it opens with
{
  const open = K.games(0.6, 0.6, 20);
  const me = open[0];
  ok(open.filter((x) => x.byLearner).length === 2 && me.heads[100] === 58 && lead(100, 58, 0.6).toFixed(2) === "0.13" && me.byLearner === 0, "step 1: 2 of 100 games are stopped, and your game has 58 heads after 100 tosses, with the learner at 0.13 times");
  says("2 of these 100 games end so, though your number is right. Both end at toss 11, so their dots lie on each other.");
  ok(open.filter((x) => x.byLearner).every((x) => x.byLearner === 11), "step 1: both stopped games end at toss 11");
  says("after 100 tosses it has 58 heads, and the learner holds 0.13 times your money");
  ok(open.filter((x) => x.bySd).length === 43 && me.bySd === 17, "step 2: 43 of 100 games are stopped by two standard deviations, yours at toss 17");
  says("43 of the 100 games get one, and yours gets it at toss 17.");
  const fair = K.games(0.6, 0.5, 20);
  const sf = sum(0.6, 0.5);
  ok(fair.every((x) => x.byLearner) && sf.learnerHalf === 202 && fair[0].byLearner === 17, "step 3: on the fair coin all 100 games are stopped, half of all games by toss 202, yours at toss 17");
  says("Now the learner's test stops all 100 games, and half of all games by toss 202. Your own game is stopped at toss 17.");
  const loss = 1 - Math.exp(coinGrowth(0.2, 0.5));
  ok(Math.round(100 * loss) === 2, `step 3: at 20% on the fair coin the gambler in the middle loses 2% a toss (${loss})`);
  says("the gambler in the middle loses 2% of their money with every toss");
  ok(sum(0.6, 0.55).learnerHalf === 937, "step 4: on the 55% coin the test needs 937 tosses to stop half of all games");
  says("Now the test needs 937 tosses before it has stopped half of all games. Your own game happens to be an early one: it is stopped at toss 19, and the next of the hundred only at toss 45.");
  const stops55 = K.games(0.6, 0.55, 20).map((x) => x.byLearner);
  const sorted55 = stops55.filter(Boolean).sort((a, b) => a - b);
  ok(stops55[0] === 19 && sorted55[0] === 19 && sorted55[1] === 45, `step 4: your game is the first to be stopped, at toss 19, and the next is at toss 45 (${sorted55.slice(0, 3)})`);
  // what the test can't do
  ok(near(2 * 0.55 - 1, 0.1, 1e-12) && coinGrowth(0.2, 0.55) <= 0 && coinGrowth(0.2, 0.55) > -0.0002 && coinGrowth(0.1, 0.55) > 0.005, "on a 55% coin Kelly stakes 10%, and at 20% the gambler in the middle does not grow");
  says("on a 55% coin Kelly stakes 10%, and at your 20% the gambler in the middle no longer grows at all");
  const at = (f) => Math.exp(202 * coinGrowth(f, 0.5));
  ok((100 * at(0.2)).toFixed(1) === "1.6" && cents(at(0.1)) === 36, `after 202 tosses of the fair coin: 1.6 cents at 20%, 36 cents at 10% (${at(0.2)}, ${at(0.1)})`);
  says("By then the gambler in the middle who stakes 20% holds 1.6 cents of every dollar. The one who stakes 10% holds 36 cents.");
  ok(near(K.guess(100, 44), 45 / 102, 1e-15) && (45 / 102).toFixed(2) === "0.44", "the learner's guess after 44 heads in 100 tosses is 45/102 = 0.44");
  says("After 44 heads in 100 tosses it is $45/102 = 0.44$.");
}
// the exercise
{
  const g = 0.55;
  ok(near(400 * g, 220, 1e-12) && Math.sqrt(400 * g * (1 - g)).toFixed(2) === "9.95" && Math.abs(K.sdsOff(400, 196, g)).toFixed(2) === "2.41" && K.sdRule(g)(400, 196), "exercise 1: mean 220, standard deviation 9.95, 196 heads are 2.41 standard deviations below, and the rule stops");
  says("which is 2.41 standard deviations. The two-standard-deviation rule stops you.");
  ok(lead(400, 196, g).toFixed(2) === "1.13" && !K.learnerRule(g, 20)(400, 196), "exercise 2: the learner holds 1.13 times your money, and the test does not stop");
  says("`learner_lead(400, 196, 0.55)` gives 1.13.");
  const stop = K.stopCounts(400, g, K.learnerRule(g, 20));
  ok(stop.low === 186 && lead(400, 186, g).toFixed(1) === "20.6" && lead(400, 187, g).toFixed(1) === "14.7", "exercise 3: 186 heads or fewer; 20.6 times at 186, 14.7 at 187");
  says("With 186 heads or fewer. `learner_lead(400, 186, 0.55)` gives 20.6, and with 187 heads it gives 14.7.");
}
// the page mounts the lab, and every box that opens is closed
// the pages that send readers here
for (const [file, link] of [
  ["../../../posts/favorable-games-the-ride/index.qmd", "[count the heads](../../series/favorable-games/count-the-heads/)"],
  ["../../../posts/favorable-games-the-learner/index.qmd", "[Count the Heads](../../series/favorable-games/count-the-heads/)"],
  ["../index.qmd", "[Count the Heads](count-the-heads/)"],
])
  ok(read(file).includes(link), `${file} links to the page`);
ok(page.includes('import {headsLab} from "../widgets/headslab.js"') && /\bheadsLab\(\)/.test(page), "the page mounts the lab");
ok((fs.readFileSync(new URL("../count-the-heads/index.qmd", import.meta.url), "utf8").match(/^:::/gm) || []).length % 2 === 0, "every ::: box on the page is closed");

console.log(`${checks - fails}/${checks} checks passed, over ${settings} settings`);
process.exit(fails ? 1 : 0);
