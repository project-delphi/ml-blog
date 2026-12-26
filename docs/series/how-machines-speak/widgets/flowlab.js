// How Machines Learn to Speak — Part 8's lab: from noise to a right answer, in steps.
//
// Three hundred noise points in a plane. Each text has two right answers. A velocity field
// says, at every place and time, which way to move; the lab takes N equal steps along it.
// One step sends every point to the average of the right answers. More steps let the points
// separate and arrive. The solver is given only noise and the text, never an answer.
//
//   flowLab()

import * as K from "./speakkit.js";
import { SPREAD, TARGETS, STEPS, velocity, euler, along, noise, pair, onPath, pairVelocity, stats, targetStats, nearAnswer } from "./flowkit.js";

const START = { steps: 8, t: 1, cond: "A", seed: 7 };
const N = 300;
const CSS = `
.hms-flow{width:100%;max-width:430px;height:auto;display:block}
`;
let styled = false;
const v2 = (v) => `(${v[0].toFixed(2).replace("-", "−")}, ${v[1].toFixed(2).replace("-", "−")})`;
const f2 = (x) => x.toFixed(2).replace("-", "−");

export function flowLab() {
  const WK = window.WK;
  K.style();
  if (!styled) {
    styled = true;
    const s = document.createElement("style");
    s.textContent = CSS;
    document.head.appendChild(s);
  }
  const frame = WK.frame({ title: "Move 300 noise points towards a right answer", note: "" });
  const say = K.status();
  let { steps, t, cond, seed } = START;

  const stepsS = WK.slider({ label: "Steps from noise to the end", min: 0, max: STEPS.length - 1, step: 1, value: STEPS.indexOf(steps), fmt: (i) => `${STEPS[i]} step${STEPS[i] === 1 ? "" : "s"}`, oninput: (i) => { steps = STEPS[i]; draw(); } });
  const timeS = WK.slider({ label: "Time: 0 is noise, 1 is the end", min: 0, max: 1, step: 0.05, value: t, fmt: (v) => v.toFixed(2), oninput: (v) => { t = Math.round(v * 100) / 100; draw(); } });
  const condT = WK.toggle({ label: "The text (the condition)", value: cond, options: [{ value: "A", label: "Text A" }, { value: "B", label: "Text B" }], onchange: (v) => { cond = v; draw(); } });
  const seedF = K.numberField({ label: "Seed of the noise", value: seed, min: 1, max: 9999, step: 1, onchange: (v) => { if (Number.isFinite(v) && v >= 1) { seed = Math.floor(v); draw(); } } });
  const again = K.button("New noise", () => { seed += 1; seedF.set(seed); draw(); });
  const resetB = K.button("Reset", () => { ({ steps, t, cond, seed } = START); stepsS.set(STEPS.indexOf(steps), true); timeS.set(t, true); condT.set(cond, true); seedF.set(seed); draw(); });
  frame.controls.append(stepsS.root, timeS.root);

  const S = 430, PAD = 16;
  const px = WK.lin([-3, 3], [PAD, S - PAD]);
  const py = WK.lin([-3, 3], [S - PAD, PAD]);
  const plot = WK.svg(S, S, { class: "hms-flow" });
  const lines = WK.el("ol", { class: "hms-steps" });
  frame.body.append(K.row(K.tag("toy", "a toy in two numbers"), condT.root, seedF.root, K.row(again, resetB)), WK.el("div", { class: "hms-split", style: { gridTemplateColumns: "minmax(260px,430px) 1fr" } }, plot, lines));
  const tile = (label) => { const s = WK.stat({ label, value: "–", hint: " " }); return { root: s.root, set: s.set, hint: s.root.querySelector(".widget-note") }; };
  const shown = { near: tile("Points that end near a right answer"), mean: tile("Mean of the end points"), spread: tile("Spread of the end points, up and down"), calls: tile("Uses of the network for one output") };
  frame.stats.append(...Object.values(shown).map((x) => x.root));
  frame.root.insertBefore(say.root, frame.note);
  let state = {};

  function draw() {
    const zs = noise(N, seed);
    const paths = zs.map((z) => euler(z, steps, cond));
    const ends = paths.map((p) => p[steps]);
    const now = paths.map((p) => along(p, t));
    const target = targetStats(cond);
    const got = stats(ends);
    const near = nearAnswer(ends, cond);
    const pr = pair(seed, cond);
    const at = onPath(pr.z, pr.a, t);
    const want = pairVelocity(pr.z, pr.a);
    const best = velocity(at, t, cond);

    WK.clear(plot);
    plot.append(WK.h("rect", { x: PAD, y: PAD, width: S - 2 * PAD, height: S - 2 * PAD, fill: "paper", stroke: "rule" }));
    // the velocity field at this time, as short arrows on a grid
    for (let gx = -2.5; gx <= 2.51; gx += 0.625) for (let gy = -2.5; gy <= 2.51; gy += 0.625) {
      const v = velocity([gx, gy], Math.min(t, 0.98), cond);
      const len = Math.hypot(v[0], v[1]) || 1;
      const k = Math.min(0.26, 0.11 * len) / len;
      K.line(plot, px(gx), py(gy), px(gx + k * v[0]), py(gy + k * v[1]), { stroke: "c2", "stroke-width": 1, "stroke-opacity": 0.55 });
      plot.append(WK.h("circle", { cx: px(gx + k * v[0]), cy: py(gy + k * v[1]), r: 1.4, fill: "c2", "fill-opacity": 0.7 }));
    }
    // the right answers for this text
    TARGETS[cond].modes.forEach((mu, i) => {
      plot.append(WK.h("circle", { cx: px(mu[0]), cy: py(mu[1]), r: px(3 * SPREAD) - px(0), fill: "none", stroke: "ink", "stroke-width": 2 }));
      K.label(plot, px(mu[0]), py(mu[1]) - (px(3 * SPREAD) - px(0)) - 5, `right answer ${i + 1}`, { size: 10.5, fill: "ink", weight: 600 });
    });
    plot.append(WK.h("path", { d: `M${px(target.mean[0]) - 6},${py(target.mean[1])}h12M${px(target.mean[0])},${py(target.mean[1]) - 6}v12`, stroke: "ink", "stroke-width": 1.5, fill: "none" }));
    K.label(plot, px(target.mean[0]) + 9, py(target.mean[1]) + 4, "their average", { size: 10, anchor: "start" });
    // a few whole routes, to show the corners that the steps make
    paths.slice(0, 10).forEach((p) => plot.append(WK.h("path", { d: p.map((q, i) => `${i ? "L" : "M"}${px(q[0]).toFixed(1)},${py(q[1]).toFixed(1)}`).join(""), fill: "none", stroke: "c4", "stroke-width": 1, "stroke-opacity": 0.55 })));
    now.forEach((q) => { if (Math.abs(q[0]) <= 3 && Math.abs(q[1]) <= 3) plot.append(WK.h("circle", { cx: px(q[0]), cy: py(q[1]), r: 2.1, fill: t >= 1 ? "c4" : "c3", "fill-opacity": 0.8 })); });
    // one training pair: noise, answer, the point between them, and the velocity it teaches
    K.line(plot, px(pr.z[0]), py(pr.z[1]), px(pr.a[0]), py(pr.a[1]), { stroke: "c1", "stroke-width": 1.6, "stroke-dasharray": "5 4" });
    plot.append(WK.h("rect", { x: px(pr.z[0]) - 4, y: py(pr.z[1]) - 4, width: 8, height: 8, fill: "c3", stroke: "ink" }));
    plot.append(WK.h("circle", { cx: px(at[0]), cy: py(at[1]), r: 5, fill: "c1", stroke: "ink" }));
    K.label(plot, PAD + 6, S - PAD - 8, "dots: the 300 points now   thin lines: 10 routes   dashed: one training pair", { size: 10, anchor: "start" });
    plot.setAttribute("aria-label", `A square from −3 to 3 for ${TARGETS[cond].name}. Two rings mark the right answers at ${TARGETS[cond].modes.map(v2).join(" and ")}. With ${steps} steps, ${near} of ${N} points end inside a ring. Small arrows show the velocity field at time ${t.toFixed(2)}.`);

    WK.clear(lines);
    const li = (text) => lines.append(WK.el("li", { text }));
    li(`Start: ${N} points of noise. The solver gets the noise and the text, and no answer.`);
    li(`Move: ${steps} equal step${steps === 1 ? "" : "s"}. In each, ask for the velocity at the point's place and time, and go that way for 1/${steps} of the time. The dots show time ${t.toFixed(2)}.`);
    li(`End: ${near} of ${N} points are inside a ring. Their mean is ${v2(got.mean)}; the right answers' mean is ${v2(target.mean)}. Their spread up and down is ${f2(got.cov[2])}, against ${f2(target.cov[2])}.`);
    li(`One training pair (dashed): noise z = ${v2(pr.z)} (square), answer a = ${v2(pr.a)}. At time ${t.toFixed(2)} the point between them is (1 − t) z + t a = ${v2(at)}. This pair says “move by a − z = ${v2(want)}”.`);
    li(`Many pairs pass through that place at that time, heading for different answers. The best single reply is their average: ${v2(best)}. That is what the arrows show.`);

    shown.near.set(`${near} of ${N}`);
    shown.near.hint.textContent = steps === 1 ? "one step: all at the average" : `with ${steps} steps`;
    shown.mean.set(v2(got.mean));
    shown.mean.hint.textContent = `right answers: ${v2(target.mean)}`;
    shown.spread.set(f2(got.cov[2]));
    shown.spread.hint.textContent = `right answers: ${f2(target.cov[2])}`;
    shown.calls.set(String(steps));
    shown.calls.hint.textContent = "one for each step";
    say.say(steps === 1
      ? `One step: every point lands on the average of the right answers, ${v2(target.mean)}, and ${near} of ${N} are inside a ring.`
      : `${steps} steps: ${near} of ${N} points end inside a ring. Spread up and down ${f2(got.cov[2])}, against ${f2(target.cov[2])} for the right answers.`);
    frame.note.textContent =
      `A toy: two numbers stand for a whole mel spectrogram, and each text has two right answers, small clouds ${SPREAD} wide. “Inside a ring” means within ${(3 * SPREAD).toFixed(2)} of an answer. ` +
      "No network is trained here: for clouds of this shape the best velocity can be written as a formula, and the lab uses it. The page's checks compare that formula with an average over 400,000 simulated pairs.";
    state = { steps, t, cond, seed, near, mean: got.mean, cov: got.cov, target, pair: { ...pr, at, want, best } };
  }
  draw();
  frame.root.hmsFlow = { read: () => ({ ...state, tiles: Object.values(shown).map((x) => x.root.querySelector(".widget-stat-value").textContent), hints: Object.values(shown).map((x) => x.hint.textContent), lines: lines.textContent, status: say.root.textContent, dots: plot.querySelectorAll("circle").length }) };
  return frame.root;
}
