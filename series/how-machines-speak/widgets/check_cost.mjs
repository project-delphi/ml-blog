// Checks the calculator of Part 10 (costkit.js) against checks/ref/cost.json and hand calculations.
//   node series/how-machines-speak/widgets/check_cost.mjs
import fs from "node:fs";
import * as C from "./costkit.js";

let fails = 0;
let checks = 0;
function ok(cond, what) {
  checks++;
  if (!cond) {
    fails++;
    console.log(`FAIL ${what}`);
  }
}
const near = (a, b, tol = 1e-9) => (a === b ? true : Math.abs(a - b) <= tol * Math.max(1, Math.abs(b)));
const ref = JSON.parse(fs.readFileSync(new URL("../checks/ref/cost.json", import.meta.url), "utf8"));
const base = (over = {}) => ({ ...C.START, ...over });
// the Python twin's names for the same inputs
const fromPython = (i) => base({ amount: i.amount, unit: i.unit, cpw: i.cpw, wpm: i.wpm, rate: i.own_rate === null ? "rule" : "own", ownRate: i.own_rate ?? 18, P: i.P, g: i.g, fixed: i.fixed, rtf: i.rtf, streams: i.streams, T: i.T, busy: i.busy, starts: i.starts, startMinutes: i.start_minutes, peak: i.peak, warm: i.warm ? "on" : "off" });

// --- by hand -----------------------------------------------------------------------------------
// 6 characters a word and 150 words a minute: 54,000 characters an hour, 18.52 hours a million
ok(near(C.hoursPerMillion(6, 150), 1e6 / 54000) && Math.abs(C.hoursPerMillion(6, 150) - 18.52) < 0.005, "6 characters a word at 150 words a minute is 18.52 audio hours per million characters");
ok(Math.abs(C.RATES.find((r) => r.id === "polly").value - 23.133) < 0.001 && Math.abs(C.RATES.find((r) => r.id === "kokoro").value - 16.667) < 0.001, "the two published rates: 23 h 8 min and 1,000 characters a minute");
const d = C.plan(base());
// 10 million characters: 185.19 hours; at $16 a million the service costs $160 whatever h is
ok(near(d.H, 10 * (1e6 / 54000)) && near(d.api, 160) && near(C.plan(base({ rate: "polly" })).api, 160) && near(C.plan(base({ rate: "kokoro" })).api, 160), "the service's bill depends on the characters, not on how long they take to say");
// v = 1 / 0.313 = 3.195; capacity = 3.195 × 730 × 0.7 = 1,632.6 audio hours a month
ok(near(d.v, 1 / 0.313) && Math.abs(d.capacity - 1632.59) < 0.01, "one stream at RTF 0.313 makes 3.19 audio hours an hour; a server at 70% carries 1,633 hours a month");
// batch: 0.8048 × 185.19 / 3.195 = 46.65, plus 30 starts × 5 min = 2.5 h × 0.8048 = 2.012
ok(Math.abs(d.batch.work - 46.65) < 0.005 && near(d.batch.startup, 2.012) && Math.abs(d.batch.total - 48.66) < 0.005, "batch: $46.65 of work and $2.01 of start-up");
// always on: 0.8048 × 730 = 587.504 for one server
ok(d.always.instances === 1 && near(d.always.total, 587.504), "one always-on server costs $587.50 a month");
// crossing: 587.504 × 18.5185 / 16 = 679.98 hours, which one server can carry
ok(Math.abs(d.crossing.H - 679.98) < 0.01 && d.crossing.fits && Math.abs(d.crossing.chars - 36.719e6) < 1e3, "the service and one always-on server cost the same at 680 audio hours, 36.7 million characters");
ok(d.cheapest === "batch" && C.plan(base({ amount: 40_000_000 })).cheapest === "batch" && near(d.perHourApi, 0.864) && Math.abs(d.perHourBatch - 0.2519) < 1e-4, "per audio hour: $0.864 from the service, $0.252 of batch compute");
// with proportional costs only, the cheaper per-hour price wins at every volume
for (const amount of [1e3, 1e6, 1e9]) ok(C.plan(base({ amount, starts: 0 })).cheapest === "batch", `no start-up, no fixed costs: batch is cheapest at ${amount} characters too`);
// start-up alone makes a small break-even: 2.012 / (0.864 − 0.2519) = 3.29 audio hours
const tiny = (H) => C.plan(base({ amount: (H / d.h) * 1e6 }));
ok(tiny(3.2).cheapest === "api" && tiny(3.4).cheapest === "batch", "with $2.01 of start-up the service wins below 3.3 audio hours a month and batch wins above");

// --- zero, and the two sides of a capacity step -------------------------------------------------
const edge = { rate: "own", ownRate: 20, rtf: 0.5, T: 720, busy: 50, P: 16, g: 1, starts: 0 };
const at = (amount, more = {}) => C.plan(base({ ...edge, amount, ...more }));
ok(near(at(36e6).capacity, 720) && near(at(36e6).H, 720), "the test server carries exactly 720 audio hours a month");
ok(at(0).always.instances === 0 && at(0).always.total === 0 && at(0).api === 0 && at(0).batch.total === 0 && at(0).H === 0, "zero demand, everything off: three bills of zero");
ok(at(0, { warm: "on" }).always.instances === 1 && near(at(0, { warm: "on" }).always.total, 720) && at(0, { warm: "on" }).cheapest === "api", "zero demand, one server kept warm: one server's bill");
ok(at(0, { starts: 30 }).batch.startup === 0, "no audio, no start-up charge");
ok(at(35_999_000).always.instances === 1 && at(36_000_000).always.instances === 1 && at(36_001_000).always.instances === 2, "just below a step: 1 server; exactly on it: 1; just above: 2");
ok(near(at(36_001_000).always.total - at(35_999_000).always.total, 720), "the bill jumps by one server's month across the step");
ok(at(72_000_000).always.instances === 2 && at(72_000_001).always.instances === 3, "two steps exactly: 2 servers; one character more: 3");
// savings re-evaluated at each step, for the default
const st = C.steps(base());
ok(st.length === 4 && near(st[0].cheaperFrom, d.crossing.H) && !st[0].whole && st[1].whole && near(st[1].cheaperFrom, st[1].from), "step 1 beats the service from 680 hours; step 2 beats it from its first hour");
// a crossing that does not fit: a slow model
const slow = C.plan(base({ rtf: 1.25, busy: 100 }));
ok(!slow.crossing.fits && slow.flags.some((f) => /not a real break-even/.test(f)) && slow.flags.some((f) => /not faster than speech/.test(f)) && C.steps(base({ rtf: 1.25, busy: 100 })).every((s) => s.cheaperFrom === null), "a model slower than speech: the crossing does not fit, and no step beats the service");
// peak listeners
const peak = C.plan(base({ peak: 4 }));
ok(peak.forPeak === 4 && peak.always.instances === 1 && peak.flags.some((f) => /4 listeners at once need 4 servers/.test(f)), "four listeners at once on one-stream servers: flagged, and the bill is not silently changed");
ok(C.plan(base({ peak: 4, streams: 4, rtf: 0.4 })).flags.length === 0, "four streams on one server carry four listeners");

// --- inputs that cannot be used ----------------------------------------------------------------
for (const [over, what] of [[{ cpw: 0 }, "zero characters a word"], [{ wpm: 0 }, "zero words a minute"], [{ rtf: 0 }, "RTF of zero"], [{ T: 0 }, "a month of zero hours"], [{ busy: 0 }, "a busy share of zero"], [{ busy: 120 }, "a busy share over 100%"], [{ streams: 0 }, "no streams"], [{ amount: -1 }, "negative text"], [{ P: -1 }, "a negative tariff"], [{ rate: "own", ownRate: 0 }, "a measured rate of zero"], [{ amount: NaN }, "an empty box"]]) {
  ok(C.plan(base(over)) === null && C.problems(base(over)).length > 0 && C.steps(base(over)).length === 0 && C.billsAt(base(over), 10) === null, `${what}: no result, and a reason in words`);
}
// An emptied box reaches the kit as NaN, never as 0: no result, and the reason asks for a number.
for (const key of ["amount", "P", "g", "fixed", "starts", "peak"]) ok(C.plan(base({ [key]: NaN })) === null && C.problems(base({ [key]: NaN })).some((s) => /must be (a number|numbers)/.test(s)), `an emptied ${key} box: no result, and a number is asked for`);
const free = C.plan(base({ P: 0 }));
ok(free.api === 0 && free.crossing.H === Infinity && !free.crossing.fits && free.cheapest === "api", "a free service: no division by zero, and no crossing");
ok(C.plan(base({ g: 0 })).batch.total === 0 && C.plan(base({ g: 0 })).crossing.H === 0, "free compute: bills of zero and a crossing at zero");
ok(Object.values(d).every((x) => typeof x !== "number" || Number.isFinite(x)), "every number of the default plan is finite");

// --- against Python ----------------------------------------------------------------------------
ok(near(C.hoursPerMillion(6, 150), ref.rule_6_150) && near(C.RATES.find((r) => r.id === "polly").value, ref.polly_example) && near(C.RATES.find((r) => r.id === "kokoro").value, ref.kokoro_rule), "the same three rates");
ok(Math.abs(C.RATES.find((r) => r.id === "ljspeech").value - ref.corpus.hours_per_million) < 0.005 && Math.abs(C.RATES.find((r) => r.id === "clip").value - ref.clip) < 0.005, "the two measured rates are the ones Python measures on the data");
ok(ref.corpus.clip_p05 < ref.clip && ref.clip < ref.corpus.clip_p95 && ref.corpus.clip_p95 - ref.corpus.clip_p05 > 5, "single clips vary: the series' clip sits inside a spread of more than 5 hours per million");
for (const c of ref.cases) {
  const i = fromPython(c.inputs);
  const p = C.plan(i);
  const r = c.plan;
  ok(near(p.h, r.h) && near(p.chars, r.chars) && near(p.H, r.H) && near(p.v, r.v) && near(p.capacity, r.capacity), `${c.name}: hours, throughput and capacity`);
  ok(near(p.api, r.api) && near(p.batch.work, r.batch.work) && near(p.batch.startup, r.batch.startup) && near(p.batch.total, r.batch.total), `${c.name}: the service's bill and the batch bill`);
  ok(p.always.instances === r.always.instances && near(p.always.total, r.always.total) && p.forPeak === r.forPeak && p.cheapest === r.cheapest, `${c.name}: servers, the always-on bill and the cheapest`);
  ok((r.crossing.H === null ? p.crossing.H === Infinity : near(p.crossing.H, r.crossing.H)) && p.crossing.fits === r.crossing.fits, `${c.name}: the crossing and whether it fits`);
  const s = C.steps(i);
  ok(c.steps.every((x, k) => s[k].instances === x.instances && near(s[k].to, x.to) && near(s[k].bill, x.bill) && (x.cheaperFrom === null ? s[k].cheaperFrom === null : near(s[k].cheaperFrom, x.cheaperFrom))), `${c.name}: the capacity steps`);
  const b = C.billsAt(i, p.H);
  ok(near(b.api, p.api) && near(b.batch, p.batch.total) && near(b.always, p.always.total), `${c.name}: the chart's point agrees with the tiles`);
}

console.log(`${checks - fails} of ${checks} checks passed`);
process.exit(fails ? 1 : 0);
