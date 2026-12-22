// Does Part 9's lab show what the post says it shows?
//
// Runs the lab's own functions over the years, the stakes and the switch, and compares them with
// the numbers of the Python pipeline. Exits 1 on any failure.
//
//     node series/favorable-games/widgets/check_part9.mjs

import { readFileSync } from "node:fs";
import { pathToFileURL } from "node:url";

const here = new URL("./favkit.js", import.meta.url);
const K = await import(process.argv[2] ? pathToFileURL(process.argv[2]).href : here.href);
const read = (path) => JSON.parse(readFileSync(new URL(path, import.meta.url), "utf8"));
const market = K.sp500Read(read("./sp500-lab.json"));
const found = read("../cache/sp500.json"); // what the post quotes

let fails = 0, checks = 0;
function holds(what, ok) {
  checks += 1;
  if (!ok) { fails += 1; console.log(`FAIL ${what}`); }
}
const near = (a, b, tolerance) => Math.abs(a - b) <= tolerance;
const FIRST = market.years[0], LAST = market.years[market.years.length - 1];
const look = (from, to, stake, follow = false) => {
  const you = K.sp500Play(market, { from, to, stake, follow });
  const hill = K.sp500Hill(market, { from, to, follow });
  return { you, hill, tiles: K.sp500Tiles(market, you, hill) };
};

// the file
holds("8,516 days, 1993 to 2026", market.extra.length === found.facts.days && FIRST === 1993 && LAST === 2026);
holds("stakes from 0% to 700% in steps of 5%", market.stakes.length === 141 && market.stakes.every((v, i) => near(v, i / 20, 1e-9)));
holds("the years cover all days without a hole", market.years.every((y) => {
  const [a, b] = K.sp500Range(market, y, y);
  return b - a > 220 && b - a < 255 && (y === LAST ? b === market.extra.length : b === K.sp500Range(market, y + 1, y + 1)[0]);
}));

// the hill and the follower against Python
const all = K.sp500Hill(market, { from: FIRST, to: LAST });
for (let i = 0; i < market.stakes.length; i++) {
  const j = found.hill.stakes.findIndex((v) => near(v, market.stakes[i], 1e-9));
  holds(`the hill at ${market.stakes[i]}`, near(all.rates[i], found.hill.growth[j], 4e-4));
}
holds("its top is 265%", market.stakes[all.top] === found.hill.best);
for (const [name, p] of Object.entries(found.periods)) {
  const [from, to] = name.split("–").map(Number);
  holds(`${name}: the best stake is ${p.best}`, near(market.stakes[K.sp500Hill(market, { from, to }).top], p.best, 1e-9));
}
const weights = market.weight.slice(21);
holds("the weights have the mean 1, and the first 21 days have none",
  near(weights.reduce((a, b) => a + b, 0) / weights.length, 1, 1e-9) && market.weight.slice(0, 21).every((w) => w === 0));
const half = found.hill.best / 2, follower = K.sp500Play(market, { from: FIRST, to: LAST, stake: half, follow: true });
holds("the follower grows as in the post", near(follower.growth, found.crashes.half_by_wildness.growth, 4e-4));
holds("the follower's worst fall", near(follower.fall, found.crashes.half_by_wildness.worst_fall, 2e-3));
holds("the follower's largest stake", near(half * Math.max(...market.weight), found.crashes.half_by_wildness.largest_stake, 5e-3));
for (const [name, stake] of [["stocks", 1], ["half", half], ["kelly", found.hill.best]]) {
  const p = K.sp500Play(market, { from: FIRST, to: LAST, stake });
  holds(`${name}: growth and worst fall`, near(p.growth, found.crashes[name].growth, 3e-4) && near(p.fall, found.crashes[name].worst_fall, 2e-3));
}

// what the tasks under the lab say
const open = look(1993, 2026, 2.65).tiles;
holds(`1. it opens with $161, a worst fall of 96% and a best stake of 265% (${JSON.stringify(open)})`,
  open.dollar === "$161" && open.growth === "+0.150" && open.fall === "96%" && open.best === "265%");
const before = look(1993, 1999, 6.3).tiles;
holds(`2. 1993 to 1999: the top is at 630%, and $1 became $48 (${JSON.stringify(before)})`,
  before.best === "630%" && /^\$48\./.test(before.dollar));
const after = look(2000, 2009, 6.3).tiles;
holds(`2. 2000 to 2009 with the same stake: nothing is left (${JSON.stringify(after)})`,
  Number(after.dollar.slice(1)) < 0.0001 && after.fall === ">99%" && after.best === "0%");
const tops = [];
for (let y = FIRST; y + 9 <= LAST; y++) tops.push(market.stakes[K.sp500Hill(market, { from: y, to: y + 9 }).top]);
holds(`3. the top of ten years wanders from 0% to more than 500% (${tops.join(" ")})`,
  Math.min(...tops) === 0 && Math.max(...tops) > 5 && Math.max(...tops) < 7);
const fixed = look(1993, 2026, 1.35).tiles, calm = look(1993, 2026, 1.35, true).tiles, more = look(1993, 2026, 1.8, true).tiles;
const n = (s) => Number(s.replace(/[%$+,]/g, "").replace("−", "-"));
holds(`4. with 135% the worst fall gets much smaller and the growth rate a little (${JSON.stringify([fixed, calm])})`,
  n(calm.fall) < n(fixed.fall) - 15 && n(calm.growth) < n(fixed.growth) && n(calm.growth) > n(fixed.growth) - 0.02);
holds(`4. with 180% and less when it is wild: more growth than 135% every day, and still a smaller fall (${JSON.stringify(more)})`,
  n(more.growth) > n(fixed.growth) && n(more.fall) < n(fixed.fall));
holds(`4. the numbers that the step prints: 68% to 50%, +0.120 to +0.111, then +0.132 and 61% (${JSON.stringify([fixed, calm, more])})`,
  fixed.fall === "68%" && calm.fall === "50%" && fixed.growth === "+0.120" && calm.growth === "+0.111"
  && more.growth === "+0.132" && more.fall === "61%");
holds(`2. less than a hundredth of a cent (${after.dollar})`, Number(after.dollar.slice(1)) < 0.0001);
holds(`3. the top jumps between 0% and more than 500% (${Math.min(...tops)} to ${Math.max(...tops)})`,
  Math.min(...tops) === 0 && Math.max(...tops) > 5);

// every pair of years with a few stakes: the numbers belong together, and the lines stay in their panels
const STAKES = [0, 0.5, 1, 1.35, 2.65, 4.5, 7];
for (let from = FIRST; from <= LAST; from++) {
  for (let to = from; to <= LAST; to += to < from + 3 ? 1 : 4) {
    for (const follow of [false, true]) {
      const hill = K.sp500Hill(market, { from, to, follow }), best = hill.rates[hill.top];
      holds(`${from}-${to}: the top of the hill is the largest rate`, hill.rates.every((g) => g <= best));
      const ceiling = Math.max(0.06, best) * 1.18, floor = -0.6 * ceiling;
      const line = K.untilItLeaves(market.stakes.map((v, i) => [v, hill.rates[i]]).filter(([, g]) => Number.isFinite(g)), floor, ceiling);
      holds(`${from}-${to}: the hill stays in its panel`, line.length > 1 && line.every(([, g]) => g >= floor - 1e-12 && g <= ceiling + 1e-12));
      for (const stake of STAKES) {
        const you = K.sp500Play(market, { from, to, stake, follow }), name = `${from}-${to}, ${stake}${follow ? ", follows" : ""}`;
        const i = market.stakes.findIndex((v) => near(v, stake, 1e-9));
        holds(`${name}: the dot lies on the hill`, you.broke ? hill.rates[i] === -Infinity : near(you.growth, hill.rates[i], 1e-9));
        const [day, log] = you.path[you.path.length - 1];
        holds(`${name}: the path ends where the growth rate says`, you.broke ? log === -Infinity : day === you.days && near(log, (you.growth * you.days) / 252, 1e-9));
        holds(`${name}: the worst fall is a share`, you.fall >= 0 && you.fall <= 1);
        const t = K.sp500Tiles(market, you, hill);
        holds(`${name}: the tiles can be read (${JSON.stringify(t)})`, Object.values(t).every((s) => typeof s === "string" && s.length > 0 && !/NaN|undefined|e-|Infinity/.test(s)));
      }
    }
  }
}

console.log(`${checks - fails}/${checks} checks passed`);
process.exit(fails ? 1 : 0);
