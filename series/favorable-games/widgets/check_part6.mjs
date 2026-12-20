// Checks Part 6's lab, "The bill of a race": the gamblers' money and shortfalls against betting
// toss by toss, the bill against the count of the tosses, the numbers that the post quotes from
// the lab, and every setting of the two sliders for bars that would leave the picture.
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

const post = readFileSync(new URL("../../../posts/favorable-games-the-floor/index.qmd", import.meta.url), "utf8");
const X_HI = Number(post.match(/const X_HI = (\d+);/)[1]); // the right end of the lab's axis

const bills = new Map();
function bill(who, stake, goal) {
  const key = `${who} ${stake} ${goal}`;
  if (!bills.has(key)) bills.set(key, K.raceBill(K.raceBettor(who, stake), Math.log(goal)));
  return bills.get(key);
}
const later = (who, stake, goal) => bill(who, stake, goal).tosses - bill("kelly", 0, goal).tosses;
const FOUR = [["kelly", 0], ["fixed", 0.3], ["twocoin", 0], ["plugin", 0]];

// --- the controls ---------------------------------------------------------------------------
ok(K.RACE_GOALS.length === 111 && K.RACE_GOALS[0] === 10 && K.RACE_GOALS[110] === 1e12, "goals run from $10 to $1 trillion");
ok(K.RACE_GOALS.every((g, i) => i === 0 || g > K.RACE_GOALS[i - 1]), "goals rise along the slider");
ok(new Set(K.RACE_GOALS.map(K.fmtGoal)).size === 111, "every goal has its own label");
ok(K.fmtGoal(1e6) === "$1,000,000" && K.fmtGoal(2.5e9) === "$2.5 billion", "goal labels read as money");
for (const g of [10, 300, 1e6, 1e12]) ok(K.RACE_GOALS.includes(g), `goal ${g} is on the slider`);
ok(K.RACE_STAKES.length === 21 && K.RACE_STAKES[0] === 0.1 && K.RACE_STAKES[20] === 0.3, "stakes run from 10% to 30%");
for (const f of [0.19, 0.2, 0.25, 0.3]) ok(K.RACE_STAKES.includes(f), `stake ${f} is on the slider`);

// --- money and shortfalls against betting toss by toss -------------------------------------
{
  const stakeOf = {
    kelly: () => 0.2,
    fixed: () => 0.3,
    twocoin: (k, h) => 2 * K.twoCoinBelief(k, h, 0.6) - 1,
    plugin: (k, h) => 2 * K.plugInBelief(k, h) - 1,
  };
  const growth = (f) => 0.6 * Math.log1p(f) + 0.4 * Math.log1p(-f);
  for (const [who, f] of FOUR) {
    const gambler = K.raceBettor(who, f);
    for (const seed of [1, 2, 3]) {
      const rand = K.mulberry32(seed);
      let h = 0;
      let money = 0;
      for (let k = 0; k < 600; k++) {
        const stake = stakeOf[who](k, h);
        ok(near(gambler.short(h, k - h), growth(0.2) - growth(stake), 1e-9), `${who}: shortfall after ${h} heads in ${k}`);
        const head = rand() < 0.6;
        money += Math.log1p(head ? stake : -stake);
        h += head;
        ok(near(gambler.climb(h, k + 1 - h), money, 1e-8), `${who}: money after ${h} heads in ${k + 1}`);
      }
    }
  }
}

// --- the bill is the count -------------------------------------------------------------------
for (const goal of [10, 300, 1e3, 1e6, 1e9, 1e12])
  for (const [who, f] of [...FOUR, ["fixed", 0.1], ["fixed", 0.19], ["fixed", 0.25]]) {
    const b = bill(who, f, goal);
    ok(near(K.raceFloor(goal) + b.past + b.short, b.tosses, 1e-6 * b.tosses), `${who} ${f}, ${goal}: the bill adds up to the count`);
    ok(b.past > 0 && b.short >= 0, `${who} ${f}, ${goal}: no item is below 0`);
  }
{
  // a stake of 20% is Kelly's
  const a = bill("fixed", 0.2, 1e6);
  const b = bill("kelly", 0, 1e6);
  ok(near(a.tosses, b.tosses, 1e-6) && near(a.short, 0, 1e-9), "always 20% is the Kelly gambler");
  // 4,000 simulated races to $1,000 land within 4 standard errors
  const rand = K.mulberry32(1961);
  const N = 4000;
  let sum = 0;
  let squares = 0;
  for (let i = 0; i < N; i++) {
    let money = 0;
    let n = 0;
    while (money < Math.log(1000)) {
      money += Math.log(rand() < 0.6 ? 1.2 : 0.8);
      n += 1;
    }
    sum += n;
    squares += n * n;
  }
  const mean = sum / N;
  const se = Math.sqrt((squares / N - mean * mean) / N);
  ok(near(mean, bill("kelly", 0, 1000).tosses, 4 * se), `simulated races to $1,000: ${mean.toFixed(1)} +- ${se.toFixed(1)}`);
}

// --- the numbers that the post quotes ------------------------------------------------------
const one = (v) => v.toLocaleString("en-US", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
ok(one(K.raceFloor(1e6)) === "686.1" && one(K.raceFloor(1e12)) === "1,372.3", `floors ${one(K.raceFloor(1e6))} and ${one(K.raceFloor(1e12))}`);
for (const goal of [1e6, 1e12]) {
  ok(bill("kelly", 0, goal).past.toFixed(1) === "4.1", `Kelly pays 4.1 at ${goal}`);
  const s = bill("twocoin", 0, goal);
  ok(s.past.toFixed(1) === "4.1" && s.short.toFixed(1) === "34.4", `the splitter pays 4.1 + 34.4 at ${goal}`);
}
{
  const bar = (who, f, goal) => bill(who, f, goal).past + bill(who, f, goal).short;
  const grows = bar("plugin", 0, 1e12) / bar("plugin", 0, 1e6);
  ok(grows > 1.05 && grows < 1.2, `the learner's bar grows a little (x ${grows.toFixed(2)})`);
  const doubles = bar("fixed", 0.3, 1e12) / bar("fixed", 0.3, 1e6);
  ok(doubles > 1.9 && doubles < 2, `the 30% bar nearly doubles (x ${doubles.toFixed(2)})`);
}
ok(later("plugin", 0, 10).toFixed(1) === "81.5", "$10: the learner arrives 81.5 tosses after Kelly");
ok(FOUR.every(([who, f]) => bill(who, f, 10).tosses <= bill("plugin", 0, 10).tosses), "$10: the learner comes last");
for (const goal of K.RACE_GOALS) {
  const first = bill("plugin", 0, goal).tosses < bill("fixed", 0.3, goal).tosses;
  ok(first === goal >= 300, `goal ${goal}: the learner arrives before "always 30%" from $300 on`);
}
ok(later("fixed", 0.25, 1e6).toFixed(1) === "49.4", "25%: 49.4 tosses later");
ok(later("fixed", 0.3, 1e6).toFixed(1) === "254.5", "30%: 254.5 tosses later");
ok(later("fixed", 0.19, 1e6).toFixed(1) === "1.6", "19%: 1.6 tosses later");

// --- every setting of the sliders ----------------------------------------------------------
let widest = 0;
for (const goal of [...K.RACE_GOALS.filter((g, i) => i % 10 === 0), 2e11, 5e11]) {
  for (const f of K.RACE_STAKES) {
    const b = bill("fixed", f, goal);
    widest = Math.max(widest, b.past + b.short);
    ok([b.tosses, b.past, b.short].every(Number.isFinite), `always ${f}, ${goal}: finite`);
  }
}
for (const goal of K.RACE_GOALS)
  for (const [who] of [["kelly"], ["twocoin"], ["plugin"]]) {
    const b = bill(who, 0, goal);
    widest = Math.max(widest, b.past + b.short);
    ok([b.tosses, b.past, b.short].every(Number.isFinite), `${who}, ${goal}: finite`);
  }
ok(widest < X_HI, `the longest bar is ${widest.toFixed(1)}, the axis ends at ${X_HI}`);
console.log(`longest bar: ${widest.toFixed(1)} of ${X_HI} tosses`);
console.log(`${checks - fails}/${checks} checks passed`);
process.exit(fails ? 1 : 0);
