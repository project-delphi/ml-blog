// Checks the numbers Part 1's prose quotes from its widget, "One coin, a hundred
// gamblers", and sweeps every slider setting the widget allows for NaN or Infinity.
//   node series/favorable-games/widgets/check_part1.mjs
// The widget is coinLab() in coinlab.js. The series page shows it without the growth curve, and
// Part 1.3 with it. It calls labSummary(p, f) with its defaults (100 gamblers, 500 tosses,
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

// --- Part 1.1, "A hundred gamblers at any stake you like" ---------------------------------
// "Stake 95% ... The first tile reads 5.9 x 10^37 times the starting money. But all hundred
// gamblers finish below where they started, and the gambler in the middle is left with
// 6.4 x 10^-174 of their money."
let s = show(0.6, 0.95);
ok(K.fmtMultiple(s.meanLog) === "×5.9 × 10³⁷", "p=.60 f=.95: mean about 5.9 x 10^37");
ok(K.fmtMultiple(s.medianLog) === "×6.4 × 10⁻¹⁷⁴", "p=.60 f=.95: median about 6.4 x 10^-174");
ok(s.belowStart === 100, "p=.60 f=.95: all below start");
// "Stake 10%. Nobody finishes below where they started. The gambler in the middle holds
// 1,846 times the starting money."
s = show(0.6, 0.1);
ok(K.fmtMultiple(s.medianLog) === "×1,846", "p=.60 f=.10: median 1,846");
ok(s.belowStart === 0, "p=.60 f=.10: nobody below start");
// "Stake 20%. ... No other stake on the slider does as much for them."
{
  const medians = [];
  for (let j = 0; j <= 95; j++) medians.push(K.labSummary(0.6, Number((j / 100).toFixed(2))).medianLog);
  ok(medians.indexOf(Math.max(...medians)) === 20, "p=.60: the median is largest at f=.20 on the slider");
}
// "Stake 40%. The bold line climbs to more than 2,000 times the starting money and gives it
// all back. The gambler in the middle ends with 0.29 times the starting money, and half of
// the hundred finish below where they started."
s = show(0.6, 0.4);
ok(K.fmtMultiple(s.medianLog) === "×0.29", "p=.60 f=.40: median 0.29");
ok(s.belowStart === 50, "p=.60 f=.40: half below start");
{
  const bold = s.paths[s.medianPath].filter((v, t) => t % 5 === 0);
  ok(Math.exp(Math.max(...bold)) > 2000, "p=.60 f=.40: the bold line climbs past 2,000");
}
// "read only the first tile. It goes up every time ... Then read only the second tile. It
// goes up, and then it comes down, all the way to nothing."
{
  const four = [0.1, 0.2, 0.4, 0.95].map((f) => K.labSummary(0.6, f));
  ok(four.every((t, i) => i === 0 || t.meanLog > four[i - 1].meanLog), "p=.60: the mean rises over 10, 20, 40, 95%");
  ok(
    four[1].medianLog > four[0].medianLog && four[2].medianLog < four[1].medianLog && four[3].medianLog < four[2].medianLog,
    "p=.60: the median rises to 20% and then falls",
  );
}

// --- Part 1.3, "See it happen: one coin, a hundred gamblers" ------------------------------
// "Stake 20%. ... The gambler in the middle threw 300 heads in 500 tosses, so they hold
// 1.2^300 x 0.8^200, about 23,600 times what they started with. Two of the hundred finish
// below where they started."
s = show(0.6, 0.2);
ok(near(Math.exp(s.medianLog), 23600, 50), "p=.60 f=.20: median about 23,600");
ok(near(heads(s.medianLog, 0.2), 300, 1e-9), "p=.60 f=.20: median gambler threw 300 heads");
ok(near(s.medianLog, 500 * s.growth, 1e-9), "p=.60 f=.20: median is exactly e^{500 mu*}");
ok(s.belowStart === 2, "p=.60 f=.20: 2 of 100 below start");
// "The dot sits on the top of the hill, and the last tile reads +0.0201."
const tile = (g) => (g >= 0 ? "+" : "−") + Math.abs(g).toFixed(4);
ok(tile(s.growth) === "+0.0201" && near(s.kelly, 0.2, 1e-12), "p=.60 f=.20: the dot is on the top, tile +0.0201");

// "Stake 39%, the brink to the nearest percent. The dot sits where the curve crosses 0, and
// the last tile reads −0.0001. The bold line climbs to thousands of times the starting money
// and gives it all back. It finishes at 0.93 times the starting money, close to where it
// began. Half of the hundred finish below where they started."
s = show(0.6, 0.39);
ok(Math.round(100 * K.criticalFraction(0.6)) === 39, "39% is the brink to the nearest percent");
ok(tile(s.growth) === "−0.0001", "p=.60 f=.39: tile −0.0001");
ok(near(heads(s.medianLog, 0.39), 300, 1e-9), "p=.60 f=.39: median is still the 300-heads gambler");
ok(near(s.medianLog, 500 * s.growth, 1e-9), "p=.60 f=.39: median is e^{500 mu(0.39)}");
ok(K.fmtMultiple(s.medianLog) === "×0.93", "p=.60 f=.39: median 0.93");
ok(s.belowStart === 50, "p=.60 f=.39: half below start");
// the widget draws every fifth toss, so test the points it draws
const drawn = s.paths[s.medianPath].filter((v, t) => t % 5 === 0);
ok(Math.exp(Math.max(...drawn)) > 2000, "p=.60 f=.39: the bold line climbs to thousands");

// "Stake 60%. The dot has fallen out of the panel, and an arrow shows where it went. All
// hundred gamblers finish below where they started. The gambler in the middle is left with
// 4 x 10^-19 of the starting money."
s = show(0.6, 0.6);
ok(s.growth < K.growthAxes(0.6).yMin, "p=.60 f=.60: the dot is below the panel");
ok(s.belowStart === 100, "p=.60 f=.60: all below start");
ok(K.fmtMultiple(s.medianLog) === "×4.4 × 10⁻¹⁹", "p=.60 f=.60: median about 4 x 10^-19");
ok(near(heads(s.medianLog, 0.6), 300, 1e-9), "p=.60 f=.60: median is still the 300-heads gambler");

// "Set p to 0.70. A better coin has a higher and wider hill." And the answers to the
// exercise: "the hill is labelled with the Kelly fraction f* = 0.40 and the brink f_c = 0.717."
s = show(0.7, 0.2);
ok(s.kelly.toFixed(2) === "0.40" && s.critical.toFixed(3) === "0.717", "p=.70: labels f* = 0.40 and f_c = 0.717");
ok(K.growthStar(0.7) > K.growthStar(0.6) && K.criticalFraction(0.7) > K.criticalFraction(0.6), "p=.70: a higher and wider hill");
ok(K.criticalFraction(0.7) < K.growthAxes(0.7).xMax, "p=.70: the brink is on the panel");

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
