// check_nlab.mjs: the "As n grows" labs. Run with node from the repo root:
//   node series/favorable-games/widgets/check_nlab.mjs
// 1. nkit.js against brute force: every chance is a sum over the head counts, done by hand.
// 2. Every number that a page's steps quote is what the lab's tile shows at those settings,
//    and the page says it. The prose checkers (checks/partN_prose.py) recompute the same
//    numbers in Python, so the lab, the steps and the formulas are checked three ways.

import { readFileSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import {
  SPECS,
  headsAtLeast,
  chanceAhead,
  chanceAtMean,
  chanceBehind,
  chanceDown,
  chanceFall,
  chanceKellyAhead,
  chanceShareNear,
  aheadShare,
  meanShare,
  niceNs,
  curveNs,
  twoCoinAhead,
  meanCoin,
  levelShare,
  ratioAtLeast,
  middleRatio,
  holderRatio,
  doublingMean,
  peakChance,
  quitterCurve,
  everCurve,
  climbCurve,
  settleBound,
  medianHeads,
  missesBy,
  sitter,
  steady,
  powerCurve,
  helperAt,
  splitterAt,
  learnerAt,
  listLog,
  listAt,
  onList,
  GOLDEN,
  HAYES6,
  kellyBettor,
  steadyBettor,
  raceCurve,
  atGoal,
  goalShare,
  firstBetRace,
  kellyAbove,
  WORLD_GDP,
  growthStar,
  allowance,
  bestChance7,
  kellyNeeds,
  kellyChance7,
  kellyStops7,
  stopsLogMiss,
  bestBet,
  tallestTriangle,
  supGap,
  hardStart,
  RACE8,
  split8,
  raceGrowth8,
  raceMean8,
  raceAhead8,
  logLoss8,
  lossSd8,
  heads8,
  lossBand8,
  belowMarket8,
  stretch8,
  bagShrinks8,
  STEP8,
  OTHER8,
  sureGrowth8,
  brink8,
  caught8,
  dotBand8,
  TEN8,
  tenGrowth8,
  tenMean8,
  tenAhead8,
  tenTop8,
  stretch9, bagBehind9, DAY9, COIN9, coinGrowth9, coinMean9, coinAhead9, coinShare9, BOX9, best9, top9, holder9, pastSd9, pastWrong9, pastGrowth9, EDGES9, BELIEF9, HILL9, look9, LOOK_ALL9, edgeOff9, follow9, FOLLOWER9, hillGrowth9, aheadHolder9, aheadSaver9, sureYears9,
  JAN10, BAG10, optionMiddle10, holdsAnything10, PRIZES10, noWinYet10, sellerYear10, sellerAhead10, world10, stocksAhead10, WILDER10, wildRow10, stocksOverOptions10, GAMES10, believerAhead10, sureYears10, deepYear10, logMean, logMiddle, growthAt, kellyAtOdds, growthAtOdds, criticalAtOdds,
  countView, countTiles, meanCoinOf, middleAt, middleTop,
  LAYS11, noLossYet11, side11, band11, BACK11, LAY11, MENU113, coverSplit, match113, bothAhead113,
} from "./nkit.js";
import { mulberry32 } from "./favkit.js";
import { raceBill } from "./favkit.js";

let passed = 0;
let failed = 0;
function holds(what, ok) {
  if (ok) passed++;
  else {
    failed++;
    console.log("FAIL " + what);
  }
}

// --- 1. the maths, against brute force --------------------------------------------------

function pmf(n, h, p) {
  if (p >= 1) return h === n ? 1 : 0; // the coin s of betting everything lands heads every time
  let logc = 0;
  for (let i = 1; i <= h; i++) logc += Math.log(n - h + i) - Math.log(i);
  return Math.exp(logc + h * Math.log(p) + (n - h) * Math.log(1 - p));
}
const sumWhere = (n, p, keep) => {
  let s = 0;
  for (let h = 0; h <= n; h++) if (keep(h)) s += pmf(n, h, p);
  return s;
};
const close = (a, b) => Math.abs(a - b) <= 1e-10 + 1e-9 * Math.abs(b);
const money = (f, h, n) => h * Math.log1p(f) + (n - h) * Math.log1p(-f);

for (const p of [0.5, 0.55, 0.6, 0.7]) {
  for (const n of [1, 2, 3, 7, 10, 25, 60, 100, 200]) {
    for (let k = -1; k <= n + 1; k += Math.max(1, Math.floor(n / 9))) holds(`headsAtLeast(${n}, ${k}, ${p})`, close(headsAtLeast(n, k, p).p, sumWhere(n, p, (h) => h >= k)));
    for (const f of [0.02, 0.1, 0.2, 0.3, 0.39, 0.4, 0.6, 0.95]) {
      const meanLog = n * Math.log1p((2 * p - 1) * f);
      holds(`chanceAhead(${n}, ${f}, ${p})`, close(chanceAhead(n, f, p).p, sumWhere(n, p, (h) => money(f, h, n) > 1e-12)));
      holds(`chanceBehind(${n}, ${f}, ${p})`, close(chanceBehind(n, f, p).p, sumWhere(n, p, (h) => money(f, h, n) < -1e-12)));
      holds(`chanceAtMean(${n}, ${f}, ${p})`, close(chanceAtMean(n, f, p).p, sumWhere(n, p, (h) => money(f, h, n) >= meanLog - 1e-12)));
      const fs = 2 * p - 1;
      if (Math.abs(f - fs) > 1e-9)
        holds(`chanceKellyAhead(${n}, ${f}, ${p})`, close(chanceKellyAhead(n, f, p).p, sumWhere(n, p, (h) => money(fs, h, n) - money(f, h, n) > 1e-12)));
    }
    holds(`chanceShareNear(${n}, ${p})`, close(chanceShareNear(n, p).p, sumWhere(n, p, (h) => Math.abs(h / n - p) <= 0.01 + 1e-12)));
  }
  holds(`all in: ahead is n heads (${p})`, close(chanceAhead(12, 1, p).p, Math.pow(p, 12)));
}
// at other odds: a win multiplies by 1 + (o - 1)f
const moneyAt = (f, h, n, o) => h * Math.log1p((o - 1) * f) + (n - h) * Math.log1p(-f);
for (const [p, o] of [[0.4, 3], [0.2, 6], [0.25, 5], [0.9, 1.3], [0.5, 3]])
  for (const n of [1, 5, 20, 77, 150])
    for (const f of [0.03, 0.1, 0.2, 0.5, 0.8]) {
      const meanLog = n * Math.log1p((p * o - 1) * f);
      holds(`chanceAhead(${n}, ${f}, ${p}, o=${o})`, close(chanceAhead(n, f, p, o).p, sumWhere(n, p, (h) => moneyAt(f, h, n, o) > 1e-12)));
      holds(`chanceAtMean(${n}, ${f}, ${p}, o=${o})`, close(chanceAtMean(n, f, p, o).p, sumWhere(n, p, (h) => moneyAt(f, h, n, o) >= meanLog - 1e-12)));
    }
// two coins in turn: a double sum over the heads of each coin
for (const [p1, f1, p2, f2] of [[0.6, 0.05, 0.45, 0.05], [0.6, 0.2, 0.45, 0.2], [0.6, 0.2, 0.6, 0.45], [0.6, 0.2, 0.45, 0], [0.55, 0.3, 0.7, 0.1]])
  for (const n of [1, 2, 9, 40, 101, 200]) {
    const m1 = Math.ceil(n / 2);
    const m2 = Math.floor(n / 2);
    let want = 0;
    for (let a = 0; a <= m1; a++)
      for (let b = 0; b <= m2; b++) if (money(f1, a, m1) + (f2 > 0 ? money(f2, b, m2) : 0) > 1e-12) want += pmf(m1, a, p1) * pmf(m2, b, p2);
    const got = twoCoinAhead(n, p1, f1, p2, f2);
    holds(`twoCoinAhead(${n}, ${p1}, ${f1}, ${p2}, ${f2})`, close(got.p, want) && Math.abs(got.p + got.q - 1) < 1e-12);
  }
// the two shares: the mean always needs more heads than p (the log of the mean beats the mean of the log)
for (const p of [0.51, 0.6, 0.7, 0.9])
  for (const f of [0.01, 0.1, 0.5, 0.9]) holds(`meanShare(${f}, ${p}) > p`, meanShare(f, p) > p && aheadShare(f) < meanShare(f, p));
// tails far out keep their digits
holds("0.6^10000 as a log", close(headsAtLeast(10000, 10000, 0.6).logp, 10000 * Math.log(0.6)));
holds("p + q = 1 far out", Math.abs(headsAtLeast(10000, 5600, 0.6).p + headsAtLeast(10000, 5600, 0.6).q - 1) < 1e-12);
// the slider stops at the round numbers that the steps name
for (const n of [1, 2, 10, 38, 97, 100, 500, 1000, 10000]) holds(`the n slider stops at ${n}`, n === 38 || n === 97 ? true : niceNs(10000).includes(n));
holds("curve tosses rise", curveNs(10000).every((v, i, a) => i === 0 || v > a[i - 1]));


// Part 3: the ratio to Kelly, r(h) = your money over Kelly's after h heads in n tosses.
const kellyMoney = (p, h, n) => h * Math.log(2 * p) + (n - h) * Math.log(2 * (1 - p));
const ratioLog = (f, p, h, n) => (f >= 1 ? (h === n ? n * Math.log(1 / p) : -Infinity) : money(f, h, n) - kellyMoney(p, h, n));
for (const p of [0.5, 0.55, 0.6, 0.7]) {
  for (const n of [1, 2, 5, 10, 29, 60, 100, 200]) {
    for (const f of [0, 0.05, 0.1, 0.2, 0.3, 0.5, 0.8, 1]) {
      const s = meanCoin(f);
      // the mean of the ratio is 1, and its terms are the chances of the coin s
      let mean = 0;
      for (let h = 0; h <= n; h++) mean += pmf(n, h, p) * Math.exp(ratioLog(f, p, h, n));
      holds(`mean of the ratio (${n}, ${f}, ${p}) is 1`, close(mean, 1));
      for (const r of [1, 1.5, 2, 10, 12.86]) {
        const keep = (h) => ratioLog(f, p, h, n) >= Math.log(r) - 1e-12;
        holds(`ratioAtLeast(${n}, ${f}, ${p}, ${r})`, close(ratioAtLeast(n, f, p, r).p, sumWhere(n, p, keep)));
        holds(`ratioAtLeast(${n}, ${f}, ${p}, ${r}, s)`, close(ratioAtLeast(n, f, p, r, s).p, sumWhere(n, s, keep)));
        // Markov: the chance is at most 1/r
        holds(`Markov (${n}, ${f}, ${p}, ${r})`, ratioAtLeast(n, f, p, r).p <= 1 / r + 1e-12);
      }
      if (f < 1) {
        holds(`middleRatio(${n}, ${f}, ${p})`, close(middleRatio(n, f, p), n * p * Math.log1p(f) + n * (1 - p) * Math.log1p(-f) - n * (p * Math.log(2 * p) + (1 - p) * Math.log(2 * (1 - p)))) || (Math.abs(f - (2 * p - 1)) < 1e-9 && middleRatio(n, f, p) === 0));
        holds(`holderRatio(${n}, ${f}, ${p})`, close(holderRatio(n, f, p), n * s * Math.log1p(f) + n * (1 - s) * Math.log1p(-f) - n * (s * Math.log(2 * p) + (1 - s) * Math.log(2 * (1 - p)))));
      }
    }
  }
}
// all in: the middle holds 1/p^n while p^n > 1/2, then nothing
holds("all in, middle at n = 1", close(middleRatio(1, 1, 0.6), Math.log(1 / 0.6)) && middleRatio(2, 1, 0.6) === -Infinity);
// the level share: r = 1 there
for (const [f, p] of [[0.5, 0.6], [0.1, 0.6], [0.3, 0.55]]) {
  const c = levelShare(f, p);
  holds(`levelShare(${f}, ${p})`, Math.abs(c * Math.log1p(f) + (1 - c) * Math.log1p(-f) - (c * Math.log(2 * p) + (1 - c) * Math.log(2 * (1 - p)))) < 1e-12);
}
// doubling: the mean by brute force over T, the toss of the first head
for (const p of [0.3, 0.45, 0.5, 0.6, 0.7])
  for (const n of [1, 2, 5, 10, 30]) {
    let mean = 0;
    for (let t = 1; t <= n; t++) mean += Math.pow(1 - p, t - 1) * p;
    mean -= Math.pow(1 - p, n) * (Math.pow(2, n) - 1);
    holds(`doublingMean(${n}, ${p})`, Math.abs(doublingMean(n, p) - mean) < 1e-9 * Math.max(1, Math.abs(mean)));
  }
// the peak: the largest chance over n, by a plain loop
for (const [f, p, r, upto] of [[0.5, 0.6, 10, 200], [1, 0.6, 10, 50], [0.4, 0.6, 2, 300]]) {
  let best = 0;
  for (let n = 1; n <= upto; n++) best = Math.max(best, sumWhere(n, p, (h) => ratioLog(f, p, h, n) >= Math.log(r) - 1e-12));
  holds(`peakChance(${f}, ${p}, ${r})`, close(peakChance(f, p, r, upto).p, best));
}

// Part 4, against every path of up to 12 tosses
function paths(n, p, visit) {
  for (let bits = 0; bits < 1 << n; bits++) {
    let chance = 1;
    const heads = [];
    for (let k = 0; k < n; k++) {
      const h = (bits >> k) & 1;
      heads.push(h);
      chance *= h ? p : 1 - p;
    }
    visit(heads, chance);
  }
}
for (const p of [0.4, 0.45, 0.5, 0.55, 0.6]) {
  const curve = quitterCurve(p);
  for (const n of [1, 2, 3, 6, 9, 12]) {
    let won = 0;
    let mean = 0;
    let restMass = 0;
    let restSum = 0;
    paths(n, p, (heads, chance) => {
      let w = 0;
      for (const h of heads) {
        if (w === 1) break;
        w += h ? 1 : -1;
      }
      if (w === 1) won += chance;
      else {
        restMass += chance;
        restSum += chance * w;
      }
      mean += chance * w;
    });
    holds(`quitterCurve(${p}) at ${n}: won`, close(curve.won[n], won));
    holds(`quitterCurve(${p}) at ${n}: mean`, Math.abs(curve.mean[n] - mean) < 1e-12);
    holds(`quitterCurve(${p}) at ${n}: rest`, close(curve.rest[n], -restSum / restMass));
    holds(`quitterCurve(${p}) at ${n}: left`, close(Math.exp(curve.left[n]), restMass));
  }
  // hardly anyone is left on a good coin after 10,000 tosses, and the few still have an average loss
  holds(`quitterCurve(${p}): the loss of the others rises to the end`, curve.rest[10000] > curve.rest[1000] && curve.rest[1000] > curve.rest[100]);
  holds(`quitterCurve(${p}): won and left make 1`, Math.abs(curve.won[10000] + Math.exp(curve.left[10000]) - 1) < 1e-12);
}
// Part 1.5, against every path: having been down to the share x of the start, and having fallen
// to the share x of the most held until then
for (const [p, f, x] of [[0.6, 0.2, 0.5], [0.6, 0.1, 0.8], [0.6, 0.5, 0.5], [0.51, 0.02, 0.9], [0.75, 0.6, 0.25], [0.5, 0.4, 0.5], [0.6, 0, 0.5]])
  for (const n of [1, 2, 4, 7, 10, 12]) {
    let gone = 0;
    let left = 0;
    let fell = 0;
    let held = 0;
    paths(n, p, (heads, chance) => {
      let money = 1;
      let low = 1;
      let most = 1;
      let deepest = 1;
      for (const h of heads) {
        money *= h ? 1 + f : 1 - f;
        low = Math.min(low, money);
        most = Math.max(most, money);
        deepest = Math.min(deepest, money / most);
      }
      if (low <= x * (1 + 1e-12)) gone += chance;
      else left += chance;
      if (deepest <= x * (1 + 1e-12)) fell += chance;
      else held += chance;
    });
    const got = chanceDown(n, f, p, x);
    holds(`chanceDown(${n}, ${f}, ${p}, ${x})`, close(got.p, gone) && close(got.q, left));
    const fall = chanceFall(n, f, p, x);
    holds(`chanceFall(${n}, ${f}, ${p}, ${x})`, close(fall.p, fell) && close(fall.q, held));
    // a fall to a share of the start is a fall to that share, or lower, of the most held
    holds(`chanceFall(${n}, ${f}, ${p}, ${x}) is at least chanceDown`, fall.p >= got.p - 1e-12);
  }
for (const [p, f, r] of [[0.6, 0.5, 2], [0.6, 0.5, 1.5], [0.6, 0.3, 2], [0.6, 1, 2], [0.55, 0.1, 1.5], [0.7, 0.8, 3]]) {
  const curve = everCurve(f, p, r);
  for (const n of [1, 2, 4, 7, 10, 12]) {
    let ever = 0;
    paths(n, p, (heads, chance) => {
      let h = 0;
      let hit = false;
      heads.forEach((x, k) => {
        h += x;
        if (ratioLog(f, p, h, k + 1) >= Math.log(r) - 1e-12) hit = true;
      });
      if (hit) ever += chance;
    });
    holds(`everCurve(${f}, ${p}, ${r}) at ${n}`, close(curve[n], ever));
  }
}
for (const [p, f, a] of [[0.6, 0.5, 0.5], [0.6, 0.3, 0.8], [0.6, 0.9, 0.5], [0.55, 0.4, 0.7]]) {
  const curve = climbCurve(f, p, a);
  for (const n of [4, 8, 12]) {
    const orMore = [0, 0, 0, 0];
    paths(n, p, (heads, chance) => {
      let h = 0;
      let copying = false;
      let climbs = 0;
      heads.forEach((x, k) => {
        h += x;
        const at = ratioLog(f, p, h, k + 1);
        if (copying && at >= -1e-12) {
          climbs++;
          copying = false;
        } else if (!copying && at <= Math.log(a) + 1e-12) copying = true;
      });
      for (let m = 1; m <= 3; m++) if (climbs >= m) orMore[m] += chance;
    });
    holds(`climbCurve(${f}, ${p}, ${a}) at ${n}`, close(curve.one[n], orMore[1]) && close(curve.two[n], orMore[2]) && close(curve.three[n], orMore[3]));
  }
}
for (const [p, f, eps] of [[0.6, 0.5, 0.001], [0.6, 0.1, 0.1], [0.6, 1, 0.01], [0.7, 0.3, 0.5]])
  for (const n of [1, 10, 50, 200]) {
    let want = 0;
    for (let h = 0; h <= n; h++) want += pmf(n, h, p) * Math.min(1, Math.exp(ratioLog(f, p, h, n)) / eps);
    holds(`settleBound(${n}, ${f}, ${p}, ${eps})`, close(settleBound(n, f, p, eps), Math.min(1, want)));
  }


// Part 5: every gambler played toss by toss, on every path of up to 14 tosses. A strategy gives
// the stake on heads for the next toss from the tosses so far (a stake below 0 is on tails), and
// the gap is Kelly's money divided by the gambler's.
const playLog = (stake, heads) => {
  let lg = 0;
  heads.forEach((x, k) => {
    const s = stake(heads.slice(0, k));
    lg += x ? Math.log1p(s) : Math.log1p(-s);
  });
  return lg;
};
const kellyStake = (p) => () => 2 * p - 1;
const splitOf = (chances) => (past) => {
  // each candidate's Kelly gambler started with the same share; the split stakes their average,
  // weighted by what each holds now
  const logs = chances.map((c) => playLog(kellyStake(c), past));
  const top = Math.max(...logs);
  let held = 0;
  let bet = 0;
  chances.forEach((c, j) => {
    const w = Math.exp(logs[j] - top);
    held += w;
    bet += w * (2 * c - 1);
  });
  return bet / held;
};
const laplace = (past) => (2 * (past.reduce((s, x) => s + x, 0) + 1)) / (past.length + 2) - 1;
// the typical value (line the paths up, take the one in the middle), the log of the mean, the mean,
// and the chance of a value below a level, of a log gap given for every path
function pathStats(n, p, logGap) {
  const rows = [];
  paths(n, p, (heads, chance) => rows.push([logGap(heads), chance, heads]));
  const logMean = Math.log(rows.reduce((s, [g, w]) => s + w * Math.exp(g), 0));
  const meanLog = rows.reduce((s, [g, w]) => s + w * g, 0);
  const below = (lv) => rows.reduce((s, [g, w]) => (g < lv - 1e-9 ? s + w : s), 0);
  const notAbove = (lv) => rows.reduce((s, [g, w]) => (g <= lv + 1e-9 ? s + w : s), 0);
  const sorted = [...rows].sort((x, y) => y[0] - x[0]);
  let mass = 0;
  let middle = sorted[sorted.length - 1][0];
  for (const [g, w] of sorted) {
    mass += w;
    if (mass >= 0.5 - 1e-12) {
      middle = g;
      break;
    }
  }
  const variance = rows.reduce((s, [g, w]) => s + w * (g - meanLog) ** 2, 0);
  return { rows, logMean, meanLog, below, notAbove, middle, variance };
}
const near = (a, b) => Math.abs(a - b) <= 1e-9 + 1e-9 * Math.abs(b);
const isPow2 = (k) => (k & (k - 1)) === 0;

holds("missesBy(1,000,000) is 20, the powers of 2 up to a million", missesBy(1e6) === 20 && missesBy(1000) === 10 && missesBy(1023) === 10 && missesBy(1024) === 11);
for (const p of [0.55, 0.6, 0.7])
  for (const n of [4, 8, 12]) {
    const kelly = (heads) => playLog(kellyStake(p), heads);
    // 5.1: the sitter-out sits out tosses 1, 2, 4, 8 and so on
    const sit = pathStats(n, p, (heads) => kelly(heads) - playLog((past) => (isPow2(past.length + 1) ? 0 : 2 * p - 1), heads));
    const sv = sitter(n, p);
    holds(`sitter(${n}, ${p}) by play`, near(sv.typical, sit.middle) && near(sv.logMean, sit.logMean) && near(sv.ahead.p, sit.below(0)));
    for (const f of [0.05, 0.3, 0.5]) {
      const st = pathStats(n, p, (heads) => kelly(heads) - playLog(() => f, heads));
      const sd = steady(n, f, p);
      holds(`steady(${n}, ${f}, ${p}) by play`, near(sd.typical, st.middle) && near(sd.logMean, st.logMean) && near(sd.ahead.p, st.notAbove(0)));
      // 5.6: you, the helper halfway to Kelly, and the interest = (helper's ratio)^2 / your ratio
      const fs = 2 * p - 1;
      const hf = (f + fs) / 2;
      const hp = helperAt(n, f, p);
      const mid = medianHeads(n, p);
      let ok = true;
      let level = 0;
      let leastInterest = Infinity;
      paths(n, p, (heads, chance) => {
        const r = playLog(() => f, heads) - kelly(heads);
        const g = playLog(() => hf, heads) - kelly(heads);
        const interest = 2 * g - r;
        leastInterest = Math.min(leastInterest, interest);
        if (r >= -1e-9) level += chance;
        if (heads.reduce((s, x) => s + x, 0) === mid) ok &&= near(interest, hp.interest) && near(2 * g, hp.helper2) && near(r, hp.ratio);
      });
      holds(`helperAt(${n}, ${f}, ${p}) by play`, ok && near(leastInterest, hp.sure) && near(level, hp.level.p));
    }
    // 5.2: the splitter between the true coin and one other
    for (const p2 of [0.4, 0.55, 0.75]) {
      const split = splitOf([p, p2]);
      const sp = pathStats(n, p, (heads) => kelly(heads) - playLog(split, heads));
      const sa = splitterAt(n, p, p2);
      const mid = medianHeads(n, p);
      const typicalPast = Array.from({ length: n }, (_, k) => (k < mid ? 1 : 0));
      holds(
        `splitterAt(${n}, ${p}, ${p2}) by play`,
        near(sa.typical, sp.middle) && near(sa.logMean, sp.logMean) && near(sa.meanLog, sp.meanLog) && near(sa.level.p, sp.notAbove(0)) && near(sa.stake, split(typicalPast)),
      );
    }
    // 5.5: the learner, with Laplace's rule
    const lr = pathStats(n, p, (heads) => kelly(heads) - playLog(laplace, heads));
    const la = learnerAt(n, p);
    const largest = Math.max(...lr.rows.map(([g]) => g));
    holds(
      `learnerAt(${n}, ${p}) by play`,
      near(la.typical, lr.middle) && near(la.logMean, lr.logMean) && near(la.meanLog, lr.meanLog) && near(la.largest, largest) && near(la.below10, lr.below(Math.log(10))) && near(la.below1, lr.below(0)),
    );
    // 5.6: a list of K + 1 candidates, against the learner in the same game
    for (const K of [2, 4, 5, 10]) {
      const chances = Array.from({ length: K + 1 }, (_, j) => j / K);
      const list = splitOf(chances);
      let ok = true;
      let better = 0;
      const rows = [];
      paths(n, p, (heads, chance) => {
        const g = kelly(heads) - playLog(list, heads);
        const h = heads.reduce((s, x) => s + x, 0);
        ok &&= near(g, listLog(n, h, p, K));
        if (g < kelly(heads) - playLog(laplace, heads) - 1e-9) better += chance;
        rows.push([g, chance]);
      });
      const la6 = listAt(n, p, K);
      const ls = pathStats(n, p, (heads) => kelly(heads) - playLog(list, heads));
      holds(`listLog(${n}, h, ${p}, ${K}) by play, and listAt`, ok && near(la6.typical, ls.middle) && near(la6.better, better));
    }
  }
// 5.3: the bound on the chance that your ratio is ever 1 or more again, from toss n to toss 14
for (const [p, f] of [[0.6, 0.3], [0.6, 0.5], [0.6, 0.1], [0.7, 0.2]])
  for (const n of [1, 2, 4, 8]) {
    let ever = 0;
    paths(14, p, (heads, chance) => {
      for (let k = n; k <= 14; k++)
        if (playLog(() => f, heads.slice(0, k)) - playLog(kellyStake(p), heads.slice(0, k)) >= -1e-12) {
          ever += chance;
          break;
        }
    });
    holds(`helperAt(${n}, ${f}, ${p}).everAgain bounds the chance up to toss 14`, ever <= helperAt(n, f, p).everAgain + 1e-12);
  }
// 5.2: the stake f* + 0.4/k^a on toss k. Every path up to 16 tosses: the exact part of the lab.
for (const [p, a] of [[0.6, 0.5], [0.6, 1], [0.6, 0.4], [0.7, 0.55]]) {
  const curve = powerCurve(p, a);
  for (const n of [1, 5, 12, 13, 16]) {
    const pw = pathStats(n, p, (heads) => playLog(kellyStake(p), heads) - playLog((past) => 2 * p - 1 + 0.4 / Math.pow(past.length + 1, a), heads));
    holds(
      `powerCurve(${p}, ${a}) at ${n} by play`,
      near(curve.sum[n], pw.meanLog) && near(curve.sd[n], Math.sqrt(pw.variance)) && near(curve.logMean[n], pw.logMean) && near(curve.ahead(n), pw.below(0)),
    );
  }
}
// 5.6 at many tosses: the sum outward from the top, cut at 745 below it, against the whole sum
for (const [n, K, p] of [[1000, 100, 0.6], [20000, 100, 0.6], [1000, 4, 0.6], [5000, 1000, 0.6], [1000, 10, 0.65]]) {
  const whole = (h, under) => {
    const t = n - h;
    const terms = [];
    for (let j = 0; j <= K; j++) {
      const c = j / K;
      terms.push((h ? h * Math.log(c) : 0) + (t ? t * Math.log1p(-c) : 0));
    }
    const lseOf = (xs) => {
      const top = Math.max(...xs);
      return top + Math.log(xs.reduce((s, x) => s + Math.exp(x - top), 0));
    };
    if (under) return Math.log(K + 1) + lseOf(terms.filter((_, j) => j !== Math.round(p * K))) - lseOf(terms);
    return Math.log(K + 1) + h * Math.log(p) + t * Math.log1p(-p) - lseOf(terms);
  };
  let ok = true;
  const sd = Math.sqrt(n * p * (1 - p));
  for (let h = Math.ceil(n * p - 6 * sd); h <= n * p + 6 * sd; h += Math.max(1, Math.floor(sd / 4))) {
    ok &&= near(listLog(n, h, p, K), whole(h, false));
    if (onList(p, K)) {
      const u = whole(h, true);
      ok &&= u === -Infinity ? listLog(n, h, p, K, true) < -700 : Math.abs(listLog(n, h, p, K, true) - u) <= 1e-6 * Math.max(1, Math.abs(u));
    }
  }
  holds(`listLog(${n}, h, ${p}, ${K}) against the whole sum`, ok);
}

// Part 6, against every path. A race stops at the first toss with a climb of y or more; the
// referee stops the rest at toss n. Each path of n tosses is played toss by toss.
function racePaths(bettor, y, p, n) {
  const out = { over: 0, sofar: 0, covered: 0, shorts: 0 };
  paths(n, p, (heads, chance) => {
    let h = 0;
    let t = 0;
    let stop = n;
    for (let k = 0; k < n; k++) {
      out.shorts += chance * bettor.short(h, t);
      if (heads[k]) h++;
      else t++;
      if (bettor.climb(h, t) >= y) {
        stop = k + 1;
        out.over += chance;
        break;
      }
    }
    out.sofar += chance * stop;
    out.covered += chance * bettor.climb(h, t);
  });
  return out;
}
for (const [name, bettor, y, p] of [
  ["Kelly to $3", kellyBettor(0.6), Math.log(3), 0.6],
  ["Kelly to $1.5 at 0.7", kellyBettor(0.7), Math.log(1.5), 0.7],
  ["30% to $2", steadyBettor(0.3, 0.6), Math.log(2), 0.6],
  ["10% to $1.3", steadyBettor(0.1, 0.6), Math.log(1.3), 0.6],
  ["Kelly on the golden coin to $2", kellyBettor(GOLDEN), Math.log(2), GOLDEN],
]) {
  const curve = raceCurve(bettor, y, p, 14);
  let ok = true;
  for (const n of [1, 2, 3, 5, 8, 11, 14]) {
    const b = racePaths(bettor, y, p, n);
    ok &&= close(curve.over[n], b.over) && close(curve.still[n], 1 - b.over) && close(curve.sofar[n], b.sofar);
    ok &&= close(curve.covered[n], b.covered) && close(curve.shorts[n], b.shorts);
  }
  holds(`raceCurve, ${name}, against every path of up to 14 tosses`, ok);
}
// The bill holds at every toss: mu* times the tosses so far is the distance plus the shortfalls.
for (const [f, e] of [[0.3, 6], [0.1, 12], [0.2, 1], [0.25, 3]]) {
  const c = raceCurve(steadyBettor(f, 0.6), e * Math.LN10, 0.6, 10000);
  let ok = true;
  for (const n of [1, 10, 100, 500, 1000, 3000, 10000]) ok &&= Math.abs(growthStar(0.6) * c.sofar[n] - c.covered[n] - c.shorts[n]) < 1e-9 * c.sofar[n] + 1e-12;
  // and to the end of the race it is the bill of favkit's raceBill
  const bill = raceBill(steadyBettor(f, 0.6), e * Math.LN10, { p: 0.6, tol: 1e-13 });
  ok &&= Math.abs(c.sofar[10000] - bill.tosses) < 1e-3 && Math.abs(c.shorts[10000] / growthStar(0.6) - bill.short) < 1e-3;
  holds(`the referee's bill holds at every toss, ${f} to 10^${e}`, ok);
}
// Kelly at or past the goal at toss n: the binomial sum over the heads whose climb reaches y
for (const [p, y] of [[0.6, Math.log(1e6)], [0.55, Math.log(1e12)], [0.75, Math.log(10)]]) {
  let ok = true;
  for (const n of [1, 50, 100, 686, 1000, 5000]) {
    const want = sumWhere(n, p, (h) => h * Math.log(2 * p) + (n - h) * Math.log(2 * (1 - p)) >= y);
    ok &&= close(atGoal(n, p, y).p, want);
    ok &&= Math.abs(goalShare(n, p, y) * n * Math.log(p / (1 - p)) + n * Math.log(2 * (1 - p)) - y) < 1e-9;
  }
  holds(`atGoal and goalShare at p = ${p}`, ok);
}
// The two-thirds game from $14 to $36, every play by hand for the first 12 plays
{
  const { p, start, goal, threshold } = HAYES6;
  for (let b = 1; b <= 11; b++) {
    const c = firstBetRace(b, 12);
    let ok = true;
    for (const n of [1, 2, 3, 5, 8, 12]) {
      let over = 0;
      let sofar = 0;
      paths(n, p, (wins, chance) => {
        let a = start;
        let stop = n;
        for (let k = 0; k < n; k++) {
          const bet = k === 0 ? b : a < threshold ? a / 2 : (goal - a) / 2;
          a = wins[k] ? a + 2 * bet : a - bet;
          if (a >= goal) {
            stop = k + 1;
            over += chance;
            break;
          }
        }
        sofar += chance * stop;
      });
      ok &&= close(c.over[n], over) && close(c.sofar[n], sofar);
    }
    holds(`firstBetRace(${b}) against every path of up to 12 plays`, ok);
  }
  const r5 = firstBetRace(5);
  const r11 = firstBetRace(11);
  holds("the bet of $5: 4/9 by play 2, 20/27 by play 3, mean 13/3", close(r5.over[2], 4 / 9) && close(r5.over[3], 20 / 27) && Math.abs(r5.sofar[1000] - 13 / 3) < 1e-12);
  holds("the bet to the goal: 2/3 by plays 1 to 4, mean 14/3", [1, 2, 3, 4].every((n) => close(r11.over[n], 2 / 3)) && Math.abs(r11.sofar[1000] - 14 / 3) < 1e-12);
  let ahead = true;
  for (let n = 3; n <= 1000; n++) ahead &&= r5.over[n] > r11.over[n] || r5.still[n] < r11.still[n];
  holds("the bet of $5 is ahead of the bet to the goal at every play from 3 on", ahead);
  holds("the mean plays so far cross between plays 16 and 17", r5.sofar[16] > r11.sofar[16] && r5.sofar[17] < r11.sofar[17]);
  for (const [b, mean] of [[2, 14 / 3], [7, 14 / 3]]) holds(`the first bet of $${b} has the mean ${mean}`, Math.abs(firstBetRace(b).sofar[1000] - mean) < 1e-12);
}
// Kelly above the floor: the bill's overshoot is the race to the end, counted toss by toss
for (const [n, p] of [[10, 0.6], [100, 0.6], [12, 0.75], [100, GOLDEN]]) {
  const c = raceCurve(kellyBettor(p), n * growthStar(p) - 1e-9, p, 20000);
  holds(`kellyAbove(${n}, ${p.toFixed(3)}) is the mean race minus the floor`, Math.abs(c.sofar[20000] - n - kellyAbove(n, p)) < 1e-6);
}

// Part 7, against every sequence of up to 14 tosses. With n tosses left a ticket on one sequence
// costs $1,000/2^n, so x dollars buy floor(2^n x/1000) tickets, and the best plan buys the likeliest.
{
  const GOAL = 1000;
  const sorted = new Map(); // the sums of the k likeliest sequences, for k = 0 .. 2^n
  const topSums = (n, p) => {
    const key = `${n}-${p}`;
    if (!sorted.has(key)) {
      const c = [];
      for (let m = 0; m < 1 << n; m++) {
        let t = 0;
        for (let k = 0; k < n; k++) t += (m >> k) & 1;
        c.push(Math.pow(p, n - t) * Math.pow(1 - p, t));
      }
      c.sort((a, b) => b - a);
      const sums = [0];
      for (const v of c) sums.push(sums[sums.length - 1] + v);
      sorted.set(key, sums);
    }
    return sorted.get(key);
  };
  const tickets = (n, x) => Math.min(2 ** n, Math.max(0, Math.floor((2 ** n * x) / GOAL + 1e-9)));
  const phiByHand = (n, x, p) => (x >= GOAL ? 1 : topSums(n, p)[tickets(n, x)]);
  const choose = (n, t) => {
    let c = 1;
    for (let i = 0; i < t; i++) c = (c * (n - i)) / (i + 1);
    return c;
  };
  // the most tails t for which every sequence with at most t tails is bought (-1: not even no tail)
  const allowanceByHand = (n, x) => {
    const k = tickets(n, x);
    let cum = 0;
    let j = -1;
    for (let t = 0; t <= n; t++) {
      cum += choose(n, t);
      if (cum <= k) j = t;
      else break;
    }
    return j;
  };
  // Kelly plays every toss to the bell: x (2p)^heads (2q)^tails, a win if it is $1,000 or more
  const kellyWins = (n, x, p, t) => Math.log(x) + (n - t) * Math.log(2 * p) + t * Math.log(2 * (1 - p)) >= Math.log(GOAL) - 1e-12;
  const kellyByHand = (n, x, p) => {
    let s = 0;
    for (let t = 0; t <= n; t++) if (kellyWins(n, x, p, t)) s += choose(n, t) * Math.pow(p, n - t) * Math.pow(1 - p, t);
    return s;
  };
  // Kelly stops as soon as they hold $1,000: every sequence is played toss by toss
  const stopsByHand = (n, x, p) => {
    let s = 0;
    const play = (left, money, chance) => {
      if (money >= GOAL * (1 - 1e-12)) s += chance;
      else if (left > 0) {
        play(left - 1, money * 2 * p, chance * p);
        play(left - 1, money * 2 * (1 - p), chance * (1 - p));
      }
    };
    play(n, x, 1);
    return s;
  };
  const kellyAllowanceByHand = (n, x, p) => {
    let j = -1;
    for (let t = 0; t <= n; t++) if (kellyWins(n, x, p, t)) j = t;
    return j;
  };
  const fairAtMostByHand = (n, j) => {
    let s = 0;
    for (let t = 0; t <= Math.min(j, n); t++) s += choose(n, t);
    return s / 2 ** n;
  };
  const MONIES = [1, 10, 100, 125, 249, 250, 300, 499, 500, 501, 600, 875, 999];
  for (const p of [0.51, 0.6, 0.75]) {
    let okBest = true;
    let okJ = true;
    let okKelly = true;
    for (let n = 1; n <= 14; n++)
      for (const x of MONIES) {
        okBest &&= close(bestChance7(n, x, p).p, phiByHand(n, x, p));
        okJ &&= allowance(n, x).j === allowanceByHand(n, x);
        okKelly &&= close(kellyChance7(n, x, p).p, kellyByHand(n, x, p));
      }
    holds(`7.1: the best chance is the sum of the likeliest sequences, n up to 14, p = ${p}`, okBest);
    holds(`7.1: the allowance counts the sequences bought, n up to 14, p = ${p}`, okJ);
    holds(`7.4: Kelly's chance by every sequence, n up to 14, p = ${p}`, okKelly);
    let okStops = true;
    for (let n = 1; n <= 14; n++) {
      okStops &&= Math.abs(kellyStops7(n, p).p - stopsByHand(n, 500, p)) < 1e-11;
      for (const x of [100, 250, 875]) okStops &&= Math.abs(-Math.expm1(stopsLogMiss(p, 14, Math.log(GOAL / x))[n]) - stopsByHand(n, x, p)) < 1e-11;
    }
    holds(`7.4: the chance of Kelly who stops at the goal by every sequence, n up to 14, p = ${p}`, okStops);
    // 7.2: a stone costs the goal times a fair coin's chance, and wins with the coin's
    let okStone = true;
    for (let n = 1; n <= 14; n++)
      for (const s of [0.3, 0.34, 0.4, 0.45, 0.5, 0.55, 0.6]) {
        const j = Math.floor(s * n + 1e-9);
        const P = { p, s };
        const price = SPECS["7.2"].panels[0].series[1].f(n, P);
        const win = SPECS["7.2"].panels[0].series[0].f(n, P);
        okStone &&= close(price, fairAtMostByHand(n, j)) && close(win, phiByHand(n, GOAL * fairAtMostByHand(n, j), p));
      }
    holds(`7.2: the stone's price and chance against every sequence, n up to 14, p = ${p}`, okStone);
  }
  // 7.3: Breiman's bet lands on the nearest stone, and it keeps the best chance
  {
    const p = 0.6;
    let okBet = true;
    let okTall = true;
    for (let n = 1; n <= 10; n++) {
      let top = 0;
      for (let x = 1; x <= 999; x++) {
        const b = bestBet(n, x);
        okBet &&= b >= 0 && b <= Math.min(x, GOAL - x) + 1e-9;
        const after = p * phiByHand(n - 1, x + b, p) + (1 - p) * phiByHand(n - 1, x - b, p);
        okBet &&= close(after, phiByHand(n, x, p));
        top = Math.max(top, b);
      }
      // the tops stand on the stones of the own row, which need not be whole dollars
      for (let t = 0; t < n; t++) top = Math.max(top, bestBet(n, GOAL * fairAtMostByHand(n, t)));
      okTall &&= close(top, tallestTriangle(n)) && close(tallestTriangle(n), (GOAL / 2) * (choose(n - 1, Math.floor((n - 1) / 2)) / 2 ** (n - 1)));
    }
    holds("7.3: every best bet from $1 to $999 keeps the best chance, n up to 10", okBet);
    holds("7.3: the tallest triangle is the largest best bet, and $500 binom(n - 1, middle, 1/2)", okTall);
    let down = true;
    for (let n = 2; n <= 10000; n++) down &&= tallestTriangle(n) <= tallestTriangle(n - 1) * (1 + 1e-10);
    holds("7.3: the tallest triangle never grows with n", down);
    holds("7.3: the tallest triangle is first below Kelly's $100 at 16 tosses", tallestTriangle(15) > 100 && tallestTriangle(16) < 100);
    holds("7.3: about $399/sqrt(n - 1) from 100 tosses on", [100, 401, 1000, 10000].every((n) => Math.abs(tallestTriangle(n) / (399 / Math.sqrt(n - 1)) - 1) < 0.01));
    holds("7.3: from $500, the tallest triangle for odd n and $0 for even n", [3, 5, 15, 25, 101, 401].every((n) => close(bestBet(n, 500), tallestTriangle(n))) && [4, 10, 16, 100, 10000].every((n) => bestBet(n, 500) === 0));
  }
  // 7.5: the largest difference, over every start, against the breakpoints of both staircases
  for (const p of [0.51, 0.6, 0.75]) {
    let ok = true;
    for (let n = 1; n <= 12; n++) {
      const cuts = [0, GOAL];
      for (let k = 1; k < 2 ** n; k++) cuts.push((k * GOAL) / 2 ** n);
      for (let t = 0; t <= n; t++) {
        const c = GOAL / Math.exp((n - t) * Math.log(2 * p) + t * Math.log(2 * (1 - p)));
        if (c > 0 && c < GOAL) cuts.push(c);
      }
      cuts.sort((a, b) => a - b);
      let gap = 0;
      for (let i = 1; i < cuts.length; i++) {
        if (cuts[i] - cuts[i - 1] < 1e-9) continue;
        const x = (cuts[i] + cuts[i - 1]) / 2;
        gap = Math.max(gap, phiByHand(n, x, p) - kellyByHand(n, x, p));
      }
      ok &&= close(supGap(n, p), gap);
    }
    holds(`7.5: the largest difference against every start, n up to 12, p = ${p}`, ok);
    // the hard start: the stone of nq tails, rounded
    let okHard = true;
    for (let n = 1; n <= 14; n++) {
      const h = hardStart(n, p);
      const j0 = Math.round(n * (1 - p));
      const x0 = GOAL * fairAtMostByHand(n, j0);
      const kj = kellyAllowanceByHand(n, x0, p);
      okHard &&= h.j0 === j0 && close(Math.exp(h.logMoney), x0) && h.kellyJ === kj && h.between === j0 - kj;
      okHard &&= close(h.best.p, phiByHand(n, x0, p)) && close(h.kelly.p, kellyByHand(n, x0, p));
      let top = 0;
      for (let t = 0; t <= n; t++) top = Math.max(top, choose(n, t) * Math.pow(1 - p, t) * Math.pow(p, n - t));
      okHard &&= close(h.top, top);
    }
    holds(`7.5: the hard start against every sequence, n up to 14, p = ${p}`, okHard);
  }
  // 7.4: the rule of thumb. After 5, 10 and 20 over the square of the stake, the best plan, Kelly who
  // stops, and Kelly who plays on are at the goal in at least 98 games out of 100, on every coin of the
  // slider and for every longer deadline
  {
    let ok = true;
    for (let c = 51; c <= 75; c++) {
      const p = c / 100;
      const need = (k) => Math.ceil(k / (2 * p - 1) ** 2 - 1e-9);
      for (let i = 0; i < 40; i++) {
        const far = (k) => Math.min(100000, Math.round(need(k) * 1.1 ** i));
        ok &&= bestChance7(far(5), 500, p).p >= 0.98 && kellyStops7(far(10), p).p >= 0.98 && kellyChance7(far(20), 500, p).p >= 0.98;
      }
    }
    holds("7.4: 5, 10 and 20 over the square of the stake are enough for 98 games in 100, on every coin", ok);
    const first = (chance) => {
      let last = 0;
      for (let n = 1; n <= 6000; n++) if (chance(n) < 0.98) last = n;
      return last + 1;
    };
    for (const [p, best, stops, on] of [[0.7, 25, 58, 116], [0.6, 103, 231, 494], [0.55, 421, 905, 1981]]) {
      const got = [first((n) => bestChance7(n, 500, p).p), first((n) => kellyStops7(n, p).p), first((n) => kellyChance7(n, 500, p).p)];
      holds(`7.4: tosses until 98 games in 100 for good on the ${p} coin: ${got.join(", ")}`, got[0] === best && got[1] === stops && got[2] === on);
    }
    for (const [x, want] of [[250, 335], [100, 442]]) {
      const miss = stopsLogMiss(0.6, 6000, Math.log(GOAL / x));
      holds(`7.4: from $${x} Kelly who stops needs ${want} tosses`, first((n) => -Math.expm1(miss[n])) === want);
    }
  }
  // 7.1: from $500 an even number of tosses is worth the odd number below it
  for (const p of [0.51, 0.6, 0.75]) {
    let ok = true;
    for (let m = 1; m <= 500; m++) ok &&= Math.abs(bestChance7(2 * m, 500, p).p - bestChance7(2 * m - 1, 500, p).p) < 1e-12;
    holds(`7.1: from $500, 2m tosses are worth 2m - 1, m up to 500, p = ${p}`, ok);
  }
  // 7.1: with $10 the allowance passes the share of tails that the coin brings at 152 tosses
  {
    let first = null;
    let below = true;
    for (let n = 1; n <= 1000; n++) {
      const s = allowance(n, 10).j / n;
      if (first === null && s > 0.4) first = n;
      below &&= s < 0.5;
    }
    holds("7.1: with $10 the share of tails allowed first passes 40% at 152 tosses, and stays below half", first === 152 && below);
  }
  // 7.4: Kelly's allowance is (n log 2p - log 2)/log(p/q), rounded down, and its share closes in
  for (const p of [0.51, 0.6, 0.75]) {
    let ok = true;
    for (let n = 1; n <= 3000; n++) {
      const byHand = kellyAllowanceByHand(n, 500, p);
      const formula = Math.floor((n * Math.log(2 * p) - Math.log(2)) / Math.log(p / (1 - p)) + 1e-12);
      ok &&= byHand === Math.max(-1, n - kellyNeeds(n, 500, p)) && byHand === Math.max(-1, formula);
    }
    holds(`7.4: Kelly's allowance from $500 by every number of tails and by the formula, n up to 3,000, p = ${p}`, ok);
    const share = Math.log(2 * p) / Math.log(p / (1 - p));
    holds(`7.4: at 100,000 tosses Kelly's allowance is within 0.1 point of its share, p = ${p}`, Math.abs((100000 - kellyNeeds(100000, 500, p)) / 100000 - share) < 1e-3);
  }
}

// Part 8. With three outcomes a dollar after n rounds depends only on the three counts, so the
// chance of ending ahead is a sum of the multinomial over every (a, b, c) with a + b + c = n.
// nkit.js instead conditions on the first count and takes a binomial tail for the other two.
function lgam(n) {
  let s = 0;
  for (let i = 2; i <= n; i++) s += Math.log(i);
  return s;
}
function multiAhead(n, pr, lf) {
  const lf0 = [];
  for (let i = 0; i <= n; i++) lf0.push(lgam(i));
  let p = 0;
  for (let a = 0; a <= n; a++) {
    for (let b = 0; a + b <= n; b++) {
      const c = n - a - b;
      const log = (a ? a * lf[0] : 0) + (b ? b * lf[1] : 0) + (c ? c * lf[2] : 0);
      if (!(log > 1e-9)) continue;
      p += Math.exp(lf0[n] - lf0[a] - lf0[b] - lf0[c] + a * Math.log(pr[0]) + b * Math.log(pr[1]) + c * Math.log(pr[2]));
    }
  }
  return p;
}
function multiMean(n, pr, factors) {
  const lf0 = [];
  for (let i = 0; i <= n; i++) lf0.push(lgam(i));
  let m = 0;
  for (let a = 0; a <= n; a++) {
    for (let b = 0; a + b <= n; b++) {
      const c = n - a - b;
      const w = Math.exp(lf0[n] - lf0[a] - lf0[b] - lf0[c] + a * Math.log(pr[0]) + b * Math.log(pr[1]) + c * Math.log(pr[2]));
      m += w * factors[0] ** a * factors[1] ** b * factors[2] ** c;
    }
  }
  return m;
}
const close8 = (x, y) => Math.abs(x - y) <= 1e-12 + 1e-9 * Math.abs(y);
{
  const splits = [
    { a: 0.5, b: 0.3 },
    { a: 0, b: 1 },
    { a: 0.4, b: 0.5 },
    { a: 1 / 3, b: 1 / 3 },
    { a: 0.5, b: 0.25 },
    { a: 0.2, b: 0.2 },
    { a: 0.7, b: 0.1 },
    { a: 0, b: 0.5 },
  ];
  for (const P of splits) {
    const lam = split8(P);
    const lf = lam.map((l, i) => (l > 0 ? Math.log(l * RACE8.o[i]) : -Infinity));
    let ok = true;
    for (let n = 1; n <= 30; n++) ok &&= close8(raceAhead8(n, lam).p, multiAhead(n, RACE8.pr, lf));
    holds(`8.1: the chance of ending ahead by every count of three horses, n up to 30, ${JSON.stringify(P)}`, ok);
    const fac = lam.map((l, i) => l * RACE8.o[i]);
    holds(`8.1: the mean after 8 races is the mean of one race to the power 8, ${JSON.stringify(P)}`, close8(multiMean(8, RACE8.pr, fac), raceMean8(lam) ** 8));
    const mu = RACE8.pr.reduce((s, p, i) => s + p * lf[i], 0);
    holds(`8.1: the growth rate is the mean of the log factor, ${JSON.stringify(P)}`, mu === -Infinity ? raceGrowth8(lam) === -Infinity : Math.abs(raceGrowth8(lam) - mu) < 1e-15);
  }
  // the chance that the race-by-race sum stays put: 50/25/25 never moves, so it is never ahead
  holds("8.1: with 50/25/25 the money never moves, at any n", [1, 10, 100, 1000].every((n) => raceAhead8(n, split8({ a: 0.5, b: 0.25 })).p === 0));
  for (const th of [1, 0.95, 0.65, 0.5, 0.25, 0.05]) {
    const lf = TEN8.F.map((F) => Math.log1p(th * (F - 1)));
    let ok = true;
    for (let n = 1; n <= 30; n++) ok &&= close8(tenAhead8(n, th).p, multiAhead(n, TEN8.pr, lf));
    holds(`8.6: the chance of ending ahead by every count of the ten bets' outcomes, n up to 30, theta = ${th}`, ok);
    holds(`8.6: the mean after 8 bets, theta = ${th}`, close8(multiMean(8, TEN8.pr, TEN8.F.map((F) => 1 + th * (F - 1))), tenMean8(th) ** 8));
    holds(`8.6: the mean of one factor is 1 + 0.499 theta, theta = ${th}`, Math.abs(tenMean8(th) - (1 + 0.499 * th)) < 1e-12);
  }
  // the ten bets are the gambler in the middle: $100 end as $14.77, $385 and $243
  const ends = [1, 0.5, 0.25].map((th) => Math.round(10000 * Math.exp(10 * tenGrowth8(th))) / 100);
  holds(`8.6: the ten bets end as $14.77, $384.76 and $243.31 (${ends})`, ends[0] === 14.77 && Math.round(ends[1]) === 385 && Math.round(ends[2]) === 243);
  // the top of the hill and the brink, by a plain grid
  let best = 0;
  for (let i = 0; i <= 100000; i++) if (tenGrowth8(i / 100000) > tenGrowth8(best / 100000)) best = i;
  holds(`8.6: the top of the hill on a grid is within 0.01 point of tenTop8 (${best / 1000}%)`, Math.abs(best / 100000 - tenTop8()) < 1e-5);
  holds("8.6: the brink is between 96.8% and 96.9%", tenGrowth8(0.968) > 0 && tenGrowth8(0.969) < 0);
}
// 8.2 and 8.4: one coin, so the sums run over the number of heads (right bets)
function coinAhead(n, p, up, down) {
  let s = 0;
  for (let h = 0; h <= n; h++) if (h * Math.log(up) + (n - h) * Math.log(down) > 1e-9) s += Math.exp(logPmf8(n, h, p));
  return s;
}
function logPmf8(n, h, p) {
  return lgam(n) - lgam(h) - lgam(n - h) + (h ? h * Math.log(p) : 0) + (n - h ? (n - h) * Math.log1p(-p) : 0);
}
{
  for (const p of [0.6, 0.7]) {
    for (const g of [0.51, 0.55, 0.6, 0.7, 0.8]) {
      let ok = true;
      for (const n of [1, 2, 5, 10, 37, 100, 200]) ok &&= close8(belowMarket8(n, g, p).p, coinAhead(n, p, 2 * g, 2 * (1 - g)));
      holds(`8.2: the chance of a log-loss below log 2 by every head count, p = ${p}, g = ${g}`, ok);
      const pen = [-Math.log(g), -Math.log(1 - g)];
      const mean = p * pen[0] + (1 - p) * pen[1];
      const sd = Math.sqrt(p * pen[0] ** 2 + (1 - p) * pen[1] ** 2 - mean ** 2);
      holds(`8.2: the mean and sd of one penalty, p = ${p}, g = ${g}`, Math.abs(logLoss8(g, p) - mean) < 1e-12 && Math.abs(lossSd8(g, p) - sd) < 1e-9);
    }
  }
  // heads8 is the smallest count whose cumulative chance reaches u
  let ok = true;
  for (const n of [1, 7, 10, 100, 200]) {
    for (const p of [0.145, 0.275, 0.5, 0.6]) {
      for (const u of [0.025, 0.5, 0.975]) {
        let cum = 0;
        let k = 0;
        for (; k <= n; k++) {
          cum += Math.exp(logPmf8(n, k, p));
          if (cum >= u - 1e-12) break;
        }
        ok &&= heads8(n, p, u) === k;
      }
    }
  }
  holds("8.2, 8.5: heads8 is the binomial quantile, by a running sum", ok);
  holds("8.2: lossBand8 at 100 tosses is the log-loss at the 2.5% and 97.5% head counts", (() => {
    const [lo, hi] = lossBand8(100, 0.55, 0.6);
    const at = (h) => -(h * Math.log(0.55) + (100 - h) * Math.log(0.45)) / 100;
    return Math.abs(lo - at(heads8(100, 0.6, 0.975))) < 1e-12 && Math.abs(hi - at(heads8(100, 0.6, 0.025))) < 1e-12;
  })());
  for (const p of [0.6, 0.8, 0.9, 0.95]) {
    for (const e of [4, 8, 10, 13]) {
      const g = 1 - OTHER8[e];
      if (g <= 0.5) continue;
      let ok2 = true;
      for (const n of [1, 3, 10, 50, 200]) ok2 &&= close8(chanceAhead(n, 2 * g - 1, p).p, coinAhead(n, p, 2 * g, 2 * (1 - g)));
      holds(`8.4: the chance of ending ahead by every count of right bets, p = ${p}, 1 - g = ${OTHER8[e]}`, ok2);
      holds(`8.4: the growth rate, p = ${p}, 1 - g = ${OTHER8[e]}`, Math.abs(sureGrowth8(g, p) - (p * Math.log(2 * g) + (1 - p) * Math.log(2 * (1 - g)))) < 1e-15);
    }
    const b = brink8(p);
    holds(`8.4: the brink for p = ${p} is ${b}: a little more for the other side grows, a little less shrinks`, sureGrowth8(1 - 1.001 * b, p) > 0 && sureGrowth8(1 - 0.999 * b, p) < 0);
  }
  holds("8.4: the brink at p = 0.99 is below 1e-30", brink8(0.99) < 1e-30 && brink8(0.99) > 1e-31);
}
// 8.5: the test for luck, by a plain sum over the counts
{
  let ok = true;
  for (const [g, p] of [[0.145, 0.275], [0.5, 0.5], [0.5, 0.52], [0.3, 0.33], [0.05, 0.05]]) {
    for (const n of [1, 5, 10, 31, 100, 300]) {
      const w = 2 * Math.sqrt((g * (1 - g)) / n);
      let off = 0;
      let inside = 0;
      for (let k = 0; k <= n; k++) {
        const pm = Math.exp(logPmf8(n, k, p));
        if (Math.abs(k / n - g) > w + 1e-12) off += pm;
        else inside += pm;
      }
      const got = caught8(n, g, p);
      ok &&= close8(got.p, off) && Math.abs(got.q - inside) < 1e-12;
    }
  }
  holds("8.5: the chance that the test says 'not luck', by every count", ok);
  holds("8.5: the dot's band is the 2.5% and 97.5% counts", dotBand8(10, 0.275)[0] === heads8(10, 0.275, 0.025) / 10 && dotBand8(10, 0.275)[1] === 0.6);
  holds("8.5: the miss at 1,200 bets keeps its digits", Math.abs(Math.log10(caught8(1200, 0.145, 0.275).q) + 18.74) < 0.05);
}
// 8.3: the stretch table, recomputed from the bets themselves
{
  const csv = gunzipSync(readFileSync(new URL("../cache/elec-bets.csv.gz", import.meta.url))).toString("utf8").trim().split("\n");
  const head = csv[0].split(",");
  const [iu, im, it] = ["up", "market", "trees_100"].map((k) => head.indexOf(k));
  const steps = csv.slice(1).map((line) => {
    const r = line.split(",");
    const up = r[iu] === "1";
    const q = Number(r[it]);
    const m = Number(r[im]);
    return Math.log(up ? q : 1 - q) - Math.log(up ? m : 1 - m);
  });
  const N = steps.length;
  const cs = [0];
  for (const s of steps) cs.push(cs[cs.length - 1] + s);
  const mean = cs[N] / N;
  const sd = Math.sqrt(steps.reduce((t, s) => t + (s - mean) ** 2, 0) / N);
  holds(`8.3: ${N} bets, step mean ${mean.toFixed(6)} and sd ${sd.toFixed(6)}`, N === STEP8.bets && Math.abs(mean - STEP8.mean) < 5e-7 && Math.abs(sd - STEP8.sd) < 5e-7);
  let ok = true;
  const bad = [];
  for (const n of [...new Set([...SPECS["8.3"].n.stops, ...curveNs(25000)])]) {
    const row = stretch8(n);
    if (!row) {
      bad.push(`${n}: no row`);
      continue;
    }
    const w = [];
    for (let i = 0; i + n <= N; i++) w.push(cs[i + n] - cs[i]);
    const sorted = Float64Array.from(w).sort();
    const L = sorted.length;
    const med = L % 2 ? sorted[(L - 1) / 2] : (sorted[L / 2 - 1] + sorted[L / 2]) / 2;
    const share = w.filter((x) => x < 0).length / L;
    const good = Math.abs(med - row[1]) <= 5e-5 + 1e-12 && Math.abs(sorted[0] - row[2]) <= 5e-5 + 1e-12 && Math.abs(share - row[3]) <= 5e-7 + 1e-12;
    if (!good) bad.push(`${n}: ${med} ${sorted[0]} ${share} against ${row.slice(1)}`);
    ok &&= good;
  }
  holds(`8.3: every row of the stretch table from the bets${bad.length ? ": " + bad.slice(0, 3).join("; ") : ""}`, ok);
  let lastShrank = 0;
  for (let n = 1; n <= N; n++) {
    let lo = Infinity;
    for (let i = 0; i + n <= N; i++) lo = Math.min(lo, cs[i + n] - cs[i]);
    if (lo <= 0) lastShrank = n;
  }
  holds(`8.3: the longest stretch that shrank is ${lastShrank} half-hours, and STEP8 says none from ${STEP8.none}`, lastShrank + 1 === STEP8.none);
  // nkit's bell curve is the erfc of Numerical Recipes, good to about 1e-7 of the value
  holds(
    "8.3: the bag's chance is the bell curve's below -0.0877 sqrt(n), to 1e-6 of itself",
    [48, 336, 1000, 1440, 2000].every((n) => {
      const exact = normalBelow8(-(STEP8.mean / STEP8.sd) * Math.sqrt(n));
      return Math.abs(bagShrinks8(n) - exact) < 1e-6 * exact;
    }),
  );
}
// Part 9: every table of the labs, rebuilt from the days themselves
{
  const csv = gunzipSync(readFileSync(new URL("../cache/sp500-days.csv.gz", import.meta.url))).toString("utf8").trim().split("\n");
  const head = csv[0].split(",");
  const [ib, ix] = ["bill", "extra"].map((k) => head.indexOf(k));
  const bill = csv.slice(1).map((l) => Number(l.split(",")[ib]));
  const x = csv.slice(1).map((l) => Number(l.split(",")[ix]));
  const N = x.length;
  const mean = (a) => a.reduce((s, v) => s + v, 0) / a.length;
  const sdOf = (a) => {
    const m = mean(a);
    return Math.sqrt(a.reduce((s, v) => s + (v - m) ** 2, 0) / a.length);
  };
  const cum = (a) => {
    const c = [0];
    for (const v of a) c.push(c[c.length - 1] + v);
    return c;
  };
  const median = (a) => {
    const s = Float64Array.from(a).sort();
    const L = s.length;
    return L % 2 ? s[(L - 1) / 2] : (s[L / 2 - 1] + s[L / 2]) / 2;
  };
  const near9 = (a, b, tol) => Math.abs(a - b) <= tol;
  const ls = x.map((v, i) => Math.log1p(bill[i] + v));
  const lb = bill.map((v) => Math.log1p(v));
  const gap = ls.map((v, i) => v - lb[i]);

  // 9.1
  holds(`9.1: ${N} days, and DAY9 from them`, N === DAY9.days && near9(mean(gap), DAY9.gap, 5e-9) && near9(sdOf(gap), DAY9.gapSd, 5e-9) && near9(mean(ls), DAY9.growth, 5e-9) && near9(mean(x.map((v, i) => 1 + bill[i] + v)), DAY9.meanFactor, 5e-9));
  const cs = cum(ls);
  const cg = cum(gap);
  const bad = [];
  for (const n of [...new Set([...SPECS["9.1"].n.stops, ...curveNs(7560)])]) {
    const row = stretch9(n);
    if (!row) {
      bad.push(`${n}: no row`);
      continue;
    }
    const s = [];
    let behind = 0;
    for (let i = 0; i + n <= N; i++) {
      s.push(cs[i + n] - cs[i]);
      if (cg[i + n] - cg[i] < 0) behind++;
    }
    const ok = near9(median(s), row[1], 5e-7 + 1e-12) && near9(Math.min(...s), row[2], 5e-7 + 1e-12) && near9(behind / s.length, row[3], 5e-7 + 1e-12);
    if (!ok) bad.push(`${n}: ${median(s)} ${Math.min(...s)} ${behind / s.length} against ${row.slice(1)}`);
  }
  holds(`9.1: every row of the stretch table from the days${bad.length ? ": " + bad.slice(0, 3).join("; ") : ""}`, bad.length === 0);
  let lastBehind = 0;
  for (let n = 1; n <= N; n++) {
    let lo = Infinity;
    for (let i = 0; i + n <= N; i++) lo = Math.min(lo, cg[i + n] - cg[i]);
    if (lo < 0) lastBehind = n;
  }
  holds(`9.1: the longest stretch behind savings is ${lastBehind} days, and DAY9 says none from ${DAY9.none}`, lastBehind + 1 === DAY9.none);
  holds(
    "9.1: the bag's chance is the bell curve's below -0.0258 sqrt(n), to 1e-6 of itself",
    [252, 1260, 2520, 5040].every((n) => {
      const exact = normalBelow8(-(DAY9.gap / DAY9.gapSd) * Math.sqrt(n));
      return Math.abs(bagBehind9(n) - exact) < 1e-6 * exact;
    }),
  );

  // 9.2: the coin from the days, and its chances by summing the binomial directly
  const rms = Math.sqrt(mean(x.map((v) => v * v)));
  holds("9.2: the coin's move and chance of heads come from the days", near9(COIN9.s, rms, 5e-10) && near9(COIN9.p, 0.5 + mean(x) / rms / 2, 5e-10));
  for (const f of [0.5, 1, 2, 2.7, 5, 6, 8]) {
    const a = f * COIN9.s;
    const level = Math.log(1 / (1 - a)) / Math.log((1 + a) / (1 - a));
    holds(`9.2: at ${f}, the share of heads that keeps you level makes g(h) = 1`, Math.abs(level * Math.log1p(a) + (1 - level) * Math.log1p(-a)) < 1e-15 && near9(coinShare9(f), level, 1e-15));
    for (const n of [1, 5, 21, 252, 1260, 2520]) {
      const ahead = sumWhere(n, COIN9.p, (h) => h * Math.log1p(a) + (n - h) * Math.log1p(-a) > 0);
      holds(`9.2: at ${f} and n = ${n}, the chance ahead of savings by the direct sum`, close8(coinAhead9(n, f).p, ahead));
    }
    for (const n of [1, 10, 100]) {
      let m = 0;
      for (let h = 0; h <= n; h++) m += pmf(n, h, COIN9.p) * Math.exp(h * Math.log1p(a) + (n - h) * Math.log1p(-a));
      holds(`9.2: at ${f} and n = ${n}, the mean of g(N_n) by the direct sum`, close8(Math.exp(n * coinMean9(f)), m));
    }
    holds(`9.2: at ${f}, the middle is g(pn)`, near9(coinGrowth9(f), COIN9.p * Math.log1p(a) + (1 - COIN9.p) * Math.log1p(-a), 1e-15));
  }
  {
    let lo = 1, hi = 8;
    for (let i = 0; i < 80; i++) {
      const m = (lo + hi) / 2;
      if (coinGrowth9(m) > 0) lo = m;
      else hi = m;
    }
    holds(`9.2: the brink of the coin is at ${(100 * lo).toFixed(1)}%, which the page calls 540%`, Math.round(lo * 100 / 10) * 10 === 540 && near9(coinShare9(lo), COIN9.p, 1e-9));
  }

  // 9.3: the numbers of a year from the days, and the mean growth by integrating over the bell curve
  const edgeY = 252 * mean(x);
  const sdY = rms * Math.sqrt(252);
  const interestY = 252 * mean(lb);
  holds("9.3: BOX9 comes from the days", near9(BOX9.edge, edgeY, 5e-10) && near9(BOX9.sd, sdY, 5e-10) && near9(BOX9.interest, interestY, 5e-10));
  for (const n of [1, 4, 7, 10, 34, 100, 400]) {
    // the past's stake F ~ normal(best, 1 / (sd sqrt n)); integrate interest + F edge - F^2 var / 2
    const m = best9;
    const s = pastSd9(n);
    const steps = 4000;
    const h = (16 * s) / steps;
    let total = 0;
    let weight = 0;
    for (let i = 0; i <= steps; i++) {
      const F = m - 8 * s + i * h;
      const w = (i === 0 || i === steps ? 1 : i % 2 ? 4 : 2) * Math.exp(-(((F - m) / s) ** 2) / 2);
      total += w * (BOX9.interest + F * BOX9.edge - (F * F * BOX9.sd * BOX9.sd) / 2);
      weight += w;
    }
    holds(`9.3: at ${n} years the mean growth with the past's stake is the top minus 1/(2n)`, near9(total / weight, pastGrowth9(n), 1e-9));
    const exact = 2 * normalBelow8(-(BOX9.edge / BOX9.sd) * Math.sqrt(n));
    holds(`9.3: at ${n} years the chance of 0% or less, or more than twice the best, to 1e-6 of itself`, Math.abs(pastWrong9(n) - exact) < 1e-6 * exact || (n >= 100 && Math.abs(pastWrong9(n) - exact) < 1e-12));
  }
  holds("9.3: the holder is beaten on average from 10 years on", pastGrowth9(10) > holder9 && pastGrowth9(9) < holder9);

  // 9.4: the moved bag, from the days
  const ybar = mean(x);
  {
    const bad4 = [];
    BELIEF9.forEach((row, i) => {
      const moved = x.map((v) => v - ybar + row[0] / 252);
      [2.65, 1.325, 1].forEach((f, j) => {
        const lead = moved.map((v, d) => Math.log1p(bill[d] + f * v) - lb[d]);
        const ok = near9(mean(lead), row[1 + 2 * j], 1e-4 * Math.abs(row[1 + 2 * j]) + 1e-12) && near9(sdOf(lead), row[2 + 2 * j], 1e-5 * row[2 + 2 * j]);
        if (!ok) bad4.push(`${row[0]} ${f}: ${mean(lead)} ${sdOf(lead)}`);
      });
    });
    holds(`9.4: every row of the moved bag from the days${bad4.length ? ": " + bad4.slice(0, 3).join("; ") : ""}`, bad4.length === 0);
    holds("9.4: the edge 9.3%, as it was, is the bag itself", near9(EDGES9[10], 252 * ybar, 5e-7));
  }

  // 9.5: the forecast from the last n days (or all the days so far), by running sums
  {
    const c1 = cum(x);
    const c2 = cum(x.map((v) => v * v));
    const HALF = 0.5 * Math.log(2 * Math.PI);
    const bad5 = [];
    for (const n of [...new Set([...SPECS["9.5"].n.stops, ...curveNs(8515)])]) {
      if (n < 2) continue;
      let total = 0;
      for (let k = 21; k < N; k++) {
        const m = Math.min(n, k);
        let r2;
        if (m <= 63) {
          // two passes over a short window: the running sums cancel badly when two days are alike
          let s = 0;
          for (let i = k - m; i < k; i++) s += x[i];
          const avg = s / m;
          r2 = 0;
          for (let i = k - m; i < k; i++) r2 += (x[i] - avg) ** 2;
          r2 /= m - 1;
        } else {
          const s1 = c1[k] - c1[k - m];
          r2 = (c2[k] - c2[k - m] - (s1 * s1) / m) / (m - 1);
        }
        total += 0.5 * Math.log(r2) + (x[k] * x[k]) / (2 * r2) + HALF;
      }
      const got = total / (N - 21);
      if (!near9(got, look9(n), 5e-6)) bad5.push(`${n}: ${got} against ${look9(n)}`);
    }
    holds(`9.5: every average penalty from the days${bad5.length ? ": " + bad5.slice(0, 3).join("; ") : ""}`, bad5.length === 0);
    holds("9.5: the penalty over all the days so far is the one of the closed box, -3.027", LOOK_ALL9.toFixed(3) === "-3.027" && look9(21).toFixed(3) === "-3.207");
    holds("9.5: the edge's give-or-take is 18.6 sqrt(252/n) points", near9(edgeOff9(21), sdY * Math.sqrt(12), 1e-8));
  }

  // 9.6: the follower, from the days; the drawn pasts again, with another random source
  {
    const wild = x.map((_, k) => {
      if (k < 21) return NaN;
      const w = x.slice(k - 21, k);
      const m = mean(w);
      return Math.sqrt(w.reduce((s, v) => s + (v - m) ** 2, 0) / 20);
    });
    const inv = wild.map((w) => 1 / w);
    const invMean = mean(inv.filter(Number.isFinite));
    const unit = inv.map((v) => (Number.isFinite(v) ? v / invMean : 0));
    const average = (1.325 * sdOf(x)) / sdOf(unit.map((u, k) => u * x[k]));
    const follow = x.map((v, k) => Math.log1p(bill[k] + unit[k] * average * v));
    const fixed = x.map((v, k) => Math.log1p(bill[k] + 1.325 * v));
    const diff = follow.map((v, k) => v - fixed[k]);
    const cd = cum(diff);
    holds(`9.6: FOLLOWER9 from the days (stake ${average.toFixed(4)})`, near9(average, FOLLOWER9.stake, 5e-5) && near9(252 * mean(follow), FOLLOWER9.growth, 5e-5) && near9(252 * mean(fixed), FOLLOWER9.steady, 5e-5));
    const bad6 = [];
    for (const n of [...new Set([...SPECS["9.6"].n.stops, ...curveNs(7560)])]) {
      const row = follow9(n);
      const s = [];
      for (let i = 0; i + n <= N; i++) s.push(cd[i + n] - cd[i]);
      const ok = near9(s.filter((v) => v > 0).length / s.length, row[1], 5e-7 + 1e-12) && near9(Math.min(...s), row[3], 5e-7 + 1e-12) && near9(median(s), row[4], 5e-7 + 1e-12);
      if (!ok) bad6.push(`${n}`);
    }
    holds(`9.6: every real column of the follower's table from the days${bad6.length ? ": " + bad6.slice(0, 3).join("; ") : ""}`, bad6.length === 0);
    let lastBehind6 = 0;
    for (let n = 1; n <= N; n++) {
      let lo = Infinity;
      for (let i = 0; i + n <= N; i++) lo = Math.min(lo, cd[i + n] - cd[i]);
      if (lo < 0) lastBehind6 = n;
    }
    holds(`9.6: the longest stretch with the follower behind is ${lastBehind6} days`, lastBehind6 === FOLLOWER9.behind);
    const rand = mulberry32(2026);
    for (const n of [252, 1260, 2520, 5040, 7560]) {
      const draws = 20000;
      let ahead = 0;
      const whole = Math.floor(n / 63);
      const rest = n % 63;
      for (let d = 0; d < draws; d++) {
        let t = 0;
        for (let b = 0; b < whole; b++) {
          const st = Math.floor(rand() * (N - 63 + 1));
          t += cd[st + 63] - cd[st];
        }
        if (rest) {
          const st = Math.floor(rand() * (N - rest + 1));
          t += cd[st + rest] - cd[st];
        }
        if (t > 0) ahead++;
      }
      holds(`9.6: at ${n} days, other drawn pasts give ${(ahead / draws).toFixed(4)} against ${follow9(n)[2]}`, Math.abs(ahead / draws - follow9(n)[2]) < 0.015);
    }
  }

  // 9.7: every stake against the holder and the savings account, from the days
  {
    const bad7 = [];
    for (const row of HILL9) {
      const f = row[0];
      const lf = x.map((v, k) => Math.log1p(bill[k] + f * v));
      const overH = lf.map((v, k) => v - ls[k]);
      const overS = lf.map((v, k) => v - lb[k]);
      const rel = (a, b) => Math.abs(a - b) <= 1e-5 * Math.abs(b) + 1e-12;
      const ok = rel(mean(lf), row[1]) && rel(mean(overH), row[2]) && rel(sdOf(overH), row[3]) && rel(mean(overS), row[4]) && rel(sdOf(overS), row[5]);
      if (!ok) bad7.push(String(f));
    }
    holds(`9.7: every row of the stake table from the days${bad7.length ? ": " + bad7.slice(0, 3).join("; ") : ""}`, bad7.length === 0);
    holds("9.7: the stakes that beat the holder in the long run end between 430% and 432.5%", hillGrowth9(4.3) > hillGrowth9(1) && hillGrowth9(4.325) < hillGrowth9(1));
    holds("9.7: at 265% the chance after n years is the bell curve's below 0.16 sqrt(n), and 95% at 106 years", near9(sureYears9(2.65), 105.99, 0.01) && Math.abs(aheadHolder9(106, 2.65).p - 0.95) < 0.001);
  }
}
function normalBelow8(z) {
  // the bell curve's chance below z, by Simpson's rule from z to 0 (z < 0)
  const steps = 20000;
  const h = -z / steps;
  let s = 0;
  for (let i = 0; i <= steps; i++) {
    const x = z + i * h;
    const w = i === 0 || i === steps ? 1 : i % 2 ? 4 : 2;
    s += w * Math.exp(-x * x / 2);
  }
  return 0.5 - (s * h) / 3 / Math.sqrt(2 * Math.PI);
}

// Part 10: every table of the labs, rebuilt from the caches, and every chance by brute force
{
  const near = (a, b, tol) => Math.abs(a - b) <= tol;
  const rel = (a, b, tol) => Math.abs(a - b) <= tol * Math.abs(b) + 1e-12;
  const mean = (a) => a.reduce((s, v) => s + v, 0) / a.length;
  const sdOf = (a) => {
    const m = mean(a);
    return Math.sqrt(a.reduce((s, v) => s + (v - m) ** 2, 0) / a.length);
  };
  // 10.1: the 18 Januaries of cache/leaps-bets.csv
  const csv = readFileSync(new URL("../cache/leaps-bets.csv", import.meta.url), "utf8").trim().split("\n");
  const head = csv[0].split(",");
  const col = (k) => head.indexOf(k);
  const jan = csv
    .slice(1)
    .map((l) => l.split(","))
    .filter((r) => Number(r[col("month")]) === 1 && Number(r[col("wanted")]) === 1)
    .map((r) => [Number(r[col("year")]), Number(r[col("option")]), Number(r[col("stocks")]), Number(r[col("savings")])]);
  holds(
    "10.1: JAN10 is the 18 Januaries of leaps-bets.csv, to six decimals",
    jan.length === 18 && JAN10.length === 18 && jan.every((r, i) => r[0] === JAN10[i][0] && [1, 2, 3].every((c) => near(r[c], JAN10[i][c], 5e-7))),
  );
  holds(
    "10.1: BAG10 from the slips: E[O_k] = 1.74968, p = 13/18, E[V_k] = 1.1262, mu = 0.1047",
    near(BAG10.option, 1.74968, 5e-6) && near(BAG10.pays, 13 / 18, 1e-12) && near(BAG10.stocks, 1.12617, 5e-6) && near(BAG10.mu, 0.104693, 5e-6),
  );
  {
    const middleOf = (n) => {
      let all = [1];
      for (let k = 0; k < n; k++) all = all.flatMap((v) => jan.map((r) => v * r[1]));
      all.sort((a, b) => a - b);
      const m = all.length / 2;
      return all.length % 2 ? all[Math.floor(m)] : (all[m - 1] + all[m]) / 2;
    };
    holds(
      "10.1: the gambler in the middle all in the option: the middle slip, the middle of 324 products, and 0 from 3 years on",
      near(Math.exp(optionMiddle10(1)), middleOf(1), 1e-9) && near(Math.exp(optionMiddle10(2)), middleOf(2), 1e-9) && middleOf(3) === 0 && optionMiddle10(3) === -Infinity && optionMiddle10(20) === -Infinity,
    );
    holds("10.1: P(Z_n > 0) = P(N_n = n) = p^n, against the binomial", [1, 3, 10, 18, 58].every((n) => rel(holdsAnything10(n).p, pmf(n, n, 13 / 18), 1e-9)));
    holds("10.1: the mean is the chance of holding anything times the mean of a paying slip to the n", [1, 3, 18].every((n) => rel(Math.pow(BAG10.option, n), Math.pow(13 / 18, n) * Math.pow((BAG10.option * 18) / 13, n), 1e-12)));
  }
  // 10.2: the long shot, Z_n = g(N_n): the chance of being ahead and of no win yet, against sums of the binomial
  {
    const aheadBrute = (n, f, p, o) => {
      let s = 0;
      for (let h = 0; h <= n; h++) if (h * Math.log1p((o - 1) * f) + (n - h) * Math.log1p(-f) > 0) s += pmf(n, h, p);
      return s;
    };
    const cases = [
      [10, 0.09, 0.1, 100],
      [30, 0.09, 0.1, 100],
      [100, 0.09, 0.1, 100],
      [10, 0.5, 0.1, 100],
      [30, 0.5, 0.1, 100],
      [100, 0.5, 0.1, 100],
      [300, 0.5, 0.1, 1e6],
      [40, 0.3, 0.2, 11],
    ];
    holds("10.2: P(g(N_n) > 1), the chance of being ahead, against a sum of the binomial", cases.every(([n, f, p, o]) => near(chanceAhead(n, f, p, o).p, aheadBrute(n, f, p, o), 1e-10)));
    holds("10.2: no win yet is P(N_n = 0) = q^n", [10, 22, 100].every((n) => rel(noWinYet10(n, 0.1).p, pmf(n, 0, 0.1), 1e-9)));
    holds(
      "10.2: the mean is the sum of g(h) binom(n, h, p), and the middle is g(np)",
      [10, 30].every((n) => {
        let m = 0;
        for (let h = 0; h <= n; h++) m += Math.pow(1 + 99 * 0.09, h) * Math.pow(0.91, n - h) * pmf(n, h, 0.1);
        return rel(Math.exp(logMean(n, 0.09, 0.1, 100)), m, 1e-9) && rel(logMiddle(n, 0.09, 0.1, 100), 0.1 * n * Math.log1p(99 * 0.09) + 0.9 * n * Math.log1p(-0.09), 1e-12);
      }),
    );
    holds("10.2: Kelly's stake p - q/(o - 1): 9.09% at a prize of $100, 9.99991% at $1,000,000, and the middle stops growing at 32%", near(kellyAtOdds(0.1, 100), 1 / 11, 1e-12) && near(kellyAtOdds(0.1, 1e6), 0.1 - 0.9 / 999999, 1e-15) && near(criticalAtOdds(0.1, 100), 0.3215, 5e-4));
    holds("10.2: the prizes of the slider", PRIZES10.join(",") === "2,3,5,11,20,50,100,1000,10000,1000000");
  }
  // 10.3: f in options and 5f in stocks are the same function of N_n
  {
    const same = [0.05, 0.2, 0.39, 0.5].every((f) => [0, 3, 7, 10].every((h) => {
      const opt = Math.pow(1 - f + 2 * f, h) * Math.pow(1 - f, 10 - h);
      const stk = Math.pow(1 + 0.2 * 5 * f, h) * Math.pow(1 - 0.2 * 5 * f, 10 - h);
      return rel(opt, stk, 1e-12);
    }));
    holds("10.3: a dollar in options becomes $2 or $0, and f in options is 5f in stocks, toss by toss", same);
    holds("10.3: the brink at p = 0.6 is about 39% in options", near(criticalAtOdds(0.6, 2), 0.38939, 5e-5));
  }
  // 10.4: the seller holds (c - 5) n - 15 N_n, and is ahead when that is above 0
  {
    const brute = (n, c, w) => {
      let s = 0;
      for (let h = 0; h <= n; h++) if ((c - 5) * n - 15 * h > 1e-9) s += pmf(n, h, w);
      return s;
    };
    const cases = [[1, 10, 0.25], [10, 10, 0.25], [100, 10, 0.25], [3, 10, 0.25], [30, 10, 0.4], [100, 10, 0.4], [300, 12, 0.4], [10, 5, 0.3], [10, 20, 0.9]];
    holds("10.4: the chance that the seller is ahead, against a sum of the binomial", cases.every(([n, c, w]) => near(sellerAhead10(n, { c, w }).p, brute(n, c, w), 1e-10)));
    holds("10.4: the seller's mean in a year is c - 5 - 15 p_wild: $1.25, -$1 and $1", near(sellerYear10({ c: 10, w: 0.25 }), 1.25, 1e-12) && near(sellerYear10({ c: 10, w: 0.4 }), -1, 1e-12) && near(sellerYear10({ c: 12, w: 0.4 }), 1, 1e-12));
    holds("10.4: the rule of the seller, 10 - |x - 100|/2, gives the third row of the insurance table", [50, 80, 100, 120, 140].map((x) => 10 - Math.abs(x - 100) / 2).join(",") === "-15,0,10,0,-10");
    const band = SPECS["10.4"].panels[0].band.f(1000, { c: 10, w: 0.25 });
    holds("10.4: at 1,000 years the band of the middle 95% lies above $0, around $1.25", band[0] > 0 && band[0] < 1.25 && band[1] > 1.25);
  }
  // 10.5: the chance that stocks are ahead of options, by a double sum over the multinomial counts
  {
    const brute = (n, P) => {
      const W = world10(P);
      return multiAhead(n, W.p, W.stocks.map((v, i) => Math.log(v / W.option[i])));
    };
    const cases = [[1, { e: 0.025, s: 0.5 }], [10, { e: 0.025, s: 0.5 }], [100, { e: 0.025, s: 0.5 }], [300, { e: 0.025, s: 0.5 }], [100, { e: 0, s: 0.5 }], [200, { e: 0.1, s: 1 }], [50, { e: 0.05, s: 0.2 }]];
    holds("10.5: the chance that stocks are ahead of options, against a double sum over the multinomial counts", cases.every(([n, P]) => near(stocksAhead10(n, P), brute(n, P), 1e-9)));
    const W = world10({ e: 0.025, s: 0.5 });
    holds("10.5: both gamblers have the mean factor 1.0125, and the growth rates 0.0063 and 0.0049", near(W.mean, 1.0125, 1e-12) && near(W.p.reduce((s, p, i) => s + p * W.option[i], 0), 1.0125, 1e-12) && near(W.muStocks, 0.006266, 5e-7) && near(W.muOption, 0.004945, 5e-7));
    holds("10.5: the same mean at every edge and stake", [0, 0.05, 0.1].every((e) => [0.1, 0.5, 1].every((s) => {
      const V = world10({ e, s });
      return near(V.mean, V.p.reduce((acc, p, i) => acc + p * V.option[i], 0), 1e-12);
    })));
    holds("10.5: stocks are ahead for 95 gamblers in 100 first at 4,168 years, about 4,200", stocksAhead10(4167, { e: 0.025, s: 0.5 }) < 0.95 && stocksAhead10(4168, { e: 0.025, s: 0.5 }) >= 0.95);
  }
  // 10.6: WILDER10, rebuilt from the days: years of 252 days, made wilder, at an edge of 4.7%
  {
    const days = gunzipSync(readFileSync(new URL("../cache/sp500-days.csv.gz", import.meta.url))).toString("utf8").trim().split("\n");
    const hd = days[0].split(",");
    const [ib, ix] = ["bill", "extra"].map((k) => hd.indexOf(k));
    const lr = days.slice(1).map((l) => {
      const r = l.split(",");
      return Math.log((1 + Number(r[ib]) + Number(r[ix])) / (1 + Number(r[ib])));
    });
    const c = [0];
    for (const v of lr) c.push(c[c.length - 1] + v);
    const years = [];
    for (let i = 252; i < lr.length; i++) years.push(Math.exp(c[i + 1] - c[i + 1 - 252]));
    holds(`10.6: ${years.length} years of 252 days`, years.length === 8264);
    const ly = years.map(Math.log);
    const mly = mean(ly);
    const my = mean(years);
    const bad = [];
    for (const row of WILDER10) {
      const t = row[0];
      const moved0 = t === 1 ? years.slice() : ly.map((v) => Math.exp(mly + t * (v - mly)));
      const mm = mean(moved0);
      const b = moved0.map((v) => (v / mm) * (t === 1 ? 1 : my));
      const bm = mean(b);
      const fair = b.map((v) => v / bm);
      const price = 100 * mean(fair.map((v) => Math.max(v - 1, 0)));
      const moved = fair.map((v) => v * 1.047);
      const call = moved.map((v) => Math.max(v - 1, 0) / 0.08);
      const lS = moved.map(Math.log);
      const lF = moved.map((v, i) => Math.log(0.95 * v + 0.05 * call[i]));
      const lO = call.map((v) => Math.log(0.8 + 0.2 * v));
      const gap = lS.map((v, i) => v - lO[i]);
      const ok = near(price, row[1], 6e-5) && near(mean(lS), row[2], 6e-7) && near(mean(lF), row[3], 6e-7) && near(mean(lO), row[4], 6e-7) && near(mean(gap), row[5], 6e-7) && near(sdOf(gap), row[6], 6e-7);
      if (!ok) bad.push(String(t));
    }
    holds(`10.6: every row of WILDER10 from the days${bad.length ? ": " + bad.slice(0, 4).join(", ") : ""}`, bad.length === 0 && WILDER10.length === 61);
    holds("10.6: at 1.47 the right price is nearly $8, and the two splits grow equally between 1.33 and 1.34", near(wildRow10(1.47)[1], 8, 0.02) && wildRow10(1.33)[5] > 0 && wildRow10(1.34)[5] < 0);
    holds("10.6: the chance that stocks are ahead is the bell curve's above -mean sqrt(n)/sd", near(stocksOverOptions10(34, 1).p, 1 - normalBelow8(-(WILDER10[0][5] * Math.sqrt(34)) / WILDER10[0][6]), 1e-6));
  }
  // 10.7: GAMES10 from the paths of the test
  {
    const test = JSON.parse(readFileSync(new URL("../cache/leaps.json", import.meta.url), "utf8")).test;
    const bad = [];
    ["1", "4", "7", "10"].forEach((g, i) => {
      const fb = test[g].believer.path.slice(1).map((v, k) => v / test[g].believer.path[k]);
      const fh = test[g].holder.path.slice(1).map((v, k) => v / test[g].holder.path[k]);
      const lead = fb.map((v, k) => Math.log(v / fh[k]));
      const row = GAMES10[i];
      const ok = fb.length === 18 && near(mean(lead), row[1], 6e-7) && near(sdOf(lead), row[2], 6e-7) && near(mean(fb.map(Math.log)), row[3], 6e-7) && near(mean(fh.map(Math.log)), row[4], 6e-7) && fb.filter((v) => v < 0.5).length === row[5];
      if (!ok) bad.push(row[0]);
    });
    holds(`10.7: GAMES10 from the paths of the four games${bad.length ? ": " + bad.join(", ") : ""}`, bad.length === 0);
    holds("10.7: after 18 years e^(18 x lead) is what really happened, $25.37 against $6.58", rel(Math.exp(18 * GAMES10[0][1]), 25.3722 / 6.58291, 1e-4));
    holds("10.7: P(N_n >= 1) = 1 - (17/18)^n, against the binomial", [18, 50, 100].every((n) => rel(deepYear10(n, 0).p, 1 - pmf(n, 0, 1 / 18), 1e-9)));
    holds("10.7: 95% sure after about 50, 334, 177 and 38 years", [50.07, 333.57, 177.29, 37.55].every((v, g) => near(sureYears10(g), v, 0.01)));
  }
}

// --- 2. the steps of each page against the tiles ------------------------------------------

// Part 11: the lays, the band and the seven bets against brute force.
{
  const rel = (a, b, t) => Math.abs(a - b) <= t * Math.max(1, Math.abs(b));
  // 11.1: a lay at oL is a back of the other side at oL/(oL - 1); no loss yet is (1 - p)^n
  holds("11.1: the lay odds of the slider, with 8 at the start", LAYS11[6] === 8 && SPECS["11.1"].params.find((q) => q.key === "li").value === 6);
  holds("11.1: Kelly's share of a lay is 1 - p oL", [[0.1, 8], [0.05, 8], [0.4, 2.25], [0.025, 8]].every(([p, oL]) => rel(kellyAtOdds(1 - p, oL / (oL - 1)), 1 - p * oL, 1e-12)));
  holds("11.1: no loss yet is (1 - p)^n", [1, 10, 100].every((n) => rel(noLossYet11(n, 0.1).p, 0.9 ** n, 1e-12)));
  holds("11.1: the chance of being ahead, against a sum of the binomial", [[10, 0.2], [10, 0.6], [100, 0.2], [100, 0.6]].every(([n, f]) => {
    const o = 8 / 7;
    let s = 0;
    for (let h = 0; h <= n; h++) if (h * Math.log1p((o - 1) * f) + (n - h) * Math.log1p(-f) > 1e-12) s += pmf(n, h, 0.9);
    return rel(SPECS["11.1"].panels[1].series[0].f(n, { p: 0.1, li: 6, f }), s, 1e-9);
  }));
  // 11.2: the two sides after the commission, and the band
  holds("11.2: the back and the lay of the exchange", BACK11 === 1.8 && LAY11 === 2);
  holds("11.2: the back pays 1 + (1 - d)(1.8 - 1), the lay 1 + (1 - d)/(2 - 1)", rel(side11({ p: 0.6, d: 0.05, side: 0 }).o, 1.76, 1e-12) && rel(side11({ p: 0.6, d: 0.05, side: 1 }).o, 1.95, 1e-12) && side11({ p: 0.6, d: 0, side: 1 }).p === 0.4);
  holds("11.2: the band is 1/2 to 1/1.8 without the commission, and (1 - d)/(2 - d) to 1/(1 + (1 - d) 0.8) with it", rel(band11(0)[0], 0.5, 1e-12) && rel(band11(0)[1], 1 / 1.8, 1e-12) && rel(band11(0.05)[0], 0.95 / 1.95, 1e-12) && rel(band11(0.05)[1], 1 / 1.76, 1e-12));
  holds("11.2: inside the band neither side has an edge, outside it one side has", [0.3, 0.45, 0.49, 0.5, 0.52, 0.55, 0.57, 0.6, 0.75].every((p) => {
    const [lo, hi] = band11(0.05);
    const back = p * 1.76 - 1, lay = (1 - p) * 1.95 - 1;
    return p > lo + 1e-9 && p < hi - 1e-9 ? back < 0 && lay < 0 : p >= hi ? back >= -1e-12 : lay >= -1e-12;
  }));
  // 11.3: the menu, Cover's split, and the chance of being ahead against the multinomial
  holds("11.3: the menu of seven bets", MENU113.length === 3 && MENU113.every((row) => row.length === 7 && row[0] === 1) && rel(MENU113[0][5], 3.6 / 2.6, 1e-12) && rel(MENU113[1][4], 2.2 / 1.2, 1e-12) && MENU113[1][5] === 0 && rel(MENU113[2][1] + MENU113[2][2], 0, 0));
  for (const d of [0.18, 0.22, 0.25, 0.28, 0.3]) {
    const M = match113(d);
    // at the best split no bet brings back more than a dollar for the dollar it takes, and the
    // bets that it holds bring back exactly one
    const kkt = (menu, split, v) => menu[0].every((_, j) => {
      const r = menu.reduce((s, row, i) => s + (M.chances[i] * row[j]) / v[i], 0);
      return r <= 1 + 1e-6 && (split[j] < 1e-4 || Math.abs(r - 1) < 1e-6);
    });
    holds(`11.3 at a draw of ${d}: Cover's split of seven bets is the best`, kkt(MENU113, M.both, M.vBoth));
    holds(`11.3 at a draw of ${d}: Cover's split of the backs is the best`, kkt(MENU113.map((row) => row.slice(0, 4)), M.backs, M.vBacks));
    holds(`11.3 at a draw of ${d}: it never backs and lays one outcome`, [0, 1, 2].every((i) => Math.min(M.both[1 + i], M.both[4 + i]) < 1e-4));
    const r = M.vBoth.map((v, i) => Math.log(v / M.vBacks[i]));
    for (const n of [1, 2, 5, 10, 30]) {
      let s = 0;
      for (let a = 0; a <= n; a++) for (let b = 0; a + b <= n; b++) {
        const c = n - a - b;
        if (a * r[0] + b * r[1] + c * r[2] > 1e-12) s += Math.exp(lgam(n) - lgam(a) - lgam(b) - lgam(c) + a * Math.log(0.5) + b * Math.log(d) + c * Math.log(0.5 - d));
      }
      holds(`11.3 at a draw of ${d}, n = ${n}: the chance of being ahead against the multinomial`, rel(bothAhead113(n, d).p, s, 1e-9));
    }
  }
  holds("11.3: the far tail keeps its digits: 1.56e-30 at 10,000 matches", rel(bothAhead113(10000, 0.22).q, 1.5598e-30, 1e-3));
  holds("11.3: the best split at a draw of 22% lays the draw with 20.8%", rel(match113(0.22).both[5], 0.208, 2e-4) && rel(match113(0.22).both[0], 0.792, 2e-4));
  holds("11.3: Cover's update keeps out a bet without an edge", coverSplit([[1, 1.8], [1, 0]], [0.5, 0.5]).every((s, j) => Math.abs(s - [1, 0][j]) < 1e-9));
  holds("11.3: and finds Kelly's stake for a coin at even money", Math.abs(coverSplit([[1, 2], [1, 0]], [0.6, 0.4])[1] - 0.2) < 1e-6);
}

const ROOT = new URL("../../../", import.meta.url);
const page = (slug) => readFileSync(new URL(`posts/${slug}/index.qmd`, ROOT), "utf8").replace(/\s+/g, " ");
const SLUG = {
  "1.1": "favorable-games-wealthy-friend",
  "1.2": "favorable-games-growth-rate",
  "1.3": "favorable-games-stake-your-edge",
  "1.4": "favorable-games-growth-beats-luck",
  "1.5": "favorable-games-the-ride",
  "2.1": "favorable-games-fractions",
  "2.2": "favorable-games-the-brink",
  "2.3": "favorable-games-one-bet-at-a-time",
  "3.1": "favorable-games-fair-against-kelly",
  "3.2": "favorable-games-big-lead",
  "3.3": "favorable-games-fatou",
  "3.4": "favorable-games-no-debt",
  "4.1": "favorable-games-martingales",
  "4.2": "favorable-games-freeze-a-lead",
  "4.3": "favorable-games-the-trader",
  "4.4": "favorable-games-ratio-settles",
  "5.1": "favorable-games-magnitude",
  "5.5": "favorable-games-shortfalls-add-up",
  "5.6": "favorable-games-the-helper",
  "5.2": "favorable-games-the-splitter",
  "5.3": "favorable-games-the-learner",
  "5.4": "favorable-games-endless-list",
  "6.1": "favorable-games-race",
  "6.2": "favorable-games-the-bill",
  "6.3": "favorable-games-the-floor",
  "6.4": "favorable-games-bet-to-the-goal",
  "6.5": "favorable-games-nearly-right",
  "7.1": "favorable-games-sawtooth",
  "7.2": "favorable-games-nearest-stone",
  "7.3": "favorable-games-the-triangles",
  "7.4": "favorable-games-kelly-catches-up",
  "7.5": "favorable-games-last-theorem",
  "8.1": "favorable-games-boosted-trees",
  "8.2": "favorable-games-log-loss",
  "8.3": "favorable-games-electricity",
  "8.4": "favorable-games-too-sure",
  "8.5": "favorable-games-check-the-chances",
  "8.6": "favorable-games-bet-half",
  "9.1": "favorable-games-sp500",
  "9.2": "favorable-games-best-stake",
  "9.3": "favorable-games-six-tosses",
  "9.4": "favorable-games-wrong-belief",
  "9.5": "favorable-games-wild-days",
  "9.6": "favorable-games-follow-the-risk",
  "9.7": "favorable-games-the-test",
  "10.1": "favorable-games-spy-leaps",
  "10.2": "favorable-games-the-ceiling",
  "10.3": "favorable-games-hidden-loan",
  "10.4": "favorable-games-how-wild",
  "10.5": "favorable-games-several-bets",
  "10.6": "favorable-games-worth-its-price",
  "10.7": "favorable-games-options-test",
  "11.1": "favorable-games-sell-a-bet",
  "11.2": "favorable-games-the-band",
  "11.3": "favorable-games-both-sides",
};

// [page, n, settings, tile, what the tile reads, what the page says]
const STEPS = [
  ["1.1", 100, { p: 0.6, f: 1 }, 0, "×8.3 × 10⁷", "to $8.3 \\times 10^7$ after 100 tosses"],
  ["1.1", 1, { p: 0.6, f: 1 }, 2, "0.60", "0.60 after one toss"],
  ["1.1", 2, { p: 0.6, f: 1 }, 2, "0.36", "0.36 after two"],
  ["1.1", 100, { p: 0.6, f: 1 }, 2, "6.5 × 10⁻²³", "and $6.5 \\times 10^{-23}$ after 100"],
  ["1.1", 1, { p: 0.6, f: 1 }, 1, "×2.00", "holds \\$2 after one toss"],
  ["1.1", 2, { p: 0.6, f: 1 }, 1, "0", "nothing from the second toss on"],
  ["1.1", 100, { p: 0.6, f: 0.1 }, 0, "×7.24", "The mean is ×7.24"],
  ["1.1", 100, { p: 0.6, f: 0.1 }, 1, "×4.50", "the gambler in the middle ×4.50"],
  ["1.1", 10000, { p: 0.6, f: 0.1 }, 0, "×1.0 × 10⁸⁶", "The mean is $1.0 \\times 10^{86}$"],
  ["1.1", 10000, { p: 0.6, f: 0.1 }, 1, "×2.1 × 10⁶⁵", "the middle $2.1 \\times 10^{65}$"],
  ["1.1", 10000, { p: 0.6, f: 0.1 }, 3, "5.7 × 10⁻⁷", "has fallen to $5.7 \\times 10^{-7}$"],
  ["1.1", 100, { p: 0.6, f: 0.4 }, 0, "×2,200", "to ×2,200 after 100 tosses"],
  ["1.1", 100, { p: 0.6, f: 0.4 }, 1, "×0.783", "×0.783 after 100 tosses"],
  ["1.1", 1000, { p: 0.6, f: 0.4 }, 1, "×0.0866", "×0.0866 after 1,000"],
  ["1.1", 100, { p: 0.6, f: 0.4 }, 2, "0.46", "go from 0.46 to 0.28"],
  ["1.1", 10000, { p: 0.6, f: 0.4 }, 2, "0.28", "go from 0.46 to 0.28"],
  ["1.1", 10000, { p: 0.6, f: 0.38 }, 1, "×6.9 × 10⁸", "drops from $6.9 \\times 10^8$ to ×0.256"],
  ["1.1", 10000, { p: 0.6, f: 0.39 }, 1, "×0.256", "drops from $6.9 \\times 10^8$ to ×0.256"],
  ["1.2", 100, { p: 0.6, f: 0.1 }, 0, "+0.0150", "close in on the solid line at 0.0150"],
  ["1.2", 100, { p: 0.6, f: 0.1 }, 1, "0.24", "The chance tile reads 0.24 at 100 tosses"],
  ["1.2", 1000, { p: 0.6, f: 0.1 }, 1, "0.50", "0.50 at 1,000 and 0.96 at 10,000"],
  ["1.2", 10000, { p: 0.6, f: 0.1 }, 1, "0.96", "0.50 at 1,000 and 0.96 at 10,000"],
  ["1.2", 100, { p: 0.6, f: 0.4 }, 0, "−0.0024", "The growth rate is −0.0024"],
  ["1.2", 100, { p: 0.5, f: 0.1 }, 0, "−0.0050", "The growth rate is −0.0050"],
  ["1.3", 100, { p: 0.6, f: 0.1 }, 0, "×1.66", "is ×1.66 after 100 tosses"],
  ["1.3", 1000, { p: 0.6, f: 0.1 }, 0, "×163", "×163 after 1,000"],
  ["1.3", 10000, { p: 0.6, f: 0.1 }, 0, "×1.3 × 10²²", "and $1.3 \\times 10^{22}$ after 10,000"],
  ["1.3", 100, { p: 0.6, f: 0.1 }, 1, "0.70", "climbs from 0.70 to 0.94"],
  ["1.3", 1000, { p: 0.6, f: 0.1 }, 1, "0.94", "climbs from 0.70 to 0.94"],
  ["1.3", 10000, { p: 0.6, f: 0.1 }, 1, "1 − 2.1 × 10⁻⁷", "then to 1 less $2.1 \\times 10^{-7}$"],
  ["1.3", 100, { p: 0.6, f: 0.4 }, 1, "0.87", "Kelly is ahead of you with chance 0.87"],
  ["1.3", 1000, { p: 0.6, f: 0.4 }, 1, "1 − 4.1 × 10⁻⁴", "misses 1 by $4.1 \\times 10^{-4}$"],
  ["1.3", 100, { p: 0.6, f: 0.2 }, 0, "×1.00", "The lead stays at ×1.00"],
  ["1.3", 100, { p: 0.6, f: 0.2 }, 1, "0", "the chance that Kelly is ahead of you is 0"],
  ["1.3", 10000, { p: 0.6, f: 0.38 }, 2, "0.70", "reads 0.70, 0.49 and 0.28"],
  ["1.3", 10000, { p: 0.6, f: 0.39 }, 2, "0.49", "reads 0.70, 0.49 and 0.28"],
  ["1.3", 10000, { p: 0.6, f: 0.4 }, 2, "0.28", "reads 0.70, 0.49 and 0.28"],
  ["1.4", 10, { p: 0.6, f: 0.2 }, 1, "3.12", "it is 3.12 after 10 tosses"],
  ["1.4", 500, { p: 0.6, f: 0.2 }, 1, "0.44", "0.44 after 500 and 0.10 after 10,000"],
  ["1.4", 10000, { p: 0.6, f: 0.2 }, 1, "0.10", "0.44 after 500 and 0.10 after 10,000"],
  ["1.4", 100, { p: 0.6, f: 0.2 }, 0, "97 tosses", "Luck and growth are level after 97 tosses"],
  ["1.4", 10, { p: 0.6, f: 0.2 }, 2, "0.37", "The chance of being behind falls from 0.37 after 10 tosses to 0.18 after 100 and 0.013 after 500."],
  ["1.4", 100, { p: 0.6, f: 0.2 }, 2, "0.18", "The chance of being behind falls from 0.37 after 10 tosses to 0.18 after 100 and 0.013 after 500."],
  ["1.4", 500, { p: 0.6, f: 0.2 }, 2, "0.013", "The chance of being behind falls from 0.37 after 10 tosses to 0.18 after 100 and 0.013 after 500."],
  ["1.4", 1000, { p: 0.6, f: 0.2 }, 2, "7.4 × 10⁻⁴", "After 1,000 tosses it is 0.00074"],
  ["1.4", 10000, { p: 0.6, f: 0.2 }, 2, "3.6 × 10⁻²⁴", "after 10,000 it is $3.6 \\times 10^{-24}$"],
  ["1.4", 1000, { p: 0.6, f: 0.1 }, 0, "43 tosses", "Growth and luck are level after 43 tosses at 10%, and only after 423 at 30%."],
  ["1.4", 1000, { p: 0.6, f: 0.3 }, 0, "423 tosses", "Growth and luck are level after 43 tosses at 10%, and only after 423 at 30%."],
  ["1.4", 1000, { p: 0.6, f: 0.1 }, 2, "9.2 × 10⁻⁷", "The chance of being behind is $9.2 \\times 10^{-7}$ at 10%, and 0.065 at 30%."],
  ["1.4", 1000, { p: 0.6, f: 0.3 }, 2, "0.065", "The chance of being behind is $9.2 \\times 10^{-7}$ at 10%, and 0.065 at 30%."],
  ["1.4", 100, { p: 0.51, f: 0.02 }, 0, "9,997 tosses", "Growth and luck are level only after 9,997 tosses."],
  ["1.4", 10000, { p: 0.51, f: 0.02 }, 2, "0.16", "The chance of being behind is still 0.16, about one gambler in six"],
  ["1.4", 1000, { p: 0.6, f: 0.4 }, 2, "0.56", "it is 0.56 after 1,000 tosses and 0.72 after 10,000"],
  ["1.4", 10000, { p: 0.6, f: 0.4 }, 2, "0.72", "it is 0.56 after 1,000 tosses and 0.72 after 10,000"],
  ["1.5", 10, { p: 0.6, f: 0.2, x: 0.5 }, 0, "0.15", "rises from 0.15 to 0.42 after 100 tosses, and then levels off at 0.46."],
  ["1.5", 100, { p: 0.6, f: 0.2, x: 0.5 }, 0, "0.42", "rises from 0.15 to 0.42 after 100 tosses, and then levels off at 0.46."],
  ["1.5", 1000, { p: 0.6, f: 0.2, x: 0.5 }, 0, "0.46", "rises from 0.15 to 0.42 after 100 tosses, and then levels off at 0.46."],
  ["1.5", 10000, { p: 0.6, f: 0.2, x: 0.5 }, 0, "0.46", "rises from 0.15 to 0.42 after 100 tosses, and then levels off at 0.46."],
  ["1.5", 10, { p: 0.6, f: 0.2, x: 0.5 }, 1, "0.27", "The chance of a fall to half of the most held is 0.27 after 10 tosses, and 0.99 after 100."],
  ["1.5", 100, { p: 0.6, f: 0.2, x: 0.5 }, 1, "0.99", "The chance of a fall to half of the most held is 0.27 after 10 tosses, and 0.99 after 100."],
  ["1.5", 10000, { p: 0.6, f: 0.1, x: 0.5 }, 0, "0.10", "Now the first chance levels off at 0.10."],
  ["1.5", 100, { p: 0.6, f: 0.1, x: 0.5 }, 1, "0.43", "it is 0.43 after 100 tosses, 0.96 after 500, and 0.9983 after 1,000."],
  ["1.5", 500, { p: 0.6, f: 0.1, x: 0.5 }, 1, "0.96", "it is 0.43 after 100 tosses, 0.96 after 500, and 0.9983 after 1,000."],
  ["1.5", 1000, { p: 0.6, f: 0.1, x: 0.5 }, 1, "0.9983", "it is 0.43 after 100 tosses, 0.96 after 500, and 0.9983 after 1,000."],
  ["1.5", 1000, { p: 0.6, f: 0.4, x: 0.5 }, 0, "0.96", "At a stake of 40% it is 0.96 after 1,000 tosses."],
  ["1.5", 10000, { p: 0.7, f: 0.4, x: 0.25 }, 0, "0.20", "The exact chances are 0.20 and 0.0093."],
  ["1.5", 10000, { p: 0.7, f: 0.2, x: 0.25 }, 0, "0.0093", "The exact chances are 0.20 and 0.0093."],
  ["2.1", 100, { p: 0.4, o: 3, f: 0.1 }, 2, "36.6%", "You need 36.6% wins to end ahead"],
  ["2.1", 100, { p: 0.4, o: 3, f: 0.1 }, 3, "×2.64", "The gambler in the middle holds ×2.64, and the chance of ending ahead is 0.76"],
  ["2.1", 100, { p: 0.4, o: 3, f: 0.1 }, 4, "0.76", "The gambler in the middle holds ×2.64, and the chance of ending ahead is 0.76"],
  ["2.1", 1000, { p: 0.4, o: 3, f: 0.1 }, 4, "0.99", "After 100 bets it is 0.76, and after 1,000 bets it is 0.99"],
  ["2.1", 10000, { p: 0.4, o: 3, f: 0.1 }, 5, "5.3 × 10⁻¹³", "it is 0.24, 0.011 and $5.3 \\times 10^{-13}$"],
  ["2.1", 100, { p: 0.4, o: 3, f: 0.2 }, 2, "39.9%", "You need 39.9% wins"],
  ["2.1", 100, { p: 0.4, o: 3, f: 0.2 }, 3, "×1.07", "The gambler in the middle holds ×1.07 after 100 bets and ×2.02 after 1,000"],
  ["2.1", 1000, { p: 0.4, o: 3, f: 0.2 }, 3, "×2.02", "The gambler in the middle holds ×1.07 after 100 bets and ×2.02 after 1,000"],
  ["2.1", 100, { p: 0.4, o: 3, f: 0.2 }, 4, "0.54", "the chance of ending ahead is 0.54 at both"],
  ["2.1", 1000, { p: 0.4, o: 3, f: 0.2 }, 4, "0.54", "the chance of ending ahead is 0.54 at both"],
  ["2.1", 10000, { p: 0.4, o: 3, f: 0.2 }, 4, "0.60", "After 10,000 bets it is 0.60"],
  ["2.1", 100, { p: 0.6, o: 2, f: 0.2 }, 0, "+0.20", "The edge is the same, +0.20. After 100 bets"],
  ["2.1", 100, { p: 0.6, o: 2, f: 0.2 }, 3, "×7.49", "After 100 bets the gambler in the middle holds ×7.49"],
  ["2.1", 100, { p: 0.2, o: 6, f: 0.04 }, 0, "+0.20", "The edge is +0.20 once more"],
  ["2.1", 100, { p: 0.2, o: 6, f: 0.04 }, 1, "4%", "$p = 0.20$, odds 6.0, stake 4%"],
  ["2.1", 100, { p: 0.2, o: 6, f: 0.04 }, 3, "×1.46", "holds only ×1.46 after 100 bets, and ×45.0 after 1,000"],
  ["2.1", 1000, { p: 0.2, o: 6, f: 0.04 }, 3, "×45.0", "holds only ×1.46 after 100 bets, and ×45.0 after 1,000"],
  // 2.2
  ["2.2", 100, { p: 0.6, o: 2, m: 2 }, 0, "40%", "Your stake is 40%, and the brink is 38.9%, 1.95 times the best stake"],
  ["2.2", 100, { p: 0.6, o: 2, m: 2 }, 1, "38.9%", "Your stake is 40%, and the brink is 38.9%, 1.95 times the best stake"],
  ["2.2", 100, { p: 0.6, o: 2, m: 2 }, 2, "0.0800", "The gain is 0.0800 and the drag 0.0824, so the growth rate is −0.0024"],
  ["2.2", 100, { p: 0.6, o: 2, m: 2 }, 3, "0.0824", "The gain is 0.0800 and the drag 0.0824, so the growth rate is −0.0024"],
  ["2.2", 100, { p: 0.6, o: 2, m: 2 }, 4, "×0.783", "The gambler in the middle holds ×0.783, and the chance of ending ahead is 0.46"],
  ["2.2", 100, { p: 0.6, o: 2, m: 2 }, 5, "0.46", "The gambler in the middle holds ×0.783, and the chance of ending ahead is 0.46"],
  ["2.2", 10000, { p: 0.6, o: 2, m: 2 }, 4, "×2.4 × 10⁻¹¹", "the gambler in the middle holds $2.4 \\times 10^{-11}$, and the chance has fallen to 0.28"],
  ["2.2", 10000, { p: 0.6, o: 2, m: 2 }, 5, "0.28", "the gambler in the middle holds $2.4 \\times 10^{-11}$, and the chance has fallen to 0.28"],
  ["2.2", 100, { p: 0.6, o: 2, m: 1 }, 2, "0.0400", "the gain is 0.0400 and the drag 0.0199"],
  ["2.2", 100, { p: 0.6, o: 2, m: 1 }, 3, "0.0199", "the gain is 0.0400 and the drag 0.0199"],
  ["2.2", 100, { p: 0.6, o: 2, m: 1 }, 4, "×7.49", "After 100 bets the gambler in the middle holds ×7.49, and the chance of ending ahead is 0.82"],
  ["2.2", 100, { p: 0.6, o: 2, m: 1 }, 5, "0.82", "After 100 bets the gambler in the middle holds ×7.49, and the chance of ending ahead is 0.82"],
  ["2.2", 10000, { p: 0.6, o: 2, m: 1.9 }, 0, "38%", "At 1.90 your stake is 38%, the growth rate is +0.0020"],
  ["2.2", 10000, { p: 0.6, o: 2, m: 1.9 }, 4, "×6.9 × 10⁸", "the gambler in the middle holds $6.9 \\times 10^8$"],
  ["2.2", 10000, { p: 0.6, o: 2, m: 1.95 }, 0, "39%", "At 1.95 your stake is 39%, the growth rate is −0.0001, and they hold ×0.256"],
  ["2.2", 10000, { p: 0.6, o: 2, m: 1.95 }, 4, "×0.256", "At 1.95 your stake is 39%, the growth rate is −0.0001, and they hold ×0.256"],
  ["2.2", 100, { p: 0.4, o: 3, m: 2 }, 4, "×1.07", "×1.07 after 100 bets and ×1,127 after 10,000"],
  ["2.2", 10000, { p: 0.4, o: 3, m: 2 }, 4, "×1,127", "×1.07 after 100 bets and ×1,127 after 10,000"],
  // 2.3
  ["2.3", 200, { p1: 0.6, f1: 0.2, p2: 0.45, f2: 0 }, 0, "+0.01007", "The growth rate is +0.01007, the average of +0.02014 and 0"],
  ["2.3", 200, { p1: 0.6, f1: 0.2, p2: 0.45, f2: 0 }, 3, "×7.49", "The gambler in the middle holds ×7.49, and the chance of ending ahead is 0.82"],
  ["2.3", 200, { p1: 0.6, f1: 0.2, p2: 0.45, f2: 0 }, 4, "0.82", "The gambler in the middle holds ×7.49, and the chance of ending ahead is 0.82"],
  ["2.3", 200, { p1: 0.6, f1: 0.05, p2: 0.45, f2: 0.05 }, 0, "+0.00125", "The growth rate is +0.00125, the average of +0.00876 and −0.00626"],
  ["2.3", 200, { p1: 0.6, f1: 0.05, p2: 0.45, f2: 0.05 }, 3, "×1.28", "The gambler in the middle holds ×1.28, and the chance of ending ahead is 0.64"],
  ["2.3", 200, { p1: 0.6, f1: 0.05, p2: 0.45, f2: 0.05 }, 4, "0.64", "The gambler in the middle holds ×1.28, and the chance of ending ahead is 0.64"],
  ["2.3", 10000, { p1: 0.6, f1: 0.05, p2: 0.45, f2: 0.05 }, 4, "0.9941", "Slide $n$ to 10,000, and it is 0.9941"],
  ["2.3", 1000, { p1: 0.6, f1: 0.05, p2: 0.45, f2: 0.05 }, 4, "0.79", "It is 0.64 after 200 tosses, 0.79 after 1,000 and 0.9941 after 10,000"],
  ["2.3", 200, { p1: 0.6, f1: 0.2, p2: 0.45, f2: 0.2 }, 0, "−0.01027", "The growth rate is −0.01027"],
  ["2.3", 200, { p1: 0.6, f1: 0.2, p2: 0.45, f2: 0.2 }, 2, "×6.70", "The mean has grown to ×6.70, but the gambler in the middle holds ×0.128"],
  ["2.3", 200, { p1: 0.6, f1: 0.2, p2: 0.45, f2: 0.2 }, 3, "×0.128", "The mean has grown to ×6.70, but the gambler in the middle holds ×0.128"],
  ["2.3", 200, { p1: 0.6, f1: 0.2, p2: 0.45, f2: 0.2 }, 4, "0.22", "and the chance of ending ahead is 0.22"],
  ["2.3", 1000, { p1: 0.6, f1: 0.2, p2: 0.45, f2: 0.2 }, 4, "0.051", "0.22 after 200 tosses, 0.051 after 1,000"],
  ["2.3", 10000, { p1: 0.6, f1: 0.2, p2: 0.45, f2: 0.2 }, 4, "1.4 × 10⁻⁷", "and $1.4 \\times 10^{-7}$ after 10,000"],
  ["2.3", 200, { p1: 0.6, f1: 0.2, p2: 0.6, f2: 0.45 }, 0, "+0.00197", "The growth rate is +0.00197, the average of +0.02014 and −0.01620"],
  ["2.3", 200, { p1: 0.6, f1: 0.2, p2: 0.6, f2: 0.45 }, 4, "0.53", "The chance of ending ahead is 0.53 after 200 tosses and only 0.71 after 10,000"],
  ["2.3", 10000, { p1: 0.6, f1: 0.2, p2: 0.6, f2: 0.45 }, 4, "0.71", "The chance of ending ahead is 0.53 after 200 tosses and only 0.71 after 10,000"],
  ["3.1", 100, { p: 0.6, f: 0.5 }, 0, "×273", "Your mean is ×273 Kelly's mean, the mean of your ratio is 1, and the gambler in the middle holds ×0.00446 Kelly's money"],
  ["3.1", 100, { p: 0.6, f: 0.5 }, 1, "1", "Your mean is ×273 Kelly's mean, the mean of your ratio is 1, and the gambler in the middle holds ×0.00446 Kelly's money"],
  ["3.1", 100, { p: 0.6, f: 0.5 }, 3, "×0.00446", "Your mean is ×273 Kelly's mean, the mean of your ratio is 1, and the gambler in the middle holds ×0.00446 Kelly's money"],
  ["3.1", 1000, { p: 0.6, f: 0.5 }, 0, "×2.3 × 10²⁴", "Your mean is now $2.3 \\times 10^{24}$ times Kelly's"],
  ["3.1", 1000, { p: 0.6, f: 0.5 }, 3, "×3.1 × 10⁻²⁴", "holds $3.1 \\times 10^{-24}$ times as much as Kelly"],
  ["3.1", 100, { p: 0.6, f: 0.1 }, 0, "×0.143", "Your mean is ×0.143 Kelly's mean, but the gambler in the middle holds ×0.601 Kelly's money"],
  ["3.1", 100, { p: 0.6, f: 0.1 }, 3, "×0.601", "Your mean is ×0.143 Kelly's mean, but the gambler in the middle holds ×0.601 Kelly's money"],
  ["3.2", 100, { p: 0.6, f: 0.5, r: 10 }, 0, "0.1", "The bound is 0.1, and the chance is 0.0084"],
  ["3.2", 100, { p: 0.6, f: 0.5, r: 10 }, 1, "0.0084", "The bound is 0.1, and the chance is 0.0084"],
  ["3.2", 100, { p: 0.6, f: 0.5, r: 10 }, 2, "0.023 at n = 29", "The most it ever gets is 0.023, after 29 tosses"],
  ["3.2", 1000, { p: 0.6, f: 0.5, r: 10 }, 1, "4.8 × 10⁻⁸", "The chance is $4.8 \\times 10^{-8}$"],
  ["3.2", 5, { p: 0.6, f: 1, r: 10 }, 1, "0.078", "The chance is 0.078, which is $0.6^5$, and it is also the most it ever gets"],
  ["3.2", 5, { p: 0.6, f: 1, r: 10 }, 2, "0.078 at n = 5", "The chance is 0.078, which is $0.6^5$, and it is also the most it ever gets"],
  ["3.2", 100, { p: 0.6, f: 0.5, r: 2 }, 2, "0.17 at n = 13", "The most that the chance ever gets is 0.17, after 13 tosses. The bound is 0.5"],
  ["3.2", 100, { p: 0.6, f: 0.5, r: 2 }, 0, "0.5", "The most that the chance ever gets is 0.17, after 13 tosses. The bound is 0.5"],
  ["3.3", 100, { p: 0.6, f: 0.5 }, 1, "67.8%", "To be level with Kelly you need 67.8% heads"],
  ["3.3", 100, { p: 0.6, f: 0.5 }, 4, "0.062", "A share of 0.062 of the crowd is at or above Kelly, and they hold 0.96 of the mean"],
  ["3.3", 100, { p: 0.6, f: 0.5 }, 5, "0.96", "A share of 0.062 of the crowd is at or above Kelly, and they hold 0.96 of the mean"],
  ["3.3", 1000, { p: 0.6, f: 0.5 }, 4, "1.4 × 10⁻⁷", "now $1.4 \\times 10^{-7}$ of the crowd holds $1 - 1.9 \\times 10^{-7}$ of the mean"],
  ["3.3", 1000, { p: 0.6, f: 0.5 }, 5, "1 − 1.9 × 10⁻⁷", "now $1.4 \\times 10^{-7}$ of the crowd holds $1 - 1.9 \\times 10^{-7}$ of the mean"],
  ["3.3", 10, { p: 0.6, f: 0.2 }, 4, "1", "the share of the crowd at or above Kelly is 1, and so is their part of the mean"],
  ["3.3", 10, { p: 0.6, f: 0.2 }, 5, "1", "the share of the crowd at or above Kelly is 1, and so is their part of the mean"],
  ["3.3", 1000, { p: 0.6, f: 0.3 }, 1, "62.5%", "Now you need 62.5% heads, and the mean sits at 65%"],
  ["3.3", 1000, { p: 0.6, f: 0.3 }, 4, "0.049", "0.049 of the crowd holds 0.95 of the mean"],
  ["3.3", 1000, { p: 0.6, f: 0.3 }, 5, "0.95", "0.049 of the crowd holds 0.95 of the mean"],
  ["3.3", 10000, { p: 0.6, f: 0.3 }, 4, "1.2 × 10⁻⁷", "At 10,000 tosses it is $1.2 \\times 10^{-7}$ of the crowd"],
  ["3.4", 10, { p: 0.5 }, 0, "9.8 × 10⁻⁴", "The chance of still losing is $9.8 \\times 10^{-4}$, one in 1,024, and each of those gamblers owes \\$1,023"],
  ["3.4", 10, { p: 0.5 }, 1, "$1,023", "The chance of still losing is $9.8 \\times 10^{-4}$, one in 1,024, and each of those gamblers owes \\$1,023"],
  ["3.4", 10, { p: 0.5 }, 3, "$1.00", "the debts come to \\$1.00, the same as the winnings, so the mean is \\$0"],
  ["3.4", 10, { p: 0.5 }, 2, "$0", "the debts come to \\$1.00, the same as the winnings, so the mean is \\$0"],
  ["3.4", 100, { p: 0.45 }, 0, "1.1 × 10⁻²⁶", "The chance of still losing is $1.1 \\times 10^{-26}$"],
  ["3.4", 100, { p: 0.45 }, 3, "$13,781", "come to \\$13,781, and the mean is −\\$13,780"],
  ["3.4", 100, { p: 0.45 }, 2, "−$13,780", "come to \\$13,781, and the mean is −\\$13,780"],
  ["3.4", 10, { p: 0.6 }, 3, "$0.11", "shared over the crowd they come to \\$0.11, and the mean is \\$0.89"],
  ["3.4", 10, { p: 0.6 }, 2, "$0.89", "shared over the crowd they come to \\$0.11, and the mean is \\$0.89"],
  // Part 4.1: the quitter
  ...[
    [0, "0.92"],
    [1, "$0"],
    [2, "$11.56"],
  ].map(([k, v]) => ["4.1", 100, { p: 0.5 }, k, v, "At 100 tosses the chance of quitting \\$1 ahead is 0.92, the mean of the winnings is \\$0, and those who are not ahead have lost \\$11.56 on average."]),
  ...[
    [0, "0.9920"],
    [1, "$0"],
    [2, "$124"],
  ].map(([k, v]) => ["4.1", 10000, { p: 0.5 }, k, v, "At 10,000 tosses it is 0.9920, \\$0 and \\$124."]),
  ["4.1", 10000, { p: 0.45 }, 0, "0.82", "The chance is 0.82, and it stays there: the other 18% never get ahead"],
  ["4.1", 1000, { p: 0.45 }, 0, "0.82", "The chance is 0.82, and it stays there: the other 18% never get ahead"],
  ["4.1", 10000, { p: 0.45 }, 1, "−$183", "The mean is $-\\$183$ after 10,000 tosses."],
  ["4.1", 100, { p: 0.55 }, 0, "0.98", "The chance is 0.98, and the mean is \\$0.84."],
  ["4.1", 100, { p: 0.55 }, 1, "$0.84", "The chance is 0.98, and the mean is \\$0.84."],
  // Part 4.2: a lead at some time
  ...[
    [0, "0.5"],
    [1, "0.04"],
    [2, "0.42"],
  ].map(([k, v]) => ["4.2", 100, { p: 0.6, f: 0.5, r: 2 }, k, v, "The bound is 0.5. Right after toss 100 the chance is 0.04, and at some time it is 0.42."]),
  ["4.2", 1000, { p: 0.6, f: 0.5, r: 2 }, 1, "1.0 × 10⁻⁷", "Right after the last toss the chance is only $1.0 \\times 10^{-7}$. At some time it is 0.43, and it is still 0.43 in 10,000 tosses."],
  ["4.2", 1000, { p: 0.6, f: 0.5, r: 2 }, 2, "0.43", "Right after the last toss the chance is only $1.0 \\times 10^{-7}$. At some time it is 0.43, and it is still 0.43 in 10,000 tosses."],
  ["4.2", 1000, { p: 0.6, f: 0.5, r: 2 }, 3, "0.43", "Right after the last toss the chance is only $1.0 \\times 10^{-7}$. At some time it is 0.43, and it is still 0.43 in 10,000 tosses."],
  ["4.2", 100, { p: 0.6, f: 0.5, r: 10 }, 0, "0.1", "The bound is 0.1, so the ceiling is close to what this gambler gets."],
  ["4.2", 100, { p: 0.6, f: 0.5, r: 10 }, 1, "0.0084", "Right after toss 100 the chance is 0.0084, the number that you know from the lab"],
  ["4.2", 100, { p: 0.6, f: 0.5, r: 10 }, 2, "0.082", "At some time it is 0.082, and in 10,000 tosses it is 0.09."],
  ["4.2", 100, { p: 0.6, f: 0.5, r: 10 }, 3, "0.09", "At some time it is 0.082, and in 10,000 tosses it is 0.09."],
  // Part 4.3: the climbs
  ...[
    [0, "0.36"],
    [1, "0.11"],
    [2, "0.029"],
  ].map(([k, v]) => ["4.3", 100, { p: 0.6, f: 0.5, a: 0.5 }, k, v, "The chance of 1 climb or more is 0.36, of 2 or more 0.11, and of 3 or more 0.029."]),
  ...[
    [0, "0.38"],
    [1, "0.14"],
    [2, "0.053"],
  ].map(([k, v]) => ["4.3", 10000, { p: 0.6, f: 0.5, a: 0.5 }, k, v, "Slide $n$ to 10,000: 0.38, 0.14 and 0.053"]),
  ...[
    [0, "0.46"],
    [1, "0.21"],
    [2, "0.096"],
  ].map(([k, v]) => ["4.3", 10000, { p: 0.6, f: 0.3, a: 0.5 }, k, v, "At 10,000 tosses the chances are 0.46, 0.21 and 0.096"]),
  ...[
    [0, "0.13"],
    [1, "0.0024"],
    [2, "4.3 × 10⁻⁶"],
  ].map(([k, v]) => ["4.3", 100, { p: 0.6, f: 0.3, a: 0.5 }, k, v, "Slide $n$ to 100: 0.13, 0.0024 and $4.3 \\times 10^{-6}$."]),
  ...[
    [0, "0.59"],
    [1, "0.36"],
    [2, "0.21"],
  ].map(([k, v]) => ["4.3", 10000, { p: 0.6, f: 0.5, a: 0.8 }, k, v, "The bounds are now 0.8, 0.64 and 0.512, and the chances are 0.59, 0.36 and 0.21."]),
  // Part 4.4: the ratio settles
  ["4.4", 500, { p: 0.6, f: 0.5, k: 3 }, 0, "0.0033", "The chance of $\\varepsilon$ or more right after toss 500 is 0.0033, and the chance of $\\varepsilon$ or more ever again is at most 0.006."],
  ["4.4", 500, { p: 0.6, f: 0.5, k: 3 }, 1, "0.006", "The chance of $\\varepsilon$ or more right after toss 500 is 0.0033, and the chance of $\\varepsilon$ or more ever again is at most 0.006."],
  ["4.4", 100, { p: 0.6, f: 0.5, k: 3 }, 0, "0.70", "The two chances are 0.70 and 0.76."],
  ["4.4", 100, { p: 0.6, f: 0.5, k: 3 }, 1, "0.76", "The two chances are 0.70 and 0.76."],
  ["4.4", 5000, { p: 0.6, f: 0.1, k: 3 }, 0, "0.0046", "The chances are 0.0046 and 0.0073."],
  ["4.4", 5000, { p: 0.6, f: 0.1, k: 3 }, 1, "0.0073", "The chances are 0.0046 and 0.0073."],
  ["4.4", 5000, { p: 0.6, f: 0.1, k: 3 }, 2, "−0.0051", "The log of the ratio falls by 0.0051 a toss on average, about a tenth of the 0.0541 at a stake of 50%"],
  ["4.4", 500, { p: 0.6, f: 0.5, k: 3 }, 2, "−0.0541", "The log of the ratio falls by 0.0051 a toss on average, about a tenth of the 0.0541 at a stake of 50%"],
  // Part 5
  ["5.1", 1000, { p: 0.6, f: 0.3 }, 0, "10", "The sitter-out has missed 10 tosses, then 20. You are 268 tosses behind, then 267,534."],
  ["5.1", 1000000, { p: 0.6, f: 0.3 }, 0, "20", "The sitter-out has missed 10 tosses, then 20. You are 268 tosses behind, then 267,534."],
  ["5.1", 1000, { p: 0.6, f: 0.3 }, 4, "268", "The sitter-out has missed 10 tosses, then 20. You are 268 tosses behind, then 267,534."],
  ["5.1", 1000000, { p: 0.6, f: 0.3 }, 4, "267,534", "The sitter-out has missed 10 tosses, then 20. You are 268 tosses behind, then 267,534."],
  ["5.1", 1000, { p: 0.6, f: 0.21 }, 4, "2.6", "Now you are only 2.6 tosses behind, and a little luck can hide that. Your chance of being ahead of Kelly is 0.44. After 10,000 tosses it is still 0.30."],
  ["5.1", 1000, { p: 0.6, f: 0.21 }, 5, "0.44", "Now you are only 2.6 tosses behind, and a little luck can hide that. Your chance of being ahead of Kelly is 0.44. After 10,000 tosses it is still 0.30."],
  ["5.1", 10000, { p: 0.6, f: 0.21 }, 5, "0.30", "Now you are only 2.6 tosses behind, and a little luck can hide that. Your chance of being ahead of Kelly is 0.44. After 10,000 tosses it is still 0.30."],
  ["5.1", 1000000, { p: 0.6, f: 0.21 }, 4, "2,594", "After a million tosses you are 2,594 tosses behind, and the chance is $1.6 \\times 10^{-7}$."],
  ["5.1", 1000000, { p: 0.6, f: 0.21 }, 5, "1.6 × 10⁻⁷", "After a million tosses you are 2,594 tosses behind, and the chance is $1.6 \\times 10^{-7}$."],
  ["5.1", 1000, { p: 0.6, f: 0.38 }, 4, "899", "At 38% you are 899 behind, and at 39% you are 1,007 behind."],
  ["5.1", 1000, { p: 0.6, f: 0.39 }, 4, "1,007", "At 38% you are 899 behind, and at 39% you are 1,007 behind."],
  ["5.1", 1000, { p: 0.6, f: 0.3 }, 1, "1.22", "After 1,000 tosses that is 6 heads among 10 misses, and the typical gap is $1.2^6 \\times 0.8^4 = 1.22$."],
  ["5.1", 1000000, { p: 0.6, f: 0.3 }, 1, "1.50", "After a million tosses it is 12 heads among 20, and the typical gap is $1.2^{12} \\times 0.8^8 = 1.50$."],
  ["5.1", 10000, { p: 0.6, f: 0.3 }, 1, "1.13", "Then the typical gap is 1.13."],
  ["5.1", 1000, { p: 0.6, f: 0.3 }, 3, "219", "| 219 after 1,000 tosses at 30% | grows without limit |"],

  ["5.2", 10, { p: 0.6, p2: 0.4 }, 0, "1.385", "The typical gap goes from 1.385 to 1.999, and then to $2 - 1.2 \\times 10^{-35}$: as close to 2 as you like, and never 2."],
  ["5.2", 100, { p: 0.6, p2: 0.4 }, 0, "1.999", "The typical gap goes from 1.385 to 1.999, and then to $2 - 1.2 \\times 10^{-35}$: as close to 2 as you like, and never 2."],
  ["5.2", 1000, { p: 0.6, p2: 0.4 }, 0, "2 − 1.2 × 10⁻³⁵", "The typical gap goes from 1.385 to 1.999, and then to $2 - 1.2 \\times 10^{-35}$: as close to 2 as you like, and never 2."],
  ["5.2", 10, { p: 0.6, p2: 0.4 }, 3, "0.37", "The chance that you are level with Kelly or ahead falls from 0.37 to 0.027, and then to $1.0 \\times 10^{-10}$."],
  ["5.2", 100, { p: 0.6, p2: 0.4 }, 3, "0.027", "The chance that you are level with Kelly or ahead falls from 0.37 to 0.027, and then to $1.0 \\times 10^{-10}$."],
  ["5.2", 1000, { p: 0.6, p2: 0.4 }, 3, "1.0 × 10⁻¹⁰", "The chance that you are level with Kelly or ahead falls from 0.37 to 0.027, and then to $1.0 \\times 10^{-10}$."],
  ["5.2", 1000, { p: 0.6, p2: 0.4 }, 1, "34", "So you are never more than about 34 tosses behind Kelly, whether you play a hundred tosses or a million."],
  ["5.2", 100, { p: 0.6, p2: 0.4 }, 2, "19.99% on heads", "After 100 tosses they are typically twenty ahead, and then your stake is 19.99%."],
  ["5.2", 100, { p: 0.6, p2: 0.55 }, 0, "1.249", "The typical gap is 1.249, and it takes 1,000 tosses to get to 1.988."],
  ["5.2", 1000, { p: 0.6, p2: 0.55 }, 0, "1.988", "The typical gap is 1.249, and it takes 1,000 tosses to get to 1.988."],
  ["5.2", 100, { p: 0.6, p2: 0.6 }, 0, "1.000", "The gap stays 1.000."],
  ["5.2", 10000, { p: 0.6, p2: 0.6 }, 0, "1.000", "The gap stays 1.000."],

  ["5.3", 100, { p: 0.6, f: 0.3 }, 1, "95", "The learner is 95 tosses behind, and then 151, 207 and 264. The gambler at 30% is 27 behind, and then 268, 2,675 and 26,753."],
  ["5.3", 1000, { p: 0.6, f: 0.3 }, 1, "151", "The learner is 95 tosses behind, and then 151, 207 and 264. The gambler at 30% is 27 behind, and then 268, 2,675 and 26,753."],
  ["5.3", 10000, { p: 0.6, f: 0.3 }, 1, "207", "The learner is 95 tosses behind, and then 151, 207 and 264. The gambler at 30% is 27 behind, and then 268, 2,675 and 26,753."],
  ["5.3", 100000, { p: 0.6, f: 0.3 }, 1, "264", "The learner is 95 tosses behind, and then 151, 207 and 264. The gambler at 30% is 27 behind, and then 268, 2,675 and 26,753."],
  ["5.3", 100, { p: 0.6, f: 0.3 }, 3, "27", "The learner is 95 tosses behind, and then 151, 207 and 264. The gambler at 30% is 27 behind, and then 268, 2,675 and 26,753."],
  ["5.3", 1000, { p: 0.6, f: 0.3 }, 3, "268", "The learner is 95 tosses behind, and then 151, 207 and 264. The gambler at 30% is 27 behind, and then 268, 2,675 and 26,753."],
  ["5.3", 10000, { p: 0.6, f: 0.3 }, 3, "2,675", "The learner is 95 tosses behind, and then 151, 207 and 264. The gambler at 30% is 27 behind, and then 268, 2,675 and 26,753."],
  ["5.3", 100000, { p: 0.6, f: 0.3 }, 3, "26,753", "The learner is 95 tosses behind, and then 151, 207 and 264. The gambler at 30% is 27 behind, and then 268, 2,675 and 26,753."],
  ["5.3", 1000, { p: 0.6, f: 0.27 }, 3, "130", "At 27% the steady gambler is 130 tosses behind, and at 28% they are 170 behind."],
  ["5.3", 1000, { p: 0.6, f: 0.28 }, 3, "170", "At 27% the steady gambler is 130 tosses behind, and at 28% they are 170 behind."],
  ["5.3", 100000, { p: 0.6, f: 0.21 }, 3, "259", "After 100,000 tosses one point is enough: a stake of 21% is then 259 tosses behind."],
  ["5.3", 1000, { p: 0.55, f: 0.3 }, 0, "19.9", "The learner's typical gap hardly changes. It is 19.9 now. But on this coin Kelly's money grows so slowly that it takes them 597 tosses to make such a gap. On a coin with 75% heads it takes them 24."],
  ["5.3", 1000, { p: 0.55, f: 0.3 }, 1, "597", "The learner's typical gap hardly changes. It is 19.9 now. But on this coin Kelly's money grows so slowly that it takes them 597 tosses to make such a gap. On a coin with 75% heads it takes them 24."],
  ["5.3", 1000, { p: 0.75, f: 0.3 }, 1, "24", "The learner's typical gap hardly changes. It is 19.9 now. But on this coin Kelly's money grows so slowly that it takes them 597 tosses to make such a gap. On a coin with 75% heads it takes them 24."],
  ["5.3", 1000, { p: 0.6, f: 0.3 }, 0, "20.9", "| 1,000 | 20.9 | 151 |"],
  ["5.3", 1000, { p: 0.6, f: 0.3 }, 4, "0.011", "It is 0.011 after 1,000 tosses, 0.003 after 10,000, and $8.7 \\times 10^{-4}$ after 100,000."],
  ["5.3", 10000, { p: 0.6, f: 0.3 }, 4, "0.003", "It is 0.011 after 1,000 tosses, 0.003 after 10,000, and $8.7 \\times 10^{-4}$ after 100,000."],
  ["5.3", 100000, { p: 0.6, f: 0.3 }, 4, "8.7 × 10⁻⁴", "It is 0.011 after 1,000 tosses, 0.003 after 10,000, and $8.7 \\times 10^{-4}$ after 100,000."],
  ["5.3", 10000, { p: 0.7, f: 0.3 }, 0, "69.4", "(The exact number is 69.4.)"],

  ["5.4", 1000, { p: 0.6, K: 5 }, 0, "21.1", "The typical gap with the list reads 21.1, 66.0, 91.0, then $101 - 0.066$ at 50,000 tosses and $101 - 7.0 \\times 10^{-6}$ at 100,000."],
  ["5.4", 10000, { p: 0.6, K: 5 }, 0, "66.0", "The typical gap with the list reads 21.1, 66.0, 91.0, then $101 - 0.066$ at 50,000 tosses and $101 - 7.0 \\times 10^{-6}$ at 100,000."],
  ["5.4", 20000, { p: 0.6, K: 5 }, 0, "91.0", "The typical gap with the list reads 21.1, 66.0, 91.0, then $101 - 0.066$ at 50,000 tosses and $101 - 7.0 \\times 10^{-6}$ at 100,000."],
  ["5.4", 50000, { p: 0.6, K: 5 }, 0, "101 − 0.066", "The typical gap with the list reads 21.1, 66.0, 91.0, then $101 - 0.066$ at 50,000 tosses and $101 - 7.0 \\times 10^{-6}$ at 100,000."],
  ["5.4", 100000, { p: 0.6, K: 5 }, 0, "101 − 7.0 × 10⁻⁶", "The typical gap with the list reads 21.1, 66.0, 91.0, then $101 - 0.066$ at 50,000 tosses and $101 - 7.0 \\times 10^{-6}$ at 100,000."],
  ["5.4", 1000, { p: 0.6, K: 5 }, 1, "20.9", "The learner's reads 20.9, 64.8, 91.6, 145 and 205."],
  ["5.4", 10000, { p: 0.6, K: 5 }, 1, "64.8", "The learner's reads 20.9, 64.8, 91.6, 145 and 205."],
  ["5.4", 20000, { p: 0.6, K: 5 }, 1, "91.6", "The learner's reads 20.9, 64.8, 91.6, 145 and 205."],
  ["5.4", 50000, { p: 0.6, K: 5 }, 1, "145", "The learner's reads 20.9, 64.8, 91.6, 145 and 205."],
  ["5.4", 100000, { p: 0.6, K: 5 }, 1, "205", "The learner's reads 20.9, 64.8, 91.6, 145 and 205."],
  ["5.4", 1000, { p: 0.6, K: 5 }, 2, "0", "The chance that the list does better reads 0 at 1,000 tosses, then 0.31, 0.54, 0.73 and 0.83."],
  ["5.4", 10000, { p: 0.6, K: 5 }, 2, "0.31", "The chance that the list does better reads 0 at 1,000 tosses, then 0.31, 0.54, 0.73 and 0.83."],
  ["5.4", 20000, { p: 0.6, K: 5 }, 2, "0.54", "The chance that the list does better reads 0 at 1,000 tosses, then 0.31, 0.54, 0.73 and 0.83."],
  ["5.4", 50000, { p: 0.6, K: 5 }, 2, "0.73", "The chance that the list does better reads 0 at 1,000 tosses, then 0.31, 0.54, 0.73 and 0.83."],
  ["5.4", 100000, { p: 0.6, K: 5 }, 2, "0.83", "The chance that the list does better reads 0 at 1,000 tosses, then 0.31, 0.54, 0.73 and 0.83."],
  ["5.4", 1000, { p: 0.6, K: 5 }, 0, "21.1", "21.1 against 20.9"],
  ["5.4", 1000, { p: 0.6, K: 5 }, 1, "20.9", "21.1 against 20.9"],
  ["5.4", 20000, { p: 0.6, K: 5 }, 0, "91.0", "after 20,000 tosses, where the gap is 91.0"],
  ["5.4", 10000, { p: 0.6, K: 5 }, 2, "0.31", "It is 0.31 after 10,000 tosses, 0.54 after 20,000 and 0.83 after 100,000."],
  ["5.4", 100, { p: 0.6, K: 2 }, 0, "6 − 0.0091", "At 100 tosses the typical gap is $6 - 0.0091$, and the chance that the list does better than the learner is 0.53."],
  ["5.4", 100, { p: 0.6, K: 2 }, 2, "0.53", "At 100 tosses the typical gap is $6 - 0.0091$, and the chance that the list does better than the learner is 0.53."],
  ["5.4", 1000, { p: 0.6, K: 2 }, 0, "6 − 1.8 × 10⁻³⁴", "At 1,000 tosses the gap is $6 - 1.8 \\times 10^{-34}$, and the chance is 0.91."],
  ["5.4", 1000, { p: 0.6, K: 2 }, 2, "0.91", "At 1,000 tosses the gap is $6 - 1.8 \\times 10^{-34}$, and the chance is 0.91."],
  ["5.4", 1000, { p: 0.6, K: 2 }, 0, "6 − 1.8 × 10⁻³⁴", "| typically $6 - 1.8 \\times 10^{-34}$ | closes in on 6 |"],
  ["5.4", 100, { p: 0.6, K: 1 }, 0, "16.8", "At 100 tosses the typical gap is 16.8, against the learner's 6.74, and the chance that the list does better is 0.14."],
  ["5.4", 100, { p: 0.6, K: 1 }, 1, "6.74", "At 100 tosses the typical gap is 16.8, against the learner's 6.74, and the chance that the list does better is 0.14."],
  ["5.4", 100, { p: 0.6, K: 1 }, 2, "0.14", "At 100 tosses the typical gap is 16.8, against the learner's 6.74, and the chance that the list does better is 0.14."],
  ["5.4", 1000, { p: 0.6, K: 1 }, 0, "2.8 × 10⁹", "At 1,000 tosses the gap is $2.8 \\times 10^9$, and the chance is $2.3 \\times 10^{-6}$."],
  ["5.4", 1000, { p: 0.6, K: 1 }, 2, "2.3 × 10⁻⁶", "At 1,000 tosses the gap is $2.8 \\times 10^9$, and the chance is $2.3 \\times 10^{-6}$."],
  ["5.4", 1000, { p: 0.6, K: 1 }, 0, "2.8 × 10⁹", "= 5\\,e^{1{,}000 \\times 0.0201} = 2.8 \\times 10^9$."],
  ["5.4", 1000, { p: 0.6, K: 1 }, 0, "2.8 × 10⁹", "| typically $2.8 \\times 10^9$ | grows without limit"],
  ["5.4", 100000, { p: 0.6, K: 6 }, 0, "206", "The typical gap is 206, and the learner's 205, and the chance that the list does better is 0."],
  ["5.4", 100000, { p: 0.6, K: 6 }, 1, "205", "The typical gap is 206, and the learner's 205, and the chance that the list does better is 0."],
  ["5.4", 100000, { p: 0.6, K: 6 }, 2, "0", "The typical gap is 206, and the learner's 205, and the chance that the list does better is 0."],
  ["5.4", 1000, { p: 0.6, K: 6 }, 3, "1,001", "With 1,001 candidates the gap closes in on 1,001 and never gets there"],

  ["5.5", 10, { p: 0.6, a: 0.5 }, 2, "0.280", "Your costs add up to 0.280, and then to 0.858. Your chance of being ahead of Kelly falls only from 0.37 to 0.26."],
  ["5.5", 10000, { p: 0.6, a: 0.5 }, 2, "0.858", "Your costs add up to 0.280, and then to 0.858. Your chance of being ahead of Kelly falls only from 0.37 to 0.26."],
  ["5.5", 10, { p: 0.6, a: 0.5 }, 4, "0.37", "Your costs add up to 0.280, and then to 0.858. Your chance of being ahead of Kelly falls only from 0.37 to 0.26."],
  ["5.5", 10000, { p: 0.6, a: 0.5 }, 4, "0.26", "Your costs add up to 0.280, and then to 0.858. Your chance of being ahead of Kelly falls only from 0.37 to 0.26."],
  ["5.5", 10000, { p: 0.6, a: 0.5 }, 3, "43", "After 10,000 tosses the slow gambler has paid 0.858, and that is about 43 tosses."],
  ["5.5", 1000, { p: 0.6, a: 0.5 }, 0, "21.26%", "On toss 1,000 the slow gambler stakes 21.26%"],
  ["5.5", 1000, { p: 0.6, a: 0.5 }, 1, "8.4 × 10⁻⁵", "The slow gambler stakes 21.3% on it, and on average that costs 0.00008."],
  ["5.5", 10000, { p: 0.6, a: 1 }, 2, "0.161", "Your costs stop at 0.161, and your chance of being ahead of Kelly stays at 0.45."],
  ["5.5", 100, { p: 0.6, a: 1 }, 4, "0.45", "Your costs stop at 0.161, and your chance of being ahead of Kelly stays at 0.45."],
  ["5.5", 1000, { p: 0.6, a: 1 }, 4, "0.45", "Your costs stop at 0.161, and your chance of being ahead of Kelly stays at 0.45."],
  ["5.5", 10000, { p: 0.6, a: 1 }, 4, "0.45", "Your costs stop at 0.161, and your chance of being ahead of Kelly stays at 0.45."],
  ["5.5", 10000, { p: 0.6, a: 0.55 }, 2, "0.587", "Your costs add up to 0.587, and they are still climbing."],

  ["5.6", 1000, { p: 0.6, f: 0.3 }, 0, "×1.0016 and ×1.0045", "The interest is $1.0016 \\times 1.0045 = 1.0061$."],
  ["5.6", 100, { p: 0.6, f: 0.3 }, 1, "×1.174", "All the interest is at least ×1.174, then ×4.959, and then $9.0 \\times 10^6$. The chance that you are ever level with Kelly again is at most 0.92, then 0.45, and then $3.3 \\times 10^{-4}$."],
  ["5.6", 1000, { p: 0.6, f: 0.3 }, 1, "×4.959", "All the interest is at least ×1.174, then ×4.959, and then $9.0 \\times 10^6$. The chance that you are ever level with Kelly again is at most 0.92, then 0.45, and then $3.3 \\times 10^{-4}$."],
  ["5.6", 10000, { p: 0.6, f: 0.3 }, 1, "×9.0 × 10⁶", "All the interest is at least ×1.174, then ×4.959, and then $9.0 \\times 10^6$. The chance that you are ever level with Kelly again is at most 0.92, then 0.45, and then $3.3 \\times 10^{-4}$."],
  ["5.6", 100, { p: 0.6, f: 0.3 }, 4, "0.92", "All the interest is at least ×1.174, then ×4.959, and then $9.0 \\times 10^6$. The chance that you are ever level with Kelly again is at most 0.92, then 0.45, and then $3.3 \\times 10^{-4}$."],
  ["5.6", 1000, { p: 0.6, f: 0.3 }, 4, "0.45", "All the interest is at least ×1.174, then ×4.959, and then $9.0 \\times 10^6$. The chance that you are ever level with Kelly again is at most 0.92, then 0.45, and then $3.3 \\times 10^{-4}$."],
  ["5.6", 10000, { p: 0.6, f: 0.3 }, 4, "3.3 × 10⁻⁴", "All the interest is at least ×1.174, then ×4.959, and then $9.0 \\times 10^6$. The chance that you are ever level with Kelly again is at most 0.92, then 0.45, and then $3.3 \\times 10^{-4}$."],
  ["5.6", 10000, { p: 0.6, f: 0.25 }, 1, "×64.44", "All of it together is at least ×64.44, and the chance is at most 0.12."],
  ["5.6", 10000, { p: 0.6, f: 0.25 }, 4, "0.12", "All of it together is at least ×64.44, and the chance is at most 0.12."],
  ["5.6", 1000, { p: 0.6, f: 0.2 }, 0, "×1.0000 and ×1.0000", "No interest comes in, and your ratio stays ×1."],
  ["5.6", 10, { p: 0.6, f: 0.2 }, 2, "×1", "No interest comes in, and your ratio stays ×1."],
  ["5.6", 10000, { p: 0.6, f: 0.2 }, 2, "×1", "No interest comes in, and your ratio stays ×1."],
  ["5.6", 1000, { p: 0.6, f: 0.3 }, 3, "0.049", "| The chance that your ratio is 1 or more | $\\displaystyle\\sum_{h \\,>\\, 0.625\\,n} \\operatorname{binom}(n, h, p)$ | 0.049 |"],
  ["5.6", 1000, { p: 0.6, f: 0.1 }, 0, "×1.0019 and ×1.0035", "so the interest is $1.3225/1.32 = 1.0019$."],
  ["5.6", 1000, { p: 0.6, f: 0.1 }, 1, "×6.634", "all the interest is at least $e^{1.89} = 6.6$."],
  ["6.1", 100, { p: 0.6, e: 6 }, 2, "90 of 100", "In whole heads that is 90, 585 and 5,538."],
  ["6.1", 1000, { p: 0.6, e: 6 }, 2, "585 of 1,000", "In whole heads that is 90, 585 and 5,538."],
  ["6.1", 10000, { p: 0.6, e: 6 }, 2, "5,538 of 10,000", "In whole heads that is 90, 585 and 5,538."],
  ["6.1", 686, { p: 0.6, e: 6 }, 1, "0.50", "at toss 686 about half of the gamblers hold the goal or more, and the chance is 0.50"],
  ["6.1", 1000, { p: 0.6, e: 6 }, 3, "$5.6 × 10⁸", "| \\$560 million in the middle game at toss 1,000 |"],
  ["6.1", 1000, { p: 0.6, e: 6 }, 1, "0.84", "| 0.84 at toss 1,000 |"],
  ["6.1", 1000, { p: 0.6, e: 6 }, 0, "0.88", "| 0.88 at toss 1,000 |"],
  ["6.1", 10000, { p: 0.6, e: 6 }, 3, "$2.8 × 10⁸⁷", "After 10,000 tosses Kelly holds $\\$2.8 \\times 10^{87}$ in the middle game"],
  ["6.1", 1000, { p: 0.6, e: 12 }, 4, "1,376.37", "and the mean race takes 1,376.37"],
  ["6.1", 100, { p: 0.6, e: 6 }, 2, "90 of 100", "After 100 tosses Kelly holds \\$1,000,000 or more only if at least 90 of them were heads."],
  ["6.1", 1000, { p: 0.6, e: 6 }, 2, "585 of 1,000", "After 1,000 tosses 585 heads are enough, and the coin gives about 600."],
  ["6.1", 10000, { p: 0.6, e: 6 }, 2, "5,538 of 10,000", "After 10,000 tosses 5,538 heads are enough, and the coin gives about 6,000."],
  ["6.1", 100, { p: 0.6, e: 6 }, 0, "4.2 × 10⁻¹¹", "The chance that the race is over goes from $4.2 \\times 10^{-11}$ to 0.24, and then to 0.88."],
  ["6.1", 500, { p: 0.6, e: 6 }, 0, "0.24", "The chance that the race is over goes from $4.2 \\times 10^{-11}$ to 0.24, and then to 0.88."],
  ["6.1", 1000, { p: 0.6, e: 6 }, 0, "0.88", "The chance that the race is over goes from $4.2 \\times 10^{-11}$ to 0.24, and then to 0.88."],
  ["6.1", 1000, { p: 0.6, e: 6 }, 4, "690.27", "and it is 690.27 tosses."],
  ["6.1", 1000, { p: 0.6, e: 12 }, 4, "1,376.37", "the mean race takes 1,376.37 tosses, about twice as many as before."],
  ["6.1", 1000, { p: 0.6, e: 12 }, 0, "0.14", "At toss 1,000 it is over with a chance of only 0.14, and at toss 2,000 with a chance of 0.94."],
  ["6.1", 2000, { p: 0.6, e: 12 }, 0, "0.94", "At toss 1,000 it is over with a chance of only 0.14, and at toss 2,000 with a chance of 0.94."],
  ["6.1", 2000, { p: 0.55, e: 12 }, 4, "5,525.68", "now the mean race takes 5,525.68 tosses."],
  ["6.2", 500, { f: 0.3, e: 6 }, 0, "468.84", "the referee at toss 500 finds $468.84 = 343.41 + 125.43$"],
  ["6.2", 500, { f: 0.3, e: 6 }, 1, "343.41", "the referee at toss 500 finds $468.84 = 343.41 + 125.43$"],
  ["6.2", 500, { f: 0.3, e: 6 }, 2, "125.43", "the referee at toss 500 finds $468.84 = 343.41 + 125.43$"],
  ["6.2", 500, { f: 0.3, e: 6 }, 3, "0.76", "| 0.76 at toss 500, 0.34 at toss 1,000 |"],
  ["6.2", 1000, { f: 0.3, e: 6 }, 3, "0.34", "| 0.76 at toss 500, 0.34 at toss 1,000 |"],
  ["6.2", 500, { f: 0.3, e: 6 }, 0, "468.84", "| 468.84 at toss 500 |"],
  ["6.2", 500, { f: 0.3, e: 6 }, 1, "343.41", "| 343.41 at toss 500 |"],
  ["6.2", 500, { f: 0.3, e: 6 }, 2, "125.43", "| 125.43 at toss 500 |"],
  ["6.2", 500, { f: 0.3, e: 6 }, 3, "0.76", "At toss 500 about three in four gamblers are still racing (0.76), and the bill reads $468.84 = 343.41 + 125.43$"],
  ["6.2", 500, { f: 0.3, e: 6 }, 0, "468.84", "and the bill reads $468.84 = 343.41 + 125.43$"],
  ["6.2", 500, { f: 0.3, e: 6 }, 1, "343.41", "and the bill reads $468.84 = 343.41 + 125.43$"],
  ["6.2", 500, { f: 0.3, e: 6 }, 2, "125.43", "and the bill reads $468.84 = 343.41 + 125.43$"],
  ["6.2", 10000, { f: 0.3, e: 6 }, 0, "944.79", "Now practically everybody has arrived, and it reads $944.79 = 692.03 + 252.76$."],
  ["6.2", 10000, { f: 0.3, e: 6 }, 1, "692.03", "Now practically everybody has arrived, and it reads $944.79 = 692.03 + 252.76$."],
  ["6.2", 10000, { f: 0.3, e: 6 }, 2, "252.76", "Now practically everybody has arrived, and it reads $944.79 = 692.03 + 252.76$."],
  ["6.2", 10000, { f: 0.3, e: 6 }, 3, "9.0 × 10⁻⁷", "Now practically everybody has arrived"],
  ["6.2", 10000, { f: 0.2, e: 6 }, 0, "690.27", "The mean number of tosses falls until you are at 20%, where it is 690.27."],
  ["6.2", 10000, { f: 0.1, e: 6 }, 0, "921.43", "Then it goes up again, to 921.43."],
  ["6.2", 10000, { f: 0.3, e: 1 }, 0, "164.17", "This race takes 164.17 tosses on average, and more than a quarter of that is shortfalls: 43.92 tosses."],
  ["6.2", 10000, { f: 0.3, e: 1 }, 2, "43.92", "This race takes 164.17 tosses on average, and more than a quarter of that is shortfalls: 43.92 tosses."],
  ["6.3", 100, { p: 0.6, f: 0.3 }, 0, "31.6", "The splitter's sum is worth 31.6 tosses, then 34.4, and still 34.4."],
  ["6.3", 1000, { p: 0.6, f: 0.3 }, 0, "34.4", "The splitter's sum is worth 31.6 tosses, then 34.4, and still 34.4."],
  ["6.3", 10000, { p: 0.6, f: 0.3 }, 0, "34.4", "The splitter's sum is worth 31.6 tosses, then 34.4, and still 34.4."],
  ["6.3", 100, { p: 0.6, f: 0.3 }, 1, "79.8", "The learner's is worth 79.8, then 137 and 194"],
  ["6.3", 1000, { p: 0.6, f: 0.3 }, 1, "137", "The learner's is worth 79.8, then 137 and 194"],
  ["6.3", 10000, { p: 0.6, f: 0.3 }, 1, "194", "The learner's is worth 79.8, then 137 and 194"],
  ["6.3", 100, { p: 0.6, f: 0.3 }, 2, "26.8", "Your gambler's, at 30%, is worth 26.8, then 268 and 2,675."],
  ["6.3", 1000, { p: 0.6, f: 0.3 }, 2, "268", "Your gambler's, at 30%, is worth 26.8, then 268 and 2,675."],
  ["6.3", 10000, { p: 0.6, f: 0.3 }, 2, "2,675", "Your gambler's, at 30%, is worth 26.8, then 268 and 2,675."],
  ["6.3", 100, { p: 0.6, f: 0.3 }, 0, "31.6", "Divided by $\\mu^*$, it is worth 31.6 tosses after 100 tosses and 34.4 after 1,000."],
  ["6.3", 1000, { p: 0.6, f: 0.3 }, 0, "34.4", "Divided by $\\mu^*$, it is worth 31.6 tosses after 100 tosses and 34.4 after 1,000."],
  ["6.3", 100, { p: 0.6, f: 0.3 }, 1, "79.8", "it is worth 79.8 tosses after 100 tosses, 137 after 1,000, and 194 after 10,000."],
  ["6.3", 1000, { p: 0.6, f: 0.3 }, 1, "137", "it is worth 79.8 tosses after 100 tosses, 137 after 1,000, and 194 after 10,000."],
  ["6.3", 10000, { p: 0.6, f: 0.3 }, 1, "194", "it is worth 79.8 tosses after 100 tosses, 137 after 1,000, and 194 after 10,000."],
  ["6.3", 100, { p: 0.6, f: 0.3 }, 2, "26.8", "the sum is worth 26.8 tosses after 100 tosses and 2,675 after 10,000."],
  ["6.3", 10000, { p: 0.6, f: 0.3 }, 2, "2,675", "the sum is worth 26.8 tosses after 100 tosses and 2,675 after 10,000."],
  ["6.3", 100, { p: 0.6, f: 0.3 }, 0, "31.6", "| worth 31.6 tosses after 100 tosses |"],
  ["6.3", 1000, { p: 0.6, f: 0.3 }, 1, "137", "| worth 137 tosses after 1,000 tosses |"],
  ["6.3", 1000, { p: 0.6, f: 0.3 }, 2, "268", "| worth 268 tosses after 1,000 tosses, at 30% |"],
  ["6.3", 1000, { p: 0.6, f: 0.3 }, 3, "$5.6 × 10⁸", "| \\$560 million for $n = 1{,}000$ |"],
  ["6.3", 1000, { p: 0.6, f: 0.3 }, 3, "$5.6 × 10⁸", "which is the floor of a race to \\$560 million"],
  ["6.3", 2000, { p: 0.6, f: 0.25 }, 2, "131", "Your gambler's sum is 131 against the learner's 154, and then 197 against 164."],
  ["6.3", 2000, { p: 0.6, f: 0.25 }, 1, "154", "Your gambler's sum is 131 against the learner's 154, and then 197 against 164."],
  ["6.3", 3000, { p: 0.6, f: 0.25 }, 2, "197", "Your gambler's sum is 131 against the learner's 154, and then 197 against 164."],
  ["6.3", 3000, { p: 0.6, f: 0.25 }, 1, "164", "Your gambler's sum is 131 against the learner's 154, and then 197 against 164."],
  ["6.4", 2, { b: 5 }, 0, "0.44", "You are at the goal with a chance of 0.44, and the bet to the goal is there with 0.67."],
  ["6.4", 2, { b: 5 }, 1, "0.67", "You are at the goal with a chance of 0.44, and the bet to the goal is there with 0.67."],
  ["6.4", 3, { b: 5 }, 2, "2.56", "| 2.56 after 3 plays |"],
  ["6.4", 1000, { b: 5 }, 2, "4.33", "It is 4.33 for \\$5, and more for every other bet."],
  ["6.4", 1000, { b: 3 }, 2, "4.62", "With 4.62 and 4.58, \\$3 and \\$4 beat every threshold rule as well."],
  ["6.4", 1000, { b: 4 }, 2, "4.58", "With 4.62 and 4.58, \\$3 and \\$4 beat every threshold rule as well."],
  ["6.4", 1000, { b: 7 }, 2, "4.67", "4.67 plays. You stake half first."],
  ["6.4", 3, { b: 5 }, 0, "0.74", "Now you are ahead, with 0.74 against 0.67, and then with 0.84 against 0.73."],
  ["6.4", 3, { b: 5 }, 1, "0.67", "Now you are ahead, with 0.74 against 0.67, and then with 0.84 against 0.73."],
  ["6.4", 5, { b: 5 }, 0, "0.84", "Now you are ahead, with 0.74 against 0.67, and then with 0.84 against 0.73."],
  ["6.4", 5, { b: 5 }, 1, "0.73", "Now you are ahead, with 0.74 against 0.67, and then with 0.84 against 0.73."],
  ["6.4", 1, { b: 5 }, 0, "0", "| 1 | 0 | 0.67 |"],
  ["6.4", 1, { b: 5 }, 1, "0.67", "| 1 | 0 | 0.67 |"],
  ["6.4", 2, { b: 5 }, 0, "0.44", "| 2 | 0.44 | 0.67 |"],
  ["6.4", 2, { b: 5 }, 1, "0.67", "| 2 | 0.44 | 0.67 |"],
  ["6.4", 3, { b: 5 }, 0, "0.74", "| 3 | 0.74 | 0.67 |"],
  ["6.4", 3, { b: 5 }, 1, "0.67", "| 3 | 0.74 | 0.67 |"],
  ["6.4", 5, { b: 5 }, 0, "0.84", "| 5 | 0.84 | 0.73 |"],
  ["6.4", 5, { b: 5 }, 1, "0.73", "| 5 | 0.84 | 0.73 |"],
  ["6.4", 20, { b: 5 }, 0, "0.98", "| 20 | 0.98 | 0.96 |"],
  ["6.4", 20, { b: 5 }, 1, "0.96", "| 20 | 0.98 | 0.96 |"],
  ["6.5", 1000, { c: 1 }, 3, "$5.6 × 10⁸", "| \\$560 million |"],
  ["6.5", 1000, { c: 1 }, 0, "4.10", "| 4.10 tosses |"],
  ["6.5", 1000, { c: 1 }, 1, "0.41%", "| 0.41% |"],
  ["6.5", 686, { c: 1 }, 1, "0.6%", "it is 0.6% at \\$1,000,000, where $n = 686$"],
  ["6.5", 10, { c: 1 }, 0, "5.62", "Kelly is 5.62 tosses above it, then 4.02, and then 4.10."],
  ["6.5", 100, { c: 1 }, 0, "4.02", "Kelly is 5.62 tosses above it, then 4.02, and then 4.10."],
  ["6.5", 1000, { c: 1 }, 0, "4.10", "Kelly is 5.62 tosses above it, then 4.02, and then 4.10."],
  ["6.5", 10, { c: 1 }, 3, "$1.22", "The goal goes from \\$1.22 to \\$560 million, and nothing much happens."],
  ["6.5", 1000, { c: 1 }, 3, "$5.6 × 10⁸", "The goal goes from \\$1.22 to \\$560 million, and nothing much happens."],
  ["6.5", 10, { c: 1 }, 1, "35.96%", "Kelly's extra tosses are 35.96% of the race at a floor of 10 tosses, 3.86% at 100, and 0.41% at 1,000."],
  ["6.5", 100, { c: 1 }, 1, "3.86%", "Kelly's extra tosses are 35.96% of the race at a floor of 10 tosses, 3.86% at 100, and 0.41% at 1,000."],
  ["6.5", 1000, { c: 1 }, 1, "0.41%", "Kelly's extra tosses are 35.96% of the race at a floor of 10 tosses, 3.86% at 100, and 0.41% at 1,000."],
  ["6.5", 1000, { c: 0 }, 0, "8.71", "At a floor of 1,000 tosses Kelly is 8.71 above it."],
  ["6.5", 100, { c: 5 }, 0, "0.69", "At a floor of 100 tosses Kelly is 0.69 tosses above it, at 700 only 0.15, and at 1,000 it is 2.22."],
  ["6.5", 700, { c: 5 }, 0, "0.15", "At a floor of 100 tosses Kelly is 0.69 tosses above it, at 700 only 0.15, and at 1,000 it is 2.22."],
  ["6.5", 1000, { c: 5 }, 0, "2.22", "At a floor of 100 tosses Kelly is 0.69 tosses above it, at 700 only 0.15, and at 1,000 it is 2.22."],
  ["6.5", 1000, { c: 5 }, 2, "2.34", "almost the most that there can be, $\\log(2p)/\\mu^* = 2.34$."],
  ["7.1", 3, { p: 0.6, x: 500 }, 1, "4", "**Go back to 3 tosses, and step to 4.** Your money buys twice as many tickets, but the best chance stays at 64.8%."],
  ["7.1", 4, { p: 0.6, x: 500 }, 1, "8", "**Go back to 3 tosses, and step to 4.** Your money buys twice as many tickets, but the best chance stays at 64.8%."],
  ["7.1", 4, { p: 0.6, x: 500 }, 3, "64.8%", "**Go back to 3 tosses, and step to 4.** Your money buys twice as many tickets, but the best chance stays at 64.8%."],
  ["7.1", 1000, { p: 0.6, x: 10 }, 2, "462 tails", "the same \\$10 buy every ticket with at most 462 tails"],
  ["7.1", 10, { p: 0.6, x: 500 }, 0, "$0.98", "| 98 cents | goes to \\$0"],
  ["7.1", 10, { p: 0.6, x: 500 }, 1, "512", "| 512 | grows without limit |"],
  ["7.1", 10, { p: 0.6, x: 500 }, 2, "4 tails", "| $(n-1)/2$ for odd $n$, and $n/2 - 1$ for even $n$ | 4 |"],
  ["7.1", 10, { p: 0.6, x: 500 }, 3, "73.3%", "| 73.3% | goes to 1 |"],
  ["7.1", 3, { p: 0.6, x: 500 }, 3, "64.8%", "Your best chance is 64.8%, then 73.3% and 97.8%, and then only $8.4 \\times 10^{-11}$ is missing from 1."],
  ["7.1", 10, { p: 0.6, x: 500 }, 3, "73.3%", "Your best chance is 64.8%, then 73.3% and 97.8%, and then only $8.4 \\times 10^{-11}$ is missing from 1."],
  ["7.1", 100, { p: 0.6, x: 500 }, 3, "97.8%", "Your best chance is 64.8%, then 73.3% and 97.8%, and then only $8.4 \\times 10^{-11}$ is missing from 1."],
  ["7.1", 1000, { p: 0.6, x: 500 }, 3, "1 − 8.4 × 10⁻¹¹", "Your best chance is 64.8%, then 73.3% and 97.8%, and then only $8.4 \\times 10^{-11}$ is missing from 1."],
  ["7.1", 10, { p: 0.6, x: 500 }, 1, "512", "Your \\$500 buy 512 of them."],
  ["7.1", 10, { p: 0.6, x: 500 }, 0, "$0.98", "a ticket costs only \\$1,000 divided by 1,024, about 98 cents."],
  ["7.1", 100, { p: 0.6, x: 10 }, 3, "37.4%", "With 100 tosses left your best chance is 37.4%. Slide on to 1,000, and only $2.6 \\times 10^{-5}$ is missing from 1."],
  ["7.1", 1000, { p: 0.6, x: 10 }, 3, "1 − 2.6 × 10⁻⁵", "With 100 tosses left your best chance is 37.4%. Slide on to 1,000, and only $2.6 \\times 10^{-5}$ is missing from 1."],
  ["7.1", 100, { p: 0.6, x: 10 }, 3, "37.4%", "With a hundred tosses left, your best chance is 37.4%."],
  ["7.1", 1000, { p: 0.6, x: 1 }, 3, "99.95%", "Even a single dollar gets there with a chance of 99.95%"],
  ["7.1", 1000, { p: 0.51, x: 500 }, 3, "73.6%", "With 1,000 tosses left your best chance is only 73.6%."],
  ["7.1", 100, { p: 0.6, x: 10 }, 2, "37 tails", "your money buys every ticket with at most 37 tails."],
  ["7.2", 100, { p: 0.6, s: 0.45 }, 0, "45 tails", "The allowance grows from 45 tails to 450."],
  ["7.2", 1000, { p: 0.6, s: 0.45 }, 0, "450 tails", "The allowance grows from 45 tails to 450."],
  ["7.2", 100, { p: 0.6, s: 0.45 }, 1, "$184.10", "The price falls from \\$184.10 to 87 cents, and the chance climbs from 86.9% to 99.94%."],
  ["7.2", 1000, { p: 0.6, s: 0.45 }, 1, "$0.87", "The price falls from \\$184.10 to 87 cents, and the chance climbs from 86.9% to 99.94%."],
  ["7.2", 100, { p: 0.6, s: 0.45 }, 2, "86.9%", "The price falls from \\$184.10 to 87 cents, and the chance climbs from 86.9% to 99.94%."],
  ["7.2", 1000, { p: 0.6, s: 0.45 }, 2, "99.94%", "The price falls from \\$184.10 to 87 cents, and the chance climbs from 86.9% to 99.94%."],
  ["7.2", 100, { p: 0.6, s: 0.5 }, 1, "$539.79", "The stone of half of the tosses costs \\$539.79 with 100 tosses left, and \\$512.61 with 1,000."],
  ["7.2", 1000, { p: 0.6, s: 0.5 }, 1, "$512.61", "The stone of half of the tosses costs \\$539.79 with 100 tosses left, and \\$512.61 with 1,000."],
  ["7.2", 100, { p: 0.6, s: 0.5 }, 2, "98.3%", "It wins with a chance of 98.3%, and then $1 - 6.7 \\times 10^{-11}$."],
  ["7.2", 1000, { p: 0.6, s: 0.5 }, 2, "1 − 6.7 × 10⁻¹¹", "It wins with a chance of 98.3%, and then $1 - 6.7 \\times 10^{-11}$."],
  ["7.2", 100, { p: 0.6, s: 0.4 }, 1, "$28.44", "\\$28.44 with 100 tosses left, and $\\$1.4 \\times 10^{-7}$ with 1,000"],
  ["7.2", 1000, { p: 0.6, s: 0.4 }, 1, "$1.4 × 10⁻⁷", "\\$28.44 with 100 tosses left, and $\\$1.4 \\times 10^{-7}$ with 1,000"],
  ["7.2", 100, { p: 0.6, s: 0.4 }, 2, "54.3%", "But the chance stays near one half, at 54.3% and then 51.4%."],
  ["7.2", 1000, { p: 0.6, s: 0.4 }, 2, "51.4%", "But the chance stays near one half, at 54.3% and then 51.4%."],
  ["7.2", 1000, { p: 0.6, s: 0.45 }, 1, "$0.87", "| 87 cents | goes to \\$0 if"],
  ["7.2", 1000, { p: 0.6, s: 0.45 }, 2, "99.94%", "| 99.94% | goes to 0 if"],
  ["7.2", 1000, { p: 0.6, s: 0.45 }, 3, "400 ± 15.5", "| 400, give or take 15.5 |"],
  ["7.2", 1000, { p: 0.6, s: 0.45 }, 1, "$0.87", "So the stone costs only 87 cents."],
  ["7.2", 1000, { p: 0.6, s: 0.45 }, 2, "99.94%", "So the stone wins with a chance of 99.94%."],
  ["7.3", 10, { p: 0.6, x: 500 }, 1, "$123.05", "The tallest triangle is \\$123.05, then \\$39.79, \\$12.61 and \\$3.99."],
  ["7.3", 100, { p: 0.6, x: 500 }, 1, "$39.79", "The tallest triangle is \\$123.05, then \\$39.79, \\$12.61 and \\$3.99."],
  ["7.3", 1000, { p: 0.6, x: 500 }, 1, "$12.61", "The tallest triangle is \\$123.05, then \\$39.79, \\$12.61 and \\$3.99."],
  ["7.3", 10000, { p: 0.6, x: 500 }, 1, "$3.99", "The tallest triangle is \\$123.05, then \\$39.79, \\$12.61 and \\$3.99."],
  ["7.3", 3, { p: 0.6, x: 500 }, 0, "$250.00", "\\$250, \\$187.50, \\$156.25, \\$136.72, and then \\$104.74 with 15 tosses left"],
  ["7.3", 5, { p: 0.6, x: 500 }, 0, "$187.50", "\\$250, \\$187.50, \\$156.25, \\$136.72, and then \\$104.74 with 15 tosses left"],
  ["7.3", 7, { p: 0.6, x: 500 }, 0, "$156.25", "\\$250, \\$187.50, \\$156.25, \\$136.72, and then \\$104.74 with 15 tosses left"],
  ["7.3", 9, { p: 0.6, x: 500 }, 0, "$136.72", "\\$250, \\$187.50, \\$156.25, \\$136.72, and then \\$104.74 with 15 tosses left"],
  ["7.3", 15, { p: 0.6, x: 500 }, 0, "$104.74", "\\$250, \\$187.50, \\$156.25, \\$136.72, and then \\$104.74 with 15 tosses left"],
  ["7.3", 15, { p: 0.6, x: 500 }, 1, "$104.74", "\\$250, \\$187.50, \\$156.25, \\$136.72, and then \\$104.74 with 15 tosses left"],
  ["7.3", 15, { p: 0.6, x: 500 }, 2, "$100.00", "That is still more than Kelly's \\$100."],
  ["7.3", 25, { p: 0.6, x: 500 }, 0, "$80.59", "With 25 tosses left it is \\$80.59, which is less."],
  ["7.3", 3, { p: 0.75, x: 500 }, 2, "$250.00", "from \\$100 to \\$250, Kelly's bet from \\$500 on this coin"],
  ["7.3", 100, { p: 0.6, x: 500 }, 1, "$39.79", "and the exact height is \\$39.79"],
  ["7.3", 10000, { p: 0.6, x: 500 }, 1, "$3.99", "With 10,000 tosses left both are \\$3.99."],
  ["7.3", 100, { p: 0.6, x: 500 }, 1, "$39.79", "| \\$39.79 | goes to \\$0, like $\\$399/\\sqrt{n}$ |"],
  ["7.3", 100, { p: 0.6, x: 500 }, 0, "$0", "| \\$0 | goes to \\$0 |"],
  ["7.3", 100, { p: 0.6, x: 500 }, 2, "$100.00", "| \\$100 | stays at \\$100 |"],
  ["7.3", 100, { p: 0.6, x: 500 }, 3, "100", "| $n$ | 100 | grows without limit |"],
  ["7.3", 3, { p: 0.6, x: 500 }, 1, "$250.00", "With three tosses left the tallest one is \\$250 high. With a hundred it is \\$39.79, and with ten thousand it is \\$3.99."],
  ["7.3", 100, { p: 0.6, x: 500 }, 1, "$39.79", "With three tosses left the tallest one is \\$250 high. With a hundred it is \\$39.79, and with ten thousand it is \\$3.99."],
  ["7.3", 10000, { p: 0.6, x: 500 }, 1, "$3.99", "With three tosses left the tallest one is \\$250 high. With a hundred it is \\$39.79, and with ten thousand it is \\$3.99."],
  ["7.3", 4, { p: 0.6, x: 500 }, 0, "$0", "and Breiman's bet is \\$0."],
  ["7.3", 5, { p: 0.6, x: 500 }, 0, "$187.50", "Now your best chance is 68.3%, and Breiman's bet is \\$187.50."],
  ["7.3", 100, { p: 0.6, x: 500 }, 2, "$100.00", "Kelly's \\$100 is about two and a half times the tallest triangle with 100 tosses left"],
  ["7.4", 100, { p: 0.6 }, 3, "91.2%", "Kelly who stops at the goal has a chance of 91.2%, and then 98.3%. At 1,000 only $7.0 \\times 10^{-5}$ is missing from 1. Kelly's cushion grows from 0.6 give-or-takes to 1.3, and then to 3.0."],
  ["7.4", 250, { p: 0.6 }, 3, "98.3%", "Kelly who stops at the goal has a chance of 91.2%, and then 98.3%. At 1,000 only $7.0 \\times 10^{-5}$ is missing from 1. Kelly's cushion grows from 0.6 give-or-takes to 1.3, and then to 3.0."],
  ["7.4", 1000, { p: 0.6 }, 3, "1 − 7.0 × 10⁻⁵", "Kelly who stops at the goal has a chance of 91.2%, and then 98.3%. At 1,000 only $7.0 \\times 10^{-5}$ is missing from 1. Kelly's cushion grows from 0.6 give-or-takes to 1.3, and then to 3.0."],
  ["7.4", 100, { p: 0.6 }, 2, "0.6", "Kelly who stops at the goal has a chance of 91.2%, and then 98.3%. At 1,000 only $7.0 \\times 10^{-5}$ is missing from 1. Kelly's cushion grows from 0.6 give-or-takes to 1.3, and then to 3.0."],
  ["7.4", 250, { p: 0.6 }, 2, "1.3", "Kelly who stops at the goal has a chance of 91.2%, and then 98.3%. At 1,000 only $7.0 \\times 10^{-5}$ is missing from 1. Kelly's cushion grows from 0.6 give-or-takes to 1.3, and then to 3.0."],
  ["7.4", 1000, { p: 0.6 }, 2, "3.0", "Kelly who stops at the goal has a chance of 91.2%, and then 98.3%. At 1,000 only $7.0 \\times 10^{-5}$ is missing from 1. Kelly's cushion grows from 0.6 give-or-takes to 1.3, and then to 3.0."],
  ["7.4", 3, { p: 0.6 }, 3, "0%", "With three tosses left Kelly has no chance. With four it is 13.0%, whether Kelly stops or not"],
  ["7.4", 3, { p: 0.6 }, 4, "0%", "With three tosses left Kelly has no chance. With four it is 13.0%, whether Kelly stops or not"],
  ["7.4", 4, { p: 0.6 }, 3, "13.0%", "With three tosses left Kelly has no chance. With four it is 13.0%, whether Kelly stops or not"],
  ["7.4", 4, { p: 0.6 }, 4, "13.0%", "With three tosses left Kelly has no chance. With four it is 13.0%, whether Kelly stops or not"],
  ["7.4", 500, { p: 0.55 }, 3, "94.0%", "With 500 tosses left Kelly who stops at the goal has a chance of 94.0%, and with 1,000 it is 98.4%."],
  ["7.4", 1000, { p: 0.55 }, 3, "98.4%", "With 500 tosses left Kelly who stops at the goal has a chance of 94.0%, and with 1,000 it is 98.4%."],
  ["7.4", 1000, { p: 0.51 }, 3, "36.8%", "With 1,000 tosses left Kelly who stops at the goal has a chance of only 36.8%, and the best plan has 73.6%. The rule asks for 25,000 tosses. Slide there, and it is 98.5%."],
  ["7.4", 1000, { p: 0.51 }, 5, "73.6%", "With 1,000 tosses left Kelly who stops at the goal has a chance of only 36.8%, and the best plan has 73.6%. The rule asks for 25,000 tosses. Slide there, and it is 98.5%."],
  ["7.4", 25000, { p: 0.51 }, 3, "98.5%", "With 1,000 tosses left Kelly who stops at the goal has a chance of only 36.8%, and the best plan has 73.6%. The rule asks for 25,000 tosses. Slide there, and it is 98.5%."],
  ["7.4", 10, { p: 0.6 }, 0, "2 tails", "| 10 | 4 tails,<br>give or take 1.5 | 2 tails | 16.7% | 28.5% | 73.3% |"],
  ["7.4", 10, { p: 0.6 }, 4, "16.7%", "| 10 | 4 tails,<br>give or take 1.5 | 2 tails | 16.7% | 28.5% | 73.3% |"],
  ["7.4", 10, { p: 0.6 }, 3, "28.5%", "| 10 | 4 tails,<br>give or take 1.5 | 2 tails | 16.7% | 28.5% | 73.3% |"],
  ["7.4", 10, { p: 0.6 }, 5, "73.3%", "| 10 | 4 tails,<br>give or take 1.5 | 2 tails | 16.7% | 28.5% | 73.3% |"],
  ["7.4", 100, { p: 0.6 }, 0, "43 tails", "| 100 | 40 tails,<br>give or take 5 | 43 tails | 76.3% | 91.2% | 97.8% |"],
  ["7.4", 100, { p: 0.6 }, 4, "76.3%", "| 100 | 40 tails,<br>give or take 5 | 43 tails | 76.3% | 91.2% | 97.8% |"],
  ["7.4", 100, { p: 0.6 }, 3, "91.2%", "| 100 | 40 tails,<br>give or take 5 | 43 tails | 76.3% | 91.2% | 97.8% |"],
  ["7.4", 100, { p: 0.6 }, 5, "97.8%", "| 100 | 40 tails,<br>give or take 5 | 43 tails | 76.3% | 91.2% | 97.8% |"],
  ["7.4", 250, { p: 0.6 }, 0, "110 tails", "| 250 | 100 tails,<br>give or take 8 | 110 tails | 91.2% | 98.3% | 99.9% |"],
  ["7.4", 250, { p: 0.6 }, 4, "91.2%", "| 250 | 100 tails,<br>give or take 8 | 110 tails | 91.2% | 98.3% | 99.9% |"],
  ["7.4", 250, { p: 0.6 }, 3, "98.3%", "| 250 | 100 tails,<br>give or take 8 | 110 tails | 91.2% | 98.3% | 99.9% |"],
  ["7.4", 250, { p: 0.6 }, 5, "99.93%", "| 250 | 100 tails,<br>give or take 8 | 110 tails | 91.2% | 98.3% | 99.9% |"],
  ["7.4", 1000, { p: 0.6 }, 0, "447 tails", "| 1,000 | 400 tails,<br>give or take 15 | 447 tails | 99.9% | 99.99% | nearly 100% |"],
  ["7.4", 1000, { p: 0.6 }, 4, "99.9%", "| 1,000 | 400 tails,<br>give or take 15 | 447 tails | 99.9% | 99.99% | nearly 100% |"],
  ["7.4", 1000, { p: 0.6 }, 3, "1 − 7.0 × 10⁻⁵", "| 1,000 | 400 tails,<br>give or take 15 | 447 tails | 99.9% | 99.99% | nearly 100% |"],
  ["7.4", 100, { p: 0.6 }, 1, "49 tails", "**The best plan allows 49 tails.**"],
  ["7.4", 1000, { p: 0.6 }, 0, "447 tails", "| 447 tails |"],
  ["7.4", 1000, { p: 0.6 }, 1, "499 tails", "| 499 tails |"],
  ["7.4", 1000, { p: 0.6 }, 2, "3.0", "| 3.0 | grows like $\\sqrt{n}$ |"],
  ["7.4", 1000, { p: 0.6 }, 4, "99.9%", "| 99.9% | goes to 1 |"],
  ["7.4", 1000, { p: 0.6 }, 3, "1 − 7.0 × 10⁻⁵", "| 99.99% | goes to 1 |"],
  ["7.4", 1000, { p: 0.6 }, 5, "1 − 8.4 × 10⁻¹¹", "| $1 - 8.4 \\times 10^{-11}$ | goes to 1 |"],
  ["7.5", 100, { p: 0.6 }, 0, "36.6%", "The largest difference is 36.6%, then 18.7%, 8.2% and 3.3%."],
  ["7.5", 1000, { p: 0.6 }, 0, "18.7%", "The largest difference is 36.6%, then 18.7%, 8.2% and 3.3%."],
  ["7.5", 10000, { p: 0.6 }, 0, "8.2%", "The largest difference is 36.6%, then 18.7%, 8.2% and 3.3%."],
  ["7.5", 100000, { p: 0.6 }, 0, "3.3%", "The largest difference is 36.6%, then 18.7%, 8.2% and 3.3%."],
  ["7.5", 100, { p: 0.6 }, 2, "4: 37 to 40 tails", "From the hard start, 4 numbers of tails lie between the two allowances, then 7, 10 and 12."],
  ["7.5", 1000, { p: 0.6 }, 2, "7: 394 to 400 tails", "From the hard start, 4 numbers of tails lie between the two allowances, then 7, 10 and 12."],
  ["7.5", 10000, { p: 0.6 }, 2, "10: 3,991 to 4,000 tails", "From the hard start, 4 numbers of tails lie between the two allowances, then 7, 10 and 12."],
  ["7.5", 100000, { p: 0.6 }, 2, "12: 39,989 to 40,000 tails", "From the hard start, 4 numbers of tails lie between the two allowances, then 7, 10 and 12."],
  ["7.5", 3, { p: 0.6 }, 0, "64.8%", "The largest difference is 64.8%, then 69.1%, and then 67.4%."],
  ["7.5", 4, { p: 0.6 }, 0, "69.1%", "The largest difference is 64.8%, then 69.1%, and then 67.4%."],
  ["7.5", 5, { p: 0.6 }, 0, "67.4%", "The largest difference is 64.8%, then 69.1%, and then 67.4%."],
  ["7.5", 1000, { p: 0.51 }, 2, "28: 463 to 490 tails", "28 with 1,000 tosses, 44 with 10,000, and 70 with 100,000"],
  ["7.5", 100000, { p: 0.51 }, 0, "17.5%", "it is 53.0% with 1,000 tosses, 33.3% with 10,000, and still 17.5% with 100,000"],
  ["7.5", 100000, { p: 0.6 }, 1, "$2.6 × 10⁻⁸⁷⁴", "| $\\$2.6 \\times 10^{-874}$ | goes to \\$0 |"],
  ["7.5", 100000, { p: 0.6 }, 2, "12: 39,989 to 40,000 tails", "| from Kelly's allowance $+ 1$ up to $nq$ | 12 |"],
  ["7.5", 100000, { p: 0.6 }, 3, "0.26%", "| 0.26% | shrinks like $1/\\sqrt{n}$ |"],
  ["7.5", 100000, { p: 0.6 }, 4, "3.09%", "| 3.09% | goes to 0, like"],
  ["7.5", 100000, { p: 0.6 }, 0, "3.3%", "| 3.3% | goes to 0: Breiman's last theorem |"],
  ["7.5", 1000, { p: 0.51 }, 0, "53.0%", "With 1,000 tosses left the largest difference is 53.0%, and with 100,000 it is still 17.5%."],
  ["7.5", 100000, { p: 0.51 }, 0, "17.5%", "With 1,000 tosses left the largest difference is 53.0%, and with 100,000 it is still 17.5%."],
  ["7.5", 100, { p: 0.6 }, 2, "4: 37 to 40 tails", "| 100 | 40 tails | 36 tails | 37 to 40:<br>4 numbers | 8.1% | 32% |"],
  ["7.5", 100, { p: 0.6 }, 3, "8.12%", "| 100 | 40 tails | 36 tails | 37 to 40:<br>4 numbers | 8.1% | 32% |"],
  ["7.5", 100, { p: 0.6 }, 4, "32.49%", "| 100 | 40 tails | 36 tails | 37 to 40:<br>4 numbers | 8.1% | 32% |"],
  ["7.5", 1000, { p: 0.6 }, 2, "7: 394 to 400 tails", "| 1,000 | 400 tails | 393 tails | 394 to 400:<br>7 numbers | 2.6% | 18% |"],
  ["7.5", 1000, { p: 0.6 }, 3, "2.57%", "| 1,000 | 400 tails | 393 tails | 394 to 400:<br>7 numbers | 2.6% | 18% |"],
  ["7.5", 1000, { p: 0.6 }, 4, "18.02%", "| 1,000 | 400 tails | 393 tails | 394 to 400:<br>7 numbers | 2.6% | 18% |"],
  ["7.5", 10000, { p: 0.6 }, 2, "10: 3,991 to 4,000 tails", "| 10,000 | 4,000 tails | 3,990 tails | 3,991 to 4,000:<br>10 numbers | 0.81% | 8% |"],
  ["7.5", 10000, { p: 0.6 }, 3, "0.81%", "| 10,000 | 4,000 tails | 3,990 tails | 3,991 to 4,000:<br>10 numbers | 0.81% | 8% |"],
  ["7.5", 10000, { p: 0.6 }, 4, "8.14%", "| 10,000 | 4,000 tails | 3,990 tails | 3,991 to 4,000:<br>10 numbers | 0.81% | 8% |"],
  ["7.5", 100, { p: 0.6 }, 1, "$28.44", "That is \\$28.44, the price of all the tickets with at most 40 tails."],
  ["8.1", 100, { a: 0.5, b: 0.3 }, 1, "+0.0101", "If you bet the chances, that is $e^{0.0101 n}$."],
  ["8.1", 100, { a: 0.5, b: 0.3 }, 2, "×7.24", "| $\\times 7.24$ | $\\times 2.74$ | 0.76 |"],
  ["8.1", 100, { a: 0.5, b: 0.3 }, 3, "×2.74", "| $\\times 7.24$ | $\\times 2.74$ | 0.76 |"],
  ["8.1", 100, { a: 0, b: 1 }, 4, "5.2 × 10⁻⁵³", "| $\\times 8.3 \\times 10^7$ | 0 | $5.2 \\times 10^{-53}$ |"],
  ["8.1", 100, { a: 0.4, b: 0.5 }, 2, "×2,200", "| $\\times 2{,}200$ | $\\times 0.00017$ | 0.067 |"],
  ["8.1", 100, { a: 0.5, b: 0.3 }, 4, "0.76", "If you bet the chances, you are ahead after 100 races in 76 games out of 100, and after 1,000 races in 99."],
  ["8.1", 1000, { a: 0.5, b: 0.3 }, 4, "0.99", "If you bet the chances, you are ahead after 100 races in 76 games out of 100, and after 1,000 races in 99."],
  ["8.1", 1000, { a: 0.4, b: 0.5 }, 4, "8.9 × 10⁻⁷", "after 1,000 races, fewer than one in a million of the gamblers who bet like that are ahead."],
  ["8.1", 100, { a: 0.5, b: 0.3 }, 1, "+0.0101", "The lab starts with 50%, 30% and 20%, and a growth rate of +0.0101."],
  ["8.1", 100, { a: 0, b: 1 }, 2, "×8.3 × 10⁷", "After 100 races it is $\\times 8.3 \\times 10^{7}$. But the gambler in the middle holds nothing."],
  ["8.1", 100, { a: 0, b: 1 }, 3, "0", "After 100 races it is $\\times 8.3 \\times 10^{7}$. But the gambler in the middle holds nothing."],
  ["8.1", 100, { a: 0.5, b: 0.25 }, 1, "0.0000", "Now every horse gives you back what you had, and nothing ever moves."],
  ["8.1", 100, { a: 0.5, b: 0.25 }, 2, "×1.00", "Now every horse gives you back what you had, and nothing ever moves."],
  ["8.1", 100, { a: 0.5, b: 0.25 }, 3, "×1.00", "Now every horse gives you back what you had, and nothing ever moves."],
  ["8.1", 100, { a: 0.5, b: 0.25 }, 4, "0", "Now every horse gives you back what you had, and nothing ever moves."],
  ["8.1", 100, { a: 0.5, b: 0.3 }, 4, "0.76", "it is 0.76 after 100 races, 0.99 after 1,000, and $1 - 5.4 \\times 10^{-13}$ after 10,000."],
  ["8.1", 1000, { a: 0.5, b: 0.3 }, 4, "0.99", "it is 0.76 after 100 races, 0.99 after 1,000, and $1 - 5.4 \\times 10^{-13}$ after 10,000."],
  ["8.1", 10000, { a: 0.5, b: 0.3 }, 4, "1 − 5.4 × 10⁻¹³", "it is 0.76 after 100 races, 0.99 after 1,000, and $1 - 5.4 \\times 10^{-13}$ after 10,000."],
  ["8.1", 100, { a: 0.4, b: 0.5 }, 1, "−0.0869", "| \\$40, \\$50, \\$10 | 1.08 | −0.087 | $\\times 2{,}200$ | $\\times 0.00017$ | 0.067 |"],
  ["8.1", 100, { a: 0.4, b: 0.5 }, 3, "×0.00017", "| \\$40, \\$50, \\$10 | 1.08 | −0.087 | $\\times 2{,}200$ | $\\times 0.00017$ | 0.067 |"],
  ["8.1", 100, { a: 0.4, b: 0.5 }, 4, "0.067", "| \\$40, \\$50, \\$10 | 1.08 | −0.087 | $\\times 2{,}200$ | $\\times 0.00017$ | 0.067 |"],
  ["8.2", 100, { p: 0.6, g: 0.55 }, 2, "+0.0150", "| 0.0150 on average |"],
  ["8.2", 100, { p: 0.6, g: 0.55 }, 3, "0.94", "| 0.94 after 100 tosses |"],
  ["8.2", 100, { p: 0.6, g: 0.55 }, 3, "0.94", "With 100 tosses the chance that it is below the Market's is 0.94, and with 1,000 tosses there is hardly any doubt left."],
  ["8.2", 1000, { p: 0.6, g: 0.55 }, 3, "1 − 9.2 × 10⁻⁷", "With 100 tosses the chance that it is below the Market's is 0.94, and with 1,000 tosses there is hardly any doubt left."],
  ["8.2", 100, { p: 0.6, g: 0.55 }, 3, "0.94", "After 100 tosses the model's log-loss is below the Market's in 94 games out of 100."],
  ["8.2", 100, { p: 0.6, g: 0.6 }, 3, "0.82", "after 100 tosses it is below the Market's in only 82 games out of 100."],
  ["8.2", 100, { p: 0.6, g: 0.7 }, 3, "0.46", "But after 100 tosses its log-loss is below the Market's in 46 games out of 100, and after 10,000 tosses still in 28."],
  ["8.2", 10000, { p: 0.6, g: 0.7 }, 3, "0.28", "But after 100 tosses its log-loss is below the Market's in 46 games out of 100, and after 10,000 tosses still in 28."],
  ["8.2", 100, { p: 0.6, g: 0.7 }, 1, "0.6956 ± 0.0415", "Its log-loss settles at 0.6956, just above the Market's 0.6931. But the chance that it is below the Market's is still 0.46 with 100 tosses, 0.44 with 1,000, 0.28 with 10,000 and 0.031 with 100,000."],
  ["8.2", 100, { p: 0.6, g: 0.7 }, 3, "0.46", "Its log-loss settles at 0.6956, just above the Market's 0.6931. But the chance that it is below the Market's is still 0.46 with 100 tosses, 0.44 with 1,000, 0.28 with 10,000 and 0.031 with 100,000."],
  ["8.2", 1000, { p: 0.6, g: 0.7 }, 3, "0.44", "Its log-loss settles at 0.6956, just above the Market's 0.6931. But the chance that it is below the Market's is still 0.46 with 100 tosses, 0.44 with 1,000, 0.28 with 10,000 and 0.031 with 100,000."],
  ["8.2", 10000, { p: 0.6, g: 0.7 }, 3, "0.28", "Its log-loss settles at 0.6956, just above the Market's 0.6931. But the chance that it is below the Market's is still 0.46 with 100 tosses, 0.44 with 1,000, 0.28 with 10,000 and 0.031 with 100,000."],
  ["8.2", 100000, { p: 0.6, g: 0.7 }, 3, "0.031", "Its log-loss settles at 0.6956, just above the Market's 0.6931. But the chance that it is below the Market's is still 0.46 with 100 tosses, 0.44 with 1,000, 0.28 with 10,000 and 0.031 with 100,000."],
  ["8.2", 100, { p: 0.7, g: 0.6 }, 2, "+0.0607", "The careful one grows by 0.0607 a toss, and the sure one by 0.0541."],
  ["8.2", 100, { p: 0.7, g: 0.8 }, 2, "+0.0541", "The careful one grows by 0.0607 a toss, and the sure one by 0.0541."],
  ["8.2", 100, { p: 0.7, g: 0.6 }, 3, "0.9989", "the careful one is below the Market's log-loss in 0.9989 of the games, the sure one in only 0.78."],
  ["8.2", 100, { p: 0.7, g: 0.8 }, 3, "0.78", "the careful one is below the Market's log-loss in 0.9989 of the games, the sure one in only 0.78."],
  ["8.2", 100, { p: 0.6, g: 0.55 }, 1, "0.6781 ± 0.0098", "0.0098 after 100 tosses, 0.0031 after 1,000, and 0.0010 after 10,000."],
  ["8.2", 1000, { p: 0.6, g: 0.55 }, 1, "0.6781 ± 0.0031", "0.0098 after 100 tosses, 0.0031 after 1,000, and 0.0010 after 10,000."],
  ["8.2", 10000, { p: 0.6, g: 0.55 }, 1, "0.6781 ± 0.0010", "0.0098 after 100 tosses, 0.0031 after 1,000, and 0.0010 after 10,000."],
  ["8.2", 100, { p: 0.6, g: 0.55 }, 3, "0.94", "goes to 1: 0.94 after 100 tosses, and $1 - 9.2 \\times 10^{-7}$ after 1,000."],
  ["8.2", 1000, { p: 0.6, g: 0.55 }, 3, "1 − 9.2 × 10⁻⁷", "goes to 1: 0.94 after 100 tosses, and $1 - 9.2 \\times 10^{-7}$ after 1,000."],
  ["8.3", 336, {}, 0, "×9,356", "In the stretch in the middle \\$1 became ×9,356, and in the worst one $\\times 3.0 \\times 10^{-12}$."],
  ["8.3", 336, {}, 1, "×3.0 × 10⁻¹²", "In the stretch in the middle \\$1 became ×9,356, and in the worst one $\\times 3.0 \\times 10^{-12}$."],
  ["8.3", 48, {}, 0, "×4.26", "| ×4.26 | ×9,356 | $\\times 1.5 \\times 10^{11}$ | $\\times 1.4 \\times 10^{23}$ |"],
  ["8.3", 1000, {}, 0, "×1.5 × 10¹¹", "| ×4.26 | ×9,356 | $\\times 1.5 \\times 10^{11}$ | $\\times 1.4 \\times 10^{23}$ |"],
  ["8.3", 2000, {}, 0, "×1.4 × 10²³", "| ×4.26 | ×9,356 | $\\times 1.5 \\times 10^{11}$ | $\\times 1.4 \\times 10^{23}$ |"],
  ["8.3", 1000, {}, 1, "×7.1 × 10⁻¹³", "| $\\times 7.1 \\times 10^{-13}$ | ×2.21 |"],
  ["8.3", 336, {}, 0, "×9,356", "In the stretch in the middle \\$1 became ×9,356, and in the worst one $\\times 3.0 \\times 10^{-12}$. Your money shrank in 13.3% of the stretches. The bell curve treats the steps as independent, and it says 5.4%."],
  ["8.3", 336, {}, 1, "×3.0 × 10⁻¹²", "In the stretch in the middle \\$1 became ×9,356, and in the worst one $\\times 3.0 \\times 10^{-12}$. Your money shrank in 13.3% of the stretches. The bell curve treats the steps as independent, and it says 5.4%."],
  ["8.3", 336, {}, 2, "13.3%", "In the stretch in the middle \\$1 became ×9,356, and in the worst one $\\times 3.0 \\times 10^{-12}$. Your money shrank in 13.3% of the stretches. The bell curve treats the steps as independent, and it says 5.4%."],
  ["8.3", 336, {}, 3, "5.4%", "In the stretch in the middle \\$1 became ×9,356, and in the worst one $\\times 3.0 \\times 10^{-12}$. Your money shrank in 13.3% of the stretches. The bell curve treats the steps as independent, and it says 5.4%."],
  ["8.3", 1, {}, 2, "42.1%", "You lost money in 42.1% of them."],
  ["8.3", 1000, {}, 2, "3.8%", "The share of the stretches that shrank falls to 3.8%, and then to 0%."],
  ["8.3", 2000, {}, 2, "0%", "The share of the stretches that shrank falls to 3.8%, and then to 0%."],
  ["8.3", 1000, {}, 2, "3.8%", "only 3.8% of them lost money."],
  ["8.3", 48, {}, 2, "28.6%", "| Stretches in which your money shrank | the share with $\\overline{w}_n < 0$ | 28.6% | 13.3% | 3.8% | 0% |"],
  ["8.3", 336, {}, 2, "13.3%", "| Stretches in which your money shrank | the share with $\\overline{w}_n < 0$ | 28.6% | 13.3% | 3.8% | 0% |"],
  ["8.3", 1000, {}, 2, "3.8%", "| Stretches in which your money shrank | the share with $\\overline{w}_n < 0$ | 28.6% | 13.3% | 3.8% | 0% |"],
  ["8.3", 2000, {}, 2, "0%", "| Stretches in which your money shrank | the share with $\\overline{w}_n < 0$ | 28.6% | 13.3% | 3.8% | 0% |"],
  ["8.3", 48, {}, 3, "27%", "| The same, if the steps came from a bag | the bell curve's chance below $-\\sqrt{n}\\,\\overline{w}/s$ | 27% | 5.4% | 0.28% | $4.4 \\times 10^{-5}$ |"],
  ["8.3", 336, {}, 3, "5.4%", "| The same, if the steps came from a bag | the bell curve's chance below $-\\sqrt{n}\\,\\overline{w}/s$ | 27% | 5.4% | 0.28% | $4.4 \\times 10^{-5}$ |"],
  ["8.3", 1000, {}, 3, "0.28%", "| The same, if the steps came from a bag | the bell curve's chance below $-\\sqrt{n}\\,\\overline{w}/s$ | 27% | 5.4% | 0.28% | $4.4 \\times 10^{-5}$ |"],
  ["8.3", 2000, {}, 3, "4.4 × 10⁻⁵", "| The same, if the steps came from a bag | the bell curve's chance below $-\\sqrt{n}\\,\\overline{w}/s$ | 27% | 5.4% | 0.28% | $4.4 \\times 10^{-5}$ |"],
  ["8.3", 48, {}, 1, "×0.0000015", "| In the worst stretch | $e^{n \\overline{w}_n}$ | $\\times 1.5 \\times 10^{-6}$ | $\\times 3.0 \\times 10^{-12}$ | $\\times 7.1 \\times 10^{-13}$ | ×2.21 |"],
  ["8.3", 2000, {}, 1, "×2.21", "| In the worst stretch | $e^{n \\overline{w}_n}$ | $\\times 1.5 \\times 10^{-6}$ | $\\times 3.0 \\times 10^{-12}$ | $\\times 7.1 \\times 10^{-13}$ | ×2.21 |"],
  ["8.4", 1000, { p: 0.9, e: 4 }, 2, "1 − 3.6 × 10⁻⁵¹", "| $1 - 3.6 \\times 10^{-51}$ |"],
  ["8.4", 10, { p: 0.9, e: 10 }, 0, "+0.0015", "Your growth rate is just above 0."],
  ["8.4", 10, { p: 0.9, e: 10 }, 2, "0.74", "The chance of ending ahead is 0.74. Now slide $n$ up. With 1,000 bets the chance is 0.53, and with 100,000 it is still only 0.59."],
  ["8.4", 1000, { p: 0.9, e: 10 }, 2, "0.53", "The chance of ending ahead is 0.74. Now slide $n$ up. With 1,000 bets the chance is 0.53, and with 100,000 it is still only 0.59."],
  ["8.4", 100000, { p: 0.9, e: 10 }, 2, "0.59", "The chance of ending ahead is 0.74. Now slide $n$ up. With 1,000 bets the chance is 0.53, and with 100,000 it is still only 0.59."],
  ["8.4", 10, { p: 0.9, e: 4 }, 0, "+0.3681", "The growth rate jumps to +0.3681, and after ten bets the gambler in the middle holds ×39.7."],
  ["8.4", 10, { p: 0.9, e: 4 }, 1, "×39.7", "The growth rate jumps to +0.3681, and after ten bets the gambler in the middle holds ×39.7."],
  ["8.4", 10, { p: 0.9, e: 10 }, 3, "1 − g = 0.099%", "0.099% if you are right 90% of the time, 3.6% at 80%, and 31% at 60%."],
  ["8.4", 10, { p: 0.8, e: 10 }, 3, "1 − g = 3.6%", "0.099% if you are right 90% of the time, 3.6% at 80%, and 31% at 60%."],
  ["8.4", 10, { p: 0.6, e: 10 }, 3, "1 − g = 31%", "0.099% if you are right 90% of the time, 3.6% at 80%, and 31% at 60%."],
  ["8.4", 10, { p: 0.9, e: 4 }, 0, "+0.3681", "| **90%** | 10% | ×1.8 | ×0.2 | **+0.3681** |"],
  ["8.4", 10, { p: 0.9, e: 7 }, 0, "+0.2236", "| 99% | 1% | ×1.98 | ×0.02 | +0.2236 |"],
  ["8.4", 10, { p: 0.9, e: 10 }, 0, "+0.0015", "| 99.9% | 0.1% | ×1.998 | ×0.002 | +0.0015 |"],
  ["8.4", 10, { p: 0.9, e: 13 }, 0, "−0.2280", "| 99.99% | 0.01% | ×1.9998 | ×0.0002 | −0.2280 |"],
  ["8.4", 100, { p: 0.9, e: 10 }, 2, "0.58", "it is 0.58 after 100 bets, 0.53 after 1,000, and still 0.59 after 100,000."],
  ["8.4", 1000, { p: 0.9, e: 10 }, 2, "0.53", "it is 0.58 after 100 bets, 0.53 after 1,000, and still 0.59 after 100,000."],
  ["8.4", 100000, { p: 0.9, e: 10 }, 2, "0.59", "it is 0.58 after 100 bets, 0.53 after 1,000, and still 0.59 after 100,000."],
  ["8.4", 100, { p: 0.9, e: 13 }, 2, "0.21", "and the chance goes to 0: 0.21 after 100 bets, and 0.0038 after 1,000."],
  ["8.4", 1000, { p: 0.9, e: 13 }, 2, "0.0038", "and the chance goes to 0: 0.21 after 100 bets, and 0.0038 after 1,000."],
  ["8.4", 100, { p: 0.9, e: 4 }, 2, "1 − 1.2 × 10⁻⁶", "| $1 - 1.2 \\times 10^{-6}$ | 0.58 | 0.21 |"],
  ["8.4", 100, { p: 0.9, e: 10 }, 2, "0.58", "| $1 - 1.2 \\times 10^{-6}$ | 0.58 | 0.21 |"],
  ["8.4", 100, { p: 0.9, e: 13 }, 2, "0.21", "| $1 - 1.2 \\times 10^{-6}$ | 0.58 | 0.21 |"],
  ["8.5", 10, { g: 0.145, p: 0.275 }, 0, "11.1 points", "| 11.1 points | 3.5 points | 1.0 points |"],
  ["8.5", 10, { g: 0.145, p: 0.275 }, 2, "1.2", "| 1.2 | 3.7 | 12.8 |"],
  ["8.5", 100, { g: 0.145, p: 0.275 }, 1, "19.0% to 36.0%", "| 0.0% to 60.0% | 19.0% to 36.0% | 25.0% to 30.1% |"],
  ["8.5", 1200, { g: 0.145, p: 0.275 }, 1, "25.0% to 30.1%", "| 0.0% to 60.0% | 19.0% to 36.0% | 25.0% to 30.1% |"],
  ["8.5", 100, { g: 0.5, p: 0.5 }, 2, "0", "The miss is 0."],
  ["8.5", 100, { g: 0.145, p: 0.275 }, 2, "3.7", "The miss is 3.7 give-or-takes on average, and the test says \"not luck\" with the chance 0.91. In a group of 10 bets, the chance is only 0.29."],
  ["8.5", 100, { g: 0.145, p: 0.275 }, 3, "0.91", "The miss is 3.7 give-or-takes on average, and the test says \"not luck\" with the chance 0.91. In a group of 10 bets, the chance is only 0.29."],
  ["8.5", 10, { g: 0.145, p: 0.275 }, 3, "0.29", "The miss is 3.7 give-or-takes on average, and the test says \"not luck\" with the chance 0.91. In a group of 10 bets, the chance is only 0.29."],
  ["8.5", 100, { g: 0.5, p: 0.5 }, 3, "0.035", "Still the test says \"not luck\" with the chance 0.035 in a group of 100 bets, 0.046 in a group of 1,000, and 0.044 in a group of 10,000."],
  ["8.5", 1000, { g: 0.5, p: 0.5 }, 3, "0.046", "Still the test says \"not luck\" with the chance 0.035 in a group of 100 bets, 0.046 in a group of 1,000, and 0.044 in a group of 10,000."],
  ["8.5", 10000, { g: 0.5, p: 0.5 }, 3, "0.044", "Still the test says \"not luck\" with the chance 0.035 in a group of 100 bets, 0.046 in a group of 1,000, and 0.044 in a group of 10,000."],
  ["8.5", 100, { g: 0.5, p: 0.52 }, 3, "0.05", "In a group of 100 the test catches it with the chance 0.05, and in a group of 600 with 0.15. Keep sliding, and at 10,000 bets it is 0.98."],
  ["8.5", 600, { g: 0.5, p: 0.52 }, 3, "0.15", "In a group of 100 the test catches it with the chance 0.05, and in a group of 600 with 0.15. Keep sliding, and at 10,000 bets it is 0.98."],
  ["8.5", 10000, { g: 0.5, p: 0.52 }, 3, "0.98", "In a group of 100 the test catches it with the chance 0.05, and in a group of 600 with 0.15. Keep sliding, and at 10,000 bets it is 0.98."],
  ["8.5", 100, { g: 0.5, p: 0.52 }, 3, "0.05", "In a group of 100 bets the test catches this with the chance 0.05, hardly more often than it accuses a calibrated forecaster. In a group of 10,000 bets the chance is 0.98."],
  ["8.5", 10000, { g: 0.5, p: 0.52 }, 3, "0.98", "In a group of 100 bets the test catches this with the chance 0.05, hardly more often than it accuses a calibrated forecaster. In a group of 10,000 bets the chance is 0.98."],
  ["8.5", 1200, { g: 0.145, p: 0.275 }, 2, "12.8", "the miss is 12.8 give-or-takes, and the test says \"not luck\" with the chance $1 - 1.8 \\times 10^{-19}$."],
  ["8.5", 1200, { g: 0.145, p: 0.275 }, 3, "1 − 1.8 × 10⁻¹⁹", "the miss is 12.8 give-or-takes, and the test says \"not luck\" with the chance $1 - 1.8 \\times 10^{-19}$."],
  ["8.5", 100, { g: 0.145, p: 0.275 }, 0, "3.5 points", "| 11.1 points | 3.5 points | 1.0 points |"],
  ["8.5", 1200, { g: 0.145, p: 0.275 }, 0, "1.0 points", "| 11.1 points | 3.5 points | 1.0 points |"],
  ["8.5", 10, { g: 0.145, p: 0.275 }, 1, "0.0% to 60.0%", "| 0.0% to 60.0% | 19.0% to 36.0% | 25.0% to 30.1% |"],
  ["8.6", 10, { th: 0.5 }, 0, "89.95%", "You bet as if UP had 89.95%, the average of 99.9% and the Market's 80%."],
  ["8.6", 100, { th: 0.65 }, 1, "+0.1438", "It is largest at 65%, +0.1438."],
  ["8.6", 100, { th: 0.6 }, 1, "+0.1427", "It is largest at 65%, +0.1438."],
  ["8.6", 100, { th: 0.7 }, 1, "+0.1426", "It is largest at 65%, +0.1438."],
  ["8.6", 100, { th: 1 }, 1, "−0.1913", "| −0.1913 | +0.1438 | +0.1347 | +0.0889 |"],
  ["8.6", 100, { th: 0.5 }, 1, "+0.1347", "| −0.1913 | +0.1438 | +0.1347 | +0.0889 |"],
  ["8.6", 100, { th: 0.25 }, 1, "+0.0889", "| −0.1913 | +0.1438 | +0.1347 | +0.0889 |"],
  ["8.6", 100, { th: 0.65 }, 2, "×1.6 × 10¹²", "| $\\times 3.8 \\times 10^{17}$ | $\\times 1.6 \\times 10^{12}$ | $\\times 4.7 \\times 10^{9}$ | ×127,526 |"],
  ["8.6", 100, { th: 0.5 }, 2, "×4.7 × 10⁹", "| $\\times 3.8 \\times 10^{17}$ | $\\times 1.6 \\times 10^{12}$ | $\\times 4.7 \\times 10^{9}$ | ×127,526 |"],
  ["8.6", 100, { th: 0.25 }, 2, "×127,526", "| $\\times 3.8 \\times 10^{17}$ | $\\times 1.6 \\times 10^{12}$ | $\\times 4.7 \\times 10^{9}$ | ×127,526 |"],
  ["8.6", 100, { th: 1 }, 3, "×4.9 × 10⁻⁹", "| $\\times 4.9 \\times 10^{-9}$ | $\\times 1.8 \\times 10^{6}$ | ×710,963 | ×7,270 |"],
  ["8.6", 100, { th: 0.5 }, 3, "×710,963", "| $\\times 4.9 \\times 10^{-9}$ | $\\times 1.8 \\times 10^{6}$ | ×710,963 | ×7,270 |"],
  ["8.6", 100, { th: 0.25 }, 3, "×7,270", "| $\\times 4.9 \\times 10^{-9}$ | $\\times 1.8 \\times 10^{6}$ | ×710,963 | ×7,270 |"],
  ["8.6", 100, { th: 0.25 }, 4, "1 − 6.7 × 10⁻⁶", "| 0.14 | 0.9974 | $1 - 3.1 \\times 10^{-4}$ | $1 - 6.7 \\times 10^{-6}$ |"],
  ["8.6", 1000, { th: 0.65 }, 4, "1 − 2.2 × 10⁻¹⁸", "| $1.6 \\times 10^{-4}$ | $1 - 2.2 \\times 10^{-18}$ | $1 - 1.0 \\times 10^{-27}$ | $1 - 2.6 \\times 10^{-43}$ |"],
  ["8.6", 1000, { th: 0.5 }, 4, "1 − 1.0 × 10⁻²⁷", "| $1.6 \\times 10^{-4}$ | $1 - 2.2 \\times 10^{-18}$ | $1 - 1.0 \\times 10^{-27}$ | $1 - 2.6 \\times 10^{-43}$ |"],
  ["8.6", 1000, { th: 0.25 }, 4, "1 − 2.6 × 10⁻⁴³", "| $1.6 \\times 10^{-4}$ | $1 - 2.2 \\times 10^{-18}$ | $1 - 1.0 \\times 10^{-27}$ | $1 - 2.6 \\times 10^{-43}$ |"],
  ["8.6", 10, { th: 1 }, 3, "×0.148", "The gambler in the middle holds ×0.148, the \\$14.77 of the ten bets, while the mean is ×57.3. Now slide $n$ to 1,000. The mean soars to $\\times 6.3 \\times 10^{175}$, and the chance of ending ahead falls to $1.6 \\times 10^{-4}$."],
  ["8.6", 10, { th: 1 }, 2, "×57.3", "The gambler in the middle holds ×0.148, the \\$14.77 of the ten bets, while the mean is ×57.3. Now slide $n$ to 1,000. The mean soars to $\\times 6.3 \\times 10^{175}$, and the chance of ending ahead falls to $1.6 \\times 10^{-4}$."],
  ["8.6", 1000, { th: 1 }, 2, "×6.3 × 10¹⁷⁵", "The gambler in the middle holds ×0.148, the \\$14.77 of the ten bets, while the mean is ×57.3. Now slide $n$ to 1,000. The mean soars to $\\times 6.3 \\times 10^{175}$, and the chance of ending ahead falls to $1.6 \\times 10^{-4}$."],
  ["8.6", 1000, { th: 1 }, 4, "1.6 × 10⁻⁴", "The gambler in the middle holds ×0.148, the \\$14.77 of the ten bets, while the mean is ×57.3. Now slide $n$ to 1,000. The mean soars to $\\times 6.3 \\times 10^{175}$, and the chance of ending ahead falls to $1.6 \\times 10^{-4}$."],
  ["8.6", 10, { th: 0.5 }, 3, "×3.85", "The gambler in the middle holds ×3.85, the \\$385 of @tbl-half, and the chance of ending ahead is 0.86."],
  ["8.6", 10, { th: 0.5 }, 4, "0.86", "The gambler in the middle holds ×3.85, the \\$385 of @tbl-half, and the chance of ending ahead is 0.86."],
  ["8.6", 100, { th: 0.65 }, 1, "+0.1438", "It is largest at 65%, +0.1438. At 95% it is still +0.0360, and at 100% it is −0.1913."],
  ["8.6", 100, { th: 0.95 }, 1, "+0.0360", "It is largest at 65%, +0.1438. At 95% it is still +0.0360, and at 100% it is −0.1913."],
  ["8.6", 100, { th: 1 }, 1, "−0.1913", "It is largest at 65%, +0.1438. At 95% it is still +0.0360, and at 100% it is −0.1913."],
  ["8.6", 10, { th: 1 }, 4, "0.38", "With the full bet it is 0.38 after 10 bets, 0.14 after 100, and $1.6 \\times 10^{-4}$ after 1,000. With half of it, it is 0.86, $1 - 3.1 \\times 10^{-4}$ and $1 - 1.0 \\times 10^{-27}$."],
  ["8.6", 100, { th: 1 }, 4, "0.14", "With the full bet it is 0.38 after 10 bets, 0.14 after 100, and $1.6 \\times 10^{-4}$ after 1,000. With half of it, it is 0.86, $1 - 3.1 \\times 10^{-4}$ and $1 - 1.0 \\times 10^{-27}$."],
  ["8.6", 1000, { th: 1 }, 4, "1.6 × 10⁻⁴", "With the full bet it is 0.38 after 10 bets, 0.14 after 100, and $1.6 \\times 10^{-4}$ after 1,000. With half of it, it is 0.86, $1 - 3.1 \\times 10^{-4}$ and $1 - 1.0 \\times 10^{-27}$."],
  ["8.6", 10, { th: 0.5 }, 4, "0.86", "With the full bet it is 0.38 after 10 bets, 0.14 after 100, and $1.6 \\times 10^{-4}$ after 1,000. With half of it, it is 0.86, $1 - 3.1 \\times 10^{-4}$ and $1 - 1.0 \\times 10^{-27}$."],
  ["8.6", 100, { th: 0.5 }, 4, "1 − 3.1 × 10⁻⁴", "With the full bet it is 0.38 after 10 bets, 0.14 after 100, and $1.6 \\times 10^{-4}$ after 1,000. With half of it, it is 0.86, $1 - 3.1 \\times 10^{-4}$ and $1 - 1.0 \\times 10^{-27}$."],
  ["8.6", 1000, { th: 0.5 }, 4, "1 − 1.0 × 10⁻²⁷", "With the full bet it is 0.38 after 10 bets, 0.14 after 100, and $1.6 \\times 10^{-4}$ after 1,000. With half of it, it is 0.86, $1 - 3.1 \\times 10^{-4}$ and $1 - 1.0 \\times 10^{-27}$."],
  ["8.6", 100, { th: 1 }, 4, "0.14", "| 0.14 | 0.9974 | $1 - 3.1 \\times 10^{-4}$ | $1 - 6.7 \\times 10^{-6}$ |"],
  ["8.6", 100, { th: 0.65 }, 4, "0.9974", "| 0.14 | 0.9974 | $1 - 3.1 \\times 10^{-4}$ | $1 - 6.7 \\times 10^{-6}$ |"],
  ["8.6", 100, { th: 0.5 }, 4, "1 − 3.1 × 10⁻⁴", "| 0.14 | 0.9974 | $1 - 3.1 \\times 10^{-4}$ | $1 - 6.7 \\times 10^{-6}$ |"],
  ["8.6", 100, { th: 1 }, 2, "×3.8 × 10¹⁷", "| $\\times 3.8 \\times 10^{17}$ | $\\times 1.6 \\times 10^{12}$ | $\\times 4.7 \\times 10^{9}$ | ×127,526 |"],
  ["8.6", 100, { th: 0.65 }, 3, "×1.8 × 10⁶", "| $\\times 4.9 \\times 10^{-9}$ | $\\times 1.8 \\times 10^{6}$ | ×710,963 | ×7,270 |"],
  ["8.6", 10, { th: 0.25 }, 3, "×2.43", "and about \\$243 at the end."],
  ["9.1", 252, {}, 0, "×1.14", "In the stretch in the middle \\$1 in stocks became ×1.14, and in the worst one ×0.526."],
  ["9.1", 252, {}, 1, "×0.526", "In the stretch in the middle \\$1 in stocks became ×1.14, and in the worst one ×0.526."],
  ["9.1", 3528, {}, 2, "0%", "At 14 years none did, and the worst stretch turned \\$1 into ×1.44."],
  ["9.1", 3528, {}, 1, "×1.44", "At 14 years none did, and the worst stretch turned \\$1 into ×1.44."],
  ["9.1", 252, {}, 0, "×1.14", "| $Z_n$ | ×1.14 | ×1.72 | ×2.32 | ×5.43 |"],
  ["9.1", 1260, {}, 0, "×1.72", "| $Z_n$ | ×1.14 | ×1.72 | ×2.32 | ×5.43 |"],
  ["9.1", 2520, {}, 0, "×2.32", "| $Z_n$ | ×1.14 | ×1.72 | ×2.32 | ×5.43 |"],
  ["9.1", 5040, {}, 0, "×5.43", "| $Z_n$ | ×1.14 | ×1.72 | ×2.32 | ×5.43 |"],
  ["9.1", 2520, {}, 1, "×0.652", "| $Z_n$ | ×0.526 | ×0.645 | ×0.652 | ×2.32 | beat savings from 3,569 days on |"],
  ["9.1", 5040, {}, 1, "×2.32", "| $Z_n$ | ×0.526 | ×0.645 | ×0.652 | ×2.32 | beat savings from 3,569 days on |"],
  ["9.1", 2520, {}, 2, "11.5%", "| 20.8% | 24.1% | 11.5% | 0% | 0% from 3,569 days on |"],
  ["9.1", 5040, {}, 2, "0%", "| 20.8% | 24.1% | 11.5% | 0% | 0% from 3,569 days on |"],
  ["9.1", 2520, {}, 3, "9.8%", "| 34% | 18% | 9.8% | 3.4% | goes to 0 |"],
  ["9.1", 5040, {}, 3, "3.4%", "| 34% | 18% | 9.8% | 3.4% | goes to 0 |"],
  ["9.1", 252, {}, 2, "20.8%", "Stocks did worse than savings in 20.8% of the stretches."],
  ["9.1", 1260, {}, 2, "24.1%", "Now stocks did worse in 24.1% of the stretches. The worst one turned \\$1 into ×0.645."],
  ["9.1", 1260, {}, 1, "×0.645", "Now stocks did worse in 24.1% of the stretches. The worst one turned \\$1 into ×0.645."],
  ["9.1", 3024, {}, 2, "17.6%", "At 12 years 17.6% of the stretches still lost to savings."],
  ["9.1", 1, {}, 2, "46.3%", "| Stretches in which they lost to savings | 46.3% | 36.3% | 20.8% | 24.1% | 11.5% | 0% |"],
  ["9.1", 21, {}, 2, "36.3%", "| Stretches in which they lost to savings | 46.3% | 36.3% | 20.8% | 24.1% | 11.5% | 0% |"],
  ["9.1", 252, {}, 2, "20.8%", "| Stretches in which they lost to savings | 46.3% | 36.3% | 20.8% | 24.1% | 11.5% | 0% |"],
  ["9.1", 1260, {}, 2, "24.1%", "| Stretches in which they lost to savings | 46.3% | 36.3% | 20.8% | 24.1% | 11.5% | 0% |"],
  ["9.1", 2520, {}, 2, "11.5%", "| Stretches in which they lost to savings | 46.3% | 36.3% | 20.8% | 24.1% | 11.5% | 0% |"],
  ["9.1", 3528, {}, 2, "0%", "| Stretches in which they lost to savings | 46.3% | 36.3% | 20.8% | 24.1% | 11.5% | 0% |"],
  ["9.1", 252, {}, 3, "34%", "The bell curve gives the chance of that: 34% for a year, 18% for five years, 9.8% for ten years and 3.4% for 20."],
  ["9.1", 1260, {}, 3, "18%", "The bell curve gives the chance of that: 34% for a year, 18% for five years, 9.8% for ten years and 3.4% for 20."],
  ["9.1", 2520, {}, 3, "9.8%", "The bell curve gives the chance of that: 34% for a year, 18% for five years, 9.8% for ten years and 3.4% for 20."],
  ["9.1", 5040, {}, 3, "3.4%", "The bell curve gives the chance of that: 34% for a year, 18% for five years, 9.8% for ten years and 3.4% for 20."],
  ["9.1", 252, {}, 3, "34%", "Over a year stocks lost to savings less often than the bell curve says, 20.8% against 34%. Over five years they lost more often, 24.1% against 18%."],
  ["9.1", 1260, {}, 3, "18%", "Over a year stocks lost to savings less often than the bell curve says, 20.8% against 34%. Over five years they lost more often, 24.1% against 18%."],
  ["9.2", 2520, { f: 1 }, 2, "×2.14", "The middle grows more slowly, to ×2.14, but the chance of being ahead rises to 0.90."],
  ["9.2", 2520, { f: 1 }, 3, "0.90", "The middle grows more slowly, to ×2.14, but the chance of being ahead rises to 0.90."],
  ["9.2", 100800, { f: 6 }, 3, "0.13", "Slide to 400 years, and the chance is 0.13."],
  ["9.2", 2520, { f: 1 }, 1, "×2.54", "| $[1 + (p - q)\\,fs]^n$ | ×2.54 | ×12.4 | ×266 | grows without limit |"],
  ["9.2", 2520, { f: 1 }, 0, "50.29%", "| $c(fs)$ | 50.29% | 50.79% | 51.76% |"],
  ["9.2", 2520, { f: 6 }, 2, "×0.539", "| $e^{n\\mu(fs; p)}$ | ×2.14 | ×3.52 | ×0.539 |"],
  ["9.2", 2520, { f: 1 }, 3, "0.90", "| $P\\bigl(N_n > c(fs)\\,n\\bigr)$ | 0.90 | 0.79 | 0.43 |"],
  ["9.2", 25200, { f: 1 }, 3, "1 − 2.1 × 10⁻⁵", "| $1 - 2.1 \\times 10^{-5}$ | 0.9941 | 0.29 |"],
  ["9.2", 25200, { f: 6 }, 3, "0.29", "| $1 - 2.1 \\times 10^{-5}$ | 0.9941 | 0.29 |"],
  ["9.2", 2520, { f: 2.7 }, 2, "×3.52", "The gambler in the middle has ×3.52, and the chance of being ahead of the savings account is 0.79."],
  ["9.2", 2520, { f: 2.7 }, 3, "0.79", "The gambler in the middle has ×3.52, and the chance of being ahead of the savings account is 0.79."],
  ["9.2", 2520, { f: 6 }, 1, "×266", "The mean is ×266, more than with any smaller stake. But the gambler in the middle has only ×0.539, so they have lost almost half against the savings account, and the chance of being ahead is 0.43."],
  ["9.2", 2520, { f: 6 }, 2, "×0.539", "The mean is ×266, more than with any smaller stake. But the gambler in the middle has only ×0.539, so they have lost almost half against the savings account, and the chance of being ahead is 0.43."],
  ["9.2", 2520, { f: 6 }, 3, "0.43", "The mean is ×266, more than with any smaller stake. But the gambler in the middle has only ×0.539, so they have lost almost half against the savings account, and the chance of being ahead is 0.43."],
  ["9.2", 2520, { f: 2 }, 3, "0.84", "5. Yes: 0.84 against Kelly's 0.79. But the middle holds more with Kelly's stake, ×3.52 against ×3.24."],
  ["9.2", 2520, { f: 2 }, 2, "×3.24", "5. Yes: 0.84 against Kelly's 0.79. But the middle holds more with Kelly's stake, ×3.52 against ×3.24."],
  ["9.2", 2520, { f: 2.7 }, 0, "50.79%", "| $c(fs)$ | 50.29% | 50.79% | 51.76% |"],
  ["9.2", 2520, { f: 6 }, 0, "51.76%", "| $c(fs)$ | 50.29% | 50.79% | 51.76% |"],
  ["9.2", 2520, { f: 2.7 }, 1, "×12.4", "| $[1 + (p - q)\\,fs]^n$ | ×2.54 | ×12.4 | ×266 | grows without limit |"],
  ["9.2", 2520, { f: 6 }, 1, "×266", "| $[1 + (p - q)\\,fs]^n$ | ×2.54 | ×12.4 | ×266 | grows without limit |"],
  ["9.2", 2520, { f: 1 }, 2, "×2.14", "| $e^{n\\mu(fs; p)}$ | ×2.14 | ×3.52 | ×0.539 |"],
  ["9.2", 2520, { f: 2.7 }, 2, "×3.52", "| $e^{n\\mu(fs; p)}$ | ×2.14 | ×3.52 | ×0.539 |"],
  ["9.2", 2520, { f: 2.7 }, 3, "0.79", "| $P\\bigl(N_n > c(fs)\\,n\\bigr)$ | 0.90 | 0.79 | 0.43 |"],
  ["9.2", 2520, { f: 6 }, 3, "0.43", "| $P\\bigl(N_n > c(fs)\\,n\\bigr)$ | 0.90 | 0.79 | 0.43 |"],
  ["9.2", 25200, { f: 2.7 }, 3, "0.9941", "| $1 - 2.1 \\times 10^{-5}$ | 0.9941 | 0.29 |"],
  ["9.2", 25200, { f: 6 }, 3, "0.29", "from 0.43 after ten years to 0.29 after 100."],
  ["9.3", 7, {}, 0, "give or take 204%", "The stake that they show is 270%, give or take 204%."],
  ["9.3", 7, {}, 1, "18%", "With the chance 18% it is 0% or less, or more than 540%"],
  ["9.3", 1, {}, 0, "give or take 539%", "| $1/(s\\sqrt{252}\\,\\sqrt{n})$ | 539% | 204% | 92% | 27% |"],
  ["9.3", 1, {}, 1, "62%", "| 62% | 18% | 0.34% | $1.0 \\times 10^{-23}$ | goes to 0 |"],
  ["9.3", 400, {}, 1, "1.0 × 10⁻²³", "| 62% | 18% | 0.34% | $1.0 \\times 10^{-23}$ | goes to 0 |"],
  ["9.3", 1, {}, 2, "−0.349", "| $\\text{top} - 1/(2n)$ | −0.349 | 0.080 | 0.136 | 0.150 |"],
  ["9.3", 7, {}, 2, "+0.080", "with seven years it grows at 0.090 on average, where the rule has 0.080."],
  ["9.3", 10, {}, 2, "+0.101", "With ten years you can expect +0.101 a year by the rule, as much as the holder has. With 34 it is +0.136, and the stake is still 270%, give or take 92%."],
  ["9.3", 10, {}, 3, "0.000", "With ten years you can expect +0.101 a year by the rule, as much as the holder has. With 34 it is +0.136, and the stake is still 270%, give or take 92%."],
  ["9.3", 34, {}, 2, "+0.136", "With ten years you can expect +0.101 a year by the rule, as much as the holder has. With 34 it is +0.136, and the stake is still 270%, give or take 92%."],
  ["9.3", 34, {}, 0, "give or take 92%", "With ten years you can expect +0.101 a year by the rule, as much as the holder has. With 34 it is +0.136, and the stake is still 270%, give or take 92%."],
  ["9.3", 400, {}, 0, "give or take 27%", "Give or take 27%, and you can expect +0.150, nearly the top of the hill."],
  ["9.3", 400, {}, 2, "+0.150", "Give or take 27%, and you can expect +0.150, nearly the top of the hill."],
  ["9.3", 7, {}, 0, "give or take 204%", "After the seven years before 2000 that is 204%, after our 34 years 92%, and after 400 years 27%."],
  ["9.3", 34, {}, 0, "give or take 92%", "After the seven years before 2000 that is 204%, after our 34 years 92%, and after 400 years 27%."],
  ["9.3", 400, {}, 0, "give or take 27%", "After the seven years before 2000 that is 204%, after our 34 years 92%, and after 400 years 27%."],
  ["9.3", 1, {}, 1, "62%", "It is 62% after one year, 18% after seven, and 0.34% after 34, and it goes to 0."],
  ["9.3", 7, {}, 1, "18%", "It is 62% after one year, 18% after seven, and 0.34% after 34, and it goes to 0."],
  ["9.3", 34, {}, 1, "0.34%", "It is 62% after one year, 18% after seven, and 0.34% after 34, and it goes to 0."],
  ["9.4", 1, { e: 3 }, 0, "0.47", "| 0.47 | 0.39 | 0.31 | 0.20 | goes to 0 |"],
  ["9.4", 10, { e: 3 }, 0, "0.39", "| 0.47 | 0.39 | 0.31 | 0.20 | goes to 0 |"],
  ["9.4", 1, { e: 3 }, 1, "0.52", "| 0.52 | 0.55 | 0.59 | 0.65 | goes to 1 |"],
  ["9.4", 10, { e: 3 }, 1, "0.55", "| 0.52 | 0.55 | 0.59 | 0.65 | goes to 1 |"],
  ["9.4", 1, { e: 3 }, 2, "0.53", "| 0.53 | 0.59 | 0.66 | 0.75 | goes to 1 |"],
  ["9.4", 10, { e: 3 }, 2, "0.59", "| 0.53 | 0.59 | 0.66 | 0.75 | goes to 1 |"],
  ["9.4", 100, { e: 3 }, 2, "0.75", "| 0.53 | 0.59 | 0.66 | 0.75 | goes to 1 |"],
  ["9.4", 34, { e: 3 }, 0, "0.31", "The believer is ahead of the savings account with the chance 0.31, the doubter with 0.59, and the holder with 0.66."],
  ["9.4", 34, { e: 3 }, 1, "0.59", "The believer is ahead of the savings account with the chance 0.31, the doubter with 0.59, and the holder with 0.66."],
  ["9.4", 34, { e: 3 }, 2, "0.66", "The believer is ahead of the savings account with the chance 0.31, the doubter with 0.59, and the holder with 0.66."],
  ["9.4", 100, { e: 3 }, 0, "0.20", "The believer's chance falls to 0.20 and then to 0.0035. The doubter's rises to 0.65 and then to 0.89."],
  ["9.4", 1000, { e: 3 }, 0, "0.0035", "The believer's chance falls to 0.20 and then to 0.0035. The doubter's rises to 0.65 and then to 0.89."],
  ["9.4", 100, { e: 3 }, 1, "0.65", "The believer's chance falls to 0.20 and then to 0.0035. The doubter's rises to 0.65 and then to 0.89."],
  ["9.4", 1000, { e: 3 }, 1, "0.89", "The believer's chance falls to 0.20 and then to 0.0035. The doubter's rises to 0.65 and then to 0.89."],
  ["9.4", 34, { e: 10 }, 0, "0.93", "The three chances are 0.93, 0.99 and 0.9915."],
  ["9.4", 34, { e: 10 }, 1, "0.99", "The three chances are 0.93, 0.99 and 0.9915."],
  ["9.4", 34, { e: 10 }, 2, "0.9915", "The three chances are 0.93, 0.99 and 0.9915."],
  ["9.4", 34, { e: 0 }, 0, "0.076", "after 34 years the believer is ahead with the chance 0.076, the doubter with 0.24, and the holder with 0.29."],
  ["9.4", 34, { e: 0 }, 1, "0.24", "after 34 years the believer is ahead with the chance 0.076, the doubter with 0.24, and the holder with 0.29."],
  ["9.4", 34, { e: 0 }, 2, "0.29", "after 34 years the believer is ahead with the chance 0.076, the doubter with 0.24, and the holder with 0.29."],
  ["9.4", 34, { e: 3 }, 3, "174%", "and that is $2 \\times 0.03/0.0344 = 174\\%$."],
  ["9.5", 21, {}, 0, "−3.207", "The average penalty is −3.207."],
  ["9.5", 5, {}, 0, "−2.822", "The penalty jumps to −2.822."],
  ["9.5", 5, {}, 0, "−2.822", "| −2.822 | −3.207 | −3.124 | −3.007 | settles at −3.027"],
  ["9.5", 5, {}, 1, "+0.385", "| +0.385 | 0 | +0.083 | +0.200 | settles at +0.180 |"],
  ["9.5", 252, {}, 1, "+0.083", "| +0.385 | 0 | +0.083 | +0.200 | settles at +0.180 |"],
  ["9.5", 1260, {}, 1, "+0.200", "| +0.385 | 0 | +0.083 | +0.200 | settles at +0.180 |"],
  ["9.5", 8515, {}, 1, "+0.180", "| +0.385 | 0 | +0.083 | +0.200 | settles at +0.180 |"],
  ["9.5", 5, {}, 3, "131.8 points", "| 131.8 points | 64.3 points | 18.6 points | 8.3 points |"],
  ["9.5", 252, {}, 3, "18.6 points", "| 131.8 points | 64.3 points | 18.6 points | 8.3 points |"],
  ["9.5", 1260, {}, 3, "8.3 points", "| 131.8 points | 64.3 points | 18.6 points | 8.3 points |"],
  ["9.5", 21, {}, 0, "−3.207", "The average penalty is −3.207. (It can be below 0. Only the differences count.) All the days so far have −3.027, so the month is better by 0.180."],
  ["9.5", 21, {}, 2, "−0.180", "The average penalty is −3.207. (It can be below 0. Only the differences count.) All the days so far have −3.027, so the month is better by 0.180."],
  ["9.5", 8515, {}, 0, "−3.027", "The average penalty is −3.207. (It can be below 0. Only the differences count.) All the days so far have −3.027, so the month is better by 0.180."],
  ["9.5", 252, {}, 0, "−3.124", "The penalty rises to −3.124, and then to −3.027."],
  ["9.5", 8515, {}, 0, "−3.027", "The penalty rises to −3.124, and then to −3.027."],
  ["9.5", 8515, {}, 3, "3.2 points", "your guess of the edge is now 3.2 points off, where it was 64.3 after a month."],
  ["9.5", 21, {}, 3, "64.3 points", "your guess of the edge is now 3.2 points off, where it was 64.3 after a month."],
  ["9.6", 252, {}, 0, "48.3%", "The follower grew faster in 48.3% of the real stretches and in 52% of the drawn pasts."],
  ["9.6", 252, {}, 1, "52%", "The follower grew faster in 48.3% of the real stretches and in 52% of the drawn pasts."],
  ["9.6", 1260, {}, 0, "62.6%", "The real share rises to 62.6% and 83.0%, and the drawn pasts to 60% and 65%."],
  ["9.6", 2520, {}, 0, "83.0%", "The real share rises to 62.6% and 83.0%, and the drawn pasts to 60% and 65%."],
  ["9.6", 1260, {}, 1, "60%", "The real share rises to 62.6% and 83.0%, and the drawn pasts to 60% and 65%."],
  ["9.6", 2520, {}, 1, "65%", "The real share rises to 62.6% and 83.0%, and the drawn pasts to 60% and 65%."],
  ["9.6", 252, {}, 3, "×0.996", "| | ×0.996 | ×1.06 | ×1.22 | ×1.53 | |"],
  ["9.6", 1260, {}, 3, "×1.06", "| | ×0.996 | ×1.06 | ×1.22 | ×1.53 | |"],
  ["9.6", 2520, {}, 3, "×1.22", "| | ×0.996 | ×1.06 | ×1.22 | ×1.53 | |"],
  ["9.6", 5040, {}, 3, "×1.53", "| | ×0.996 | ×1.06 | ×1.22 | ×1.53 | |"],
  ["9.6", 252, {}, 2, "×0.744", "| ×0.744 | ×0.653 | ×0.653 | ×0.775 | above 1 from 5,959 days on |"],
  ["9.6", 1260, {}, 2, "×0.653", "| ×0.744 | ×0.653 | ×0.653 | ×0.775 | above 1 from 5,959 days on |"],
  ["9.6", 2520, {}, 2, "×0.653", "| ×0.744 | ×0.653 | ×0.653 | ×0.775 | above 1 from 5,959 days on |"],
  ["9.6", 5040, {}, 2, "×0.775", "| ×0.744 | ×0.653 | ×0.653 | ×0.775 | above 1 from 5,959 days on |"],
  ["9.6", 5040, {}, 0, "85.3%", "| 48.3% | 62.6% | 83.0% | 85.3% | 100% from 5,959 days on |"],
  ["9.6", 5040, {}, 1, "72%", "| 52% | 60% | 65% | 72% | goes to 1, slowly |"],
  ["9.6", 6048, {}, 0, "100%", "From 24 years on the follower grew faster in every real stretch. But the drawn pasts say 74% and 77%"],
  ["9.6", 7560, {}, 0, "100%", "From 24 years on the follower grew faster in every real stretch. But the drawn pasts say 74% and 77%"],
  ["9.6", 6048, {}, 1, "74%", "From 24 years on the follower grew faster in every real stretch. But the drawn pasts say 74% and 77%"],
  ["9.6", 7560, {}, 1, "77%", "From 24 years on the follower grew faster in every real stretch. But the drawn pasts say 74% and 77%"],
  ["9.7", 34, { f: 1.325 }, 1, "0.95", "Now the chance is 0.95, and 33 years are enough to be 95% sure."],
  ["9.7", 34, { f: 1.325 }, 3, "33", "Now the chance is 0.95, and 33 years are enough to be 95% sure."],
  ["9.7", 10, { f: 0.6 }, 1, "0.13", "| 0.13 | 0.82 | 0.69 | 0.48 |"],
  ["9.7", 10, { f: 1.325 }, 1, "0.82", "| 0.13 | 0.82 | 0.69 | 0.48 |"],
  ["9.7", 10, { f: 2.65 }, 1, "0.69", "| 0.13 | 0.82 | 0.69 | 0.48 |"],
  ["9.7", 10, { f: 4.5 }, 1, "0.48", "| 0.13 | 0.82 | 0.69 | 0.48 |"],
  ["9.7", 34, { f: 0.6 }, 1, "0.02", "| 0.02 | 0.95 | 0.82 | 0.46 |"],
  ["9.7", 34, { f: 2.65 }, 1, "0.82", "| 0.02 | 0.95 | 0.82 | 0.46 |"],
  ["9.7", 106, { f: 0.6 }, 1, "1.4 × 10⁻⁴", "| $1.4 \\times 10^{-4}$ | 0.9983 | 0.95 | 0.43 |"],
  ["9.7", 106, { f: 1.325 }, 1, "0.9983", "| $1.4 \\times 10^{-4}$ | 0.9983 | 0.95 | 0.43 |"],
  ["9.7", 106, { f: 4.5 }, 1, "0.43", "| $1.4 \\times 10^{-4}$ | 0.9983 | 0.95 | 0.43 |"],
  ["9.7", 106, { f: 1.325 }, 3, "33", "| never | 33 | 106 | never |"],
  ["9.7", 106, { f: 2.65 }, 3, "106", "| never | 33 | 106 | never |"],
  ["9.7", 34, { f: 2.65 }, 1, "0.82", "You are ahead of the holder with the chance 0.82. To be 95% sure, you need 106 years."],
  ["9.7", 34, { f: 2.65 }, 3, "106", "You are ahead of the holder with the chance 0.82. To be 95% sure, you need 106 years."],
  ["9.7", 34, { f: 0.6 }, 1, "0.02", "After 34 years the chance is 0.02 and then 0.46, and both go to 0 as the years go on. You will never be 95% sure."],
  ["9.7", 34, { f: 4.5 }, 1, "0.46", "After 34 years the chance is 0.02 and then 0.46, and both go to 0 as the years go on. You will never be 95% sure."],
  ["9.7", 34, { f: 0.6 }, 3, "never", "After 34 years the chance is 0.02 and then 0.46, and both go to 0 as the years go on. You will never be 95% sure."],
  ["9.7", 34, { f: 4.5 }, 3, "never", "After 34 years the chance is 0.02 and then 0.46, and both go to 0 as the years go on. You will never be 95% sure."],
  ["9.7", 1, { f: 2.65 }, 1, "0.56", "After one year the chance is 56%, after ten years 69%, and after 34 years 82%. To be 95% sure, you have to play for 106 years."],
  ["9.7", 10, { f: 2.65 }, 1, "0.69", "After one year the chance is 56%, after ten years 69%, and after 34 years 82%. To be 95% sure, you have to play for 106 years."],
  ["9.7", 34, { f: 2.65 }, 1, "0.82", "After one year the chance is 56%, after ten years 69%, and after 34 years 82%. To be 95% sure, you have to play for 106 years."],
  ["9.7", 34, { f: 2.65 }, 3, "106", "After one year the chance is 56%, after ten years 69%, and after 34 years 82%. To be 95% sure, you have to play for 106 years."],
  ["10.1", 10, {}, 0, "×269", "| ×1.75 | ×5.36 | ×269 | ×23,619 | grows without limit |"],
  ["10.1", 10, {}, 2, "0", "| ×1.75 | \\$0 | \\$0 | \\$0 | \\$0 from 3 years on |"],
  ["10.1", 3, {}, 3, "×1.37", "| ×1.11 | ×1.37 | ×2.85 | ×6.58 | grows without limit, more slowly than the mean |"],
  ["10.1", 10, {}, 3, "×2.85", "| ×1.11 | ×1.37 | ×2.85 | ×6.58 | grows without limit, more slowly than the mean |"],
  ["10.1", 1, {}, 3, "×1.11", "| ×1.11 | ×1.37 | ×2.85 | ×6.58 | grows without limit, more slowly than the mean |"],
  ["10.1", 1, {}, 0, "×1.75", "All in the option, a dollar becomes \\$1.75 on average, and 0.72 of the gamblers hold anything."],
  ["10.1", 1, {}, 1, "0.72", "All in the option, a dollar becomes \\$1.75 on average, and 0.72 of the gamblers hold anything."],
  ["10.1", 3, {}, 0, "×5.36", "The average is ×5.36, but the chance of holding anything has fallen to 0.38. So the gambler in the middle holds nothing."],
  ["10.1", 3, {}, 1, "0.38", "The average is ×5.36, but the chance of holding anything has fallen to 0.38. So the gambler in the middle holds nothing."],
  ["10.1", 3, {}, 2, "0", "The average is ×5.36, but the chance of holding anything has fallen to 0.38. So the gambler in the middle holds nothing."],
  ["10.1", 18, {}, 0, "×23,619", "The average is ×23,619, and the chance of holding anything is 0.0029. If you are all in stocks, no slip takes everything, and the gambler in the middle holds ×6.58."],
  ["10.1", 18, {}, 1, "0.0029", "The average is ×23,619, and the chance of holding anything is 0.0029. If you are all in stocks, no slip takes everything, and the gambler in the middle holds ×6.58."],
  ["10.1", 18, {}, 3, "×6.58", "The average is ×23,619, and the chance of holding anything is 0.0029. If you are all in stocks, no slip takes everything, and the gambler in the middle holds ×6.58."],
  ["10.1", 3, {}, 1, "0.38", "After three years the chance of that is $(13/18)^3 = 38\\%$. After ten years it is 3.9%, and after 18 years 0.29%."],
  ["10.1", 10, {}, 1, "0.039", "After three years the chance of that is $(13/18)^3 = 38\\%$. After ten years it is 3.9%, and after 18 years 0.29%."],
  ["10.1", 18, {}, 1, "0.0029", "After three years the chance of that is $(13/18)^3 = 38\\%$. After ten years it is 3.9%, and after 18 years 0.29%."],
  ["10.2", 10, { p: 0.1, oi: 6, f: 0.09 }, 1, "×4.24", "The gambler in the middle holds ×4.24. The chance of being ahead is 0.65, and the chance that no bet has won yet is 0.35."],
  ["10.2", 10, { p: 0.1, oi: 6, f: 0.09 }, 2, "0.65", "The gambler in the middle holds ×4.24. The chance of being ahead is 0.65, and the chance that no bet has won yet is 0.35."],
  ["10.2", 10, { p: 0.1, oi: 6, f: 0.09 }, 3, "0.35", "The gambler in the middle holds ×4.24. The chance of being ahead is 0.65, and the chance that no bet has won yet is 0.35."],
  ["10.2", 1000, { p: 0.1, oi: 6, f: 0.5 }, 1, "×2.5 × 10⁻¹⁰¹", "the gambler in the middle holds $2.5 \\times 10^{-101}$ of their dollar, and the chance of being ahead falls to $2.8 \\times 10^{-7}$."],
  ["10.2", 1000, { p: 0.1, oi: 6, f: 0.5 }, 2, "2.8 × 10⁻⁷", "the gambler in the middle holds $2.5 \\times 10^{-101}$ of their dollar, and the chance of being ahead falls to $2.8 \\times 10^{-7}$."],
  ["10.2", 10, { p: 0.1, oi: 6, f: 0.09 }, 0, "×377", "| ×377 | $\\times 5.4 \\times 10^{7}$ | $\\times 5.9 \\times 10^{25}$ | $\\times 4.8 \\times 10^{257}$ | grows without limit |"],
  ["10.2", 30, { p: 0.1, oi: 6, f: 0.09 }, 0, "×5.4 × 10⁷", "| ×377 | $\\times 5.4 \\times 10^{7}$ | $\\times 5.9 \\times 10^{25}$ | $\\times 4.8 \\times 10^{257}$ | grows without limit |"],
  ["10.2", 100, { p: 0.1, oi: 6, f: 0.09 }, 0, "×5.9 × 10²⁵", "| ×377 | $\\times 5.4 \\times 10^{7}$ | $\\times 5.9 \\times 10^{25}$ | $\\times 4.8 \\times 10^{257}$ | grows without limit |"],
  ["10.2", 1000, { p: 0.1, oi: 6, f: 0.09 }, 0, "×4.8 × 10²⁵⁷", "| ×377 | $\\times 5.4 \\times 10^{7}$ | $\\times 5.9 \\times 10^{25}$ | $\\times 4.8 \\times 10^{257}$ | grows without limit |"],
  ["10.2", 30, { p: 0.1, oi: 6, f: 0.09 }, 1, "×76.3", "| ×4.24 | ×76.3 | $\\times 1.9 \\times 10^{6}$ | $\\times 5.6 \\times 10^{62}$ | grows without limit |"],
  ["10.2", 100, { p: 0.1, oi: 6, f: 0.09 }, 1, "×1.9 × 10⁶", "| ×4.24 | ×76.3 | $\\times 1.9 \\times 10^{6}$ | $\\times 5.6 \\times 10^{62}$ | grows without limit |"],
  ["10.2", 1000, { p: 0.1, oi: 6, f: 0.09 }, 1, "×5.6 × 10⁶²", "| ×4.24 | ×76.3 | $\\times 1.9 \\times 10^{6}$ | $\\times 5.6 \\times 10^{62}$ | grows without limit |"],
  ["10.2", 30, { p: 0.1, oi: 6, f: 0.09 }, 2, "0.82", "| 0.65 | 0.82 | 0.992 | $1 - 3.8 \\times 10^{-13}$ | goes to 1, because $c(f; o)$ is below $p$ |"],
  ["10.2", 10, { p: 0.1, oi: 6, f: 0.5 }, 0, "×2.5 × 10⁷", "| $\\times 2.5 \\times 10^{7}$ | $\\times 1.6 \\times 10^{22}$ | $\\times 1.1 \\times 10^{74}$ | $\\times 2.3 \\times 10^{740}$ | grows without limit, faster |"],
  ["10.2", 30, { p: 0.1, oi: 6, f: 0.5 }, 0, "×1.6 × 10²²", "| $\\times 2.5 \\times 10^{7}$ | $\\times 1.6 \\times 10^{22}$ | $\\times 1.1 \\times 10^{74}$ | $\\times 2.3 \\times 10^{740}$ | grows without limit, faster |"],
  ["10.2", 100, { p: 0.1, oi: 6, f: 0.5 }, 0, "×1.1 × 10⁷⁴", "| $\\times 2.5 \\times 10^{7}$ | $\\times 1.6 \\times 10^{22}$ | $\\times 1.1 \\times 10^{74}$ | $\\times 2.3 \\times 10^{740}$ | grows without limit, faster |"],
  ["10.2", 1000, { p: 0.1, oi: 6, f: 0.5 }, 0, "×2.3 × 10⁷⁴⁰", "| $\\times 2.5 \\times 10^{7}$ | $\\times 1.6 \\times 10^{22}$ | $\\times 1.1 \\times 10^{74}$ | $\\times 2.3 \\times 10^{740}$ | grows without limit, faster |"],
  ["10.2", 10, { p: 0.1, oi: 6, f: 0.5 }, 1, "×0.0986", "| ×0.0986 | ×0.00096 | $\\times 8.7 \\times 10^{-11}$ | $\\times 2.5 \\times 10^{-101}$ | shrinks toward 0 |"],
  ["10.2", 30, { p: 0.1, oi: 6, f: 0.5 }, 1, "×0.00096", "| ×0.0986 | ×0.00096 | $\\times 8.7 \\times 10^{-11}$ | $\\times 2.5 \\times 10^{-101}$ | shrinks toward 0 |"],
  ["10.2", 100, { p: 0.1, oi: 6, f: 0.5 }, 1, "×8.7 × 10⁻¹¹", "| ×0.0986 | ×0.00096 | $\\times 8.7 \\times 10^{-11}$ | $\\times 2.5 \\times 10^{-101}$ | shrinks toward 0 |"],
  ["10.2", 10, { p: 0.1, oi: 6, f: 0.5 }, 2, "0.26", "| 0.26 | 0.18 | 0.040 | $2.8 \\times 10^{-7}$ | goes to 0, because $c(f; o)$ is above $p$ |"],
  ["10.2", 30, { p: 0.1, oi: 6, f: 0.5 }, 2, "0.18", "| 0.26 | 0.18 | 0.040 | $2.8 \\times 10^{-7}$ | goes to 0, because $c(f; o)$ is above $p$ |"],
  ["10.2", 100, { p: 0.1, oi: 6, f: 0.5 }, 2, "0.04", "| 0.26 | 0.18 | 0.040 | $2.8 \\times 10^{-7}$ | goes to 0, because $c(f; o)$ is above $p$ |"],
  ["10.2", 30, { p: 0.1, oi: 6, f: 0.09 }, 3, "0.042", "| 0.35 | 0.042 | $2.7 \\times 10^{-5}$ | $1.7 \\times 10^{-46}$ | goes to 0 |"],
  ["10.2", 100, { p: 0.1, oi: 6, f: 0.09 }, 3, "2.7 × 10⁻⁵", "| 0.35 | 0.042 | $2.7 \\times 10^{-5}$ | $1.7 \\times 10^{-46}$ | goes to 0 |"],
  ["10.2", 1000, { p: 0.1, oi: 6, f: 0.5 }, 1, "×2.5 × 10⁻¹⁰¹", "The mean jumps, but the gambler in the middle holds $2.5 \\times 10^{-101}$ of their dollar, and the chance of being ahead falls to $2.8 \\times 10^{-7}$."],
  ["10.2", 1000, { p: 0.1, oi: 6, f: 0.5 }, 2, "2.8 × 10⁻⁷", "The mean jumps, but the gambler in the middle holds $2.5 \\times 10^{-101}$ of their dollar, and the chance of being ahead falls to $2.8 \\times 10^{-7}$."],
  ["10.3", 10, { p: 0.6, f: 0.2 }, 0, "100%", "That is the same as 100% in stocks."],
  ["10.3", 10, { p: 0.6, f: 0.2 }, 2, "×1.22", "The gambler in the middle holds ×1.22, and the chance of being ahead is 0.63."],
  ["10.3", 10, { p: 0.6, f: 0.2 }, 3, "0.63", "The gambler in the middle holds ×1.22, and the chance of being ahead is 0.63."],
  ["10.3", 1000, { p: 0.5, f: 0.2 }, 1, "×1.00", "The mean stays ×1.00, but the gambler in the middle holds $\\times 1.4 \\times 10^{-9}$ after 1,000 years."],
  ["10.3", 1000, { p: 0.5, f: 0.2 }, 2, "×1.4 × 10⁻⁹", "The mean stays ×1.00, but the gambler in the middle holds $\\times 1.4 \\times 10^{-9}$ after 1,000 years."],
  ["10.3", 100, { p: 0.5, f: 0.2 }, 2, "×0.130", "the gambler in the middle holds 13 cents of their dollar after 100 years, and the chance of being ahead is 0.14."],
  ["10.3", 100, { p: 0.5, f: 0.2 }, 3, "0.14", "the gambler in the middle holds 13 cents of their dollar after 100 years, and the chance of being ahead is 0.14."],
  ["10.3", 10, { p: 0.6, f: 0.2 }, 1, "×1.48", "| ×1.48 | ×3.24 | ×50.5 | $\\times 1.1 \\times 10^{17}$ | grows without limit |"],
  ["10.3", 30, { p: 0.6, f: 0.2 }, 1, "×3.24", "| ×1.48 | ×3.24 | ×50.5 | $\\times 1.1 \\times 10^{17}$ | grows without limit |"],
  ["10.3", 100, { p: 0.6, f: 0.2 }, 1, "×50.5", "| ×1.48 | ×3.24 | ×50.5 | $\\times 1.1 \\times 10^{17}$ | grows without limit |"],
  ["10.3", 1000, { p: 0.6, f: 0.2 }, 1, "×1.1 × 10¹⁷", "| ×1.48 | ×3.24 | ×50.5 | $\\times 1.1 \\times 10^{17}$ | grows without limit |"],
  ["10.3", 30, { p: 0.6, f: 0.2 }, 2, "×1.83", "| ×1.22 | ×1.83 | ×7.49 | $\\times 5.6 \\times 10^{8}$ | grows without limit |"],
  ["10.3", 100, { p: 0.6, f: 0.2 }, 2, "×7.49", "| ×1.22 | ×1.83 | ×7.49 | $\\times 5.6 \\times 10^{8}$ | grows without limit |"],
  ["10.3", 30, { p: 0.6, f: 0.2 }, 3, "0.71", "| 0.63 | 0.71 | 0.82 | 0.9993 | goes to 1, because $c(f)$ is below $p$ |"],
  ["10.3", 100, { p: 0.6, f: 0.2 }, 3, "0.82", "| 0.63 | 0.71 | 0.82 | 0.9993 | goes to 1, because $c(f)$ is below $p$ |"],
  ["10.3", 10, { p: 0.6, f: 0.5 }, 1, "×2.59", "| ×2.59 | ×17.4 | ×13,781 | $\\times 2.5 \\times 10^{41}$ | grows without limit, faster |"],
  ["10.3", 30, { p: 0.6, f: 0.5 }, 1, "×17.4", "| ×2.59 | ×17.4 | ×13,781 | $\\times 2.5 \\times 10^{41}$ | grows without limit, faster |"],
  ["10.3", 100, { p: 0.6, f: 0.5 }, 1, "×13,781", "| ×2.59 | ×17.4 | ×13,781 | $\\times 2.5 \\times 10^{41}$ | grows without limit, faster |"],
  ["10.3", 1000, { p: 0.6, f: 0.5 }, 1, "×2.5 × 10⁴¹", "| ×2.59 | ×17.4 | ×13,781 | $\\times 2.5 \\times 10^{41}$ | grows without limit, faster |"],
  ["10.3", 10, { p: 0.6, f: 0.5 }, 2, "×0.712", "| ×0.712 | ×0.361 | ×0.0334 | $\\times 1.7 \\times 10^{-15}$ | shrinks toward 0 |"],
  ["10.3", 30, { p: 0.6, f: 0.5 }, 2, "×0.361", "| ×0.712 | ×0.361 | ×0.0334 | $\\times 1.7 \\times 10^{-15}$ | shrinks toward 0 |"],
  ["10.3", 100, { p: 0.6, f: 0.5 }, 2, "×0.0334", "| ×0.712 | ×0.361 | ×0.0334 | $\\times 1.7 \\times 10^{-15}$ | shrinks toward 0 |"],
  ["10.3", 10, { p: 0.6, f: 0.5 }, 3, "0.38", "| 0.38 | 0.43 | 0.24 | 0.024 | goes to 0, because $c(f)$ is above $p$ |"],
  ["10.3", 30, { p: 0.6, f: 0.5 }, 3, "0.43", "| 0.38 | 0.43 | 0.24 | 0.024 | goes to 0, because $c(f)$ is above $p$ |"],
  ["10.3", 100, { p: 0.6, f: 0.5 }, 3, "0.24", "| 0.38 | 0.43 | 0.24 | 0.024 | goes to 0, because $c(f)$ is above $p$ |"],
  ["10.3", 1000, { p: 0.6, f: 0.5 }, 0, "250%", "**Set the stake to 50%, and slide to 1,000 years.** That is the same as 250% in stocks, and it is too much. The gambler in the middle holds $\\times 1.7 \\times 10^{-15}$."],
  ["10.3", 1000, { p: 0.6, f: 0.5 }, 2, "×1.7 × 10⁻¹⁵", "**Set the stake to 50%, and slide to 1,000 years.** That is the same as 250% in stocks, and it is too much. The gambler in the middle holds $\\times 1.7 \\times 10^{-15}$."],
  ["10.4", 1000, { c: 10, w: 0.4 }, 0, "$22", "Now the fund moves \\$22 on average."],
  ["10.4", 1000, { c: 10, w: 0.4 }, 2, "−$1,000", "The seller's mean is −\\$1,000, and the chance that they are ahead is $7.2 \\times 10^{-6}$."],
  ["10.4", 1000, { c: 10, w: 0.4 }, 3, "7.2 × 10⁻⁶", "The seller's mean is −\\$1,000, and the chance that they are ahead is $7.2 \\times 10^{-6}$."],
  ["10.4", 10, { c: 10, w: 0.25 }, 2, "$12.50", "| \\$1.25 | \\$12.50 | \\$125 | \\$1,250 | grows like $n$ |"],
  ["10.4", 100, { c: 10, w: 0.25 }, 2, "$125", "| \\$1.25 | \\$12.50 | \\$125 | \\$1,250 | grows like $n$ |"],
  ["10.4", 10, { c: 10, w: 0.25 }, 3, "0.78", "| 0.75 | 0.78 | 0.97 | $1 - 1.7 \\times 10^{-9}$ | goes to 1 |"],
  ["10.4", 100, { c: 10, w: 0.25 }, 3, "0.97", "| 0.75 | 0.78 | 0.97 | $1 - 1.7 \\times 10^{-9}$ | goes to 1 |"],
  ["10.4", 1, { c: 10, w: 0.4 }, 2, "−$1.00", "| −\\$1.00 | −\\$10.00 | −\\$100 | −\\$1,000 | falls like $n$ |"],
  ["10.4", 10, { c: 10, w: 0.4 }, 2, "−$10.00", "| −\\$1.00 | −\\$10.00 | −\\$100 | −\\$1,000 | falls like $n$ |"],
  ["10.4", 100, { c: 10, w: 0.4 }, 2, "−$100", "| −\\$1.00 | −\\$10.00 | −\\$100 | −\\$1,000 | falls like $n$ |"],
  ["10.4", 1, { c: 10, w: 0.4 }, 3, "0.60", "| 0.60 | 0.38 | 0.091 | $7.2 \\times 10^{-6}$ | goes to 0 |"],
  ["10.4", 10, { c: 10, w: 0.4 }, 3, "0.38", "| 0.60 | 0.38 | 0.091 | $7.2 \\times 10^{-6}$ | goes to 0 |"],
  ["10.4", 100, { c: 10, w: 0.4 }, 3, "0.091", "| 0.60 | 0.38 | 0.091 | $7.2 \\times 10^{-6}$ | goes to 0 |"],
  ["10.4", 1, { c: 10, w: 0.25 }, 0, "$17.50", "The fund moves \\$17.50 on average, less than the \\$20 that the price pays for. The seller makes \\$1.25 on average, and is ahead with a chance of 0.75."],
  ["10.4", 1, { c: 10, w: 0.25 }, 2, "$1.25", "The fund moves \\$17.50 on average, less than the \\$20 that the price pays for. The seller makes \\$1.25 on average, and is ahead with a chance of 0.75."],
  ["10.4", 1, { c: 10, w: 0.25 }, 3, "0.75", "The fund moves \\$17.50 on average, less than the \\$20 that the price pays for. The seller makes \\$1.25 on average, and is ahead with a chance of 0.75."],
  ["10.4", 1000, { c: 12, w: 0.4 }, 0, "$22", "It pays for a move of \\$24, more than the \\$22 that comes. The seller's mean turns to \\$1,000, and they are ahead almost for sure."],
  ["10.4", 1000, { c: 12, w: 0.4 }, 2, "$1,000", "It pays for a move of \\$24, more than the \\$22 that comes. The seller's mean turns to \\$1,000, and they are ahead almost for sure."],
  ["10.4", 1000, { c: 12, w: 0.4 }, 3, "1 − 1.0 × 10⁻⁵", "It pays for a move of \\$24, more than the \\$22 that comes. The seller's mean turns to \\$1,000, and they are ahead almost for sure."],
  ["10.4", 1, { c: 10, w: 0.4 }, 3, "0.60", "After one year you are ahead with a chance of 0.60 all the same"],
  ["10.4", 100, { c: 10, w: 0.4 }, 3, "0.091", "After 100 years your chance of being ahead is 0.091, and as the years go on it goes to 0."],
  ["10.5", 10, { e: 0.025, s: 0.5 }, 0, "×1.13", "The mean is ×1.13 for both, and the chance that stocks are ahead is 0.60."],
  ["10.5", 10, { e: 0.025, s: 0.5 }, 3, "0.60", "The mean is ×1.13 for both, and the chance that stocks are ahead is 0.60."],
  ["10.5", 1000, { e: 0.025, s: 0.5 }, 1, "×527", "The gambler in the middle with stocks holds ×527, the one with options ×140, and the chance that stocks are ahead is 0.79."],
  ["10.5", 1000, { e: 0.025, s: 0.5 }, 2, "×140", "The gambler in the middle with stocks holds ×527, the one with options ×140, and the chance that stocks are ahead is 0.79."],
  ["10.5", 1000, { e: 0.025, s: 0.5 }, 3, "0.79", "The gambler in the middle with stocks holds ×527, the one with options ×140, and the chance that stocks are ahead is 0.79."],
  ["10.5", 1000, { e: 0, s: 0.5 }, 0, "×1.00", "The mean stays ×1.00. Both gamblers in the middle shrink, the one with options faster, and stocks are ahead with the chance 0.73."],
  ["10.5", 1000, { e: 0, s: 0.5 }, 3, "0.73", "The mean stays ×1.00. Both gamblers in the middle shrink, the one with options faster, and stocks are ahead with the chance 0.73."],
  ["10.5", 100, { e: 0.025, s: 0.5 }, 0, "×3.46", "| ×1.13 | ×3.46 | ×248,332 | $\\times 8.9 \\times 10^{53}$ | grows without limit |"],
  ["10.5", 1000, { e: 0.025, s: 0.5 }, 0, "×248,332", "| ×1.13 | ×3.46 | ×248,332 | $\\times 8.9 \\times 10^{53}$ | grows without limit |"],
  ["10.5", 10000, { e: 0.025, s: 0.5 }, 0, "×8.9 × 10⁵³", "| ×1.13 | ×3.46 | ×248,332 | $\\times 8.9 \\times 10^{53}$ | grows without limit |"],
  ["10.5", 10, { e: 0.025, s: 0.5 }, 1, "×1.06", "| ×1.06 | ×1.87 | ×527 | $\\times 1.6 \\times 10^{27}$ | grows without limit |"],
  ["10.5", 100, { e: 0.025, s: 0.5 }, 1, "×1.87", "| ×1.06 | ×1.87 | ×527 | $\\times 1.6 \\times 10^{27}$ | grows without limit |"],
  ["10.5", 10000, { e: 0.025, s: 0.5 }, 1, "×1.6 × 10²⁷", "| ×1.06 | ×1.87 | ×527 | $\\times 1.6 \\times 10^{27}$ | grows without limit |"],
  ["10.5", 10, { e: 0.025, s: 0.5 }, 2, "×1.05", "| ×1.05 | ×1.64 | ×140 | $\\times 3.0 \\times 10^{21}$ | grows without limit, more slowly |"],
  ["10.5", 100, { e: 0.025, s: 0.5 }, 2, "×1.64", "| ×1.05 | ×1.64 | ×140 | $\\times 3.0 \\times 10^{21}$ | grows without limit, more slowly |"],
  ["10.5", 10000, { e: 0.025, s: 0.5 }, 2, "×3.0 × 10²¹", "| ×1.05 | ×1.64 | ×140 | $\\times 3.0 \\times 10^{21}$ | grows without limit, more slowly |"],
  ["10.5", 100, { e: 0.025, s: 0.5 }, 3, "0.59", "| 0.60 | 0.59 | 0.79 | 0.9946 | goes to 1, slowly |"],
  ["10.5", 1000, { e: 0.025, s: 0.5 }, 3, "0.79", "After 1,000 years, stocks are ahead of options for 79 gamblers in 100."],
  ["10.6", 10, { t: 1 }, 0, "$5.57", "The right price is \\$5.57."],
  ["10.6", 10, { t: 1 }, 1, "×1.40", "The gambler in the middle with 100% in stocks holds ×1.40, the one with 20% in options ×0.959, and the chance that stocks are ahead is 0.83."],
  ["10.6", 10, { t: 1 }, 2, "×0.959", "The gambler in the middle with 100% in stocks holds ×1.40, the one with 20% in options ×0.959, and the chance that stocks are ahead is 0.83."],
  ["10.6", 10, { t: 1 }, 3, "0.83", "The gambler in the middle with 100% in stocks holds ×1.40, the one with 20% in options ×0.959, and the chance that stocks are ahead is 0.83."],
  ["10.6", 34, { t: 1.47 }, 0, "$7.99", "The right price is \\$7.99, nearly the \\$8 that the option costs."],
  ["10.6", 100, { t: 1 }, 3, "0.9988", "| 0.83 | 0.96 | 0.9988 | $1 - 3.9 \\times 10^{-22}$ | goes to 1 |"],
  ["10.6", 1000, { t: 1 }, 3, "1 − 3.9 × 10⁻²²", "| 0.83 | 0.96 | 0.9988 | $1 - 3.9 \\times 10^{-22}$ | goes to 1 |"],
  ["10.6", 34, { t: 1.47 }, 1, "×1.99", "Now the gambler in the middle with options holds ×3.32 and the one with stocks ×1.99. But the chance that stocks are ahead is still 0.30."],
  ["10.6", 34, { t: 1.47 }, 2, "×3.32", "Now the gambler in the middle with options holds ×3.32 and the one with stocks ×1.99. But the chance that stocks are ahead is still 0.30."],
  ["10.6", 34, { t: 1.47 }, 3, "0.30", "Now the gambler in the middle with options holds ×3.32 and the one with stocks ×1.99. But the chance that stocks are ahead is still 0.30."],
  ["10.6", 34, { t: 1.33 }, 0, "$7.28", "The right price is \\$7.28, a little less than the \\$8 that you pay. Now the two gamblers in the middle hold nearly the same, ×2.31 with stocks and ×2.28 with options."],
  ["10.6", 34, { t: 1.33 }, 1, "×2.31", "The right price is \\$7.28, a little less than the \\$8 that you pay. Now the two gamblers in the middle hold nearly the same, ×2.31 with stocks and ×2.28 with options."],
  ["10.6", 34, { t: 1.33 }, 2, "×2.28", "The right price is \\$7.28, a little less than the \\$8 that you pay. Now the two gamblers in the middle hold nearly the same, ×2.31 with stocks and ×2.28 with options."],
  ["10.6", 34, { t: 1 }, 3, "0.96", "96 gamblers in 100 would see stocks ahead"],
  ["10.7", 18, { g: 0 }, 1, "×3.85", "The believer in the middle holds ×3.85 for every dollar of the holder, and the chance that the believer is ahead is 0.84. To be 95% sure takes about 50 years."],
  ["10.7", 18, { g: 0 }, 2, "0.84", "The believer in the middle holds ×3.85 for every dollar of the holder, and the chance that the believer is ahead is 0.84. To be 95% sure takes about 50 years."],
  ["10.7", 18, { g: 0 }, 3, "50", "The believer in the middle holds ×3.85 for every dollar of the holder, and the chance that the believer is ahead is 0.84. To be 95% sure takes about 50 years."],
  ["10.7", 100, { g: 0 }, 1, "×1,800", "| ×3.85 | ×42.4 | ×1,800 | $\\times 3.6 \\times 10^{32}$ | grows without limit |"],
  ["10.7", 1000, { g: 0 }, 1, "×3.6 × 10³²", "| ×3.85 | ×42.4 | ×1,800 | $\\times 3.6 \\times 10^{32}$ | grows without limit |"],
  ["10.7", 100, { g: 0 }, 2, "0.99", "| 0.84 | 0.95 | 0.99 | $1 - 9.8 \\times 10^{-14}$ | goes to 1 |"],
  ["10.7", 1000, { g: 0 }, 2, "1 − 9.8 × 10⁻¹⁴", "| 0.84 | 0.95 | 0.99 | $1 - 9.8 \\times 10^{-14}$ | goes to 1 |"],
  ["10.7", 18, { g: 1 }, 0, "+0.023", "The lead is only 0.023 a year, so the believer holds ×1.52, and the chance is 0.65. To be 95% sure takes about 334 years."],
  ["10.7", 18, { g: 1 }, 1, "×1.52", "The lead is only 0.023 a year, so the believer holds ×1.52, and the chance is 0.65. To be 95% sure takes about 334 years."],
  ["10.7", 18, { g: 1 }, 2, "0.65", "The lead is only 0.023 a year, so the believer holds ×1.52, and the chance is 0.65. To be 95% sure takes about 334 years."],
  ["10.7", 18, { g: 1 }, 3, "334", "The lead is only 0.023 a year, so the believer holds ×1.52, and the chance is 0.65. To be 95% sure takes about 334 years."],
  ["10.7", 18, { g: 3 }, 0, "+0.077", "The lead is 0.077 a year, the chance is 0.87, and to be 95% sure takes about 38 years."],
  ["10.7", 18, { g: 3 }, 2, "0.87", "The lead is 0.077 a year, the chance is 0.87, and to be 95% sure takes about 38 years."],
  ["10.7", 18, { g: 3 }, 3, "38", "The lead is 0.077 a year, the chance is 0.87, and to be 95% sure takes about 38 years."],
  ["10.7", 18, { g: 0 }, 2, "0.84", "After 18 years they are ahead with a chance of 0.84, and it takes about 50 years until the chance is 95%."],
  ["10.7", 50, { g: 0 }, 2, "0.95", "After 18 years they are ahead with a chance of 0.84, and it takes about 50 years until the chance is 95%."],
  ["10.7", 18, { g: 0 }, 3, "50", "After 18 years they are ahead with a chance of 0.84, and it takes about 50 years until the chance is 95%."],
  ["10.7", 18, { g: 0 }, 1, "×3.85", "| ×3.85 | ×42.4 | ×1,800 | $\\times 3.6 \\times 10^{32}$ | grows without limit |"],
  ["10.7", 50, { g: 0 }, 1, "×42.4", "| ×3.85 | ×42.4 | ×1,800 | $\\times 3.6 \\times 10^{32}$ | grows without limit |"],
  ["10.7", 18, { g: 0 }, 2, "0.84", "| 0.84 | 0.95 | 0.99 | $1 - 9.8 \\times 10^{-14}$ | goes to 1 |"],
  ["10.7", 50, { g: 0 }, 2, "0.95", "| 0.84 | 0.95 | 0.99 | $1 - 9.8 \\times 10^{-14}$ | goes to 1 |"],
  ["11.1", 10, { p: 0.1, li: 6, f: 0.2 }, 1, "×1.03", "The gambler in the middle holds ×1.03. The chance of being ahead is 0.74, and the chance that you have won every lay so far is 0.35."],
  ["11.1", 10, { p: 0.1, li: 6, f: 0.2 }, 2, "0.74", "The gambler in the middle holds ×1.03. The chance of being ahead is 0.74, and the chance that you have won every lay so far is 0.35."],
  ["11.1", 10, { p: 0.1, li: 6, f: 0.2 }, 3, "0.35", "The gambler in the middle holds ×1.03. The chance of being ahead is 0.74, and the chance that you have won every lay so far is 0.35."],
  ["11.1", 1000, { p: 0.1, li: 6, f: 0.2 }, 1, "×20.9", "The gambler in the middle holds ×20.9, and the chance of being ahead is 0.90."],
  ["11.1", 1000, { p: 0.1, li: 6, f: 0.2 }, 2, "0.90", "The gambler in the middle holds ×20.9, and the chance of being ahead is 0.90."],
  ["11.1", 1000, { p: 0.1, li: 6, f: 0.6 }, 0, "×2.4 × 10⁷", "The mean jumps to $\\times 2.4 \\times 10^{7}$, but the gambler in the middle holds $\\times 2.2 \\times 10^{-8}$, and the chance of being ahead falls to 0.03."],
  ["11.1", 1000, { p: 0.1, li: 6, f: 0.6 }, 1, "×2.2 × 10⁻⁸", "The mean jumps to $\\times 2.4 \\times 10^{7}$, but the gambler in the middle holds $\\times 2.2 \\times 10^{-8}$, and the chance of being ahead falls to 0.03."],
  ["11.1", 1000, { p: 0.1, li: 6, f: 0.6 }, 2, "0.03", "The mean jumps to $\\times 2.4 \\times 10^{7}$, but the gambler in the middle holds $\\times 2.2 \\times 10^{-8}$, and the chance of being ahead falls to 0.03."],
  ["11.1", 1000, { p: 0.05, li: 6, f: 0.6 }, 1, "×1.1 × 10¹⁴", "Now 60% is Kelly's share, and the gambler in the middle holds $\\times 1.1 \\times 10^{14}$ after 1,000 bets."],
  ["11.1", 10, { p: 0.1, li: 6, f: 0.2 }, 0, "×1.06", "| ×1.06 | ×1.77 | ×298 | $\\times 5.6 \\times 10^{24}$ | grows without limit |"],
  ["11.1", 100, { p: 0.1, li: 6, f: 0.2 }, 0, "×1.77", "| ×1.06 | ×1.77 | ×298 | $\\times 5.6 \\times 10^{24}$ | grows without limit |"],
  ["11.1", 1000, { p: 0.1, li: 6, f: 0.2 }, 0, "×298", "| ×1.06 | ×1.77 | ×298 | $\\times 5.6 \\times 10^{24}$ | grows without limit |"],
  ["11.1", 10000, { p: 0.1, li: 6, f: 0.2 }, 0, "×5.6 × 10²⁴", "| ×1.06 | ×1.77 | ×298 | $\\times 5.6 \\times 10^{24}$ | grows without limit |"],
  ["11.1", 100, { p: 0.1, li: 6, f: 0.2 }, 3, "2.7 × 10⁻⁵", "| 0.35 | $2.7 \\times 10^{-5}$ | $1.7 \\times 10^{-46}$ | $2.7 \\times 10^{-458}$ | goes to 0 |"],
  ["11.1", 10000, { p: 0.1, li: 6, f: 0.2 }, 3, "2.7 × 10⁻⁴⁵⁸", "| 0.35 | $2.7 \\times 10^{-5}$ | $1.7 \\times 10^{-46}$ | $2.7 \\times 10^{-458}$ | goes to 0 |"],
  ["11.1", 10000, { p: 0.1, li: 6, f: 0.6 }, 2, "7.4 × 10⁻¹⁰", "| 0.35 | 0.32 | 0.030 | $7.4 \\times 10^{-10}$ | goes to 0, because $c(f; o)$ is above $1 - p_i$ |"],
  ["11.2", 1000, { p: 0.6, d: 0, side: 0, f: 0.1 }, 0, "×56.4", "The gambler in the middle holds ×56.4, and the band runs from 50.0% to 55.6%."],
  ["11.2", 1000, { p: 0.6, d: 0, side: 0, f: 0.1 }, 2, "50.0% to 55.6%", "The gambler in the middle holds ×56.4, and the band runs from 50.0% to 55.6%."],
  ["11.2", 1000, { p: 0.6, d: 0.05, side: 0, f: 0.1 }, 2, "48.7% to 56.8%", "The band grows to run from 48.7% to 56.8%, Kelly's share falls to 7.4%, and at your 10% the gambler in the middle holds ×6.09."],
  ["11.2", 1000, { p: 0.6, d: 0.05, side: 0, f: 0.1 }, 1, "7.4%", "The band grows to run from 48.7% to 56.8%, Kelly's share falls to 7.4%, and at your 10% the gambler in the middle holds ×6.09."],
  ["11.2", 1000, { p: 0.6, d: 0.05, side: 0, f: 0.1 }, 0, "×6.09", "The band grows to run from 48.7% to 56.8%, Kelly's share falls to 7.4%, and at your 10% the gambler in the middle holds ×6.09."],
  ["11.2", 1000, { p: 0.53, d: 0.05, side: 0, f: 0.1 }, 0, "×0.000023", "At 10% the back leaves the gambler in the middle with ×0.000023 after 1,000 matches, and the lay with ×0.0000019."],
  ["11.2", 1000, { p: 0.53, d: 0.05, side: 1, f: 0.1 }, 0, "×0.0000019", "At 10% the back leaves the gambler in the middle with ×0.000023 after 1,000 matches, and the lay with ×0.0000019."],
  ["11.2", 1000, { p: 0.4, d: 0.05, side: 1, f: 0.1 }, 1, "17.9%", "Now Kelly's share is 17.9%, a lay of Ana, which is a back of Bea."],
  ["11.2", 10, { p: 0.6, d: 0, side: 0, f: 0.1 }, 0, "×1.04", "| ×1.04 | ×1.50 | ×56.4 | $\\times 3.3 \\times 10^{17}$ | grows without limit |"],
  ["11.2", 100, { p: 0.6, d: 0, side: 0, f: 0.1 }, 0, "×1.50", "| ×1.04 | ×1.50 | ×56.4 | $\\times 3.3 \\times 10^{17}$ | grows without limit |"],
  ["11.2", 10000, { p: 0.6, d: 0, side: 0, f: 0.1 }, 0, "×3.3 × 10¹⁷", "| ×1.04 | ×1.50 | ×56.4 | $\\times 3.3 \\times 10^{17}$ | grows without limit |"],
  ["11.2", 1000, { p: 0.6, d: 0.05, side: 0, f: 0.0737 }, 0, "×7.98", "| ×1.02 | ×1.23 | ×7.98 | $\\times 1.0 \\times 10^{9}$ | grows without limit, about half as fast |"],
  ["11.2", 10000, { p: 0.6, d: 0.05, side: 0, f: 0.0737 }, 3, "0.9994", "| 0.63 | 0.62 | 0.84 | 0.9994 | goes to 1 |"],
  ["11.3", 10, { d: 0.22 }, 0, "keep 79.2%, lay draw 20.8%", "Both sides lay the draw with 20.8%, and backs only put 9.8% on home and 5.8% on away. The chance that both sides are ahead is 0.63."],
  ["11.3", 10, { d: 0.22 }, 3, "0.63", "Both sides lay the draw with 20.8%, and backs only put 9.8% on home and 5.8% on away. The chance that both sides are ahead is 0.63."],
  ["11.3", 1000, { d: 0.22 }, 1, "×6,167", "The gambler in the middle holds ×6,167 with both sides and ×86.7 with backs only."],
  ["11.3", 1000, { d: 0.22 }, 2, "×86.7", "The gambler in the middle holds ×6,167 with both sides and ×86.7 with backs only."],
  ["11.3", 1000, { d: 0.28 }, 0, "keep 82.9%, lay draw 3.7%, lay away 13.4%", "Now the best split lays the draw with 3.7% and the away team with 13.4%, and backs only put 4.5% on home."],
  ["11.3", 1000, { d: 0.3 }, 0, "keep 80.0%, lay away 20.0%", "One bet is left, a lay of the away team with 20.0%"],
  ["11.3", 10, { d: 0.22 }, 1, "×1.09", "| ×1.09 | ×2.39 | ×6,167 | $\\times 8.0 \\times 10^{37}$ | grows without limit |"],
  ["11.3", 100, { d: 0.22 }, 1, "×2.39", "| ×1.09 | ×2.39 | ×6,167 | $\\times 8.0 \\times 10^{37}$ | grows without limit |"],
  ["11.3", 10000, { d: 0.22 }, 1, "×8.0 × 10³⁷", "| ×1.09 | ×2.39 | ×6,167 | $\\times 8.0 \\times 10^{37}$ | grows without limit |"],
  ["11.3", 10000, { d: 0.22 }, 2, "×2.4 × 10¹⁹", "| ×1.05 | ×1.56 | ×86.7 | $\\times 2.4 \\times 10^{19}$ | grows without limit, more slowly |"],
  ["11.3", 100, { d: 0.22 }, 3, "0.88", "| 0.63 | 0.88 | 0.99985 | $1 - 1.6 \\times 10^{-30}$ | goes to 1 |"],
  ["11.3", 10000, { d: 0.22 }, 3, "1 − 1.6 × 10⁻³⁰", "| 0.63 | 0.88 | 0.99985 | $1 - 1.6 \\times 10^{-30}$ | goes to 1 |"],
];

// [page, settings, tile, what the tile says as n grows, what the page says]
const LIMITS = [
  ["1.4", { p: 0.6, f: 0.2 }, 2, "goes to 0", "So the chance of being behind goes to 0."],
  ["1.4", { p: 0.6, f: 0.4 }, 2, "goes to 1", "At a stake of 40%, past the brink, the chance goes to 1 instead"],
  ["1.5", { p: 0.6, f: 0.2, x: 0.5 }, 0, "rises, then levels off", "**Why the one levels off.**"],
  ["1.5", { p: 0.6, f: 0.4, x: 0.5 }, 0, "goes to 1", "Past the brink nothing lifts you, and this chance goes to 1 as well."],
  ["1.5", { p: 0.6, f: 0.2, x: 0.5 }, 1, "goes to 1", "**Why the other goes to 1.**"],
  ["1.5", { p: 0.6, f: 0.1, x: 0.5 }, 1, "goes to 1", "goes to 1, at every stake above 0"],
  ["5.1", { p: 0.6, f: 0.3 }, 4, "grows without limit, by about 0.27 a toss", "For each toss at 30% you fall $0.0054/0.0201 = 0.27$ tosses behind."],
  ["5.1", { p: 0.6, f: 0.3 }, 1, "grows without limit, about like n to the power 0.029", "| grows without limit, about like $n^{0.029}$ |"],
  ["5.2", { p: 0.6, p2: 0.4 }, 0, "closes in on 2, from below", "as close to 2 as you like, and never 2"],
  ["5.2", { p: 0.6, p2: 0.4 }, 1, "closes in on 34, from below", "So you are never more than about 34 tosses behind Kelly"],
  ["5.3", { p: 0.6, f: 0.3 }, 0, "grows without limit, like 0.65√n", "On the 60% coin the typical gap is about $0.65\\sqrt{n}$"],
  ["5.3", { p: 0.6, f: 0.3 }, 1, "grows without limit, by about 17 each time n doubles", "So whenever the game doubles, you fall about 17 tosses further behind Kelly."],
  ["5.5", { p: 0.6, a: 0.5 }, 1, "goes to 0, about like 1/n", "| You are the slow gambler | about $0.083/k$ |"],
  ["5.5", { p: 0.6, a: 1 }, 1, "goes to 0, about like 1/n²", "| You are the fast gambler | about $0.083/k^2$ |"],
  ["5.5", { p: 0.6, a: 0.55 }, 1, "goes to 0, about like 1/n to the power 1.1", "The costs shrink like $1/k^{1.1}$"],
  ["5.5", { p: 0.6, a: 0.5 }, 3, "grows without limit, by about 9.5 each time n grows tenfold", "The slow gambler pays another nine or ten tosses whenever the game gets ten times as long, without end."],
  ["5.5", { p: 0.6, a: 0.55 }, 2, "stops at 0.919", "Your costs stop, at 0.919."],
  ["5.5", { p: 0.6, a: 1 }, 2, "stops at 0.161", "The fast gambler's sum stops at 0.161."],
  ["5.5", { p: 0.6, a: 1 }, 3, "stops at 8", "All the mistakes that the fast gambler ever makes cost only eight tosses together."],
  ["5.6", { p: 0.6, f: 0.2 }, 2, "stays 1", "your ratio stays ×1"],
  ["5.4", { p: 0.6, K: 5 }, 0, "closes in on 101, the length of the list", "| typically 21.1 | closes in on 101 |"],
  ["5.4", { p: 0.6, K: 2 }, 0, "closes in on 6, the length of the list", "| closes in on 6 |"],
  ["5.4", { p: 0.6, K: 1 }, 0, "grows without limit: 60% is not on the list", "grows without limit, like $5\\,e^{0.0201 n}$"],
  ["5.4", { p: 0.6, K: 5 }, 2, "goes to 1", "the chance that the list does better goes to 1"],
  ["6.1", { p: 0.6, e: 6 }, 2, "closes in on 55.0% of the tosses, and the coin gives 60%", "which is $0.2231/0.4055 = 55.0\\%$ on our coin"],
  ["6.1", { p: 0.6, e: 6 }, 0, "goes to 1", "| 0.88 at toss 1,000 | goes to 1 |"],
  ["6.1", { p: 0.6, e: 6 }, 2, "closes in on 55.0% of the tosses, and the coin gives 60%", "the share of heads that the goal asks for falls toward 55.0%."],
  ["6.1", { p: 0.6, e: 6 }, 4, "686.13 to the goal, and the rest is the overshoot", "Our 686.13 tosses are nearly right, but not quite."],
  ["6.2", { f: 0.3, e: 6 }, 0, "closes in on 944.80, the mean length of the race", "closes in on $\\mathbb{E}[T(x)]$, here 944.80"],
  ["6.2", { f: 0.3, e: 6 }, 1, "closes in on 692.03: the way to the goal and past it", "here 692.03"],
  ["6.2", { f: 0.3, e: 6 }, 2, "closes in on 252.76", "here 252.76"],
  ["6.2", { f: 0.3, e: 6 }, 3, "goes to 0", "| 0.76 at toss 500, 0.34 at toss 1,000 | goes to 0 |"],
  ["6.3", { p: 0.6, f: 0.3 }, 0, "closes in on log 2 / μ* = 34.4", "closes in on $\\log 2$, worth 34.4 tosses"],
  ["6.3", { p: 0.6, f: 0.3 }, 1, "grows without limit, by about 57 each time n is ten times as large", "it adds about $\\log 10/(2\\mu^*) = 57$ tosses"],
  ["6.3", { p: 0.6, f: 0.3 }, 2, "grows without limit, by 0.268 with every toss", "At 30% one toss costs $0.005387/0.0201355 = 0.268$ of a toss"],
  ["6.4", { b: 5 }, 2, "closes in on 4.33, the mean number of plays", "4.33 for \\$5,"],
  ["6.4", { b: 5 }, 0, "goes to 1", "| $\\frac49$ after 2 plays, $\\frac{20}{27}$ after 3 | goes to 1 |"],
  ["6.4", { b: 5 }, 2, "closes in on 4.33, the mean number of plays", "It is 4.33 for \\$5, and more for every other bet."],
  ["6.4", { b: 3 }, 2, "closes in on 4.62, the mean number of plays", "With 4.62 and 4.58,"],
  ["6.4", { b: 4 }, 2, "closes in on 4.58, the mean number of plays", "With 4.62 and 4.58,"],
  ["6.4", { b: 11 }, 2, "closes in on 4.67, the mean number of plays", "The whole sums are $\\frac{14}{3} = 4.67$ and $\\frac{13}{3} = 4.33$."],
  ["6.4", { b: 5 }, 0, "goes to 1", "both chances go to 1."],
  ["6.4", { b: 5 }, 1, "goes to 1", "both chances go to 1."],
  ["6.5", { c: 1 }, 1, "goes to 0", "| 0.41% | goes to 0 |"],
  ["6.5", { c: 1 }, 0, "settles at 4.12", "The dashed line shows where Kelly settles, at 4.12."],
  ["6.5", { c: 5 }, 0, "never settles: on this coin a tail takes back exactly two heads", "and it never settles."],
  ["7.1", { p: 0.6, x: 500 }, 0, "goes to $0", "goes to \\$0, and is less than a cent from 17 tosses on"],
  ["7.1", { p: 0.6, x: 500 }, 1, "grows without limit", "| 512 | grows without limit |"],
  ["7.1", { p: 0.6, x: 500 }, 2, "closes in on half of the tosses", "| 4 | closes in on half of the tosses |"],
  ["7.1", { p: 0.6, x: 500 }, 3, "goes to 1, from any money above $0", "So the best chance goes to 1, from any money above \\$0."],
  ["7.1", { p: 0.6, x: 500 }, 3, "goes to 1, from any money above $0", "your best chance goes to 1, from any amount of money above \\$0."],
  ["7.2", { p: 0.6, s: 0.45 }, 1, "goes to $0", "goes to \\$0 if $\\tau < \\frac12$"],
  ["7.2", { p: 0.6, s: 0.5 }, 1, "closes in on $500", "to \\$500 if $\\tau = \\frac12$"],
  ["7.2", { p: 0.6, s: 0.55 }, 1, "closes in on $1,000", "and to \\$1,000 if $\\tau > \\frac12$"],
  ["7.2", { p: 0.6, s: 0.45 }, 2, "goes to 1", "and to 1 if $\\tau > q$"],
  ["7.2", { p: 0.6, s: 0.4 }, 2, "closes in on one half", "to $\\frac12$ if $\\tau = q$"],
  ["7.2", { p: 0.6, s: 0.35 }, 2, "goes to 0", "goes to 0 if $\\tau < q$"],
  ["7.3", { p: 0.6, x: 500 }, 1, "goes to $0, like $399 ÷ √n", "goes to \\$0, like $\\$399/\\sqrt{n}$"],
  ["7.3", { p: 0.6, x: 500 }, 3, "grows without limit", "| 100 | grows without limit |"],
  ["7.3", { p: 0.6, x: 500 }, 0, "the same on every coin", "Only the last row depends on the coin"],
  ["7.3", { p: 0.6, x: 500 }, 2, "20% of your money, whatever n is", "From \\$500 on the 60% coin it is \\$100, whatever the deadline."],
  ["7.3", { p: 0.6, x: 500 }, 0, "the same on every coin", "The picture is the same for every coin that lands heads more often than tails."],
  ["7.4", { p: 0.6 }, 0, "closes in on 45.0% of the tosses", "closes in on $\\log 2p/\\log(p/q)$ of the tosses, 45.0%"],
  ["7.4", { p: 0.6 }, 1, "closes in on half of the tosses", "| 499 tails | closes in on half of the tosses |"],
  ["7.4", { p: 0.6 }, 2, "grows like √n", "| 3.0 | grows like $\\sqrt{n}$ |"],
  ["7.4", { p: 0.6 }, 3, "goes to 1", "| 99.99% | goes to 1 |"],
  ["7.4", { p: 0.6 }, 4, "goes to 1", "| 99.9% | goes to 1 |"],
  ["7.4", { p: 0.6 }, 5, "goes to 1", "| $1 - 8.4 \\times 10^{-11}$ | goes to 1 |"],
  ["7.5", { p: 0.6 }, 0, "goes to 0", "| 3.3% | goes to 0: Breiman's last theorem |"],
  ["7.5", { p: 0.6 }, 1, "goes to $0", "| $\\$2.6 \\times 10^{-874}$ | goes to \\$0 |"],
  ["7.5", { p: 0.6 }, 2, "grows like log n", "| 12 | grows like $\\log n$ |"],
  ["7.5", { p: 0.6 }, 3, "shrinks like 1 ÷ √n", "| 0.26% | shrinks like $1/\\sqrt{n}$ |"],
  ["7.5", { p: 0.6 }, 4, "goes to 0", "| 3.09% | goes to 0"],
  ["8.1", { a: 0.5, b: 0.3 }, 4, "goes to 1", "| the mean and the middle grow, and the chance goes to 1 |"],
  ["8.1", { a: 0.4, b: 0.5 }, 3, "shrinks toward 0", "the mean grows like $1.08^n$, and the middle and the chance go to 0 |"],
  ["8.1", { a: 0.4, b: 0.5 }, 4, "goes to 0", "the mean grows like $1.08^n$, and the middle and the chance go to 0 |"],
  ["8.1", { a: 0.5, b: 0.25 }, 4, "stays 0: your money never moves", "Now every horse gives you back what you had, and nothing ever moves."],
  ["8.2", { p: 0.6, g: 0.55 }, 3, "goes to 1", "| goes to 1 if $p > c(2g - 1)$, and here $c(2g - 1) = 52.5\\%$ |"],
  ["8.2", { p: 0.6, g: 0.55 }, 1, "settles at 0.6781; the Market's is 0.6931", "closes in on the line, far below the Market's dashed line."],
  ["8.2", { p: 0.6, g: 0.7 }, 3, "goes to 0", "So the chance goes to 0, but slowly."],
  ["8.3", {}, 1, "from 1,995 half-hours on, even the worst stretch grows", "| above 1 from 1,995 bets on |"],
  ["8.3", {}, 2, "none from 1,995 half-hours on", "| 0% from 1,995 bets on |"],
  ["8.4", { p: 0.9, e: 10 }, 2, "goes to 1", "| goes to 1 | goes to 1, slowly | goes to 0 |"],
  ["8.4", { p: 0.9, e: 13 }, 2, "goes to 0", "| goes to 1 | goes to 1, slowly | goes to 0 |"],
  ["8.4", { p: 0.9, e: 10 }, 0, "calibrated, g = p: +0.3681", "So your money grows fastest if you say 90%, which is the truth."],
  ["8.5", { g: 0.145, p: 0.275 }, 0, "shrinks like 1 ÷ √n", "| shrinks like $1/\\sqrt{n}$ |"],
  ["8.5", { g: 0.145, p: 0.275 }, 1, "closes in on p, 27.5%", "| closes in on $p$ |"],
  ["8.5", { g: 0.145, p: 0.275 }, 2, "grows like √n", "| grows like $\\sqrt{n}$ |"],
  ["8.5", { g: 0.145, p: 0.275 }, 3, "goes to 1", "| goes to 1 |"],
  ["8.5", { g: 0.5, p: 0.5 }, 2, "stays 0: the forecaster is calibrated", "The miss is 0."],
  ["8.5", { g: 0.5, p: 0.5 }, 3, "closes in on 4.6%, the bell curve's chance beyond two give-or-takes", "It stays near 4.6%, the bell curve's chance beyond two give-or-takes, however large the group is."],
  ["8.6", { th: 1 }, 1, "the top of the hill is at θ = 65.1%", "Its top is at $\\theta = 65.1\\%$"],
  ["8.6", { th: 1 }, 0, "θ × 99.9% + (1 − θ) × 80%, the Market's", "the average of 99.9% and the Market's 80%"],
  ["8.6", { th: 1 }, 4, "goes to 0", "| the mean grows fastest, and the middle and the chance go to 0 |"],
  ["8.6", { th: 0.5 }, 4, "goes to 1", "| the middle grows a little slower, and the chance goes to 1 faster |"],
  ["9.1", {}, 1, "from 3,569 days on, even the worst stretch beat the savings account", "| beat savings from 3,569 days on |"],
  ["9.1", {}, 2, "none from 3,569 days, about 14 years, on", "| 0% from 3,569 days on |"],
  ["9.1", {}, 3, "goes to 0, like the tail of the bell curve", "| 34% | 18% | 9.8% | 3.4% | goes to 0 |"],
  ["9.2", { f: 2.7 }, 0, "the coin gives 51.58%", "the same for every $n$; the coin gives 51.58% |"],
  ["9.2", { f: 2.7 }, 1, "grows without limit, like (1 + f × edge)ⁿ", "| ×2.54 | ×12.4 | ×266 | grows without limit |"],
  ["9.2", { f: 2.7 }, 2, "grows without limit", "| grows below 540%, shrinks past it |"],
  ["9.2", { f: 6 }, 2, "shrinks toward 0", "| grows below 540%, shrinks past it |"],
  ["9.2", { f: 2.7 }, 3, "goes to 1: you need fewer heads than the coin gives", "| goes to 1 below 540%, to 0 past it |"],
  ["9.2", { f: 6 }, 3, "goes to 0: you need more heads than the coin gives", "| goes to 1 below 540%, to 0 past it |"],
  ["9.3", {}, 0, "shrinks like 539% ÷ √n", "which is about $539\\%/\\sqrt{n}$"],
  ["9.3", {}, 1, "it says 0% or less, or more than 540%", "| The chance that it is 0% or less, or more than 540% |"],
  ["9.3", {}, 2, "climbs to 0.151, the top of the hill, short by 1/(2n)", "| climbs to 0.151, the top |"],
  ["9.4", { e: 3 }, 0, "goes to 0", "| 0.47 | 0.39 | 0.31 | 0.20 | goes to 0 |"],
  ["9.4", { e: 3 }, 1, "goes to 1", "| 0.52 | 0.55 | 0.59 | 0.65 | goes to 1 |"],
  ["9.4", { e: 3 }, 2, "goes to 1", "| 0.53 | 0.59 | 0.66 | 0.75 | goes to 1 |"],
  ["9.4", { e: 0 }, 0, "goes to 0", "At a true edge of 0, every stake loses to the savings account in the end"],
  ["9.4", { e: 0 }, 1, "goes to 0", "At a true edge of 0, every stake loses to the savings account in the end"],
  ["9.4", { e: 0 }, 2, "goes to 0", "At a true edge of 0, every stake loses to the savings account in the end"],
  ["9.4", { e: 6 }, 0, "goes to 1", "At a true edge of 6%, all three get ahead in the end."],
  ["9.4", { e: 6 }, 1, "goes to 1", "At a true edge of 6%, all three get ahead in the end."],
  ["9.4", { e: 6 }, 2, "goes to 1", "At a true edge of 6%, all three get ahead in the end."],
  ["9.5", {}, 2, "the look-back becomes all the days, −3.027", "| settles at −3.027, the forecast from all the days so far |"],
  ["9.5", {}, 2, "the look-back becomes all the days, −3.027", "it turns into all the days so far, and the penalty settles at −3.027."],
  ["9.6", {}, 0, "every one from 5,959 days, about 24 years, on", "| 100% from 5,959 days on |"],
  ["9.6", {}, 1, "goes to 1, but slowly", "| goes to 1, slowly |"],
  ["9.6", {}, 2, "above 1 from 5,959 days on", "| above 1 from 5,959 days on |"],
  ["9.7", { f: 0.6 }, 0, "a growth rate of 0.075 a year", "| 0.075 | 0.118 | 0.150 | 0.089 |"],
  ["9.7", { f: 1.325 }, 0, "a growth rate of 0.118 a year", "| 0.075 | 0.118 | 0.150 | 0.089 |"],
  ["9.7", { f: 2.65 }, 0, "a growth rate of 0.150 a year", "| 0.075 | 0.118 | 0.150 | 0.089 |"],
  ["9.7", { f: 4.5 }, 0, "a growth rate of 0.089 a year", "| 0.075 | 0.118 | 0.150 | 0.089 |"],
  ["9.7", { f: 0.6 }, 1, "goes to 0", "| goes to 0 | goes to 1 | goes to 1 | goes to 0 |"],
  ["9.7", { f: 2.65 }, 1, "goes to 1", "| goes to 0 | goes to 1 | goes to 1 | goes to 0 |"],
  ["9.7", { f: 4.5 }, 1, "goes to 0", "| goes to 0 | goes to 1 | goes to 1 | goes to 0 |"],
  ["9.7", { f: 2.65 }, 3, "never below 100%, and never from about 430% on, where you grow more slowly than the holder", "It is above 0 for every stake from 100% to about 430%"],
  ["10.1", {}, 0, "grows without limit, like 1.75ⁿ", "All in the option, the mean grows like $1.75^n$"],
  ["10.1", {}, 1, "goes to 0, like (13/18)ⁿ", "| 72% | 38% | 3.9% | 0.29% | goes to 0 |"],
  ["10.1", {}, 2, "$0 from 3 years on, when fewer than half hold anything", "| \\$0 from 3 years on |"],
  ["10.1", {}, 3, "grows without limit, like 1.11ⁿ", "so they hold $e^{n\\mu} = 1.11^n$"],
  ["10.1", {}, 1, "goes to 0, like (13/18)ⁿ", "After ten years it is 3.9%, and after 18 years 0.29%. As the years go on, it goes to 0."],
  ["10.2", { p: 0.1, oi: 6, f: 0.09 }, 1, "grows without limit. Kelly's stake: 9.09091%", "| ×4.24 | ×76.3 |"],
  ["10.2", { p: 0.1, oi: 6, f: 0.5 }, 1, "shrinks toward 0. Kelly's stake: 9.09091%", "| shrinks toward 0 |"],
  ["10.2", { p: 0.1, oi: 9, f: 0.5 }, 1, "grows without limit. Kelly's stake: 9.99991%", "But Kelly's stake is 9.99991%, still below 10%, the chance of winning."],
  ["10.2", { p: 0.1, oi: 6, f: 0.09 }, 2, "goes to 1", "goes to 1, because $c(f; o)$ is below $p$"],
  ["10.2", { p: 0.1, oi: 6, f: 0.5 }, 2, "goes to 0", "goes to 0, because $c(f; o)$ is above $p$"],
  ["10.2", { p: 0.1, oi: 6, f: 0.09 }, 3, "goes to 0, like qⁿ", "| $P(N_n = 0) = q^n$ |"],
  ["10.3", { p: 0.6, f: 0.2 }, 0, "the brink: about 39% in options, 195% in stocks", "at about 39% in options, which is about 195% in stocks"],
  ["10.3", { p: 0.5, f: 0.2 }, 0, "no edge: every stake shrinks the gambler in the middle", "which is below 0 for every stake above 0"],
  ["10.3", { p: 0.6, f: 0.2 }, 3, "goes to 1", "goes to 1, because $c(f)$ is below $p$"],
  ["10.3", { p: 0.6, f: 0.5 }, 3, "goes to 0", "goes to 0, because $c(f)$ is above $p$"],
  ["10.3", { p: 0.6, f: 0.5 }, 2, "shrinks toward 0", "| shrinks toward 0 |"],
  ["10.3", { p: 0.6, f: 0.2 }, 3, "goes to 1", "The gambler in the middle holds ×1.22, and the chance of being ahead is 0.63. As the years go on, it goes to 1."],
  ["10.4", { c: 10, w: 0.25 }, 2, "grows like n", "| grows like $n$ |"],
  ["10.4", { c: 10, w: 0.4 }, 2, "falls like n", "| falls like $n$ |"],
  ["10.4", { c: 10, w: 0.25 }, 3, "goes to 1", "| $1 - 1.7 \\times 10^{-9}$ | goes to 1 |"],
  ["10.4", { c: 10, w: 0.4 }, 3, "goes to 0", "| $7.2 \\times 10^{-6}$ | goes to 0 |"],
  ["10.4", { c: 12, w: 0.4 }, 0, "the price of $12 pays for a move of $24", "It pays for a move of \\$24, more than the \\$22 that comes. The seller's mean turns to \\$1,000, and they are ahead almost for sure."],
  ["10.4", { c: 10, w: 0.4 }, 3, "goes to 0", "After 100 years your chance of being ahead is 0.091, and as the years go on it goes to 0."],
  ["10.5", { e: 0.025, s: 0.5 }, 1, "a growth rate of +0.0063 a year", "But their gamblers in the middle grow at 0.0063 and at 0.0049 a year."],
  ["10.5", { e: 0.025, s: 0.5 }, 2, "a growth rate of +0.0049 a year", "But their gamblers in the middle grow at 0.0063 and at 0.0049 a year."],
  ["10.5", { e: 0.025, s: 0.5 }, 3, "goes to 1, slowly", "| goes to 1, slowly |"],
  ["10.6", { t: 1 }, 1, "a growth rate of +0.0337 a year", "| 100% in stocks | **+0.034** | +0.020 |"],
  ["10.6", { t: 1 }, 3, "goes to 1", "| $1 - 3.9 \\times 10^{-22}$ | goes to 1 |"],
  ["10.6", { t: 1.47 }, 3, "goes to 0", "If you go on, both shares go to 0."],
  ["10.7", { g: 0 }, 0, "give or take 0.322", "A year's log lead of the believer over the holder is 0.07495 on average, with a standard deviation of 0.322"],
  ["10.7", { g: 0 }, 2, "goes to 1", "| 0.84 | 0.95 | 0.99 | $1 - 9.8 \\times 10^{-14}$ | goes to 1 |"],
  ["11.1", { p: 0.1, li: 6, f: 0.2 }, 2, "goes to 1", "goes to 1, because $c(f; o)$ is below $1 - p_i$"],
  ["11.1", { p: 0.1, li: 6, f: 0.6 }, 2, "goes to 0", "goes to 0, because $c(f; o)$ is above $1 - p_i$"],
  ["11.2", { p: 0.53, d: 0.05, side: 0, f: 0.1 }, 2, "your chance is inside it: do nothing", "It is inside the band, so every share on either side loses."],
  ["11.3", { d: 0.22 }, 2, "with keep 84.4%, back home 9.8%, back away 5.8%", "backs only put 9.8% on home and 5.8% on away"],
  ["11.3", { d: 0.28 }, 2, "with keep 95.5%, back home 4.5%", "backs only put 4.5% on home"],
];

const texts = {};
for (const [id, n, P, k, want, says] of STEPS) {
  const spec = SPECS[id];
  const got = spec.tiles[k].value(n, P).replace(/[\u00a0\u202f]/g, " ");
  holds(`${id} at n = ${n}, ${JSON.stringify(P)}: "${spec.tiles[k].label}" reads ${got}, the step says ${want}`, got === want);
  texts[id] ??= page(SLUG[id]);
  holds(`${id}: the page says "${says}"`, texts[id].includes(says));
}
for (const [id, P, k, want, says] of LIMITS) {
  const tile = SPECS[id].tiles[k];
  const got = (tile.limit ?? tile.hint)(P);
  holds(`${id}, ${JSON.stringify(P)}: "${tile.label}" says ${got} as n grows, the page needs ${want}`, got === want);
  texts[id] ??= page(SLUG[id]);
  holds(`${id}: the page says "${says}"`, texts[id].includes(says));
}
// Part 6: the money tiles that the steps say pass the world's GDP, and the first bets that
// cannot be at the goal after one play
holds("6.3: the goal of a race whose floor is 10,000 tosses is more than the world's GDP", SPECS["6.3"].tiles[3].log(10000, { p: 0.6, f: 0.25 }) > Math.log(WORLD_GDP));
holds("6.5: the goal at a floor of 1,000 on the golden coin is more than the world's GDP", SPECS["6.5"].tiles[3].log(1000, { c: 5 }) > Math.log(WORLD_GDP));
holds("6.5: the goal at a floor of 1,000 on the 60% coin is not", SPECS["6.5"].tiles[3].log(1000, { c: 1 }) < Math.log(WORLD_GDP));
// Part 6.2: from 30% down to 20% the mean race gets shorter with every step, and from there to 10% longer
{
  const mean = (f, e) => Number(SPECS["6.2"].tiles[0].limit({ f, e }).match(/closes in on ([\d,.]+),/)[1].replace(/,/g, ""));
  const stakes = Array.from({ length: 21 }, (_, i) => (10 + i) / 100);
  for (let e = 1; e <= 12; e++) {
    const t = stakes.map((f) => mean(f, e));
    holds(`6.2: at a goal of 10^${e} no stake on the slider beats 20%, and the mean falls and rises around it`, t.every((v, i) => i === 0 || (i <= 10 ? v < t[i - 1] : v > t[i - 1])));
  }
}
holds("6.4: no first bet below $11 can be at the goal after one play", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10].every((b) => SPECS["6.4"].tiles[0].value(1, { b }) === "0"));
holds("6.4: of the whole dollars, $5 has the smallest mean", [1, 2, 3, 4, 6, 7, 8, 9, 10, 11].every((b) => firstBetRace(b).sofar[1000] > firstBetRace(5).sofar[1000] + 0.01));
// Part 7: a ticket costs less than a cent from 17 tosses on; how the tallest triangle and Kelly's
// $100 compare
holds("7.1: a ticket costs a cent or more at 16 tosses, and less at 17", 1000 / 2 ** 16 >= 0.01 && 1000 / 2 ** 17 < 0.01);
holds("7.3: Kelly's $100 is about two and a half times the tallest triangle at 100 tosses, and 25 times at 10,000", Math.abs(100 / tallestTriangle(100) - 2.5) < 0.05 && Math.abs(100 / tallestTriangle(10000) - 25) < 0.1);
// Part 8: no other split of three horses grows as fast as the chances, and who holds the full bet's mean
{
  const mu = (x, y) => SPECS["8.1"].tiles[1].value(100, { a: x / 100, b: y / 100 });
  const number = (s) => (/^[+−-]?\d/.test(s) ? Number(s.replace("−", "-")) : -Infinity);
  let top = -Infinity;
  for (let x = 0; x <= 100; x++) for (let y = 0; x + y <= 100; y++) if (x !== 50 || y !== 30) top = Math.max(top, number(mu(x, y)));
  holds(`8.1: every other split in whole percent reads less than +0.0101 (largest ${top})`, top < number(mu(50, 30)));
}
holds("8.6: after 100 bets, 97% of the full bet's mean is with the gamblers for whom the model was never wrong, one in about 38,000", Math.abs((1 - (TEN8.pr[2] * TEN8.F[2]) / tenMean8(1)) ** 100 - 0.97) < 0.005 && Math.round(1 / 0.9 ** 100 / 1000) === 38);
holds("8.5: a miss below the diagonal reads with a minus sign, and one decimal", SPECS["8.5"].tiles[2].value(100, { g: 0.3, p: 0.27 }) === "−0.7" && SPECS["8.5"].tiles[2].value(600, { g: 0.5, p: 0.52 }) === "1.0");

// --- Part 1.3: a stake moves the money, never the coin (countlab.js) ---------------------------
// The count lab is not an nLab spec, so its numbers are checked here, by brute force.
{
  const nlog = (x) => (x > 0 ? Math.log(x) : -Infinity);
  for (const [n, f, p] of [[5, 0.2, 0.6], [10, 0.37, 0.63], [100, 0, 0.6], [100, 0.1, 0.6], [100, 0.4, 0.6], [100, 1, 0.6], [200, 0.25, 0.5], [1000, 0.2, 0.6], [1000, 0.95, 0.75]]) {
    const v = countView(n, f, p);
    const tag = `count lab n=${n} f=${f} p=${p}`;
    // the coin's chances do not depend on the stake
    const other = countView(n, f === 0 ? 0.5 : 0, p);
    holds(`${tag}: the chances of the counts are the same at another stake`, v.chance.every((c, h) => c === other.chance[h]));
    holds(`${tag}: the chances are binomial`, v.chance.every((c, h) => close(c, pmf(n, h, p))));
    // what each count is worth
    holds(`${tag}: worth is log z_n(h; f)`, v.worth.every((w, h) => (f >= 1 ? w === (h === n ? n * Math.LN2 : -Infinity) : close(w, money(f, h, n)))));
    // the mean, summed by hand
    let mean = 0;
    for (let h = 0; h <= n; h++) mean += pmf(n, h, p) * Math.exp(v.worth[h]);
    holds(`${tag}: the mean is the sum of chance times worth`, Math.abs(Math.log(mean) - v.logMean) < 1e-9 * Math.max(1, Math.abs(v.logMean)));
    // each count's part of the mean is binomial on the coin of the mean
    const t = p * (1 + f) / (1 + (2 * p - 1) * f);
    holds(`${tag}: the coin of the mean is p(1 + f)/(1 + (p - q)f)`, close(v.t, t) && close(meanCoinOf(f, p), t));
    holds(`${tag}: the parts of the mean are binom(n, h, t)`, v.part.every((c, h) => Math.abs(c - pmf(n, h, p) * Math.exp(v.worth[h] - v.logMean)) < 1e-12));
    // the middle count: the smallest m with P(N_n <= m) >= 1/2
    let cum = 0;
    let m = -1;
    for (let h = 0; h <= n && m < 0; h++) if ((cum += pmf(n, h, p)) >= 0.5 - 1e-12) m = h;
    holds(`${tag}: the middle count is ${m}`, v.m === m && v.logMiddle === v.worth[m]);
    // the gamblers with `half` heads or more hold at least half the mean, and those with half + 1 less
    let above = 0;
    for (let h = v.half; h <= n; h++) above += pmf(n, h, t);
    const aboveNext = above - pmf(n, v.half, t);
    holds(`${tag}: the gamblers with ${v.half}+ heads hold half the mean, and no larger count does`, above >= 0.5 - 1e-12 && aboveNext < 0.5 + 1e-12);
    holds(`${tag}: their share of the crowd`, Math.abs(v.crowd.p - sumWhere(n, p, (h) => h >= v.half)) < 1e-12 + 1e-9 * v.crowd.p);
    // the middle's curve against the stake tops at 2m/n - 1
    const top = middleTop(n, m);
    let best = 0;
    for (let s = 0; s <= 0.999; s += 0.0005) if (middleAt(n, m, s) > middleAt(n, m, best)) best = s;
    holds(`${tag}: the middle's money tops at the stake 2m/n − 1 = ${top.toFixed(3)}`, Math.abs(best - top) < 0.001);
    holds(`${tag}: the middle's money at your stake is middleAt`, middleAt(n, m, f) === v.logMiddle || (f >= 1 && v.logMiddle === middleAt(n, m, 1)));
    // the mean rises with the stake when p > 1/2
    if (p > 0.5 && f < 1) holds(`${tag}: the mean rises with the stake`, logMean(n, Math.min(1, f + 0.01), p) > v.logMean);
  }
  // the steps of page 1.3, #stake-not-coin, against the tiles; the page must say each one
  const page13 = page("favorable-games-stake-your-edge");
  const COUNT_STEPS = [
    [100, 0.1, 0.6, ["60 heads", "×4.50", "×7.24", "0.18"], ["The gambler in the middle holds ×4.50, and the mean is ×7.24.", "are a share 0.18 of the crowd: those with 65 heads or more."]],
    [100, 0.2, 0.6, ["60 heads", "×7.49", "×50.5", null], ["At 20% the gambler in the middle holds ×7.49 and the mean is ×50.5."]],
    [100, 0.4, 0.6, ["60 heads", "×0.783", "×2,200", "1.1 × 10⁻⁴"], ["At 40% the gambler in the middle holds ×0.783 and the mean is ×2,200, and half of the mean belongs to a share $1.1 \\times 10^{-4}$ of the crowd, those with 78 heads or more."]],
    [100, 1, 0.6, ["60 heads", "0", "×8.3 × 10⁷", "6.5 × 10⁻²³"], ["The mean is $8.3 \\times 10^7$, and all of it belongs to the gamblers who throw nothing but heads: a share $6.5 \\times 10^{-23}$ of the crowd."]],
    [1000, 0.1, 0.6, ["600 heads", null, null, "0.0013"], ["The middle is 600 heads, and the top of its curve in the bottom panel is still at 20%.", "the gamblers who hold half of the mean are a share 0.0013 of the crowd."]],
  ];
  for (const [n, f, p, want, says] of COUNT_STEPS) {
    const { values, hints, view } = countTiles(n, f, p);
    want.forEach((w, i) => {
      if (w !== null) holds(`1.3 count lab n=${n} f=${f}: tile ${i} reads ${w} (got ${values[i]})`, values[i].replace(/\u00a0/g, " ") === w);
    });
    for (const s of says) holds(`1.3 says: ${s}`, page13.includes(s));
    holds(`1.3 count lab n=${n} f=${f}: the middle's top is at 20%`, hints[1] === "largest at a stake of 20%");
    if (n === 100 && f === 0.1) holds("1.3 count lab: the gamblers who hold half the mean have 65 heads or more", hints[3] === "those with 65 heads or more" && view.half === 65);
    if (n === 100 && f === 0.4) holds("1.3 count lab: at 40%, 78 heads or more", view.half === 78);
    if (f === 1) holds("1.3 count lab: all in, those who throw nothing but heads", hints[3] === "those who throw nothing but heads");
  }
  holds("1.3 mounts countLab()", page13.includes("countLab()"));
}
// every n that a Part 8, 9 or 10 step names is a stop of its slider
for (const [id, n] of STEPS) {
  if (!/^([89]|1[01])\./.test(id)) continue;
  const spec = SPECS[id];
  holds(`${id}: the slider stops at ${n}`, (spec.n.stops ?? niceNs(spec.n.max)).includes(n));
}
// every page mounts its own lab
for (const [id, slug] of Object.entries(SLUG)) holds(`${slug} mounts nLab("${id}")`, page(slug).includes(`nLab("${id}")`));
// every spec's settings start on the slider
for (const [id, spec] of Object.entries(SPECS)) {
  holds(`${id}: its first n is a slider stop`, (spec.n.stops ?? niceNs(spec.n.max)).includes(spec.n.value));
  for (const s of spec.params) holds(`${id}: ${s.key} starts inside its slider`, s.value >= s.min && s.value <= s.max);
}

console.log(`${passed}/${passed + failed} checks passed`);
process.exit(failed ? 1 : 0);
