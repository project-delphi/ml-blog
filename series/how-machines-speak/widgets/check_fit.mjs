// Checks the constraint explorer of Part 11 (fitkit.js, fitdata.js) against checks/ref/fit.json
// and against verdicts worked out by hand.
//   node series/how-machines-speak/widgets/check_fit.mjs
import fs from "node:fs";
import * as F from "./fitkit.js";

let fails = 0;
let checks = 0;
function ok(cond, what) {
  checks++;
  if (!cond) {
    fails++;
    console.log(`FAIL ${what}`);
  }
}
const ref = JSON.parse(fs.readFileSync(new URL("../checks/ref/fit.json", import.meta.url), "utf8"));
const D = F.FIT;
const needs = (over = {}) => ({ ...F.startNeeds(), ...over });
const verdicts = (n, order) => Object.fromEntries(F.explore(n, order).rows.map((r) => [r.id, r.verdict]));
const ids = (n, order) => F.explore(n, order).rows.map((r) => r.id);

// --- the table itself ----------------------------------------------------------------------------
const keys = F.CONSTRAINTS.map((c) => c.key);
ok(keys.join() === "offline,keep,nogpu,wait,space,language,person,fix,sell", "nine hard requirements, in the lab's order");
ok(D.options.length === 6 && new Set(D.options.map((o) => o.id)).size === 6, "six options with distinct ids");
const HOW = new Set(["measured", "sourced", "unverified"]);
for (const o of D.options) {
  const cells = [...keys.filter((k) => k !== "language").map((k) => [k, o.facts[k]]), ...Object.keys(D.languages).map((l) => [`language ${l}`, o.facts.language[l]])];
  ok(cells.every(([, f]) => f && HOW.has(f.how)), `${o.id}: every cell exists and says how it is known`);
  ok(cells.every(([, f]) => (f.v === null) === (f.how === "unverified")), `${o.id}: a value is missing exactly when the cell is unverified`);
  ok(cells.every(([, f]) => f.how !== "unverified" || f.ask.length > 10), `${o.id}: every unverified cell says how to settle it`);
  ok(cells.every(([, f]) => f.say.length > 5 && !f.say.endsWith(".")), `${o.id}: every cell has a sentence, without its own full stop`);
  ok(typeof o.caveat === "string" && o.caveat.length > 20 && o.name && o.kind && o.who, `${o.id}: a name, a kind, an owner and a caveat`);
  ok(["wait", "space"].every((k) => o.facts[k].v === null || (typeof o.facts[k].v === "number" && o.facts[k].v >= 0)), `${o.id}: wait and download are numbers or unverified`);
}
ok(D.workloads.length === 6, "six workloads");
for (const w of D.workloads) {
  ok(Object.keys(w.needs).sort().join() === Object.keys(D.start).sort().join(), `${w.id}: its requirements have exactly the lab's keys`);
  ok(["listen", "cost", "both"].includes(w.link) && ["documented", "hypothesis"].includes(w.basis), `${w.id}: a link and a basis`);
  ok([w.task, w.failure, w.criterion, w.next, w.ask].every((t) => typeof t === "string" && t.length > 30), `${w.id}: task, failure, criterion, next experiment and closing question`);
  ok(w.ask.trim().endsWith("?"), `${w.id}: the closing line is a question`);
}
// what is measured comes from the benchmark record, not from a typed number
const t = ref.timings;
ok(F.option("espeak").facts.wait.v === t.espeak.warm && F.option("piper").facts.wait.v === t.piper.warm && F.option("kokoro").facts.wait.v === t.kokoro.warm, "the three measured waits are the benchmark's medians");
ok(t.espeak.warm < t.piper.warm && t.piper.warm < t.kokoro.warm, "measured waits: the rule-based program, then Piper, then Kokoro");
ok(["espeak", "piper", "kokoro"].every((id) => F.option(id).facts.wait.say.includes(`${t[id].warm} ms`) && F.option(id).facts.wait.say.includes(`${t[id].first} ms`)), "each measured wait is quoted in its own sentence, with the first run");

// --- limits ------------------------------------------------------------------------------------
ok(F.parseLimit("").value === null && F.parseLimit("   ").error === null, "an empty limit box is no limit, and no error");
ok(F.parseLimit("0").value === 0 && F.parseLimit("400").value === 400 && F.parseLimit("353.7").value === 353.7, "zero and positive numbers are limits");
ok(F.parseLimit("-1").value === null && F.parseLimit("-1").error && F.parseLimit("abc").error, "a negative number or a word is an error, treated as no limit");
ok(!F.active("wait", needs()) && F.active("wait", needs({ wait: 0 })) && F.active("language", needs()) && !F.active("sell", needs()), "a null limit is off; a zero limit is on; the language is always on");

// --- by hand -----------------------------------------------------------------------------------
// nothing asked but English: all six match
ok(Object.values(verdicts(needs())).every((v) => v === "match") && F.explore(needs()).on === 1, "English and nothing else: all six pass, one requirement on");
// the wait is "at most": equal passes, one millisecond less fails
const pw = ref.piper_wait;
ok(verdicts(needs({ wait: pw })).piper === "match" && verdicts(needs({ wait: pw - 1 })).piper === "excluded", "a wait budget equal to Piper's time passes; 1 ms less excludes it");
const ks = ref.kokoro_space;
ok(verdicts(needs({ space: ks })).kokoro === "match" && verdicts(needs({ space: ks - 0.1 })).kokoro === "excluded", "a store equal to Kokoro's files passes; 0.1 MB less excludes it");
// room for nothing: only the service, which stores nothing, passes
const zero = verdicts(needs({ space: 0 }));
ok(zero.polly === "match" && Object.entries(zero).every(([id, v]) => id === "polly" || v === "excluded"), "a store of 0 MB leaves only the hosted service");
// a wait of zero: nothing measured here is that fast; the three options with no verified wait stay unverified
const w0 = F.explore(needs({ wait: 0 }));
ok(w0.counts.match === 0 && w0.counts.unverified === 3 && w0.counts.excluded === 3, "a wait of 0 ms: no match, three options with no verified wait unverified, three excluded");
// an unverified fact neither passes nor fails
ok(F.check(F.option("polly"), "wait", needs({ wait: 1 })).state === "unknown" && F.check(F.option("polly"), "wait", needs({ wait: 1e9 })).state === "unknown", "an untimed option is unknown at any wait budget, however generous");
ok(F.check(F.option("polly"), "wait", needs()).state === "off", "a requirement that is switched off is neither passed nor failed");
// one failure excludes even when other facts are unverified
const p = F.judge(F.option("polly"), needs({ offline: true, wait: 100 }));
ok(p.verdict === "excluded" && p.checks.find((c) => c.key === "wait").state === "unknown", "one failed requirement excludes, whatever else is unverified");
// the hosted service is unsuitable when text must stay, or with no network
ok(verdicts(needs({ keep: true })).polly === "excluded" && verdicts(needs({ offline: true })).polly === "excluded", "text must stay, or no network: the hosted service is excluded");
// Yoruba: one research checkpoint; add commercial use and nothing is verified
const yo = F.explore(needs({ language: "yo" }));
ok(yo.counts.match === 1 && yo.rows[0].id === "mms" && yo.rows[1].id === "piper" && yo.rows[1].verdict === "unverified", "Yoruba: one verified match (the research checkpoint), one unverified");
const yoSell = F.explore(needs({ language: "yo", sell: true }));
ok(yoSell.counts.match === 0 && yoSell.counts.unverified === 1 && yoSell.counts.excluded === 5, "Yoruba in a product you sell: no verified match");
ok(F.headline(yoSell.counts).startsWith("No verified match.") && F.headline({ match: 0, unverified: 0, excluded: 6 }) === "No verified match: all 6 options are excluded.", "the headline says so in words");
ok(F.headline({ match: 1, unverified: 2, excluded: 3 }) === "1 verified match, 2 that cannot be verified yet, 3 excluded." && F.headline({ match: 2, unverified: 0, excluded: 4 }).startsWith("2 verified matches"), "singular and plural headlines");
// the six workloads, as the page describes them
const by = Object.fromEntries(D.workloads.map((w) => [w.id, F.explore(w.needs)]));
const got = (id) => by[id].rows.filter((r) => r.verdict === "match").map((r) => r.id).join();
ok(got("screen") === "espeak" && by.screen.rows.find((r) => r.id === "polly").verdict === "excluded", "screen reader: only the rule-based program is a verified match; the service is excluded");
ok(got("narrate") === "espeak,kokoro" && by.narrate.rows.find((r) => r.id === "mms").verdict === "excluded", "narration: two verified matches; the research licence is excluded");
ok(got("dub") === "espeak,kokoro,polly" && by.dub.rows.find((r) => r.id === "qwen").verdict === "excluded", "Hindi lecture: the service is among three matches; the model without Hindi is excluded");
ok(got("agent") === "espeak" && ["qwen", "polly"].every((id) => by.agent.rows.find((r) => r.id === id).verdict === "unverified"), "phone agent: one match; the two options with no verified wait cannot be verified");
ok(got("home") === "espeak,piper,kokoro" && by.home.rows.find((r) => r.id === "qwen").verdict === "excluded", "home device: three local matches; 4.5 GB does not fit 500 MB");
ok(got("asr") === "espeak,piper,kokoro,qwen,polly,mms", "recogniser test data: nothing is excluded, so the filter cannot choose");

// --- soft preferences only reorder -------------------------------------------------------------
for (const w of D.workloads) {
  const base = verdicts(w.needs, "listed");
  for (const o of D.orders) {
    const v = verdicts(w.needs, o.id);
    ok(Object.keys(base).every((id) => v[id] === base[id]) && Object.keys(v).length === 6, `${w.id}: ordering "${o.name}" changes no verdict`);
    const r = F.explore(w.needs, o.id).rows.map((x) => ({ match: 0, unverified: 1, excluded: 2 })[x.verdict]);
    ok(r.every((x, k) => k === 0 || r[k - 1] <= x), `${w.id}: "${o.name}" keeps matches first and excluded last`);
  }
}
ok(ids(needs(), "space").join() === "polly,espeak,piper,mms,kokoro,qwen", "smallest download first: 0, 24, 114, 145, 354, 4,500 MB");
ok(ids(needs(), "wait").join() === "espeak,piper,kokoro,qwen,polly,mms", "shortest wait first, with the untimed last in listed order");
ok(ids(needs(), "evidence").slice(0, 3).join() === "espeak,piper,kokoro", "most measured first: the three that ran here");
ok(ids(needs(), "listed").join() === D.options.map((o) => o.id).join(), "as listed keeps the table's order");

// --- words ------------------------------------------------------------------------------------
const n400 = needs({ wait: 400, sell: true });
const rp = F.judge(F.option("piper"), n400);
const why = F.reasons(F.option("piper"), rp, n400);
ok(why[0].state === "fail" && why[0].mark === "✗" && why[0].text.includes("first audio within 400 ms") && why[0].text.includes(`${pw} ms`), "an exclusion names the requirement and the measured value that broke it");
ok(why.every((x) => x.state !== "off") && why.length === 3 && why.at(-1).state === "pass", "reasons leave out what is off and put failures first");
ok(F.nextStep(F.option("piper"), rp, F.workload("agent"), n400) === null, "an excluded option has no next experiment");
const rq = F.judge(F.option("polly"), n400);
const nx = F.nextStep(F.option("polly"), rq, F.workload("agent"), n400);
ok(rq.verdict === "unverified" && nx.first.length === 2 && nx.first.every((a) => a.length > 10) && nx.then === F.workload("agent").next && nx.link === "cost", "an unverified option's next step starts with what to settle");
const rm = F.judge(F.option("espeak"), n400);
ok(rm.verdict === "match" && F.nextStep(F.option("espeak"), rm, F.workload("agent"), n400).first.length === 0 && F.nextStep(F.option("espeak"), rm, F.workload("agent"), n400).caveat === F.option("espeak").caveat, "a match goes straight to the experiment, with its caveat");
ok(F.judge(F.option("qwen"), n400).verdict === "unverified" && F.option("qwen").caveat.includes("Not run"), "an authors' latency on unnamed hardware does not pass a wait requirement");
ok(F.requirement("space", needs({ space: 1500 })).includes("1,500 MB") && F.requirement("language", needs({ language: "yo" })) === "speaks Yoruba", "requirements are written with their number or language");
ok(F.edited(F.workload("home").needs, F.workload("home")).length === 0 && F.edited({ ...F.workload("home").needs, wait: 999, fix: true }, F.workload("home")).join() === "wait,fix", "edits to a workload's requirements are listed");

// --- against Python -----------------------------------------------------------------------------
for (const c of ref.cases) {
  const r = F.explore(c.needs, c.order);
  ok(r.rows.map((x) => x.id).join() === c.rows.map((x) => x.id).join(), `${c.name}: the same order as Python`);
  ok(r.rows.every((x, k) => x.verdict === c.rows[k].verdict && x.measured === c.rows[k].measured), `${c.name}: the same verdicts and measured counts`);
  ok(r.rows.every((x, k) => x.checks.every((s) => c.rows[k].states[s.key] === s.state)), `${c.name}: the same state for every requirement`);
  ok(r.on === c.on && ["match", "unverified", "excluded"].every((v) => r.counts[v] === c.counts[v]), `${c.name}: the same counts`);
}

console.log(`${checks - fails} of ${checks} checks passed`);
process.exit(fails ? 1 : 0);
