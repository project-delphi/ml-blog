// Checks the numbers Part 1's prose quotes from its widget, "One coin, a hundred
// gamblers", and sweeps every slider setting the widget allows for NaN or Infinity.
//   node series/favorable-games/widgets/check_part1.mjs
// The widget calls labSummary(p, f) with its defaults (100 gamblers, 500 tosses,
// seed 1961), so this script sees exactly what a reader sees.
import * as K from "./favkit.js";

let fails = 0;
let checks = 0;
function ok(cond, what) {
  checks++;
  if (!cond) {
    fails++;
    console.log(`FAIL ${what}`);
  }
}
const log10 = (lnValue) => lnValue / Math.LN10;
const near = (a, b, tol) => Math.abs(a - b) <= tol;

function show(p, f) {
  const s = K.labSummary(p, f);
  const finals = s.paths.map((path) => path[500]);
  const billionDown = finals.filter((v) => v < -9 * Math.LN10).length;
  console.log(
    `p=${p.toFixed(2)} f=${f.toFixed(2)}  mu=${s.growth.toFixed(5)}  mean ${K.fmtMultiple(s.meanLog)}` +
      `  median ${K.fmtMultiple(s.medianLog)}  below start ${s.belowStart}  down 1e9+ ${billionDown}`,
  );
  return { ...s, billionDown };
}

// --- the claims in the prose, in the order the post makes them --------------------------

// Heads thrown by the gambler whose final log-fortune is v, after 500 tosses at fraction f.
const heads = (v, f) => (v - 500 * Math.log1p(-f)) / (Math.log1p(f) - Math.log1p(-f));

// "Stake 20%. ... The gambler in the middle threw 300 heads in 500 tosses, so they hold
// 1.2^300 x 0.8^200, about 23,600 times what they started with. Two of the hundred finish
// below where they started."
let s = show(0.6, 0.2);
ok(near(Math.exp(s.medianLog), 23600, 50), "p=.60 f=.20: median about 23,600");
ok(near(heads(s.medianLog, 0.2), 300, 1e-9), "p=.60 f=.20: median gambler threw 300 heads");
ok(near(s.medianLog, 500 * s.growth, 1e-9), "p=.60 f=.20: median is exactly e^{500 mu*}");
ok(s.belowStart === 2, "p=.60 f=.20: 2 of 100 below start");
// "At 20% one lucky gambler of the hundred does finish above the mean."
const finalsOf = (t) => t.paths.map((path) => path[500]);
ok(finalsOf(s).filter((v) => v > s.meanLog).length === 1, "p=.60 f=.20: one gambler beats the mean");

// "Stake 39%, just past the brink. The bold line climbs to thousands of times the starting
// money, gives it all back, and finishes at 0.93 times the starting money. Half of the
// hundred finish below where they started."
s = show(0.6, 0.39);
ok(0.39 > K.criticalFraction(0.6), "0.39 is past the critical fraction");
ok(K.fmtMultiple(s.meanLog) === "×2.0 × 10¹⁶", "p=.60 f=.39: mean about 2 x 10^16");
ok(near(heads(s.medianLog, 0.39), 300, 1e-9), "p=.60 f=.39: median is still the 300-heads gambler");
ok(near(s.medianLog, 500 * s.growth, 1e-9), "p=.60 f=.39: median is e^{500 mu(0.39)}");
ok(K.fmtMultiple(s.medianLog) === "×0.93", "p=.60 f=.39: median 0.93");
ok(s.belowStart === 50, "p=.60 f=.39: half below start");
// the widget draws every fifth toss, so test the points it draws
const drawn = s.paths[s.medianPath].filter((v, t) => t % 5 === 0);
ok(Math.exp(Math.max(...drawn)) > 2000, "p=.60 f=.39: the bold line climbs to thousands");
// "At 39% the luckiest of them all holds ten million times less than the mean."
ok(near(log10(s.meanLog - Math.max(...finalsOf(s))), 7, 0.1), "p=.60 f=.39: the luckiest is 10^7 short of the mean");

// "Stake 60%. All hundred gamblers finish below where they started. The gambler in the
// middle is left with 4 x 10^-19 of the starting money."
s = show(0.6, 0.6);
ok(s.belowStart === 100, "p=.60 f=.60: all below start");
ok(K.fmtMultiple(s.medianLog) === "×4.4 × 10⁻¹⁹", "p=.60 f=.60: median about 4 x 10^-19");
ok(K.fmtMultiple(s.meanLog) === "×4.1 × 10²⁴", "p=.60 f=.60: mean about 4 x 10^24");
ok(near(heads(s.medianLog, 0.6), 300, 1e-9), "p=.60 f=.60: median is still the 300-heads gambler");
// "At 60% even the luckiest has lost 99.8% of their money."
ok((100 * (1 - Math.exp(Math.max(...finalsOf(s))))).toFixed(1) === "99.8", "p=.60 f=.60: the luckiest lost 99.8%");

// "set p = 0.51 and f = 0.02, and after 500 tosses 44 of the 100 gamblers are behind,
// although they are all making the best bet there is."
s = show(0.51, 0.02);
ok(near(s.kelly, 0.02, 1e-12), "p=.51: Kelly fraction 0.02");
ok(s.belowStart === 44, "p=.51 f=.02: 44 of 100 behind");

// The lower panel rescales to fit, so the 51% coin's curve looks much as the 60% coin's
// does. It peaks at 0.0002 per toss, a hundredth of 0.0201, and crosses zero at 0.04.
ok(K.growthStar(0.51).toFixed(4) === "0.0002", "p=.51: peak 0.0002 per toss");
ok(K.growthStar(0.6).toFixed(4) === "0.0201", "p=.60: peak 0.0201 per toss");
ok(near(K.growthStar(0.51) / K.growthStar(0.6), 0.01, 0.0005), "p=.51 peak is a hundredth of p=.60's");
ok(K.criticalFraction(0.51).toFixed(2) === "0.04", "p=.51: crosses zero at 0.04");
// "looks much as before": both panels scale to their own curve, so the positive stretch
// fills about the same share of each
const fill = (p) => K.criticalFraction(p) / K.growthAxes(p).xMax;
ok(near(fill(0.51), fill(0.6), 0.05), "p=.51 and p=.60 curves fill about the same share of the panel");

// --- every setting the sliders allow ----------------------------------------------------
// p runs 0.50..0.75 and f 0..0.95, both in steps of 0.01, as the widget's inputs do.
let settings = 0;
for (let i = 0; i <= 25; i++) {
  for (let j = 0; j <= 95; j++) {
    const p = Number((0.5 + i / 100).toFixed(2));
    const f = Number((j / 100).toFixed(2));
    const t = K.labSummary(p, f);
    settings++;
    const scalars = [t.growth, t.kelly, t.critical, t.medianLog, t.meanLog, t.belowStart];
    ok(scalars.every(Number.isFinite), `finite summary at p=${p} f=${f}`);
    ok(t.paths.every((path) => path.every(Number.isFinite)), `finite paths at p=${p} f=${f}`);
    // ranking by heads gives the median fortune that ranking by fortune would
    const byValue = t.paths.map((path) => path[500]).sort((a, b) => a - b);
    ok(Math.abs(byValue[49] - t.medianLog) < 1e-9, `median by heads is the median fortune at p=${p} f=${f}`);
    for (const v of [t.medianLog, t.meanLog]) {
      const text = K.fmtMultiple(v);
      // "×23,571", "×0.93", or two significant figures and a power of ten: "×4.4 × 10⁻¹⁹"
      const plain = /^×[0-9][0-9,]*(\.[0-9]+)?$/;
      const sci = /^×[1-9]\.[0-9] × 10⁻?[¹²³⁴⁵⁶⁷⁸⁹][⁰¹²³⁴⁵⁶⁷⁸⁹]*$/;
      ok(plain.test(text) || sci.test(text), `fmtMultiple(${v}) = "${text}" at p=${p} f=${f}`);
    }
    // the lower panel marks Kelly and the critical fraction only when p > 1/2
    if (t.kelly > 0) {
      ok(t.kelly < t.critical && t.critical < 0.95, `0 < Kelly < critical < 0.95 at p=${p}`);
      ok(near(K.coinGrowth(t.critical, p), 0, 1e-12), `growth zero at the critical fraction, p=${p}`);
    }
    // an f past the panel's right edge is drawn as an arrow in the bottom corner, which is
    // honest only if the curve there is below the panel as well
    const ax = K.growthAxes(p);
    if (f > ax.xMax + 1e-9) ok(t.growth < ax.yMin, `f=${f} past the right edge is also below the panel at p=${p}`);
  }
}

// --- the lower panel's axes, for every p the slider allows --------------------------------
for (let i = 0; i <= 25; i++) {
  const p = Number((0.5 + i / 100).toFixed(2));
  const ax = K.growthAxes(p);
  const crit = K.criticalFraction(p);
  ok(ax.xMax > 0 && ax.xMax <= 0.95 + 1e-12, `x axis within the f slider at p=${p}`);
  ok(ax.xTicks[0] === 0 && ax.xTicks.at(-1) <= ax.xMax + 1e-9, `x ticks start at 0 and stay on the axis at p=${p}`);
  ok(ax.xTicks.length >= 4 && ax.xTicks.length <= 9, `4 to 9 x ticks at p=${p}`);
  ok(new Set(ax.xTicks.map((v) => v.toFixed(ax.xDigits))).size === ax.xTicks.length, `x tick labels distinct at p=${p}`);
  ok(ax.yMin < 0 && ax.yMax > 0, `y axis spans 0 at p=${p}`);
  if (p > 0.5) {
    // the stretch where growth is positive, 0 to the critical fraction, is on the panel
    // and fills more than half of it
    ok(crit < ax.xMax, `critical fraction on the panel at p=${p}`);
    ok(crit / ax.xMax > 0.55, `positive stretch fills over half the panel at p=${p}`);
    ok(K.growthStar(p) < ax.yMax, `peak on the panel at p=${p}`);
  }
}

// "When you move the stake slider the coins land as they did before": the bold line follows
// one gambler at every f > 0, whatever p is. Gamblers with equal heads tie, so this needs the ranking
// by heads; ranking by summed logs let rounding swap tied gamblers as f moved.
for (let i = 0; i <= 25; i++) {
  const p = Number((0.5 + i / 100).toFixed(2));
  const first = K.labSummary(p, 0.01).medianPath;
  let same = true;
  for (let j = 2; j <= 95; j++) same = same && K.labSummary(p, Number((j / 100).toFixed(2))).medianPath === first;
  ok(same, `one median gambler at every f > 0, p=${p}`);
}

console.log(`${checks - fails}/${checks} checks passed over ${settings} slider settings`);
process.exit(fails ? 1 : 0);
