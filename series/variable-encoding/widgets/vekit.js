/* series/variable-encoding/widgets/vekit.js -- drawing helpers shared by the
 * Variable Encoding widgets, on top of widget-kit (one global, `VE`).
 *
 * Every part draws the same three things: the encoded matrix a model receives
 * (`heat`), training curves with a band for the seed-to-seed range (`lines`),
 * and the scorecard (`bars`, `confusion`). Colours are widget-kit tokens, so
 * the light/dark toggle repaints everything without a redraw.
 *
 * Posts load it after the kit:
 *   <script src="../../series/variable-encoding/widgets/vekit.js"></script>
 * and the series landing page lists it under `resources:` so the render copies
 * it to docs/.
 */
"use strict";

var VE = (function () {
  var h = function () { return WK.h.apply(null, arguments); };

  function num(x, d) { return Number(x).toFixed(d === undefined ? 3 : d); }

  /** "0.649 (0.641–0.658)" from {mean, lo, hi}. */
  function range(s, d) {
    return num(s.mean, d) + " (" + num(s.lo, d) + "–" + num(s.hi, d) + ")";
  }

  /** The encoded matrix: one row per example, one cell per column.
   *  opts: {rows: [label], cols: [label], values: [[v]], width, cell} */
  function heat(opts) {
    var rows = opts.rows, cols = opts.cols, vals = opts.values;
    var left = opts.left || 150, top = opts.top || 96;
    var width = opts.width || 640;
    // Room on the right for the last rotated header. The SVG scales to its box, so W
    // never drops below the requested width: a one-column matrix keeps the same text
    // size as a wide one instead of being blown up to fill the panel.
    var cw = Math.max(4, Math.min(56, (width - left - 60) / cols.length));
    var ch = opts.cell || 24;
    var W = Math.max(width, left + cw * cols.length + 60), H = top + ch * rows.length + 8;
    var svg = WK.svg(W, H, { "aria-label": opts.label || "Encoded matrix" });
    var maxAbs = 0;
    vals.forEach(function (r) { r.forEach(function (v) { maxAbs = Math.max(maxAbs, Math.abs(v)); }); });
    maxAbs = maxAbs || 1;
    var showText = cw >= 26;
    var showHead = cw >= 9;
    cols.forEach(function (c, j) {
      if (!showHead && j % Math.ceil(9 / cw) !== 0) return;
      var x = left + j * cw + cw / 2;
      // One column gets a level header; many get rotated ones so they don't collide.
      svg.appendChild(h("text", cols.length === 1
        ? { x: x, y: top - 8, "font-size": 10, fill: "muted", "text-anchor": "middle", text: c }
        : { x: x, y: top - 6, "font-size": 10, fill: "muted",
            transform: "rotate(-55 " + x + " " + (top - 6) + ")", text: c }));
    });
    rows.forEach(function (r, i) {
      var y = top + i * ch;
      svg.appendChild(h("text", { x: left - 8, y: y + ch / 2 + 4, "text-anchor": "end",
        "font-size": 11, fill: "ink", text: r }));
      vals[i].forEach(function (v, j) {
        var a = Math.abs(v) / maxAbs;
        svg.appendChild(h("rect", { x: left + j * cw + 0.5, y: y + 0.5, width: cw - 1, height: ch - 1,
          fill: v < 0 ? "c4" : "c1", "fill-opacity": v === 0 ? 0 : 0.15 + 0.85 * a,
          stroke: "rule", "stroke-width": 0.5 }));
        if (showText) {
          svg.appendChild(h("text", { x: left + j * cw + cw / 2, y: y + ch / 2 + 4,
            "text-anchor": "middle", "font-size": 9.5,
            fill: a > 0.55 ? "paper" : "ink", text: fmtCell(v) }));
        }
      });
    });
    return svg;
  }

  function fmtCell(v) {
    if (Number.isInteger(v)) return String(v);
    return Math.abs(v) >= 10 ? v.toFixed(0) : v.toFixed(2);
  }

  /** Line chart with optional bands.
   *  opts: {series: [{label, token, x: [], y: [], lo: [], hi: [], strong}], xlabel, ylabel,
   *         width, height, ylim: [lo, hi], legend: true, vline: x} */
  function lines(opts) {
    var W = opts.width || 640, H = opts.height || 280;
    // The legend column is as wide as its longest label (about 6.2 px a character at 11 px).
    var longest = Math.max.apply(null, opts.series.map(function (s) { return s.label.length; }));
    var m = { l: 56, r: opts.legend === false ? 16 : Math.max(150, 40 + 6.2 * longest), t: 14, b: 40 };
    var svg = WK.svg(W, H, { "aria-label": opts.label || opts.ylabel || "Line chart" });
    var xs = [], ys = [];
    opts.series.forEach(function (s) {
      xs = xs.concat(s.x);
      ys = ys.concat(s.lo || s.y, s.hi || s.y);
    });
    var x0 = Math.min.apply(null, xs), x1 = Math.max.apply(null, xs);
    var y0 = opts.ylim ? opts.ylim[0] : Math.min.apply(null, ys);
    var y1 = opts.ylim ? opts.ylim[1] : Math.max.apply(null, ys);
    if (!opts.ylim) { var pad = (y1 - y0) * 0.06 || 0.01; y0 -= pad; y1 += pad; }
    var X = WK.lin([x0, x1], [m.l, W - m.r]), Y = WK.lin([y0, y1], [H - m.b, m.t]);
    axes(svg, X, Y, W, H, m, opts.xlabel, opts.ylabel, x0, x1, y0, y1);
    opts.series.forEach(function (s) {
      var clip = function (v) { return Math.max(y0, Math.min(y1, v)); };
      if (s.lo && s.hi) {
        var pts = s.x.map(function (x, i) { return X(x) + "," + Y(clip(s.hi[i])); })
          .concat(s.x.slice().reverse().map(function (x, k) {
            var i = s.x.length - 1 - k; return X(x) + "," + Y(clip(s.lo[i]));
          }));
        svg.appendChild(h("polygon", { points: pts.join(" "), fill: s.token,
          "fill-opacity": s.strong === false ? 0.06 : 0.18, stroke: "none" }));
      }
      var d = s.x.map(function (x, i) { return (i ? "L" : "M") + X(x) + " " + Y(clip(s.y[i])); }).join(" ");
      svg.appendChild(h("path", { d: d, fill: "none", stroke: s.token,
        "stroke-width": s.strong === false ? 1.2 : 2.4,
        "stroke-opacity": s.strong === false ? 0.45 : 1,
        "stroke-dasharray": s.dash || null }));
    });
    if (opts.vline !== undefined) {
      svg.appendChild(h("line", { x1: X(opts.vline), x2: X(opts.vline), y1: m.t, y2: H - m.b,
        stroke: "ink", "stroke-width": 1, "stroke-dasharray": "4 3" }));
    }
    if (opts.legend !== false) {
      opts.series.forEach(function (s, i) {
        var y = m.t + 10 + i * 18, x = W - m.r + 12;
        svg.appendChild(h("line", { x1: x, x2: x + 18, y1: y, y2: y, stroke: s.token,
          "stroke-width": s.strong === false ? 1.2 : 2.4, "stroke-opacity": s.strong === false ? 0.5 : 1,
          "stroke-dasharray": s.dash || null }));
        svg.appendChild(h("text", { x: x + 24, y: y + 4, "font-size": 11,
          fill: s.strong === false ? "muted" : "ink", "font-weight": s.strong === false ? null : 600,
          text: s.label }));
      });
    }
    return svg;
  }

  function axes(svg, X, Y, W, H, m, xlabel, ylabel, x0, x1, y0, y1) {
    WK.ticks(y0, y1, 5).forEach(function (t) {
      svg.appendChild(h("line", { x1: m.l, x2: W - m.r, y1: Y(t), y2: Y(t), stroke: "rule", "stroke-width": 0.6 }));
      svg.appendChild(h("text", { x: m.l - 6, y: Y(t) + 4, "text-anchor": "end", "font-size": 10,
        fill: "muted", text: String(+t.toFixed(4)) }));
    });
    WK.ticks(x0, x1, 6).forEach(function (t) {
      svg.appendChild(h("text", { x: X(t), y: H - m.b + 16, "text-anchor": "middle", "font-size": 10,
        fill: "muted", text: String(+t.toFixed(4)) }));
    });
    svg.appendChild(h("line", { x1: m.l, x2: W - m.r, y1: H - m.b, y2: H - m.b, stroke: "muted" }));
    if (xlabel) svg.appendChild(h("text", { x: (m.l + W - m.r) / 2, y: H - 6, "text-anchor": "middle",
      "font-size": 11, fill: "ink", text: xlabel }));
    if (ylabel) svg.appendChild(h("text", { x: 14, y: (m.t + H - m.b) / 2, "text-anchor": "middle",
      "font-size": 11, fill: "ink", transform: "rotate(-90 14 " + (m.t + H - m.b) / 2 + ")", text: ylabel }));
  }

  /** Horizontal bars with a seed-range whisker.
   *  opts: {items: [{label, mean, lo, hi, token, strong}], xlim: [lo, hi], xlabel, width,
   *         left (label column width, default 170)} */
  function bars(opts) {
    var W = opts.width || 640, rowH = 26;
    var m = { l: opts.left || 170, r: 70, t: 8, b: 34 };
    var H = m.t + m.b + rowH * opts.items.length;
    var svg = WK.svg(W, H, { "aria-label": opts.label || opts.xlabel || "Bar chart" });
    var lo = opts.xlim[0], hi = opts.xlim[1];
    var X = WK.lin([lo, hi], [m.l, W - m.r]);
    WK.ticks(lo, hi, 5).forEach(function (t) {
      svg.appendChild(h("line", { x1: X(t), x2: X(t), y1: m.t, y2: H - m.b, stroke: "rule", "stroke-width": 0.6 }));
      svg.appendChild(h("text", { x: X(t), y: H - m.b + 14, "text-anchor": "middle", "font-size": 10,
        fill: "muted", text: String(+t.toFixed(4)) }));
    });
    if (opts.xlabel) svg.appendChild(h("text", { x: (m.l + W - m.r) / 2, y: H - 4, "text-anchor": "middle",
      "font-size": 11, fill: "ink", text: opts.xlabel }));
    opts.items.forEach(function (it, i) {
      var y = m.t + i * rowH;
      var clip = function (v) { return Math.max(lo, Math.min(hi, v)); };
      svg.appendChild(h("text", { x: m.l - 8, y: y + rowH / 2 + 4, "text-anchor": "end", "font-size": 11,
        fill: "ink", "font-weight": it.strong ? 700 : null, text: it.label }));
      svg.appendChild(h("rect", { x: X(lo), y: y + 5, width: Math.max(0, X(clip(it.mean)) - X(lo)),
        height: rowH - 10, fill: it.token || "c1", "fill-opacity": it.strong ? 0.95 : 0.45 }));
      if (it.lo !== undefined) {
        svg.appendChild(h("line", { x1: X(clip(it.lo)), x2: X(clip(it.hi)), y1: y + rowH / 2, y2: y + rowH / 2,
          stroke: "ink", "stroke-width": 1.4 }));
      }
      svg.appendChild(h("text", { x: X(clip(Math.max(it.mean, it.hi || it.mean))) + 6, y: y + rowH / 2 + 4,
        "font-size": 10.5, fill: "ink", text: num(it.mean, opts.digits === undefined ? 3 : opts.digits) }));
    });
    return svg;
  }

  /** A confusion matrix. opts: {labels: [..], counts: [[..]], width} rows = truth. */
  function confusion(opts) {
    var k = opts.labels.length, cell = opts.cell || (k <= 2 ? 92 : 46);
    var m = { l: 120, t: 48 };
    var W = m.l + cell * k + 10, H = m.t + cell * k + 10;
    var svg = WK.svg(W, H, { "aria-label": opts.label || "Confusion matrix" });
    var max = 0;
    opts.counts.forEach(function (r) { r.forEach(function (v) { max = Math.max(max, v); }); });
    svg.appendChild(h("text", { x: m.l + cell * k / 2, y: 14, "text-anchor": "middle", "font-size": 11,
      fill: "muted", text: "predicted" }));
    svg.appendChild(h("text", { x: 12, y: m.t + cell * k / 2, "text-anchor": "middle", "font-size": 11,
      fill: "muted", transform: "rotate(-90 12 " + (m.t + cell * k / 2) + ")", text: "actual" }));
    opts.labels.forEach(function (lab, j) {
      svg.appendChild(h("text", { x: m.l + j * cell + cell / 2, y: m.t - 8, "text-anchor": "middle",
        "font-size": 11, fill: "ink", text: lab }));
      svg.appendChild(h("text", { x: m.l - 8, y: m.t + j * cell + cell / 2 + 4, "text-anchor": "end",
        "font-size": 11, fill: "ink", text: lab }));
    });
    opts.counts.forEach(function (r, i) {
      r.forEach(function (v, j) {
        var a = max ? v / max : 0;
        svg.appendChild(h("rect", { x: m.l + j * cell, y: m.t + i * cell, width: cell - 2, height: cell - 2,
          fill: i === j ? "c2" : "c4", "fill-opacity": 0.12 + 0.75 * a }));
        svg.appendChild(h("text", { x: m.l + j * cell + cell / 2 - 1, y: m.t + i * cell + cell / 2 + 4,
          "text-anchor": "middle", "font-size": k <= 2 ? 15 : 10.5, "font-weight": 600,
          fill: a > 0.6 ? "paper" : "ink", text: String(v) }));
        if (opts.names && opts.names[i] && opts.names[i][j]) {
          svg.appendChild(h("text", { x: m.l + j * cell + cell / 2 - 1, y: m.t + i * cell + cell / 2 + 22,
            "text-anchor": "middle", "font-size": 10, fill: a > 0.6 ? "paper" : "muted",
            text: opts.names[i][j] }));
        }
      });
    });
    return svg;
  }

  /** A titled block inside a frame body. */
  function panel(title, child) {
    return WK.el("div", { class: "ve-panel", style: { marginBottom: "0.9rem" } },
      WK.el("div", { class: "widget-note", style: { fontWeight: 600, marginBottom: "0.2rem" }, text: title }),
      child);
  }

  return { num: num, range: range, heat: heat, lines: lines, bars: bars,
           confusion: confusion, panel: panel };
})();
