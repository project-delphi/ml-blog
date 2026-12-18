// Checks Part 5's widget, "Two learners against Kelly": the closed-form leads against betting
// toss by toss, the numbers the prose quotes from the tiles, and every setting of the two
// sliders for values that would be drawn outside their panels or that are not finite.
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

// The panels' ranges, as the widget draws them (log10 units).
const LEAD_LO = -2;
const LEAD_HI = 3;
const SHORT_LO = -6;
const SHORT_HI = 0;

// --- the controls ---------------------------------------------------------------------------
ok(K.LEARNER_PS.length === 40 && K.LEARNER_PS[0] === 0.51 && K.LEARNER_PS[39] === 0.9, "p slider runs 0.51 to 0.90");
ok(K.LEARNER_PS.includes(0.6), "p = 0.6 is on the slider");
for (const n of [2000, 100000, 10000]) ok(K.READ_TOSSES.includes(n), `toss ${n} is on the slider`);

// --- the closed forms against betting toss by toss -----------------------------------------
for (const p of [0.51, 0.6, 0.9]) {
  const rand = K.mulberry32(77);
  let h = 0;
  let logKelly = 0;
  const logS = { plugin: 0, twocoin: 0 };
  for (let k = 0; k < 5000; k++) {
    const head = rand() < p;
    const beliefs = { plugin: K.plugInBelief(k, h), twocoin: K.twoCoinBelief(k, h, p) };
    for (const lr of ["plugin", "twocoin"]) logS[lr] += Math.log(2 * (head ? beliefs[lr] : 1 - beliefs[lr]));
    logKelly += Math.log(2 * (head ? p : 1 - p));
    h += head;
    const n = k + 1;
    if (n % 97 === 0 || n === 5000) {
      ok(near(logKelly - logS.plugin, K.plugInLogLead(n, h, p), 1e-8), `plug-in closed form p=${p} n=${n}`);
      ok(near(logKelly - logS.twocoin, K.twoCoinLogLead(n, h, p), 1e-8), `two-coin closed form p=${p} n=${n}`);
    }
  }
}
// heads then tails, the post's smallest example
ok(near(Math.exp(K.plugInLogLead(2, 1, 0.6)), 1.44, 1e-12), "HT: lead over the plug-in learner is 1.44");
ok(near(Math.exp(K.twoCoinLogLead(2, 1, 0.6)), 1, 1e-12), "HT: lead over the two-coin learner is 1");

// --- the numbers the prose quotes ----------------------------------------------------------
{
  const at2k = K.learnerTiles(0.6, 2000);
  ok(at2k.plugin === "29", `p=0.6, toss 2,000: plug-in median lead 29 (${at2k.plugin})`);
  ok(at2k.twocoin === "2.0", `p=0.6, toss 2,000: two-coin median lead 2.0 (${at2k.twocoin})`);
  ok(at2k.sumPlugin === "3.10", `p=0.6, toss 2,000: plug-in summed shortfall 3.10 (${at2k.sumPlugin})`);
  ok(at2k.sumTwocoin === "0.69", `p=0.6, toss 2,000: two-coin summed shortfall 0.69 (${at2k.sumTwocoin})`);
  const at100k = K.learnerTiles(0.6, 100000);
  ok(at100k.plugin === "205", `p=0.6, toss 100,000: plug-in median lead 205 (${at100k.plugin})`);
  ok(at100k.sumPlugin === "5.05", `p=0.6, toss 100,000: plug-in summed shortfall 5.05 (${at100k.sumPlugin})`);
  ok(at100k.twocoin === "2.0", `p=0.6, toss 100,000: two-coin median lead 2.0 (${at100k.twocoin})`);
  ok(near(Math.round(K.maxPlugInLead(2000, 0.6)), 36, 0), "largest lead over the plug-in learner at 2,000 is 36");
  // the coin at 0.51: the two-coin learner needs thousands of tosses, yet still totals log 2
  const slow = K.learnerTiles(0.51, 2000);
  ok(slow.twocoin === "1.7" && slow.sumTwocoin === "0.29", `p=0.51, toss 2,000: two-coin 1.7 and 0.29 (${slow.twocoin}, ${slow.sumTwocoin})`);
  ok(K.learnerTiles(0.51, 10000).twocoin === "2.0", "p=0.51, toss 10,000: two-coin median lead 2.0");
  ok(K.learnerTiles(0.51, 100000).sumTwocoin === "0.69", "p=0.51, toss 100,000: two-coin summed shortfall 0.69");
  // the plug-in learner's lead grows with the coin's lopsidedness, like 1 / sqrt(pq)
  const pl = (p) => K.medianLead("plugin", 2000, p);
  ok(Math.round(pl(0.51)) === 29 && Math.round(pl(0.9)) === 47, `p=0.51 and 0.9, toss 2,000: plug-in medians 29 and 47 (${pl(0.51)}, ${pl(0.9)})`);
  // the average shortfall per toss on the 60% coin
  ok(near(K.averageShortfall("plugin", 100, 0.6), 0.0049, 5e-5), "plug-in shortfall at toss 100 is 0.0049");
  ok(near(K.averageShortfall("plugin", 1000, 0.6), 0.0005, 5e-6), "plug-in shortfall at toss 1,000 is 0.0005");
  ok(near(K.averageShortfall("twocoin", 100, 0.6), 0.0013, 5e-5), "two-coin shortfall at toss 100 is 0.0013");
  const t1000 = K.averageShortfall("twocoin", 1000, 0.6);
  ok(t1000 > 4.5e-12 && t1000 < 5.5e-12, `two-coin shortfall at toss 1,000 is 5e-12 (${t1000})`);
  for (const lr of ["plugin", "twocoin"]) ok(near(K.averageShortfall(lr, 1, 0.6), K.growthStar(0.6), 1e-15), `${lr}: first shortfall is mu*`);
}

// --- every setting of the sliders ----------------------------------------------------------
let worstTop = -Infinity;
let runsBelow = 0;
for (const p of K.LEARNER_PS) {
  const lab = K.learnerLab(p);
  const G = lab.grid.length;
  ok(lab.grid[0] === 1 && lab.grid[G - 1] === 100000, `p=${p}: grid runs from toss 1 to 100,000`);
  for (const lr of ["plugin", "twocoin"]) {
    for (const path of lab.paths[lr]) {
      ok(path.every(Number.isFinite), `p=${p}: ${lr} run finite`);
      const top = Math.max(...path) / Math.LN10;
      worstTop = Math.max(worstTop, top);
      ok(top < LEAD_HI, `p=${p}: ${lr} run stays under the top of the panel`);
      if (Math.min(...path) / Math.LN10 < LEAD_LO) runsBelow++;
    }
    const avg = lab.average[lr].map((v) => v / Math.LN10);
    ok(avg.every((v) => Number.isFinite(v) && v > LEAD_LO && v < LEAD_HI), `p=${p}: ${lr} average log lead inside the panel`);
    // the thick curve is the median lead: inside the panel, and through the tile at every read toss
    const med = lab.median[lr].map((v) => v / Math.LN10);
    ok(med.every((v) => Number.isFinite(v) && v > LEAD_LO && v < LEAD_HI), `p=${p}: ${lr} median lead inside the panel`);
    for (const n of K.READ_TOSSES) {
      const j = lab.grid.indexOf(n);
      ok(j >= 0, `p=${p}: read toss ${n} is on the grid`);
      ok(K.fmtLead(Math.exp(lab.median[lr][j])) === K.learnerTiles(p, n)[lr], `p=${p}, n=${n}: ${lr} thick curve passes through its tile`);
    }
  }
  ok(lab.median.twocoin.every((v) => v <= LN2 + 1e-12), `p=${p}: two-coin median lead at most 2`);
  ok(lab.median.plugin.every((v, j) => v <= lab.maxLead[j] + 1e-12), `p=${p}: plug-in median under the dashed largest lead`);
  ok(lab.maxLead.every((v) => v / Math.LN10 < LEAD_HI && v >= 0), `p=${p}: largest plug-in lead inside the panel`);
  ok(lab.average.twocoin.every((v) => v <= LN2 + 1e-12), `p=${p}: two-coin average log lead at most log 2`);
  ok(near(lab.average.twocoin[G - 1], LN2, 5e-4), `p=${p}: two-coin average log lead reaches log 2 by toss 100,000`);
  // the plug-in shortfall is drawn in full: inside the lower panel at every toss
  const sp = lab.shortfall.plugin.map(Math.log10);
  ok(sp.every((v) => Number.isFinite(v) && v > SHORT_LO && v < SHORT_HI), `p=${p}: plug-in shortfall inside the lower panel`);
  ok(near(lab.shortfall.plugin[G - 1] * 2 * 100000, 1, 0.01), `p=${p}: plug-in shortfall at toss 100,000 is 1/(2k)`);
  // the two-coin shortfall falls, so cutting it at 1e-12 hides nothing the panel would show
  const st = lab.shortfall.twocoin;
  const cut = st.findIndex((v) => v < 1e-12);
  const shown = cut < 0 ? st : st.slice(0, cut + 1);
  ok(shown.every((v, i) => i === 0 || v <= shown[i - 1] * (1 + 1e-9)), `p=${p}: two-coin shortfall falls toss by toss`);
  ok(st.every((v) => Number.isFinite(v) && v >= 0 && v < 1), `p=${p}: two-coin shortfall finite and under 1`);
  if (cut >= 0 && cut + 1 < G) {
    const after = K.averageShortfall("twocoin", lab.grid[cut + 1], p);
    ok(after < 1e-12, `p=${p}: two-coin shortfall after the cut is below 1e-12 (${after})`);
  }
  for (const n of K.READ_TOSSES) {
    const t = K.learnerTiles(p, n);
    ok(Object.values(t).every((s) => typeof s === "string" && !/NaN|Infinity/.test(s)), `p=${p}, n=${n}: tiles are numbers`);
    ok(Number(t.twocoin) <= 2, `p=${p}, n=${n}: two-coin median lead at most 2 (${t.twocoin})`);
    ok(Number(t.sumTwocoin) <= 0.69 + 1e-9, `p=${p}, n=${n}: two-coin summed shortfall at most log 2`);
    ok(K.medianLead("plugin", n, p) <= K.maxPlugInLead(n, p) * (1 + 1e-12), `p=${p}, n=${n}: plug-in median under the largest lead`);
  }
}
console.log(`runs dipping below the upper panel (learner more than 100 times ahead): ${runsBelow} of ${2 * 6 * K.LEARNER_PS.length}`);
console.log(`highest run: 10^${worstTop.toFixed(2)}`);
console.log(`${checks - fails}/${checks} checks passed`);
process.exit(fails ? 1 : 0);
