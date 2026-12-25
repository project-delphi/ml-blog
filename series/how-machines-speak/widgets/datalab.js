// datalab.js: the lab of Part 3, "Which rows would you keep?". Ten rows of a training set:
// six real LJ Speech clips and four that were broken on purpose. Two limits decide which rows
// stay. Under them, six made-up speakers show what the same limit does to a voice the
// recogniser hears badly, and how a test set can leak. The rules are in datakit.js, which
// check_data.mjs checks.
//
//   import {dataLab} from "../../series/how-machines-speak/widgets/datalab.js"
//   dataLab({audio: {"LJ020-0104.wav": await FileAttachment("…").url(), "rows/LJ002-0020.wav": …}})

import { ROWS } from "./rowsdata.js";
import * as K from "./speakkit.js";
import { judge, summary, corpusKept, FIXTURE, PER_SPEAKER, CLIP_SECONDS, fixtureKept, split, leaks } from "./datakit.js";

const START = { silence: 1.5, wer: 20, split: "random", seed: 7 };
const CSS = `
.hms-rows th,.hms-rows td{white-space:normal;vertical-align:top;padding:.35rem .45rem}
.hms-rows thead th{vertical-align:bottom}
.hms-rows td.hms-num{white-space:nowrap}
.hms-rows .hms-pair{display:grid;grid-template-columns:auto 1fr;gap:.1rem .5rem}
.hms-rows .hms-pair b{font-weight:600;color:var(--w-muted);font-size:.74rem;letter-spacing:.02em}
.hms-rows th[scope="row"]{font-weight:600;width:9.5rem}
.hms-rows td:nth-child(2){width:44%}
.hms-rows td.hms-verdict{width:8.5rem}
.hms-rows th[scope="row"] small{display:block;font-weight:400;margin:.1rem 0}
.hms-rows th[scope="row"] .hms-play{margin-top:.3rem}
.hms-rows tr[data-kept="false"] td,.hms-rows tr[data-kept="false"] th{color:var(--w-muted)}
.hms-rows tr[data-kept="false"] td.hms-verdict{color:var(--w-c4);font-weight:600}
.hms-rows tr[data-kept="true"] td.hms-verdict{color:var(--w-c2);font-weight:600}
.hms-play{font:inherit;font-size:.78rem;padding:.05rem .5rem;border-radius:999px;border:1px solid var(--w-rule);background:var(--w-paper);color:var(--w-ink);cursor:pointer}
.hms-play:focus-visible{outline:3px solid var(--w-accent);outline-offset:1px}
.hms-grid{border-collapse:separate;border-spacing:4px;font-size:.84rem;font-variant-numeric:tabular-nums;margin:.4rem 0}
.hms-grid th{font-weight:600;color:var(--w-muted);text-align:left;padding:0 .5rem 0 0;white-space:nowrap}
.hms-grid td{width:3.3rem;height:2.5rem;text-align:center;border:1px solid var(--w-rule);border-radius:6px;background:var(--w-surface);color:var(--w-ink);line-height:1.15}
.hms-grid td[data-kept="false"]{color:var(--w-muted);text-decoration:line-through;background:var(--w-paper)}
.hms-grid td[data-test="true"]{border:2px solid var(--w-c1);font-weight:700}
.hms-grid td small{display:block;font-size:.66rem;font-weight:700;letter-spacing:.03em;text-decoration:none}
.hms-grid td.hms-count{border:none;background:none;width:auto;text-align:left;padding-left:.5rem;white-space:nowrap}
`;
let styled = false;

export function dataLab({ audio = {} } = {}) {
  const WK = window.WK;
  K.style();
  if (!styled) {
    styled = true;
    const s = document.createElement("style");
    s.textContent = CSS;
    document.head.appendChild(s);
  }
  const frame = WK.frame({ title: "Which rows would you keep?", note: "" });
  const say = K.status();
  let limits = { silence: START.silence, wer: START.wer / 100 };
  let kind = START.split;
  let seed = START.seed;
  const loaded = new Map();

  // ------------------------------------------------------------------ controls
  const silenceS = WK.slider({ label: "Longest silence allowed inside a clip", min: 0.3, max: 3, step: 0.1, value: START.silence, fmt: (v) => `${v.toFixed(1)} s`, oninput: (v) => { limits.silence = v; draw(); } });
  const werS = WK.slider({ label: "Largest disagreement allowed between the label and a recogniser", min: 0, max: 100, step: 5, value: START.wer, fmt: (v) => `${v}% of the words`, oninput: (v) => { limits.wer = v / 100; draw(); } });
  const splitT = WK.toggle({
    label: "Hold out six clips of the made-up speakers for testing",
    value: kind,
    options: [
      { value: "random", label: "Six clips at random" },
      { value: "speaker", label: "One whole speaker" },
    ],
    onchange: (v) => { kind = v; draw(); },
  });
  const seedF = K.numberField({ label: "Seed of the draw", value: seed, min: 1, max: 9999, step: 1, onchange: (v) => { if (Number.isFinite(v) && v >= 1) { seed = Math.floor(v); draw(); } } });
  const again = K.button("Draw again", () => { seed += 1; seedF.set(seed); draw(); });
  const resetB = K.button("Reset", () => {
    player.stop();
    limits = { silence: START.silence, wer: START.wer / 100 };
    kind = START.split;
    seed = START.seed;
    silenceS.set(START.silence, true); werS.set(START.wer, true); splitT.set(kind, true); seedF.set(seed);
    draw();
  });
  frame.controls.append(silenceS.root, werS.root);

  // ------------------------------------------------------------------ the ten rows
  const player = K.player({ onState: (s) => { if (s === "ended" || s === "stopped") playing(null); } });
  let nowPlaying = null;
  const buttons = new Map();
  function playing(id) {
    nowPlaying = id;
    buttons.forEach((b, key) => { b.textContent = key === id ? "Stop" : "Play"; b.setAttribute("aria-pressed", String(key === id)); });
  }
  async function samplesOf(row) {
    const a = row.audio;
    if (!loaded.has(a.file)) loaded.set(a.file, await K.loadWav(audio[a.file]));
    const rec = loaded.get(a.file);
    let x = rec.float;
    if (a.cutAt) x = x.subarray(0, a.cutAt);
    if (a.gap) {
      const y = new Float32Array(x.length + a.gap);
      y.set(x.subarray(0, a.gapAt), 0);
      y.set(x.subarray(a.gapAt), a.gapAt + a.gap);
      x = y;
    }
    return { x, fs: rec.fs };
  }
  async function toggle(row) {
    if (nowPlaying === row.id) { player.stop(); return; }
    try {
      const { x, fs } = await samplesOf(row);
      await player.play(x, fs, 0, x.length);
      playing(row.id);
      say.say(`Playing ${row.id}: ${(x.length / fs).toFixed(2)} s at ${K.fmtInt(fs)} samples a second.`);
    } catch (err) {
      say.fail(`The sound could not start: ${err.message}. The table does not need it.`);
    }
  }

  const tbl = K.table({ caption: "", head: ["Row", "The label, and what a recogniser heard", "Length", "Longest silence", "Words that differ", "Verdict"], left: [0, 1, 5] });
  tbl.root.querySelector("table").classList.add("hms-rows");
  frame.body.append(K.sub("Ten rows: six real, four broken on purpose"), tbl.root);

  // ------------------------------------------------------------------ six speakers
  const grid = WK.el("table", { class: "hms-grid", "aria-label": "Six made-up speakers with six clips each. A number is the share of words on which a made-up recogniser disagrees with the label." });
  const gridNote = WK.el("p", { class: "widget-note", role: "status", "aria-live": "polite" });
  frame.body.append(K.sub("Six made-up speakers, six clips each"), WK.el("div", { class: "hms-row" }, K.tag("toy", "made-up numbers"), splitT.root, seedF.root, K.row(again, resetB)), WK.el("div", { class: "hms-scroll" }, grid), gridNote);

  const tile = (label) => {
    const s = WK.stat({ label, value: "–", hint: " " });
    return { root: s.root, set: s.set, hint: s.root.querySelector(".widget-note") };
  };
  const shown = { kept: tile("Rows kept, of the ten"), caught: tile("Broken rows caught"), lost: tile("Correct rows thrown out"), corpus: tile("All of LJ Speech, under the silence limit"), voices: tile("Made-up speakers still heard"), leak: tile("Test clips whose speaker is also in training") };
  frame.stats.append(...Object.values(shown).map((t) => t.root));
  frame.root.insertBefore(say.root, frame.note);

  function draw() {
    const judged = judge(ROWS.rows, limits);
    const sum = summary(judged);
    tbl.caption(`Limits: no silence longer than ${limits.silence.toFixed(1)} s; disagreement with the recogniser of at most ${Math.round(100 * limits.wer)}%. A row whose sound repeats an earlier row is always rejected.`);
    tbl.set(judged.map((j) => [j.row.kind === "real" ? j.row.id : `${j.row.id.replace("BROKEN-", "broken: ")}`, "", `${j.row.seconds.toFixed(2)} s`, `${j.row.silence.toFixed(2)} s`, `${Math.round(100 * j.row.wer)}%`, ""]));
    buttons.clear();
    [...tbl.root.querySelectorAll("tbody tr")].forEach((tr, i) => {
      const j = judged[i];
      tr.dataset.kept = String(j.kept);
      const cells = tr.children;
      if (j.row.kind === "broken") cells[0].append(WK.el("br"), K.tag("toy", "broken on purpose"), WK.el("small", { text: j.row.what }));
      else cells[0].append(WK.el("br"), K.tag("measured", "real"));
      cells[1].append(WK.el("div", { class: "hms-pair" }, WK.el("b", { text: "label" }), WK.el("span", { text: j.row.spoken }), WK.el("b", { text: "heard" }), WK.el("span", { text: j.row.heard })));
      [2, 3, 4].forEach((c) => cells[c].classList.add("hms-num"));
      cells[5].className = "hms-left hms-verdict";
      cells[5].textContent = j.kept ? "kept" : `rejected: ${j.reasons.map((r) => r.text).join("; ")}`;
      if (j.row.audio) {
        const b = WK.el("button", { type: "button", class: "hms-play", text: nowPlaying === j.row.id ? "Stop" : "Play", "aria-pressed": String(nowPlaying === j.row.id), "aria-label": `Play ${j.row.id}`, onclick: () => toggle(j.row) });
        buttons.set(j.row.id, b);
        cells[0].append(WK.el("br"), b);
      } else cells[0].append(WK.el("small", { text: "no sound on this page" }));
    });

    const fx = fixtureKept(limits.wer);
    const test = split(kind, seed);
    const lk = leaks(test);
    WK.clear(grid);
    FIXTURE.forEach((s, i) => {
      const keptHere = fx.perSpeaker[i].filter(Boolean).length;
      grid.append(
        WK.el(
          "tr",
          {},
          WK.el("th", { scope: "row", text: `${s.speaker}, accent ${s.accent}` }),
          ...s.wer.map((w, k) => WK.el("td", { "data-kept": String(fx.perSpeaker[i][k]), "data-test": String(test[i][k]), "aria-label": `${s.speaker} clip ${k + 1}: ${w}% disagreement, ${fx.perSpeaker[i][k] ? "kept" : "rejected"}, ${test[i][k] ? "test" : "training"}` }, `${w}%`, WK.el("small", { text: test[i][k] ? "TEST" : "train" }))),
          WK.el("td", { class: "hms-count", text: `${keptHere} of ${PER_SPEAKER} kept` }),
        ),
      );
    });
    gridNote.textContent =
      `Under the ${Math.round(100 * limits.wer)}% limit, ${fx.kept} of 36 clips stay (${fx.minutes.toFixed(1)} minutes). Accent B was ${Math.round(100 * fx.shareBBefore)}% of the clips and is ${Math.round(100 * fx.shareB)}% of what is left. ` +
      (kind === "random"
        ? `The six test clips come from ${lk.speakersInTest} speakers, and ${lk.leaked} of the 6 have a speaker who is also in the training set.`
        : `The test set is one whole speaker, so no test clip has a speaker in the training set.`);

    const corpus = corpusKept(ROWS.corpus, limits.silence);
    shown.kept.set(`${sum.kept} of ${sum.rows}`);
    shown.kept.hint.textContent = `${sum.keptSeconds.toFixed(1)} s of ${sum.allSeconds.toFixed(1)} s`;
    shown.caught.set(`${sum.brokenCaught} of ${sum.broken}`);
    shown.caught.hint.textContent = "rows with a planted fault";
    shown.lost.set(`${sum.realLost} of ${sum.real}`);
    shown.lost.hint.textContent = "real rows with nothing wrong";
    shown.corpus.set(`${K.fmtInt(corpus.clips)} clips`);
    shown.corpus.hint.textContent = `${corpus.hours.toFixed(1)} of ${corpus.allHours.toFixed(1)} hours; ${K.fmtInt(corpus.allClips - corpus.clips)} clips lost`;
    shown.voices.set(`${fx.speakersLeft} of ${FIXTURE.length}`);
    shown.voices.hint.textContent = `accent B: ${Math.round(100 * fx.shareB)}% of the kept clips`;
    shown.leak.set(`${lk.leaked} of ${lk.total}`);
    shown.leak.hint.textContent = kind === "random" ? `seed ${seed}` : "a whole speaker is held out";
    if (!nowPlaying) say.say(`${sum.kept} of the ten rows are kept. ${sum.brokenCaught} of the 4 broken rows are caught and ${sum.realLost} of the 6 correct rows are thrown out with them.`);
    frame.note.textContent =
      `Real rows: LJ Speech 1.1, read by Linda Johnson, public domain; lengths and silences measured on the files; “heard” is the output of one recogniser (faster-whisper, base.en) on each file. ` +
      `A silence is a run of 10 ms frames quieter than −45 dB against full scale. Disagreement is the word error rate after lower-casing and removing punctuation. ` +
      `Each made-up clip lasts ${CLIP_SECONDS} s. Two of the real rows have no sound on this page, to keep it light.`;
  }

  draw();
  frame.root.hmsData = {
    read: () => ({ limits, kind, seed, tiles: Object.values(shown).map((t) => t.root.querySelector(".widget-stat-value").textContent), verdicts: [...tbl.root.querySelectorAll("tbody tr")].map((tr) => tr.children[5].textContent), status: say.root.textContent, grid: gridNote.textContent, playing: nowPlaying, state: player.state }),
    stop: () => player.stop(),
  };
  return frame.root;
}
