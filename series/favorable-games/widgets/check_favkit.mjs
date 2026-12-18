// Checks favkit.js against reference values from the tested Python package.
//   node check_favkit.mjs reference.json      (tests/test_favkit_parity.py writes the file)
// Exact quantities must match to 1e-12; the random ones are checked for their laws.
import { readFileSync } from "node:fs";
import * as K from "./favkit.js";

const ref = JSON.parse(readFileSync(process.argv[2], "utf8"));
let fails = 0;
let checks = 0;
function close(a, b, tol, what) {
  checks++;
  if (!(Math.abs(a - b) <= tol)) {
    fails++;
    if (fails <= 20) console.log(`FAIL ${what}: js ${a} vs python ${b}`);
  }
}

for (const c of ref.coin) {
  close(K.growthStar(c.p), c.growth_star, 1e-12, `growthStar(${c.p})`);
  close(K.criticalFraction(c.p), c.critical, 1e-10, `criticalFraction(${c.p})`);
  c.lams.forEach((lam, i) => close(K.coinGrowth(lam, c.p), c.growth[i], 1e-12, `coinGrowth(${lam}, ${c.p})`));
}
for (const g of ref.odds) {
  const at = `(${g.p}, ${g.o})`;
  close(K.kellyAtOdds(g.p, g.o), g.kelly, 1e-12, `kellyAtOdds${at}`);
  close(K.growthAtOdds(g.p, g.o), g.growth_star, 1e-12, `growthAtOdds${at}`);
  // f_c is a root, so compare it as one: 1e-9 of the distance to 1 is far finer than any tile
  close(K.criticalAtOdds(g.p, g.o), g.critical, 1e-9 * Math.max(1e-6, 1 - g.critical), `criticalAtOdds${at}`);
  g.fs.forEach((f, i) => close(K.growthAt(f, g.p, g.o), g.growth[i], 1e-12, `growthAt(${f})${at}`));
}
for (const s of ref.staircase) {
  const st = K.staircase(s.p, s.n);
  close(st.length, s.values.length, 0, `staircase length n=${s.n}`);
  s.values.forEach((v, k) => close(st[k], v, 1e-12, `staircase(${s.p}, ${s.n})[${k}]`));
}
for (const t of ref.tents) {
  t.xs.forEach((x, i) => close(K.tent(t.n, x), t.values[i], 1e-12, `tent(${t.n}, ${x})`));
}
for (const s of ref.phi_star) {
  s.xs.forEach((x, i) => close(K.phiStar(s.p, s.n, x), s.values[i], 1e-12, `phiStar(${s.p}, ${s.n}, ${x})`));
}
for (const g of ref.sup_gap) close(K.supGap(g.p, g.n), g.value, 1e-12, `supGap(${g.p}, ${g.n})`);

// Part 6's race: the exact sums in both languages.
for (const c of ref.race ?? []) {
  const r = K.kellyRace(c.p, c.y);
  const at = `(${c.p}, ${c.y})`;
  close(r.plays, c.plays, 1e-9 * c.plays, `kellyRace plays${at}`);
  close(r.overshoot, c.overshoot, 1e-10, `kellyRace overshoot${at}`);
  if (c.limit !== null) close(K.overshootLimit(c.p).mean, c.limit, 1e-10, `overshootLimit(${c.p})`);
}

// Part 5's learners. favkit sums over the mean +- 12 standard deviations of the head count
// once n > 400, and squares the two-coin learner's gap below 1e-6 (relative error < 1e-5).
for (const c of ref.learners ?? []) {
  const at = `(p=${c.p}, n=${c.n})`;
  c.hs.forEach((h, i) => {
    close(K.plugInLogLead(c.n, h, c.p), c.plugin[i], 1e-9, `plugInLogLead${at} h=${h}`);
    close(K.twoCoinLogLead(c.n, h, c.p), c.twocoin[i], 1e-12, `twoCoinLogLead${at} h=${h}`);
  });
  ["plugin", "twocoin"].forEach((lr, i) => {
    close(K.averageLogLead(lr, c.n, c.p), c.average[i], 1e-9, `averageLogLead ${lr}${at}`);
    const k = Math.min(c.n, 4000);
    close(K.averageShortfall(lr, k, c.p), c.shortfall[i], 1e-14 + 1e-4 * c.shortfall[i], `averageShortfall ${lr}(p=${c.p}, k=${k})`);
    close(K.medianLead(lr, c.n, c.p), c.median[i], 1e-9 * c.median[i], `medianLead ${lr}${at}`);
  });
  close(K.maxPlugInLead(c.n, c.p), c.max_plugin, 1e-9 * c.max_plugin, `maxPlugInLead${at}`);
}

// The random paths: the average log-growth per play sits within 5 standard errors of mu(lam), the growth rate.
for (const [p, lam] of [[0.6, 0.2], [0.55, 0.3], [0.7, 0.9]]) {
  const nSteps = 400;
  const paths = K.logWealthPaths(p, lam, nSteps, 200, 1961);
  const finals = paths.map((path) => path[nSteps] / nSteps);
  const mean = finals.reduce((a, b) => a + b, 0) / finals.length;
  const sd = (Math.log1p(lam) - Math.log1p(-lam)) * Math.sqrt(p * (1 - p) / (nSteps * finals.length));
  close(mean, K.coinGrowth(lam, p), 5 * sd, `mean growth of logWealthPaths(${p}, ${lam})`);
}

// First passage: on the golden lattice the overshoot is fixed by y; off it, it varies.
{
  const p = (1 + Math.sqrt(5)) / 4;
  const h = Math.log(2 * p);
  for (const y of [1.0, 1.3, 2.0]) {
    const { over } = K.firstPassage(p, y, 300, 7);
    const want = Math.ceil(y / h) * h - y;
    over.forEach((o, i) => close(o, want, 1e-9, `lattice overshoot y=${y} path ${i}`));
  }
  const { over } = K.firstPassage(0.6, 5.0, 500, 7);
  const distinct = new Set(Array.from(over, (o) => o.toFixed(9))).size;
  close(distinct > 50 ? 1 : 0, 1, 0, "nonlattice overshoot takes many values");
  over.forEach((o, i) => close(o >= 0 && o < Math.log(1.2) ? 1 : 0, 1, 0, `overshoot in [0, log 2p) path ${i}`));
}

console.log(`${checks - fails}/${checks} checks passed`);
process.exit(fails ? 1 : 0);
