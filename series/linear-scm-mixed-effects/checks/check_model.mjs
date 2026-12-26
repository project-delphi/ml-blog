// The widgets' numbers against the posts' numbers.
//   node series/linear-scm-mixed-effects/checks/check_model.mjs
// expected.json is written from the posts' own Python by make_widget_data.py.
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";
import vm from "node:vm";

const here = fileURLToPath(new URL("..", import.meta.url));
const LS = createRequire(import.meta.url)(here + "widgets/model.js");
const box = vm.createContext({});
vm.runInContext(readFileSync(here + "widgets/data.js", "utf8") + "; this.d = LS_DATA;", box);
const data = box.d;
const want = JSON.parse(readFileSync(here + "checks/expected.json", "utf8"));
let bad = 0;
const near = (what, got, exp, tol) => {
  const ok = Math.abs(got - exp) <= tol;
  if (!ok) bad++;
  console.log(`${ok ? "ok  " : "FAIL"} ${what}: ${got.toFixed(4)} against ${exp.toFixed(4)}`);
};

const groups = {
  hsb: want.hsb.schools.map(([n, xm, ym, sxx, sxy, syy]) => ({ n, xm, ym, sxx, sxy, syy })),
};
for (const k of ["A", "B", "nels"]) groups[k] = LS.sums(data[k].score, data[k].hours, data[k].school);
for (const [k, g] of Object.entries(groups)) {
  const e = LS.estimates(g), w = want[k];
  for (const m of ["pooled", "re", "within", "mundlak", "pi"]) near(`${k} ${m}`, e[m], w[m], 0.003);
  near(`${k} sigma`, Math.sqrt(e.sigma2), Math.sqrt(w.sigma2), 0.003);
  near(`${k} tau`, Math.sqrt(e.tau2), Math.sqrt(w.tau2), 0.003);
  near(`${k} lowest dial`, Math.min(...e.theta), w.theta[0], 0.001);
  near(`${k} highest dial`, Math.max(...e.theta), w.theta[1], 0.001);
  const re = LS.slopeAt(g, e.theta);
  near(`${k} random-effects intercept`, re.my - re.slope * re.mx, w.re_intercept, 0.01);
  near(`${k} slope at one half`, LS.slopeAt(g, 0.5).slope, w.half, 0.003);
}
const own = LS.ownSlopes(groups.nels), v = want.varying;
own.slope.forEach((b, j) => near(`school ${j} slope`, b, v.slope[j], 0.001));
own.se.forEach((s, j) => near(`school ${j} standard error`, s, v.se[j], 0.001));
near("second dial", LS.setTau1(own.slope, own.se), v.tau1, 0.011);
near("gaps at 0", LS.average(own.slope, own.se, 0).gaps, v.gaps0, 0.002);
near("average at 0", LS.average(own.slope, own.se, 0).average, v.at0[0], 0.001);
near("average at the dial", LS.average(own.slope, own.se, v.tau1).average, v.at[0], 0.001);
near("its standard error", LS.average(own.slope, own.se, v.tau1).se, v.at[1], 0.001);

// the many-surveys widget draws sums instead of students: same bias and spread as theory and Python
const many = (o) => { const r = LS.surveys({ repeats: 4000, seed: 5, ...o }); return Object.fromEntries(Object.entries(r).map(([k, a]) => [k, LS.score(a, 2)])); };
const a = many({ alpha: 0, schools: 100, students: 5 }), b = many({ alpha: 0.25, schools: 100, students: 5 });
near("A spread of random effects", a.re.spread, 0.31, 0.015);
near("A spread of fixed effects", a.fe.spread, 0.40, 0.015);
near("A spread of pooled OLS", a.pooled.spread, 0.334, 0.015);
near("B average of pooled OLS", b.pooled.mean, 3.324, 0.015);
near("B average of random effects", b.re.mean, 3.12, 0.015);
near("B spread of random effects", b.re.spread, 0.267, 0.015);
console.log(bad ? `${bad} FAILED` : "all agree");
process.exit(bad ? 1 : 0);
