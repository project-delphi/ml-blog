// Checks the lab of Part 5 (alignkit.js) against checks/ref/align.json and hand calculations.
//   node series/how-machines-speak/widgets/check_align.mjs
import fs from "node:fs";
import * as G from "./alignkit.js";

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
const same = (A, B) => A.length === B.length && A.every((row, i) => row.length === B[i].length && row.every((v, j) => near(v, B[i][j])));
const ref = JSON.parse(fs.readFileSync(new URL("../checks/ref/align.json", import.meta.url), "utf8"));

// --- by hand -----------------------------------------------------------------------------------
ok(G.expand([2, 3, 1]).join("") === "001112", "durations 2, 3, 1 give six frames: m m a a a s");
ok(G.expand([2, 3, 1]).length === 2 + 3 + 1, "the number of frames is the sum of the durations");
const A = G.alignment([2, 3, 1]);
ok(A.length === 6 && A[0].length === 3 && A.every((r) => r.reduce((s, v) => s + v, 0) === 1), "the alignment matrix is 6 × 3 with one 1 in every row");
ok(G.colSums(A).join() === "2,3,1", "its column sums are the durations");
const H = G.matmul(A, G.E);
ok(H.length === 6 && H[0].length === 2 && same(H, [[0.2, 0.8], [0.2, 0.8], [0.9, 0.5], [0.9, 0.5], [0.9, 0.5], [0.4, 0.1]]), "A times E repeats each sound's row: 6 × 2");
ok(G.expand([2, 5, 1]).length === 8 && G.expand([2, 0, 1]).join("") === "002", "a longer middle sound adds frames; a length of 0 removes the sound");
ok(G.scale([2, 3, 1], 1.5).join() === "3,5,2" && G.scale([2, 3, 1], 0.5).join() === "1,2,1" && G.scale([2, 2, 3, 1], 1.3).join() === "3,3,4,1", "speed: lengths times alpha, halves rounded up");
ok(near(G.frameMs(G.HOPS.toy), 10) && near(6 * G.frameMs(G.HOPS.toy), 60), "toy: 10 ms a frame, six frames are 60 ms");
ok(near(G.frameMs(G.HOPS.lj), 256000 / 22050) && Math.abs(G.frameMs(G.HOPS.lj) - 11.61) < 0.005, "LJ Speech: 11.61 ms a frame");
// one soft row by hand: 0.7 m + 0.3 a = (0.7·0.2 + 0.3·0.9, 0.7·0.8 + 0.3·0.5) = (0.41, 0.71)
const Hs = G.matmul(G.SOFT.clean, G.E);
ok(near(Hs[1][0], 0.41) && near(Hs[1][1], 0.71), "a soft row is a blend: 0.7 m + 0.3 a = (0.41, 0.71)");
for (const [k, S] of Object.entries(G.SOFT)) ok(S.length === 6 && S.every((r) => near(r.reduce((s, v) => s + v, 0), 1)), `${k}: six rows, each sums to 1`);
ok(G.verdict(G.focus(G.SOFT.clean)).ok && G.focus(G.SOFT.clean).join("") === "001112", "clean attention reads m a s in order, with the same focus as durations 2, 3, 1");
const sk = G.verdict(G.focus(G.SOFT.skip));
ok(!sk.ok && sk.skipped.join() === "1" && !sk.back, "the skipping pattern never focuses on a");
const rp = G.verdict(G.focus(G.SOFT.repeat));
ok(!rp.ok && rp.back && rp.said.join("") === "01012", "the repeating pattern goes back: m a m a s");

// --- against Python ----------------------------------------------------------------------------
ok(same(G.E, ref.e) && G.TOKENS.join() === ref.tokens.join(), "the same constructed numbers in both languages");
for (const c of ref.cases) {
  const eff = G.scale(c.d, c.alpha);
  ok(eff.join() === c.eff.join() && G.expand(eff).join() === c.expand.join(), `lengths ${c.d} at speed ${c.alpha}`);
  ok(G.expand(eff).length === c.frames && near(c.frames * G.frameMs(G.HOPS.toy), c.ms.toy) && near(c.frames * G.frameMs(G.HOPS.lj), c.ms.lj), `frames and milliseconds for ${c.d} at ${c.alpha}`);
  ok(same(eff.reduce((s, v) => s + v, 0) ? G.matmul(G.alignment(eff), G.E) : [], c.h), `expanded rows for ${c.d} at ${c.alpha}`);
}
for (const [k, S] of Object.entries(G.SOFT)) {
  const r = ref.soft[k];
  const v = G.verdict(G.focus(S));
  ok(G.colSums(S).every((x, i) => near(x, r.cols[i])) && G.focus(S).join() === r.focus.join() && same(G.matmul(S, G.E), r.h), `${k}: column sums, focus and blended rows`);
  ok(v.ok === r.verdict.ok && v.back === r.verdict.back && v.skipped.join() === r.verdict.skipped.join() && v.said.join() === r.verdict.said.join(), `${k}: the same verdict`);
}

console.log(`${checks - fails} of ${checks} checks passed`);
process.exit(fails ? 1 : 0);
