// Checks Part 4's lab, "Buy low, sell high": every rival and every trader against a second
// calculation that follows the two toss by toss in plain numbers, the exact chances against
// every way that 18 tosses can land, against a second exact count and against many simulated
// rivals, the bound, and every number that the post quotes from the lab.
//   node series/favorable-games/widgets/check_part4.mjs
import * as K from "./favkit.js";

let fails = 0;
let checks = 0;
function ok(cond, what) {
  checks++;
  if (!cond) {
    fails++;
    if (fails <= 30) console.log(`FAIL ${what}`);
  }
}
const near = (a, b, tol = 1e-9) => Math.abs(a - b) <= tol * Math.max(1, Math.abs(b));
const LEVELS = Object.entries(K.TRADER_LEVELS);
const HEAD = 1.3 / 1.2; // what a head does to the ratio of a rival who stakes 30%
const TAIL = 0.7 / 0.8;
const EDGE = 1e-9; // the ratio lands on a level only at the start, when it is 1

// --- a second calculation: the two players toss by toss ----------------------------------------
function follow(tosses, a, b) {
  let rival = 1;
  let trader = 1;
  let copying = rival <= a * (1 + EDGE);
  let start = copying ? 0 : -1;
  const traders = [1];
  const climbs = [];
  tosses.forEach((head, i) => {
    const factor = head ? HEAD : TAIL;
    rival *= factor;
    if (copying) trader *= factor;
    traders.push(trader);
    if (copying && rival >= b * (1 - EDGE)) {
      climbs.push([start, i + 1]);
      copying = false;
    } else if (!copying && rival <= a * (1 + EDGE)) {
      copying = true;
      start = i + 1;
    }
  });
  return { traders, climbs, copying };
}

const exact = Object.fromEntries(LEVELS.map(([name, [a, b]]) => [name, K.climbChances(a, b)]));

for (let rival = 1; rival <= K.RIVALS; rival++) {
  const path = K.rivalPath(rival);
  ok(path.length === K.TRADER_TOSSES + 1 && path[0] === 0, `rival ${rival}: starts level with Kelly`);
  const tosses = [];
  let clean = true;
  for (let k = 1; k < path.length; k++) {
    const step = path[k] - path[k - 1];
    const head = step > 0;
    if (!near(Math.exp(step), head ? HEAD : TAIL, 1e-8)) clean = false;
    tosses.push(head);
  }
  ok(clean, `rival ${rival}: every toss is a head or a tail at a 30% stake`);
  for (const [name, [a, b]] of LEVELS) {
    const want = follow(tosses, a, b);
    const got = K.traderRun(path, a, b);
    ok(want.traders.every((v, k) => near(Math.log(v), got.trader[k], 1e-7)), `${name} rival ${rival}: the trader's ratio`);
    ok(JSON.stringify(want.climbs) === JSON.stringify(got.climbs), `${name} rival ${rival}: the climbs`);
    ok(want.copying === got.open >= 0, `${name} rival ${rival}: an unfinished copy at the end`);
    // "Each climb multiplies the trader's ratio by at least b/a", and nothing is lost between climbs
    let before = 0;
    got.climbs.forEach(([s, e], m) => {
      ok(path[s] <= Math.log(a) + EDGE && path[e] >= Math.log(b) - EDGE, `${name} rival ${rival}: climb ${m + 1} goes from a to b`);
      ok(near(got.trader[s], before, 1e-9), `${name} rival ${rival}: nothing is lost while waiting`);
      ok(got.trader[e] - got.trader[s] >= Math.log(b / a) - EDGE, `${name} rival ${rival}: climb ${m + 1} is worth b/a`);
      ok(got.trader[e] >= (m + 1) * Math.log(b / a) - EDGE, `${name} rival ${rival}: ${m + 1} climbs are worth (b/a)^m`);
      before = got.trader[e];
    });
    const lab = K.traderLab(name, rival, exact[name]);
    const last = want.climbs.length ? want.traders[want.climbs[want.climbs.length - 1][1]] : null;
    const m = Math.min(want.climbs.length, K.MOST_CLIMBS);
    ok(lab.tiles.climbs === String(want.climbs.length), `${name} rival ${rival}: tile climbs`);
    const shown = last === null ? "none yet" : last < 10 ? last.toFixed(2) : last.toFixed(1);
    ok(lab.tiles.after === shown, `${name} rival ${rival}: tile after the last climb ${lab.tiles.after} (${last})`);
    ok(near(parseFloat(lab.tiles.chance), 100 * exact[name][m], 0.06), `${name} rival ${rival}: tile chance`);
    ok(near(parseFloat(lab.tiles.bound), 100 * (a / b) ** m, 0.06), `${name} rival ${rival}: tile bound`);
    ok(parseFloat(lab.tiles.chance) <= parseFloat(lab.tiles.bound), `${name} rival ${rival}: the chance is not above the bound`);
  }
}

// --- the exact chances --------------------------------------------------------------------------
// Every way that 18 tosses can land (only the pair 0.5 to 2 needs more tosses for a climb).
const SHORT = 18;
for (const [name, [a, b]] of LEVELS) {
  const brute = new Float64Array(K.MOST_CLIMBS + 1);
  for (let mask = 0; mask < 1 << SHORT; mask++) {
    const tosses = Array.from({ length: SHORT }, (_, i) => Boolean(mask & (1 << i)));
    const heads = tosses.filter(Boolean).length;
    const { climbs } = follow(tosses, a, b);
    const chance = 0.6 ** heads * 0.4 ** (SHORT - heads);
    for (let m = 0; m <= Math.min(climbs.length, K.MOST_CLIMBS); m++) brute[m] += chance;
  }
  const got = K.climbChances(a, b, SHORT);
  ok(brute.every((v, m) => near(v, got[m], 1e-9)), `${name}: every way that ${SHORT} tosses can land`);
}
// A second exact count for a longer game, kept in a table keyed by (heads, copying, climbs).
for (const [name, [a, b]] of LEVELS) {
  const N = 150;
  let now = new Map([[`0,${1 <= a ? 1 : 0},0`, 1]]);
  for (let k = 1; k <= N; k++) {
    const next = new Map();
    for (const [key, chance] of now) {
      const [h, copying, m] = key.split(",").map(Number);
      for (const [head, p] of [[1, 0.6], [0, 0.4]]) {
        const heads = h + head;
        const ratio = HEAD ** heads * TAIL ** (k - heads);
        let [c, climbs] = [copying, m];
        if (c && ratio >= b * (1 - EDGE)) [c, climbs] = [0, Math.min(m + 1, K.MOST_CLIMBS)];
        else if (!c && ratio <= a * (1 + EDGE)) c = 1;
        const to = `${heads},${c},${climbs}`;
        next.set(to, (next.get(to) || 0) + p * chance);
      }
    }
    now = next;
  }
  const want = new Float64Array(K.MOST_CLIMBS + 1);
  for (const [key, chance] of now) for (let m = 0; m <= Number(key.split(",")[2]); m++) want[m] += chance;
  const got = K.climbChances(a, b, N);
  ok(want.every((v, m) => Math.abs(v - got[m]) < 1e-10), `${name}: a second exact count over ${N} tosses`);
}
// Many more rivals, drawn like the ones in the lab.
const MANY = 8000;
const seen = Object.fromEntries(LEVELS.map(([name]) => [name, new Float64Array(K.MOST_CLIMBS + 1)]));
for (let rival = 1; rival <= MANY; rival++) {
  const path = K.rivalPath(rival);
  for (const [name, [a, b]] of LEVELS) {
    const m = Math.min(K.traderRun(path, a, b).climbs.length, K.MOST_CLIMBS);
    for (let i = 0; i <= m; i++) seen[name][i] += 1 / MANY;
  }
}
for (const [name] of LEVELS)
  for (let m = 0; m <= K.MOST_CLIMBS; m++) {
    const p = exact[name][m];
    ok(Math.abs(seen[name][m] - p) <= 4 * Math.sqrt((p * (1 - p)) / MANY) + 1e-9, `${name}: ${m} climbs, ${seen[name][m]} of ${MANY} rivals against ${p}`);
  }
// The bound holds at every bar, in shorter and longer games too.
for (const [name, [a, b]] of LEVELS)
  for (const N of [50, 500, K.TRADER_TOSSES, 3000]) {
    const chances = N === K.TRADER_TOSSES ? exact[name] : K.climbChances(a, b, N);
    ok(near(chances[0], 1, 1e-9), `${name} N=${N}: the chances add up to 1`);
    for (let m = 1; m <= K.MOST_CLIMBS; m++) ok(chances[m] <= (a / b) ** m, `${name} N=${N}: ${m} climbs stay below the bound`);
  }

// --- what the post tells the reader they will see ------------------------------------------------
const FIRST = "0.5 to 1";
const lab = (name, rival) => K.traderLab(name, rival, exact[name]);
ok(LEVELS[0][0] === FIRST && LEVELS.map(([n]) => n).includes("0.8 to 1"), "the toggles that the post names");
// "The lab shows 200 rivals like this"
ok(K.RIVALS === 200 && K.TRADER_TOSSES === 2000, "200 rivals, 2,000 tosses");
// "The lab opens with rival number 84, who makes two climbs. The trader buys at tosses 41 and
// 249, and sells at tosses 81 and 662. At the second sale the trader's ratio is 5.26. Soon after,
// at toss 681, the trader buys a third time, and this time the rival does not come back."
const first = lab(FIRST, 84);
ok(first.tiles.climbs === "2" && first.tiles.after === "5.26", `rival 84: ${JSON.stringify(first.tiles)}`);
ok(JSON.stringify(first.climbs) === "[[41,81],[249,662]]" && first.open === 681, `rival 84: ${JSON.stringify(first.climbs)}, ${first.open}`);
// "Rival number 9 makes five climbs, and the fifth one brings the trader to a ratio of 45.9. Only
// 1.6% of rivals make five climbs or more. The last climb is over at toss 657, and later the
// rival's ratio sinks out of the picture."
const nine = lab(FIRST, 9);
ok(nine.tiles.climbs === "5" && nine.tiles.after === "45.9" && nine.tiles.chance === "1.6%", `rival 9: ${JSON.stringify(nine.tiles)}`);
ok(nine.climbs[4][1] === 657 && nine.path[K.TRADER_TOSSES] < Math.log(0.01), "rival 9: the last climb, and the end");
// "Stay with rival number 9 and switch to 0.8 to 1. The chance of five climbs or more goes up to
// 19.9%. The five climbs only bring the trader to 4.73."
const close = lab("0.8 to 1", 9);
ok(close.tiles.climbs === "5" && close.tiles.after === "4.73" && close.tiles.chance === "19.9%", `rival 9, closer: ${JSON.stringify(close.tiles)}`);
// Closer levels: climbs are more common, and the bound goes down more slowly.
for (let m = 1; m <= K.MOST_CLIMBS; m++) {
  ok(exact["0.8 to 1"][m] > exact[FIRST][m], `0.8 to 1: ${m} climbs are more common`);
  ok(0.8 ** m / 0.8 ** (m - 1) > 0.5 ** m / 0.5 ** (m - 1), `0.8 to 1: the bound falls more slowly at ${m}`);
}
// "Nearly every trader ends like this": copying, and below where the last sale left them.
for (const [name] of LEVELS) {
  const runs = Array.from({ length: K.RIVALS }, (_, i) => lab(name, i + 1));
  const open = runs.filter((r) => r.open >= 0);
  ok(open.length >= 0.95 * K.RIVALS, `${name}: ${open.length} of ${K.RIVALS} traders are copying at the end`);
  const worse = open.filter((r) => r.trader[K.TRADER_TOSSES] < r.trader[r.open]);
  ok(worse.length >= 0.95 * K.RIVALS, `${name}: ${worse.length} of them have lost since they bought`);
}

console.log(`${checks - fails}/${checks} checks passed`);
process.exit(fails ? 1 : 0);
