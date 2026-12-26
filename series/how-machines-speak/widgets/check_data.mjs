// Checks the lab of Part 3 (datakit.js) against the Python reference in checks/ref/data.json
// and against hand calculations.
//   node series/how-machines-speak/widgets/check_data.mjs
import fs from "node:fs";
import * as D from "./datakit.js";
import { ROWS } from "./rowsdata.js";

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
const here = (p) => new URL(p, import.meta.url);
const ref = JSON.parse(fs.readFileSync(here("../checks/ref/data.json"), "utf8"));

// --- word error rate, by hand -------------------------------------------------------------------
ok(D.words("In eighteen thirteen").join("|") === "in|eighteen|thirteen", "words: lower case");
ok(D.words("in 1813.").join("|") === "in|1813", "words: punctuation goes, digits stay");
ok(D.words("was $19 .95.").join("|") === "was|19|95" && D.words("ninety-five").length === 2, "words: a hyphen and a currency sign split");
const year = D.editCounts(D.words("In eighteen thirteen"), D.words("in 1813."));
ok(year.s + year.d + year.i === 2 && year.n === 3 && near(D.wer("In eighteen thirteen", "in 1813."), 2 / 3), "eighteen thirteen against 1813: 2 errors in 3 words");
ok(D.wer("In eighteen thirty-three", "in 1832.") === D.wer("In eighteen thirty-two", "in 1832.") && near(D.wer("In eighteen thirty-three", "in 1832."), 3 / 4), "the wrong year scores the same as the right one: 3 errors in 4 words");
ok(D.wer("a b c", "a b c") === 0 && D.wer("a b c", "") === 1 && D.wer("a", "a b c") === 2, "no errors, all deleted, and more than 100%");
const clipped = D.editCounts(D.words("Master these, and do not let them master you."), D.words("Master these and do not let them mess"));
ok(clipped.s === 1 && clipped.d === 1 && clipped.i === 0 && clipped.n === 9, "the clipped row: one word wrong, one missing, of nine");

// --- the ten rows against Python ---------------------------------------------------------------
ok(ROWS.rows.length === 10 && ROWS.rows.filter((r) => r.kind === "broken").length === 4, "ten rows, four of them broken");
ROWS.rows.forEach((r, i) => {
  const p = ref.rows[i];
  ok(r.id === p.id && near(D.wer(r.spoken, r.heard), p.wer) && near(r.wer, p.wer) && r.sha === p.sha, `row ${r.id}: the same word error rate in both languages`);
});

// --- verdicts at the opening limits -------------------------------------------------------------
const open = D.judge(ROWS.rows, { silence: 1.5, wer: 0.2 });
const verdict = Object.fromEntries(open.map((j) => [j.row.id, j.kept ? "kept" : j.reasons.map((r) => r.rule).join("+")]));
ok(verdict["LJ020-0104"] === "kept" && verdict["LJ008-0198"] === "kept" && verdict["LJ015-0293"] === "kept" && verdict["LJ013-0230"] === "kept", "four real rows are kept at the opening limits");
ok(verdict["LJ002-0020"] === "wer" && verdict["LJ037-0206"] === "wer", "two correct rows with numbers are thrown out");
ok(verdict["BROKEN-number"] === "wer" && verdict["BROKEN-clipped"] === "wer" && verdict["BROKEN-duplicate"] === "duplicate" && verdict["BROKEN-silence"] === "silence", "each broken row is caught by its own rule");
const s0 = D.summary(open);
ok(s0.kept === 4 && s0.brokenCaught === 4 && s0.realLost === 2, "4 kept, 4 of 4 caught, 2 of 6 lost");
const strict = D.summary(D.judge(ROWS.rows, { silence: 0.5, wer: 0.2 }));
ok(strict.realLost === 3, "a 0.5 s silence limit also throws out the real row with a 1.02 s pause");
const loose = D.summary(D.judge(ROWS.rows, { silence: 3, wer: 1 }));
ok(loose.kept === 9 && loose.brokenCaught === 1, "with both limits wide open only the duplicate is caught");
const justUnder = D.judge(ROWS.rows, { silence: 2.2, wer: 1 }).find((j) => j.row.id === "BROKEN-silence");
const justOver = D.judge(ROWS.rows, { silence: 2.3, wer: 1 }).find((j) => j.row.id === "BROKEN-silence");
ok(!justUnder.kept && justOver.kept, "the silence rule changes its mind between 2.2 s and 2.3 s");

// --- the corpus under the silence limit ---------------------------------------------------------
for (const c of ref.corpus) {
  const k = D.corpusKept(ROWS.corpus, c.limit);
  ok(k.clips === c.clips && near(k.hours, c.hours, 1e-6), `LJ Speech under a ${c.limit} s limit`);
}
const all = D.corpusKept(ROWS.corpus, 99);
ok(all.clips === 13100 && all.allClips === ref.corpus_clips && near(all.allHours, ref.corpus_hours, 1e-6), "13,100 clips in all");

// --- the six made-up speakers -------------------------------------------------------------------
ok(D.FIXTURE.length === 6 && D.FIXTURE_CLIPS === 36, "six speakers, 36 clips");
const f20 = D.fixtureKept(0.2);
ok(f20.kept === 30 && f20.speakersLeft === 6 && near(f20.shareB, 6 / 30) && near(f20.shareBBefore, 1 / 3), "at 20%: 30 clips, accent B falls from a third to a fifth");
const f10 = D.fixtureKept(0.1);
ok(f10.kept === 25 && f10.speakersLeft === 5 && near(f10.shareB, 1 / 25), "at 10%: 25 clips, one speaker gone, accent B is 4%");
ok(D.fixtureKept(1).kept === 36 && D.fixtureKept(0).kept === 8, "wide open keeps all; a limit of zero keeps only the perfect clips");
for (const seed of [1, 7, 8, 42, 999]) {
  const r = D.split("random", seed);
  const lr = D.leaks(r);
  ok(lr.total === 6, `a random split holds out six clips (seed ${seed})`);
  const sp = D.leaks(D.split("speaker", seed));
  ok(sp.total === 6 && sp.leaked === 0 && sp.speakersInTest === 1, `a speaker split leaks nothing (seed ${seed})`);
}
ok(D.leaks(D.split("random", 7)).leaked === 6, "at the opening seed all six test clips leak");
ok(JSON.stringify(D.split("random", 7)) === JSON.stringify(D.split("random", 7)), "a seed gives the same split every time");

console.log(`${checks - fails} of ${checks} checks passed`);
process.exit(fails ? 1 : 0);
