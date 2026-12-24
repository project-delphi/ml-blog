// playlab.js: the drawing of the play labs ("the table, live"). The numbers come from
// playkit.js, which node checks; this file only shows them. A post mounts a lab with
//
//   import {playLab} from "../../series/favorable-games/widgets/playlab.js"
//   playLab("part1")
//
// in an OJS cell. It needs the widget kit (window.WK), which every post loads, and for the
// 3D picture of Parts 1 and 2 the kit's stage (window.WKStage).
//
// What a reader can do:
//   - set the bet with the sliders, and the number of rounds played so far, n;
//   - choose what Play moves: the rounds (a simulation, round by round), or one of the
//     sliders (a sweep over its whole range, so that its effect can be watched);
//   - choose a row of the table, which is the random variable that the picture draws.

import {
  PLAY,
  luck,
  simulate,
  snapshot,
  crowd,
  crowdOf,
  fmtNumber,
  fmtFromLog,
  fmtPower,
  stakeLandscape,
  betSummary,
} from "./playkit.js";

const GAMBLERS = 100;
const SEED = 1961;

const CSS = `
.fg-play-row{display:flex;flex-wrap:wrap;gap:.5rem .9rem;align-items:flex-end;flex:1 1 100%}
.fg-play-row .widget-control{flex:0 1 auto}
.fg-play-buttons{display:flex;flex-wrap:wrap;gap:.5rem;align-items:center}
.fg-play-btn{font:inherit;font-size:.88rem;font-weight:600;padding:.35rem .9rem;border-radius:999px;
  border:1px solid var(--w-rule);background:var(--w-paper);color:var(--w-ink);cursor:pointer}
.fg-play-btn:hover{border-color:var(--w-accent)}
.fg-play-btn:focus-visible{outline:3px solid var(--w-accent);outline-offset:1px}
.fg-play-btn.fg-main{background:var(--w-accent);border-color:var(--w-accent);color:var(--w-surface);min-width:6.4rem}
.fg-play-caption{font-size:.86rem;color:var(--w-ink);margin:.2rem 0 .3rem}
.fg-play-caption b{color:var(--w-c2)}
.fg-play-scroll{overflow-x:auto;max-width:100%}
.fg-play-table{width:100%;border-collapse:collapse;font-size:.78rem;margin:.9rem 0 0;font-variant-numeric:tabular-nums}
.fg-play-table th,.fg-play-table td{padding:.32rem .3rem;border-bottom:1px solid var(--w-rule);vertical-align:top}
.fg-play-table thead th{font-weight:600;color:var(--w-muted);text-align:right;border-bottom:1px solid var(--w-ink);
  text-transform:none;letter-spacing:normal;font-size:.8rem;line-height:1.25}
.fg-play-table thead tr.fg-groups th{text-align:center;border-bottom:0;padding-bottom:0;color:var(--w-ink)}
.fg-play-table thead th:first-child,.fg-play-table td:first-child{text-align:left}
.fg-play-table td{text-align:right;white-space:nowrap}
.fg-play-table td:first-child{white-space:normal;min-width:9.5rem}
.fg-play-table td.fg-you{font-weight:700;color:var(--w-c2)}
.fg-play-table td.fg-crowd{color:var(--w-c1)}
.fg-play-table .fg-gap{border-left:1px solid var(--w-rule)}
.fg-play-table tbody tr{cursor:pointer}
.fg-play-table tbody tr:hover{background:var(--w-paper)}
.fg-play-table tbody tr.fg-drawn{background:var(--w-paper);box-shadow:inset 3px 0 0 var(--w-c2)}
.fg-play-table label{display:flex;gap:.45rem;align-items:baseline;cursor:pointer;margin:0}
.fg-play-table input[type="radio"]{accent-color:var(--w-c2);flex:none;transform:translateY(1px)}
.fg-play-words{color:var(--w-muted)}
`;
let styled = false;
function style() {
  if (styled) return;
  styled = true;
  const s = document.createElement("style");
  s.textContent = CSS;
  document.head.appendChild(s);
}

const FMT = {
  x2: (v) => v.toFixed(2),
  x3: (v) => v.toFixed(3),
  pct: (v) => `${Math.round(100 * v)}%`,
  pct1: (v) => `${(100 * v).toFixed(1)}%`,
  usd: (v) => `$${Math.round(v).toLocaleString("en-US")}`,
  int: (v) => String(Math.round(v)),
};

// Typeset the TeX in `node` once it is on the page and MathJax is ready.
function typeset(node, tries = 0) {
  const mj = window.MathJax;
  if (node.isConnected && mj && mj.typesetPromise) {
    const ready = mj.startup && mj.startup.promise ? mj.startup.promise : Promise.resolve();
    ready.then(() => mj.typesetPromise([node])).catch(() => {});
  } else if (tries < 100) {
    setTimeout(() => typeset(node, tries + 1), 100);
  }
}

let labCount = 0;

export function playLab(name, data = null) {
  const WK = window.WK;
  const spec = PLAY[name];
  if (!spec) throw new Error(`no play lab called ${name}`);
  style();
  labCount += 1;
  const N = spec.rounds;
  const word = spec.roundWord || "toss";
  const plural = spec.roundWords || `${word}${word.endsWith("s") ? "es" : "s"}`;
  const Plural = plural[0].toUpperCase() + plural.slice(1);
  const control = Object.fromEntries(spec.controls.map((c) => [c.key, c]));

  const frame = WK.frame({ title: spec.title, note: spec.note || "" });
  frame.stats.remove();

  // --- state --------------------------------------------------------------------------------
  let seed = spec.seed || SEED;
  let lucky = luck(GAMBLERS, N, seed);
  let game = null;
  let sim = null;
  let n = 0; // rounds played so far
  let playVar = "n"; // what Play moves: "n", or the key of a slider
  let sel = -1; // the row that the picture draws
  let playing = false;
  let midSweep = false; // Play was paused in the middle of a sweep, and may go on from there
  let view = "2d";

  // --- controls -----------------------------------------------------------------------------
  const sliders = {};
  for (const c of spec.controls) {
    sliders[c.key] = WK.slider({
      ...c,
      fmt: FMT[c.fmt] || FMT.x2,
      oninput: () => {
        if (playVar === c.key) {
          pause();
          midSweep = false;
        }
        rebuild();
      },
    });
    frame.controls.appendChild(sliders[c.key].root);
  }
  const nSlider = WK.slider({
    label: `${Plural} so far, n`,
    min: 0,
    max: N,
    step: 1,
    value: 0,
    fmt: FMT.int,
    oninput: (v) => {
      if (playing && playVar === "n") pause();
      show(v);
    },
  });
  const speed = WK.slider({ label: "Speed of Play: steps a second", min: 1, max: 100, step: 1, value: 20, fmt: FMT.int });
  frame.controls.append(nSlider.root, speed.root);

  const button = (text, onclick, main) =>
    WK.el("button", { type: "button", class: `fg-play-btn${main ? " fg-main" : ""}`, text, onclick });
  const playBtn = button("▶ Play", () => (playing ? pause() : play()), true);
  const stepBtn = button("One step", () => {
    pause();
    const ended = advance(1);
    midSweep = playVar !== "n" && !ended;
  });
  const luckBtn = button(spec.newLuckWord || "New coins", () => {
    pause();
    seed += 1;
    lucky = luck(GAMBLERS, N, seed);
    rebuild();
  });
  const moves = WK.toggle({
    label: "Play moves",
    value: "n",
    options: [{ value: "n", label: `the ${plural}, n` }].concat(
      spec.controls.map((c) => ({ value: c.key, label: c.short || c.key })),
    ),
    onchange: (v) => {
      pause();
      midSweep = false;
      playVar = v;
      // a sweep at n = 0 would show a game that has not begun
      if (v !== "n" && n === 0) n = spec.sweepRounds || 100;
      show(n);
    },
  });
  const playRow = WK.el("div", { class: "fg-play-row" }, moves.root, WK.el("div", { class: "fg-play-buttons" }, playBtn, stepBtn, luckBtn));
  frame.controls.appendChild(playRow);
  if (spec.landscape) {
    const viewToggle = WK.toggle({
      label: "Picture",
      value: "2d",
      options: [
        { value: "2d", label: "100 gamblers, your stake" },
        { value: "3d", label: "your coins, every stake (3D)" },
      ],
      onchange: (v) => {
        view = v;
        flatBox.style.display = v === "2d" ? "" : "none";
        stageBox.style.display = v === "3d" ? "" : "none";
        if (v === "3d") landscape.open();
        show(n);
      },
    });
    viewToggle.root.style.flex = "1 1 100%";
    frame.controls.appendChild(viewToggle.root);
  }

  // --- tiles --------------------------------------------------------------------------------
  const tile = (label) => WK.stat({ label, value: "–" });
  const tiles = {
    round: tile(`${Plural} so far, n`),
    last: tile(`Your ${word} just now`),
    fortune: tile(spec.fortuneLabel || "Your fortune now, from $1"),
    below: tile(spec.belowLabel || "Gamblers below where they started"),
  };
  if (spec.odds) {
    tiles.growth = tile(`Growth per ${word}, ${spec.growthName || "μ(f; p)"}`);
    tiles.best = tile("Best stake f*, and the brink");
  }
  // a lab's own tiles: [{ label, value(params, { sim, game, n }) }]
  const ownTiles = (spec.tiles || []).map((s) => ({ ...s, tile: tile(s.label) }));
  const tileBox = WK.el("div", { class: "widget-stats" }, ...Object.values(tiles).map((t) => t.root), ...ownTiles.map((s) => s.tile.root));

  // --- the flat picture -----------------------------------------------------------------------
  // With Play on the rounds: the hundred paths of the chosen random variable, round by round.
  // With Play on a slider: the chosen random variable after n rounds, against that slider.
  const W = 720;
  const H = 300;
  const L = 58;
  const R = 122; // room for the bars on the right
  const T = 18;
  const B = 36;
  const svg = WK.svg(W, H);
  const caption = WK.el("p", { class: "fg-play-caption" });
  const flatBox = WK.el("div", {}, caption, svg);
  const stageBox = WK.el("div", { style: { display: "none" } });
  const clipId = `fg-clip-${labCount}`;
  let x = null;
  let y = null;
  let lo = -1;
  let hi = 1;
  let lines = [];
  let dynamic = null; // the group that changes at every step
  let staticKey = ""; // what the fixed parts of the picture were drawn for
  let trail = new Map(); // a sweep's dots so far: slider value -> { you, crowd }
  const text = (parent, px, py, s, anchor = "middle", fill = "muted", size = 12) =>
    parent.appendChild(WK.h("text", { x: px, y: py, "text-anchor": anchor, "font-size": size, fill }, s));

  // How a row is put on the vertical axis: a log row by its log, any other by its value.
  const midOf = (row, m) => (m ? (row.log ? m.logMean : m.mean) : NaN);
  const sdOf = (row, m) => (m && !row.log ? Math.sqrt(Math.max(m.variance, 0)) : NaN);
  const cuts = (row) => row.log || row.deep;

  function setRange(values) {
    lo = Infinity;
    hi = -Infinity;
    for (const v of values) {
      if (!Number.isFinite(v)) continue;
      if (v > hi) hi = v;
      if (v < lo) lo = v;
    }
    if (lo === Infinity) {
      lo = 0;
      hi = 1;
    }
  }

  function axes(row, xTicks, xLabel, xFmt, deep) {
    if (hi - lo < 1e-9) {
      hi += 0.5;
      lo -= 0.5;
    }
    const pad = 0.05 * (hi - lo);
    hi += pad;
    if (!deep) lo -= pad;
    y = WK.lin([lo, hi], [H - B, T]);
    svg.appendChild(WK.h("clipPath", { id: clipId }, WK.h("rect", { x: L, y: T, width: W - R - L, height: H - B - T })));
    let yTicks;
    if (row.log && (hi - lo) / Math.LN10 >= 2) {
      yTicks = WK.ticks(lo / Math.LN10, hi / Math.LN10, 5)
        .filter((d) => Number.isInteger(d))
        .map((d) => [d * Math.LN10, (row.unit || "") + fmtPower(d)]);
    } else {
      yTicks = WK.ticks(lo, hi, 5).map((v) => [v, row.log ? (row.unit || "") + fmtFromLog(v) : fmtNumber(v)]);
    }
    for (const [v, label] of yTicks) {
      svg.appendChild(WK.h("line", { x1: L, x2: W - R, y1: y(v), y2: y(v), stroke: "rule", "stroke-width": 1 }));
      text(svg, L - 6, y(v) + 4, label, "end");
    }
    for (const v of xTicks) text(svg, x(v), H - B + 16, xFmt(v));
    text(svg, (L + W - R) / 2, H - 4, xLabel);
    text(svg, W - R + 14, 11, "the hundred, now", "start");
    if (row.log) text(svg, L + 4, T + 12, "log scale", "start");
    if (lo < 0 && hi > 0) {
      svg.appendChild(
        WK.h("line", { x1: L, x2: W - R, y1: y(0), y2: y(0), stroke: "ink", "stroke-dasharray": "4 3", "stroke-width": 1 }),
      );
    }
    if (deep) text(svg, L + 4, H - B - 5, "the picture is cut off at the bottom", "start");
  }

  // A value that is off the scale, or minus infinity after a factor of 0, is drawn far
  // below the panel, where the clip hides it.
  const yOf = (v) => (Number.isFinite(v) ? Math.max(Math.min(y(v), 3 * H), -2 * H) : 3 * H);
  const pt = (px, v) => `${px.toFixed(1)},${yOf(v).toFixed(1)}`;

  // The band of the formulas, the mean give or take one standard deviation, and the mean.
  function bandAndMean(parent, xs, mids, sds) {
    const upper = [];
    const lower = [];
    const middle = [];
    xs.forEach((xv, i) => {
      if (!Number.isFinite(mids[i])) return;
      middle.push(pt(x(xv), mids[i]));
      if (Number.isFinite(sds[i])) {
        upper.push(pt(x(xv), mids[i] + sds[i]));
        lower.push(pt(x(xv), mids[i] - sds[i]));
      }
    });
    if (upper.length > 1) {
      parent.appendChild(WK.h("polygon", { points: upper.concat(lower.reverse()).join(" "), fill: "c3", "fill-opacity": 0.14 }));
    }
    return WK.h("polyline", { points: middle.join(" "), fill: "none", stroke: "c3", "stroke-width": 2.5 });
  }

  function drawStaticPaths() {
    const row = game.rows[sel];
    const paths = sim.values[sel];
    const ks = [];
    for (let i = 0; i <= 100; i++) ks.push(Math.round((N * i) / 100));
    game.theory(N); // the longest game first: a frozen row then works out all its rounds at once
    const theory = ks.map((k) => game.theory(k)[sel]);
    const mids = theory.map((m) => midOf(row, m));
    const sds = theory.map((m) => sdOf(row, m));
    const seen = [];
    for (const path of paths) for (let k = 0; k <= N; k++) seen.push(path[k]);
    mids.forEach((m, i) => {
      seen.push(m);
      if (Number.isFinite(sds[i]) && ks[i] >= N / 10) seen.push(m + sds[i], m - sds[i]);
    });
    setRange(seen);
    const deep = cuts(row) && lo < -25;
    if (deep) lo = -25;
    x = WK.lin([0, N], [L, W - R]);
    const xTicks = [];
    for (let k = 0; k <= N; k += N / 5) xTicks.push(Math.round(k));
    axes(row, xTicks, plural, String, deep);
    const group = svg.appendChild(WK.h("g", { "clip-path": `url(#${clipId})` }));
    const mean = bandAndMean(group, ks, mids, sds);
    lines = paths.map((path, g) =>
      group.appendChild(
        WK.h("polyline", {
          fill: "none",
          stroke: g === 0 ? "c2" : "c1",
          "stroke-opacity": g === 0 ? 1 : 0.25,
          "stroke-width": g === 0 ? 2.5 : 1,
        }),
      ),
    );
    group.appendChild(mean); // the mean over the thin lines,
    group.appendChild(lines[0]); // and you on top
  }

  function drawDynamicPaths() {
    const row = game.rows[sel];
    const paths = sim.values[sel];
    const stepK = N > 1000 ? Math.ceil(N / 500) : 1;
    paths.forEach((path, g) => {
      // a variable of one round has only a few values: a hundred such lines would be a blot
      if (row.kind === "round" && g > 0) {
        lines[g].setAttribute("points", "");
        return;
      }
      const pts = [];
      for (let k = 0; k <= n; k += stepK) if (!Number.isNaN(path[k])) pts.push(pt(x(k), path[k]));
      if (n % stepK) pts.push(pt(x(n), path[n]));
      lines[g].setAttribute("points", pts.join(" "));
    });
    dynamic.appendChild(WK.h("line", { x1: x(n), x2: x(n), y1: T, y2: H - B, stroke: "muted", "stroke-opacity": 0.5 }));
    const mine = paths[0][n];
    if (Number.isFinite(mine) && mine >= lo && mine <= hi) dynamic.appendChild(WK.h("circle", { cx: x(n), cy: y(mine), r: 4.5, fill: "c2" }));
  }

  // The game with one slider moved to v, and the other sliders as they are.
  const gameAt = (key, v) => spec.build({ ...read(), [key]: v }, data);

  function drawStaticSweep() {
    const row = game.rows[sel];
    const c = control[playVar];
    const count = Math.min(240, Math.round((c.max - c.min) / c.step));
    const vs = [];
    for (let i = 0; i <= count; i++) vs.push(c.min + ((c.max - c.min) * i) / count);
    const theory = vs.map((v) => gameAt(playVar, v).theory(n)[sel]);
    const mids = theory.map((m) => midOf(row, m));
    const sds = theory.map((m) => sdOf(row, m));
    const seen = [];
    mids.forEach((m, i) => {
      seen.push(m);
      if (Number.isFinite(sds[i])) seen.push(m + sds[i], m - sds[i]);
    });
    // a few games played ahead, so that the axis has room for the dots to come
    for (let i = 0; i <= 8; i++) {
      const col = snapshot(gameAt(playVar, c.min + ((c.max - c.min) * i) / 8), lucky, n)[sel];
      seen.push(midOf(row, crowdOf(col, row.log)), col[0]);
    }
    setRange(seen);
    // a curve that falls much further than it rises would flatten its own top
    let deep = false;
    if (cuts(row) && hi > 0 && lo < -1.2 * hi) {
      lo = -1.2 * hi;
      deep = true;
    } else if (cuts(row) && lo < -60) {
      lo = -60;
      deep = true;
    }
    x = WK.lin([c.min, c.max], [L, W - R]);
    axes(row, WK.ticks(c.min, c.max, 6), c.label, FMT[c.fmt] || FMT.x2, deep);
    const group = svg.appendChild(WK.h("g", { "clip-path": `url(#${clipId})` }));
    group.appendChild(bandAndMean(group, vs, mids, sds));
    trail = new Map();
  }

  function drawDynamicSweep() {
    const row = game.rows[sel];
    const now = sliders[playVar].get();
    const m = crowd(sim, game, sel, n);
    trail.set(now.toFixed(6), { v: now, you: sim.values[sel][0][n], crowd: midOf(row, m) });
    const group = dynamic.appendChild(WK.h("g", { "clip-path": `url(#${clipId})` }));
    group.appendChild(WK.h("line", { x1: x(now), x2: x(now), y1: T, y2: H - B, stroke: "muted", "stroke-opacity": 0.5 }));
    for (const d of trail.values()) {
      const here = d.v === now;
      if (Number.isFinite(d.crowd)) group.appendChild(WK.h("circle", { cx: x(d.v), cy: yOf(d.crowd), r: here ? 5 : 2.6, fill: "c1", "fill-opacity": here ? 1 : 0.7 }));
      if (Number.isFinite(d.you)) group.appendChild(WK.h("circle", { cx: x(d.v), cy: yOf(d.you), r: here ? 5 : 2.6, fill: "c2", "fill-opacity": here ? 1 : 0.7 }));
    }
  }

  // The bars on the right: how many of the hundred have each value of the drawn row now.
  function drawBars() {
    const row = game.rows[sel];
    const BINS = 26;
    const counts = new Array(BINS).fill(0);
    let under = 0;
    let over = 0;
    let any = false;
    for (const path of sim.values[sel]) {
      const v = path[n];
      if (Number.isNaN(v)) continue;
      any = true;
      if (v < lo) under += 1;
      else if (v > hi) over += 1;
      else counts[Math.min(BINS - 1, Math.floor(((v - lo) / (hi - lo)) * BINS))] += 1;
    }
    if (!any) return;
    const x0 = W - R + 14;
    const most = Math.max(...counts, 8);
    const hBin = (H - B - T) / BINS;
    counts.forEach((c, b) => {
      if (!c) return;
      dynamic.appendChild(
        WK.h("rect", { x: x0, y: H - B - (b + 1) * hBin + 0.5, width: ((R - 22) * c) / most, height: hBin - 1, fill: "c1", "fill-opacity": 0.55 }),
      );
    });
    const outside = [under ? `${under} below` : "", over ? `${over} above` : ""].filter(Boolean).join(", ");
    if (outside) text(dynamic, x0, H - B + 16, outside, "start");
    const m = game.theory(n)[sel];
    const mid = midOf(row, m);
    if (!Number.isFinite(mid)) return;
    const sd = sdOf(row, m);
    const xa = x0 - 6;
    const inside = (v) => Math.max(T, Math.min(H - B, yOf(v)));
    if (Number.isFinite(sd)) {
      dynamic.appendChild(
        WK.h("line", { x1: xa, x2: xa, y1: inside(mid + sd), y2: inside(mid - sd), stroke: "c3", "stroke-width": 3, "stroke-opacity": 0.55 }),
      );
    }
    if (mid >= lo && mid <= hi) dynamic.appendChild(WK.h("circle", { cx: xa, cy: y(mid), r: 3.5, fill: "c3" }));
  }

  // The fixed parts are drawn again only when what they show has changed. In a sweep that
  // is everything but the slider that Play moves.
  function keyOfStatic() {
    const params = read();
    if (playVar !== "n") delete params[playVar];
    return JSON.stringify([playVar, sel, seed, playVar === "n" ? 0 : n, params]);
  }
  function drawStatic() {
    staticKey = keyOfStatic();
    WK.clear(svg);
    if (playVar === "n") drawStaticPaths();
    else drawStaticSweep();
    dynamic = svg.appendChild(WK.h("g", {}));
    const row = game.rows[sel];
    WK.clear(caption);
    const what = WK.el("b", { text: `\\(${row.tex}\\)` });
    if (playVar === "n") {
      caption.append("The picture draws ", what, `, ${row.words}, ${word} by ${word}`, row.kind === "round" ? ", for you alone." : ", for each of the hundred gamblers.");
    } else {
      caption.append("The picture draws ", what, `, ${row.words}, after ${n} ${plural}, for every value of the slider “${control[playVar].label}”.`);
    }
    caption.append(" Click a row of the table to draw another random variable.");
    typeset(caption);
  }

  function drawFlat() {
    if (keyOfStatic() !== staticKey) drawStatic();
    WK.clear(dynamic);
    if (playVar === "n") drawDynamicPaths();
    else drawDynamicSweep();
    drawBars();
  }

  // --- the 3D picture: your coins, at every stake -----------------------------------------------
  const landscape = (() => {
    const SX = 2.4;
    const SY = 3.4;
    const SZ = 1.7;
    const Z0 = 0.62; // the height of the floor, "where you started"
    const FMAX = 0.95;
    const fine = Array.from({ length: 96 }, (_, i) => i / 100); // every stake from 0 to 95%
    let stage = null;
    let parts = null;
    let opened = false;
    let heights = null; // heights[i][k]: the total growth of stake fine[i] after k rounds
    let top = 1;
    let bet = null;
    // Time runs toward the viewer, so the newest round is at the front edge.
    const yOfRound = (k) => SY * (1 - k / N);
    const at = (f, k, v) => [(SX * f) / FMAX, yOfRound(k), Math.max(-0.2, Z0 + (v / top) * (SZ - Z0))];

    function open() {
      if (opened) return;
      opened = true;
      if (!window.WKStage) {
        stageBox.appendChild(WK.el("p", { class: "widget-note", text: "The 3D picture did not load. The table under it still works." }));
        return;
      }
      window.WKStage.create(
        stageBox,
        {
          label:
            "A surface over a floor of stakes and rounds. Its height is the total growth that the formulas expect. Lines on it show what your coins gave at each stake.",
          view: { az: -78, el: 24, dist: 7.6, target: [SX / 2, SY / 2, SZ / 2 - 0.1] },
        },
        (s) => {
          stage = s;
          build(s);
          prepare();
          draw();
        },
      );
    }

    function build(s) {
      const clip = s.clipBox([-0.01, SX + 0.01], [-0.01, SY + 0.01], [0, SZ + 0.02]);
      // The floor is the level where you started; a stake that loses hangs below it.
      s.line("muted", { pairs: true, opacity: 0.7 }).set([
        [0, 0, Z0], [SX, 0, Z0], [0, 0, Z0], [0, SY, Z0], [SX, 0, Z0], [SX, SY, Z0], [0, SY, Z0], [SX, SY, Z0],
        [0, SY, Z0], [0, SY, SZ],
      ]);
      s.grid([0, SX], [0, SY], SX / 4, Z0, "ink", 0.14);
      s.label("stake, f", "muted").set([SX / 2, -0.55, Z0]);
      s.label(plural, "muted").set([SX + 0.6, SY / 2, Z0]);
      s.label("total growth", "muted").set([0, SY, SZ + 0.2]);
      [0, 0.25, 0.5, 0.75].forEach((f) => s.label(f === 0 ? "0" : `${100 * f}%`, "muted").set([(SX * f) / FMAX, -0.22, Z0]));
      [0, N / 2, N].forEach((k) => s.label(String(k), "muted").set([SX + 0.22, yOfRound(k), Z0]));
      parts = {
        ramp: s.ramp(["c5", "c1"]),
        surface: s.surface(38, 20, { opacity: 0.6, depthWrite: false, clip }),
        up: s.line("c1", { pairs: true, opacity: 0.85, clip }),
        down: s.line("c3", { pairs: true, opacity: 0.85, clip }),
        front: s.line("ink", { clip }),
        mine: s.line("c2", { clip }),
        curtain: s.quad("c2", { opacity: 0.1 }),
        dot: s.dots("c2", { radius: 0.06, max: 1 }),
        ridge: s.line("c1", { dashed: true, clip }),
        brink: s.line("c3", { dashed: true, clip }),
        ridgeLabel: s.label("best stake", "c1", { dy: -14 }),
        brinkLabel: s.label("the brink", "c3", { dy: -14 }),
        zeroLabel: s.label("floor: where you started", "muted"),
        mineLabel: s.label("you", "c2", { dy: -32 }),
        topLabel: s.label("", "muted"),
      };
      parts.zeroLabel.set([-0.95, SY * 0.45, Z0]);
      s.onTheme(() => draw());
    }

    // Everything that depends on the bet and the coins, but not on n.
    function prepare() {
      if (!opened) return;
      const params = read();
      const o = spec.odds(params);
      bet = { p: params.p, o, f: params.f, ...betSummary(params.p, o, params.f) };
      heights = stakeLandscape(lucky[0], params.p, o, fine);
      top = Math.max(1, N * bet.bestGrowth);
      for (const path of heights) for (let k = 0; k <= N; k += 5) if (path[k] > top) top = path[k];
      bet.mine = stakeLandscape(lucky[0], params.p, o, [params.f])[0];
    }

    function draw() {
      if (!stage || !heights) return;
      const mu = (f) => bet.p * Math.log1p((bet.o - 1) * f) + (1 - bet.p) * Math.log1p(-f);
      const amber = stage.colour("c3");
      const best = Math.max(bet.bestGrowth, 1e-9);
      parts.surface.set(
        (u, v) => at(FMAX * u, v * n, v * n * mu(FMAX * u)),
        (u) => (mu(FMAX * u) >= 0 ? parts.ramp(mu(FMAX * u) / best) : amber),
      );
      const up = [];
      const down = [];
      const stepK = 5;
      for (let i = 5; i < fine.length; i += 5) {
        const path = heights[i];
        const into = mu(fine[i]) >= 0 ? up : down;
        for (let k = 0; k < n; k += stepK) {
          const k2 = Math.min(n, k + stepK);
          into.push(at(fine[i], k, path[k]), at(fine[i], k2, path[k2]));
        }
      }
      parts.up.set(up);
      parts.down.set(down);
      parts.front.set(fine.map((f, i) => at(f, n, heights[i][n])));
      const mine = [];
      for (let k = 0; k <= n; k += stepK) mine.push(at(bet.f, k, bet.mine[k]));
      mine.push(at(bet.f, n, bet.mine[n]));
      parts.mine.set(mine);
      const xf = (SX * bet.f) / FMAX;
      parts.curtain.set([xf, yOfRound(n), Z0], [xf, SY, Z0], [xf, SY, SZ], [xf, yOfRound(n), SZ]);
      const here = at(bet.f, n, bet.mine[n]);
      parts.dot.set(here[2] >= 0 ? [here] : []);
      parts.mineLabel.set([here[0], here[1], Math.max(here[2], 0)]);
      const lift = 0.012;
      const raised = (q) => [q[0], q[1], q[2] + lift];
      if (bet.best > 0) {
        parts.ridge.set([raised(at(bet.best, 0, 0)), raised(at(bet.best, n, n * bet.bestGrowth))]);
        parts.brink.set(bet.brink <= FMAX ? [raised(at(bet.brink, 0, 0)), raised(at(bet.brink, n, 0))] : []);
        parts.ridgeLabel.set(at(bet.best, n, n * bet.bestGrowth));
        parts.brinkLabel.set(at(Math.min(bet.brink, FMAX), n, 0));
      } else {
        parts.ridge.set([]);
        parts.brink.set([]);
      }
      parts.ridgeLabel.show(bet.best > 0 && n > 0);
      parts.brinkLabel.show(bet.best > 0 && n > 0 && bet.brink <= FMAX);
      parts.topLabel.set([-0.25, SY, SZ], fmtNumber(Number(top.toPrecision(2))));
      stage.render();
    }

    return { open, prepare, draw };
  })();

  // --- the table ------------------------------------------------------------------------------
  const table = WK.el("table", { class: "fg-play-table" });
  let cells = [];
  function buildTable() {
    WK.clear(table);
    const th = (t, attrs = {}) => WK.el("th", { ...attrs, text: t });
    table.appendChild(
      WK.el(
        "thead",
        {},
        WK.el(
          "tr",
          { class: "fg-groups" },
          th(""),
          th("your game"),
          th("what the formulas say", { colspan: 3, class: "fg-gap" }),
          th("the hundred gamblers, now", { colspan: 2, class: "fg-gap" }),
        ),
        WK.el(
          "tr",
          {},
          th("Random variable (click one to draw it)"),
          th("its value now"),
          th("mean", { class: "fg-gap" }),
          th("variance"),
          th("SD"),
          th("their average", { class: "fg-gap" }),
          th("their variance"),
        ),
      ),
    );
    const body = WK.el("tbody", {});
    cells = game.rows.map((row, j) => {
      const td = (cls) => WK.el("td", { class: cls || null, text: "–" });
      const radio = WK.el("input", { type: "radio", name: `fg-play-row-${labCount}`, "aria-label": `Draw ${row.words}` });
      const c = { radio, you: td("fg-you"), mean: td("fg-gap"), variance: td(), sd: td(), cMean: td("fg-gap fg-crowd"), cVar: td("fg-crowd") };
      c.tr = WK.el(
        "tr",
        {
          onclick: () => {
            if (sel !== j) choose(j);
          },
        },
        WK.el(
          "td",
          {},
          WK.el("label", {}, radio, WK.el("span", {}, WK.el("span", { text: `\\(${row.tex}\\)` }), WK.el("span", { class: "fg-play-words", text: `, ${row.words}` }))),
        ),
        c.you,
        c.mean,
        c.variance,
        c.sd,
        c.cMean,
        c.cVar,
      );
      body.appendChild(c.tr);
      return c;
    });
    table.appendChild(body);
    typeset(table);
  }

  function mark() {
    cells.forEach((c, i) => {
      c.radio.checked = i === sel;
      c.tr.classList.toggle("fg-drawn", i === sel);
    });
  }
  function choose(j) {
    sel = j;
    mark();
    show(n);
  }

  // Dollars get two decimals while they are of everyday size.
  const dollars = (ln) => {
    if (Number.isNaN(ln)) return "–";
    if (ln === -Infinity) return "$0.00";
    const v = Math.exp(ln);
    if (v >= 0.005 && v < 1e6) return `$${v.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
    return `$${fmtFromLog(ln)}`;
  };
  // A value of a row, given as a number or, for a log row, as its natural log.
  const print = (row, v, isLog) => {
    if (row.unit === "$") return isLog ? dollars(v) : Number.isNaN(v) ? "–" : dollars(Math.log(v));
    return isLog ? fmtFromLog(v) : fmtNumber(v);
  };

  function drawTable() {
    const theory = game.theory(n);
    game.rows.forEach((row, j) => {
      const c = cells[j];
      const mine = sim.values[j][0][n];
      c.you.textContent = Number.isNaN(mine) && row.blank && n > 0 ? row.blank : print(row, mine, row.log);
      const put = (m, meanCell, varCell, sdCell) => {
        if (!m) {
          meanCell.textContent = "–";
          varCell.textContent = "–";
          if (sdCell) sdCell.textContent = "–";
          return;
        }
        const logs = m.logMean !== undefined;
        meanCell.textContent = logs ? print(row, m.logMean, true) : print(row, m.mean, false);
        varCell.textContent = logs ? fmtFromLog(m.logVariance) : fmtNumber(m.variance);
        if (sdCell) sdCell.textContent = logs ? print(row, m.logVariance / 2, true) : print(row, Math.sqrt(Math.max(m.variance, 0)), false);
      };
      put(theory[j], c.mean, c.variance, c.sd);
      put(crowd(sim, game, j, n), c.cMean, c.cVar, null);
    });
  }

  function drawTiles() {
    const params = read();
    tiles.round.set(`${n} of ${N}`);
    tiles.last.set(n === 0 ? "–" : game.outcomes[sim.outcomes[0][n]].name);
    const track = sim.values[game.trackIndex];
    if (spec.fortune) tiles.fortune.set(spec.fortune(sim, game, n));
    else tiles.fortune.set(dollars(track[0][n]));
    if (spec.below) tiles.below.set(spec.below(sim, game, n));
    else tiles.below.set(`${track.filter((path) => path[n] < -1e-12).length} of ${GAMBLERS}`);
    for (const s of ownTiles) s.tile.set(s.value(params, { sim, game, n }));
    if (spec.odds) {
      const s = betSummary(params.p, spec.odds(params), params.f);
      tiles.growth.set((s.growth >= 0 ? "+" : "−") + Math.abs(s.growth).toFixed(4));
      tiles.best.set(s.best > 0 ? `${(100 * s.best).toFixed(1)}%, ${(100 * s.brink).toFixed(1)}%` : "0%: no edge");
    }
  }

  // --- play -----------------------------------------------------------------------------------
  function read() {
    const params = {};
    for (const c of spec.controls) params[c.key] = sliders[c.key].get();
    return params;
  }

  // Show the game after k rounds, with the sliders as they are.
  function show(k) {
    n = k;
    nSlider.set(n, true);
    if (view === "2d") drawFlat();
    else landscape.draw();
    drawTable();
    drawTiles();
  }

  // The bet changed, or the coins: play the whole game again behind the curtain, and show
  // it up to the round that the reader has reached.
  function rebuild() {
    game = spec.build(read(), data);
    sim = simulate(game, lucky);
    if (cells.length !== game.rows.length) {
      buildTable();
      sel = -1;
    }
    if (sel < 0) {
      sel = game.trackIndex;
      mark();
    }
    landscape.prepare();
    show(n);
  }

  // Move what Play moves by `steps` steps. Returns true at the end of its range.
  function advance(steps) {
    if (playVar === "n") {
      show(Math.min(N, n + steps));
      return n >= N;
    }
    const c = control[playVar];
    const next = Math.min(c.max, sliders[playVar].get() + steps * (c.sweepStep || c.step));
    sliders[playVar].set(Number(next.toFixed(6)), true);
    rebuild();
    return next >= c.max - 1e-9;
  }
  const atEnd = () => (playVar === "n" ? n >= N : sliders[playVar].get() >= control[playVar].max - 1e-9);

  let lastTime = 0;
  let owed = 0;
  function tick(now) {
    if (!playing) return;
    owed += ((now - lastTime) / 1000) * speed.get();
    lastTime = now;
    const steps = Math.floor(owed);
    if (steps > 0) {
      owed -= steps;
      if (advance(steps)) {
        pause();
        midSweep = false;
        return;
      }
    }
    requestAnimationFrame(tick);
  }
  function play() {
    // The rounds go on from where they are, and start again from 0 at the end. A slider is
    // swept over its whole range, from its lowest value, unless Play was only paused.
    if (playVar === "n") {
      if (atEnd()) show(0);
    } else if (!midSweep || atEnd()) {
      sliders[playVar].set(control[playVar].min, true);
      rebuild();
    }
    midSweep = playVar !== "n";
    playing = true;
    playBtn.textContent = "❚❚ Pause";
    lastTime = performance.now();
    owed = 0;
    requestAnimationFrame(tick);
  }
  function pause() {
    playing = false;
    playBtn.textContent = "▶ Play";
  }

  frame.body.append(flatBox, stageBox, tileBox, WK.el("div", { class: "fg-play-scroll" }, table));
  rebuild();
  // a way for the page checks to move the lab without waiting for the clock
  frame.root.fgPlay = {
    show: (k) => show(Math.max(0, Math.min(N, k))),
    advance,
    play,
    pause,
    moves: (v) => moves.set(v),
    choose: (key) => choose(game.rows.findIndex((r) => r.key === key)),
    set: (key, v) => sliders[key].set(v),
    state: () => ({ n, playing, seed, playVar, drawn: game.rows[sel].key, params: read(), dots: trail.size }),
  };
  return frame.root;
}
