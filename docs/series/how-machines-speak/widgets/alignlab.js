// How Machines Learn to Speak — Part 5's lab: which sound does each frame belong to?
//
// Three sounds, a number of frames for each. The lab builds the alignment matrix, multiplies
// it by a tiny embedding matrix, and shows the rows a decoder would receive. Below it, the
// same six frames under three constructed attention patterns: clean, skipping, repeating.
//
//   alignLab()

import * as K from "./speakkit.js";
import { TOKENS, E, START, HOPS, SOFT, expand, alignment, matmul, scale, frameMs, colSums, focus, verdict } from "./alignkit.js";

const CSS = `
.hms-mats{display:flex;flex-wrap:wrap;align-items:center;gap:.5rem .9rem;margin:.3rem 0 .6rem}
.hms-mats .hms-op{font-size:1.3rem;color:var(--w-muted)}
.hms-mat{border-collapse:collapse;font-size:.8rem;font-variant-numeric:tabular-nums}
.hms-mat caption{caption-side:top;text-align:left;font-size:.74rem;font-weight:600;color:var(--w-muted);padding-bottom:.15rem;white-space:nowrap}
.hms-mat th{font-weight:600;color:var(--w-muted);padding:.12rem .4rem;text-align:right;white-space:nowrap}
.hms-mat td{border:1px solid var(--w-rule);padding:.12rem .45rem;text-align:right;min-width:2.3rem}
.hms-mat td[data-on="1"]{font-weight:700;background:color-mix(in srgb,var(--w-c1) 22%,transparent)}
.hms-mat td[data-tok="0"]{box-shadow:inset 3px 0 0 var(--w-c1)}
.hms-mat td[data-tok="1"]{box-shadow:inset 3px 0 0 var(--w-c2)}
.hms-mat td[data-tok="2"]{box-shadow:inset 3px 0 0 var(--w-c3)}
.hms-mat td[data-tok="mix"]{box-shadow:inset 3px 0 0 var(--w-c4)}
`;
let styled = false;
const two = (v) => (Math.abs(v - Math.round(v)) < 1e-9 ? String(Math.round(v)) : v.toFixed(2));

function matrix(WK, caption, colHead, rowHead, rows, mark) {
  const t = WK.el("table", { class: "hms-mat" }, WK.el("caption", { text: caption }));
  t.append(WK.el("tr", {}, WK.el("th", {}), ...colHead.map((c) => WK.el("th", { scope: "col", text: c }))));
  rows.forEach((row, i) => t.append(WK.el("tr", {}, WK.el("th", { scope: "row", text: rowHead[i] }), ...row.map((v, j) => { const td = WK.el("td", { text: two(v) }); mark(td, v, i, j); return td; }))));
  return t;
}

export function alignLab() {
  const WK = window.WK;
  K.style();
  if (!styled) {
    styled = true;
    const s = document.createElement("style");
    s.textContent = CSS;
    document.head.appendChild(s);
  }
  const frame = WK.frame({ title: "Three sounds, a number of frames for each", note: "" });
  const say = K.status();
  let d = [...START];
  let alpha = 1;
  let hop = "toy";
  let pattern = "clean";

  // ------------------------------------------------------------------ controls
  const sliders = TOKENS.map((tok, i) => WK.slider({ label: `Frames for “${tok}”`, min: 0, max: 6, step: 1, value: d[i], fmt: (v) => `${v} frame${v === 1 ? "" : "s"}`, oninput: (v) => { d[i] = v; draw(); } }));
  const alphaS = WK.slider({ label: "Speed: every length is multiplied by", min: 0.5, max: 2, step: 0.1, value: alpha, fmt: (v) => `× ${v.toFixed(1)}`, oninput: (v) => { alpha = Math.round(v * 10) / 10; draw(); } });
  const hopT = WK.toggle({ label: "One frame stands for", value: hop, options: [{ value: "toy", label: "10 ms (toy case)" }, { value: "lj", label: "11.6 ms (LJ Speech)" }], onchange: (v) => { hop = v; draw(); } });
  const softT = WK.toggle({ label: "Attention pattern (constructed)", value: pattern, options: [{ value: "clean", label: "Clean" }, { value: "skip", label: "Skips a sound" }, { value: "repeat", label: "Repeats a sound" }], onchange: (v) => { pattern = v; draw(); } });
  const resetB = K.button("Reset", () => {
    d = [...START]; alpha = 1; hop = "toy"; pattern = "clean";
    sliders.forEach((s, i) => s.set(d[i], true)); alphaS.set(1, true); hopT.set(hop, true); softT.set(pattern, true);
    draw();
  });
  frame.controls.append(...sliders.map((s) => s.root), alphaS.root);

  const hard = WK.el("div", { class: "hms-mats" });
  const hardLine = WK.el("p", { class: "widget-note", role: "status", "aria-live": "polite" });
  const soft = WK.el("div", { class: "hms-mats" });
  const softLine = WK.el("p", { class: "widget-note", role: "status", "aria-live": "polite" });
  frame.body.append(
    K.sub("With durations: each frame belongs to one sound"), K.row(K.tag("toy", "constructed numbers"), hopT.root, resetB), WK.el("div", { class: "hms-scroll" }, hard), hardLine,
    K.sub("With attention: each frame is a blend of the sounds"), K.row(K.tag("toy", "constructed numbers"), softT.root), WK.el("div", { class: "hms-scroll" }, soft), softLine,
  );
  const tile = (label) => { const s = WK.stat({ label, value: "–", hint: " " }); return { root: s.root, set: s.set, hint: s.root.querySelector(".widget-note") }; };
  const shown = { frames: tile("Frames"), ms: tile("Length of the sound"), shape: tile("Alignment matrix"), soft: tile("What the attention says") };
  frame.stats.append(...Object.values(shown).map((t) => t.root));
  frame.root.insertBefore(say.root, frame.note);

  function draw() {
    const eff = scale(d, alpha);
    const who = expand(eff);
    const L = who.length;
    const step = frameMs(HOPS[hop]);
    const A = alignment(eff);
    const H = L ? matmul(A, E) : [];
    const times = who.map((_, i) => `frame ${i + 1} · ${(i * step).toFixed(hop === "toy" ? 0 : 1)} ms`);

    WK.clear(hard);
    if (L) {
      hard.append(
        matrix(WK, `Alignment A: ${L} × ${TOKENS.length}`, TOKENS, times, A, (td, v, i, j) => { td.dataset.on = String(v); if (v) td.dataset.tok = String(j); }),
        WK.el("span", { class: "hms-op", text: "×" }),
        matrix(WK, `Sounds E: ${TOKENS.length} × 2`, ["e₁", "e₂"], TOKENS, E, (td, v, i) => { td.dataset.tok = String(i); }),
        WK.el("span", { class: "hms-op", text: "=" }),
        matrix(WK, `Rows for the decoder: ${L} × 2`, ["h₁", "h₂"], who.map((w, i) => `frame ${i + 1} · ${TOKENS[w]}`), H, (td, v, i) => { td.dataset.tok = String(who[i]); }),
      );
    } else hard.append(WK.el("p", { text: "Every length is 0, so there are no frames and nothing to say." }));
    const gone = TOKENS.filter((_, i) => eff[i] === 0);
    hardLine.textContent =
      `${alpha === 1 ? "" : `Lengths ${d.join(", ")} × ${alpha.toFixed(1)}, rounded: ${eff.join(", ")}. `}${eff.join(" + ")} = ${L} frame${L === 1 ? "" : "s"}; ${L} × ${step.toFixed(hop === "toy" ? 0 : 2)} ms = ${(L * step).toFixed(hop === "toy" ? 0 : 1)} ms.` +
      (gone.length ? ` “${gone.join("” and “")}” has no frame: it is never spoken.` : "");

    const S = SOFT[pattern];
    const f = focus(S);
    const v = verdict(f);
    const sums = colSums(S);
    const softTimes = S.map((_, i) => `frame ${i + 1}`);
    WK.clear(soft);
    soft.append(
      matrix(WK, "Attention: 6 × 3, each row sums to 1", TOKENS, softTimes, S, (td, val, i, j) => { td.style.background = `color-mix(in srgb, var(--w-c1) ${Math.round(val * 45)}%, transparent)`; if (j === f[i]) td.style.fontWeight = "700"; }),
      WK.el("span", { class: "hms-op", text: "×" }),
      matrix(WK, "Sounds E: 3 × 2", ["e₁", "e₂"], TOKENS, E, (td, val, i) => { td.dataset.tok = String(i); }),
      WK.el("span", { class: "hms-op", text: "=" }),
      matrix(WK, "Rows for the decoder: 6 × 2", ["h₁", "h₂"], f.map((w, i) => `frame ${i + 1} · mostly ${TOKENS[w]}`), matmul(S, E), (td) => { td.dataset.tok = "mix"; }),
    );
    const heardAs = v.said.map((i) => TOKENS[i]).join(" · ");
    softLine.textContent =
      `Strongest sound in each frame: ${f.map((i) => TOKENS[i]).join(" ")}. Attention given to each sound, added over the frames: ${TOKENS.map((t, i) => `${t} ${sums[i].toFixed(1)}`).join(", ")}. ` +
      (v.ok ? "Every sound is reached, in order." : v.back ? `The focus goes back: the listener hears ${heardAs}.` : `“${v.skipped.map((i) => TOKENS[i]).join("”, “")}” is never the strongest: the listener hears ${heardAs}.`);

    shown.frames.set(String(L));
    shown.frames.hint.textContent = `${eff.join(" + ")}`;
    shown.ms.set(`${(L * step).toFixed(hop === "toy" ? 0 : 1)} ms`);
    shown.ms.hint.textContent = `${step.toFixed(hop === "toy" ? 0 : 2)} ms a frame`;
    shown.shape.set(`${L} × ${TOKENS.length}`);
    shown.shape.hint.textContent = "frames × sounds";
    shown.soft.set(v.ok ? "m · a · s" : heardAs);
    shown.soft.hint.textContent = v.ok ? "in order, nothing missing" : v.back ? "a sound is said twice" : "a sound is missing";
    say.say(`Durations ${eff.join(", ")} make ${L} frames, ${(L * step).toFixed(hop === "toy" ? 0 : 1)} ms. The ${pattern === "clean" ? "clean" : pattern === "skip" ? "skipping" : "repeating"} attention pattern reads as ${heardAs}.`);
    frame.note.textContent = "All numbers here are constructed for this page. Each sound has two numbers; a real model learns a few hundred for each, and the alignment has hundreds of rows. The attention patterns were written by hand to show two known failures.";
    state = { d: [...d], alpha, eff, hop, L, ms: L * step, who, H, pattern, focus: f, ok: v.ok };
  }
  let state = {};
  draw();
  frame.root.hmsAlign = { read: () => ({ ...state, tiles: Object.values(shown).map((t) => t.root.querySelector(".widget-stat-value").textContent), hard: hardLine.textContent, soft: softLine.textContent, status: say.root.textContent }) };
  return frame.root;
}
