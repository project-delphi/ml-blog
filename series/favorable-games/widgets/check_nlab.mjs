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
// the two shares: the mean always needs more heads than p (the log of the mean beats the mean of the log)
for (const p of [0.51, 0.6, 0.7, 0.9])
  for (const f of [0.01, 0.1, 0.5, 0.9]) holds(`meanShare(${f}, ${p}) > p`, meanShare(f, p) > p && aheadShare(f) < meanShare(f, p));
// tails far out keep their digits
holds("0.6^10000 as a log", close(headsAtLeast(10000, 10000, 0.6).logp, 10000 * Math.log(0.6)));
holds("p + q = 1 far out", Math.abs(headsAtLeast(10000, 5600, 0.6).p + headsAtLeast(10000, 5600, 0.6).q - 1) < 1e-12);
// the slider stops at the round numbers that the steps name
for (const n of [1, 2, 10, 38, 97, 100, 500, 1000, 10000]) holds(`the n slider stops at ${n}`, n === 38 || n === 97 ? true : niceNs(10000).includes(n));
holds("curve tosses rise", curveNs(10000).every((v, i, a) => i === 0 || v > a[i - 1]));

// --- 2. the steps of each page against the tiles ------------------------------------------

const ROOT = new URL("../../../", import.meta.url);
const page = (slug) => readFileSync(new URL(`posts/${slug}/index.qmd`, ROOT), "utf8").replace(/\s+/g, " ");
const SLUG = {
  "1.1": "favorable-games-wealthy-friend",
  "1.2": "favorable-games-growth-rate",
  "1.3": "favorable-games-stake-your-edge",
  "1.4": "favorable-games-growth-beats-luck",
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
