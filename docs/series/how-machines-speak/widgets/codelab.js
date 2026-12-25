// How Machines Learn to Speak — Part 7's lab: speech as whole numbers.
//
// Three parts. A point in a plane is coded by the nearest entry of one codebook, and what is
// left over by a second (residual vector quantisation). A calculator turns frames, codebooks
// and entries into bits a second. And one prediction of the next code is scored: three
// scores, their probabilities, the loss against the true code, and the temperature.
//
//   codeLab()

import * as K from "./speakkit.js";
import { BOOKS, START_Z, START_LOGITS, CONTEXT, PCM_RATE, PRESETS, rvq, bitrate, bitsPerCode, softmax, crossEntropy, sampleCounts, gridErrors } from "./codekit.js";

const START = { stages: 2, fps: 12.5, books: 16, entries: 2048, tau: 1, truth: 0, seed: 7 };
const FPS = [12.5, 25, 50, 75];
const CSS = `
.hms-plane{width:100%;max-width:360px;height:auto;display:block;touch-action:none;cursor:crosshair}
.hms-bars{display:grid;grid-template-columns:auto 1fr auto;gap:.3rem .6rem;align-items:center;font-size:.86rem;font-variant-numeric:tabular-nums;margin:.4rem 0}
.hms-bars .hms-bar{height:1.1rem;background:var(--w-surface);border:1px solid var(--w-rule);border-radius:4px;overflow:hidden}
.hms-bars .hms-bar span{display:block;height:100%;background:var(--w-c5)}
.hms-bars .hms-bar[data-true="true"] span{background:var(--w-c4)}
.hms-strip{display:flex;flex-wrap:wrap;gap:.3rem;align-items:center;font-size:.86rem;margin:.3rem 0}
.hms-strip b{display:inline-block;min-width:1.9rem;text-align:center;border:1px solid var(--w-rule);border-radius:5px;padding:.1rem .3rem;background:var(--w-surface)}
.hms-strip b[data-next="true"]{border:2px dashed var(--w-c4);background:var(--w-paper)}
`;
let styled = false;
const v2 = (v) => `(${v[0].toFixed(2).replace("-", "−")}, ${v[1].toFixed(2).replace("-", "−")})`;
// A bit rate can end in a half: 12.5 frames × 15 codebooks × 11 bits is 2,062.5.
const fmtRate = (r) => K.fmtNum(r, r % 1 ? 1 : 0);

export function codeLab() {
  const WK = window.WK;
  K.style();
  if (!styled) {
    styled = true;
    const s = document.createElement("style");
    s.textContent = CSS;
    document.head.appendChild(s);
  }
  const frame = WK.frame({ title: "From a point to codes, and from codes to a prediction", note: "" });
  const say = K.status();
  let z = [...START_Z];
  let logits = [...START_LOGITS];
  let { stages, fps, books, entries, tau, truth, seed } = START;
  const grid = gridErrors();

  // ------------------------------------------------------------------ part 1: two codebooks
  const zx = WK.slider({ label: "The point, across", min: -1, max: 1, step: 0.05, value: z[0], fmt: (v) => v.toFixed(2).replace("-", "−"), oninput: (v) => { z[0] = Math.round(v * 100) / 100; draw(); } });
  const zy = WK.slider({ label: "The point, up", min: -1, max: 1, step: 0.05, value: z[1], fmt: (v) => v.toFixed(2).replace("-", "−"), oninput: (v) => { z[1] = Math.round(v * 100) / 100; draw(); } });
  const stagesT = WK.toggle({ label: "Codebooks used", value: String(stages), options: [{ value: "1", label: "One" }, { value: "2", label: "Two" }], onchange: (v) => { stages = Number(v); draw(); } });
  frame.controls.append(zx.root, zy.root);
  const S = 360, PAD = 22;
  const px = WK.lin([-1, 1], [PAD, S - PAD]);
  const py = WK.lin([-1, 1], [S - PAD, PAD]);
  const plane = WK.svg(S, S, { class: "hms-plane" });
  const steps = WK.el("ol", { class: "hms-steps" });
  const moveTo = (ev) => {
    const r = plane.getBoundingClientRect();
    const x = K.clamp(px.invert(((ev.clientX - r.left) / r.width) * S), -1, 1);
    const y = K.clamp(py.invert(((ev.clientY - r.top) / r.height) * S), -1, 1);
    z = [Math.round(x * 20) / 20, Math.round(y * 20) / 20];
    zx.set(z[0], true); zy.set(z[1], true);
    draw();
  };
  plane.addEventListener("pointerdown", (ev) => { plane.setPointerCapture(ev.pointerId); moveTo(ev); });
  plane.addEventListener("pointermove", (ev) => { if (ev.buttons) moveTo(ev); });
  frame.body.append(K.sub("One frame of sound, as a point: which codes stand for it?"), K.row(K.tag("toy", "constructed numbers"), stagesT.root), WK.el("div", { class: "hms-split" }, plane, steps));

  // ------------------------------------------------------------------ part 2: bits a second
  const fpsS = WK.slider({ label: "Frames a second", min: 0, max: FPS.length - 1, step: 1, value: FPS.indexOf(fps), fmt: (i) => String(FPS[i]), oninput: (i) => { fps = FPS[i]; draw(); } });
  const booksS = WK.slider({ label: "Codebooks for each frame", min: 1, max: 32, step: 1, value: books, fmt: (v) => String(v), oninput: (v) => { books = v; draw(); } });
  const entriesT = WK.toggle({ label: "Entries in a codebook", value: String(entries), options: [{ value: "1024", label: "1,024 (10 bits)" }, { value: "2048", label: "2,048 (11 bits)" }], onchange: (v) => { entries = Number(v); draw(); } });
  const preset = (key) => K.button(PRESETS[key].name, () => { ({ fps, books, entries } = PRESETS[key]); fpsS.set(FPS.indexOf(fps), true); booksS.set(books, true); entriesT.set(String(entries), true); draw(); });
  const rateLine = WK.el("p", { class: "widget-note", role: "status", "aria-live": "polite" });
  frame.body.append(K.sub("How many bits a second is that?"), K.row(K.tag("sourced", "settings from the papers"), preset("qwen"), preset("encodec")), WK.el("div", { class: "widget-controls" }, fpsS.root, booksS.root, entriesT.root), rateLine);

  // ------------------------------------------------------------------ part 3: one prediction
  const logitS = logits.map((l, i) => WK.slider({ label: `Score for code ${i}`, min: -2, max: 4, step: 0.1, value: l, fmt: (v) => v.toFixed(1).replace("-", "−"), oninput: (v) => { logits[i] = Math.round(v * 10) / 10; draw(); } }));
  const tauS = WK.slider({ label: "Temperature", min: 0.2, max: 2, step: 0.1, value: tau, fmt: (v) => v.toFixed(1), oninput: (v) => { tau = Math.round(v * 10) / 10; draw(); } });
  const truthT = WK.toggle({ label: "The code that really came next", value: String(truth), options: [0, 1, 2].map((k) => ({ value: String(k), label: `Code ${k}` })), onchange: (v) => { truth = Number(v); draw(); } });
  const seedF = K.numberField({ label: "Seed of the 100 draws", value: seed, min: 1, max: 9999, step: 1, onchange: (v) => { if (Number.isFinite(v) && v >= 1) { seed = Math.floor(v); draw(); } } });
  const again = K.button("Draw again", () => { seed += 1; seedF.set(seed); draw(); });
  const resetB = K.button("Reset", () => {
    z = [...START_Z]; logits = [...START_LOGITS];
    ({ stages, fps, books, entries, tau, truth, seed } = START);
    zx.set(z[0], true); zy.set(z[1], true); stagesT.set(String(stages), true); fpsS.set(FPS.indexOf(fps), true); booksS.set(books, true); entriesT.set(String(entries), true);
    logitS.forEach((s, i) => s.set(logits[i], true)); tauS.set(tau, true); truthT.set(String(truth), true); seedF.set(seed);
    draw();
  });
  const strip = WK.el("div", { class: "hms-strip" });
  const bars = WK.el("div", { class: "hms-bars" });
  const lossLine = WK.el("p", { class: "widget-note", role: "status", "aria-live": "polite" });
  frame.body.append(K.sub("One prediction: which code comes next?"), K.row(K.tag("toy", "constructed numbers"), truthT.root, seedF.root, K.row(again, resetB)), strip, WK.el("div", { class: "widget-controls" }, ...logitS.map((s) => s.root), tauS.root), bars, lossLine);

  const tile = (label) => { const s = WK.stat({ label, value: "–", hint: " " }); return { root: s.root, set: s.set, hint: s.root.querySelector(".widget-note") }; };
  const shown = { codes: tile("Codes for this frame"), error: tile("Distance from the point"), rate: tile("Bits a second"), loss: tile("Loss of the prediction") };
  frame.stats.append(...Object.values(shown).map((t) => t.root));
  frame.root.insertBefore(say.root, frame.note);

  function drawPlane(q, one) {
    WK.clear(plane);
    plane.append(WK.h("rect", { x: PAD, y: PAD, width: S - 2 * PAD, height: S - 2 * PAD, fill: "paper", stroke: "rule" }));
    K.line(plane, px(0), PAD, px(0), S - PAD, { stroke: "rule" });
    K.line(plane, PAD, py(0), S - PAD, py(0), { stroke: "rule" });
    [-1, 0, 1].forEach((t) => { K.label(plane, px(t), S - 6, String(t).replace("-", "−"), { size: 10 }); K.label(plane, 8, py(t) + 3, String(t).replace("-", "−"), { size: 10 }); });
    const first = q.steps[0];
    BOOKS[0].forEach((e, i) => {
      const on = i === first.index;
      plane.append(WK.h("rect", { x: px(e[0]) - 7, y: py(e[1]) - 7, width: 14, height: 14, fill: on ? "c5" : "paper", stroke: "c5", "stroke-width": 2 }));
      K.label(plane, px(e[0]), py(e[1]) - 11, `code ${i}`, { size: 10.5, fill: on ? "ink" : "muted", weight: on ? 700 : null });
    });
    K.line(plane, px(z[0]), py(z[1]), px(first.entry[0]), py(first.entry[1]), { stroke: "c5", "stroke-width": 1.5, "stroke-dasharray": "4 3" });
    if (stages === 2) {
      const second = q.steps[1];
      BOOKS[1].forEach((e, i) => {
        const at = [first.entry[0] + e[0], first.entry[1] + e[1]];
        const on = i === second.index;
        plane.append(WK.h("path", { d: `M${px(at[0])},${py(at[1]) - 6}l6,6l-6,6l-6,-6Z`, fill: on ? "c2" : "paper", stroke: "c2", "stroke-width": 1.6 }));
        if (on) K.label(plane, px(at[0]) + 9, py(at[1]) + 14, `+ code ${i}`, { size: 10.5, fill: "ink", weight: 700, anchor: "start" });
      });
    }
    plane.append(WK.h("circle", { cx: px(q.recon[0]), cy: py(q.recon[1]), r: 8, fill: "none", stroke: "c4", "stroke-width": 2.5 }));
    plane.append(WK.h("circle", { cx: px(z[0]), cy: py(z[1]), r: 5, fill: "c3", stroke: "ink", "stroke-width": 1 }));
    plane.setAttribute("aria-label", `A square from −1 to 1. The point is at ${v2(z)}. Codebook 1 has four entries, drawn as squares; the nearest is code ${first.index}. ${stages === 2 ? `Codebook 2 adds one of four small corrections, drawn as diamonds; the nearest is code ${q.steps[1].index}. ` : ""}The rebuilt point, a ring, is at ${v2(q.recon)}, ${q.error.toFixed(2)} away. With one codebook it would be ${one.error.toFixed(2)} away.`);
  }

  function draw() {
    const q = rvq(z, stages);
    const one = rvq(z, 1);
    const two = rvq(z, 2);
    drawPlane(q, one);
    WK.clear(steps);
    const li = (t) => steps.append(WK.el("li", { text: t }));
    li(`The point (filled dot): ${v2(z)}.`);
    li(`Nearest entry of codebook 1 (squares): code ${one.codes[0]}, at ${v2(one.steps[0].entry)}.`);
    li(`What is left over: ${v2(z)} − ${v2(one.steps[0].entry)} = ${v2(one.steps[0].residual)}, a distance of ${one.error.toFixed(2)}.`);
    if (stages === 2) {
      li(`Nearest entry of codebook 2 (diamonds) to what is left: code ${two.codes[1]}, at ${v2(two.steps[1].entry)}.`);
      li(`Rebuilt (ring): ${v2(one.steps[0].entry)} + ${v2(two.steps[1].entry)} = ${v2(two.recon)}, a distance of ${two.error.toFixed(2)} from the point.`);
      li(two.error > one.error + 1e-9
        ? `Here the second code makes things worse (${one.error.toFixed(2)} to ${two.error.toFixed(2)}): what was left was already smaller than every entry of codebook 2. Over the whole square it helps: the average distance falls from ${grid.one.toFixed(2)} to ${grid.two.toFixed(2)}.`
        : `Stored for this frame: the two whole numbers ${two.codes.join(" and ")}. Each takes 2 bits, since a codebook has 4 entries.`);
    } else li(`Stored for this frame: the whole number ${one.codes[0]}, in 2 bits. Rebuilt (ring): the entry itself.`);

    const bits = bitsPerCode(entries);
    const rate = bitrate(fps, books, entries);
    rateLine.textContent = `${fps} frames × ${books} codebook${books === 1 ? "" : "s"} × ${bits} bits = ${fmtRate(rate)} bits a second. Plain 16-bit samples at 24,000 a second take ${K.fmtInt(PCM_RATE)}: ${(PCM_RATE / rate).toFixed(rate > 38400 ? 1 : 0)} times as many. One second of speech becomes a grid of ${fps} × ${books} = ${K.fmtNum(fps * books, fps * books % 1 ? 1 : 0)} whole numbers.`;

    const p = softmax(logits, tau);
    const p1 = softmax(logits, 1);
    const loss = crossEntropy(p1, truth);
    const counts = sampleCounts(p, 100, seed);
    WK.clear(strip);
    strip.append(WK.el("span", { text: "True codes so far:" }), ...CONTEXT.map((c) => WK.el("b", { text: String(c) })), WK.el("span", { text: "next:" }), WK.el("b", { "data-next": "true", text: "?" }), WK.el("span", { text: `(it was ${truth})` }));
    WK.clear(bars);
    p.forEach((v, i) => bars.append(
      WK.el("span", { text: `code ${i}${i === truth ? " (true)" : ""}` }),
      WK.el("div", { class: "hms-bar", "data-true": String(i === truth), role: "img", "aria-label": `Code ${i}: probability ${v.toFixed(3)}` }, WK.el("span", { style: { width: `${(100 * v).toFixed(1)}%` } })),
      WK.el("span", { text: `${v.toFixed(3)}   drawn ${counts[i]} of 100` }),
    ));
    lossLine.textContent =
      `At temperature 1 the model gives the true code, ${truth}, probability ${p1[truth].toFixed(3)}. Loss = −ln(${p1[truth].toFixed(3)}) = ${loss.toFixed(3)}. ` +
      (Math.abs(tau - 1) < 1e-9 ? "The bars show the same probabilities." : `The bars show temperature ${tau.toFixed(1)}: every score is divided by it before the probabilities are worked out, which ${tau < 1 ? "sharpens" : "flattens"} them. Temperature changes what is drawn, not the loss the model was trained on.`);

    shown.codes.set(q.codes.join(", "));
    shown.codes.hint.textContent = `${stages} codebook${stages === 1 ? "" : "s"} of 4: ${2 * stages} bits`;
    shown.error.set(q.error.toFixed(2));
    shown.error.hint.textContent = stages === 2 ? `${one.error.toFixed(2)} with one codebook` : `${two.error.toFixed(2)} with two codebooks`;
    shown.rate.set(fmtRate(rate));
    shown.rate.hint.textContent = `${fps} × ${books} × ${bits}`;
    shown.loss.set(loss.toFixed(3));
    shown.loss.hint.textContent = `−ln(${p1[truth].toFixed(3)})`;
    say.say(`The point ${v2(z)} is stored as ${q.codes.length === 1 ? "code" : "codes"} ${q.codes.join(" and ")} and rebuilt ${q.error.toFixed(2)} away. ${fmtRate(rate)} bits a second. The prediction gives the true code probability ${p1[truth].toFixed(3)}: loss ${loss.toFixed(3)}.`);
    frame.note.textContent =
      "The codebooks, the scores and the true codes are constructed for this page. A real codec learns its codebooks, and each entry has hundreds of numbers, not two. The frame rates, codebook counts and codebook sizes of the two presets are the papers' own; the bit rate of the Qwen3-TTS tokenizer is worked out from them, not printed by its authors.";
    state = { z: [...z], stages, codes: q.codes, error: q.error, oneError: one.error, fps, books, entries, rate, logits: [...logits], tau, truth, seed, p, loss, counts };
  }
  let state = {};
  draw();
  frame.root.hmsCode = { read: () => ({ ...state, tiles: Object.values(shown).map((t) => t.root.querySelector(".widget-stat-value").textContent), steps: steps.textContent, rateLine: rateLine.textContent, lossLine: lossLine.textContent, status: say.root.textContent }) };
  return frame.root;
}
