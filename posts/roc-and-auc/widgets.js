/* posts/roc-and-auc/widgets.js -- the threshold widget.
 *
 * Left panel: the score distributions of negatives N(0, 1) and positives
 * N(d, 1), with the threshold as a vertical line. Right panel: the ROC curve
 * those distributions trace, with the point the current threshold sits on.
 * Numbers come from model.js (RocModel); this file only draws them.
 */
"use strict";

WK.mount("widget-threshold", function (root, WK) {
  var M = window.RocModel;
  var PREVS = [0.5, 0.1, 0.01, 0.0017];

  var f = WK.frame({
    title: "One threshold, one point on the ROC curve",
    note: "Synthetic scores: negatives follow a normal curve centred at 0, positives the same " +
      "curve shifted right by the separation. Every case at or right of the threshold is " +
      "flagged. Drag the threshold line in the left panel, or use the slider."
  });

  var thr = WK.slider({ label: "Threshold", min: -3, max: 6, step: 0.05, value: 1,
    fmt: function (v) { return WK.fmt.num(v, 2); }, oninput: draw });
  var sep = WK.slider({ label: "Separation between the classes (d′)", min: -1.5, max: 4,
    step: 0.1, value: 2, fmt: function (v) { return WK.fmt.num(v, 1); }, oninput: draw });
  var prev = WK.toggle({ label: "Share of cases that are positive (prevalence)", value: 0.5,
    options: PREVS.map(function (p) {
      return { value: p, label: p >= 0.01 ? WK.fmt.pct(p) : "0.17%" };
    }), onchange: draw });
  var scale = WK.check({ label: "Draw each class in proportion to its share of cases",
    value: false, onchange: draw });
  [thr.root, sep.root, prev.root].forEach(function (c) { f.controls.appendChild(c); });
  f.controls.appendChild(scale.root);

  var W = 700, H = 330;
  var svg = WK.svg(W, H, { "aria-label": "Two score distributions with a threshold, and the ROC curve they trace" });
  f.body.appendChild(svg);
  var layer = WK.h("g");
  svg.appendChild(layer);

  var tiles = {
    t: WK.stat({ label: "Threshold", value: "" }),
    tpr: WK.stat({ label: "True positive rate (sensitivity)", value: "" }),
    fpr: WK.stat({ label: "False positive rate (1 − specificity)", value: "" }),
    prec: WK.stat({ label: "Precision: flagged cases that are positive", value: "" }),
    auc: WK.stat({ label: "AUC", value: "" })
  };
  Object.keys(tiles).forEach(function (k) { f.stats.appendChild(tiles[k].root); });
  root.appendChild(f.root);

  // Panel geometry, in SVG units.
  var L = { x0: 48, x1: 360, y0: 26, y1: 280 };
  var R = { x0: 450, x1: 684, y0: 26, y1: 260 };
  var xs = WK.lin([-4, 7], [L.x0, L.x1]);
  var rx = WK.lin([0, 1], [R.x0, R.x1]);
  var ry = WK.lin([0, 1], [R.y1, R.y0]);

  function text(x, y, s, attrs) {
    return WK.h("text", Object.assign({ x: x, y: y, fill: "muted",
      "font-size": 12, "text-anchor": "middle" }, attrs || {}), s);
  }

  function path(points, attrs) {
    var d = points.map(function (p, i) { return (i ? "L" : "M") + p[0].toFixed(1) + "," + p[1].toFixed(1); }).join("");
    return WK.h("path", Object.assign({ d: d, fill: "none" }, attrs));
  }

  // Dragging anywhere in the left panel moves the threshold. The hit area is
  // built once and sits above the redrawn layer, so a drag survives redraws.
  function setFromX(x) {
    var v = Math.max(-3, Math.min(6, xs.invert(x)));
    thr.set(Math.round(v / 0.05) * 0.05);
  }
  var hit = WK.h("rect", { x: L.x0, y: L.y0 - 20, width: L.x1 - L.x0, height: L.y1 - L.y0 + 20,
    style: { fill: "transparent" } });
  svg.appendChild(hit);
  WK.drag(hit, svg, { start: setFromX, move: setFromX });

  function draw() {
    var t = thr.get(), d = sep.get(), p = prev.get();
    var s = M.state(t, d, p);
    WK.clear(layer);

    // ---- left: class-conditional densities, optionally weighted by prevalence
    var wNeg = scale.get() ? 1 - p : 1, wPos = scale.get() ? p : 1;
    var peak = M.pdf(0) * Math.max(wNeg, wPos);
    var ys = WK.lin([0, peak * 1.08], [L.y1, L.y0]);
    var grid = [];
    for (var i = 0; i <= 220; i++) grid.push(-4 + 11 * i / 220);
    function dens(mu, w) { return grid.map(function (x) { return [x, w * M.pdf(x - mu)]; }); }
    function area(mu, w, from) {
      var pts = dens(mu, w).filter(function (q) { return q[0] >= from; });
      pts.unshift([from, w * M.pdf(from - mu)]);
      var a = pts.map(function (q) { return [xs(q[0]), ys(q[1])]; });
      a.unshift([xs(from), ys(0)]);
      a.push([xs(7), ys(0)]);
      return a;
    }
    var tc = Math.max(-4, Math.min(7, t));
    layer.appendChild(path(area(0, wNeg, tc), { fill: "c2", "fill-opacity": 0.3, stroke: "none" }));
    layer.appendChild(path(area(d, wPos, tc), { fill: "c1", "fill-opacity": 0.3, stroke: "none" }));
    layer.appendChild(path(dens(0, wNeg).map(function (q) { return [xs(q[0]), ys(q[1])]; }), { stroke: "c2", "stroke-width": 2 }));
    layer.appendChild(path(dens(d, wPos).map(function (q) { return [xs(q[0]), ys(q[1])]; }), { stroke: "c1", "stroke-width": 2 }));
    layer.appendChild(WK.h("line", { x1: L.x0, x2: L.x1, y1: L.y1, y2: L.y1, stroke: "muted" }));
    WK.ticks(-4, 7, 6).forEach(function (v) {
      layer.appendChild(WK.h("line", { x1: xs(v), x2: xs(v), y1: L.y1, y2: L.y1 + 4, stroke: "muted" }));
      layer.appendChild(text(xs(v), L.y1 + 17, String(v)));
    });
    layer.appendChild(text((L.x0 + L.x1) / 2, L.y1 + 36, "score"));
    layer.appendChild(WK.h("line", { x1: xs(tc), x2: xs(tc), y1: L.y0 - 6, y2: L.y1, stroke: "ink", "stroke-width": 2 }));
    layer.appendChild(text(xs(tc), L.y0 - 10, "threshold", { fill: "ink" }));
    // each name sits on its own curve's side, which swaps when the separation is negative
    var left = { x: L.x0 + 4, anchor: "start" }, right = { x: L.x1 - 4, anchor: "end" };
    var negAt = d < 0 ? right : left, posAt = d < 0 ? left : right;
    layer.appendChild(text(negAt.x, L.y0 + 14, "negatives", { fill: "c2", "text-anchor": negAt.anchor, "font-weight": 600 }));
    layer.appendChild(text(posAt.x, L.y0 + 14, "positives", { fill: "c1", "text-anchor": posAt.anchor, "font-weight": 600 }));
    layer.appendChild(text(L.x1 - 4, L.y0 + 30, "shaded: flagged", { "text-anchor": "end" }));

    // ---- right: the ROC curve, the chance diagonal, and the current point
    var cv = M.curve(d);
    var under = cv.map(function (q) { return [rx(q[0]), ry(q[1])]; });
    under.push([rx(1), ry(0)]);
    under.push([rx(0), ry(0)]);
    layer.appendChild(path(under, { fill: "accent", "fill-opacity": 0.1, stroke: "none" }));
    layer.appendChild(WK.h("rect", { x: R.x0, y: R.y0, width: R.x1 - R.x0, height: R.y1 - R.y0, fill: "none", stroke: "rule" }));
    layer.appendChild(WK.h("line", { x1: rx(0), y1: ry(0), x2: rx(1), y2: ry(1), stroke: "muted", "stroke-dasharray": "4 4" }));
    [0, 0.5, 1].forEach(function (v) {
      layer.appendChild(text(rx(v), R.y1 + 16, String(v)));
      layer.appendChild(text(R.x0 - 8, ry(v) + 4, String(v), { "text-anchor": "end" }));
    });
    layer.appendChild(text((R.x0 + R.x1) / 2, R.y1 + 34, "false positive rate"));
    layer.appendChild(text(R.x0 - 30, (R.y0 + R.y1) / 2, "true positive rate",
      { transform: "rotate(-90 " + (R.x0 - 30) + " " + (R.y0 + R.y1) / 2 + ")" }));
    layer.appendChild(path(cv.map(function (q) { return [rx(q[0]), ry(q[1])]; }), { stroke: "accent", "stroke-width": 2.2 }));
    layer.appendChild(WK.h("circle", { cx: rx(s.fpr), cy: ry(s.tpr), r: 6.5, fill: "ink", stroke: "surface", "stroke-width": 2 }));
    layer.appendChild(text(rx(0.62), ry(0.2), "chance", { "font-size": 11 }));
    layer.appendChild(text(rx(0.97), ry(0.04), "shaded area = AUC", { "font-size": 11, "text-anchor": "end" }));

    tiles.t.set(WK.fmt.num(t, 2));
    tiles.tpr.set(WK.fmt.num(s.tpr, 3));
    tiles.fpr.set(WK.fmt.num(s.fpr, 3));
    tiles.prec.set(s.precision === null ? "nothing flagged" : WK.fmt.num(s.precision, 3));
    tiles.auc.set(WK.fmt.num(s.auc, 3));
  }

  draw();
});
