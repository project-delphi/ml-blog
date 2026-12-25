// Checks the landing page's map (mapdata.js) and keeps the page's static table in step with it.
//   node series/how-machines-speak/widgets/check_map.mjs            check
//   node series/how-machines-speak/widgets/check_map.mjs --write    rewrite the table in index.qmd
import fs from "node:fs";
import * as M from "./mapdata.js";

let fails = 0;
let checks = 0;
function ok(cond, what) {
  checks++;
  if (!cond) {
    fails++;
    console.log(`FAIL ${what}`);
  }
}
const read = (rel) => fs.readFileSync(new URL(rel, import.meta.url), "utf8");
const pageUrl = new URL("../index.qmd", import.meta.url);

// --- the table that the page shows when the map cannot run, and that carries the citations ---
const WORD = { invented: "shown", published: "published", adopted: "adopted" };
const START = "<!-- map:start -->";
const END = "<!-- map:end -->";
function tableText() {
  const lane = Object.fromEntries(M.LANES.map((l) => [l.id, l.name]));
  const rows = M.byDate().map((m) => `| ${m.date} | ${m.name} | ${WORD[m.kind]} | ${lane[m.lane]} | [Part ${m.part}](${M.linkOf(m)}) | [@${m.cite}] |`);
  return ["| Date | Milestone | Kind | Family | Experiment | Source |", "|---|---|---|---|---|---|", ...rows].join("\n");
}
const page = fs.readFileSync(pageUrl, "utf8");
const a = page.indexOf(START);
const b = page.indexOf(END);
if (process.argv.includes("--write")) {
  if (a < 0 || b < a) throw new Error("the page has no map:start / map:end markers");
  fs.writeFileSync(pageUrl, `${page.slice(0, a)}${START}\n\n${tableText()}\n\n${page.slice(b)}`);
  console.log("rewrote the map's table in index.qmd");
  process.exit(0);
}
ok(a > 0 && b > a, "the page has the two markers round the map's table");
ok(page.slice(a + START.length, b).trim() === tableText(), "the page's table is what mapdata.js says (run with --write to refresh it)");

// --- the data -----------------------------------------------------------------------------------
const ids = M.MILESTONES.map((m) => m.id);
ok(M.MILESTONES.length === 24 && new Set(ids).size === 24, "24 milestones with distinct ids");
ok(M.LANES.length === 6 && M.LANES.every((l) => M.MILESTONES.some((m) => m.lane === l.id)), "six families, each with a milestone");
const bib = read("../references.bib");
const parts = read("../parts.yml");
for (const m of M.MILESTONES) {
  ok(M.FROM <= m.when && m.when <= M.TO && Math.abs(m.when - Number(m.date.match(/\d{4}/)[0])) < 1, `${m.id}: its place on the axis is inside the year of its date`);
  ok(m.kind in M.KINDS && M.LANES.some((l) => l.id === m.lane), `${m.id}: a kind and a family that exist`);
  ok(m.predicts.length > 40 && m.sound.length > 25 && m.predicts.endsWith(".") && m.sound.endsWith("."), `${m.id}: both halves of the question are answered in sentences`);
  ok(m.part in M.PARTS && parts.includes(`slug: ${M.PARTS[m.part].slug}`), `${m.id}: its experiment is a part that exists`);
  ok(bib.includes(`{${m.cite},`), `${m.id}: its source ${m.cite} is in the bibliography`);
}
for (const [n, p] of Object.entries(M.PARTS)) ok(new RegExp(`- part: ${n}\\n\\s+slug: ${p.slug}\\n`).test(parts), `part ${n} has the slug the map links to`);
ok(Object.keys(M.PARTS).every((n) => M.MILESTONES.some((m) => m.part === Number(n))), "every linked part is used by a milestone");

// every kind of date appears, and the three kinds can be years apart
const kinds = (k) => M.MILESTONES.filter((m) => m.kind === k).length;
ok(kinds("invented") >= 3 && kinds("published") >= 10 && kinds("adopted") >= 6, "shown, published and adopted all appear several times");
const year = (id) => Number(M.MILESTONES.find((m) => m.id === id).date.match(/\d{4}/)[0]);
ok(year("chatr") === 1994 && year("huntblack") === 1996 && year("siri") === 2017 && year("siri") - year("huntblack") === 21, "joined recordings: shown 1994, published 1996, still adopted 21 years later");
ok(year("mitalk") === 1979 && year("nvda") === 2026, "rules: demonstrated in 1979 and still shipped in 2026");

// order and overlap
const d = M.byDate();
ok(d.every((m, k) => k === 0 || d[k - 1].when <= m.when) && d[0].id === "mitalk" && d.at(-1).id === "nvda", "date order runs from MITalk-79 to the screen reader of 2026");
ok(new Set(M.MILESTONES.map((m) => m.when)).size === 24, "no two milestones share a place on the axis");
ok(M.span("rules")[0] < 1980 && M.span("rules")[1] > 2026 && M.span("noise")[0] > 2021, "a family's span runs from its first milestone to its last");
ok(M.lanesAt(2017).join() === "rules,joined,neural" && M.lanesAt(2022).join() === "rules,neural,codes,noise" && M.lanesAt(1990).join() === "rules,joined", "the families overlap: three under way in 2017, four in 2022");
ok(M.lanesAt(2000).join() === "rules,joined,stats", "in 2000, rules, joined recordings and statistics are all under way");
ok(M.linkOf(d[0]) === "../../posts/how-machines-speak-before-deep-learning/" && M.linkOf(d.at(-1)).endsWith("how-machines-speak-where-useful/"), "links go to the part's page");

console.log(`${checks - fails} of ${checks} checks passed`);
process.exit(fails ? 1 : 0);
