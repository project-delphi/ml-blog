// check_nlab.mjs: the "As n grows" labs. Run with node from the repo root:
//   node series/favorable-games/widgets/check_nlab.mjs
// 1. nkit.js against brute force: every chance is a sum over the head counts, done by hand.
// 2. Every number that a page's steps quote is what the lab's tile shows at those settings,
//    and the page says it. The prose checkers (checks/partN_prose.py) recompute the same
//    numbers in Python, so the lab, the steps and the formulas are checked three ways.

import { readFileSync } from "node:fs";
import {
  SPECS,
  headsAtLeast,
  chanceAhead,
  chanceAtMean,
  chanceBehind,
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
  bestBet,
  tallestTriangle,
  supGap,
  hardStart,
} from "./nkit.js";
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
  }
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
      // 5.3: you, the helper halfway to Kelly, and the interest = (helper's ratio)^2 / your ratio
      const fs = 2 * p - 1;
      const hf = (f + fs) / 2;
      const hp = helperAt(n, f, p);
      const mid = medianHeads(n, p);
      let ok = true;
      let level = 0;
      let helperLevel = 0;
      let leastInterest = Infinity;
      paths(n, p, (heads, chance) => {
        const r = playLog(() => f, heads) - kelly(heads);
        const g = playLog(() => hf, heads) - kelly(heads);
        const interest = 2 * g - r;
        leastInterest = Math.min(leastInterest, interest);
        if (r >= -1e-9) level += chance;
        if (g >= -1e-9) helperLevel += chance;
        if (heads.reduce((s, x) => s + x, 0) === mid) ok &&= near(interest, hp.interest) && near(2 * g, hp.helper2) && near(r, hp.ratio);
      });
      holds(`helperAt(${n}, ${f}, ${p}) by play`, ok && near(leastInterest, hp.sure) && near(level, hp.level.p) && near(helperLevel, hp.helperLevel.p));
    }
    // 5.4: the splitter between the true coin and one other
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

// --- 2. the steps of each page against the tiles ------------------------------------------

const ROOT = new URL("../../../", import.meta.url);
const page = (slug) => readFileSync(new URL(`posts/${slug}/index.qmd`, ROOT), "utf8").replace(/\s+/g, " ");
const SLUG = {
  "1.1": "favorable-games-wealthy-friend",
  "1.2": "favorable-games-growth-rate",
  "1.3": "favorable-games-stake-your-edge",
  "1.4": "favorable-games-growth-beats-luck",
  "2.1": "favorable-games-fractions",
  "2.2": "favorable-games-the-brink",
  "2.3": "favorable-games-one-bet-at-a-time",
  "3.1": "favorable-games-fatou",
  "3.2": "favorable-games-no-debt",
  "3.3": "favorable-games-fair-against-kelly",
  "3.4": "favorable-games-big-lead",
  "4.1": "favorable-games-martingales",
  "4.2": "favorable-games-freeze-a-lead",
  "4.3": "favorable-games-the-trader",
  "4.4": "favorable-games-ratio-settles",
  "5.1": "favorable-games-magnitude",
  "5.2": "favorable-games-shortfalls-add-up",
  "5.3": "favorable-games-the-helper",
  "5.4": "favorable-games-the-splitter",
  "5.5": "favorable-games-the-learner",
  "5.6": "favorable-games-endless-list",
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
  ["1.2", 100, { p: 0.6, f: 0.1 }, 2, "×0.621", "is ×0.621 after 100 tosses"],
  ["1.2", 1000, { p: 0.6, f: 0.1 }, 2, "×0.00856", "×0.00856 after 1,000"],
  ["1.2", 100, { p: 0.6, f: 0.4 }, 0, "−0.0024", "The growth rate is −0.0024"],
  ["1.2", 100, { p: 0.6, f: 0.4 }, 1, "0.24", "The chance tile does not change"],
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
  ["1.4", 10, { p: 0.6, f: 0.2 }, 2, "3.12", "Luck over growth reads 3.12"],
  ["1.4", 100, { p: 0.6, f: 0.2 }, 2, "0.99", "then 0.99 at 100 tosses"],
  ["1.4", 500, { p: 0.6, f: 0.2 }, 2, "0.44", "0.44 at 500 and 0.10 at 10,000"],
  ["1.4", 10000, { p: 0.6, f: 0.2 }, 2, "0.10", "0.44 at 500 and 0.10 at 10,000"],
  ["1.4", 10, { p: 0.6, f: 0.2 }, 3, "0.37", "falls from 0.37 to 0.18, 0.013"],
  ["1.4", 100, { p: 0.6, f: 0.2 }, 3, "0.18", "falls from 0.37 to 0.18, 0.013"],
  ["1.4", 500, { p: 0.6, f: 0.2 }, 3, "0.013", "falls from 0.37 to 0.18, 0.013"],
  ["1.4", 10000, { p: 0.6, f: 0.2 }, 3, "3.6 × 10⁻²⁴", "and $3.6 \\times 10^{-24}$"],
  ["1.4", 100, { p: 0.51, f: 0.02 }, 4, "9,997 tosses", "level after 9,997 tosses"],
  ["1.4", 10000, { p: 0.51, f: 0.02 }, 2, "1.00", "luck over growth is 1.00"],
  ["1.4", 10000, { p: 0.51, f: 0.02 }, 3, "0.16", "the chance of being behind is 0.16"],
  ["1.4", 100, { p: 0.6, f: 0.1 }, 4, "43 tosses", "level after 43 tosses at 10%"],
  ["1.4", 100, { p: 0.6, f: 0.3 }, 4, "423 tosses", "and after 423 at 30%"],
  ["1.4", 1000, { p: 0.6, f: 0.1 }, 3, "9.2 × 10⁻⁷", "is $9.2 \\times 10^{-7}$ at 10%"],
  ["1.4", 1000, { p: 0.6, f: 0.3 }, 3, "0.065", "and 0.065 at 30%"],
  ["1.4", 1000, { p: 0.6, f: 0.4 }, 3, "0.56", "it is 0.56 after 1,000 tosses"],
  ["1.4", 10000, { p: 0.6, f: 0.4 }, 3, "0.72", "and 0.72 after 10,000"],
  // 2.1
  ["2.1", 100, { p: 0.4, o: 3, f: 0.1 }, 0, "+0.20", "The edge tile reads +0.20 and the best stake 10%"],
  ["2.1", 100, { p: 0.4, o: 3, f: 0.1 }, 1, "10%", "The edge tile reads +0.20 and the best stake 10%"],
  ["2.1", 100, { p: 0.4, o: 3, f: 0.1 }, 2, "36.6%", "you need 36.6% wins to end ahead"],
  ["2.1", 100, { p: 0.4, o: 3, f: 0.1 }, 3, "×2.64", "The gambler in the middle holds ×2.64, and the chance of ending ahead is 0.76"],
  ["2.1", 100, { p: 0.4, o: 3, f: 0.1 }, 4, "0.76", "The gambler in the middle holds ×2.64, and the chance of ending ahead is 0.76"],
  ["2.1", 10000, { p: 0.4, o: 3, f: 0.1 }, 3, "×1.5 × 10⁴²", "The middle holds $1.5 \\times 10^{42}$"],
  ["2.1", 10000, { p: 0.4, o: 3, f: 0.1 }, 5, "5.3 × 10⁻¹³", "the chance of reaching the mean is $5.3 \\times 10^{-13}$"],
  ["2.1", 100, { p: 0.6, o: 2, f: 0.2 }, 0, "+0.20", "The edge is the same, +0.20, and you need 55.0% wins"],
  ["2.1", 100, { p: 0.6, o: 2, f: 0.2 }, 2, "55.0%", "The edge is the same, +0.20, and you need 55.0% wins"],
  ["2.1", 100, { p: 0.6, o: 2, f: 0.2 }, 3, "×7.49", "After 100 bets the gambler in the middle holds ×7.49"],
  ["2.1", 10000, { p: 0.6, o: 2, f: 0.2 }, 3, "×2.8 × 10⁸⁷", "After 10,000 it is $2.8 \\times 10^{87}$"],
  ["2.1", 100, { p: 0.4, o: 3, f: 0.2 }, 2, "39.9%", "You need 39.9% wins"],
  ["2.1", 100, { p: 0.4, o: 3, f: 0.2 }, 3, "×1.07", "The gambler in the middle holds ×1.07 after 100 bets and ×2.02 after 1,000"],
  ["2.1", 1000, { p: 0.4, o: 3, f: 0.2 }, 3, "×2.02", "The gambler in the middle holds ×1.07 after 100 bets and ×2.02 after 1,000"],
  ["2.1", 100, { p: 0.4, o: 3, f: 0.2 }, 4, "0.54", "the chance of ending ahead is 0.54 at both"],
  ["2.1", 1000, { p: 0.4, o: 3, f: 0.2 }, 4, "0.54", "the chance of ending ahead is 0.54 at both"],
  ["2.1", 10000, { p: 0.4, o: 3, f: 0.2 }, 4, "0.60", "After 10,000 bets it is 0.60"],
  ["2.1", 100, { p: 0.2, o: 6, f: 0.04 }, 0, "+0.20", "The edge is +0.20 once more, and the best stake is 4%"],
  ["2.1", 100, { p: 0.2, o: 6, f: 0.04 }, 1, "4%", "The edge is +0.20 once more, and the best stake is 4%"],
  ["2.1", 100, { p: 0.2, o: 6, f: 0.04 }, 3, "×1.46", "holds only ×1.46 after 100 bets and ×45.0 after 1,000"],
  ["2.1", 1000, { p: 0.2, o: 6, f: 0.04 }, 3, "×45.0", "holds only ×1.46 after 100 bets and ×45.0 after 1,000"],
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
  ["2.3", 200, { p1: 0.6, f1: 0.2, p2: 0.45, f2: 0 }, 0, "+0.01007", "The growth rate of the strategy is +0.01007, the average of +0.02014 and 0"],
  ["2.3", 200, { p1: 0.6, f1: 0.2, p2: 0.45, f2: 0 }, 3, "×7.49", "The gambler in the middle holds ×7.49, and the chance of ending ahead is 0.82"],
  ["2.3", 200, { p1: 0.6, f1: 0.2, p2: 0.45, f2: 0 }, 4, "0.82", "The gambler in the middle holds ×7.49, and the chance of ending ahead is 0.82"],
  ["2.3", 10000, { p1: 0.6, f1: 0.2, p2: 0.45, f2: 0 }, 3, "×5.3 × 10⁴³", "the gambler in the middle holds $5.3 \\times 10^{43}$"],
  ["2.3", 10000, { p1: 0.6, f1: 0.2, p2: 0.45, f2: 0 }, 4, "1 − 5.0 × 10⁻¹³", "the chance misses 1 by $5.0 \\times 10^{-13}$"],
  ["2.3", 200, { p1: 0.6, f1: 0.05, p2: 0.45, f2: 0.05 }, 0, "+0.00125", "The growth rate is +0.00125, the average of +0.00876 and −0.00626"],
  ["2.3", 200, { p1: 0.6, f1: 0.05, p2: 0.45, f2: 0.05 }, 3, "×1.28", "After 200 tosses the gambler in the middle holds ×1.28, and the chance of ending ahead is 0.64"],
  ["2.3", 200, { p1: 0.6, f1: 0.05, p2: 0.45, f2: 0.05 }, 4, "0.64", "After 200 tosses the gambler in the middle holds ×1.28, and the chance of ending ahead is 0.64"],
  ["2.3", 10000, { p1: 0.6, f1: 0.05, p2: 0.45, f2: 0.05 }, 3, "×269,740", "After 10,000 they hold ×269,740, and the chance is 0.9941"],
  ["2.3", 10000, { p1: 0.6, f1: 0.05, p2: 0.45, f2: 0.05 }, 4, "0.9941", "After 10,000 they hold ×269,740, and the chance is 0.9941"],
  ["2.3", 1000, { p1: 0.6, f1: 0.05, p2: 0.45, f2: 0.05 }, 4, "0.79", "It is 0.64 after 200 tosses, 0.79 after 1,000 and 0.9941 after 10,000"],
  ["2.3", 200, { p1: 0.6, f1: 0.2, p2: 0.45, f2: 0.2 }, 0, "−0.01027", "The growth rate is −0.01027"],
  ["2.3", 200, { p1: 0.6, f1: 0.2, p2: 0.45, f2: 0.2 }, 2, "×6.70", "After 200 tosses the mean is ×6.70, but the gambler in the middle holds ×0.128"],
  ["2.3", 200, { p1: 0.6, f1: 0.2, p2: 0.45, f2: 0.2 }, 3, "×0.128", "After 200 tosses the mean is ×6.70, but the gambler in the middle holds ×0.128"],
  ["2.3", 200, { p1: 0.6, f1: 0.2, p2: 0.45, f2: 0.2 }, 4, "0.22", "and the chance of ending ahead is 0.22"],
  ["2.3", 1000, { p1: 0.6, f1: 0.2, p2: 0.45, f2: 0.2 }, 4, "0.051", "0.22 after 200 tosses, 0.051 after 1,000"],
  ["2.3", 10000, { p1: 0.6, f1: 0.2, p2: 0.45, f2: 0.2 }, 4, "1.4 × 10⁻⁷", "and $1.4 \\times 10^{-7}$ after 10,000"],
  ["2.3", 200, { p1: 0.6, f1: 0.2, p2: 0.6, f2: 0.45 }, 0, "+0.00197", "The growth rate is +0.00197, the average of +0.02014 and −0.01620"],
  ["2.3", 200, { p1: 0.6, f1: 0.2, p2: 0.6, f2: 0.45 }, 4, "0.53", "The chance of ending ahead is 0.53 after 200 tosses and only 0.71 after 10,000"],
  ["2.3", 10000, { p1: 0.6, f1: 0.2, p2: 0.6, f2: 0.45 }, 4, "0.71", "The chance of ending ahead is 0.53 after 200 tosses and only 0.71 after 10,000"],
  ["3.1", 100, { p: 0.6, f: 0.5 }, 1, "67.8%", "To be level with Kelly you need 67.8% heads"],
  ["3.1", 100, { p: 0.6, f: 0.5 }, 4, "0.062", "A share of 0.062 of the crowd is at or above Kelly, and they hold 0.96 of the mean"],
  ["3.1", 100, { p: 0.6, f: 0.5 }, 5, "0.96", "A share of 0.062 of the crowd is at or above Kelly, and they hold 0.96 of the mean"],
  ["3.1", 1000, { p: 0.6, f: 0.5 }, 4, "1.4 × 10⁻⁷", "now $1.4 \\times 10^{-7}$ of the crowd holds $1 - 1.9 \\times 10^{-7}$ of the mean"],
  ["3.1", 1000, { p: 0.6, f: 0.5 }, 5, "1 − 1.9 × 10⁻⁷", "now $1.4 \\times 10^{-7}$ of the crowd holds $1 - 1.9 \\times 10^{-7}$ of the mean"],
  ["3.1", 10, { p: 0.6, f: 1 }, 1, "100%", "You need 100% heads"],
  ["3.1", 10, { p: 0.6, f: 1 }, 4, "0.006", "A share of 0.006 of the crowd is at or above Kelly, which is $0.6^{10}$"],
  ["3.1", 10, { p: 0.6, f: 1 }, 5, "1", "they hold all of the mean: the last tile reads 1"],
  ["3.1", 10, { p: 0.6, f: 0.2 }, 4, "1", "the share of the crowd at or above Kelly is 1, and so is their part of the mean"],
  ["3.1", 10, { p: 0.6, f: 0.2 }, 5, "1", "the share of the crowd at or above Kelly is 1, and so is their part of the mean"],
  ["3.1", 10, { p: 0.6, f: 0.2 }, 3, "×1.00", "The ratio of the gambler in the middle reads ×1.00"],
  ["3.1", 1000, { p: 0.6, f: 0.3 }, 1, "62.5%", "Now you need 62.5% heads, and the mean sits at 65%"],
  ["3.1", 1000, { p: 0.6, f: 0.3 }, 4, "0.049", "0.049 of the crowd holds 0.95 of the mean"],
  ["3.1", 1000, { p: 0.6, f: 0.3 }, 5, "0.95", "0.049 of the crowd holds 0.95 of the mean"],
  ["3.1", 10000, { p: 0.6, f: 0.3 }, 4, "1.2 × 10⁻⁷", "At 10,000 tosses it is $1.2 \\times 10^{-7}$ of the crowd"],
  ["3.2", 10, { p: 0.5 }, 0, "9.8 × 10⁻⁴", "The chance of still losing is $9.8 \\times 10^{-4}$, one in 1,024, and each of those gamblers owes \\$1,023"],
  ["3.2", 10, { p: 0.5 }, 1, "$1,023", "The chance of still losing is $9.8 \\times 10^{-4}$, one in 1,024, and each of those gamblers owes \\$1,023"],
  ["3.2", 10, { p: 0.5 }, 3, "$1.00", "the debts come to \\$1.00, the same as the winnings, so the mean is \\$0"],
  ["3.2", 10, { p: 0.5 }, 2, "$0", "the debts come to \\$1.00, the same as the winnings, so the mean is \\$0"],
  ["3.2", 50, { p: 0.5 }, 1, "$1.1 × 10¹⁵", "Each debtor now owes $\\$1.1 \\times 10^{15}$, more than the world's GDP for a year"],
  ["3.2", 50, { p: 0.5 }, 0, "8.9 × 10⁻¹⁶", "The chance of still losing is $8.9 \\times 10^{-16}$, and the mean is still \\$0"],
  ["3.2", 50, { p: 0.5 }, 2, "$0", "The chance of still losing is $8.9 \\times 10^{-16}$, and the mean is still \\$0"],
  ["3.2", 100, { p: 0.45 }, 0, "1.1 × 10⁻²⁶", "The chance of still losing is $1.1 \\times 10^{-26}$"],
  ["3.2", 100, { p: 0.45 }, 3, "$13,781", "come to \\$13,781, and the mean is −\\$13,780"],
  ["3.2", 100, { p: 0.45 }, 2, "−$13,780", "come to \\$13,781, and the mean is −\\$13,780"],
  ["3.2", 10, { p: 0.6 }, 3, "$0.11", "shared over the crowd they come to \\$0.11, and the mean is \\$0.89"],
  ["3.2", 10, { p: 0.6 }, 2, "$0.89", "shared over the crowd they come to \\$0.11, and the mean is \\$0.89"],
  ["3.3", 100, { p: 0.6, f: 0.5 }, 0, "×273", "Your mean is ×273 Kelly's mean, the mean of your ratio is 1, and the gambler in the middle holds ×0.00446 Kelly's money"],
  ["3.3", 100, { p: 0.6, f: 0.5 }, 1, "1", "Your mean is ×273 Kelly's mean, the mean of your ratio is 1, and the gambler in the middle holds ×0.00446 Kelly's money"],
  ["3.3", 100, { p: 0.6, f: 0.5 }, 3, "×0.00446", "Your mean is ×273 Kelly's mean, the mean of your ratio is 1, and the gambler in the middle holds ×0.00446 Kelly's money"],
  ["3.3", 100, { p: 0.6, f: 0.5 }, 2, "−0.0541", "The growth rate of your ratio is −0.0541"],
  ["3.3", 1000, { p: 0.6, f: 0.5 }, 0, "×2.3 × 10²⁴", "Your mean is now $2.3 \\times 10^{24}$ times Kelly's"],
  ["3.3", 1000, { p: 0.6, f: 0.5 }, 3, "×3.1 × 10⁻²⁴", "holds $3.1 \\times 10^{-24}$ times as much as Kelly"],
  ["3.3", 100, { p: 0.6, f: 0.1 }, 0, "×0.143", "Now your mean is ×0.143 Kelly's mean, but the gambler in the middle holds ×0.601 Kelly's money"],
  ["3.3", 100, { p: 0.6, f: 0.1 }, 3, "×0.601", "Now your mean is ×0.143 Kelly's mean, but the gambler in the middle holds ×0.601 Kelly's money"],
  ["3.3", 100, { p: 0.6, f: 0.1 }, 2, "−0.0051", "The growth rate of the ratio is −0.0051"],
  ["3.3", 10, { p: 0.6, f: 1 }, 0, "×4.18", "Your mean is ×4.18 Kelly's mean, the mean of your ratio is 1, and the gambler in the middle holds 0"],
  ["3.3", 10, { p: 0.6, f: 1 }, 3, "0", "Your mean is ×4.18 Kelly's mean, the mean of your ratio is 1, and the gambler in the middle holds 0"],
  ["3.4", 100, { p: 0.6, f: 0.5, r: 10 }, 0, "0.1", "The bound is 0.1, and the chance is 0.0084"],
  ["3.4", 100, { p: 0.6, f: 0.5, r: 10 }, 1, "0.0084", "The bound is 0.1, and the chance is 0.0084"],
  ["3.4", 100, { p: 0.6, f: 0.5, r: 10 }, 2, "0.023 at n = 29", "The most it ever gets is 0.023, after 29 tosses"],
  ["3.4", 10, { p: 0.6, f: 0.5, r: 10 }, 1, "0", "Slide $n$ to 10, and the chance is 0"],
  ["3.4", 1000, { p: 0.6, f: 0.5, r: 10 }, 1, "4.8 × 10⁻⁸", "The chance is $4.8 \\times 10^{-8}$"],
  ["3.4", 5, { p: 0.6, f: 1, r: 10 }, 1, "0.078", "The chance is 0.078, which is $0.6^5$, and it is also the most it ever gets"],
  ["3.4", 5, { p: 0.6, f: 1, r: 10 }, 2, "0.078 at n = 5", "The chance is 0.078, which is $0.6^5$, and it is also the most it ever gets"],
  ["3.4", 10, { p: 0.6, f: 0.5, r: 2 }, 0, "0.5", "The bound is 0.5, and the chance is 0.17. The most it ever gets is 0.17, after 13 tosses"],
  ["3.4", 10, { p: 0.6, f: 0.5, r: 2 }, 1, "0.17", "The bound is 0.5, and the chance is 0.17. The most it ever gets is 0.17, after 13 tosses"],
  ["3.4", 10, { p: 0.6, f: 0.5, r: 2 }, 2, "0.17 at n = 13", "The bound is 0.5, and the chance is 0.17. The most it ever gets is 0.17, after 13 tosses"],
  ["3.4", 10, { p: 0.6, f: 1, r: 2 }, 2, "0.36 at n = 2", "the chance of a lead of two is largest after two tosses, at 0.36"],
  // Part 4.1: the quitter
  ...[
    [0, "0.92"],
    [1, "$0"],
    [2, "$11.56"],
  ].map(([k, v]) => ["4.1", 100, { p: 0.5 }, k, v, "The chance of quitting \\$1 ahead is 0.92, the mean of the winnings is \\$0, and those who are not ahead have lost \\$11.56 on average"]),
  ...[
    [0, "0.9920"],
    [1, "$0"],
    [2, "$124"],
  ].map(([k, v]) => ["4.1", 10000, { p: 0.5 }, k, v, "Slide $n$ to 10,000: 0.9920, \\$0 and \\$124."]),
  ["4.1", 400, { p: 0.5 }, 2, "$24.08", "Those who are not ahead have lost \\$24.08 on average, about twice as much as after 100 tosses"],
  ["4.1", 10000, { p: 0.45 }, 0, "0.82", "The chance is 0.82, where it levels off. The mean is $-\\$183$."],
  ["4.1", 10000, { p: 0.45 }, 1, "−$183", "The chance is 0.82, where it levels off. The mean is $-\\$183$."],
  ["4.1", 10000, { p: 0.45 }, 2, "$1,009", "they have lost \\$1,009 on average, about 10 cents a toss"],
  ["4.1", 100, { p: 0.55 }, 0, "0.98", "The chance is 0.98, and the mean is \\$0.84, on its way to \\$1"],
  ["4.1", 100, { p: 0.55 }, 1, "$0.84", "The chance is 0.98, and the mean is \\$0.84, on its way to \\$1"],
  ["4.1", 100, { p: 0.55 }, 2, "$8.03", "Those who are not ahead have lost \\$8.03 on average"],
  // Part 4.2: a lead at some time
  ["4.2", 100, { p: 0.6, f: 0.5, r: 2 }, 0, "0.5", "The bound is 0.5. Right after toss 100 the chance is 0.04, and at some time it is 0.42."],
  ["4.2", 100, { p: 0.6, f: 0.5, r: 2 }, 1, "0.04", "The bound is 0.5. Right after toss 100 the chance is 0.04, and at some time it is 0.42."],
  ["4.2", 100, { p: 0.6, f: 0.5, r: 2 }, 2, "0.42", "The bound is 0.5. Right after toss 100 the chance is 0.04, and at some time it is 0.42."],
  ["4.2", 1000, { p: 0.6, f: 0.5, r: 2 }, 1, "1.0 × 10⁻⁷", "the chance right after the last toss is $1.0 \\times 10^{-7}$, and at some time it is 0.43, the same as in 10,000 tosses"],
  ["4.2", 1000, { p: 0.6, f: 0.5, r: 2 }, 2, "0.43", "the chance right after the last toss is $1.0 \\times 10^{-7}$, and at some time it is 0.43, the same as in 10,000 tosses"],
  ["4.2", 1000, { p: 0.6, f: 0.5, r: 2 }, 3, "0.43", "the chance right after the last toss is $1.0 \\times 10^{-7}$, and at some time it is 0.43, the same as in 10,000 tosses"],
  ["4.2", 1000, { p: 0.6, f: 0.25, r: 2 }, 1, "0.10", "At 1,000 tosses the chance right after the last toss is 0.10, and at some time it is 0.42. In 10,000 tosses it is 0.49"],
  ["4.2", 1000, { p: 0.6, f: 0.25, r: 2 }, 2, "0.42", "At 1,000 tosses the chance right after the last toss is 0.10, and at some time it is 0.42. In 10,000 tosses it is 0.49"],
  ["4.2", 1000, { p: 0.6, f: 0.25, r: 2 }, 3, "0.49", "At 1,000 tosses the chance right after the last toss is 0.10, and at some time it is 0.42. In 10,000 tosses it is 0.49"],
  ["4.2", 100, { p: 0.6, f: 0.25, r: 2 }, 2, "0.11", "Slide $n$ to 100: at some time it is only 0.11 there."],
  ["4.2", 10, { p: 0.6, f: 1, r: 2 }, 1, "0.006", "Right after toss 10 the chance is 0.006, which is $0.6^{10}$. At some time it is 0.36, and it is still 0.36 in 10,000 tosses"],
  ["4.2", 10, { p: 0.6, f: 1, r: 2 }, 2, "0.36", "Right after toss 10 the chance is 0.006, which is $0.6^{10}$. At some time it is 0.36, and it is still 0.36 in 10,000 tosses"],
  ["4.2", 10, { p: 0.6, f: 1, r: 2 }, 3, "0.36", "Right after toss 10 the chance is 0.006, which is $0.6^{10}$. At some time it is 0.36, and it is still 0.36 in 10,000 tosses"],
  ["4.2", 10000, { p: 0.6, f: 0.2, r: 2 }, 1, "0", "Both chances are 0, and the tiles say that they stay 0."],
  ["4.2", 10000, { p: 0.6, f: 0.2, r: 2 }, 2, "0", "Both chances are 0, and the tiles say that they stay 0."],
  ["4.2", 10000, { p: 0.6, f: 0.22, r: 2 }, 2, "0.46", "In 10,000 tosses the chance at some time is 0.46"],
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
  ...[0, 1, 2].map((k) => ["4.3", 10000, { p: 0.6, f: 0.2, a: 0.5 }, k, "0", "it never falls to the lower level, and there are no climbs at all"]),
  // Part 4.4: the ratio settles
  ["4.4", 500, { p: 0.6, f: 0.5, k: 3 }, 0, "0.0033", "The chance that the ratio is $\\varepsilon$ or more right after toss 500 is 0.0033, and the chance that it is ever there again is at most 0.006."],
  ["4.4", 500, { p: 0.6, f: 0.5, k: 3 }, 1, "0.006", "The chance that the ratio is $\\varepsilon$ or more right after toss 500 is 0.0033, and the chance that it is ever there again is at most 0.006."],
  ["4.4", 100, { p: 0.6, f: 0.5, k: 3 }, 0, "0.70", "Slide $n$ to 100: 0.70 and 0.76."],
  ["4.4", 100, { p: 0.6, f: 0.5, k: 3 }, 1, "0.76", "Slide $n$ to 100: 0.70 and 0.76."],
  ["4.4", 1000, { p: 0.6, f: 0.5, k: 3 }, 0, "3.9 × 10⁻⁶", "The two chances are $3.9 \\times 10^{-6}$ and $7.8 \\times 10^{-6}$"],
  ["4.4", 1000, { p: 0.6, f: 0.5, k: 3 }, 1, "7.8 × 10⁻⁶", "The two chances are $3.9 \\times 10^{-6}$ and $7.8 \\times 10^{-6}$"],
  ["4.4", 1000, { p: 0.6, f: 0.5, k: 3 }, 3, "×3.1 × 10⁻²⁴", "the gambler in the middle holds $3.1 \\times 10^{-24}$ times Kelly's money"],
  ["4.4", 5000, { p: 0.6, f: 0.1, k: 3 }, 0, "0.0046", "The chances are 0.0046 and 0.0073. The growth rate of the ratio is $-0.0051$"],
  ["4.4", 5000, { p: 0.6, f: 0.1, k: 3 }, 1, "0.0073", "The chances are 0.0046 and 0.0073. The growth rate of the ratio is $-0.0051$"],
  ["4.4", 5000, { p: 0.6, f: 0.1, k: 3 }, 2, "−0.0051", "The chances are 0.0046 and 0.0073. The growth rate of the ratio is $-0.0051$"],
  ["4.4", 500, { p: 0.6, f: 0.5, k: 3 }, 2, "−0.0541", "about a tenth of the $-0.0541$ at a stake of 50%"],
  ["4.4", 300, { p: 0.6, f: 0.5, k: 1 }, 1, "0.015", "At $\\varepsilon = 10^{-1}$ the bound is 0.015, at $10^{-3}$ it is 0.081, and at $10^{-6}$ it is 0.41."],
  ["4.4", 300, { p: 0.6, f: 0.5, k: 3 }, 1, "0.081", "At $\\varepsilon = 10^{-1}$ the bound is 0.015, at $10^{-3}$ it is 0.081, and at $10^{-6}$ it is 0.41."],
  ["4.4", 300, { p: 0.6, f: 0.5, k: 6 }, 1, "0.41", "At $\\varepsilon = 10^{-1}$ the bound is 0.015, at $10^{-3}$ it is 0.081, and at $10^{-6}$ it is 0.41."],
  ["4.4", 700, { p: 0.6, f: 0.5, k: 6 }, 1, "0.0052", "Now slide $n$ to 700: at $10^{-6}$ the bound is 0.0052."],
  // Part 5
  ["5.1", 1000, { p: 0.6, f: 0.3 }, 0, "10", "The sitter-out has missed 10 tosses, then 20."],
  ["5.1", 1000000, { p: 0.6, f: 0.3 }, 0, "20", "The sitter-out has missed 10 tosses, then 20."],
  ["5.1", 1000, { p: 0.6, f: 0.3 }, 1, "1.22", "Their typical gap goes from 1.22 to 1.50"],
  ["5.1", 1000000, { p: 0.6, f: 0.3 }, 1, "1.50", "Their typical gap goes from 1.22 to 1.50"],
  ["5.1", 1000, { p: 0.6, f: 0.3 }, 2, "0.37", "stays near 0.4: 0.37, then 0.40."],
  ["5.1", 1000000, { p: 0.6, f: 0.3 }, 2, "0.40", "stays near 0.4: 0.37, then 0.40."],
  ["5.1", 1000, { p: 0.6, f: 0.3 }, 3, "219", "Your typical gap goes from 219 to $3.3 \\times 10^{2339}$."],
  ["5.1", 1000000, { p: 0.6, f: 0.3 }, 3, "3.3 × 10²³³⁹", "Your typical gap goes from 219 to $3.3 \\times 10^{2339}$."],
  ["5.1", 10000, { p: 0.6, f: 0.3 }, 1, "1.13", "The sitter-out's typical gap is 1.13 here"],
  ["5.1", 10000, { p: 0.6, f: 0.3 }, 0, "14", "With 14 misses, the middle game has 8 heads among them"],
  ["5.1", 1000, { p: 0.6, f: 0.21 }, 3, "1.05", "After 1,000 tosses your typical gap is 1.05 and the sitter-out's is 1.22"],
  ["5.1", 1000, { p: 0.6, f: 0.21 }, 1, "1.22", "After 1,000 tosses your typical gap is 1.05 and the sitter-out's is 1.22"],
  ["5.1", 10000, { p: 0.6, f: 0.21 }, 3, "1.69", "after 10,000 tosses it is 1.69 against 1.13"],
  ["5.1", 10000, { p: 0.6, f: 0.21 }, 1, "1.13", "after 10,000 tosses it is 1.69 against 1.13"],
  ["5.1", 1000000, { p: 0.6, f: 0.21 }, 3, "4.8 × 10²²", "after a million $4.8 \\times 10^{22}$ against 1.50"],
  ["5.1", 1000000, { p: 0.6, f: 0.21 }, 1, "1.50", "after a million $4.8 \\times 10^{22}$ against 1.50"],
  ["5.1", 1000000, { p: 0.7, f: 0.21 }, 1, "5.18", "The sitter-out's typical gap after 20 misses is 5.18, and the chance of being ahead of Kelly is 0.23."],
  ["5.1", 1000000, { p: 0.7, f: 0.21 }, 2, "0.23", "The sitter-out's typical gap after 20 misses is 5.18, and the chance of being ahead of Kelly is 0.23."],

  ["5.2", 10, { p: 0.6, a: 0.5 }, 2, "0.280", "The sum of your shortfalls climbs from 0.280 to 0.858"],
  ["5.2", 10000, { p: 0.6, a: 0.5 }, 2, "0.858", "The sum of your shortfalls climbs from 0.280 to 0.858"],
  ["5.2", 10, { p: 0.6, a: 0.5 }, 3, "0.772", "the standard deviation of the log of the gap from 0.772 to 1.326"],
  ["5.2", 10000, { p: 0.6, a: 0.5 }, 3, "1.326", "the standard deviation of the log of the gap from 0.772 to 1.326"],
  ["5.2", 10, { p: 0.6, a: 0.5 }, 5, "0.37", "Your chance of being ahead of Kelly falls from 0.37 to 0.26."],
  ["5.2", 10000, { p: 0.6, a: 0.5 }, 5, "0.26", "Your chance of being ahead of Kelly falls from 0.37 to 0.26."],
  ["5.2", 10000, { p: 0.6, a: 1 }, 2, "0.161", "The sum stops at 0.161, the standard deviation at 0.588 and the mean gap at 1.40, and your chance of being ahead of Kelly levels off at 0.45."],
  ["5.2", 10000, { p: 0.6, a: 1 }, 3, "0.588", "The sum stops at 0.161, the standard deviation at 0.588 and the mean gap at 1.40, and your chance of being ahead of Kelly levels off at 0.45."],
  ["5.2", 10000, { p: 0.6, a: 1 }, 4, "1.40", "The sum stops at 0.161, the standard deviation at 0.588 and the mean gap at 1.40, and your chance of being ahead of Kelly levels off at 0.45."],
  ["5.2", 10000, { p: 0.6, a: 1 }, 5, "0.45", "The sum stops at 0.161, the standard deviation at 0.588 and the mean gap at 1.40, and your chance of being ahead of Kelly levels off at 0.45."],
  ["5.2", 10000, { p: 0.6, a: 0.55 }, 2, "0.587", "after 10,000 tosses it is only at 0.587"],
  ["5.2", 10000, { p: 0.6, a: 0.4 }, 2, "2.328", "After 10,000 tosses the sum is 2.328, the mean gap is 111, and your chance of being ahead of Kelly is down to 0.14."],
  ["5.2", 10000, { p: 0.6, a: 0.4 }, 4, "111", "After 10,000 tosses the sum is 2.328, the mean gap is 111, and your chance of being ahead of Kelly is down to 0.14."],
  ["5.2", 10000, { p: 0.6, a: 0.4 }, 5, "0.14", "After 10,000 tosses the sum is 2.328, the mean gap is 111, and your chance of being ahead of Kelly is down to 0.14."],

  ["5.3", 1000, { p: 0.6, f: 0.3 }, 0, "×1.0016 and ×1.0045", "The interest is ×1.0016 after a head and ×1.0045 after a tail."],
  ["5.3", 1000, { p: 0.6, f: 0.3 }, 1, "×4.959", "All the interest so far is at least ×4.959, and in the typical game it is ×15.53."],
  ["5.3", 1000, { p: 0.6, f: 0.3 }, 2, "×15.53", "All the interest so far is at least ×4.959, and in the typical game it is ×15.53."],
  ["5.3", 1000, { p: 0.6, f: 0.3 }, 3, "×0.00458", "Your ratio to Kelly there is ×0.00458."],
  ["5.3", 1000, { p: 0.6, f: 0.3 }, 4, "0.049", "The chance that your ratio is 1 or more is 0.049, and the chance that it is ever 1 or more again is at most 0.45."],
  ["5.3", 1000, { p: 0.6, f: 0.3 }, 5, "0.45", "The chance that your ratio is 1 or more is 0.049, and the chance that it is ever 1 or more again is at most 0.45."],
  ["5.3", 10000, { p: 0.6, f: 0.3 }, 1, "×9.0 × 10⁶", "The sure interest is now $9.0 \\times 10^6$, your ratio in the typical game is $4.0 \\times 10^{-24}$, and the bound is $3.3 \\times 10^{-4}$."],
  ["5.3", 10000, { p: 0.6, f: 0.3 }, 3, "×4.0 × 10⁻²⁴", "The sure interest is now $9.0 \\times 10^6$, your ratio in the typical game is $4.0 \\times 10^{-24}$, and the bound is $3.3 \\times 10^{-4}$."],
  ["5.3", 10000, { p: 0.6, f: 0.3 }, 5, "3.3 × 10⁻⁴", "The sure interest is now $9.0 \\times 10^6$, your ratio in the typical game is $4.0 \\times 10^{-24}$, and the bound is $3.3 \\times 10^{-4}$."],
  ["5.3", 1000, { p: 0.6, f: 0.1 }, 0, "×1.0019 and ×1.0035", "The interest is ×1.0019 after a head and ×1.0035 after a tail, as in the first answer below, and all of it is at least ×6.634"],
  ["5.3", 1000, { p: 0.6, f: 0.1 }, 1, "×6.634", "The interest is ×1.0019 after a head and ×1.0035 after a tail, as in the first answer below, and all of it is at least ×6.634"],
  ["5.3", 1000, { p: 0.6, f: 0.2 }, 0, "×1.0000 and ×1.0000", "The interest is ×1.0000 after a head and after a tail, and your ratio stays ×1 for any $n$."],
  ["5.3", 10, { p: 0.6, f: 0.2 }, 3, "×1", "your ratio stays ×1 for any $n$."],
  ["5.3", 10000, { p: 0.6, f: 0.2 }, 3, "×1", "your ratio stays ×1 for any $n$."],

  ["5.4", 10, { p: 0.6, p2: 0.4 }, 0, "1.385", "The typical gap goes from 1.385 to 1.999, and then to $2 - 1.2 \\times 10^{-35}$: as close to 2 as you like, and never 2."],
  ["5.4", 100, { p: 0.6, p2: 0.4 }, 0, "1.999", "The typical gap goes from 1.385 to 1.999, and then to $2 - 1.2 \\times 10^{-35}$: as close to 2 as you like, and never 2."],
  ["5.4", 1000, { p: 0.6, p2: 0.4 }, 0, "2 − 1.2 × 10⁻³⁵", "The typical gap goes from 1.385 to 1.999, and then to $2 - 1.2 \\times 10^{-35}$: as close to 2 as you like, and never 2."],
  ["5.4", 10, { p: 0.6, p2: 0.4 }, 4, "0.37", "The chance that you are level with Kelly or ahead falls from 0.37 to 0.027, and then to $1.0 \\times 10^{-10}$."],
  ["5.4", 100, { p: 0.6, p2: 0.4 }, 4, "0.027", "The chance that you are level with Kelly or ahead falls from 0.37 to 0.027, and then to $1.0 \\times 10^{-10}$."],
  ["5.4", 1000, { p: 0.6, p2: 0.4 }, 4, "1.0 × 10⁻¹⁰", "The chance that you are level with Kelly or ahead falls from 0.37 to 0.027, and then to $1.0 \\times 10^{-10}$."],
  ["5.4", 100, { p: 0.6, p2: 0.55 }, 5, "0.0051", "The money leaves the wrong gambler at only 0.0051 a toss, against 0.0811 before, and the typical gap is 1.249."],
  ["5.4", 100, { p: 0.6, p2: 0.4 }, 5, "0.0811", "The money leaves the wrong gambler at only 0.0051 a toss, against 0.0811 before, and the typical gap is 1.249."],
  ["5.4", 100, { p: 0.6, p2: 0.55 }, 0, "1.249", "The money leaves the wrong gambler at only 0.0051 a toss, against 0.0811 before, and the typical gap is 1.249."],
  ["5.4", 1000, { p: 0.6, p2: 0.55 }, 0, "1.988", "It takes 1,000 tosses to get to 1.988."],
  ["5.4", 100, { p: 0.6, p2: 0.75 }, 5, "0.0541", "The rate is 0.0541, so after 100 tosses the typical gap is 1.991."],
  ["5.4", 100, { p: 0.6, p2: 0.75 }, 0, "1.991", "The rate is 0.0541, so after 100 tosses the typical gap is 1.991."],
  ["5.4", 100, { p: 0.6, p2: 0.75 }, 3, "20.13% on heads", "Your stake there is 20.13% on heads"],
  ["5.4", 100, { p: 0.6, p2: 0.6 }, 0, "1.000", "The gap stays 1.000."],
  ["5.4", 10000, { p: 0.6, p2: 0.6 }, 0, "1.000", "The gap stays 1.000."],

  ["5.5", 100, { p: 0.6 }, 0, "6.74", "The typical gap reads 6.74, 20.9, 64.8 and 205"],
  ["5.5", 1000, { p: 0.6 }, 0, "20.9", "The typical gap reads 6.74, 20.9, 64.8 and 205"],
  ["5.5", 10000, { p: 0.6 }, 0, "64.8", "The typical gap reads 6.74, 20.9, 64.8 and 205"],
  ["5.5", 100000, { p: 0.6 }, 0, "205", "The typical gap reads 6.74, 20.9, 64.8 and 205"],
  ["5.5", 100, { p: 0.6 }, 2, "8.20", "The ceiling, the largest gap of any game, goes from 8.20 to 258."],
  ["5.5", 100000, { p: 0.6 }, 2, "258", "The ceiling, the largest gap of any game, goes from 8.20 to 258."],
  ["5.5", 1000, { p: 0.6 }, 1, "18.2", "The mean gap is 18.2, below the typical 20.9, and the mean of the log of the gap is 2.75."],
  ["5.5", 1000, { p: 0.6 }, 3, "2.75", "The mean gap is 18.2, below the typical 20.9, and the mean of the log of the gap is 2.75."],
  ["5.5", 1000, { p: 0.6 }, 4, "0.17", "The chance of a gap below 10 is 0.17 after 1,000 tosses, 0.04 after 10,000 and 0.011 after 100,000"],
  ["5.5", 10000, { p: 0.6 }, 4, "0.04", "The chance of a gap below 10 is 0.17 after 1,000 tosses, 0.04 after 10,000 and 0.011 after 100,000"],
  ["5.5", 100000, { p: 0.6 }, 4, "0.011", "The chance of a gap below 10 is 0.17 after 1,000 tosses, 0.04 after 10,000 and 0.011 after 100,000"],
  ["5.5", 1000, { p: 0.6 }, 5, "0.011", "The chance that the learner is ahead of Kelly is 0.011, then 0.003, then $8.7 \\times 10^{-4}$."],
  ["5.5", 10000, { p: 0.6 }, 5, "0.003", "The chance that the learner is ahead of Kelly is 0.011, then 0.003, then $8.7 \\times 10^{-4}$."],
  ["5.5", 100000, { p: 0.6 }, 5, "8.7 × 10⁻⁴", "The chance that the learner is ahead of Kelly is 0.011, then 0.003, then $8.7 \\times 10^{-4}$."],
  ["5.5", 10000, { p: 0.7 }, 0, "69.4", "The typical gap is 69.4, the number of the second answer below, and the ceiling is 87.1."],
  ["5.5", 10000, { p: 0.7 }, 2, "87.1", "The typical gap is 69.4, the number of the second answer below, and the ceiling is 87.1."],

  ["5.6", 1000, { p: 0.6, K: 5 }, 0, "21.1", "The typical gap with the list reads 21.1, 66.0, 91.0, then $101 - 0.066$ at 50,000 tosses and $101 - 7.0 \\times 10^{-6}$ at 100,000."],
  ["5.6", 10000, { p: 0.6, K: 5 }, 0, "66.0", "The typical gap with the list reads 21.1, 66.0, 91.0, then $101 - 0.066$ at 50,000 tosses and $101 - 7.0 \\times 10^{-6}$ at 100,000."],
  ["5.6", 20000, { p: 0.6, K: 5 }, 0, "91.0", "The typical gap with the list reads 21.1, 66.0, 91.0, then $101 - 0.066$ at 50,000 tosses and $101 - 7.0 \\times 10^{-6}$ at 100,000."],
  ["5.6", 50000, { p: 0.6, K: 5 }, 0, "101 − 0.066", "The typical gap with the list reads 21.1, 66.0, 91.0, then $101 - 0.066$ at 50,000 tosses and $101 - 7.0 \\times 10^{-6}$ at 100,000."],
  ["5.6", 100000, { p: 0.6, K: 5 }, 0, "101 − 7.0 × 10⁻⁶", "The typical gap with the list reads 21.1, 66.0, 91.0, then $101 - 0.066$ at 50,000 tosses and $101 - 7.0 \\times 10^{-6}$ at 100,000."],
  ["5.6", 1000, { p: 0.6, K: 5 }, 1, "20.9", "The learner's reads 20.9, 64.8, 91.6, 145 and 205."],
  ["5.6", 10000, { p: 0.6, K: 5 }, 1, "64.8", "The learner's reads 20.9, 64.8, 91.6, 145 and 205."],
  ["5.6", 20000, { p: 0.6, K: 5 }, 1, "91.6", "The learner's reads 20.9, 64.8, 91.6, 145 and 205."],
  ["5.6", 50000, { p: 0.6, K: 5 }, 1, "145", "The learner's reads 20.9, 64.8, 91.6, 145 and 205."],
  ["5.6", 100000, { p: 0.6, K: 5 }, 1, "205", "The learner's reads 20.9, 64.8, 91.6, 145 and 205."],
  ["5.6", 1000, { p: 0.6, K: 5 }, 2, "0", "The chance that the list does better reads 0 at 1,000 tosses, then 0.31, 0.54, 0.73 and 0.83."],
  ["5.6", 10000, { p: 0.6, K: 5 }, 2, "0.31", "The chance that the list does better reads 0 at 1,000 tosses, then 0.31, 0.54, 0.73 and 0.83."],
  ["5.6", 20000, { p: 0.6, K: 5 }, 2, "0.54", "The chance that the list does better reads 0 at 1,000 tosses, then 0.31, 0.54, 0.73 and 0.83."],
  ["5.6", 50000, { p: 0.6, K: 5 }, 2, "0.73", "The chance that the list does better reads 0 at 1,000 tosses, then 0.31, 0.54, 0.73 and 0.83."],
  ["5.6", 100000, { p: 0.6, K: 5 }, 2, "0.83", "The chance that the list does better reads 0 at 1,000 tosses, then 0.31, 0.54, 0.73 and 0.83."],
  ["5.6", 1000, { p: 0.6, K: 5 }, 0, "21.1", "21.1 against 20.9"],
  ["5.6", 1000, { p: 0.6, K: 5 }, 1, "20.9", "21.1 against 20.9"],
  ["5.6", 20000, { p: 0.6, K: 5 }, 0, "91.0", "after 20,000 tosses, where the gap is 91.0"],
  ["5.6", 10000, { p: 0.6, K: 5 }, 2, "0.31", "It is 0.31 after 10,000 tosses, 0.54 after 20,000 and 0.83 after 100,000."],
  ["5.6", 100, { p: 0.6, K: 2 }, 0, "6 − 0.0091", "At 100 tosses the typical gap is $6 - 0.0091$, and the chance that the list does better than the learner is 0.53."],
  ["5.6", 100, { p: 0.6, K: 2 }, 2, "0.53", "At 100 tosses the typical gap is $6 - 0.0091$, and the chance that the list does better than the learner is 0.53."],
  ["5.6", 1000, { p: 0.6, K: 2 }, 0, "6 − 1.8 × 10⁻³⁴", "At 1,000 tosses the gap is $6 - 1.8 \\times 10^{-34}$, and the chance is 0.91."],
  ["5.6", 1000, { p: 0.6, K: 2 }, 2, "0.91", "At 1,000 tosses the gap is $6 - 1.8 \\times 10^{-34}$, and the chance is 0.91."],
  ["5.6", 1000, { p: 0.6, K: 2 }, 0, "6 − 1.8 × 10⁻³⁴", "| typically $6 - 1.8 \\times 10^{-34}$ | closes in on 6 |"],
  ["5.6", 100, { p: 0.6, K: 1 }, 0, "16.8", "At 100 tosses the typical gap is 16.8, against the learner's 6.74, and the chance that the list does better is 0.14."],
  ["5.6", 100, { p: 0.6, K: 1 }, 1, "6.74", "At 100 tosses the typical gap is 16.8, against the learner's 6.74, and the chance that the list does better is 0.14."],
  ["5.6", 100, { p: 0.6, K: 1 }, 2, "0.14", "At 100 tosses the typical gap is 16.8, against the learner's 6.74, and the chance that the list does better is 0.14."],
  ["5.6", 1000, { p: 0.6, K: 1 }, 0, "2.8 × 10⁹", "At 1,000 tosses the gap is $2.8 \\times 10^9$, and the chance is $2.3 \\times 10^{-6}$."],
  ["5.6", 1000, { p: 0.6, K: 1 }, 2, "2.3 × 10⁻⁶", "At 1,000 tosses the gap is $2.8 \\times 10^9$, and the chance is $2.3 \\times 10^{-6}$."],
  ["5.6", 1000, { p: 0.6, K: 1 }, 0, "2.8 × 10⁹", "= 5\\,e^{1{,}000 \\times 0.0201} = 2.8 \\times 10^9$."],
  ["5.6", 1000, { p: 0.6, K: 1 }, 0, "2.8 × 10⁹", "| typically $2.8 \\times 10^9$ | grows without limit"],
  ["5.6", 100000, { p: 0.6, K: 6 }, 0, "206", "The typical gap is 206, and the learner's 205, and the chance that the list does better is 0."],
  ["5.6", 100000, { p: 0.6, K: 6 }, 1, "205", "The typical gap is 206, and the learner's 205, and the chance that the list does better is 0."],
  ["5.6", 100000, { p: 0.6, K: 6 }, 2, "0", "The typical gap is 206, and the learner's 205, and the chance that the list does better is 0."],
  ["5.6", 1000, { p: 0.7, K: 1 }, 0, "3,014", "The lab shows the same 3,014 with 5 candidates, the coin at 70% and 1,000 tosses."],
  ["5.6", 1000, { p: 0.6, K: 6 }, 3, "1,001", "With 1,001 candidates the gap closes in on 1,001 and never gets there"],
  ["6.1", 100, { p: 0.6, e: 6 }, 2, "89.1%", "At toss 100 the goal needs 89.1% heads, and the race is over with a chance of $4.2 \\times 10^{-11}$."],
  ["6.1", 100, { p: 0.6, e: 6 }, 0, "4.2 × 10⁻¹¹", "At toss 100 the goal needs 89.1% heads, and the race is over with a chance of $4.2 \\times 10^{-11}$."],
  ["6.1", 500, { p: 0.6, e: 6 }, 2, "61.8%", "At toss 500 it needs 61.8%, and the chance is 0.24."],
  ["6.1", 500, { p: 0.6, e: 6 }, 0, "0.24", "At toss 500 it needs 61.8%, and the chance is 0.24."],
  ["6.1", 700, { p: 0.6, e: 6 }, 2, "59.9%", "At toss 700 it needs 59.9%, less than the coin's 60%, and the chance is 0.59."],
  ["6.1", 700, { p: 0.6, e: 6 }, 0, "0.59", "At toss 700 it needs 59.9%, less than the coin's 60%, and the chance is 0.59."],
  ["6.1", 1000, { p: 0.6, e: 6 }, 0, "0.88", "The race is over with a chance of 0.88, and then $1 - 4.0 \\times 10^{-22}$."],
  ["6.1", 10000, { p: 0.6, e: 6 }, 0, "1 − 4.0 × 10⁻²²", "The race is over with a chance of 0.88, and then $1 - 4.0 \\times 10^{-22}$."],
  ["6.1", 1000, { p: 0.6, e: 6 }, 1, "0.84", "is a little smaller, 0.84 and then $1 - 3.0 \\times 10^{-21}$"],
  ["6.1", 10000, { p: 0.6, e: 6 }, 1, "1 − 3.0 × 10⁻²¹", "is a little smaller, 0.84 and then $1 - 3.0 \\times 10^{-21}$"],
  ["6.1", 1000, { p: 0.6, e: 6 }, 2, "58.4%", "The goal needs 58.4% heads, and then 55.4%."],
  ["6.1", 10000, { p: 0.6, e: 6 }, 2, "55.4%", "The goal needs 58.4% heads, and then 55.4%."],
  ["6.1", 100, { p: 0.6, e: 6 }, 2, "89.1%", "the share is 89.1% at toss 100, 58.4% at toss 1,000, and 55.4% at toss 10,000"],
  ["6.1", 1000, { p: 0.6, e: 6 }, 2, "58.4%", "the share is 89.1% at toss 100, 58.4% at toss 1,000, and 55.4% at toss 10,000"],
  ["6.1", 10000, { p: 0.6, e: 6 }, 2, "55.4%", "the share is 89.1% at toss 100, 58.4% at toss 1,000, and 55.4% at toss 10,000"],
  ["6.1", 686, { p: 0.6, e: 6 }, 1, "0.50", "at toss 686 about half of the gamblers hold the goal or more, and the chance is 0.50"],
  ["6.1", 1000, { p: 0.6, e: 6 }, 3, "$5.6 × 10⁸", "| \\$560 million in the middle game at toss 1,000 |"],
  ["6.1", 1000, { p: 0.6, e: 6 }, 2, "58.4%", "| 58.4% at toss 1,000 |"],
  ["6.1", 1000, { p: 0.6, e: 6 }, 1, "0.84", "| 0.84 at toss 1,000 |"],
  ["6.1", 1000, { p: 0.6, e: 6 }, 0, "0.88", "| 0.88 at toss 1,000 |"],
  ["6.1", 10000, { p: 0.6, e: 6 }, 3, "$2.8 × 10⁸⁷", "After 10,000 tosses Kelly holds $\\$2.8 \\times 10^{87}$ in the middle game"],
  ["6.1", 1000, { p: 0.6, e: 12 }, 0, "0.14", "Now the race is over with a chance of only 0.14."],
  ["6.1", 1000, { p: 0.6, e: 12 }, 4, "1,376.37", "and the mean race takes 1,376.37"],
  ["6.1", 2000, { p: 0.6, e: 12 }, 0, "0.94", "At toss 2,000 the chance is 0.94."],
  ["6.1", 10000, { p: 0.55, e: 12 }, 4, "5,525.68", "The race to \\$1 trillion takes 5,525.68 tosses on average, and at toss 10,000 it is over with a chance of 0.9916."],
  ["6.1", 10000, { p: 0.55, e: 12 }, 0, "0.9916", "The race to \\$1 trillion takes 5,525.68 tosses on average, and at toss 10,000 it is over with a chance of 0.9916."],
  ["6.2", 500, { f: 0.3, e: 6 }, 0, "468.84", "the referee at toss 500 finds $468.84 = 343.41 + 125.43$"],
  ["6.2", 500, { f: 0.3, e: 6 }, 1, "343.41", "the referee at toss 500 finds $468.84 = 343.41 + 125.43$"],
  ["6.2", 500, { f: 0.3, e: 6 }, 2, "125.43", "the referee at toss 500 finds $468.84 = 343.41 + 125.43$"],
  ["6.2", 500, { f: 0.3, e: 6 }, 3, "0.76", "| 0.76 at toss 500, 0.34 at toss 1,000 |"],
  ["6.2", 1000, { f: 0.3, e: 6 }, 3, "0.34", "| 0.76 at toss 500, 0.34 at toss 1,000 |"],
  ["6.2", 500, { f: 0.3, e: 6 }, 0, "468.84", "| 468.84 at toss 500 |"],
  ["6.2", 500, { f: 0.3, e: 6 }, 1, "343.41", "| 343.41 at toss 500 |"],
  ["6.2", 500, { f: 0.3, e: 6 }, 2, "125.43", "| 125.43 at toss 500 |"],
  ["6.2", 500, { f: 0.2, e: 6 }, 3, "0.76", "Of the crowd, 76% are still racing, the 760 of the first section."],
  ["6.2", 500, { f: 0.2, e: 6 }, 0, "478.39", "The mean number of tosses so far is 478.39, and all of it is distance: Kelly has no shortfalls."],
  ["6.2", 500, { f: 0.2, e: 6 }, 1, "478.39", "The mean number of tosses so far is 478.39, and all of it is distance: Kelly has no shortfalls."],
  ["6.2", 500, { f: 0.2, e: 6 }, 2, "0.00", "The mean number of tosses so far is 478.39, and all of it is distance: Kelly has no shortfalls."],
  ["6.2", 500, { f: 0.3, e: 6 }, 0, "468.84", "At toss 500 the mean number of tosses so far is 468.84: 343.41 for the distance, and 125.43 for the shortfalls."],
  ["6.2", 500, { f: 0.3, e: 6 }, 1, "343.41", "At toss 500 the mean number of tosses so far is 468.84: 343.41 for the distance, and 125.43 for the shortfalls."],
  ["6.2", 500, { f: 0.3, e: 6 }, 2, "125.43", "At toss 500 the mean number of tosses so far is 468.84: 343.41 for the distance, and 125.43 for the shortfalls."],
  ["6.2", 1000, { f: 0.3, e: 6 }, 0, "734.65", "At toss 1,000 the mean number of tosses so far is 734.65, with 538.10 for the distance and 196.54 for the shortfalls (up to rounding), and 34% are still racing."],
  ["6.2", 1000, { f: 0.3, e: 6 }, 1, "538.10", "At toss 1,000 the mean number of tosses so far is 734.65, with 538.10 for the distance and 196.54 for the shortfalls (up to rounding), and 34% are still racing."],
  ["6.2", 1000, { f: 0.3, e: 6 }, 2, "196.54", "At toss 1,000 the mean number of tosses so far is 734.65, with 538.10 for the distance and 196.54 for the shortfalls (up to rounding), and 34% are still racing."],
  ["6.2", 1000, { f: 0.3, e: 6 }, 3, "0.34", "At toss 1,000 the mean number of tosses so far is 734.65, with 538.10 for the distance and 196.54 for the shortfalls (up to rounding), and 34% are still racing."],
  ["6.2", 10000, { f: 0.3, e: 6 }, 0, "944.79", "At toss 10,000 the bill reads $944.79 = 692.03 + 252.76$."],
  ["6.2", 10000, { f: 0.3, e: 6 }, 1, "692.03", "At toss 10,000 the bill reads $944.79 = 692.03 + 252.76$."],
  ["6.2", 10000, { f: 0.3, e: 6 }, 2, "252.76", "At toss 10,000 the bill reads $944.79 = 692.03 + 252.76$."],
  ["6.2", 10000, { f: 0.3, e: 6 }, 3, "9.0 × 10⁻⁷", "A share of $9.0 \\times 10^{-7}$ is still racing"],
  ["6.2", 10000, { f: 0.3, e: 1 }, 0, "164.17", "This race takes 164.17 tosses on average, and more than a quarter of that is shortfalls: 43.92 tosses, against 120.25 for the distance."],
  ["6.2", 10000, { f: 0.3, e: 1 }, 1, "120.25", "This race takes 164.17 tosses on average, and more than a quarter of that is shortfalls: 43.92 tosses, against 120.25 for the distance."],
  ["6.2", 10000, { f: 0.3, e: 1 }, 2, "43.92", "This race takes 164.17 tosses on average, and more than a quarter of that is shortfalls: 43.92 tosses, against 120.25 for the distance."],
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
  ["6.3", 10000, { p: 0.6, f: 0.3 }, 3, "$2.8 × 10⁸⁷", "A race whose floor is 10,000 tosses goes from \\$1 to $\\$2.8 \\times 10^{87}$"],
  ["6.3", 1000, { p: 0.6, f: 0.3 }, 3, "$5.6 × 10⁸", "which is the floor of a race to \\$560 million"],
  ["6.3", 500, { p: 0.6, f: 0.25 }, 2, "32.8", "Your gambler's sum goes from 32.8 tosses to 39.4, and so it passes the splitter's 34.4 on the way."],
  ["6.3", 600, { p: 0.6, f: 0.25 }, 2, "39.4", "Your gambler's sum goes from 32.8 tosses to 39.4, and so it passes the splitter's 34.4 on the way."],
  ["6.3", 600, { p: 0.6, f: 0.25 }, 0, "34.4", "Your gambler's sum goes from 32.8 tosses to 39.4, and so it passes the splitter's 34.4 on the way."],
  ["6.3", 2000, { p: 0.6, f: 0.25 }, 2, "131", "Your gambler's sum is 131 against the learner's 154, and then 197 against 164."],
  ["6.3", 2000, { p: 0.6, f: 0.25 }, 1, "154", "Your gambler's sum is 131 against the learner's 154, and then 197 against 164."],
  ["6.3", 3000, { p: 0.6, f: 0.25 }, 2, "197", "Your gambler's sum is 131 against the learner's 154, and then 197 against 164."],
  ["6.3", 3000, { p: 0.6, f: 0.25 }, 1, "164", "Your gambler's sum is 131 against the learner's 154, and then 197 against 164."],
  ["6.3", 1000, { p: 0.75, f: 0.25 }, 0, "5.3", "The splitter's sum is worth only $\\log 2/0.1308 = 5.3$ tosses"],
  ["6.3", 1000, { p: 0.75, f: 0.25 }, 1, "22.0", "and the learner's 22.0"],
  ["6.3", 1000, { p: 0.75, f: 0.25 }, 2, "270", "their sum is worth 270 tosses"],
  ["6.3", 10000, { p: 0.6, f: 0.25 }, 3, "$2.8 × 10⁸⁷", "The last tile is the goal of a race whose floor is 10,000 tosses, $\\$2.8 \\times 10^{87}$."],
  ["6.4", 2, { b: 5 }, 0, "0.44", "You are at the goal with a chance of 0.44, and the bet to the goal is there with 0.67."],
  ["6.4", 2, { b: 5 }, 1, "0.67", "You are at the goal with a chance of 0.44, and the bet to the goal is there with 0.67."],
  ["6.4", 2, { b: 5 }, 2, "2.00", "The mean numbers of plays so far are 2.00 and 1.33."],
  ["6.4", 2, { b: 5 }, 3, "1.33", "The mean numbers of plays so far are 2.00 and 1.33."],
  ["6.4", 5, { b: 5 }, 0, "0.84", "At play 5 your chance is 0.84, against 0.73."],
  ["6.4", 5, { b: 5 }, 1, "0.73", "At play 5 your chance is 0.84, against 0.73."],
  ["6.4", 5, { b: 5 }, 2, "3.07", "The mean numbers of plays so far are 3.07 and 2.33 at play 5, 4.12 and 4.21 at play 20, and 4.33 and 4.67 at play 100."],
  ["6.4", 5, { b: 5 }, 3, "2.33", "The mean numbers of plays so far are 3.07 and 2.33 at play 5, 4.12 and 4.21 at play 20, and 4.33 and 4.67 at play 100."],
  ["6.4", 20, { b: 5 }, 2, "4.12", "The mean numbers of plays so far are 3.07 and 2.33 at play 5, 4.12 and 4.21 at play 20, and 4.33 and 4.67 at play 100."],
  ["6.4", 20, { b: 5 }, 3, "4.21", "The mean numbers of plays so far are 3.07 and 2.33 at play 5, 4.12 and 4.21 at play 20, and 4.33 and 4.67 at play 100."],
  ["6.4", 100, { b: 5 }, 2, "4.33", "The mean numbers of plays so far are 3.07 and 2.33 at play 5, 4.12 and 4.21 at play 20, and 4.33 and 4.67 at play 100."],
  ["6.4", 100, { b: 5 }, 3, "4.67", "The mean numbers of plays so far are 3.07 and 2.33 at play 5, 4.12 and 4.21 at play 20, and 4.33 and 4.67 at play 100."],
  ["6.4", 3, { b: 5 }, 2, "2.56", "| 2.56 after 3 plays |"],
  ["6.4", 1, { b: 11 }, 0, "0.67", "The chance of being there is 0.67."],
  ["6.5", 10, { c: 1 }, 3, "$1.22", "The goal is only \\$1.22, but Kelly needs 5.62 tosses more than the floor, 35.96% of the race."],
  ["6.5", 10, { c: 1 }, 0, "5.62", "The goal is only \\$1.22, but Kelly needs 5.62 tosses more than the floor, 35.96% of the race."],
  ["6.5", 10, { c: 1 }, 1, "35.96%", "The goal is only \\$1.22, but Kelly needs 5.62 tosses more than the floor, 35.96% of the race."],
  ["6.5", 100, { c: 1 }, 0, "4.02", "Kelly is 4.02 and then 4.10 tosses above it, which is 3.86% and then 0.41% of the race."],
  ["6.5", 1000, { c: 1 }, 0, "4.10", "Kelly is 4.02 and then 4.10 tosses above it, which is 3.86% and then 0.41% of the race."],
  ["6.5", 100, { c: 1 }, 1, "3.86%", "Kelly is 4.02 and then 4.10 tosses above it, which is 3.86% and then 0.41% of the race."],
  ["6.5", 1000, { c: 1 }, 1, "0.41%", "Kelly is 4.02 and then 4.10 tosses above it, which is 3.86% and then 0.41% of the race."],
  ["6.5", 1000, { c: 1 }, 3, "$5.6 × 10⁸", "| \\$560 million |"],
  ["6.5", 1000, { c: 1 }, 0, "4.10", "| 4.10 tosses |"],
  ["6.5", 1000, { c: 1 }, 1, "0.41%", "| 0.41% |"],
  ["6.5", 686, { c: 1 }, 1, "0.6%", "it is 0.6% at \\$1,000,000, where $n = 686$"],
  ["6.5", 1000, { c: 0 }, 0, "8.71", "At a floor of 1,000 tosses Kelly is 8.71 tosses above it, which is where it settles, and the most that it can be is 19.03."],
  ["6.5", 1000, { c: 0 }, 2, "19.03", "At a floor of 1,000 tosses Kelly is 8.71 tosses above it, which is where it settles, and the most that it can be is 19.03."],
  ["6.5", 100, { c: 5 }, 0, "0.69", "At a floor of 100 tosses Kelly is 0.69 tosses above it, at 700 only 0.15, and at 1,000 it is 2.22, close to the most there can be, 2.34."],
  ["6.5", 700, { c: 5 }, 0, "0.15", "At a floor of 100 tosses Kelly is 0.69 tosses above it, at 700 only 0.15, and at 1,000 it is 2.22, close to the most there can be, 2.34."],
  ["6.5", 1000, { c: 5 }, 0, "2.22", "At a floor of 100 tosses Kelly is 0.69 tosses above it, at 700 only 0.15, and at 1,000 it is 2.22, close to the most there can be, 2.34."],
  ["6.5", 1000, { c: 5 }, 2, "2.34", "At a floor of 100 tosses Kelly is 0.69 tosses above it, at 700 only 0.15, and at 1,000 it is 2.22, close to the most there can be, 2.34."],
  ["6.5", 1000, { c: 5 }, 3, "$1.8 × 10⁸⁹", "At a floor of 1,000 tosses the goal is $\\$1.8 \\times 10^{89}$"],
  ["7.1", 3, { p: 0.6, x: 500 }, 0, "$125.00", "A ticket costs \\$125, then 98 cents, then $\\$7.9 \\times 10^{-28}$, and then $\\$9.3 \\times 10^{-299}$."],
  ["7.1", 10, { p: 0.6, x: 500 }, 0, "$0.98", "A ticket costs \\$125, then 98 cents, then $\\$7.9 \\times 10^{-28}$, and then $\\$9.3 \\times 10^{-299}$."],
  ["7.1", 100, { p: 0.6, x: 500 }, 0, "$7.9 × 10⁻²⁸", "A ticket costs \\$125, then 98 cents, then $\\$7.9 \\times 10^{-28}$, and then $\\$9.3 \\times 10^{-299}$."],
  ["7.1", 1000, { p: 0.6, x: 500 }, 0, "$9.3 × 10⁻²⁹⁹", "A ticket costs \\$125, then 98 cents, then $\\$7.9 \\times 10^{-28}$, and then $\\$9.3 \\times 10^{-299}$."],
  ["7.1", 3, { p: 0.6, x: 500 }, 3, "64.8%", "The best chance is 64.8%, then 73.3% and 97.8%, and then $1 - 8.4 \\times 10^{-11}$."],
  ["7.1", 10, { p: 0.6, x: 500 }, 3, "73.3%", "The best chance is 64.8%, then 73.3% and 97.8%, and then $1 - 8.4 \\times 10^{-11}$."],
  ["7.1", 100, { p: 0.6, x: 500 }, 3, "97.8%", "The best chance is 64.8%, then 73.3% and 97.8%, and then $1 - 8.4 \\times 10^{-11}$."],
  ["7.1", 1000, { p: 0.6, x: 500 }, 3, "1 − 8.4 × 10⁻¹¹", "The best chance is 64.8%, then 73.3% and 97.8%, and then $1 - 8.4 \\times 10^{-11}$."],
  ["7.1", 100, { p: 0.6, x: 500 }, 3, "97.8%", "With 100 tosses left it is 97.8%, and with 1,000 tosses left it misses 1 by $8.4 \\times 10^{-11}$"],
  ["7.1", 3, { p: 0.6, x: 500 }, 1, "4", "**Go back to 3 tosses, and step to 4.** Your money buys twice as many tickets, but the best chance stays at 64.8%."],
  ["7.1", 4, { p: 0.6, x: 500 }, 1, "8", "**Go back to 3 tosses, and step to 4.** Your money buys twice as many tickets, but the best chance stays at 64.8%."],
  ["7.1", 4, { p: 0.6, x: 500 }, 3, "64.8%", "**Go back to 3 tosses, and step to 4.** Your money buys twice as many tickets, but the best chance stays at 64.8%."],
  ["7.1", 9, { p: 0.6, x: 500 }, 3, "73.3%", "Step from 9 tosses to 10, and it stays at 73.3%."],
  ["7.1", 10, { p: 0.6, x: 500 }, 3, "73.3%", "Step from 9 tosses to 10, and it stays at 73.3%."],
  ["7.1", 100, { p: 0.6, x: 10 }, 2, "37 tails", "With 100 tosses left your tickets allow 37 tails, and the best chance is 37.4%."],
  ["7.1", 100, { p: 0.6, x: 10 }, 3, "37.4%", "With 100 tosses left your tickets allow 37 tails, and the best chance is 37.4%."],
  ["7.1", 1000, { p: 0.6, x: 10 }, 2, "462 tails", "they allow 462 tails, and the best chance misses 1 by only $2.6 \\times 10^{-5}$"],
  ["7.1", 1000, { p: 0.6, x: 10 }, 3, "1 − 2.6 × 10⁻⁵", "they allow 462 tails, and the best chance misses 1 by only $2.6 \\times 10^{-5}$"],
  ["7.1", 100, { p: 0.6, x: 10 }, 2, "37 tails", "With \\$10 and 100 tosses left, your money buys every ticket with at most 37 tails, and your best chance is 37.4%."],
  ["7.1", 1000, { p: 0.6, x: 10 }, 2, "462 tails", "the same \\$10 buy every ticket with at most 462 tails"],
  ["7.1", 1000, { p: 0.6, x: 1 }, 2, "450 tails", "Even \\$1 buys every ticket with at most 450 tails, and wins with a chance of 99.95%."],
  ["7.1", 1000, { p: 0.6, x: 1 }, 3, "99.95%", "Even \\$1 buys every ticket with at most 450 tails, and wins with a chance of 99.95%."],
  ["7.1", 1000, { p: 0.51, x: 500 }, 3, "73.6%", "With 1,000 tosses left the best chance is only 73.6%."],
  ["7.1", 1000, { p: 0.51, x: 500 }, 2, "499 tails", "and your tickets allow 499, less than one give-or-take more"],
  ["7.1", 10, { p: 0.6, x: 500 }, 0, "$0.98", "| 98 cents | goes to \\$0"],
  ["7.1", 10, { p: 0.6, x: 500 }, 1, "512", "| 512 | grows without limit |"],
  ["7.1", 10, { p: 0.6, x: 500 }, 2, "4 tails", "| $(n-1)/2$ for odd $n$, and $n/2 - 1$ for even $n$ | 4 |"],
  ["7.1", 10, { p: 0.6, x: 500 }, 3, "73.3%", "| 73.3% | goes to 1 |"],
  ["7.2", 3, { p: 0.6, s: 0.34 }, 0, "1 tail", "**Set $\\tau$ to 34% and $n$ to 3.** The allowance is one tail, its stone is \\$500, and it wins with a chance of 64.8%."],
  ["7.2", 3, { p: 0.6, s: 0.34 }, 1, "$500.00", "**Set $\\tau$ to 34% and $n$ to 3.** The allowance is one tail, its stone is \\$500, and it wins with a chance of 64.8%."],
  ["7.2", 3, { p: 0.6, s: 0.34 }, 2, "64.8%", "**Set $\\tau$ to 34% and $n$ to 3.** The allowance is one tail, its stone is \\$500, and it wins with a chance of 64.8%."],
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
  ["7.2", 1000, { p: 0.6, s: 0.35 }, 1, "$8.1 × 10⁻¹⁹", "With 1,000 tosses left the stone costs $\\$8.1 \\times 10^{-19}$, and it wins with a chance of only $6.5 \\times 10^{-4}$."],
  ["7.2", 1000, { p: 0.6, s: 0.35 }, 2, "6.5 × 10⁻⁴", "With 1,000 tosses left the stone costs $\\$8.1 \\times 10^{-19}$, and it wins with a chance of only $6.5 \\times 10^{-4}$."],
  ["7.2", 1000, { p: 0.7, s: 0.35 }, 1, "$8.1 × 10⁻¹⁹", "The price stays where it is, because it is a fair coin's chance."],
  ["7.2", 1000, { p: 0.7, s: 0.35 }, 3, "300 ± 14.5", "But this coin brings only 300 tails on average"],
  ["7.2", 1000, { p: 0.7, s: 0.35 }, 2, "1 − 2.9 × 10⁻⁴", "and now the stone wins with a chance of $1 - 2.9 \\times 10^{-4}$."],
  ["7.2", 1000, { p: 0.6, s: 0.45 }, 1, "$0.87", "With 1,000 tosses left, the stone of 450 tails costs 87 cents, and it wins with a chance of 99.94%."],
  ["7.2", 1000, { p: 0.6, s: 0.45 }, 2, "99.94%", "With 1,000 tosses left, the stone of 450 tails costs 87 cents, and it wins with a chance of 99.94%."],
  ["7.2", 1000, { p: 0.6, s: 0.45 }, 1, "$0.87", "| 87 cents | goes to \\$0 if"],
  ["7.2", 1000, { p: 0.6, s: 0.45 }, 2, "99.94%", "| 99.94% | goes to 0 if"],
  ["7.2", 1000, { p: 0.6, s: 0.45 }, 3, "400 ± 15.5", "| 400, give or take 15.5 |"],
  ["7.2", 1000, { p: 0.6, s: 0.45 }, 1, "$0.87", "The lab says 87 cents, and 99.94%."],
  ["7.2", 1000, { p: 0.6, s: 0.45 }, 2, "99.94%", "The lab says 87 cents, and 99.94%."],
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
  ["7.3", 10000, { p: 0.75, x: 500 }, 2, "$250.00", "Kelly's bet from \\$500 is still \\$250, more than sixty times the tallest triangle, \\$3.99."],
  ["7.3", 10000, { p: 0.75, x: 500 }, 1, "$3.99", "Kelly's bet from \\$500 is still \\$250, more than sixty times the tallest triangle, \\$3.99."],
  ["7.3", 100, { p: 0.6, x: 500 }, 1, "$39.79", "and the exact height is \\$39.79"],
  ["7.3", 10000, { p: 0.6, x: 500 }, 1, "$3.99", "With 10,000 tosses left both are \\$3.99."],
  ["7.3", 10000, { p: 0.6, x: 500 }, 1, "$3.99", "With 10,000 tosses left the tallest triangle is \\$3.99, a twenty-fifth of Kelly's \\$100."],
  ["7.3", 100, { p: 0.6, x: 500 }, 1, "$39.79", "| \\$39.79 | goes to \\$0, like $\\$399/\\sqrt{n}$ |"],
  ["7.3", 100, { p: 0.6, x: 500 }, 0, "$0", "| \\$0 | goes to \\$0 |"],
  ["7.3", 100, { p: 0.6, x: 500 }, 2, "$100.00", "| \\$100 | stays at \\$100 |"],
  ["7.3", 100, { p: 0.6, x: 500 }, 3, "100", "| $n$ | 100 | grows without limit |"],
  ["7.4", 100, { p: 0.6 }, 0, "43 tails", "Kelly allows 43 tails, and then 447."],
  ["7.4", 1000, { p: 0.6 }, 0, "447 tails", "Kelly allows 43 tails, and then 447."],
  ["7.4", 100, { p: 0.6 }, 1, "49 tails", "The best strategy allows 49, and then 499."],
  ["7.4", 1000, { p: 0.6 }, 1, "499 tails", "The best strategy allows 49, and then 499."],
  ["7.4", 100, { p: 0.6 }, 2, "0.6", "Kelly's cushion grows from 0.6 give-or-takes to 3.0, and Kelly's chance from 76.3% to 99.9%."],
  ["7.4", 1000, { p: 0.6 }, 2, "3.0", "Kelly's cushion grows from 0.6 give-or-takes to 3.0, and Kelly's chance from 76.3% to 99.9%."],
  ["7.4", 100, { p: 0.6 }, 3, "76.3%", "Kelly's cushion grows from 0.6 give-or-takes to 3.0, and Kelly's chance from 76.3% to 99.9%."],
  ["7.4", 1000, { p: 0.6 }, 3, "99.9%", "Kelly's cushion grows from 0.6 give-or-takes to 3.0, and Kelly's chance from 76.3% to 99.9%."],
  ["7.4", 400, { p: 0.6 }, 2, "1.8", "it is 1.8, and then 2.1"],
  ["7.4", 500, { p: 0.6 }, 2, "2.1", "it is 1.8, and then 2.1"],
  ["7.4", 400, { p: 0.6 }, 3, "97.0%", "from 97.0% to 98.4%"],
  ["7.4", 500, { p: 0.6 }, 3, "98.4%", "from 97.0% to 98.4%"],
  ["7.4", 1200, { p: 0.6 }, 5, "$1.6 × 10¹³", "grows from $\\$1.6 \\times 10^{13}$ to $\\$6.5 \\times 10^{15}$"],
  ["7.4", 1500, { p: 0.6 }, 5, "$6.5 × 10¹⁵", "grows from $\\$1.6 \\times 10^{13}$ to $\\$6.5 \\times 10^{15}$"],
  ["7.4", 100000, { p: 0.6 }, 0, "44,964 tails", "Kelly allows 44,964 tails, 45.0% of them, and the cushion is 32.0 give-or-takes."],
  ["7.4", 100000, { p: 0.6 }, 2, "32.0", "Kelly allows 44,964 tails, 45.0% of them, and the cushion is 32.0 give-or-takes."],
  ["7.4", 100000, { p: 0.6 }, 3, "1 − 5.6 × 10⁻²²³", "Kelly's chance misses 1 by $5.6 \\times 10^{-223}$."],
  ["7.4", 1000, { p: 0.51 }, 2, "−0.8", "With 1,000 tosses left the cushion is −0.8, and Kelly's chance is 21.5%."],
  ["7.4", 1000, { p: 0.51 }, 3, "21.5%", "With 1,000 tosses left the cushion is −0.8, and Kelly's chance is 21.5%."],
  ["7.4", 10000, { p: 0.51 }, 2, "0.6", "With 10,000 it is 0.6, and 74.2%."],
  ["7.4", 10000, { p: 0.51 }, 3, "74.2%", "With 10,000 it is 0.6, and 74.2%."],
  ["7.4", 40000, { p: 0.51 }, 2, "1.8", "where it is 1.8 and then 2.1"],
  ["7.4", 50000, { p: 0.51 }, 2, "2.1", "where it is 1.8 and then 2.1"],
  ["7.4", 100000, { p: 0.51 }, 2, "3.0", "With 100,000 tosses left it is 3.0, and Kelly's chance is 99.9%."],
  ["7.4", 100000, { p: 0.51 }, 3, "99.9%", "With 100,000 tosses left it is 3.0, and Kelly's chance is 99.9%."],
  ["7.4", 1000, { p: 0.6 }, 0, "447 tails", "| 447 tails |"],
  ["7.4", 1000, { p: 0.6 }, 1, "499 tails", "| 499 tails |"],
  ["7.4", 1000, { p: 0.6 }, 2, "3.0", "| 3.0 | grows like $\\sqrt{n}$ |"],
  ["7.4", 1000, { p: 0.6 }, 3, "99.9%", "| 99.9% | goes to 1 |"],
  ["7.4", 1000, { p: 0.6 }, 4, "1 − 8.4 × 10⁻¹¹", "| $1 - 8.4 \\times 10^{-11}$ | goes to 1 |"],
  ["7.4", 1000, { p: 0.6 }, 5, "$2.8 × 10¹¹", "| $\\$2.8 \\times 10^{11}$ | grows without limit"],
  ["7.4", 1000, { p: 0.6 }, 5, "$2.8 × 10¹¹", "That is $\\$2.8 \\times 10^{11}$ with 1,000 tosses"],
  ["7.4", 100, { p: 0.75 }, 2, "2.5", "With 100 tosses left it is already 2.5 give-or-takes, and Kelly's chance is 99.5%."],
  ["7.4", 100, { p: 0.75 }, 3, "99.5%", "With 100 tosses left it is already 2.5 give-or-takes, and Kelly's chance is 99.5%."],
  ["7.5", 100, { p: 0.6 }, 0, "36.6%", "The largest difference is 36.6%, then 18.7%, 8.2% and 3.3%."],
  ["7.5", 1000, { p: 0.6 }, 0, "18.7%", "The largest difference is 36.6%, then 18.7%, 8.2% and 3.3%."],
  ["7.5", 10000, { p: 0.6 }, 0, "8.2%", "The largest difference is 36.6%, then 18.7%, 8.2% and 3.3%."],
  ["7.5", 100000, { p: 0.6 }, 0, "3.3%", "The largest difference is 36.6%, then 18.7%, 8.2% and 3.3%."],
  ["7.5", 100, { p: 0.6 }, 2, "4: 37 to 40 tails", "From the hard start, 4 numbers of tails lie between the two allowances, then 7, 10 and 12."],
  ["7.5", 1000, { p: 0.6 }, 2, "7: 394 to 400 tails", "From the hard start, 4 numbers of tails lie between the two allowances, then 7, 10 and 12."],
  ["7.5", 10000, { p: 0.6 }, 2, "10: 3,991 to 4,000 tails", "From the hard start, 4 numbers of tails lie between the two allowances, then 7, 10 and 12."],
  ["7.5", 100000, { p: 0.6 }, 2, "12: 39,989 to 40,000 tails", "From the hard start, 4 numbers of tails lie between the two allowances, then 7, 10 and 12."],
  ["7.5", 100, { p: 0.6 }, 3, "8.12%", "The likeliest number of tails has a chance of 8.12%, then 2.57%, 0.81% and 0.26%."],
  ["7.5", 1000, { p: 0.6 }, 3, "2.57%", "The likeliest number of tails has a chance of 8.12%, then 2.57%, 0.81% and 0.26%."],
  ["7.5", 10000, { p: 0.6 }, 3, "0.81%", "The likeliest number of tails has a chance of 8.12%, then 2.57%, 0.81% and 0.26%."],
  ["7.5", 100000, { p: 0.6 }, 3, "0.26%", "The likeliest number of tails has a chance of 8.12%, then 2.57%, 0.81% and 0.26%."],
  ["7.5", 100, { p: 0.6 }, 4, "32.49%", "at most 32.49%, then 18.02%, 8.14% and 3.09%"],
  ["7.5", 1000, { p: 0.6 }, 4, "18.02%", "at most 32.49%, then 18.02%, 8.14% and 3.09%"],
  ["7.5", 10000, { p: 0.6 }, 4, "8.14%", "at most 32.49%, then 18.02%, 8.14% and 3.09%"],
  ["7.5", 100000, { p: 0.6 }, 4, "3.09%", "at most 32.49%, then 18.02%, 8.14% and 3.09%"],
  ["7.5", 3, { p: 0.6 }, 0, "64.8%", "The largest difference is 64.8%, then 69.1%, and then 67.4%."],
  ["7.5", 4, { p: 0.6 }, 0, "69.1%", "The largest difference is 64.8%, then 69.1%, and then 67.4%."],
  ["7.5", 5, { p: 0.6 }, 0, "67.4%", "The largest difference is 64.8%, then 69.1%, and then 67.4%."],
  ["7.5", 100, { p: 0.6 }, 1, "$28.44", "It is \\$28.44 with 100 tosses left, $\\$1.4 \\times 10^{-7}$ with 1,000, and $\\$8.7 \\times 10^{-87}$ with 10,000."],
  ["7.5", 1000, { p: 0.6 }, 1, "$1.4 × 10⁻⁷", "It is \\$28.44 with 100 tosses left, $\\$1.4 \\times 10^{-7}$ with 1,000, and $\\$8.7 \\times 10^{-87}$ with 10,000."],
  ["7.5", 10000, { p: 0.6 }, 1, "$8.7 × 10⁻⁸⁷", "It is \\$28.44 with 100 tosses left, $\\$1.4 \\times 10^{-7}$ with 1,000, and $\\$8.7 \\times 10^{-87}$ with 10,000."],
  ["7.5", 1000, { p: 0.51 }, 0, "53.0%", "With 1,000 tosses left the largest difference is 53.0%, and 28 numbers of tails lie between the two allowances."],
  ["7.5", 1000, { p: 0.51 }, 2, "28: 463 to 490 tails", "With 1,000 tosses left the largest difference is 53.0%, and 28 numbers of tails lie between the two allowances."],
  ["7.5", 10000, { p: 0.51 }, 0, "33.3%", "With 10,000 it is 33.3%, with 44 numbers, and with 100,000 it is 17.5%, with 70."],
  ["7.5", 10000, { p: 0.51 }, 2, "44: 4,857 to 4,900 tails", "With 10,000 it is 33.3%, with 44 numbers, and with 100,000 it is 17.5%, with 70."],
  ["7.5", 100000, { p: 0.51 }, 0, "17.5%", "With 10,000 it is 33.3%, with 44 numbers, and with 100,000 it is 17.5%, with 70."],
  ["7.5", 100000, { p: 0.51 }, 2, "70: 48,931 to 49,000 tails", "With 10,000 it is 33.3%, with 44 numbers, and with 100,000 it is 17.5%, with 70."],
  ["7.5", 1000, { p: 0.51 }, 2, "28: 463 to 490 tails", "28 with 1,000 tosses, 44 with 10,000, and 70 with 100,000"],
  ["7.5", 100000, { p: 0.51 }, 0, "17.5%", "it is 53.0% with 1,000 tosses, 33.3% with 10,000, and still 17.5% with 100,000"],
  ["7.5", 100000, { p: 0.6 }, 1, "$2.6 × 10⁻⁸⁷⁴", "| $\\$2.6 \\times 10^{-874}$ | goes to \\$0 |"],
  ["7.5", 100000, { p: 0.6 }, 2, "12: 39,989 to 40,000 tails", "| from Kelly's allowance $+ 1$ up to $nq$ | 12 |"],
  ["7.5", 100000, { p: 0.6 }, 3, "0.26%", "| 0.26% | shrinks like $1/\\sqrt{n}$ |"],
  ["7.5", 100000, { p: 0.6 }, 4, "3.09%", "| 3.09% | goes to 0, like"],
  ["7.5", 100000, { p: 0.6 }, 0, "3.3%", "| 3.3% | goes to 0: Breiman's last theorem |"],
];

// [page, settings, tile, what the tile says as n grows, what the page says]
const LIMITS = [
  ["5.1", { p: 0.6, f: 0.3 }, 4, "grows without limit, by ×1.0110 a toss", "so the mean gap is $1.011^n$"],
  ["5.2", { p: 0.6, a: 0.55 }, 2, "stops at 0.919", "That is enough: the sum stops, at 0.919."],
  ["5.2", { p: 0.6, a: 1 }, 2, "stops at 0.161", "The sum stops at 0.161"],
  ["5.2", { p: 0.6, a: 1 }, 3, "stops at 0.588", "the standard deviation at 0.588"],
  ["5.2", { p: 0.6, a: 1 }, 4, "stops at 1.40", "the mean gap at 1.40"],
  ["5.3", { p: 0.6, f: 0.2 }, 3, "stays 1", "your ratio stays ×1 for any $n$"],
  ["5.4", { p: 0.6, p2: 0.4 }, 0, "closes in on 2, from below", "as close to 2 as you like, and never 2"],
  ["5.5", { p: 0.6 }, 2, "grows without limit, like 0.81√n", "which is $0.81\\sqrt{n}$ on our coin"],
  ["5.6", { p: 0.6, K: 5 }, 0, "closes in on 101, the length of the list", "| typically 21.1 | closes in on 101 |"],
  ["5.6", { p: 0.6, K: 2 }, 0, "closes in on 6, the length of the list", "| closes in on 6 |"],
  ["5.6", { p: 0.6, K: 1 }, 0, "grows without limit: 60% is not on the list", "grows without limit, like $5\\,e^{0.0201 n}$"],
  ["5.6", { p: 0.6, K: 5 }, 2, "goes to 1", "the chance that the list does better goes to 1"],
  ["6.1", { p: 0.6, e: 6 }, 2, "closes in on 55.0%, below the coin's 60%", "which is $0.2231/0.4055 = 55.0\\%$ on our coin"],
  ["6.1", { p: 0.6, e: 6 }, 0, "goes to 1", "| 0.88 at toss 1,000 | goes to 1 |"],
  ["6.1", { p: 0.6, e: 12 }, 4, "the floor is 1,372.25 tosses, and the rest is the overshoot", "The floor is twice as far away, at 1,372.25 tosses"],
  ["6.1", { p: 0.55, e: 12 }, 2, "closes in on 52.5%, below the coin's 55%", "closes in on 52.5% here, which is below the coin's 55%"],
  ["6.2", { f: 0.3, e: 6 }, 0, "closes in on 944.80, the mean length of the race", "the whole race takes 944.80"],
  ["6.2", { f: 0.3, e: 6 }, 0, "closes in on 944.80, the mean length of the race", "closes in on $\\mathbb{E}[T(x)]$, here 944.80"],
  ["6.2", { f: 0.3, e: 6 }, 1, "closes in on 692.03: the way to the goal and past it", "here 692.03"],
  ["6.2", { f: 0.3, e: 6 }, 2, "closes in on 252.76", "here 252.76"],
  ["6.2", { f: 0.3, e: 6 }, 3, "goes to 0", "| 0.76 at toss 500, 0.34 at toss 1,000 | goes to 0 |"],
  ["6.3", { p: 0.6, f: 0.3 }, 0, "closes in on log 2 / μ* = 34.4", "closes in on $\\log 2$, worth 34.4 tosses"],
  ["6.3", { p: 0.6, f: 0.3 }, 1, "grows without limit, by about 57 each time n is ten times as large", "it adds about $\\log 10/(2\\mu^*) = 57$ tosses"],
  ["6.3", { p: 0.6, f: 0.3 }, 2, "grows without limit, by 0.268 with every toss", "At 30% one toss costs $0.005387/0.0201355 = 0.268$ of a toss"],
  ["6.4", { b: 1 }, 2, "closes in on 5.65, the mean number of plays", "5.65 for \\$1,"],
  ["6.4", { b: 2 }, 2, "closes in on 4.67, the mean number of plays", "4.67 for \\$2,"],
  ["6.4", { b: 3 }, 2, "closes in on 4.62, the mean number of plays", "4.62 for \\$3,"],
  ["6.4", { b: 4 }, 2, "closes in on 4.58, the mean number of plays", "4.58 for \\$4,"],
  ["6.4", { b: 5 }, 2, "closes in on 4.33, the mean number of plays", "4.33 for \\$5,"],
  ["6.4", { b: 6 }, 2, "closes in on 4.76, the mean number of plays", "4.76 for \\$6,"],
  ["6.4", { b: 7 }, 2, "closes in on 4.67, the mean number of plays", "4.67 for \\$7,"],
  ["6.4", { b: 8 }, 2, "closes in on 4.74, the mean number of plays", "4.74 for \\$8,"],
  ["6.4", { b: 9 }, 2, "closes in on 4.91, the mean number of plays", "4.91 for \\$9,"],
  ["6.4", { b: 10 }, 2, "closes in on 5.52, the mean number of plays", "5.52 for \\$10,"],
  ["6.4", { b: 11 }, 2, "closes in on 4.67, the mean number of plays", "and 4.67 for \\$11."],
  ["6.4", { b: 5 }, 0, "goes to 1", "| $\\frac49$ after 2 plays, $\\frac{20}{27}$ after 3 | goes to 1 |"],
  ["6.5", { c: 1 }, 0, "settles at 4.12", "where it settles, at 4.12"],
  ["6.5", { c: 1 }, 1, "goes to 0", "| 0.41% | goes to 0 |"],
  ["6.5", { c: 0 }, 0, "settles at 8.71", "Kelly is 8.71 tosses above it, which is where it settles"],
  ["6.5", { c: 5 }, 0, "never settles: on this coin a tail takes back exactly two heads", "It never settles."],
  ["7.1", { p: 0.6, x: 500 }, 0, "goes to $0", "goes to \\$0, and is less than a cent from 17 tosses on"],
  ["7.1", { p: 0.6, x: 500 }, 1, "grows without limit", "| 512 | grows without limit |"],
  ["7.1", { p: 0.6, x: 500 }, 2, "closes in on half of the tosses", "| 4 | closes in on half of the tosses |"],
  ["7.1", { p: 0.6, x: 500 }, 3, "goes to 1, from any money above $0", "So the best chance goes to 1, from any money above \\$0."],
  ["7.2", { p: 0.6, s: 0.45 }, 1, "goes to $0", "goes to \\$0 if $\\tau < \\frac12$"],
  ["7.2", { p: 0.6, s: 0.5 }, 1, "closes in on $500", "to \\$500 if $\\tau = \\frac12$"],
  ["7.2", { p: 0.6, s: 0.55 }, 1, "closes in on $1,000", "and to \\$1,000 if $\\tau > \\frac12$"],
  ["7.2", { p: 0.6, s: 0.45 }, 2, "goes to 1", "and to 1 if $\\tau > q$"],
  ["7.2", { p: 0.6, s: 0.4 }, 2, "closes in on one half", "to $\\frac12$ if $\\tau = q$"],
  ["7.2", { p: 0.6, s: 0.35 }, 2, "goes to 0", "goes to 0 if $\\tau < q$"],
  ["7.3", { p: 0.6, x: 500 }, 1, "goes to $0, like $399 ÷ √n", "goes to \\$0, like $\\$399/\\sqrt{n}$"],
  ["7.3", { p: 0.6, x: 500 }, 3, "grows without limit", "| 100 | grows without limit |"],
  ["7.3", { p: 0.6, x: 500 }, 0, "the same on every coin", "Only the last row depends on the coin"],
  ["7.3", { p: 0.6, x: 500 }, 2, "20% of your money, whatever n is", "Kelly stakes 20% of their money, whatever the deadline"],
  ["7.4", { p: 0.6 }, 0, "closes in on 45.0% of the tosses", "closes in on $\\log 2p/\\log(p/q)$ of the tosses, 45.0%"],
  ["7.4", { p: 0.51 }, 0, "closes in on 49.5% of the tosses", "Now Kelly's allowance closes in on 49.5% of the tosses"],
  ["7.4", { p: 0.75 }, 0, "closes in on 36.9% of the tosses", "0.4055/1.0986 = 36.9\\%$ of the tosses"],
  ["7.4", { p: 0.6 }, 1, "closes in on half of the tosses", "| 499 tails | closes in on half of the tosses |"],
  ["7.4", { p: 0.6 }, 2, "grows like √n", "| 3.0 | grows like $\\sqrt{n}$ |"],
  ["7.4", { p: 0.6 }, 5, "grows without limit", "| $\\$2.8 \\times 10^{11}$ | grows without limit"],
  ["7.5", { p: 0.6 }, 0, "goes to 0", "| 3.3% | goes to 0: Breiman's last theorem |"],
  ["7.5", { p: 0.6 }, 1, "goes to $0", "| $\\$2.6 \\times 10^{-874}$ | goes to \\$0 |"],
  ["7.5", { p: 0.6 }, 2, "grows like log n", "| 12 | grows like $\\log n$ |"],
  ["7.5", { p: 0.6 }, 3, "shrinks like 1 ÷ √n", "| 0.26% | shrinks like $1/\\sqrt{n}$ |"],
  ["7.5", { p: 0.6 }, 4, "goes to 0", "| 3.09% | goes to 0"],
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
holds("6.4: no first bet below $11 can be at the goal after one play", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10].every((b) => SPECS["6.4"].tiles[0].value(1, { b }) === "0"));
holds("6.4: of the whole dollars, $5 has the smallest mean", [1, 2, 3, 4, 6, 7, 8, 9, 10, 11].every((b) => firstBetRace(b).sofar[1000] > firstBetRace(5).sofar[1000] + 0.01));
// Part 7: Kelly's money in the middle game passes the world's GDP between 1,200 and 1,500 tosses,
// and a ticket costs less than a cent from 17 tosses on
holds("7.4: Kelly's middle money is below the world's GDP at 1,200 tosses and above it at 1,500", SPECS["7.4"].tiles[5].log(1200, { p: 0.6 }) < Math.log(WORLD_GDP) && SPECS["7.4"].tiles[5].log(1500, { p: 0.6 }) > Math.log(WORLD_GDP));
holds("7.1: a ticket costs a cent or more at 16 tosses, and less at 17", 1000 / 2 ** 16 >= 0.01 && 1000 / 2 ** 17 < 0.01);
// every page mounts its own lab
for (const [id, slug] of Object.entries(SLUG)) holds(`${slug} mounts nLab("${id}")`, page(slug).includes(`nLab("${id}")`));
// every spec's settings start on the slider
for (const [id, spec] of Object.entries(SPECS)) {
  holds(`${id}: its first n is a slider stop`, niceNs(spec.n.max).includes(spec.n.value));
  for (const s of spec.params) holds(`${id}: ${s.key} starts inside its slider`, s.value >= s.min && s.value <= s.max);
}

console.log(`${passed}/${passed + failed} checks passed`);
process.exit(failed ? 1 : 0);
