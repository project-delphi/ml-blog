// Checks the lab of Part 9 (listenkit.js) against checks/ref/listen.json and hand calculations.
//   node series/how-machines-speak/widgets/check_listen.mjs
import fs from "node:fs";
import * as L from "./listenkit.js";
import { LISTEN } from "./listendata.js";

let fails = 0;
let checks = 0;
function ok(cond, what) {
  checks++;
  if (!cond) {
    fails++;
    console.log(`FAIL ${what}`);
  }
}
const near = (a, b, tol = 1e-9) => Math.abs(a - b) <= tol * Math.max(1, Math.abs(b));
const ref = JSON.parse(fs.readFileSync(new URL("../checks/ref/listen.json", import.meta.url), "utf8"));

// --- by hand -----------------------------------------------------------------------------------
// shares: 62 wins, 38 losses, 20 ties
const sh = L.shares(62, 38, 20);
ok(near(sh.decided, 0.62) && near(sh.all, 62 / 120) && near(sh.half, 72 / 120), "62–38–20: 62% of the decided votes, 51.7% of all the votes, 60% with ties halved");
// the sign test on four votes: 4–0 has two-sided chance 2/16, 3–1 has (1 + 4) × 2 / 16
ok(near(L.signTest(4, 0), 0.125) && near(L.signTest(3, 1), 0.625) && L.signTest(2, 2) === 1 && L.signTest(0, 0) === 1, "sign test by hand on four votes: 0.125, 0.625, 1");
ok(near(L.signTest(0, 4), L.signTest(4, 0)) && near(L.signTest(38, 62), L.signTest(62, 38)), "the sign test does not care which side is called A");
ok(near(L.fairChance(4, 2), 6 / 16) && near(L.fairChance(10, 0), 1 / 1024), "the chance of k heads in n fair tosses");
// ties never enter the sign test: it sees only a and b
ok(L.analyse({ a: 62, b: 38, ties: 0, listeners: 20, rho: 0.3 }).p === L.analyse({ a: 62, b: 38, ties: 150, listeners: 20, rho: 0.3 }).p, "ties do not change the sign test");
// Wilson by hand for 62 of 100: (0.62 + 0.0192 ± 1.96 × sqrt(0.2356/100 + 3.8416/40000)) / 1.0384
const w = L.wilson(0.62, 100);
ok(Math.abs(w[0] - 0.5221) < 5e-4 && Math.abs(w[1] - 0.709) < 5e-4, `Wilson interval for 62 of 100 is 52.2% to 70.9% (${w.map((v) => v.toFixed(4))})`);
ok(L.wilson(0.5, 1e9)[0] > 0.4999 && L.wilson(0.5, 1e9)[1] < 0.5001, "with very many votes the interval closes on the share");
ok(L.wilson(0.62, 45)[0] < w[0] && L.wilson(0.62, 45)[1] > w[1], "fewer votes, wider interval");
// votes in groups: 100 votes from 20 listeners, likeness 0.3 -> 5 each, 1 + 4 × 0.3 = 2.2, 45.45 effective
const g = L.grouped(100, 20, 0.3);
ok(g.perListener === 5 && near(g.inflate, 2.2) && near(g.effective, 100 / 2.2), "100 votes from 20 listeners at likeness 0.3 are worth 45.5");
ok(L.grouped(100, 20, 0).effective === 100 && near(L.grouped(100, 20, 1).effective, 20) && L.grouped(100, 100, 0.9).effective === 100, "likeness 0: all 100 count; likeness 1: one vote per listener; one vote each: nothing to correct");
ok(L.grouped(4, 100, 0.5).effective === 4, "more listeners than votes is one vote each");
// the page's default: clear when independent, not clear when grouped
const d = L.analyse({ a: 62, b: 38, ties: 20, listeners: 20, rho: 0.3 });
ok(d.n === 100 && d.all === 120 && d.p < 0.05 && d.plainClear && !d.wideClear && d.wide[0] < 0.5, `62–38 from 20 listeners: p = ${d.p.toFixed(3)}, clear as independent votes, not clear grouped`);
// four votes from one reader prove nothing, whichever way they fall
ok(L.analyse({ a: 4, b: 0, ties: 0, listeners: 1, rho: 0.3 }).p > 0.05 && !L.analyse({ a: 4, b: 0, ties: 0, listeners: 1, rho: 0.3 }).wideClear, "four votes of four from one listener: p = 0.125 and a grouped interval that holds 50%");
ok(Number.isNaN(L.analyse({ a: 0, b: 0, ties: 3, listeners: 1, rho: 0 }).shares.decided) && L.analyse({ a: 0, b: 0, ties: 3, listeners: 1, rho: 0 }).p === 1, "no decided votes: no share, and nothing to test");
// Elo: a 100-point lead expects 64% of the points; equal ratings expect half
ok(Math.abs(L.eloExpected(1600, 1500) - 0.64) < 5e-4 && L.eloExpected(1500, 1500) === 0.5 && near(L.eloExpected(1600, 1500) + L.eloExpected(1500, 1600), 1), "Elo expected score: 0.64 for a 100-point lead, 0.5 for none, and the two sides sum to 1");
ok(Math.abs(L.eloUpdate(1500, 1600, 1) - 1520.48) < 0.01, "an upset win moves the lower player from 1500 to 1520.5 with K = 32");

// --- the order and the letters -----------------------------------------------------------------
const o7 = L.order(5, 7);
ok(o7.length === 5 && [...o7.map((x) => x.pair)].sort().join() === "0,1,2,3,4", "an order uses every pair once");
ok(JSON.stringify(L.order(5, 7)) === JSON.stringify(o7) && JSON.stringify(L.order(5, 8)) !== JSON.stringify(o7), "the same seed gives the same order, another seed another");
let flips = 0;
const firsts = new Set();
for (let s = 1; s <= 400; s++) {
  const o = L.order(5, s);
  flips += o.filter((x) => x.flipped).length;
  firsts.add(o[0].pair);
}
ok(flips > 850 && flips < 1150 && firsts.size === 5, `over 400 seeds the coin is fair (${flips} of 2,000 flipped) and every pair comes first sometimes`);
// the winner is the clip behind the chosen letter
const v = (flipped, choice) => ({ kind: "systems", first: "piper", second: "kokoro", flipped, choice });
ok(L.winner(v(false, "A")) === "piper" && L.winner(v(true, "A")) === "kokoro" && L.winner(v(false, "B")) === "kokoro" && L.winner(v(true, "B")) === "piper" && L.winner(v(true, "none")) === null && L.winner(v(false, "skip")) === null, "A and B map back to the systems, whichever was played first");

// --- against Python ----------------------------------------------------------------------------
ok(L.TARGET_RMS === ref.target && L.CEILING === ref.ceiling, "the same target level and ceiling");
for (const k of ["systems", "control"]) {
  const t = L.tally(ref.votes, k);
  ok(JSON.stringify(t.wins) === JSON.stringify(ref.tally[k].wins) && t.ties === ref.tally[k].ties && t.skips === ref.tally[k].skips && t.decided === ref.tally[k].decided && t.judged === ref.tally[k].judged, `the ${k} tally: wins, ties and skips kept apart`);
}
const ts = L.tally(ref.votes, "systems");
ok(ts.wins.kokoro === 3 && ts.wins.piper === 2 && ts.ties === 1 && ts.skips === 1 && ts.decided + ts.ties + ts.skips === 7, "seven system votes: 3 and 2 wins, 1 tie, 1 skip, and the control votes are not among them");
ref.gains.forEach((r, i) => {
  const p = LISTEN.pairs[i];
  const m = L.matchGains([p.first, p.second]);
  ok(p.id === r.id && m.gains.every((x, k) => near(x, r.gains[k], 1e-9)) && m.limited === r.limited, `pair ${r.id}: the same gains`);
  ok(near(m.gains[0] * p.first.rms, m.gains[1] * p.second.rms, 1e-9) && m.gains[0] * p.first.peak <= L.CEILING && m.gains[1] * p.second.peak <= L.CEILING, `pair ${r.id}: equal level after the gains, and no sample past the ceiling`);
});
const hot = L.matchGains(ref.hot.clips);
ok(hot.limited && hot.gains.every((x, k) => near(x, ref.hot.gains[k])) && near(hot.gains[0] * 0.9, L.CEILING) && near(hot.gains[0] * 0.01, hot.gains[1] * 0.02), "a quiet clip with a tall peak: both gains come down together, the peak stops at the ceiling and the levels still match");
const lv = L.level(Float32Array.from([0.5, -0.5, 0.5, -1]));
ok(near(lv.peak, 1) && near(lv.rms, Math.sqrt((0.25 * 3 + 1) / 4)), "level of four samples by hand");
for (const s of ref.stats) {
  const a = L.analyse(s);
  const name = `${s.a}–${s.b}–${s.ties}, ${s.listeners} listeners, likeness ${s.rho}`;
  ok(near(a.shares.decided, s.shares.decided) && near(a.shares.all, s.shares.all) && near(a.shares.half, s.shares.half), `${name}: shares`);
  ok(near(a.p, s.p, 1e-9) && near(a.p, s.p_scipy, 1e-9), `${name}: sign test, against Python and against SciPy`);
  ok(a.plain.every((x, k) => near(x, s.wilson[k], 1e-9) && near(x, s.wilson_scipy[k], 1e-9)), `${name}: Wilson interval, against Python and against SciPy`);
  ok(near(a.group.effective, s.grouped.effective) && a.wide.every((x, k) => near(x, s.wide[k], 1e-9)), `${name}: effective votes and the grouped interval`);
}
for (const r of ref.wer) {
  const c = L.editCounts(L.words(r.text), L.words(r.heard));
  ok(c.s === r.errors.s && c.d === r.errors.d && c.i === r.errors.i && c.n === r.words && near(L.wer(r.text, r.heard), r.wer), `${r.system} on “${r.id}”: word error rate ${r.wer}`);
}
const price = Object.fromEntries(ref.wer.filter((r) => r.id === "price").map((r) => [r.system, r]));
ok(price.piper.wer === 0.4 && price.kokoro.wer === 0.1 && price.piper.words === 10, "the price sentence: 4 of 10 words wrong for one system, 1 of 10 for the other");
ok(near(L.eloExpected(1600, 1500), ref.elo.expected_100) && near(L.eloExpected(1900, 1500), ref.elo.expected_400) && near(L.eloUpdate(1500, 1600, 1), ref.elo.upset) && near(L.eloUpdate(1600, 1500, 0.5), ref.elo.draw), "Elo expected scores and updates");
// the simulation in Python: grouped votes break the plain interval and the correction mends it
const cov = (rho) => ref.coverage.filter((c) => c.rho === rho);
ok(cov(0.3).length === 5 && cov(0.3).every((c) => c.plain > 0.77 && c.plain < 0.82 && c.grouped > 0.93 && c.grouped < 0.965), "likeness 0.3: the plain 95% interval holds the truth about 80% of the time, the grouped one about 95%, on five seeds");
ok(cov(0).every((c) => c.plain > 0.93 && c.plain < 0.96 && c.plain === c.grouped), "likeness 0: the two intervals are the same and hold about 95%");

// --- the lab's material ------------------------------------------------------------------------
ok(LISTEN.pairs.length === 5 && LISTEN.pairs.filter((p) => p.kind === "systems").length === 4 && LISTEN.pairs[4].kind === "control", "four pairs of systems and one control pair");
ok(LISTEN.pairs.filter((p) => p.kind === "systems").every((p) => p.first.system === "piper" && p.second.system === "kokoro" && p.first.fs === 22050 && p.second.fs === 24000), "every system pair is the same text from Piper at 22,050 Hz and Kokoro at 24,000 Hz");
ok(LISTEN.pairs[4].first.file === LISTEN.pairs[4].second.file && LISTEN.pairs[4].second.bits === ref.bits && LISTEN.pairs[4].second.snrDb > 15 && LISTEN.pairs[4].second.snrDb < 22, "the control pair is one recording, and its coarse copy is about 18 dB above its own error");
ok(LISTEN.pairs.every((p) => [p.first.system, p.second.system].every((s) => LISTEN.systems[s])), "every clip's system has a name");

console.log(`${checks - fails} of ${checks} checks passed`);
process.exit(fails ? 1 : 0);
