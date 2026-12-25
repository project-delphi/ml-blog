// How Machines Learn to Speak — Part 6's lab: one sentence, many correct outputs.
//
// Three parts. Measured: the same sentence six times, the recording and five renderings
// by one model. Toy: a pitch that can be said two ways, the average of the two, and what
// a squared-error loss thinks of each answer. Diagram: which parts of a VITS model run
// in training and which when it speaks.
//
//   mixLab({audio: {"LJ020-0104.wav": url, "synth/piper-master-1.wav": url, …}})

import * as K from "./speakkit.js";
import { CENTRE, SIGMA, RENDERINGS, modes, mean, common, pdf, expectedSquaredError, shareWithin, draws, countWithin } from "./mixkit.js";

const START = { delta: 80, weight: 0.5, seed: 7, answer: "mean", mode: "speak" };
const N = 200;
const CSS = `
.hms-chart{width:100%;height:auto;display:block}
.hms-vits{width:100%;height:auto;display:block;max-width:760px}
`;
let styled = false;

export function mixLab({ audio = {} } = {}) {
  const WK = window.WK;
  K.style();
  if (!styled) {
    styled = true;
    const s = document.createElement("style");
    s.textContent = CSS;
    document.head.appendChild(s);
  }
  const frame = WK.frame({ title: "One sentence, many right answers", note: "" });
  const say = K.status();
  let { delta, weight, seed, answer, mode } = START;
  const loaded = new Map();
  let nowPlaying = null;
  const buttons = new Map();

  // ------------------------------------------------------------------ measured: six renderings
  const player = K.player({ onState: (s) => { if (s === "ended" || s === "stopped") playing(null); } });
  function playing(id) {
    nowPlaying = id;
    buttons.forEach((b, key) => { b.textContent = key === id ? "Stop" : "Play"; b.setAttribute("aria-pressed", String(key === id)); });
  }
  async function toggle(r) {
    if (nowPlaying === r.file) { player.stop(); return; }
    try {
      if (!loaded.has(r.file)) loaded.set(r.file, await K.loadWav(audio[r.file]));
      const rec = loaded.get(r.file);
      await player.play(rec.float, rec.fs, 0, rec.float.length);
      playing(r.file);
      say.say(`Playing “${r.name}”: ${(rec.float.length / rec.fs).toFixed(2)} s at ${K.fmtInt(rec.fs)} samples a second.`);
    } catch (err) {
      say.fail(`The sound could not start: ${err.message}. The numbers do not need it.`);
    }
  }
  const tbl = K.table({ caption: "“Master these, and do not let them master you.” The model is Piper's en_US-ljspeech-high, a VITS model trained on this speaker.", head: ["Who speaks", "Noise setting", "Length", "Median pitch", "Listen"], left: [0] });
  tbl.set(RENDERINGS.map((r) => [r.name, r.noise === null ? "–" : r.noise === 0 ? "0 (off)" : r.noise.toFixed(3), `${r.seconds.toFixed(2)} s`, `${r.pitch} Hz`, ""]));
  [...tbl.root.querySelectorAll("tbody tr")].forEach((tr, i) => {
    const r = RENDERINGS[i];
    const b = WK.el("button", { type: "button", class: "hms-play", text: "Play", "aria-pressed": "false", "aria-label": `Play ${r.name}`, onclick: () => toggle(r) });
    b.style.minWidth = "3.2rem";
    buttons.set(r.file, b);
    tr.lastChild.append(b);
  });
  frame.body.append(K.sub("One sentence, six times"), K.row(K.tag("measured", "measured")), tbl.root);

  // ------------------------------------------------------------------ toy: two ways to say it
  const deltaS = WK.slider({ label: "How far apart the two ways are", min: 0, max: 120, step: 5, value: delta, fmt: (v) => `${v} Hz`, oninput: (v) => { delta = v; draw(); } });
  const weightS = WK.slider({ label: "How often the low way is used", min: 0.05, max: 0.95, step: 0.05, value: weight, fmt: (v) => `${Math.round(v * 100)}% of the time`, oninput: (v) => { weight = Math.round(v * 100) / 100; draw(); } });
  const answerT = WK.toggle({ label: "The model's one answer", value: answer, options: [{ value: "mean", label: "The average" }, { value: "common", label: "The more common way" }], onchange: (v) => { answer = v; draw(); } });
  const seedF = K.numberField({ label: "Seed of the 200 utterances", value: seed, min: 1, max: 9999, step: 1, onchange: (v) => { if (Number.isFinite(v) && v >= 1) { seed = Math.floor(v); draw(); } } });
  const again = K.button("Draw again", () => { seed += 1; seedF.set(seed); draw(); });
  const resetB = K.button("Reset", () => {
    player.stop();
    ({ delta, weight, seed, answer, mode } = START);
    deltaS.set(delta, true); weightS.set(weight, true); answerT.set(answer, true); seedF.set(seed); modeT.set(mode, true);
    draw();
  });
  frame.controls.append(deltaS.root, weightS.root);
  const W = 760, H = 250, L = 46, R = 14, T = 16, B = 62;
  const chart = WK.svg(W, H, { class: "hms-chart" });
  const chartLine = WK.el("p", { class: "widget-note", role: "status", "aria-live": "polite" });
  frame.body.append(K.sub("A toy: the pitch at the end of a short sentence, said as a statement or as a question"), K.row(K.tag("toy", "made-up numbers"), answerT.root, seedF.root, K.row(again, resetB)), chart, chartLine);

  // ------------------------------------------------------------------ diagram: a VITS model
  const modeT = WK.toggle({ label: "Show the parts that run", value: mode, options: [{ value: "speak", label: "When it speaks" }, { value: "train", label: "In training" }], onchange: (v) => { mode = v; draw(); } });
  const VW = 760, VH = 250;
  const vits = WK.svg(VW, VH, { class: "hms-vits" });
  const vitsLine = WK.el("p", { class: "widget-note", role: "status", "aria-live": "polite" });
  frame.body.append(K.sub("Inside a model that samples: VITS"), K.row(modeT.root), vits, vitsLine);

  const tile = (label) => { const s = WK.stat({ label, value: "–", hint: " " }); return { root: s.root, set: s.set, hint: s.root.querySelector(".widget-note") }; };
  const shown = { mean: tile("The average"), common: tile("The more common way"), nearMean: tile("Utterances near the average"), nearCommon: tile("Utterances near the common way") };
  frame.stats.append(...Object.values(shown).map((t) => t.root));
  frame.root.insertBefore(say.root, frame.note);

  function drawChart(ys, m, c) {
    WK.clear(chart);
    const x = WK.lin([100, 300], [L, W - R]);
    const top = Math.max(pdf(modes(delta)[0], delta, weight), pdf(modes(delta)[1], delta, weight), pdf(CENTRE, delta, weight)) * 1.12;
    const y = WK.lin([0, top], [H - B, T]);
    K.line(chart, L, H - B, W - R, H - B, { stroke: "ink" });
    for (let hz = 100; hz <= 300; hz += 25) { K.line(chart, x(hz), H - B, x(hz), H - B + 4, { stroke: "ink" }); K.label(chart, x(hz), H - B + 16, String(hz), { size: 11 }); }
    K.label(chart, (L + W - R) / 2, H - 6, "pitch (Hz)   ·   each dot is one of the 200 utterances", { size: 11 });
    K.label(chart, 12, T + 6, "how common", { anchor: "start", size: 11 });
    let dPath = "";
    for (let hz = 100; hz <= 300; hz += 1) dPath += `${hz === 100 ? "M" : "L"}${x(hz).toFixed(1)},${y(pdf(hz, delta, weight)).toFixed(1)}`;
    chart.append(WK.h("path", { d: `${dPath}L${x(300)},${y(0)}L${x(100)},${y(0)}Z`, fill: "c3", "fill-opacity": 0.18, stroke: "none" }));
    chart.append(WK.h("path", { d: dPath, fill: "none", stroke: "c3", "stroke-width": 2 }));
    // the draws, as a strip of dots below the axis
    ys.forEach((d, i) => { if (d.y >= 100 && d.y <= 300) chart.append(WK.h("circle", { cx: x(d.y), cy: H - B + 26 + (i % 5) * 4, r: 1.8, fill: "c3", "fill-opacity": 0.75 })); });
    // the two candidate answers, and the band around the chosen one
    const chosen = answer === "mean" ? m : c;
    chart.append(WK.h("rect", { x: x(chosen - SIGMA), y: T, width: x(chosen + SIGMA) - x(chosen - SIGMA), height: H - B - T + 44, fill: "c4", "fill-opacity": 0.1, stroke: "c4", "stroke-dasharray": "3 3" }));
    K.line(chart, x(m), T, x(m), H - B, { stroke: "c4", "stroke-width": 2, "stroke-dasharray": "6 4" });
    const apart = Math.abs(m - c) > 1;
    K.label(chart, x(m) + (apart ? (m >= c ? 4 : -4) : 0), T - 3, `average ${m.toFixed(0)} Hz`, { size: 11, fill: "c4", weight: 600, anchor: apart ? (m >= c ? "start" : "end") : "middle" });
    if (Math.abs(m - c) > 1) {
      K.line(chart, x(c), T + 16, x(c), H - B, { stroke: "ink", "stroke-width": 1.5 });
      K.label(chart, x(c) + (m >= c ? -4 : 4), T + 13, `common way ${c.toFixed(0)} Hz`, { size: 11, fill: "ink", weight: 600, anchor: m >= c ? "end" : "start" });
    }
    chart.setAttribute("aria-label", `Density of the pitch with ways at ${modes(delta)[0]} and ${modes(delta)[1]} Hz. The average is ${m.toFixed(0)} Hz and the more common way is ${c.toFixed(0)} Hz.`);
  }

  function drawVits() {
    WK.clear(vits);
    const speak = mode === "speak";
    const box = (x, y, w, h, text, sub, kind, on) => {
      const colour = { text: "c1", learned: "c2", sampled: "c3", out: "c4", observed: "ink" }[kind];
      vits.append(WK.h("rect", { x, y, width: w, height: h, rx: 8, fill: on ? "surface" : "paper", stroke: on ? colour : "rule", "stroke-width": on ? 2.2 : 1, "stroke-dasharray": on ? null : "4 4" }));
      K.label(vits, x + w / 2, y + h / 2 - 3, text, { size: 12, weight: 600, fill: on ? "ink" : "muted" });
      K.label(vits, x + w / 2, y + h / 2 + 13, on ? sub : "not used now", { size: 10.5, fill: "muted" });
    };
    const arrow = (x1, y1, x2, y2, on) => { K.line(vits, x1, y1, x2, y2, { stroke: on ? "ink" : "rule", "stroke-width": on ? 1.8 : 1, "stroke-dasharray": on ? null : "4 4" }); if (on) vits.append(WK.h("circle", { cx: x2, cy: y2, r: 3.2, fill: "ink" })); };
    box(10, 20, 150, 52, "the text x", "observed", "text", true);
    box(190, 20, 170, 52, "text encoder", "learned: a mean and a spread", "learned", true);
    box(400, 20, 150, 52, "noise", speak ? "sampled, × noise setting" : "", "sampled", speak);
    box(10, 104, 150, 52, "lengths of the sounds", speak ? "sampled, then rounded up" : "found by aligning", speak ? "sampled" : "observed", true);
    box(400, 104, 150, 52, "flow (runs both ways)", speak ? "simple z to detailed z" : "detailed z to simple z", "learned", true);
    box(590, 104, 160, 52, "decoder", "learned: z to samples", "learned", true);
    box(590, 188, 160, 52, "the wave", speak ? "predicted" : "predicted, then compared", "out", true);
    box(10, 188, 150, 52, "the recording y", "observed", "observed", !speak);
    box(190, 188, 170, 52, "recording encoder", "learned: y to detailed z", "learned", !speak);
    arrow(160, 46, 190, 46, true); arrow(230, 72, 150, 104, true); arrow(360, 62, 400, 116, true);
    arrow(475, 72, 475, 104, speak);
    arrow(550, 130, 590, 130, speak); arrow(670, 156, 670, 188, true);
    arrow(160, 214, 190, 214, !speak); arrow(360, 205, 420, 156, !speak); arrow(360, 222, 600, 156, !speak);
    vits.setAttribute("aria-label", speak ? "Speaking: the text goes to the text encoder, which gives a mean and a spread. Noise is sampled and scaled. The flow turns the simple sample into a detailed latent z, and the decoder turns z into the wave. The recording and its encoder are not used." : "Training: the recording goes through its encoder to a detailed latent z. The decoder rebuilds the wave from z. The flow turns z into a simple one, which the text encoder's mean and spread must cover. No noise is sampled from the text side.");
    vitsLine.textContent = speak
      ? "Speaking: there is no recording. The text gives a mean and a spread for some hidden numbers z. Noise picks one z inside that spread, the flow gives it detail, and the decoder turns it into samples. Change the noise and you get another correct reading. With the noise setting at 0 the model takes the mean every time, as in the last row of the table."
      : "Training: the recording is there. An encoder squeezes it into z, and the decoder must rebuild the wave from z. The flow simplifies z, and the text encoder must learn a mean and a spread that cover it. So the model is taught to cover every way the speaker used, not to average them.";
  }

  function draw() {
    const m = mean(delta, weight);
    const c = common(delta, weight);
    const ys = draws(delta, weight, N, seed);
    const nm = countWithin(ys, m), nc = countWithin(ys, c);
    const em = expectedSquaredError(m, delta, weight), ec = expectedSquaredError(c, delta, weight);
    drawChart(ys, m, c);
    drawVits();
    const pick = answer === "mean" ? { name: "the average", v: m, e: em, n: nm, p: shareWithin(m, delta, weight) } : { name: "the more common way", v: c, e: ec, n: nc, p: shareWithin(c, delta, weight) };
    chartLine.textContent = `Answering ${pick.name}, ${pick.v.toFixed(0)} Hz: expected squared error ${K.fmtInt(pick.e)} Hz². ${pick.n} of these ${N} utterances ${pick.n === 1 ? "is" : "are"} within ${SIGMA} Hz of it (shaded); in the long run ${(100 * pick.p).toFixed(1)}% are.`;
    shown.mean.set(`${m.toFixed(0)} Hz`);
    shown.mean.hint.textContent = `squared error ${K.fmtInt(em)} Hz²`;
    shown.common.set(`${c.toFixed(0)} Hz`);
    shown.common.hint.textContent = `squared error ${K.fmtInt(ec)} Hz²`;
    shown.nearMean.set(`${nm} of ${N}`);
    shown.nearMean.hint.textContent = `${(100 * shareWithin(m, delta, weight)).toFixed(1)}% in the long run`;
    shown.nearCommon.set(`${nc} of ${N}`);
    shown.nearCommon.hint.textContent = `${(100 * shareWithin(c, delta, weight)).toFixed(1)}% in the long run`;
    if (!nowPlaying) say.say(delta === 0 ? `The two ways are the same, so the average is a normal thing to say: ${nm} of ${N} utterances are near it.` : `The average, ${m.toFixed(0)} Hz, has the smaller squared error (${K.fmtInt(em)} against ${K.fmtInt(ec)} Hz²), and ${nm} of ${N} utterances ${nm === 1 ? "is" : "are"} near it. ${nc} ${nc === 1 ? "is" : "are"} near the more common way.`);
    frame.note.textContent =
      `Table: measured. The recording is LJ Speech clip LJ020-0104 (public domain); the five renderings were made once with Piper (model en_US-ljspeech-high) and are stored with this page. ` +
      `Chart: made up. Two ways of ending a sentence, each varying by ${SIGMA} Hz from one utterance to the next; “near” means within ${SIGMA} Hz. Diagram: simplified from the VITS paper.`;
    state = { delta, weight, seed, answer, mode, mean: m, common: c, em, ec, nm, nc };
  }
  let state = {};
  draw();
  frame.root.hmsMix = {
    read: () => ({ ...state, tiles: Object.values(shown).map((t) => t.root.querySelector(".widget-stat-value").textContent), hints: Object.values(shown).map((t) => t.hint.textContent), chart: chartLine.textContent, vits: vitsLine.textContent, status: say.root.textContent, playing: nowPlaying, state: player.state }),
    stop: () => player.stop(),
  };
  return frame.root;
}
