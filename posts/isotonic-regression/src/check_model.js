/* Verify the interactive widget model ISOWIDGET across the full control grid.
 * Run with: node posts/isotonic-regression/src/check_model.js
 */
"use strict";

const assert = require("assert");
const M = require("../widgets.js");

const shapes = ["skew", "step", "scurve"];
const ns = [20, 60, 160];
const sigmas = [0.02, 0.10, 0.25];
const seeds = [1, 3, 10];

for (const shape of shapes) {
  for (const n of ns) {
    for (const sigma of sigmas) {
      for (const seed of seeds) {
        const res = M.evaluate({ n, sigma, shape, seed });
        const { z, blocks } = res.pava;
        assert.strictEqual(z.length, n);
        assert.ok(blocks.length >= 1 && blocks.length <= n);
        assert.ok(res.kkt.maxPrimalViol <= 1e-12, `primal violation ${res.kkt.maxPrimalViol}`);
        assert.ok(res.kkt.minLambda >= -1e-10, `negative dual ${res.kkt.minLambda}`);
        assert.ok(res.kkt.maxSlack <= 1e-10, `complementary slackness ${res.kkt.maxSlack}`);
        assert.ok(Math.abs(res.kkt.totalResidual) <= 1e-10, `residual sum ${res.kkt.totalResidual}`);

        // Check monotonicity of every fitted curve over the full display domain.
        let prevStep = -Infinity, prevLin = -Infinity, prevSpl = -Infinity;
        for (let i = 0; i <= 100; i++) {
          const x = M.VIEW_MIN + (M.VIEW_MAX - M.VIEW_MIN) * (i / 100);
          const vs = res.stepFn(x);
          const vl = res.linFn(x);
          const vp = res.platt.eval(x);
          const vi = res.ispline.eval(x);
          for (const v of [vs, vl, vp, vi]) assert.ok(Number.isFinite(v), "non-finite value");
          assert.ok(vs >= prevStep - 1e-12, `step not monotone at x=${x}`);
          assert.ok(vl >= prevLin - 1e-12, `linear not monotone at x=${x}`);
          assert.ok(vi >= prevSpl - 1e-12, `ispline not monotone at x=${x}`);
          prevStep = vs;
          prevLin = vl;
          prevSpl = vi;
        }
      }
    }
  }
}

// Print default state readings for cross-checking against prose.
const def = M.evaluate({ n: 60, sigma: 0.10, shape: "skew", seed: 3 });
console.log("Default (skew, n=60, sigma=0.10, seed=3):", JSON.stringify(def.metrics, null, 2));
console.log("All 81 grid configurations passed KKT and monotonicity checks.");
