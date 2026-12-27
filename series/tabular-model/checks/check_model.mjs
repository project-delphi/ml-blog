// The arithmetic behind the widgets against the Python labs, and the hours of the route
// selector.
//   node series/tabular-model/checks/check_model.mjs
// expected.json is written by check_labs.py.
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";
import vm from "node:vm";

const here = fileURLToPath(new URL("..", import.meta.url));
const load = createRequire(import.meta.url);
const RM = load(here + "widgets/model.js"), HUB = load(here + "hub.js");
const want = JSON.parse(readFileSync(here + "checks/expected.json", "utf8"));
const box = vm.createContext({ window: {} });
box.window = box;
for (const f of ["days", "call", "training", "reader", "causilo", "forecasts"])
  vm.runInContext(readFileSync(`${here}widgets/data-${f}.js`, "utf8"), box);
const D = box.RM_DATA;

let bad = 0, count = 0;
function ok(what, pass) { count++; if (!pass) { bad++; console.log("FAIL " + what); } }
function near(what, got, exp, tol = 1e-9) { ok(`${what}: ${got} against ${exp}`, Math.abs(got - exp) <= tol); }

// ---- the recipe, on all 32 inputs that a reader can meet
ok("XOR", [[0, 0], [0, 1], [1, 0], [1, 1]].map(([a, b]) => RM.xor(a, b)).join("") === "0110");
const traced = RM.row(1, 0, 0);
ok("the traced row is (1, 0, 1, 1)", [traced.h, traced.e, traced.x, traced.y].join("") === "1011");
for (const [pairs, x, p] of want.recipe.exact) near("exact chance", RM.exact(pairs, x).p, p);
near("two matches", RM.exact([[0, 0], [1, 1]], 1).p, 0.7);
for (const [pairs, x, y, w, after] of want.recipe.updates) near("one update", RM.learn(w, pairs, x, y, 0.1).w, after);
for (const [u, v, draw, direct, h2, x1, p, x2, y] of want.recipe.vector) {
  const r = RM.vectorRow(u, v, draw, direct);
  near("vector h2", r.h2, h2); near("vector x1", r.x1, x1); near("vector p", r.p, p);
  ok("vector readouts", r.x2 === x2 && r.y === y);
}
const tables = RM.allTables(true);
ok("32 tables", tables.length === 32);
near("their probabilities", RM.sum(tables.map((t) => t.p)), 1);
for (const t of tables) near("the count and Bayes' rule", t.one, RM.exact(t.pairs, t.x).p);
for (const t of RM.allTables(false)) near("a rule per row teaches nothing", t.one, 0.5);
const best = Math.log(0.7 / 0.3) / 2;
for (const t of tables) near("one weight is enough for two rows", RM.read(best, t.pairs, t.x), t.one);
near("and has the least loss", RM.averageLoss(tables, best), RM.averageLoss(tables));

// ---- the query's answer never reaches the reader
const q1 = RM.row(0, 0, 0), q2 = RM.row(1, 1, 0), context = [RM.row(0, 0, 0), RM.row(1, 0, 0)];
ok("same x, other answer", q1.x === q2.x && q1.y !== q2.y);
ok("the reader sees no difference", JSON.stringify(RM.visible(context, q1)) === JSON.stringify(RM.visible(context, q2)));

// ---- the four rules in Part 7's table are the recorded ones
const part7 = readFileSync(here + "../../posts/tabular-model-train-then-freeze/index.qmd", "utf8");
for (const r of D.reader.rules) ok(`Part 7, the rule of ${r.rule}%`, part7.includes(`| ${r.rule}% | ${r.events} | ${(100 * r.p).toFixed(1)}% |`));
ok("four rules", D.reader.rules.length === 4);

// ---- the scores that Part 11 lists for readers without JavaScript
const part11 = readFileSync(here + "../../posts/tabular-model-which-to-trust/index.qmd", "utf8").replace(/\s+/g, " ");
for (const [id, words] of Object.entries({ logistic_rate: "four features and the count", vix: "VIX alone", causilo_all: "Causilo on the long table", causilo_light_all: "Causilo Light on the long table",
  logistic: "four features", reader7: "our small reader", tabicl_all: "TabICL on the long table", causilo_light_64: "Causilo Light on 64 evenings", trees: "boosted trees", causilo_64: "Causilo on 64 evenings",
  rate64: "the plain count", tabicl_64: "TabICL on 64 evenings" }))
  ok("Part 11 lists " + words, part11.includes(` ${words} ${D.forecasts.table["2024-25"].scores[id][0].toFixed(4)}`));

// ---- the sentence under the dots in Part 11
{
  const F = D.forecasts, gaps = F.known.map((k, i) => (k < "2024" ? null : RM.logLoss(F.p.causilo_all[i], +F.y[i]) - RM.logLoss(F.p.vix[i], +F.y[i]))).filter((g) => g !== null);
  ok("502 dates, 44 of them over 0.2", gaps.length === 502 && gaps.filter((g) => Math.abs(g) > 0.2).length === 44);
  const small = gaps.filter((g) => Math.abs(g) < 0.05).length / 502;
  ok("nearly two in three under 0.05", small > 0.62 && small < 0.667);
  near("the average gap", RM.mean(gaps), 0.0008, 5e-5);
  near("without the VIX's best date", (RM.sum(gaps) - Math.max(...gaps)) / 501, -0.0002, 5e-5);
}

// ---- scores and votes
const s = want.scores;
near("AUROC with ties", RM.auroc(s.q, s.y), s.auroc);
near("Brier", RM.mean(s.q.map((q, i) => RM.brier(q, s.y[i]))), s.brier);
near("log loss", RM.mean(s.q.map((q, i) => RM.logLoss(q, s.y[i]))), s.logloss);
for (const [tau, v] of Object.entries(s.pinball)) near("pinball " + tau, RM.mean(s.move.map((m) => RM.pinball(m, s.guess, +tau))), v);
RM.softmax(s.softmax_in).forEach((w, i) => near("softmax", w, s.softmax[i]));
near("softmax adds up to 1", RM.sum(RM.softmax([1e4, -1e4, 3])), 1);
RM.attend(s.attend.q, s.attend.k, s.attend.v).out.forEach((v, i) => near("attention", v, s.attend.out[i]));
for (const [a, b, lo, hi] of s.beta) {
  const got = RM.betaInterval(a, b, 0.9);
  near("Beta, low end", got[0], lo, 5e-4); near("Beta, high end", got[1], hi, 5e-4);
}
near("the least expected loss is at the truth", [...Array(99).keys()].map((i) => (i + 1) / 100)
  .reduce((a, q) => (RM.expectedLoss(q, 0.62) < RM.expectedLoss(a, 0.62) ? q : a)), 0.62);
near("midrank", RM.midrank([1, 2, 2, 5], 2), 0.5);
near("midrank below all", RM.midrank([1, 2], 0), 0);

// ---- who has heard whom, and the bill
const heard = (plan) => RM.walk(plan).map((st) => Object.keys(st.rows ? st.rows[6] : st.cells[6][0]).length).join(" ");
ok("keep: " + heard("keep"), heard("keep").endsWith("34"));
ok("early: " + heard("early"), heard("early").endsWith("34"));
ok("report: " + heard("report"), heard("report").endsWith("34"));
const ends = (plan, r, c) => { const st = RM.walk(plan).at(-1); return Object.keys(st.rows ? st.rows[r] : st.cells[r][c]).length; };
for (const plan of ["keep", "early", "report"]) for (let r = 0; r < 7; r++) for (let c = 0; c < 4; c++)
  near(`${plan}, row ${r}, column ${c}`, ends(plan, r, c), r === 6 ? 34 : 30);
ok("nobody hears tonight's answer", ["keep", "early", "report"].every((p) => RM.walk(p).every((st) =>
  (st.rows || st.cells.flat()).every((set) => !(34 in set)))));
const c = RM.costs(64, 4, 256, 4);
ok("costs", c.all === 65536 && c.axes === 17408 && c.summaries === 135168 && c.rows === 4096);

let mixed = 0;
for (let n = 3; n <= 14; n++) for (let f = 1; f <= 128; f++) for (let m = 2; m <= 9; m++) {
  const N = 2 ** n, M = 2 ** m, w = RM.weighUp(N, f, M, 4), k = RM.costs(N, f, M, 4);
  if (w.column !== Math.sign(2 * M - N) || (w.all && Math.sign(k.summaries - k.axes) !== w.all)) mixed++;
}
ok("the sentence under the costs agrees with its numbers", mixed === 0);

// ---- the forecasts that the widgets draw, scored again
const F = D.forecasts, y = [...F.y].map(Number);
ok("sorted dates, one row each", F.dates.every((d, i) => !i || d > F.dates[i - 1]));
ok("known after the evening", F.known.every((k, i) => k > F.dates[i]));
for (const [period, t] of Object.entries(want.table)) {
  const [first, last] = { "2022-23": ["2022", "2023"], 2024: ["2024", "2024"], 2025: ["2025", "2025"], "2024-25": ["2024", "2025"] }[period];
  const at = F.dates.map((_, i) => i).filter((i) => F.known[i].slice(0, 4) >= first && F.known[i].slice(0, 4) <= last);
  ok(period + " days", at.length === t.days);
  for (const [m, [loss, brier, auroc]] of Object.entries(t.scores)) {
    const q = at.map((i) => F.p[m][i]), yy = at.map((i) => y[i]);
    near(`${period} ${m} log loss`, RM.mean(q.map((v, i) => RM.logLoss(v, yy[i]))), loss, 2e-4);
    near(`${period} ${m} Brier`, RM.mean(q.map((v, i) => RM.brier(v, yy[i]))), brier, 2e-4);
    near(`${period} ${m} AUROC`, RM.auroc(q, yy), auroc, 1.5e-3); // four decimals make a few new ties
  }
}

// ---- the call
const Q = D.call.quoted, K = D.call.strike;
const now = Q.map((r) => RM.split(r.spy, r.call, K));
ok("the index rose and the call fell on 11 December", Q[1].spy > Q[0].spy && Q[1].call < Q[0].call);
near("the two parts add up", now[1].now + now[1].rest, Q[1].call);
near("used now, it gained what the index gained", now[1].now - now[0].now, Q[1].spy - Q[0].spy);
ok("115 changes", D.call.changes.length === D.call.closes - 1);

// ---- the hub
for (const [route, hours] of [["core", 50], ["recommended", 60], ["research", 75]]) near(route, HUB.plan(route).total, hours);
ok("ten investigations", HUB.plan("recommended").hours.filter((h, i) => h > HUB.plan("core").hours[i]).length === 10);
const yml = readFileSync(here + "parts.yml", "utf8");
HUB.parts.forEach(([slug, title]) => ok("parts.yml has " + slug, yml.includes("tabular-model-" + slug) && yml.replace(/’/g, "'").includes(title.replace(/’/g, "'"))));

console.log(bad ? `${bad} OF ${count} CHECKS FAIL` : `ALL ${count} CHECKS PASS`);
process.exit(bad ? 1 : 0);
