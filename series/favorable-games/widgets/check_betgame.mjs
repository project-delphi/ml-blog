// Plays the game that opens Part 1.1 (betkit.js) and checks its rules, its words, and every
// number that the page writes about it.
//   node series/favorable-games/widgets/check_betgame.mjs
import fs from "node:fs";
import * as G from "./betkit.js";
import { headsAtLeast } from "./nkit.js";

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
const page = fs.readFileSync(new URL("../../../posts/favorable-games-wealthy-friend/index.qmd", import.meta.url), "utf8").replace(/\s+/g, " ");
const says = (s) => ok(page.includes(s), `the page says: ${s}`);

// --- the coins ----------------------------------------------------------------------------------
{
  const games = Array.from({ length: 4000 }, (_, i) => G.newGame(977 * i + 5));
  const heads = games.map((g) => g.coins.reduce((a, b) => a + b, 0));
  const mean = heads.reduce((a, b) => a + b, 0) / heads.length;
  ok(near(mean, 60, 4 * Math.sqrt(24 / 4000)), `4,000 games throw 60 heads in 100 on average (${mean.toFixed(2)})`);
  const sd = Math.sqrt(heads.reduce((a, b) => a + (b - mean) ** 2, 0) / heads.length);
  ok(near(sd, Math.sqrt(24), 0.25), `... give or take 4.9 (${sd.toFixed(2)})`);
  ok(games.every((g) => g.coins.length === 100 && g.coins.every((c) => c === 0 || c === 1)), "100 coins, each 0 or 1");
  ok(G.newGame(7).coins.join() === G.newGame(7).coins.join(), "a seed fixes the coins");
  ok(G.newGame(7).coins.join() !== G.newGame(8).coins.join(), "another seed is another game");
}

// --- the bets -------------------------------------------------------------------------------------
for (const seed of [1, 2, 3, 1961, 40000001]) {
  for (const f of [0, 0.05, 0.2, 0.37, 0.8, 1]) {
    const g = G.newGame(seed);
    let guard = 0;
    while (!G.isOver(g) && guard++ < 200) G.bet(g, f, 1 + (guard % 9));
    const path = G.steady(g.coins, f);
    ok(g.money.every((v, k) => near(v, path[k], 1e-9 * Math.max(1, v))), `the same share on every toss gives the steady path, seed ${seed}, f ${f}`);
    // the formula of the page: (1 + f)^h (1 - f)^(n - h) times the start, while nobody is broke
    if (!path.includes(0)) {
      const h = g.coins.reduce((a, b) => a + b, 0);
      ok(near(Math.log(path[100] / 25), h * Math.log1p(f) + (100 - h) * Math.log1p(-f), 1e-9), `the end is 25 (1 + f)^h (1 - f)^(100 - h), seed ${seed}, f ${f}`);
    }
    // all in, the first tail ends it
    if (f === 1) ok(G.brokeAt(path) === g.coins.indexOf(0) + 1, `all in, broke at the first tail, seed ${seed}`);
    if (f === 0) ok(G.moneyNow(g) === 25, "no bets, no change");
  }
  // what a toss reports is what it does to the money
  const g = G.newGame(seed);
  const played = G.bet(g, 0.3, 12);
  ok(played.length === 12 && G.tossesSoFar(g) === 12, "twelve tosses are twelve tosses");
  ok(played.every((t, k) => near(g.money[k + 1] - g.money[k], t.won, 1e-12) && t.head === (g.coins[k] === 1)), "the tosses report their wins and losses");
  ok(near(played[0].won, (g.coins[0] ? 1 : -1) * 7.5, 1e-12), "a bet of 30% of $25 is $7.50");
}
// a game stops at 100 tosses, or when the money is gone
{
  const g = G.newGame(11);
  G.bet(g, 0.1, 1000);
  ok(G.tossesSoFar(g) === 100 && G.isOver(g), "a game ends after 100 tosses");
  ok(G.bet(g, 0.1, 1).length === 0, "no toss after the end");
  const b = G.newGame(11);
  G.bet(b, 1, 1000);
  ok(G.isBroke(b) && G.isOver(b) && G.tossesSoFar(b) === b.coins.indexOf(0) + 1, "broke is over");
}

// --- the words, for one game of each kind -----------------------------------------------------------
{
  const seen = {};
  for (let seed = 1; seed < 400; seed++)
    for (const f of [0.02, 0.2, 0.6, 1]) {
      const g = G.newGame(seed);
      G.bet(g, f, 100);
      const r = G.result(g);
      ok(["broke", "level", "ahead", "behind"].includes(r.how), "a game ends in one of four ways");
      ok(!/NaN|undefined|Infinity/.test(G.verdict(g)), `clean words, seed ${seed}, f ${f}`);
      if (f === 0.2) ok(r.how === "level", "betting 20% every time is level with Kelly");
      if (f === 1 && r.allInBroke) ok(r.how === "broke" && G.verdict(g).includes(`on toss ${r.allInBroke}`), "all in goes broke on the first tail");
      seen[r.how] = (seen[r.how] || 0) + 1;
    }
  ok(["broke", "level", "ahead", "behind"].every((k) => seen[k] > 20), `all four endings turn up: ${JSON.stringify(seen)}`);
  ok(G.tally(["ahead", "broke", "level", "behind"]) === "Games so far: 4, ahead of Kelly: 1, level: 1, broke: 1.", "the tally counts");
  ok(G.tally(["behind"]) === "Games so far: 1, ahead of Kelly: 0.", "the shortest tally");
  ok(G.fmtMoney(25) === "$25.00" && G.fmtMoney(1234.5) === "$1,235" && G.fmtMoney(2345678) === "$2.35 million", "money reads as money");
}

// --- what the page writes about the game ---------------------------------------------------------------
says("You have \\$25, and a coin that lands heads 60% of the time.");
says("You have 100 tosses.");
says("bets 20% of what they hold");
{
  // The gambler in the middle throws 60 heads in 100 tosses.
  const middle = (f) => 25 * 1.0 * Math.pow(1 + f, 60) * Math.pow(1 - f, 40);
  ok(near(middle(0.2), 187, 0.5), `at 20% the middle turns $25 into $187 (${middle(0.2).toFixed(2)})`);
  says("At 20% the gambler in the middle turns those \\$25 into \\$187.");
  // Kelly is broke in this game with a chance that nobody needs to think about
  const hMost = Math.floor((Math.log(0.01 / 25) - 100 * Math.log(0.8)) / Math.log(1.5));
  const p = 1 - headsAtLeast(100, hMost + 1, 0.6).p;
  ok(p < 1e-5, `Kelly ends below a cent with chance ${p.toExponential(1)}`);
}

console.log(`${checks - fails}/${checks} checks passed`);
process.exit(fails ? 1 : 0);
