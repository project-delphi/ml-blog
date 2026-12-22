// Does Part 8's lab show what the post says it shows?
//
// Runs the lab's own functions over every setting of its two sliders. Exits 1 on any failure.
//
//     node series/favorable-games/widgets/check_part8.mjs

import { readFileSync } from "node:fs";
import { pathToFileURL } from "node:url";

const here = new URL("./favkit.js", import.meta.url);
const K = await import(process.argv[2] ? pathToFileURL(process.argv[2]).href : here.href);
const read = (path) => JSON.parse(readFileSync(new URL(path, import.meta.url), "utf8"));
const data = read("./elec-lab.json");
const found = read("../cache/elec-bets.json"); // what the post quotes

let fails = 0, checks = 0;
function holds(what, ok) {
  checks += 1;
  if (!ok) { fails += 1; console.log(`FAIL ${what}`); }
}
const at = (trees) => data.trees.indexOf(trees);
const share = (s) => data.shares.findIndex((v) => Math.abs(v - s) < 1e-9);
const tiles = (trees, s) => K.elecTiles(data, at(trees), share(s));
const EDGE = 400 * Math.LN10;

// the file
holds("21 shares from 0 to 1 in steps of 5%", data.shares.length === 21 && data.shares.every((v, i) => Math.abs(v - i / 20) < 1e-9));
holds("every table has one row per number of trees and one column per share",
  [data.growth, data.right, data.weeks].every((t) => t.length === data.trees.length && t.every((r) => r.length === data.shares.length)));
holds("81 weeks", data.weeks.every((r) => r.every((w) => w.length === 81)));
holds("the same bets and the same Market as in the post", data.bets === found.bets &&
  Math.abs(data.market.log_loss - found.market.log_loss) < 1e-7 && Math.abs(data.market.right - found.market.right) < 1e-7);

// as it opens: 100 trees and the full bet
const open = tiles(100, 1);
holds(`opens with 87.5%, 0.3038, +0.0310 and a fortune (${JSON.stringify(open)})`,
  open.right === "87.5%" && open.loss === "0.3038" && open.growth === "+0.0310" && open.end.replace(/\u00a0/g, " ") === "$1.6 × 10³⁶⁷");

for (let t = 0; t < data.trees.length; t++) {
  const of = found.trees[String(data.trees[t])];
  for (let s = 0; s < data.shares.length; s++) {
    const bet = K.elecBet(data, t, s), name = `${data.trees[t]} trees, ${data.shares[s]}`;
    holds(`${name}: the path starts at $1 and has 81 weeks`, bet.path[0] === 0 && bet.path.length === 82);
    // the path stops 47 bets before the end, and its weeks are rounded to hundredths
    const last = bet.path[81], whole = 81 * 336;
    const slack = 0.5 + Math.abs(bet.growth) * 47 + 47 * (0.1 + 3 * Math.abs(bet.growth));
    holds(`${name}: the path ends where the growth rate says (${last.toFixed(1)}, ${bet.end.toFixed(1)})`, Math.abs(last - bet.end) < slack || data.bets - whole !== 47);
    holds(`${name}: the log-loss is the Market's minus the growth rate`, Math.abs(bet.logLoss + bet.growth - data.market.log_loss) < 1e-12);
    const line = K.untilItLeaves(bet.path.map((y, w) => [w, y]), -EDGE, EDGE);
    holds(`${name}: the line stays in its panel`, line.length > 0 && line.every(([w, y]) => w >= 0 && w <= 81 && Math.abs(y) <= EDGE + 1e-9));
    holds(`${name}: and it is complete unless it runs into an edge`, line.length === 82 || Math.abs(Math.abs(line[line.length - 1][1]) - EDGE) < 1e-9);
    for (const text of Object.values(K.elecTiles(data, t, s))) holds(`${name}: no broken number: ${text}`, !/NaN|undefined|Infinity/.test(text));
  }
  holds(`${data.trees[t]} trees: the full bet is the model alone`, Math.abs(data.growth[t][20] - of.growth) < 1e-7 && Math.abs(data.right[t][20] - of.right) < 1e-5);
  holds(`${data.trees[t]} trees: no bet, no growth, and the Market's forecast`, data.growth[t][0] === 0 && Math.abs(data.right[t][0] - data.market.right) < 1e-5);
  const zero = K.elecTiles(data, t, 0);
  holds(`${data.trees[t]} trees, a share of 0: $1 for ever`, zero.end === "$1" && zero.growth === "0.0000" && zero.right === "86.4%");
}

// the four things to try
const right = data.trees.filter((k) => k >= 100).map((k) => Number(tiles(k, 1).right.slice(0, -1)));
holds(`more trees hardly change how often you are right (${right})`, Math.max(...right) - Math.min(...right) < 1);
holds("the money shrinks from 700 trees on", data.trees.filter((k) => k >= 100).every((k) => (tiles(k, 1).growth.startsWith("−")) === (k >= 700)));
holds("1,000 trees: the full bet falls, half of it climbs", tiles(1000, 1).growth === "−0.0347" && tiles(1000, 0.5).growth === "+0.0252");
const top = (k) => data.shares[data.growth[at(k)].indexOf(Math.max(...data.growth[at(k)]))];
holds(`the best shares of 10, 100, 1,000 and 3,000 trees are 10%, 80%, 50% and 40% (${[10, 100, 1000, 3000].map(top)})`,
  [10, 100, 1000, 3000].map(top).join() === "0.1,0.8,0.5,0.4");

// the helper that cuts a line at the edge of its panel
const cut = K.untilItLeaves([[0, 0], [1, -300], [2, -500], [3, -200]], -400, 400);
holds("a line is cut where it first leaves", cut.length === 3 && Math.abs(cut[2][0] - 1.5) < 1e-12 && cut[2][1] === -400);
holds("a fortune of a log of 0 is $1", K.fmtFortune(0) === "$1");
holds("no fortune is lost in the format", K.fmtFortune(-946.2).startsWith("$") && K.fmtFortune(-946.2).includes("10⁻⁴¹¹"));

console.log(`${checks - fails}/${checks} checks passed`);
process.exit(fails ? 1 : 0);
