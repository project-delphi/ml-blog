// How Machines Learn to Speak — Part 4's lab: build one word from recorded pieces.
//
// The clip says "master" twice. Each is cut into ma | s | ter. Pick one recording for
// each piece: eight paths. A slider sets what a join costs; the lab shows the cheapest
// path, how a search finds it without trying all eight, and plays any path from the
// real cuts.
//
//   unitLab({wav: await FileAttachment("…/LJ020-0104.wav").url()})

import * as K from "./speakkit.js";
import { UNITS, NAMES, WHERE, TARGET, JOIN, MEASURED, allPaths, cost, cheapest, viterbi, greedy, joins, concatenate } from "./unitkit.js";

const START = { w: 0.5, path: "AAA", fade: 0 };
const CSS = `
.hms-lattice{width:100%;height:auto;display:block;max-width:760px}
.hms-lattice .hms-node{cursor:pointer}
.hms-paths tr[data-mine="true"] th,.hms-paths tr[data-mine="true"] td{background:var(--w-surface)}
.hms-paths td.hms-flag{white-space:normal;text-align:left;min-width:8rem}
.hms-dp{border-collapse:collapse;font-size:.86rem;font-variant-numeric:tabular-nums;margin:.3rem 0}
.hms-dp th,.hms-dp td{border:1px solid var(--w-rule);padding:.3rem .6rem;text-align:left}
.hms-dp th{color:var(--w-muted);font-weight:600}
.hms-dp td[data-on="true"]{outline:2px solid var(--w-c4);outline-offset:-2px;font-weight:700}
.hms-sum{font-size:.88rem;font-variant-numeric:tabular-nums;margin:.2rem 0 .4rem}
`;
let styled = false;
const spell = (path) => path.split("").join(" · ");
const f1 = (v) => (Math.abs(v - Math.round(v)) < 1e-9 ? String(Math.round(v)) : v.toFixed(2).replace(/0$/, ""));

export function unitLab({ wav } = {}) {
  const WK = window.WK;
  K.style();
  if (!styled) {
    styled = true;
    const s = document.createElement("style");
    s.textContent = CSS;
    document.head.appendChild(s);
  }
  const frame = WK.frame({ title: "Build “master” from recorded pieces", note: "" });
  const say = K.status();
  let w = START.w;
  let path = START.path;
  let fade = START.fade;
  let rec = null;
  let nowPlaying = null;
  const buttons = new Map();

  // ------------------------------------------------------------------ controls
  const wS = WK.slider({ label: "What changing recording costs: the join weight w", min: 0, max: 3, step: 0.05, value: w, fmt: (v) => v.toFixed(2), oninput: (v) => { w = v; draw(); } });
  const fadeT = WK.toggle({ label: "Where two recordings meet", value: String(fade), options: [{ value: "0", label: "Cut" }, { value: "5", label: "Cross-fade over 5 ms" }], onchange: (v) => { fade = Number(v); player.stop(); draw(); } });
  const pick = UNITS.map((u, i) =>
    WK.toggle({
      label: `“${u}” from`,
      value: path[i],
      options: NAMES.map((k) => ({ value: k, label: `${k}: the ${WHERE[k]}` })),
      onchange: (v) => { path = path.slice(0, i) + v + path.slice(i + 1); player.stop(); draw(); },
    }),
  );
  const setPath = (p) => { path = p; pick.forEach((t, i) => t.set(p[i], true)); player.stop(); draw(); };
  frame.controls.append(wS.root, fadeT.root);

  // ------------------------------------------------------------------ sound
  const player = K.player({ onState: (s) => { if (s === "ended" || s === "stopped") playing(null); } });
  function playing(id) {
    nowPlaying = id;
    buttons.forEach((b, key) => { b.textContent = key === id ? "Stop" : b.dataset.idle; b.setAttribute("aria-pressed", String(key === id)); });
  }
  async function toggle(id, p) {
    if (nowPlaying === id) { player.stop(); return; }
    try {
      if (!rec) rec = await K.loadWav(wav);
      const out = concatenate(rec.float, rec.fs, p, fade).samples;
      await player.play(out, rec.fs, 0, out.length);
      playing(id);
      say.say(`Playing ${spell(p)}: ${(out.length / rec.fs).toFixed(3)} s, ${joins(p) === 0 ? "one unbroken stretch of the recording" : `${joins(p)} join${joins(p) > 1 ? "s" : ""}, ${fade ? "cross-faded over 5 ms" : "cut with no smoothing"}`}.`);
    } catch (err) {
      say.fail(`The sound could not start: ${err.message}. The costs do not need it.`);
    }
  }
  const playBtn = (id, idle, p, label) => {
    const b = K.button(idle, () => toggle(id, p()), { label, pressed: false });
    b.dataset.idle = idle;
    b.style.minWidth = `${idle.length + 2}ch`; // the label changes to "Stop": keep the row still
    buttons.set(id, b);
    return b;
  };
  const playMine = playBtn("mine", "Play your path", () => path, "Play your path");
  const playBest = playBtn("best", "Play the cheapest path", () => cheapest(w)[0].path, "Play the cheapest path");
  const takeBest = K.button("Take the cheapest path", () => setPath(cheapest(w)[0].path));
  const resetB = K.button("Reset", () => { w = START.w; fade = START.fade; wS.set(w, true); fadeT.set(String(fade), true); setPath(START.path); });

  // ------------------------------------------------------------------ the picture
  const W = 760, H = 250, X = [150, 380, 610], Y = { A: 70, B: 185 }, BW = 150, BH = 62;
  const svg = WK.svg(W, H, { class: "hms-lattice" });
  const sumLine = WK.el("p", { class: "hms-sum" });
  const heard = WK.el("p", { class: "widget-note" });
  frame.body.append(K.sub("Two recordings, three pieces each"), svg, K.row(...pick.map((t) => t.root)), sumLine, K.row(playMine, playBest, takeBest, resetB), heard);

  const tbl = K.table({ caption: "", head: ["Path", "Target costs", "Join costs", "Total", "", "Listen"], left: [0, 4] });
  tbl.root.querySelector("table").classList.add("hms-paths");
  const dp = WK.el("table", { class: "hms-dp" });
  const dpLine = WK.el("p", { class: "hms-sum" });
  frame.body.append(K.sub("All eight paths"), tbl.root, K.sub("The search, piece by piece: cheapest total so far"), WK.el("div", { class: "hms-scroll" }, dp), dpLine);

  const tile = (label) => {
    const s = WK.stat({ label, value: "–", hint: " " });
    return { root: s.root, set: s.set, hint: s.root.querySelector(".widget-note") };
  };
  const shown = { best: tile("Cheapest path"), mine: tile("Your path"), greedy: tile("One piece at a time"), joins: tile("Joins in the cheapest path") };
  frame.stats.append(...Object.values(shown).map((t) => t.root));
  frame.root.insertBefore(say.root, frame.note);

  function picture(best) {
    WK.clear(svg);
    svg.setAttribute("aria-label", `Two rows of three pieces. Your path is ${spell(path)}; the cheapest path is ${best.map((b) => spell(b.path)).join(" or ")}.`);
    NAMES.forEach((k) => {
      K.label(svg, 34, Y[k] + 2, k, { size: 18, weight: 700, fill: "ink" });
      K.label(svg, 34, Y[k] + 18, k === "A" ? "first" : "second", { size: 11, fill: "muted" });
    });
    UNITS.forEach((u, i) => K.label(svg, X[i], 20, `piece ${i + 1}: “${u}”`, { size: 12, weight: 600, fill: "ink" }));
    // joins: four between each pair of columns
    for (let i = 0; i < 2; i++) {
      for (const a of NAMES) for (const b of NAMES) {
        const mine = path[i] === a && path[i + 1] === b;
        const onBest = best.some((p) => p.path[i] === a && p.path[i + 1] === b);
        const x1 = X[i] + BW / 2, x2 = X[i + 1] - BW / 2;
        if (onBest) K.line(svg, x1, Y[a], x2, Y[b], { stroke: "c4", "stroke-width": 7, "stroke-dasharray": "2 5", "stroke-linecap": "round" });
        K.line(svg, x1, Y[a], x2, Y[b], { stroke: mine ? "ink" : "rule", "stroke-width": mine ? 2.5 : 1.2 });
        if (a !== b) {
          const t = a === "A" ? 0.3 : 0.7;
          K.label(svg, x1 + (x2 - x1) * t, Y[a] + (Y[b] - Y[a]) * t + (a === "A" ? -6 : 16), `${f1(w)} × ${JOIN[i]} = ${f1(w * JOIN[i])}`, { size: 11, fill: mine ? "ink" : "muted" });
        } else if (i === 0) K.label(svg, (x1 + x2) / 2, Y[a] + (a === "A" ? -8 : 18), "neighbours: 0", { size: 11, fill: mine ? "ink" : "muted" });
      }
    }
    UNITS.forEach((u, i) => NAMES.forEach((k) => {
      const mine = path[i] === k;
      const m = MEASURED[k][i];
      const g = WK.h("g", { class: "hms-node" });
      g.append(WK.h("rect", { x: X[i] - BW / 2, y: Y[k] - BH / 2, width: BW, height: BH, rx: 8, fill: mine ? "surface" : "paper", stroke: mine ? "ink" : "rule", "stroke-width": mine ? 2.5 : 1.2 }));
      svg.append(g);
      K.label(g, X[i], Y[k] - 10, `${mine ? "✓ " : ""}“${u}” ${k}   target cost ${TARGET[k][i]}`, { size: 12, weight: 600, fill: "ink" });
      K.label(g, X[i], Y[k] + 10, `${m.ms} ms, ${m.pitch ? `${m.pitch} Hz` : "no pitch"}`, { size: 11, fill: "muted" });
      g.addEventListener("click", () => { pick[i].set(k, true); path = path.slice(0, i) + k + path.slice(i + 1); player.stop(); draw(); });
    }));
    K.label(svg, W - 8, H - 8, "solid dark: your path     dotted wide: the cheapest", { anchor: "end", size: 11, fill: "muted" });
  }

  function draw() {
    const best = cheapest(w);
    const mine = cost(path, w);
    const v = viterbi(w);
    const g = greedy(w);
    const gc = cost(g, w);
    picture(best);

    const terms = path.split("").map((k, i) => TARGET[k][i]);
    const jt = [0, 1].filter((i) => path[i] !== path[i + 1]).map((i) => `${f1(w)} × ${JOIN[i]}`);
    sumLine.textContent = `Your path ${spell(path)}: ${terms.join(" + ")}${jt.length ? " + " + jt.join(" + ") : ""} = ${f1(mine.total)}.`;
    const a = MEASURED[path[0]][0], c = MEASURED[path[2]][2];
    heard.textContent = joins(path) === 0
      ? `Measured: this path is one unbroken stretch of the recording, ${MEASURED[path[0]].reduce((s, m) => s + m.ms, 0)} ms long. Its pitch runs from ${a.pitch} Hz on “ma” to ${c.pitch} Hz on “ter”.`
      : `Measured: the pitch goes from ${a.pitch} Hz on “ma” to ${c.pitch} Hz on “ter”, and the level from ${a.db.toFixed(1)} dB to ${c.db.toFixed(1)} dB. Inside one recording the pitch falls by ${MEASURED.A[0].pitch - MEASURED.A[2].pitch} Hz (first) or ${MEASURED.B[0].pitch - MEASURED.B[2].pitch} Hz (second).`;

    tbl.caption(`Total = target costs + w × join costs, with w = ${f1(w)}. Costs are made up; the sounds are real.`);
    const order = allPaths();
    tbl.set(order.map((p) => { const c2 = cost(p, w); return [spell(p), c2.target, c2.join, f1(c2.total), "", ""]; }));
    [...tbl.root.querySelectorAll("tbody tr")].forEach((tr, i) => {
      const p = order[i];
      const flags = [];
      if (best.some((b) => b.path === p)) flags.push(best.length > 1 ? "cheapest (tie)" : "cheapest");
      if (p === path) flags.push("yours");
      if (p === g) flags.push("one at a time");
      if (joins(p) === 0) flags.push("unbroken recording");
      tr.dataset.mine = String(p === path);
      tr.children[4].className = "hms-flag";
      tr.children[4].textContent = flags.join(", ");
      const id = `row-${p}`;
      const b = WK.el("button", { type: "button", class: "hms-play", text: nowPlaying === id ? "Stop" : "Play", "aria-pressed": String(nowPlaying === id), "aria-label": `Play path ${spell(p)}`, onclick: () => toggle(id, p) });
      b.dataset.idle = "Play";
      buttons.set(id, b);
      tr.children[5].append(b);
    });

    WK.clear(dp);
    dp.append(WK.el("tr", {}, WK.el("th", { text: "ending in" }), ...UNITS.map((u, i) => WK.el("th", { scope: "col", text: `after “${u}”` }))));
    NAMES.forEach((k, kk) => dp.append(WK.el("tr", {}, WK.el("th", { scope: "row", text: `${k}: the ${WHERE[k]}` }), ...UNITS.map((u, i) => WK.el("td", { "data-on": String(v.path[i] === k), text: i === 0 ? f1(v.best[i][kk]) : `${f1(v.best[i][kk])}  (came from ${v.back[i][kk]})` })))));
    const s = v.steps.find((t) => t.i === 1 && t.k === "B");
    dpLine.textContent = `One cell by hand, “s” from B: the cheaper of (${f1(v.best[0][0])} + ${f1(w)} × ${JOIN[0]} = ${f1(s.options[0])}) and (${f1(v.best[0][1])} + 0 = ${f1(s.options[1])}), plus its own target cost ${s.target}, gives ${f1(s.value)}. The outlined cells are the cheapest path, read backwards from the last column.`;

    shown.best.set(best.map((b) => spell(b.path)).join(" or "));
    shown.best.hint.textContent = `total ${f1(best[0].total)}`;
    shown.mine.set(spell(path));
    shown.mine.hint.textContent = Math.abs(mine.total - best[0].total) < 1e-9 ? `total ${f1(mine.total)}: the cheapest` : `total ${f1(mine.total)}: ${f1(mine.total - best[0].total)} more than the cheapest`;
    shown.greedy.set(spell(g));
    shown.greedy.hint.textContent = Math.abs(gc.total - best[0].total) < 1e-9 ? `total ${f1(gc.total)}: finds the cheapest` : `total ${f1(gc.total)}: misses by ${f1(gc.total - best[0].total)}`;
    shown.joins.set(String(joins(best[0].path)));
    shown.joins.hint.textContent = joins(best[0].path) === 0 ? "an unbroken stretch of one recording" : "places where the recording changes";
    if (!nowPlaying) say.say(`With w = ${f1(w)} the cheapest path is ${best.map((b) => spell(b.path)).join(" or ")} at ${f1(best[0].total)}${best.length > 1 ? " (a tie)" : ""}. Your path ${spell(path)} costs ${f1(mine.total)}.`);
    frame.note.textContent =
      `Sound: two stretches of LJ Speech clip LJ020-0104 (public domain), cut at points estimated by eye; lengths, levels and pitches are measured on them. ` +
      `Costs: made up for this page, small enough to add by hand. A real system measures them, on tens of thousands of pieces.`;
  }

  draw();
  frame.root.hmsUnit = {
    read: () => ({ w, path, fade, cheapest: cheapest(w).map((b) => b.path), total: cost(path, w).total, greedy: greedy(w), tiles: Object.values(shown).map((t) => t.root.querySelector(".widget-stat-value").textContent), hints: Object.values(shown).map((t) => t.hint.textContent), status: say.root.textContent, sum: sumLine.textContent, playing: nowPlaying, state: player.state }),
    stop: () => player.stop(),
  };
  return frame.root;
}
