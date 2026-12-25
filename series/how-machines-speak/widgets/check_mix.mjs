// Checks the lab of Part 6 (mixkit.js) against checks/ref/mix.json and hand calculations.
//   node series/how-machines-speak/widgets/check_mix.mjs
import fs from "node:fs";
import * as X from "./mixkit.js";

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
const ref = JSON.parse(fs.readFileSync(new URL("../checks/ref/mix.json", import.meta.url), "utf8"));

// --- by hand -----------------------------------------------------------------------------------
ok(X.modes(80).join() === "160,240" && X.mean(80, 0.5) === 200, "80 Hz apart: 160 and 240, average 200");
ok(near(X.mean(80, 0.8), 0.8 * 160 + 0.2 * 240) && near(X.mean(80, 0.8), 176), "weights 0.8 and 0.2: average 176 Hz");
ok(X.expectedSquaredError(200, 80, 0.5) === 144 + 1600, "squared error of the average: 12² + 40² = 1,744");
ok(X.expectedSquaredError(160, 80, 0.5) === 144 + 0.5 * 6400, "squared error of one way: 12² + 0.5 × 80² = 3,344");
ok(X.common(80, 0.5) === 160 && X.common(80, 0.3) === 240, "the more common way");
ok(Math.abs(X.shareWithin(200, 80, 0.5) - 0.0098) < 5e-5 && Math.abs(X.shareWithin(160, 80, 0.5) - 0.3413) < 5e-5, "1% of utterances are near the average, 34% near one way");
ok(Math.abs(X.shareWithin(200, 0, 0.5) - 0.6827) < 5e-5, "with no separation, 68% are within one spread of the average");
ok(near(X.affineDensity(1, 2, 1), 0.3989422804014327 / 2), "z = 2u + 1 at z = 1: 0.3989 / 2 = 0.1995");
// the average always has the smallest squared error
for (let d = 0; d <= 120; d += 5) for (let w = 0.05; w < 0.96; w += 0.05) {
  const m = X.mean(d, w);
  ok(X.expectedSquaredError(m, d, w) <= X.expectedSquaredError(X.common(d, w), d, w) + 1e-9 && X.expectedSquaredError(m, d, w) <= X.expectedSquaredError(m + 3, d, w), `the average wins on squared error at ${d} Hz, weight ${w.toFixed(2)}`);
}

// --- against Python ----------------------------------------------------------------------------
ok(X.CENTRE === ref.centre && X.SIGMA === ref.sigma, "the same centre and spread");
for (const g of ref.grid) {
  const m = X.mean(g.delta, g.weight);
  const c = X.common(g.delta, g.weight);
  ok(near(m, g.mean) && near(c, g.common) && near(X.expectedSquaredError(m, g.delta, g.weight), g.mse_mean) && near(X.expectedSquaredError(c, g.delta, g.weight), g.mse_common), `average and squared errors at ${g.delta} Hz, weight ${g.weight}`);
  ok(Math.abs(X.shareWithin(m, g.delta, g.weight) - g.near_mean) < 1e-6 && Math.abs(X.shareWithin(c, g.delta, g.weight) - g.near_common) < 1e-6 && near(X.pdf(m, g.delta, g.weight), g.pdf_mean) && near(X.pdf(c, g.delta, g.weight), g.pdf_common), `shares and densities at ${g.delta} Hz, weight ${g.weight}`);
}
ok(near(X.affineDensity(ref.affine.z, ref.affine.scale, ref.affine.shift), ref.affine.density), "the stretched density");
ok(X.RENDERINGS.length === ref.renderings.length && X.RENDERINGS.every((r, i) => r.file === ref.renderings[i].file && r.seconds === ref.renderings[i].seconds && r.pitch === ref.renderings[i].pitch && r.noise === ref.renderings[i].noise), "the six renderings: the same lengths, pitches and noise settings as measured");

// --- the draws ---------------------------------------------------------------------------------
const a = X.draws(80, 0.5, 200, 7);
const b = X.draws(80, 0.5, 200, 7);
ok(a.length === 200 && a.every((d, i) => d.y === b[i].y), "the same seed gives the same 200 utterances");
ok(X.draws(80, 0.5, 200, 8)[0].y !== a[0].y, "another seed gives others");
const big = X.draws(80, 0.5, 20000, 3);
ok(Math.abs(X.meanSquared(big, 200) - 1744) < 60 && Math.abs(X.meanSquared(big, 160) - 3344) < 120, "20,000 draws: squared errors near 1,744 and 3,344");
ok(Math.abs(X.countWithin(big, 200) / 20000 - 0.0098) < 0.004 && Math.abs(X.countWithin(big, 160) / 20000 - 0.3413) < 0.012, "20,000 draws: shares near 1% and 34%");
ok(Math.abs(big.filter((d) => d.way === 0).length / 20000 - 0.5) < 0.012, "half of the draws take each way");

console.log(`${checks - fails} of ${checks} checks passed`);
process.exit(fails ? 1 : 0);
