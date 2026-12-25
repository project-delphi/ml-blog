// Checks the lab of Part 7 (codekit.js) against checks/ref/code.json and hand calculations.
//   node series/how-machines-speak/widgets/check_code.mjs
import fs from "node:fs";
import * as C from "./codekit.js";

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
const ref = JSON.parse(fs.readFileSync(new URL("../checks/ref/code.json", import.meta.url), "utf8"));

// --- by hand -----------------------------------------------------------------------------------
const r = C.rvq([0.4, 0.7]);
ok(r.codes.join() === "3,2", "the point (0.4, 0.7) gets codes 3 and 2");
ok(near(r.steps[0].residual[0], -0.2) && near(r.steps[0].residual[1], 0.3), "what the first codebook leaves over: (−0.2, 0.3)");
ok(near(r.recon[0], 0.45) && near(r.recon[1], 0.65), "rebuilt point: (0.6, 0.4) + (−0.15, 0.25) = (0.45, 0.65)");
ok(Math.abs(r.steps[0].error - 0.3606) < 5e-5 && Math.abs(r.error - 0.0707) < 5e-5, "error 0.36 with one codebook, 0.07 with two");
ok(C.rvq([0.4, 0.7], 1).codes.length === 1 && near(C.rvq([0.4, 0.7], 1).error, r.steps[0].error), "one codebook is the first step of two");
ok(C.bitrate(12.5, 16, 2048) === 2200, "12.5 × 16 × 11 = 2,200 bits a second");
ok(C.bitrate(75, 8, 1024) === 6000, "75 × 8 × 10 = 6,000 bits a second");
ok(C.bitsPerCode(4) === 2 && C.bitrate(100, 2, 4) === 400, "two codebooks of four entries: 4 bits a frame");
ok(C.PCM_RATE === 384000 && Math.abs(C.PCM_RATE / 2200 - 174.5) < 0.05, "16-bit samples at 24,000 a second: 384,000 bits, 175 times more");
const p = C.softmax([2, 1, 0.1]);
ok(Math.abs(p[0] - 0.659) < 5e-4 && Math.abs(p[1] - 0.2424) < 5e-4 && Math.abs(p[2] - 0.0986) < 5e-4 && near(p[0] + p[1] + p[2], 1), "softmax of 2, 1, 0.1: 0.659, 0.242, 0.099");
ok(Math.abs(C.crossEntropy(p, 0) - 0.417) < 5e-4 && Math.abs(C.crossEntropy(p, 1) - 1.417) < 5e-4 && Math.abs(C.crossEntropy(p, 2) - 2.317) < 5e-4, "losses 0.417, 1.417 and 2.317");
const cold = C.softmax([2, 1, 0.1], 0.5);
const hot = C.softmax([2, 1, 0.1], 2);
ok(Math.abs(cold[0] - 0.864) < 5e-4 && Math.abs(hot[0] - 0.502) < 5e-4, "temperature 0.5 sharpens to 0.864; temperature 2 flattens to 0.502");
ok(C.softmax([0, 0, 0]).every((v) => near(v, 1 / 3)) && near(C.crossEntropy(C.softmax([0, 0, 0]), 1), Math.log(3)), "equal scores: a third each, loss ln 3");
ok(C.softmax([1000, 0, -1000]).every(Number.isFinite), "large scores do not overflow");
const counts = C.sampleCounts(p, 100, 7);
ok(counts.reduce((s, v) => s + v, 0) === 100 && C.sampleCounts(p, 100, 7).join() === counts.join() && C.sampleCounts(p, 100, 8).join() !== counts.join(), "100 seeded draws add up, repeat, and change with the seed");
const many = C.sampleCounts(p, 30000, 3).map((v) => v / 30000);
ok(many.every((v, i) => Math.abs(v - p[i]) < 0.012), "30,000 draws follow the probabilities");

// --- against Python ----------------------------------------------------------------------------
ok(JSON.stringify(C.BOOKS) === JSON.stringify(ref.books), "the same codebooks");
for (const pt of ref.points) {
  const one = C.rvq(pt.z, 1);
  const two = C.rvq(pt.z, 2);
  ok(one.codes.join() === pt.one.codes.join() && two.codes.join() === pt.two.codes.join() && near(two.error, pt.two.errors[1], 1e-9) && near(one.error, pt.one.errors[0], 1e-9) && near(two.recon[0], pt.two.recon[0]) && near(two.recon[1], pt.two.recon[1]), `codes and error at (${pt.z})`);
}
// over the whole square the second codebook helps on average, though not at every point
{
  const g = C.gridErrors();
  ok(g.points === 1681 && g.worse === 116 && Math.abs(g.one - 0.4004) < 5e-5 && Math.abs(g.two - 0.2202) < 5e-5, "mean error over the square, and the points where a second code hurts");
  ok(g.two < g.one && g.worse > 0, "the second codebook helps on average and hurts somewhere");
}
ok(near(C.bitrate(C.PRESETS.qwen.fps, C.PRESETS.qwen.books, C.PRESETS.qwen.entries), ref.rates.qwen) && near(C.bitrate(C.PRESETS.encodec.fps, C.PRESETS.encodec.books, C.PRESETS.encodec.entries), ref.rates.encodec) && C.PCM_RATE === ref.rates.pcm, "the same bit rates");
for (const s of ref.softmax) {
  const q = C.softmax(s.logits, s.tau);
  ok(q.every((v, i) => near(v, s.p[i], 1e-9)) && s.loss.every((l, k) => near(C.crossEntropy(q, k), l, 1e-9)), `softmax and losses for ${s.logits} at temperature ${s.tau}`);
}

console.log(`${checks - fails} of ${checks} checks passed`);
process.exit(fails ? 1 : 0);
