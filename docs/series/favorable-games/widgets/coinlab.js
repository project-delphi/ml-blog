// coinlab.js: the drawing of Part 1's lab, "One coin, a hundred gamblers". The numbers come
// from favkit.js (labSummary), which check_part1.mjs checks; this file only shows them.
// A post mounts the lab in an OJS cell:
//
//   import {coinLab} from "../../series/favorable-games/widgets/coinlab.js"
//   coinLab()                 // the fortunes, and under them the growth rate of every stake
//   coinLab({curve: false})   // the fortunes only, for a page that has no growth rate yet
//   coinLab({mean: false})    // without the expected fortune, for a page that has not met it
//
// It needs the widget kit (window.WK), which every post loads.

import { labSummary, coinGrowth, fmtMultiple, growthAxes } from "./favkit.js";

const N = 500;
const G = 100;
const W = 720;
const L = 54;
const R = 16;
const T = 14;
const B = 36;

const NOTE_PATHS =
  " of 100 gamblers who stake the fraction f on heads at every toss, at even money. The dashed line is where everyone started, and the bold line is the gambler who finishes in the middle of the hundred.";
const NOTE_CURVE =
  " Bottom: the growth rate μ(f; p) of every stake on this coin. The dot is your stake. When its growth rate is too low to fit in the panel, an arrow on the edge shows where it went.";
const NOTE_MEAN =
  " The expected fortune counts every way the 500 tosses could land, and not only the hundred runs drawn here.";

// A curve as polyline runs, cut where it drops below `floor`: a run ends on the floor
// where the curve crosses it, and the next run starts where it comes back.
function runs(xs, vs, floor, x, y) {
  const out = [];
  let cur = [];
  for (let i = 0; i < xs.length; i++) {
    const v = vs[i];
    if (i > 0 && (vs[i - 1] >= floor) !== (v >= floor)) {
      const xc = xs[i - 1] + ((floor - vs[i - 1]) / (v - vs[i - 1])) * (xs[i] - xs[i - 1]);
      cur.push(`${x(xc).toFixed(1)},${y(floor).toFixed(1)}`);
      if (v < floor) {
        if (cur.length > 1) out.push(cur.join(" "));
        cur = [];
      }
    }
    if (v >= floor) cur.push(`${x(xs[i]).toFixed(1)},${y(v).toFixed(1)}`);
  }
  if (cur.length > 1) out.push(cur.join(" "));
  return out;
}

export function coinLab({ curve = true, mean = true, stake = 0.2, chance = 0.6 } = {}) {
  const WK = window.WK;
  const frame = WK.frame({
    title: "One coin, a hundred gamblers",
    note: (curve ? "Top: the fortunes" + NOTE_PATHS + NOTE_CURVE : "The fortunes" + NOTE_PATHS) + (mean ? NOTE_MEAN : ""),
  });
  const pS = WK.slider({ label: "Chance of heads, p", min: 0.5, max: 0.75, step: 0.01, value: chance, fmt: (v) => v.toFixed(2), oninput: draw });
  const fS = WK.slider({ label: "Stake, f", min: 0, max: 0.95, step: 0.01, value: stake, fmt: (v) => v.toFixed(2), oninput: draw });
  frame.controls.append(pS.root, fS.root);
  const top = WK.svg(W, 270);
  const bottom = curve ? WK.svg(W, 210) : null;
  frame.body.append(top);
  if (bottom) frame.body.append(bottom);
  const tile = (label) => WK.stat({ label, value: "–" });
  const tiles = {
    ...(mean ? { mean: tile("Expected fortune after 500 tosses") } : {}),
    median: tile("Fortune of the gambler in the middle"),
    below: tile("Gamblers below where they started"),
  };
  if (curve) tiles.growth = tile("Growth per toss, μ(f; p)");
  frame.stats.append(...Object.values(tiles).map((t) => t.root));
  const sup = (k) =>
    String(k)
      .split("")
      .map((c) => "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"["-0123456789".indexOf(c)])
      .join("");
  // s is a string, or a list of strings and <tspan>s
  const text = (svg, x, y, s, anchor = "middle", fill = "muted") =>
    svg.appendChild(WK.h("text", { x, y, "text-anchor": anchor, "font-size": 12, fill }, s));
  const sub = (s) => WK.h("tspan", { "baseline-shift": "sub", "font-size": 9 }, s);

  function drawPaths(s) {
    WK.clear(top);
    const H = 270;
    const ts = [];
    for (let t = 0; t <= N; t += 5) ts.push(t);
    const decades = s.paths.map((path) => ts.map((t) => path[t] / Math.LN10));
    let hi = 1;
    let lo = -1;
    for (const d of decades)
      for (const v of d) {
        hi = Math.max(hi, v);
        lo = Math.min(lo, v);
      }
    const offBottom = lo < -10;
    hi = Math.ceil(hi);
    lo = Math.max(-10, Math.floor(lo));
    const x = WK.lin([0, N], [L, W - R]);
    const y = WK.lin([lo, hi], [H - B, T]);
    for (const k of WK.ticks(lo, hi, 5)) {
      if (!Number.isInteger(k)) continue;
      top.appendChild(WK.h("line", { x1: L, x2: W - R, y1: y(k), y2: y(k), stroke: "rule", "stroke-width": 1 }));
      text(top, L - 6, y(k) + 4, k === 0 ? "1" : "10" + sup(k), "end");
    }
    for (const t of [0, 100, 200, 300, 400, 500]) text(top, x(t), H - B + 16, String(t));
    text(top, (L + W - R) / 2, H - 4, "tosses");
    text(top, 4, 10, "fortune, as a multiple of the starting money", "start");
    const line = (d, attrs) => {
      for (const points of runs(ts, d, lo, x, y)) top.appendChild(WK.h("polyline", { points, fill: "none", ...attrs }));
    };
    decades.forEach((d, k) => {
      if (k !== s.medianPath) line(d, { stroke: "c1", "stroke-opacity": 0.25, "stroke-width": 1 });
    });
    top.appendChild(WK.h("line", { x1: L, x2: W - R, y1: y(0), y2: y(0), stroke: "ink", "stroke-dasharray": "4 3", "stroke-width": 1 }));
    line(decades[s.medianPath], { stroke: "c2", "stroke-width": 2.5 });
    if (offBottom) text(top, L + 4, y(lo) - 5, "lower paths run off the bottom", "start");
  }

  function drawCurve(p, f, s) {
    WK.clear(bottom);
    const H = 210;
    // both axes follow p: y fits the peak, x the fractions where growth is positive
    const { xMax, yMin, yMax, xTicks, xDigits } = growthAxes(p);
    const x = WK.lin([0, xMax], [L, W - R]);
    const y = WK.lin([yMin, yMax], [H - B, T]);
    const tk = WK.ticks(yMin, yMax, 4);
    const dp = Math.max(0, Math.ceil(-Math.log10(tk.length > 1 ? tk[1] - tk[0] : yMax) - 1e-9));
    const num = (v) => (v < 0 ? "−" : "") + Math.abs(v).toFixed(dp);
    for (const v of tk) {
      bottom.appendChild(WK.h("line", { x1: L, x2: W - R, y1: y(v), y2: y(v), stroke: "rule", "stroke-width": 1 }));
      text(bottom, L - 6, y(v) + 4, num(v), "end");
    }
    // "0", not "0.0", at the origin: the wider label touches the lowest y label
    for (const v of xTicks) text(bottom, x(v), H - B + 16, v === 0 ? "0" : v.toFixed(xDigits));
    text(bottom, (L + W - R) / 2, H - 4, "stake, f");
    text(bottom, 4, 10, "growth rate, μ(f; p)", "start");
    bottom.appendChild(WK.h("line", { x1: L, x2: W - R, y1: y(0), y2: y(0), stroke: "ink", "stroke-width": 1 }));
    const gs = [];
    const ws = [];
    for (let i = 0; i <= 380; i++) {
      gs.push((xMax * i) / 380);
      ws.push(coinGrowth((xMax * i) / 380, p));
    }
    for (const points of runs(gs, ws, yMin, x, y)) bottom.appendChild(WK.h("polyline", { points, fill: "none", stroke: "c1", "stroke-width": 2 }));
    if (s.kelly > 0) {
      const xk = x(s.kelly);
      const xc = x(s.critical);
      const yk = y(coinGrowth(s.kelly, p));
      bottom.appendChild(WK.h("line", { x1: xk, x2: xk, y1: y(0), y2: yk, stroke: "c1", "stroke-dasharray": "3 3" }));
      text(bottom, xk + 6, yk - 6, `Kelly fraction f* = ${s.kelly.toFixed(2)}`, "start", "c1");
      bottom.appendChild(WK.h("circle", { cx: xc, cy: y(0), r: 4, fill: "c3" }));
      // right of the marker and above the axis, where the curve is below it; near the
      // right edge, left of it and below the axis, where the curve is above it
      const room = xc < W - R - 190;
      text(bottom, room ? xc + 6 : xc - 6, room ? y(0) - 6 : y(0) + 16, ["the brink f", sub("c"), ` = ${s.critical.toFixed(3)}`], room ? "start" : "end", "c3");
    }
    const xf = x(f);
    const yb = y(yMin);
    if (f > xMax + 1e-9) {
      // past the right edge, where the curve is always below the panel too: an arrow in
      // the bottom corner pointing right, and the tile gives the value
      const xe = W - R;
      bottom.appendChild(WK.h("path", { d: `M${xe - 10},${(yb - 12).toFixed(1)} L${xe - 10},${yb.toFixed(1)} L${xe},${(yb - 6).toFixed(1)} Z`, fill: "c2" }));
    } else if (s.growth >= yMin) {
      bottom.appendChild(WK.h("circle", { cx: xf, cy: y(s.growth), r: 5.5, fill: "c2" }));
    } else {
      // below the panel: an arrow on the bottom edge, and the tile gives the value
      bottom.appendChild(WK.h("path", { d: `M${(xf - 6).toFixed(1)},${(yb - 10).toFixed(1)} L${(xf + 6).toFixed(1)},${(yb - 10).toFixed(1)} L${xf.toFixed(1)},${yb.toFixed(1)} Z`, fill: "c2" }));
    }
  }

  function draw() {
    const p = pS.get();
    const f = fS.get();
    const s = labSummary(p, f, G, N, 1961);
    if (mean) tiles.mean.set(fmtMultiple(s.meanLog));
    tiles.median.set(fmtMultiple(s.medianLog));
    tiles.below.set(`${s.belowStart} of ${G}`);
    if (curve) {
      tiles.growth.set((s.growth >= 0 ? "+" : "−") + Math.abs(s.growth).toFixed(4));
      drawCurve(p, f, s);
    }
    drawPaths(s);
  }
  draw();
  return frame.root;
}
