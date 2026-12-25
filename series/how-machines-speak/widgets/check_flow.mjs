// Checks the lab of Part 8 (flowkit.js) against checks/ref/flow.json and hand calculations.
//   node series/how-machines-speak/widgets/check_flow.mjs
import fs from "node:fs";
import * as F from "./flowkit.js";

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
const ref = JSON.parse(fs.readFileSync(new URL("../checks/ref/flow.json", import.meta.url), "utf8"));

// --- by hand -----------------------------------------------------------------------------------
// one training pair: z = (-0.5, 0.3), a = (1.5, 1.0), t = 0.25
const m = F.onPath([-0.5, 0.3], [1.5, 1.0], 0.25);
ok(near(m[0], 0) && near(m[1], 0.475), "a point on the path: 0.75 × (−0.5, 0.3) + 0.25 × (1.5, 1.0) = (0, 0.475)");
ok(F.pairVelocity([-0.5, 0.3], [1.5, 1.0]).join() === "2,0.7", "the pair's velocity: a − z = (2, 0.7)");
// at t = 0 the point is pure noise and says nothing about the answer: velocity = mean answer − z
for (const cond of ["A", "B"]) {
  const mean = F.targetStats(cond).mean;
  const v = F.velocity([0.3, -0.7], 0, cond);
  ok(near(v[0], mean[0] - 0.3) && near(v[1], mean[1] + 0.7), `text ${cond}: at t = 0 the velocity is (mean answer) − z`);
  const end = F.euler([0.3, -0.7], 1, cond)[1];
  ok(near(end[0], mean[0]) && near(end[1], mean[1]), `text ${cond}: one Euler step lands on the mean answer`);
}
ok(F.targetStats("A").mean.join() === "1.5,0" && near(F.targetStats("A").cov[2], 1 + 0.15 ** 2) && near(F.targetStats("A").cov[0], 0.15 ** 2), "text A: mean (1.5, 0); spread 0.0225 across, 1.0225 up");
// at t = 1 the point is the answer and the noise is unknown: velocity = m
ok(F.velocity([1.4, 0.9], 1, "A").every((v, i) => near(v, [1.4, 0.9][i])), "at t = 1 the velocity is the point itself");
ok(F.along([[0, 0], [2, 0], [2, 2]], 0.25).join() === "1,0" && F.along([[0, 0], [2, 0], [2, 2]], 1).join() === "2,2", "positions between steps are on straight lines");

// --- against Python ----------------------------------------------------------------------------
ok(F.SPREAD === ref.spread && ["A", "B"].every((k) => JSON.stringify(F.TARGETS[k].modes) === JSON.stringify(ref.targets[k].modes)), "the same targets");
for (const k of ["A", "B"]) {
  const s = F.targetStats(k);
  ok(s.mean.every((v, i) => near(v, ref.targets[k].mean[i])) && s.cov.every((v, i) => near(v, ref.targets[k].cov[i])), `text ${k}: the same target mean and covariance`);
}
for (const g of ref.grid) ok(F.velocity(g.m, g.t, g.cond).every((v, i) => near(v, g.v[i], 1e-9)), `velocity at (${g.m}), t = ${g.t}, text ${g.cond}`);
for (const p of ref.paths) {
  const path = F.euler(p.z, p.steps, p.cond);
  ok(path.length === p.steps + 1 && path[p.steps].every((v, i) => near(v, p.end[i], 1e-9)), `Euler endpoint from (${p.z}) in ${p.steps} steps, text ${p.cond}`);
}
// the closed form agrees with a simulation of 400,000 pairs made in Python
ok(ref.simulation.pairs > 1000 && ref.simulation.mean.every((v, i) => Math.abs(v - ref.simulation.formula[i]) < 0.05) && F.velocity(ref.simulation.m, ref.simulation.t, "A").every((v, i) => near(v, ref.simulation.formula[i])), "the formula for the velocity matches an average over simulated pairs");

// --- what the lab claims about the steps --------------------------------------------------------
const z = F.noise(300, 7);
ok(z.length === 300 && F.noise(300, 7)[5][0] === z[5][0] && F.noise(300, 8)[5][0] !== z[5][0], "seeded noise repeats");
const zs = F.stats(z);
ok(Math.abs(zs.mean[0]) < 0.2 && Math.abs(zs.mean[1]) < 0.2 && Math.abs(zs.cov[0] - 1) < 0.25 && Math.abs(zs.cov[2] - 1) < 0.25, "300 noise points look standard normal");
for (const cond of ["A", "B"]) {
  const ends = (n) => z.map((p) => F.euler(p, n, cond)[n]);
  const t = F.targetStats(cond);
  const one = F.stats(ends(1));
  ok(F.nearAnswer(ends(1), cond) === 0 && one.cov[0] < 1e-12 && one.cov[2] < 1e-12, `text ${cond}: after one step no point is near a right answer, and all are in one place`);
  const counts = F.STEPS.map((n) => F.nearAnswer(ends(n), cond));
  ok(counts[1] > 120 && counts[1] < 200 && counts[2] > 260 && counts[5] > 288, `text ${cond}: near a right answer after 2, 4 and 32 steps (${counts.join(", ")})`);
  const many = F.stats(ends(32));
  ok(Math.hypot(many.mean[0] - t.mean[0], many.mean[1] - t.mean[1]) < 0.15 && Math.abs(many.cov[2] - t.cov[2]) < 0.12 && Math.abs(many.cov[1] - t.cov[1]) < 0.12 && Math.abs(many.cov[0] - t.cov[0]) < 0.08, `text ${cond}: after 32 steps the mean and covariance are close to the target's`);
}
const pr = F.pair(7, "A");
ok(F.TARGETS.A.modes.some((mu) => Math.hypot(pr.a[0] - mu[0], pr.a[1] - mu[1]) < 0.75), "a training pair's answer is near a right answer");

console.log(`${checks - fails} of ${checks} checks passed`);
process.exit(fails ? 1 : 0);
