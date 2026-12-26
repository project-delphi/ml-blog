/* Prints every number the post quotes from the threshold widget, so the prose
 * can be checked against the model rather than against one screenshot.
 * Run from the repo root:
 *
 *   node posts/roc-and-auc/src/check_model.js
 */
"use strict";
const M = require("../model.js");
const f = (x, d = 3) => (x === null ? "none" : Number(x).toFixed(d));
const PREVS = [0.5, 0.1, 0.01, 0.0017];

console.log("Default setting: threshold 1, separation 2");
for (const p of PREVS) {
  const s = M.state(1, 2, p);
  console.log(`  prevalence ${p}: TPR ${f(s.tpr)}  FPR ${f(s.fpr)}  precision ${f(s.precision)}  AUC ${f(s.auc)}`);
}

console.log("\nThreshold at the slider's ends (separation 2)");
for (const t of [-3, 6]) {
  const s = M.state(t, 2, 0.5);
  console.log(`  t ${t}: TPR ${f(s.tpr)}  FPR ${f(s.fpr)}`);
}

console.log("\nAUC against separation");
for (const d of [-1.5, -1, -0.5, 0, 0.5, 1, 1.5, 2, 3, 4]) console.log(`  d ${d}: AUC ${f(M.auc(d))}`);

console.log("\nSeparation 0: largest gap between TPR and FPR over the threshold slider");
let gap = 0;
for (let t = -3; t <= 6; t += 0.05) gap = Math.max(gap, Math.abs(M.tpr(t, 0) - M.fpr(t)));
console.log(`  ${gap.toExponential(2)}`);

console.log("\nSeparation -1: every threshold's point lies below the diagonal?");
let below = true;
for (let t = -3; t <= 6; t += 0.05) if (M.tpr(t, -1) > M.fpr(t) + 1e-12) below = false;
console.log(`  ${below}`);

console.log("\nAUC as a Riemann sum of the drawn curve vs Phi(d/sqrt 2)");
for (const d of [0.5, 2, 4]) {
  const c = M.curve(d, 4001);
  let a = 0;
  for (let i = 1; i < c.length; i++) a += (c[i][0] - c[i - 1][0]) * (c[i][1] + c[i - 1][1]) / 2;
  console.log(`  d ${d}: trapezoid ${f(a, 4)}  formula ${f(M.auc(d), 4)}`);
}

console.log("\nThreshold needed for precision >= 0.5 at prevalence 0.01 and 0.0017 (separation 2)");
for (const p of [0.01, 0.0017]) {
  let t = -3;
  while (t <= 6 && (M.precision(t, 2, p) ?? 0) < 0.5) t += 0.05;
  console.log(`  prevalence ${p}: t ${f(t, 2)}  TPR ${f(M.tpr(t, 2))}  FPR ${f(M.fpr(t), 5)}`);
}

console.log("\nCost-minimising point for prevalence 0.01, miss = 50 false alarms, separation 2");
const m = (1 * 0.99) / (50 * 0.01);
const tstar = Math.log(m) / 2 + 1;
console.log(`  slope m ${f(m)}  t* ${f(tstar)}`);
for (const t of [tstar, 1.35]) {
  const s = M.state(t, 2, 0.01);
  const fpPerTp = (0.99 * s.fpr) / (0.01 * s.tpr);
  console.log(`  t ${f(t, 2)}: TPR ${f(s.tpr)}  FPR ${f(s.fpr)}  precision ${f(s.precision)}  false alarms per hit ${f(fpPerTp, 1)}`);
}
