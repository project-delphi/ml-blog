// countlab.js: the drawing of Part 1.3's lab, "A stake moves the money, never the coin". The
// numbers come from nkit.js (countView, countTiles), which check_nlab.mjs checks; this file only
// shows them. A page mounts it in an OJS cell:
//
//   import {countLab} from "../../series/favorable-games/widgets/countlab.js"
//   countLab()
//
// It needs the widget kit (window.WK), which every post loads.

import { countTiles, fmtChance, logMean, middleAt, middleTop } from "./nkit.js";

const W = 720;
const L = 58;
const R = 26;
const T = 26;
const B = 34;
const H_BARS = 220;
const H_Z = 220;
const H_STAKE = 220;
const NS = [5, 10, 20, 50, 100, 200, 500, 1000];

const SUP = { "-": "⁻", 0: "⁰", 1: "¹", 2: "²", 3: "³", 4: "⁴", 5: "⁵", 6: "⁶", 7: "⁷", 8: "⁸", 9: "⁹" };
const sup = (k) => String(k).split("").map((c) => SUP[c]).join("");
const tens = (k) => (k === 0 ? "1" : k === 1 ? "10" : "10" + sup(k));
const pctLabel = (v) => String(Number((v * 100).toFixed(1))) + "%";

// Ticks on a log panel, in decades: every decade if the span is short, else round steps.
function decadeTicks(lo, hi) {
  const span = hi - lo;
  const step = [1, 2, 5, 10, 20, 50, 100, 200, 500].find((s) => span / s <= 6) || 1000;
  const out = [];
  for (let k = Math.ceil(lo / step) * step; k <= hi + 1e-9; k += step) out.push(k);
  return out;
}

// Polyline runs of the finite points.
function runs(xs, vs, x, y) {
  const out = [];
  let cur = [];
  for (let i = 0; i < xs.length; i++) {
    if (Number.isFinite(vs[i])) cur.push(`${x(xs[i]).toFixed(1)},${y(vs[i]).toFixed(1)}`);
    else {
      if (cur.length > 1) out.push(cur.join(" "));
      cur = [];
    }
  }
  if (cur.length > 1) out.push(cur.join(" "));
  return out;
}

export function countLab() {
  const WK = window.WK;
  const frame = WK.frame({
    title: "A stake moves the money, never the coin",
    note:
      "Top: the number of heads Nₙ after n tosses (purple bars), whose chances no stake moves, and each count's part of the mean of your money (amber), which is the coin of the mean: a coin that lands heads with chance p(1 + f)/[1 + (p − q)f]. Middle: the distribution of your multiple Zₙ = gₙ(Nₙ; f). Each count of heads keeps its chance, drawn as a stick of the same height, and stands at what it is worth, on a log scale. Bottom: the mean and the gambler in the middle after n tosses, for every stake, with your stake marked.",
  });
  const nS = WK.slider({ label: "Tosses, n", min: 0, max: NS.length - 1, step: 1, value: NS.indexOf(100), fmt: (i) => NS[i].toLocaleString("en-US"), oninput: draw });
  const pS = WK.slider({ label: "Chance of heads, p", min: 0.5, max: 0.75, step: 0.01, value: 0.6, fmt: (v) => v.toFixed(2), oninput: draw });
  const fS = WK.slider({ label: "Stake, f", min: 0, max: 1, step: 0.01, value: 0.1, fmt: (v) => Math.round(v * 100) + "%", oninput: draw });
  frame.controls.append(nS.root, pS.root, fS.root);
  const bars = WK.svg(W, H_BARS);
  const zs = WK.svg(W, H_Z);
  const stake = WK.svg(W, H_STAKE);
  frame.body.append(bars, zs, stake);
  const LABELS = ["The middle number of heads", "The gambler in the middle", "The mean, per starting dollar", "Share of gamblers who hold half the mean"];
  const tiles = LABELS.map((label) => {
    const st = WK.stat({ label, value: "–", hint: " " });
    return { st, hint: st.root.querySelector(".widget-note") };
  });
  frame.stats.append(...tiles.map((t) => t.st.root));

  const text = (svg, x, y, s, anchor = "middle", fill = "muted", size = 12) =>
    svg.appendChild(WK.h("text", { x, y, "text-anchor": anchor, "font-size": size, fill }, s));
  const clip = (svg, id, H) => {
    svg.appendChild(WK.h("defs", {}, WK.h("clipPath", { id }, WK.h("rect", { x: L, y: T - 2, width: W - R - L, height: H - B - T + 2 }))));
    const g = WK.h("g", { "clip-path": `url(#${id})` });
    svg.appendChild(g);
    return g;
  };
  // The chance axis, shared by the top two panels so that a count's stick in the middle panel is
  // as tall as its bar in the top one. It follows the coin alone, so the bars stay put.
  const chanceAxis = (svg, top, H) => {
    const y = WK.lin([0, top], [H - B, T]);
    for (const t of WK.ticks(0, top, 4)) {
      svg.appendChild(WK.h("line", { x1: L, x2: W - R, y1: y(t), y2: y(t), stroke: "rule", "stroke-width": 1 }));
      text(svg, L - 6, y(t) + 4, String(Number(t.toPrecision(3))), "end");
    }
    return y;
  };
  // a histogram as one closed step outline: a bar of width 1 around each count
  const steps = (vals, x, y) => {
    const pts = [`${x(-0.5).toFixed(1)},${y(0).toFixed(1)}`];
    vals.forEach((v, h) => {
      pts.push(`${x(h - 0.5).toFixed(1)},${y(v).toFixed(1)}`, `${x(h + 0.5).toFixed(1)},${y(v).toFixed(1)}`);
    });
    pts.push(`${x(vals.length - 0.5).toFixed(1)},${y(0).toFixed(1)}`);
    return pts.join(" ");
  };
  const swatch = (svg, x, colour, label, opacity) => {
    svg.appendChild(WK.h("rect", { x, y: 3, width: 14, height: 10, fill: colour, "fill-opacity": opacity, stroke: colour }));
    text(svg, x + 18, 12, label, "start", colour);
  };

  function drawBars(n, p, v, top) {
    WK.clear(bars);
    const H = H_BARS;
    const x = WK.lin([-0.5, n + 0.5], [L, W - R]);
    const y = chanceAxis(bars, top, H);
    for (const t of WK.ticks(0, n, 5)) {
      bars.appendChild(WK.h("line", { x1: x(t), x2: x(t), y1: T, y2: H - B, stroke: "rule", "stroke-width": 1 }));
      text(bars, x(t), H - B + 16, t.toLocaleString("en-US"));
    }
    text(bars, (L + W - R) / 2, H - 4, "number of heads, h");
    const g = clip(bars, "countlab-bars", H);
    g.appendChild(WK.h("polygon", { points: steps(v.chance, x, y), fill: "c1", "fill-opacity": 0.45, stroke: "c1", "stroke-width": 1 }));
    g.appendChild(WK.h("polygon", { points: steps(v.part, x, y), fill: "c3", "fill-opacity": 0.3, stroke: "c3", "stroke-width": 1.2 }));
    const xm = x(v.m);
    g.appendChild(WK.h("line", { x1: xm, x2: xm, y1: T, y2: H - B, stroke: "c1", "stroke-dasharray": "4 3", "stroke-width": 1.2 }));
    if (Math.max(...v.part) > top) text(bars, W - R - 4, T + 12, "the amber bars run off the top", "end", "c3", 11);
    swatch(bars, L + 40, "c1", `Nₙ, the coin: heads ${pctLabel(p)}, middle ${v.m.toLocaleString("en-US")}`, 0.45);
    swatch(bars, L + 360, "c3", `the coin of the mean: heads ${pctLabel(v.t)}`, 0.3);
  }

  function drawZ(n, f, p, v, top) {
    WK.clear(zs);
    const H = H_Z;
    const y = chanceAxis(zs, top, H);
    const d = v.worth.map((w) => w / Math.LN10);
    // The counts that hold nearly every gambler fix the range, with the start and the mean in it.
    const held = v.chance.map((c, h) => [c, h]).filter(([c]) => c > 1e-5).map(([, h]) => d[h]);
    const meanD = v.logMean / Math.LN10;
    const fin = [...held, 0, meanD].filter(Number.isFinite);
    let lo = Math.min(...fin);
    let hi = Math.max(...fin);
    const pad = Math.max(0.3, 0.06 * (hi - lo));
    lo -= pad;
    hi += pad;
    if (hi - lo < 2) {
      const c = (hi + lo) / 2;
      lo = c - 1;
      hi = c + 1;
    }
    const x = WK.lin([lo, hi], [L + 30, W - R]);
    for (const k of decadeTicks(lo, hi)) {
      zs.appendChild(WK.h("line", { x1: x(k), x2: x(k), y1: T, y2: H - B, stroke: "rule", "stroke-width": 1 }));
      text(zs, x(k), H - B + 16, tens(Math.round(k)));
    }
    text(zs, (L + W - R) / 2, H - 4, "what a dollar becomes, Zₙ (log scale)");
    const g = clip(zs, "countlab-z", H);
    g.appendChild(WK.h("line", { x1: x(0), x2: x(0), y1: T, y2: H - B, stroke: "ink", "stroke-dasharray": "4 3", "stroke-width": 1 }));
    if (f <= 0) {
      // every count is worth the dollar: one stick that holds every gambler
      g.appendChild(WK.h("line", { x1: x(0), x2: x(0), y1: y(0), y2: T, stroke: "c1", "stroke-width": 3 }));
      text(zs, x(0) + 8, T + 12, "stake 0: every count leaves the dollar as it was, chance 1", "start", "c1", 11);
    } else {
      // all in, every count but n is worth 0: one stick at the left edge
      const broke = f >= 1 ? 1 - v.chance[n] : 0;
      if (broke > 0) {
        zs.appendChild(WK.h("line", { x1: L + 12, x2: L + 12, y1: y(0), y2: y(Math.min(broke, top)), stroke: "c1", "stroke-width": 3 }));
        text(zs, L + 12, H - B + 16, "0");
        // Those who throw only heads keep 2^n. Their share can be too small to move a percentage,
        // and "100% hold 0" would be false, so then the label names the share that is left.
        const kept = { p: v.chance[n], q: 1 - v.chance[n], logp: n * Math.log(p), logq: Math.log1p(-v.chance[n]) };
        const said = pctLabel(broke) === "100%" ? `all in: every gambler holds 0 but the share ${fmtChance(kept)} who throw only heads` : `all in: ${pctLabel(broke)} of the gamblers hold 0`;
        text(zs, L + 20, T + 12, said, "start", "c1", 11);
      }
      v.chance.forEach((c, h) => {
        if (!Number.isFinite(d[h]) || c < 1e-7) return;
        const xh = x(d[h]);
        g.appendChild(WK.h("line", { x1: xh, x2: xh, y1: y(0), y2: y(Math.min(c, top)), stroke: "c1", "stroke-width": n <= 50 ? 2.5 : 1.2 }));
      });
    }
    // the middle and the mean
    if (Number.isFinite(v.logMiddle)) {
      const xm = x(v.logMiddle / Math.LN10);
      g.appendChild(WK.h("line", { x1: xm, x2: xm, y1: T, y2: H - B, stroke: "c1", "stroke-dasharray": "4 3", "stroke-width": 1.2 }));
    }
    const xa = x(meanD);
    g.appendChild(WK.h("line", { x1: xa, x2: xa, y1: T, y2: H - B, stroke: "c3", "stroke-dasharray": "6 4", "stroke-width": 1.8 }));
    zs.appendChild(WK.h("line", { x1: L + 40, x2: L + 58, y1: 8, y2: 8, stroke: "c1", "stroke-dasharray": "4 3", "stroke-width": 1.5 }));
    text(zs, L + 62, 12, "the gambler in the middle", "start", "c1");
    zs.appendChild(WK.h("line", { x1: L + 250, x2: L + 268, y1: 8, y2: 8, stroke: "c3", "stroke-dasharray": "6 4", "stroke-width": 1.8 }));
    text(zs, L + 272, 12, "the mean", "start", "c3");
    zs.appendChild(WK.h("line", { x1: L + 360, x2: L + 378, y1: 8, y2: 8, stroke: "ink", "stroke-dasharray": "4 3", "stroke-width": 1 }));
    text(zs, L + 382, 12, "the starting dollar", "start");
  }

  function drawStake(n, f, p, v) {
    WK.clear(stake);
    const H = H_STAKE;
    const x = WK.lin([0, 1], [L, W - R]);
    const fs = [];
    for (let i = 0; i <= 400; i++) fs.push(i / 400);
    const mean = fs.map((s) => logMean(n, s, p) / Math.LN10);
    const mid = fs.map((s) => middleAt(n, v.m, s) / Math.LN10);
    const hi = Math.max(1, Math.ceil(Math.max(...mean, ...mid.filter(Number.isFinite))));
    const lo = Math.min(-1, Math.floor(-0.6 * hi));
    const y = WK.lin([lo, hi], [H - B, T]);
    for (const k of decadeTicks(lo, hi)) {
      stake.appendChild(WK.h("line", { x1: L, x2: W - R, y1: y(k), y2: y(k), stroke: "rule", "stroke-width": 1 }));
      text(stake, L - 6, y(k) + 4, tens(Math.round(k)), "end");
    }
    for (let k = 0; k <= 10; k += 2) {
      stake.appendChild(WK.h("line", { x1: x(k / 10), x2: x(k / 10), y1: T, y2: H - B, stroke: "rule", "stroke-width": 1 }));
      text(stake, x(k / 10), H - B + 16, k * 10 + "%");
    }
    text(stake, (L + W - R) / 2, H - 4, "stake, f");
    text(stake, 4, 12, `after ${n.toLocaleString("en-US")} tosses`, "start");
    const g = clip(stake, "countlab-stake", H);
    g.appendChild(WK.h("line", { x1: L, x2: W - R, y1: y(0), y2: y(0), stroke: "ink", "stroke-dasharray": "4 3", "stroke-width": 1 }));
    for (const points of runs(fs, mean, x, y)) g.appendChild(WK.h("polyline", { points, fill: "none", stroke: "c3", "stroke-width": 2.2 }));
    for (const points of runs(fs, mid, x, y)) g.appendChild(WK.h("polyline", { points, fill: "none", stroke: "c1", "stroke-width": 2.2 }));
    // the top of the middle's hill
    const top = middleTop(n, v.m);
    const yt = y(middleAt(n, v.m, top) / Math.LN10);
    g.appendChild(WK.h("line", { x1: x(top), x2: x(top), y1: y(lo), y2: yt, stroke: "c1", "stroke-dasharray": "3 3", "stroke-width": 1 }));
    // your stake
    const xf = x(f);
    stake.appendChild(WK.h("line", { x1: xf, x2: xf, y1: T, y2: H - B, stroke: "ink", "stroke-width": 1, "stroke-opacity": 0.6 }));
    stake.appendChild(WK.h("circle", { cx: xf, cy: y(logMean(n, f, p) / Math.LN10), r: 4.5, fill: "c3" }));
    if (Number.isFinite(v.logMiddle) && v.logMiddle / Math.LN10 >= lo) stake.appendChild(WK.h("circle", { cx: xf, cy: y(v.logMiddle / Math.LN10), r: 4.5, fill: "c1" }));
    const lx = L + 130;
    stake.appendChild(WK.h("line", { x1: lx, x2: lx + 18, y1: 8, y2: 8, stroke: "c3", "stroke-width": 2.2 }));
    text(stake, lx + 22, 12, "the mean", "start", "c3");
    stake.appendChild(WK.h("line", { x1: lx + 100, x2: lx + 118, y1: 8, y2: 8, stroke: "c1", "stroke-width": 2.2 }));
    text(stake, lx + 122, 12, `the gambler in the middle, top at ${pctLabel(top)}`, "start", "c1");
  }

  function draw() {
    const n = NS[nS.get()];
    const p = pS.get();
    const f = fS.get();
    const { view, values, hints } = countTiles(n, f, p);
    const top = 1.6 * Math.max(...view.chance);
    drawBars(n, p, view, top);
    drawZ(n, f, p, view, top);
    drawStake(n, f, p, view);
    tiles.forEach(({ st, hint }, i) => {
      st.set(values[i]);
      if (hint) hint.textContent = hints[i];
    });
  }

  draw();
  // a hook for the browser checks: the settings and what the tiles read
  frame.root.fgN = {
    set: (n, P = {}) => {
      if ("p" in P) pS.set(P.p, true);
      if ("f" in P) fS.set(P.f, true);
      nS.set(NS.indexOf(n), true);
      draw();
    },
    tiles: () => tiles.map(({ st }) => st.root.querySelector(".widget-stat-value").textContent),
  };
  return frame.root;
}
