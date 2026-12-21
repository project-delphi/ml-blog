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
} from "./nkit.js";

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
];

const texts = {};
for (const [id, n, P, k, want, says] of STEPS) {
  const spec = SPECS[id];
  const got = spec.tiles[k].value(n, P).replace(/[\u00a0\u202f]/g, " ");
  holds(`${id} at n = ${n}, ${JSON.stringify(P)}: "${spec.tiles[k].label}" reads ${got}, the step says ${want}`, got === want);
  texts[id] ??= page(SLUG[id]);
  holds(`${id}: the page says "${says}"`, texts[id].includes(says));
}
// every page mounts its own lab
for (const [id, slug] of Object.entries(SLUG)) holds(`${slug} mounts nLab("${id}")`, page(slug).includes(`nLab("${id}")`));
// every spec's settings start on the slider
for (const [id, spec] of Object.entries(SPECS)) {
  holds(`${id}: its first n is a slider stop`, niceNs(spec.n.max).includes(spec.n.value));
  for (const s of spec.params) holds(`${id}: ${s.key} starts inside its slider`, s.value >= s.min && s.value <= s.max);
}

console.log(`${passed}/${passed + failed} checks passed`);
process.exit(failed ? 1 : 0);
