// nlab.js: the drawing of the "As n grows" labs. The numbers come from nkit.js, which
// check_nlab.mjs checks; this file only shows them. A page mounts its lab in an OJS cell:
//
//   import {nLab} from "../../series/favorable-games/widgets/nlab.js"
//   nLab("1.1")
//
// It needs the widget kit (window.WK), which every post loads.

import { SPECS, niceNs, curveNs, WORLD_GDP } from "./nkit.js";

const W = 720;
const L = 58;
const R = 26;
const T = 26;
const B = 34;
const HEIGHT = { log: 240, prob: 170, lin: 220 };

const SUP = { "-": "⁻", 0: "⁰", 1: "¹", 2: "²", 3: "³", 4: "⁴", 5: "⁵", 6: "⁶", 7: "⁷", 8: "⁸", 9: "⁹" };
const sup = (k) => String(k).split("").map((c) => SUP[c]).join("");
const tens = (k) => (k === 0 ? "1" : k === 1 ? "10" : "10" + sup(k));

// Polyline runs of the finite points; a run ends where a value is not finite (a fortune
// of 0 has the log -Infinity). The panel's clip path trims what leaves the chart.
function runs(xs, vs, x, y) {
  const out = [];
  let cur = [];
  for (let i = 0; i < xs.length; i++) {
    const v = vs[i];
    if (Number.isFinite(v)) cur.push(`${x(xs[i]).toFixed(1)},${y(v).toFixed(1)}`);
    else {
      if (cur.length > 1) out.push(cur.join(" "));
      cur = [];
    }
  }
  if (cur.length > 1) out.push(cur.join(" "));
  return out;
}

// Ticks on a log panel, in decades: every decade if the span is short, else round steps.
function decadeTicks(lo, hi) {
  const span = hi - lo;
  const step = [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000].find((s) => span / s <= 6) || 10000;
  const out = [];
  for (let k = Math.ceil(lo / step) * step; k <= hi + 1e-9; k += step) out.push(k);
  return out;
}

export function nLab(id) {
  const WK = window.WK;
  const spec = SPECS[id];
  const frame = WK.frame({ title: spec.title, note: spec.note });
  // a spec may name its own stops, such as a day and a week of half-hours
  const ns = spec.n.stops ?? niceNs(spec.n.max);
  const xs = curveNs(spec.n.max);
  const start = Math.max(0, ns.indexOf(spec.n.value));
  const nS = WK.slider({ label: spec.n.label, min: 0, max: ns.length - 1, step: 1, value: start, fmt: (i) => (spec.n.fmt ? spec.n.fmt(ns[i]) : ns[i].toLocaleString("en-US")), oninput: draw });
  const sliders = spec.params.map((s) => ({ key: s.key, s: WK.slider({ ...s, oninput: () => draw(true) }) }));
  frame.controls.append(nS.root, ...sliders.map((s) => s.s.root));
  const svgs = spec.panels.map((panel) => WK.svg(W, HEIGHT[panel.kind]));
  const clipIds = spec.panels.map((_, i) => `nlab-${id.replace(/\W/g, "-")}-${i}`);
  frame.body.append(...svgs);
  const tiles = spec.tiles.map((t) => {
    const st = WK.stat({ label: t.label, value: "–", hint: " " });
    return { t, st, hint: st.root.querySelector(".widget-note") };
  });
  frame.stats.append(...tiles.map((t) => t.st.root));

  const text = (svg, x, y, s, anchor = "middle", fill = "muted", size = 12) =>
    svg.appendChild(WK.h("text", { x, y, "text-anchor": anchor, "font-size": size, fill }, s));
  const xMax = Math.log10(spec.n.max);
  const x = WK.lin([0, xMax], [L, W - R]);

  let cache = null; // the curves, worked out again only when a slider other than n moves

  function settings() {
    const P = {};
    for (const { key, s } of sliders) P[key] = s.get();
    return P;
  }

  // per panel: the series, the paths and the band, at every n of the curve
  function curves(P) {
    return spec.panels.map((panel) => ({
      series: panel.series.map((s) => xs.map((n) => s.f(n, P))),
      paths: panel.paths ? panel.paths(P, xs) : [],
      band: panel.band ? xs.map((n) => panel.band.f(n, P)) : null,
    }));
  }

  function drawPanel(svg, panel, data, n, P, clipId) {
    const values = data.series;
    // a dashed line across the panel, fixed or set by the sliders (such as the goal of a race)
    const hv = panel.hlineOf ? panel.hlineOf(P) : panel.hline;
    WK.clear(svg);
    const H = HEIGHT[panel.kind];
    let lo;
    let hi;
    let toY = (v) => v;
    if (panel.kind === "prob") {
      lo = 0;
      hi = 1;
    } else if (panel.range) {
      // a fixed range; on a log panel it is in powers of ten, and the values are natural logs
      [lo, hi] = panel.range(P);
      if (panel.kind === "log") toY = (v) => v / Math.LN10;
    } else {
      // A log panel fits the money up to the n on the slider, so the curves leave through
      // the top past it: drawn to n = 10,000 at once, a fortune of 10^800 flattens the rest.
      const upto = (arr) => (panel.kind === "log" ? arr.filter((_, i) => xs[i] <= n) : arr);
      const now = [...panel.series.map((s) => s.f(n, P)), ...(panel.band ? panel.band.f(n, P) : []), ...(panel.kind === "log" && hv !== undefined ? [hv] : [])];
      const finite = [...values.flatMap(upto), ...(data.band ? upto(data.band).flat() : []), ...now].filter(Number.isFinite);
      if (panel.kind === "log") {
        const d = finite.length ? finite.map((v) => v / Math.LN10) : [0];
        lo = Math.min(0, ...d);
        hi = Math.max(0, ...d);
        if (hi - lo < 2) {
          lo = Math.floor(lo - 0.5);
          hi = Math.ceil(hi + 0.5);
        }
        toY = (v) => v / Math.LN10;
      } else {
        lo = Math.min(...finite, hv ?? Infinity);
        hi = Math.max(...finite, hv ?? -Infinity);
        const pad = (hi - lo) * 0.06 || 0.01;
        lo -= pad;
        hi += pad;
      }
    }
    const y = WK.lin([lo, hi], [H - B, T]);
    const ticks = panel.kind === "prob" ? [0, 0.25, 0.5, 0.75, 1] : panel.kind === "log" ? decadeTicks(lo, hi) : WK.ticks(lo, hi, 5);
    for (const v of ticks) {
      svg.appendChild(WK.h("line", { x1: L, x2: W - R, y1: y(v), y2: y(v), stroke: "rule", "stroke-width": 1 }));
      const label = panel.kind === "log" ? tens(Math.round(v)) : panel.kind === "prob" ? String(v) : (v < 0 ? "−" : "") + String(Math.abs(Number(v.toPrecision(6))));
      text(svg, L - 6, y(v) + 4, label, "end");
    }
    for (let k = 0; k <= xMax; k++) {
      svg.appendChild(WK.h("line", { x1: x(k), x2: x(k), y1: T, y2: H - B, stroke: "rule", "stroke-width": 1 }));
      // a label too wide to sit centred on the last line, such as 1,000,000, ends at the edge
      const s = Math.pow(10, k).toLocaleString("en-US");
      if (x(k) + s.length * 3.4 > W - 2) text(svg, W - 2, H - B + 16, s, "end");
      else text(svg, x(k), H - B + 16, s);
    }
    // spec.n.axis names the x axis when n counts something other than tosses
    text(svg, (L + W - R) / 2, H - 4, `${spec.n.axis ?? "tosses, n"} (log scale)`);
    text(svg, 4, 12, panel.label, "start");
    if (hv !== undefined && Number.isFinite(hv)) {
      const v = panel.kind === "log" ? hv / Math.LN10 : hv;
      svg.appendChild(WK.h("line", { x1: L, x2: W - R, y1: y(v), y2: y(v), stroke: "ink", "stroke-dasharray": "4 3", "stroke-width": 1 }));
    }
    // A fortune of a dollar that passes this line is more than the world produces in a year.
    const world = Math.log10(WORLD_GDP);
    if (panel.world && world <= hi) {
      svg.appendChild(WK.h("line", { x1: L, x2: W - R, y1: y(world), y2: y(world), stroke: "muted", "stroke-dasharray": "1 3", "stroke-width": 1.5 }));
      text(svg, L + 6, y(world) - 5, "world GDP in 2025, about $117 trillion", "start", "muted", 11);
    }
    const lx = xs.map((m) => Math.log10(m));
    svg.appendChild(WK.h("defs", {}, WK.h("clipPath", { id: clipId }, WK.h("rect", { x: L, y: T, width: W - R - L, height: H - B - T }))));
    const inside = WK.h("g", { "clip-path": `url(#${clipId})` });
    svg.appendChild(inside);
    if (data.band) {
      const up = [];
      const down = [];
      data.band.forEach(([a, b], i) => {
        up.push(`${x(lx[i]).toFixed(1)},${y(toY(b)).toFixed(1)}`);
        down.unshift(`${x(lx[i]).toFixed(1)},${y(toY(a)).toFixed(1)}`);
      });
      inside.appendChild(WK.h("polygon", { points: [...up, ...down].join(" "), fill: panel.band.colour, "fill-opacity": 0.16, stroke: "none" }));
    }
    for (const path of data.paths)
      for (const points of runs(lx, path, x, y))
        inside.appendChild(WK.h("polyline", { points, fill: "none", stroke: "c1", "stroke-opacity": 0.35, "stroke-width": 1 }));
    let legend = Math.max(L + 150, 4 + 6.4 * panel.label.length + 28);
    panel.series.forEach((s, j) => {
      const vs = values[j].map(toY);
      for (const points of runs(lx, vs, x, y))
        inside.appendChild(WK.h("polyline", { points, fill: "none", stroke: s.colour, "stroke-width": 2.2, "stroke-dasharray": s.dash ? "6 4" : null }));
      const now = toY(s.f(n, P));
      if (Number.isFinite(now) && now >= lo - 1e-9 && now <= hi + 1e-9)
        svg.appendChild(WK.h("circle", { cx: x(Math.log10(n)), cy: y(now), r: 4.5, fill: s.colour }));
      const label = now === -Infinity ? `${s.label}: 0 here, off the bottom` : s.label;
      svg.appendChild(WK.h("line", { x1: legend, x2: legend + 18, y1: 8, y2: 8, stroke: s.colour, "stroke-width": 2.2, "stroke-dasharray": s.dash ? "6 4" : null }));
      text(svg, legend + 22, 12, label, "start", s.colour);
      legend += 32 + 6.6 * label.length;
    });
    const xn = x(Math.log10(n));
    svg.appendChild(WK.h("line", { x1: xn, x2: xn, y1: T, y2: H - B, stroke: "ink", "stroke-width": 1, "stroke-opacity": 0.6 }));
  }

  function draw(again) {
    const n = ns[nS.get()];
    const P = settings();
    if (again || !cache) cache = curves(P);
    spec.panels.forEach((panel, i) => drawPanel(svgs[i], panel, cache[i], n, P, clipIds[i]));
    for (const { t, st, hint } of tiles) {
      st.set(t.value(n, P));
      if (!hint) continue;
      hint.textContent = t.limit ? "as n grows: " + t.limit(P) : t.hint ? t.hint(P) : "";
      // a tile of money says so once a dollar has become more than the world's GDP for a year
      if (t.log && t.log(n, P) > Math.log(WORLD_GDP)) hint.textContent += ". Already more than the world's GDP for a year.";
    }
  }

  draw(true);
  // a hook for the browser checks: the settings and what the tiles read
  frame.root.fgN = {
    set: (n, P = {}) => {
      for (const { key, s } of sliders) if (key in P) s.set(P[key], true);
      nS.set(ns.indexOf(n), true);
      draw(true);
    },
    tiles: () => tiles.map(({ st }) => st.root.querySelector(".widget-stat-value").textContent),
  };
  return frame.root;
}
