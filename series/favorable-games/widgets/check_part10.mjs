// Does Part 10's lab show what the post says it shows?
//
// Runs the lab's own functions over all 12 games, both places for the rest of the money and every
// share in options, and compares them with the numbers of the Python pipeline. Exits 1 on any failure.
//
//     node series/favorable-games/widgets/check_part10.mjs

import { readFileSync } from "node:fs";
import { pathToFileURL } from "node:url";

const here = new URL("./favkit.js", import.meta.url);
const K = await import(process.argv[2] ? pathToFileURL(process.argv[2]).href : here.href);
const read = (path) => JSON.parse(readFileSync(new URL(path, import.meta.url), "utf8"));
const lab = read("./leaps-lab.json");
const found = read("../cache/leaps.json"); // what the post quotes

let fails = 0, checks = 0;
function holds(what, ok) {
  checks += 1;
  if (!ok) { fails += 1; console.log(`FAIL ${what}`); }
}
const near = (a, b, tolerance) => Math.abs(a - b) <= tolerance;
const n = (s) => Number(s.replace(/[%$+,]/g, "").replace("−", "-"));
const look = (month, strike, share, rest = "savings") => {
  const game = K.leapsGame(lab, month, strike);
  const you = K.leapsPlay(game, { share, rest }), hill = K.leapsHill(game, rest);
  return { game, you, hill, tiles: K.leapsTiles(game, you, hill) };
};

holds("12 games of 18 years, from 2008", lab.months.length * lab.strikes.length === 12 && Object.keys(lab.games).length === 12
  && Object.values(lab.games).every((rows) => rows.length === 18) && lab.first === 2008);

// every game against Python: the whole hill, its top, the zeros and the dollars
for (const month of lab.months) {
  for (const strike of lab.strikes) {
    const name = `${month} ${strike.toFixed(1)}`, python = found.games[name], percent = Math.round(100 * strike);
    const { game, hill } = look(month, percent, 0);
    for (let i = 0; i <= 100; i++) {
      const theirs = python.growth[i], ours = hill.rates[i];
      const broke = theirs === null || !Number.isFinite(theirs) || theirs < -1e6;
      holds(`${name}: the hill at ${i}%`, broke ? ours === -Infinity : near(ours, theirs, 2e-4));
    }
    holds(`${name}: the top of the hill, ${hill.top}% and ${python.best}`, near(hill.top / 100, python.best, 0.011));
    holds(`${name}: the zeros`, game.rows.filter(([o]) => o === 0).length === python.worthless);
    holds(`${name}: only stocks, only savings`,
      near(Math.exp(look(month, percent, 0, "stocks").you.log) / python.stocks, 1, 1e-3)
      && near(Math.exp(look(month, percent, 0).you.log) / python.savings, 1, 1e-3));
    for (const rest of ["savings", "stocks"]) {
      const all = look(month, percent, 1, rest).you;
      holds(`${name}: everything in options ends in the first bad year`,
        all.broke === game.years[game.rows.findIndex(([o]) => o === 0)] && all.growth === -Infinity);
      for (let share = 0; share <= 100; share += 1) {
        const { you, hill: h, tiles } = look(month, percent, share / 100, rest);
        // the factors of all years multiply to the money at the end
        const product = game.rows.reduce((m, [o, s, b]) => m * ((share / 100) * o + (1 - share / 100) * (rest === "stocks" ? s : b)), 1);
        holds(`${name} ${rest} ${share}%: the path ends where the product does`, share === 100 || near(Math.exp(you.log) / product, 1, 1e-9));
        holds(`${name} ${rest} ${share}%: the dot lies on the hill`, you.growth === h.rates[share]);
        holds(`${name} ${rest} ${share}%: nothing grows faster than the top`, you.growth <= h.rates[h.top]);
        holds(`${name} ${rest} ${share}%: the tiles can be read`, Object.values(tiles).every((t) => !/NaN|undefined|Infinity/.test(t)));
      }
    }
  }
}

// what the post says about the lab
const open = look(1, 100, 0.48).tiles;
holds(`it opens on the top: 48%, $23.68, 5 of 18 (${JSON.stringify(open)})`,
  open.dollar === "$23.68" && open.best === "48%" && open.lost === "5 of 18" && open.growth === "+0.176");
holds("1. at 90% you have 20 cents left, and at 100% nothing",
  look(1, 100, 0.9).tiles.dollar === "$0.20" && look(1, 100, 1).you.broke === 2008);
const mixed = look(1, 100, 0.48, "stocks"), plain = look(1, 100, 0.48);
holds(`2. with the rest in stocks the hill begins much higher, and its top is further left (${mixed.hill.top})`,
  mixed.hill.top < plain.hill.top - 5 && mixed.hill.rates[0] > plain.hill.rates[0] + 0.08);
holds("2. in all five bad years stocks did worse than the savings account, or nearly as badly",
  mixed.game.rows.filter(([o]) => o === 0).every(([, s, b]) => s < b + 0.03));
const cheap = look(1, 110, 0.43), later = look(4, 110, 0.43);
holds(`3. a strike of 110% in January: best share 43%, $57.26 (${JSON.stringify(cheap.tiles)})`,
  cheap.tiles.best === "43%" && near(n(cheap.tiles.dollar), 57.26, 0.02));
holds("3. in one of the years it brought back more than eight times its price",
  cheap.game.rows.filter(([o]) => o > 8).length === 1);
holds(`4. the same in April: the dollar shrinks or hardly grows, and the top is far to the left (${JSON.stringify(later.tiles)})`,
  n(later.tiles.dollar) < 2 && later.hill.top < 25 && Math.exp(look(4, 110, later.hill.top / 100).you.log) < 3.1);

console.log(`${checks - fails}/${checks} checks passed`);
process.exit(fails ? 1 : 0);
