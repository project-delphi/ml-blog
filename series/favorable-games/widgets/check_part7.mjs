// Does Part 7's lab show what the post says it shows?
//
// Runs the lab's own functions over every setting of its three sliders, and the chance after any
// bet, which the ticket game of Part 7.2 uses as well. Exits 1 on any failure.
//
//     node series/favorable-games/widgets/check_part7.mjs

import { pathToFileURL } from "node:url";

const here = new URL("./favkit.js", import.meta.url);
const K = await import(process.argv[2] ? pathToFileURL(process.argv[2]).href : here.href);

let fails = 0, checks = 0;
function holds(what, ok) {
  checks += 1;
  if (!ok) { fails += 1; console.log(`FAIL ${what}`); }
}
const near = (a, b) => Math.abs(a - b) < 1e-9;

const { goal: GOAL, moneyStep, betStep, maxTosses } = K.DEADLINE;
const COINS = Array.from({ length: 45 }, (_, i) => (51 + i) / 100);
const MONEY = Array.from({ length: GOAL / moneyStep + 1 }, (_, i) => i * moneyStep);
const TOSSES = Array.from({ length: maxTosses }, (_, i) => i + 1);

// As it opens: the 60% coin, three tosses and $500.
const open = K.deadlineTiles(0.6, 3, 500);
holds("opens with 4 of 8, 64.8%, $250",
  open.tickets === "4 of 8" && open.best === "64.8%" && open.rule === "$250");

// A program of its own: the best chance from every amount, by trying every bet in steps of 50 cents.
function byTrying(p, n) {
  const G = GOAL / betStep;
  let chance = Array.from({ length: G + 1 }, (_, i) => (i === G ? 1 : 0));
  for (let k = 0; k < n; k++) {
    const next = new Array(G + 1).fill(0);
    for (let i = 0; i <= G; i++) {
      for (let b = 0; b <= Math.min(i, G - i); b++) {
        next[i] = Math.max(next[i], p * chance[i + b] + (1 - p) * chance[i - b]);
      }
    }
    chance = next;
  }
  return (money) => chance[money / betStep];
}
for (const n of TOSSES) {
  const tried = byTrying(0.6, n);
  for (const m of MONEY) holds(`best chance, ${n} tosses, $${m}`, near(tried(m), K.bestChance(0.6, n, m)));
}

// 1. The triangles and Breiman's bet do not move with the coin, and the best chance does.
for (const n of TOSSES) {
  for (const m of MONEY) {
    const rule = K.stoneBet(n, m);
    let last = -1;
    for (const p of COINS) {
      const ranges = K.bestBets(p, n, m);
      holds(`a best bet exists: ${p}, ${n}, $${m}`, ranges.length > 0);
      holds(`Breiman's bet is one of them: ${p}, ${n}, $${m}`,
        ranges.some(([a, b]) => rule >= a - 1e-9 && rule <= b + 1e-9));
      holds(`the best bets do not depend on the coin: ${p}, ${n}, $${m}`,
        JSON.stringify(ranges) === JSON.stringify(K.bestBets(0.6, n, m)));
      const best = K.bestChance(p, n, m);
      const none = m * 2 ** n < GOAL, all = m >= GOAL;
      holds(`the best chance grows with the coin: ${p}, ${n}, $${m}`, none || all ? true : best > last);
      last = best;
      // No bet has more than the best chance, and exactly the best bets have it.
      for (const bet of [0, 50, 100, 250]) {
        if (bet > K.mostToBet(m)) continue;
        const mine = K.chanceAfterBet(p, n, m, bet);
        const isBest = ranges.some(([a, b]) => bet >= a && bet <= b);
        holds(`your bet: ${p}, ${n}, $${m}, $${bet}`, all || (mine <= best + 1e-9 && near(mine, best) === isBest));
      }
    }
  }
}

// 2. With $300 and three tosses: 36.0% up to $50, 21.6% right after it, 36.0% again from $200 on.
for (let bet = 0; bet <= 300; bet += betStep) {
  const want = bet <= 50 || bet >= 200 ? 0.36 : 0.216;
  holds(`$300, a bet of $${bet}`, near(K.chanceAfterBet(0.6, 3, 300, bet), want));
}
holds("two thick marks", JSON.stringify(K.bestBets(0.6, 3, 300)) === "[[0,50],[200,300]]");

// 3. With $500: the best chance for one to five tosses, and Breiman's bet at two and four.
const best = TOSSES.map((n) => K.deadlineTiles(0.6, n, 500).best).join(" ");
holds("60.0, 60.0, 64.8, 64.8, 68.3", best === "60.0% 60.0% 64.8% 64.8% 68.3%");
const rules = TOSSES.map((n) => K.deadlineTiles(0.6, n, 500).rule).join(" ");
holds("$0 at two and four tosses", rules === "$500 $0 $250 $0 $187.50");

// The note under the lab: the grey triangle holds every bet that makes sense.
holds("never more than you have, never more than you need",
  MONEY.every((m) => K.mostToBet(m) === Math.min(m, GOAL - m)) && K.mostToBet(500) === GOAL / 2);

console.log(`${checks - fails}/${checks} checks passed`);
process.exit(fails ? 1 : 0);
