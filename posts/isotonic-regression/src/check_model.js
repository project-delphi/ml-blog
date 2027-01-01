/* Run with node posts/isotonic-regression/src/check_model.js */
"use strict";

const assert = require("node:assert/strict");
const M = require("../widgets.js");

// An active constraint can have zero multiplier within a plateau.
const tied = [1, 0, 1, 0];
const pooled = M.pavaSorted(tied);
assert.equal(pooled.blocks.length, 1);
assert.deepEqual(M.kktDiagnostics(tied, pooled.z).lambda, [0.5, 0, 0.5]);
assert.deepEqual(M.pavaSorted([0.85, 0.25], [3, 1]).z, [0.7, 0.7]);

// Reference values from index.qmd's centered scipy.optimize.nnls calculation
// on sampleData(20, 0.25, "scurve", 3), including both clamped endpoints.
const noisy = M.sampleData(20, 0.25, "scurve", 3);
const spline = M.fitISpline(noisy.x, noisy.y, 5);
const reference = [-0.01344359705, 0.43197785445, 0.53306973041, 0.67604793441, 0.85548474737];
[-3, -1, 0, 1, 3].forEach((x, i) => assert.ok(Math.abs(spline.eval(x) - reference[i]) < 1e-8));

function check(opts) {
  const res = M.evaluate(opts);
  const { z, blocks } = res.pava;
  assert.equal(z.length, opts.n);
  assert.ok(blocks.length >= 1 && blocks.length <= opts.n);
  assert.ok(res.kkt.maxPrimalViol <= 1e-12);
  assert.ok(res.kkt.minLambda >= -1e-10);
  assert.ok(res.kkt.maxSlack <= 1e-10);
  assert.ok(Math.abs(res.kkt.totalResidual) <= 1e-10);
  assert.ok(Object.values(res.metrics).every(Number.isFinite));
  res.x.forEach((x, i) => {
    assert.ok(res.y[i] >= 0 && res.y[i] <= 1);
    assert.equal(res.stepFn(x), z[i]);
    assert.equal(res.linFn(x), z[i]);
  });
  for (const fn of [res.stepFn, res.linFn]) {
    assert.equal(fn(M.VIEW_MIN), z[0]);
    assert.equal(fn(M.VIEW_MAX), z.at(-1));
  }
  for (const fn of [res.stepFn, res.linFn, res.platt.eval, res.ispline.eval]) {
    let prev = -Infinity;
    for (let i = 0; i <= 100; i++) {
      const x = M.VIEW_MIN + (M.VIEW_MAX - M.VIEW_MIN) * (i / 100);
      const value = fn(x);
      assert.ok(Number.isFinite(value) && value >= prev - 1e-12);
      prev = value;
    }
  }
  return res.metrics;
}

let count = 0;
for (const shape of ["skew", "step", "scurve"]) {
  for (let n = 20; n <= 160; n += 10) {
    for (let noise = 2; noise <= 25; noise++) {
      for (let seed = 1; seed <= 10; seed++) {
        const opts = { n, sigma: noise / 100, shape, seed };
        try {
          const metrics = check(opts);
          if (n === 60 && noise === 10 && (seed === 3 || seed === 7)) {
            console.log(shape, seed, metrics);
          }
          count++;
        } catch (error) {
          console.error("Failed at", opts);
          throw error;
        }
      }
    }
  }
}
console.log("Passed KKT, lookup and monotonicity checks for all", count, "settings.");
