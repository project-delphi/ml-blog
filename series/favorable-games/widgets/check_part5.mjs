// Checks Part 5's lab, "Two learners against Kelly": the closed-form leads against betting
// toss by toss, the numbers that the post quotes from the lab, and every setting of the two
// sliders for values that would fall outside their panels or that are not finite.
// In the code the learner is "plugin" and the splitter is "twocoin".
//   node series/favorable-games/widgets/check_part5.mjs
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
const LN2 = Math.log(2);
const WHO = ["plugin", "twocoin"];

// The panels' ranges, as the lab draws them.
const LEAD_HI = 3; // log10 of the top of the upper panel
const SUM_HI = 6;

// --- the controls ---------------------------------------------------------------------------
ok(K.LEARNER_PS.length === 40 && K.LEARNER_PS[0] === 0.51 && K.LEARNER_PS[39] === 0.9, "the coin runs from 51% to 90%");
for (const p of [0.6, 0.52, 0.9]) ok(K.LEARNER_PS.includes(p), `the ${100 * p}% coin is on the slider`);
for (const n of [1000, 10000, 100000]) ok(K.READ_TOSSES.includes(n), `toss ${n} is on the slider`);

// --- the closed forms against betting toss by toss -----------------------------------------
for (const p of [0.51, 0.6, 0.9]) {
  const rand = K.mulberry32(77);
  let h = 0;
  let logKelly = 0;
  const logS = { plugin: 0, twocoin: 0 };
  for (let k = 0; k < 5000; k++) {
    const head = rand() < p;
    const guess = { plugin: K.plugInBelief(k, h), twocoin: K.twoCoinBelief(k, h, p) };
    for (const who of WHO) logS[who] += Math.log(2 * (head ? guess[who] : 1 - guess[who]));
    logKelly += Math.log(2 * (head ? p : 1 - p));
    h += head;
    const n = k + 1;
    if (n % 97 === 0 || n === 5000) {
      ok(near(logKelly - logS.plugin, K.plugInLogLead(n, h, p), 1e-8), `learner, p=${p} n=${n}`);
      ok(near(logKelly - logS.twocoin, K.twoCoinLogLead(n, h, p), 1e-8), `splitter, p=${p} n=${n}`);
    }
  }
  // the splitter is two gamblers with half of the money each
  for (let heads = 0; heads <= 40; heads++) {
    const tails = 40 - heads;
    const q = 1 - p;
    const other = 0.5 * (2 * q) ** heads * (2 * p) ** tails; // the tails gambler's money
    const lead = ((2 * p) ** heads * (2 * q) ** tails) / (0.5 * (2 * p) ** heads * (2 * q) ** tails + other);
    ok(near(Math.exp(K.twoCoinLogLead(40, heads, p)) / lead, 1, 1e-10), `splitter as two gamblers, p=${p}, ${heads} heads`);
    // the lead is 2 / (1 + a positive number), which may round to 2
    ok(lead <= 2 && other > 0, `the lead over the splitter is below 2, p=${p}, ${heads} heads`);
  }
}

// --- the numbers that the post quotes ------------------------------------------------------
{
  const tiles = (p, n) => Object.values(K.learnerTiles(p, n)).join(" ");
  ok(tiles(0.6, 1000) === "21 2.0 2.75 0.69", `60%, toss 1,000: ${tiles(0.6, 1000)}`);
  ok(tiles(0.6, 100000) === "205 2.0 5.05 0.69", `60%, toss 100,000: ${tiles(0.6, 100000)}`);
  const at52 = [1000, 10000, 100000].map((n) => K.learnerTiles(0.52, n));
  ok(Number(at52[0].sumTwocoin) < 0.5, `52%: far from 0.69 after 1,000 tosses (${at52[0].sumTwocoin})`);
  ok(at52[1].sumTwocoin === "0.69" && at52[2].sumTwocoin === "0.69", "52%: 0.69 after 10,000 tosses, and no more after that");
  ok(at52[2].sumPlugin === "5.03", `52%, toss 100,000: ${at52[2].sumPlugin}`);
  ok(K.learnerTiles(0.9, 100000).sumPlugin === "5.54", "90%, toss 100,000: 5.54");
  // the learner's sum goes up by about the same amount with every factor of ten
  const sums = [10, 100, 1000, 10000, 100000].map((n) => K.averageLogLead("plugin", n, 0.6));
  for (let i = 1; i < sums.length; i++) ok(near(sums[i] - sums[i - 1], 1.1, 0.06), `a factor of ten adds ${sums[i] - sums[i - 1]}`);
}

// --- what the text says about the pictures --------------------------------------------------
for (const p of K.LEARNER_PS) {
  // on every coin a factor of ten adds about (log 10)/2 = 1.15 to the learner's sum
  const step = K.averageLogLead("plugin", 100000, p) - K.averageLogLead("plugin", 10000, p);
  ok(near(step, Math.LN10 / 2, 0.01), `p=${p}: a factor of ten adds ${step.toFixed(3)}`);
  // a thin line far below the thick one means that the share of heads is far from the coin's chance
  for (const n of [100, 1000, 10000]) {
    const typical = Math.log(K.medianLead("plugin", n, p));
    const spread = Math.sqrt(n * p * (1 - p));
    for (let h = 0; h <= n; h++) {
      if (K.plugInLogLead(n, h, p) < typical - Math.log(5))
        ok(Math.abs(h - n * p) > 1.5 * spread, `p=${p}, n=${n}: a dive at ${h} heads, which is not unusual`);
    }
  }
}

// --- every setting of the sliders ----------------------------------------------------------
let worstTop = -Infinity;
let dips = 0;
for (const p of K.LEARNER_PS) {
  const lab = K.learnerLab(p);
  const G = lab.grid.length;
  ok(lab.grid[0] === 1 && lab.grid[G - 1] === 100000, `p=${p}: from toss 1 to 100,000`);
  for (const who of WHO) {
    for (const path of lab.paths[who]) {
      ok(path.every(Number.isFinite), `p=${p}: ${who} game finite`);
      const top = Math.max(...path) / Math.LN10;
      worstTop = Math.max(worstTop, top);
      ok(top < LEAD_HI, `p=${p}: ${who} game stays under the top of the panel`);
      if (Math.min(...path) < Math.log(0.1)) dips++;
    }
    ok(lab.average[who].every((v) => Number.isFinite(v) && v >= 0 && v < SUM_HI), `p=${p}: ${who} sum inside the lower panel`);
    ok(lab.average[who].every((v, j, a) => j === 0 || v >= a[j - 1] - 1e-9), `p=${p}: ${who} sum never goes down`);
    const med = lab.median[who];
    ok(med.every((v) => Number.isFinite(v) && v > Math.log(0.1) && v / Math.LN10 < LEAD_HI), `p=${p}: ${who} typical lead inside the panel`);
    for (const n of K.READ_TOSSES) {
      const j = lab.grid.indexOf(n);
      ok(j >= 0, `p=${p}: toss ${n} is on the grid`);
      ok(K.fmtLead(Math.exp(med[j])) === K.learnerTiles(p, n)[who], `p=${p}, n=${n}: the thick line passes through the number below`);
    }
  }
  ok(lab.median.twocoin.every((v) => v < LN2 + 1e-12), `p=${p}: typical lead over the splitter at most 2`);
  ok(lab.median.plugin.every((v, j) => v <= lab.maxLead[j] + 1e-12), `p=${p}: typical lead over the learner under the dashed line`);
  for (const path of lab.paths.plugin) ok(path.every((v, j) => v <= lab.maxLead[j] + 1e-9), `p=${p}: games under the dashed line`);
  ok(near(lab.average.twocoin[G - 1], LN2, 5e-4), `p=${p}: the splitter's sum ends at log 2`);
  for (const n of K.READ_TOSSES) {
    const t = K.learnerTiles(p, n);
    ok(Object.values(t).every((s) => typeof s === "string" && !/NaN|Infinity/.test(s)), `p=${p}, n=${n}: numbers below the picture`);
  }
}
console.log(`games that dip below the upper panel for a while: ${dips} of ${2 * 6 * K.LEARNER_PS.length}`);
console.log(`highest game: 10^${worstTop.toFixed(2)}`);
console.log(`${checks - fails}/${checks} checks passed`);
process.exit(fails ? 1 : 0);
