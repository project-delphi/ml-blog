// Plays the game of Part 7.2 (ticketkit.js) and checks its rules, its words, and every number
// that the page writes about it.
//   node series/favorable-games/widgets/check_ticketgame.mjs
import fs from "node:fs";
import * as G from "./ticketkit.js";
import { bestChance, chanceAfterBet } from "./favkit.js";

let fails = 0;
let checks = 0;
function ok(cond, what) {
  checks++;
  if (!cond) {
    fails++;
    console.log(`FAIL ${what}`);
  }
}
const near = (a, b, tol = 1e-9) => Math.abs(a - b) <= tol;
const page = fs.readFileSync(new URL("../../../posts/favorable-games-nearest-stone/index.qmd", import.meta.url), "utf8").replace(/\s+/g, " ");
const says = (s) => ok(page.includes(s), `the page says: ${s}`);
const P = G.RULES.chance;
const percent = (c) => `${(100 * c).toFixed(1)}%`;

// Every game that three coins can make, whatever the random numbers.
const EIGHT = Array.from({ length: 8 }, (_, i) => [(i >> 2) & 1, (i >> 1) & 1, i & 1]);
function gameOf(coins, start) {
  const g = G.newGame(1, start);
  g.coins = [...coins];
  return g;
}
const STARTS = [];
for (let m = G.RULES.least; m <= G.RULES.most; m += G.RULES.startStep) STARTS.push(m);

// --- the coins -----------------------------------------------------------------------------------
{
  const games = Array.from({ length: 6000 }, (_, i) => G.newGame(977 * i + 5));
  const heads = games.reduce((sum, g) => sum + g.coins.reduce((a, b) => a + b, 0), 0) / (3 * games.length);
  ok(near(heads, 0.6, 4 * Math.sqrt(0.24 / (3 * games.length))), `heads 60% of the time (${heads.toFixed(4)})`);
  ok(G.newGame(7).coins.join() === G.newGame(7).coins.join(), "a seed fixes the coins");
}

// --- the tickets ---------------------------------------------------------------------------------
ok(G.sequences(3).join() === "HHH,HHT,HTH,THH,HTT,THT,TTH,TTT", "the tickets, the fewest tails first");
for (const start of STARTS) {
  for (const coins of EIGHT) {
    // walk down every record, and look at every bet on the way
    const g = gameOf(coins, start);
    let guard = 0;
    while (!G.isOver(g) && guard++ < 5) {
      const n = G.tossesLeft(g);
      const m = G.moneyNow(g);
      const price = 1000 / 2 ** (n - 1);
      for (let b = 0; b <= G.mostNow(g); b += G.RULES.betStep) {
        const all = G.tickets(g, b);
        const mine = all.filter((t) => t.owned);
        const pays = Math.floor((m + b) / price + 1e-9) + Math.floor((m - b) / price + 1e-9);
        ok(mine.length === pays, `start ${start}, ${G.record(g)}, bet ${b}: ${mine.length} tickets, the money pays for ${pays}`);
        ok(near(G.chanceNow(g, b), chanceAfterBet(P, n, m, b)), `start ${start}, ${G.record(g)}, bet ${b}: the chance is the one of favkit`);
        ok(all.length === 8 && all.every((t) => t.alive === t.name.startsWith(G.record(g))), "a ticket is out when a toss was different");
      }
      ok(near(all8(g), 1), "the chances of the tickets that are alive add up to 1");
      ok(near(G.bestNow(g), bestChance(P, n, m)), "the best chance");
      const b = G.breimansBet(g);
      ok(near(G.chanceNow(g, b), G.bestNow(g)), `start ${start}, ${G.record(g)}: Breiman's bet ${b} has the best chance`);
      ok(b % G.RULES.betStep === 0 && b <= G.mostNow(g), `Breiman's bet ${b} is on the slider`);
      ok(G.onStone(m - b, n - 1) || G.onStone(m + b, n - 1), "Breiman's bet lands on a stone");
      const before = m;
      const t = G.toss(g, b);
      ok(near(G.moneyNow(g), before + (t.head ? b : -b)), "a head wins the bet and a tail loses it");
    }
    // Breiman's bets win with the tickets that he owned at the start, and with no others
    const name = coins.map((c) => (c ? "H" : "T")).join("");
    const first = gameOf(coins, start);
    const owned = G.owned(first, G.breimansBet(first));
    ok(G.isThere(g) === owned.includes(name), `start ${start}, ${name}: at the goal exactly with an owned ticket`);
    ok(owned.length === Math.floor(start / 125), `start ${start}: ${owned.length} tickets`);
  }
}
function all8(g) {
  return G.tickets(g, 0).reduce((sum, t) => sum + t.chance, 0);
}

// --- playing many games ----------------------------------------------------------------------------
{
  let there = 0;
  const many = 20000;
  for (let seed = 1; seed <= many; seed++) {
    const g = G.newGame(seed * 7919);
    while (!G.isOver(g)) G.toss(g, G.breimansBet(g));
    there += G.isThere(g);
  }
  ok(near(there / many, 0.648, 4 * Math.sqrt((0.648 * 0.352) / many)), `Breiman's bets win ${percent(there / many)} of ${many} games`);
}

// --- the words -------------------------------------------------------------------------------------
{
  const seen = new Set();
  for (const start of STARTS)
    for (const coins of EIGHT)
      for (const how of [0, 0.5, 1, "stone"]) {
        const g = gameOf(coins, start);
        let guard = 0;
        while (!G.isOver(g) && guard++ < 5) {
          const b = how === "stone" ? G.breimansBet(g) : 10 * Math.round((how * G.mostNow(g)) / 10);
          const words = G.tossWords(G.toss(g, b)).join(" ") + " " + G.standWords(g);
          ok(!/NaN|undefined|Infinity|\$-/.test(words), `clean words: ${words}`);
          if (G.isOver(g)) seen.add(G.isThere(g) ? "goal" : G.moneyNow(g) === 0 ? "nothing" : G.tossesLeft(g) ? "too little" : "no toss");
        }
      }
  ok(["goal", "nothing", "too little", "no toss"].every((k) => seen.has(k)), `all four endings turn up: ${[...seen]}`);
  const g = gameOf([1, 0, 1], 500);
  ok(G.standWords(g) === "You hold $500 with three tosses left, and a ticket costs $125.", G.standWords(g));
  G.toss(g, 250);
  ok(G.standWords(g) === "You hold $750 with two tosses left, and a ticket costs $250.", G.standWords(g));
  G.toss(g, 250);
  G.toss(g, 500);
  ok(G.standWords(g) === "You hold $1,000. You are at the goal!", G.standWords(g));
  ok(G.tally([true, false, true]) === "Games so far: 3, at the goal: 2.", "the tally counts");
}

// --- what the page writes about the game --------------------------------------------------------------
{
  const g = G.newGame(1, 500);
  const at = (b) => [G.owned(g, b).length, percent(G.chanceNow(g, b))].join(" ");
  ok([0, 250, 500].map(at).join() === "4 60.0%,4 64.8%,4 60.0%", `$500: ${[0, 250, 500].map(at)}`);
  for (let b = 10; b < 500; b += 10) if (b !== 250) ok(at(b) === "3 50.4%", `$500, a bet of $${b}: ${at(b)}`);
  says("With a bet of \\$0, \\$250 or \\$500 you own four tickets, and your chance is 60.0%, 64.8% and 60.0%. With every bet in between you own only three, and your chance is 50.4%.");
  for (const coins of EIGHT) {
    const h = gameOf(coins, 500);
    while (!G.isOver(h)) {
      G.toss(h, G.breimansBet(h));
      ok(G.onStone(G.moneyNow(h), G.tossesLeft(h)), "from $500 every toss leads to a stone");
    }
  }
  says("From \\$500 it takes you to a stone after every toss, whether you win or lose.");
  const three = G.newGame(1, 300);
  for (let b = 0; b <= 300; b += 10) {
    const want = b <= 50 || b >= 200 ? "36.0%" : "21.6%";
    ok(percent(G.chanceNow(three, b)) === want, `$300, a bet of $${b}: ${percent(G.chanceNow(three, b))}`);
  }
  says("Up to \\$50 your chance is 36.0%, with the tickets HHH and THH. In between it is only 21.6%. And from \\$200 on it is 36.0% again, because then you own two tickets that begin with a head.");
  for (const b of [200, 250, 300]) {
    const mine = G.owned(three, b);
    ok(mine.length === 2 && mine.every((s) => s.startsWith("H")), `$300, a bet of $${b}: ${mine.join(" and ")}`);
  }
  for (const b of [0, 50]) ok(G.owned(three, b).sort().join() === "HHH,THH", `$300, a bet of $${b}: HHH and THH`);
  says("You have three tosses to get from \\$500 to \\$1,000.");
}

console.log(`${checks - fails}/${checks} checks passed`);
process.exit(fails ? 1 : 0);
