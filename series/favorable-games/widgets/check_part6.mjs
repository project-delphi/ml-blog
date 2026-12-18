// Checks Part 6's widget, "Where Kelly lands": the numbers the prose quotes from it, and every
// setting of the two sliders for bars or curves that would leave their panels. The panel tops
// are read from the post, so the two cannot drift apart.
//   node series/favorable-games/widgets/check_part6.mjs
import { readFileSync } from "node:fs";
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
const near = (a, b, tol) => Math.abs(a - b) <= tol;

const post = readFileSync(new URL("../../../posts/favorable-games-race/index.qmd", import.meta.url), "utf8");
const array = (name) => JSON.parse(post.match(new RegExp(`const ${name} = (\\[[^\\]]*\\])`))[1]);
const BAR_TOP = array("BAR_TOP");
const COST_TOP = array("COST_TOP");

// --- the controls ---------------------------------------------------------------------------
ok(K.RACE_PS.length === 8 && BAR_TOP.length === 8 && COST_TOP.length === 8, "eight coins, each with its panel tops");
ok(K.RACE_PS[0] === 0.6 && K.RACE_PS.includes(K.RACE_GOLDEN), "the 60% coin comes first and the golden coin is there");
ok(K.RACE_GOALS.length === 111 && K.RACE_GOALS[0] === 10 && K.RACE_GOALS[110] === 1e12, "goals run from $10 to $1 trillion");
ok(K.RACE_GOALS.every((g, i) => i === 0 || g > K.RACE_GOALS[i - 1]), "goals rise along the slider");
ok(new Set(K.RACE_GOALS.map(K.fmtGoal)).size === 111, "every goal has its own label");
for (const g of [1e3, 8e5, 1e6, 1e9, 1e12]) ok(K.RACE_GOALS.includes(g), `goal ${g} is on the slider`);
ok(K.fmtGoal(1e6) === "$1,000,000" && K.fmtGoal(2.5e9) === "$2.5 billion", "goal labels read as money");

// --- the numbers the prose quotes ----------------------------------------------------------
const million = Math.log(1e6);
{
  const t = K.raceTiles(0.6, million);
  ok(t.plays === "690.3" && t.floor === "686.1" && t.cost === "4.14" && t.landing === "+8.8%", `60% coin, $1 million: ${JSON.stringify(t)}`);
  const costs = K.RACE_GOALS.filter((g) => g >= 1000).map((g) => Number(K.raceTiles(0.6, Math.log(g)).cost));
  ok(Math.min(...costs) === 4.09 && Math.max(...costs) === 4.16, `60% coin: extra tosses from $1,000 up stay between 4.09 and 4.16 (${Math.min(...costs)} to ${Math.max(...costs)})`);
  // "the bars stay close to the dashed outline" from $1,000 up
  let worst = 0;
  for (const g of K.RACE_GOALS.filter((v) => v >= 1000)) {
    const b = K.overshootBins(0.6, Math.log(g));
    b.now.forEach((c, k) => { worst = Math.max(worst, Math.abs(c - b.limit[k])); });
  }
  ok(worst < 0.012, `60% coin: no bar is more than 1.2 points off the outline (${worst.toFixed(4)})`);
}
{
  const g = K.RACE_GOLDEN;
  const span = Math.log(2 * g);
  const rung = span / K.growthStar(g);
  ok(near(rung, 2.34, 0.005), `golden coin: a rung takes 2.34 tosses (${rung})`);
  for (const [goal, where] of [[8e5, "+43.7%"], [1e6, "+15.0%"], [1.2e6, "+55.0%"]]) {
    ok(K.raceTiles(g, Math.log(goal)).landing === where, `golden coin, ${goal}: every race ends ${where} past the goal`);
  }
  ok(K.RACE_GOALS[K.RACE_GOALS.indexOf(1e6) + 1] === 1.2e6, "$1.2 million is one step past $1 million");
  ok(near(K.kellyRace(g, million).plays, 67.9, 0.05) && near(K.kellyRace(g, Math.log(8e5)).plays, 67.9, 0.05), "golden coin: $800,000 and $1 million both take 67.9 tosses");
  // one bar, which moves left as the goal rises toward a rung and jumps back right past it
  let last = null;
  let jumps = 0;
  for (const goal of K.RACE_GOALS) {
    const y = Math.log(goal);
    const b = K.overshootBins(g, y);
    const full = [...b.now.keys()].filter((k) => b.now[k] > 1e-9);
    ok(full.length === 1 && near(b.now[full[0]], 1, 1e-9), `golden coin, ${goal}: one bar holds every race`);
    ok(b.limit === null, "golden coin: no outline to settle on");
    const rungAt = Math.ceil(y / span - 1e-9);
    if (last && rungAt === last.rungAt) ok(full[0] <= last.bin, `golden coin, ${goal}: the bar moves left within a rung`);
    if (last && rungAt === last.rungAt + 1 && full[0] > last.bin) jumps++;
    last = { rungAt, bin: full[0] };
  }
  ok(jumps >= 30, `golden coin: the bar jumps back right at most rungs (${jumps})`);
  const costs = K.raceCosts(g, K.raceClimbs(g));
  ok(near(Math.min(...costs), 0, 1e-6) && near(Math.max(...costs), rung, 1e-4), `golden coin: the cost saws between 0 and 2.34 (${Math.min(...costs)} to ${Math.max(...costs)})`);
  const far = K.raceClimbs(g).map((y, i) => [y, costs[i]]).filter(([y]) => y > Math.log(1e11)).map(([, c]) => c);
  ok(Math.min(...far) < 0.15 && Math.max(...far) > 2.2, "golden coin: the saw is as tall at $1 trillion as at the start");
}
{
  // at 0.90 the curve settles, but slowly
  const heads = Math.log(1e12) / Math.log(1.8);
  ok(heads > 40 && heads < 50, `90% coin: $1 trillion is a few dozen heads away (${heads.toFixed(1)})`);
  const lim = K.overshootLimit(0.9).mean / K.growthStar(0.9);
  const swing = (lo, hi) => {
    const c = [];
    for (let y = Math.log(lo); y <= Math.log(hi); y += 0.02) c.push(Math.abs(K.kellyRace(0.9, y).plays - K.raceFloor(0.9, y) - lim));
    return Math.max(...c);
  };
  const s = [swing(1e1, 1e3), swing(1e5, 1e7), swing(1e10, 1e12)];
  ok(s[0] > s[1] && s[1] > s[2], `90% coin: the swings around ${lim.toFixed(2)} shrink as the goal moves away (${s.map((v) => v.toFixed(2))})`);
}

// --- every setting of the sliders ----------------------------------------------------------
let offCurve = 0;
K.RACE_PS.forEach((p, i) => {
  const ys = K.raceClimbs(p);
  const costs = K.raceCosts(p, ys);
  ok(costs.every((c) => Number.isFinite(c) && c >= -1e-6 && c <= COST_TOP[i]), `p=${p.toFixed(3)}: cost curve inside the lower panel (max ${Math.max(...costs).toFixed(3)})`);
  ok(near(ys[ys.length - 1], K.RACE_TOP, 1e-9), `p=${p.toFixed(3)}: the curve reaches $1 trillion`);
  ok(ys.every((y, k) => k === 0 || y > ys[k - 1]), `p=${p.toFixed(3)}: climbs rise, none twice`);
  if (p !== K.RACE_GOLDEN) {
    const lim = K.overshootLimit(p);
    const L = lim.mean / K.growthStar(p);
    ok(L > 0 && L < COST_TOP[i], `p=${p.toFixed(3)}: the dashed line is inside the lower panel`);
  }
  for (const goal of K.RACE_GOALS) {
    const y = Math.log(goal);
    const b = K.overshootBins(p, y);
    const sum = b.now.reduce((s, c) => s + c, 0);
    ok(near(sum, 1, 1e-9), `p=${p.toFixed(3)}, ${goal}: the bars add up to 1`);
    ok(Math.max(...b.now) <= BAR_TOP[i] + 1e-9, `p=${p.toFixed(3)}, ${goal}: bars inside the upper panel (${Math.max(...b.now).toFixed(3)})`);
    if (b.limit) {
      ok(Math.max(...b.limit) <= BAR_TOP[i], `p=${p.toFixed(3)}: outline inside the upper panel`);
      ok(near(b.limit.reduce((s, c) => s + c, 0), 1, 0.02), `p=${p.toFixed(3)}: the outline adds up to 1`);
    }
    const t = K.raceTiles(p, y);
    ok(Object.values(t).every((s) => typeof s === "string" && !/NaN|Infinity/.test(s)), `p=${p.toFixed(3)}, ${goal}: tiles are numbers`);
    ok(Number(t.cost) >= 0 && Number(t.cost) <= COST_TOP[i], `p=${p.toFixed(3)}, ${goal}: marker inside the lower panel`);
    // the marker sits on the curve as drawn
    const k = ys.findIndex((v) => v >= y);
    if (k > 0) {
      const w = (y - ys[k - 1]) / (ys[k] - ys[k - 1]);
      const drawn = costs[k - 1] * (1 - w) + costs[k] * w;
      const off = Math.abs(drawn - (K.kellyRace(p, y).plays - K.raceFloor(p, y))) / COST_TOP[i];
      offCurve = Math.max(offCurve, off);
      ok(off < 1e-6, `p=${p.toFixed(3)}, ${goal}: marker on the curve (off by ${(100 * off).toFixed(1)}% of the panel)`);
    }
  }
});
console.log(`furthest a marker sits from its curve: ${(100 * offCurve).toFixed(1)}% of the panel's height`);
console.log(`${checks - fails}/${checks} checks passed`);
process.exit(fails ? 1 : 0);
