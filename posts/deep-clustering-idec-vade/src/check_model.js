// Checks the VaDE density mesh and prints the numbers its prose quotes.
//
//   node posts/deep-clustering-idec-vade/src/check_model.js
//
// 1. The projected mixture is a density: it integrates to about 1 over a wide
//    square at every saved epoch (a mistake in the projection would not).
// 2. For each digit, at the first and last epoch: the components labelled with
//    it, their total prior weight, and how many of its 60 sampled codes VaDE
//    puts in one of them -- the "highlight a digit" readings in the post.
"use strict";

const path = require("path");
const fs = require("fs");
const M = require(path.join(__dirname, "..", "model.js"));

const window = {};
new Function("window", fs.readFileSync(path.join(__dirname, "..", "widget-data", "data.js"), "utf8"))(window);
const D = window.WK_DATA["vade-mesh"];

let worst = 0;
for (const s of D.snaps) {
  const comps = M.project(s, D.V, D.origin);
  let R = 0;
  for (const c of comps) R = Math.max(R, Math.abs(c.m[0]), Math.abs(c.m[1]));
  const mass = M.mass(comps, R + 12, 400);
  worst = Math.max(worst, Math.abs(mass - 1));
}
console.log(`projected mixture mass: worst |mass - 1| over epochs = ${worst.toExponential(2)}`);
if (worst > 0.01) { console.error("FAIL: the projected mixture does not integrate to 1"); process.exit(1); }
console.log(`share of the means' spread on the plane: ${(100 * D.plane_share).toFixed(0)}%`);

for (const s of [D.snaps[0], D.snaps[D.snaps.length - 1]]) {
  console.log(`\nepoch ${s.epoch}: accuracy ${(100 * s.acc).toFixed(1)}%, ELBO ${s.elbo}`);
  for (let d = 0; d < 10; d++) {
    const ks = s.comp_class.map((c, j) => (c === d ? j : -1)).filter((j) => j >= 0);
    let tot = 0, ok = 0;
    D.y.forEach((yy, i) => { if (yy === d) { tot++; if (s.comp_class[s.pred[i]] === d) ok++; } });
    const w = ks.reduce((a, j) => a + s.pi[j], 0);
    console.log(`  digit ${d}: ${ks.length} component(s), weight ${w.toFixed(3)}, ${ok}/${tot} codes in its own`);
  }
}

// "Most peaks sharpen": the epoch at which each component's peak (its own projected
// density at its mean) is tallest. The post says nine are tallest at the last epoch
// and the smaller 1-component at epoch 20.
console.log("\ntallest peak, per component:");
const last = D.snaps[D.snaps.length - 1];
let atEnd = 0;
for (let j = 0; j < last.comp_class.length; j++) {
  const h = D.snaps.map((s) => {
    const c = M.project(s, D.V, D.origin)[j];
    return M.density([c], c.m[0], c.m[1]);
  });
  const top = D.snaps[h.indexOf(Math.max(...h))].epoch;
  if (top === last.epoch) atEnd++;
  console.log(`  component ${j} (digit ${last.comp_class[j]}): tallest at epoch ${top}`);
}
console.log(`  ${atEnd} of ${last.comp_class.length} are tallest at the last epoch`);
