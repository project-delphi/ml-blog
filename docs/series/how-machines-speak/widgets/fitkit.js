// fitkit.js: the filter of Part 11's constraint explorer, with no page in it, so that node can
// check it (check_fit.mjs) against the same filter in Python (hmspeak/fit.py).
//
// The table it reads is fitdata.js, which Python writes. A fact there is
//   { v, how, say, ask }
// where `how` is "measured" (on this series' machine), "sourced" (the owner's documents or a
// paper) or "unverified" (v is null). The filter never guesses: an unverified fact can neither
// pass a hard requirement nor fail it.
import { FIT } from "./fitdata.js";

export { FIT };
export const CONSTRAINTS = FIT.constraints;
export const startNeeds = () => ({ ...FIT.start });
export const workload = (id) => FIT.workloads.find((w) => w.id === id);
export const option = (id, table = FIT.options) => table.find((o) => o.id === id);

// What a reader typed into a limit box. Blank means no limit; a number below zero, or
// something that is not a number, is an error and is treated as no limit until it is fixed.
export function parseLimit(text) {
  const t = String(text ?? "").trim();
  if (t === "") return { value: null, error: null };
  const x = Number(t);
  if (!Number.isFinite(x) || x < 0) return { value: null, error: "Type zero or more, or leave the box empty for no limit." };
  return { value: x, error: null };
}

// Is this requirement switched on? A limit of null is no limit; a language is always set.
export function active(key, needs) {
  if (key === "language") return true;
  if (key === "wait" || key === "space") return needs[key] !== null;
  return !!needs[key];
}

// The fact that one requirement reads. The language requirement picks one language's cell.
export const factFor = (opt, key, needs) => (key === "language" ? opt.facts.language[needs.language] : opt.facts[key]);

// One requirement against one option: "pass", "fail", "unknown" or "off".
export function check(opt, key, needs) {
  const fact = factFor(opt, key, needs);
  let state;
  if (!active(key, needs)) state = "off";
  else if (fact.v === null) state = "unknown";
  else if (key === "wait" || key === "space") state = fact.v <= needs[key] ? "pass" : "fail";
  else state = fact.v ? "pass" : "fail";
  return { key, state, how: fact.how };
}

// An option's verdict: one failure excludes; else one unknown blocks; else it matches.
export function judge(opt, needs) {
  const checks = CONSTRAINTS.map((c) => check(opt, c.key, needs));
  const has = (s) => checks.some((c) => c.state === s);
  const verdict = has("fail") ? "excluded" : has("unknown") ? "unverified" : "match";
  const measured = checks.filter((c) => c.state === "pass" && c.how === "measured").length;
  return { id: opt.id, verdict, checks, measured };
}

const RANK = { match: 0, unverified: 1, excluded: 2 };

// Judge every option, then order them: matches, then unverified, then excluded. `order` is a
// soft preference: it reorders inside each group and excludes nothing. A value that is
// unverified sorts last; ties keep the listed order.
export function explore(needs, order = "listed", table = FIT.options) {
  const rows = table.map((o) => judge(o, needs));
  const listed = new Map(table.map((o, k) => [o.id, k]));
  const soft = (row) => {
    if (order === "evidence") return -row.measured;
    if (order === "space" || order === "wait") {
      const v = option(row.id, table).facts[order].v;
      return v === null ? Infinity : v;
    }
    return 0;
  };
  rows.sort((a, b) => RANK[a.verdict] - RANK[b.verdict] || soft(a) - soft(b) || listed.get(a.id) - listed.get(b.id));
  const counts = { match: 0, unverified: 0, excluded: 0 };
  for (const r of rows) counts[r.verdict]++;
  return { rows, counts, on: CONSTRAINTS.filter((c) => active(c.key, needs)).length };
}

// ------------------------------------------------------------------------------------ in words
const int = (x) => x.toLocaleString("en-GB", { maximumFractionDigits: 1 });

// A requirement in words, with its number or its language filled in.
export function requirement(key, needs) {
  switch (key) {
    case "offline": return "works with no network";
    case "keep": return "text stays on your own machines";
    case "nogpu": return "runs without a graphics card";
    case "wait": return `first audio within ${int(needs.wait)} ms`;
    case "space": return `a download of at most ${int(needs.space)} MB`;
    case "language": return `speaks ${FIT.languages[needs.language]}`;
    case "person": return "speaks in one named person's voice";
    case "fix": return "lets you fix a pronunciation by hand";
    case "sell": return "allowed in a product you sell";
    default: throw new Error(`no such requirement: ${key}`);
  }
}

export const MARK = { pass: "✓", fail: "✗", unknown: "?", off: "·" };
export const VERDICT = { match: "✓ verified match", unverified: "? cannot be verified yet", excluded: "✗ excluded" };

// The lines of the "why" column for one judged option: failures first, then what is
// unverified, then what passed. Requirements that are switched off are left out.
export function reasons(opt, row, needs) {
  const at = { fail: 0, unknown: 1, pass: 2 };
  return row.checks
    .filter((c) => c.state !== "off")
    .map((c, k) => ({ ...c, k }))
    .sort((a, b) => at[a.state] - at[b.state] || a.k - b.k)
    .map((c) => {
      const fact = factFor(opt, c.key, needs);
      return { key: c.key, state: c.state, how: c.how, mark: MARK[c.state], text: `Needs: ${requirement(c.key, needs)}. ${opt.name.split(",")[0]}: ${fact.say}.` };
    });
}

// What to do next with an option that is still standing. Null for an excluded one.
export function nextStep(opt, row, work, needs) {
  if (row.verdict === "excluded") return null;
  const first = row.checks.filter((c) => c.state === "unknown").map((c) => factFor(opt, c.key, needs).ask);
  return { first, then: work.next, caveat: opt.caveat, link: work.link };
}

// One sentence for the whole result. "No verified match" is a result, not an error.
export function headline(counts) {
  const n = (k, one, many) => `${k} ${k === 1 ? one : many}`;
  const { match: m, unverified: u, excluded: x } = counts;
  if (m === 0 && u === 0) return `No verified match: all ${x} options are excluded.`;
  if (m === 0) return `No verified match. ${n(u, "option", "options")} cannot be ruled in or out until someone checks; ${x} excluded.`;
  return `${n(m, "verified match", "verified matches")}, ${u} that cannot be verified yet, ${x} excluded.`;
}

// Which requirements differ from a workload's starting set, for the "edited" note.
export const edited = (needs, work) => CONSTRAINTS.map((c) => c.key).filter((k) => needs[k] !== work.needs[k]);
