/* Sweeps both widgets' controls and prints every number the post quotes from
 * them, so the prose can be checked against the model rather than a screenshot.
 * Run from the repo root:
 *
 *   node posts/evaluating-binary-classifiers/src/check_model.js
 */
"use strict";
const B = require("../widgets.js");
const assert = require("assert");

const pc = (x, d = 1) => (Number.isNaN(x) ? "—" : (100 * x).toFixed(d) + "%");

console.log("Threshold widget: the 20 patients at every slider value (step 0.01)");
let prev = null;
for (let i = 0; i <= 100; i++) {
  const t = i / 100, c = B.counts(t), r = B.rates(c);
  assert.strictEqual(c.tp + c.fn, 5);
  assert.strictEqual(c.fp + c.tn, 15);
  if (prev) {
    // Raising t can only remove flags: recall and FPR never rise.
    assert.ok(!(r.recall > prev.recall + 1e-12), "recall rose at t=" + t);
    assert.ok(!(r.fpr > prev.fpr + 1e-12) || Number.isNaN(prev.fpr), "FPR rose at t=" + t);
  }
  prev = r;
}
for (const t of [0.0, 0.3, 0.5, 0.58, 0.7, 0.8, 0.85, 0.96]) {
  const c = B.counts(t), r = B.rates(c);
  console.log(`  t ${t.toFixed(2)}  TP ${c.tp} FP ${c.fp} TN ${c.tn} FN ${c.fn}  acc ${pc(r.accuracy)}  ` +
    `prec ${pc(r.precision)}  recall ${pc(r.recall)}  spec ${pc(r.specificity)}  FPR ${pc(r.fpr)}  F1 ${pc(r.f1)}`);
}
const pa = B.pairAuc();
console.log(`  pairwise AUC ${pa.wins}/${pa.pairs} = ${pa.auc.toFixed(4)}`);

console.log("\nPrevalence widget: population curves");
const aucA = B.rocAuc("A"), aucB = B.rocAuc("B");
console.log(`  ROC-AUC A ${aucA.toFixed(4)} (exact ${(0.5 * (1 + erf(1.5 / 2))).toFixed(4)})  B ${aucB.toFixed(4)}`);
let crossed = null;
for (const pi of B.PREVALENCES) {
  const apA = B.ap("A", pi), apB = B.ap("B", pi), op = B.pointAtRecall("A", 0.8, pi);
  if (crossed === null && apA > apB) crossed = pi;
  console.log(`  pi ${pc(pi).padStart(5)}  AP A ${apA.toFixed(3)}  AP B ${apB.toFixed(3)}  ` +
    `A at recall 80%: FPR ${pc(op.fpr)} precision ${pc(op.precision)} (tile shows ${pc(op.precision)})`);
  // The PR curves stay inside the plot.
  for (const m of ["A", "B"]) {
    for (const p of B.prCurve(m, pi)) assert.ok(p.precision >= 0 && p.precision <= 1 && p.recall <= 1 + 1e-9);
  }
}
console.log(`  first preset where A's AP exceeds B's: ${pc(crossed)}`);

// Where the population ROC curves cross: B above A to the left.
const fA = B.CURVES.A, fB = B.CURVES.B;
let lastSign = null;
for (let i = 0; i < fA.length; i++) {
  const sign = Math.sign(fB[i].tpr - fA[i].tpr);  // same cuts, so same FPR
  if (lastSign !== null && sign !== lastSign && sign !== 0) {
    console.log(`  ROC curves cross at FPR ${pc(fA[i].fpr, 2)} (TPR ${pc(fA[i].tpr)})`);
  }
  if (sign !== 0) lastSign = sign;
}

function erf(x) { return 1 - 2 * B.tail(x * Math.SQRT2); }
