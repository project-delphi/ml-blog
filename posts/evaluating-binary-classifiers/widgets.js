/* Widgets for "Evaluating Binary Classifiers".
 *
 * 1. widget-threshold: the post's 20-patient example. One slider sets the
 *    threshold t; a patient is predicted positive when score >= t. The widget
 *    draws the patients on the score axis, the confusion matrix at t, the ROC
 *    staircase with the point for t, and six rates as stat tiles.
 * 2. widget-prevalence: the post's screening population in the limit of
 *    infinitely many patients. Model A's score is increasing in marker X1,
 *    model B's in marker X2:
 *      X1 | healthy ~ N(0, 1),  X1 | diseased ~ N(1.5, 1)
 *      X2 | healthy ~ N(0, 1),  X2 | diseased ~ 0.5 N(4, 1) + 0.5 N(0, 1)
 *    TPR and FPR at a cut on the marker are normal tail areas, so the ROC
 *    curves are exact and do not depend on prevalence. Precision does:
 *      precision = pi TPR / (pi TPR + (1 - pi) FPR).
 *    The prevalence slider moves the PR curves and leaves the ROC curves still.
 *
 * The models live in `BC`, apart from the drawing, and are exported under
 * Node so posts/evaluating-binary-classifiers/src/check_model.js can check the
 * prose's numbers over the whole control range. Built on widget-kit (WK);
 * colours are theme tokens.
 */
"use strict";

var BC = (function () {
  // ------------------------------------------------------ the 20 patients
  // Sorted by score, highest first. y = 1 means the patient has the disease.
  var TOY = [
    [0.95, 1], [0.85, 1], [0.80, 0], [0.70, 1], [0.65, 0], [0.60, 0], [0.55, 1],
    [0.55, 0], [0.45, 0], [0.40, 0], [0.35, 0], [0.30, 1], [0.25, 0], [0.20, 0],
    [0.15, 0], [0.12, 0], [0.10, 0], [0.08, 0], [0.05, 0], [0.02, 0]
  ].map(function (r, i) {
    return { id: "P" + (i < 9 ? "0" : "") + (i + 1), score: r[0], y: r[1] };
  });

  function counts(t, data) {
    data = data || TOY;
    var c = { tp: 0, fp: 0, tn: 0, fn: 0 };
    data.forEach(function (d) {
      var pos = d.score >= t - 1e-12;
      if (pos && d.y) c.tp++; else if (pos) c.fp++; else if (d.y) c.fn++; else c.tn++;
    });
    return c;
  }

  // Rates from counts. A rate whose denominator is zero is NaN, not 0.
  function rates(c) {
    function div(a, b) { return b > 0 ? a / b : NaN; }
    var n = c.tp + c.fp + c.tn + c.fn;
    var precision = div(c.tp, c.tp + c.fp), recall = div(c.tp, c.tp + c.fn);
    return {
      accuracy: div(c.tp + c.tn, n),
      precision: precision,
      recall: recall,
      specificity: div(c.tn, c.tn + c.fp),
      fpr: div(c.fp, c.fp + c.tn),
      fnr: div(c.fn, c.fn + c.tp),
      f1: div(2 * c.tp, 2 * c.tp + c.fp + c.fn)
    };
  }

  // One ROC point per distinct score, plus the "flag nobody" corner.
  function rocPoints(data) {
    data = data || TOY;
    var ts = data.map(function (d) { return d.score; })
      .filter(function (s, i, a) { return a.indexOf(s) === i; })
      .sort(function (a, b) { return b - a; });
    var pts = [{ t: Infinity, fpr: 0, tpr: 0 }];
    ts.forEach(function (t) {
      var r = rates(counts(t, data));
      pts.push({ t: t, fpr: r.fpr, tpr: r.recall });
    });
    return pts;
  }

  // P(S+ > S-) + 0.5 P(S+ = S-), over every positive-negative pair.
  function pairAuc(data) {
    data = data || TOY;
    var pos = data.filter(function (d) { return d.y; }), neg = data.filter(function (d) { return !d.y; });
    var wins = 0;
    pos.forEach(function (p) {
      neg.forEach(function (q) { wins += p.score > q.score ? 1 : p.score === q.score ? 0.5 : 0; });
    });
    return { wins: wins, pairs: pos.length * neg.length, auc: wins / (pos.length * neg.length) };
  }

  // -------------------------------------------------- the population model
  var MU1 = 1.5, MU2 = 4.0;

  // Upper normal tail, 1 - Phi(z), from erfc (W. J. Cody's rational fit via
  // Numerical Recipes' erfcc; fractional error below 1.2e-7 everywhere).
  function tail(z) {
    var x = z / Math.SQRT2, ax = Math.abs(x), t = 1 / (1 + 0.5 * ax);
    var r = t * Math.exp(-ax * ax - 1.26551223 + t * (1.00002368 + t * (0.37409196 +
      t * (0.09678418 + t * (-0.18628806 + t * (0.27886807 + t * (-1.13520398 +
      t * (1.48851587 + t * (-0.82215223 + t * 0.17087277)))))))));
    return 0.5 * (x >= 0 ? r : 2 - r);
  }

  // TPR and FPR at a cut c on the marker, for each model, on a fine grid of
  // cuts from "flag nobody" to "flag everybody".
  var CUTS = [];
  for (var c = 9; c >= -6.0001; c -= 0.01) CUTS.push(c);

  function curve(model) {
    return CUTS.map(function (c) {
      var fpr = tail(c);
      var tpr = model === "A" ? tail(c - MU1) : 0.5 * tail(c - MU2) + 0.5 * tail(c);
      return { c: c, fpr: fpr, tpr: tpr };
    });
  }
  var CURVES = { A: curve("A"), B: curve("B") };

  function precisionAt(pi, tpr, fpr) {
    var a = pi * tpr, b = (1 - pi) * fpr;
    return a + b > 0 ? a / (a + b) : 1;
  }

  function rocAuc(model) {
    var pts = CURVES[model], s = 0;
    for (var i = 1; i < pts.length; i++) {
      s += (pts[i].fpr - pts[i - 1].fpr) * (pts[i].tpr + pts[i - 1].tpr) / 2;
    }
    return s;
  }

  // Average precision: precision weighted by each step's gain in recall.
  function ap(model, pi) {
    var pts = CURVES[model], s = 0;
    for (var i = 1; i < pts.length; i++) {
      s += (pts[i].tpr - pts[i - 1].tpr) * precisionAt(pi, pts[i].tpr, pts[i].fpr);
    }
    return s;
  }

  // Model A's operating point with recall r: the cut that gives TPR = r.
  function pointAtRecall(model, r, pi) {
    var pts = CURVES[model];
    for (var i = 1; i < pts.length; i++) {
      if (pts[i].tpr >= r) {
        var a = pts[i - 1], b = pts[i], w = (r - a.tpr) / (b.tpr - a.tpr);
        var fpr = a.fpr + w * (b.fpr - a.fpr);
        return { tpr: r, fpr: fpr, precision: precisionAt(pi, r, fpr) };
      }
    }
    return null;
  }

  function prCurve(model, pi) {
    return CURVES[model].filter(function (p) { return p.tpr > 1e-4; }).map(function (p) {
      return { recall: p.tpr, precision: precisionAt(pi, p.tpr, p.fpr) };
    });
  }

  var PREVALENCES = [0.005, 0.0075, 0.01, 0.015, 0.02, 0.03, 0.05, 0.075, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5];

  return {
    PREVALENCES: PREVALENCES, TOY: TOY, counts: counts, rates: rates, rocPoints: rocPoints, pairAuc: pairAuc,
    MU1: MU1, MU2: MU2, tail: tail, CURVES: CURVES, rocAuc: rocAuc, ap: ap,
    precisionAt: precisionAt, pointAtRecall: pointAtRecall, prCurve: prCurve
  };
})();

if (typeof module !== "undefined" && module.exports) module.exports = BC;

// ------------------------------------------------------------------ drawing
// Under Node there is no WK and nothing to draw; the model above is the export.
var bcKit = typeof WK !== "undefined" ? WK : { mount: function () {} };
function bcPct(x, d) { return isNaN(x) ? "—" : (100 * x).toFixed(d === undefined ? 0 : d) + "%"; }

function bcAxes(WK, g, x, y, xlab, ylab, xt, yt) {
  var x0 = x.range[0], x1 = x.range[1], y0 = y.range[0], y1 = y.range[1];
  xt.forEach(function (v) {
    g.appendChild(WK.h("line", { x1: x(v), x2: x(v), y1: y0, y2: y1, stroke: "rule", "stroke-width": 1 }));
    g.appendChild(WK.h("text", { x: x(v), y: y0 + 14, "text-anchor": "middle", "font-size": 11, fill: "muted", text: v }));
  });
  yt.forEach(function (v) {
    g.appendChild(WK.h("line", { x1: x0, x2: x1, y1: y(v), y2: y(v), stroke: "rule", "stroke-width": 1 }));
    g.appendChild(WK.h("text", { x: x0 - 6, y: y(v) + 4, "text-anchor": "end", "font-size": 11, fill: "muted", text: v }));
  });
  g.appendChild(WK.h("text", { x: (x0 + x1) / 2, y: y0 + 32, "text-anchor": "middle", "font-size": 12, fill: "ink", text: xlab }));
  g.appendChild(WK.h("text", { x: x0 - 34, y: (y0 + y1) / 2, "text-anchor": "middle", "font-size": 12, fill: "ink",
    transform: "rotate(-90 " + (x0 - 34) + " " + ((y0 + y1) / 2) + ")", text: ylab }));
}

function bcPath(pts, x, y, kx, ky) {
  return pts.map(function (p, i) { return (i ? "L" : "M") + x(p[kx]).toFixed(1) + "," + y(p[ky]).toFixed(1); }).join("");
}

bcKit.mount("widget-threshold", function (root, WK) {
  var f = WK.frame({
    title: "One threshold, one confusion matrix, one ROC point",
    note: "Filled dots have the disease; rings are healthy. A patient is flagged when their score is at least t. " +
      "A rate shows — when its denominator is zero."
  });
  var slider = WK.slider({ label: "Threshold t", min: 0, max: 1, step: 0.01, value: 0.5,
    fmt: function (v) { return v.toFixed(2); }, oninput: draw });
  f.controls.appendChild(slider.root);

  var strip = WK.svg(640, 128, { "aria-label": "The 20 patients on the score axis, split by true class, with the threshold." });
  var lower = WK.svg(640, 290, { "aria-label": "Confusion matrix at the threshold, and the ROC curve with the current point." });
  f.body.appendChild(strip);
  f.body.appendChild(lower);

  var tiles = {};
  [["accuracy", "Accuracy"], ["precision", "Precision"], ["recall", "Recall (TPR)"],
   ["specificity", "Specificity"], ["fpr", "FPR"], ["f1", "F1"]].forEach(function (k) {
    tiles[k[0]] = WK.stat({ label: k[1], value: "" });
    f.stats.appendChild(tiles[k[0]].root);
  });
  root.appendChild(f.root);

  var sx = WK.lin([0, 1], [110, 620]);
  var roc = BC.rocPoints();
  var rx = WK.lin([0, 1], [400, 610]), ry = WK.lin([0, 1], [240, 30]);

  function draw() {
    var t = slider.get(), c = BC.counts(t), r = BC.rates(c);

    // --- strip
    WK.clear(strip);
    strip.appendChild(WK.h("rect", { x: sx(t), y: 6, width: Math.max(0, sx(1) - sx(t)), height: 92, fill: "accent", opacity: 0.08 }));
    [0, 0.2, 0.4, 0.6, 0.8, 1].forEach(function (v) {
      strip.appendChild(WK.h("line", { x1: sx(v), x2: sx(v), y1: 98, y2: 102, stroke: "muted" }));
      strip.appendChild(WK.h("text", { x: sx(v), y: 116, "text-anchor": "middle", "font-size": 11, fill: "muted", text: v.toFixed(1) }));
    });
    strip.appendChild(WK.h("line", { x1: sx(0), x2: sx(1), y1: 98, y2: 98, stroke: "muted" }));
    strip.appendChild(WK.h("text", { x: 100, y: 36, "text-anchor": "end", "font-size": 12, fill: "ink", text: "Disease" }));
    strip.appendChild(WK.h("text", { x: 100, y: 76, "text-anchor": "end", "font-size": 12, fill: "ink", text: "Healthy" }));
    BC.TOY.forEach(function (d) {
      var flagged = d.score >= t - 1e-12;
      var cy = d.y ? 32 : 72;
      strip.appendChild(WK.h("circle", {
        cx: sx(d.score), cy: cy, r: 6,
        fill: d.y ? "c4" : "surface", stroke: d.y ? "c4" : "c5", "stroke-width": 2,
        opacity: flagged ? 1 : 0.45
      }, WK.h("title", { text: d.id + ": score " + d.score.toFixed(2) + ", " + (d.y ? "disease" : "healthy") +
        (flagged ? ", flagged" : ", not flagged") })));
    });
    strip.appendChild(WK.h("line", { x1: sx(t), x2: sx(t), y1: 6, y2: 102, stroke: "accent", "stroke-width": 2 }));
    strip.appendChild(WK.h("text", { x: Math.min(sx(t) + 4, 560), y: 16, "font-size": 11, fill: "accent", text: "flagged →" }));

    // --- confusion matrix
    WK.clear(lower);
    var cx0 = 130, cy0 = 50, cw = 100, ch = 80;
    lower.appendChild(WK.h("text", { x: cx0 + cw, y: 20, "text-anchor": "middle", "font-size": 12, fill: "ink", text: "Predicted" }));
    lower.appendChild(WK.h("text", { x: cx0 + cw / 2, y: 40, "text-anchor": "middle", "font-size": 11, fill: "muted", text: "flagged (Ŷ = 1)" }));
    lower.appendChild(WK.h("text", { x: cx0 + 1.5 * cw, y: 40, "text-anchor": "middle", "font-size": 11, fill: "muted", text: "not flagged (Ŷ = 0)" }));
    lower.appendChild(WK.h("text", { x: 30, y: cy0 + ch, "text-anchor": "middle", "font-size": 12, fill: "ink",
      transform: "rotate(-90 30 " + (cy0 + ch) + ")", text: "Actual" }));
    lower.appendChild(WK.h("text", { x: cx0 - 8, y: cy0 + ch / 2 + 4, "text-anchor": "end", "font-size": 11, fill: "muted", text: "disease" }));
    lower.appendChild(WK.h("text", { x: cx0 - 8, y: cy0 + 1.5 * ch + 4, "text-anchor": "end", "font-size": 11, fill: "muted", text: "healthy" }));
    var cells = [
      [0, 0, "TP", c.tp, "c2"], [1, 0, "FN", c.fn, "c3"],
      [0, 1, "FP", c.fp, "c3"], [1, 1, "TN", c.tn, "c2"]
    ];
    cells.forEach(function (k) {
      var x = cx0 + k[0] * cw, y = cy0 + k[1] * ch;
      lower.appendChild(WK.h("rect", { x: x + 1, y: y + 1, width: cw - 2, height: ch - 2, rx: 4, fill: k[4], opacity: 0.14 }));
      lower.appendChild(WK.h("text", { x: x + cw / 2, y: y + 30, "text-anchor": "middle", "font-size": 12, fill: "muted", text: k[2] }));
      lower.appendChild(WK.h("text", { x: x + cw / 2, y: y + 58, "text-anchor": "middle", "font-size": 24, "font-weight": 600, fill: "ink", text: k[3] }));
    });
    lower.appendChild(WK.h("text", { x: cx0 + cw, y: cy0 + 2 * ch + 22, "text-anchor": "middle", "font-size": 11, fill: "muted",
      text: "5 with disease, 15 healthy, at every t" }));

    // --- ROC
    bcAxes(WK, lower, rx, ry, "FPR", "TPR", [0, 0.5, 1], [0, 0.5, 1]);
    lower.appendChild(WK.h("line", { x1: rx(0), y1: ry(0), x2: rx(1), y2: ry(1), stroke: "muted", "stroke-dasharray": "4 4" }));
    lower.appendChild(WK.h("path", { d: bcPath(roc.concat([{ fpr: 1, tpr: 1 }]), rx, ry, "fpr", "tpr"),
      fill: "none", stroke: "c1", "stroke-width": 2 }));
    roc.forEach(function (p) {
      lower.appendChild(WK.h("circle", { cx: rx(p.fpr), cy: ry(p.tpr), r: 3, fill: "c1" }));
    });
    if (!isNaN(r.fpr)) {
      lower.appendChild(WK.h("circle", { cx: rx(r.fpr), cy: ry(r.recall), r: 7, fill: "none", stroke: "accent", "stroke-width": 2.5 }));
    }
    lower.appendChild(WK.h("text", { x: rx(1), y: ry(0) - 8, "text-anchor": "end", "font-size": 11, fill: "muted",
      text: "ROC-AUC " + BC.pairAuc().auc.toFixed(3) }));

    Object.keys(tiles).forEach(function (k) { tiles[k].set(bcPct(r[k], 1)); });
  }
  draw();
});

bcKit.mount("widget-prevalence", function (root, WK) {
  var f = WK.frame({
    title: "Same models, different prevalence",
    note: "Population curves for models A and B. The ring marks model A at recall 80%: " +
      "it stays put on the ROC curve and slides on the PR curve. The dashed PR line is a random ranking, precision = prevalence."
  });
  // Preset prevalences, so the slider lands on the values the prose quotes.
  var slider = WK.slider({ label: "Prevalence of disease", min: 0, max: BC.PREVALENCES.length - 1, step: 1,
    value: BC.PREVALENCES.indexOf(0.02), fmt: function (i) { return bcPct(BC.PREVALENCES[i], 1); },
    oninput: draw });
  f.controls.appendChild(slider.root);
  var svg = WK.svg(640, 320, { "aria-label": "ROC curves and precision-recall curves for models A and B at the chosen prevalence." });
  f.body.appendChild(svg);
  var tiles = {};
  [["aucA", "ROC-AUC, A"], ["aucB", "ROC-AUC, B"], ["apA", "AP, A"], ["apB", "AP, B"], ["prec", "Precision of A at recall 80%"]]
    .forEach(function (k) { tiles[k[0]] = WK.stat({ label: k[1], value: "" }); f.stats.appendChild(tiles[k[0]].root); });
  root.appendChild(f.root);

  var aucA = BC.rocAuc("A"), aucB = BC.rocAuc("B");
  var rx = WK.lin([0, 1], [60, 280]), ry = WK.lin([0, 1], [260, 40]);
  var px = WK.lin([0, 1], [390, 610]), py = WK.lin([0, 1], [260, 40]);
  var MODELS = [["A", "c1"], ["B", "c3"]];

  function draw() {
    var pi = BC.PREVALENCES[slider.get()];
    WK.clear(svg);
    svg.appendChild(WK.h("text", { x: 170, y: 22, "text-anchor": "middle", "font-size": 12, "font-weight": 600, fill: "ink", text: "ROC" }));
    svg.appendChild(WK.h("text", { x: 500, y: 22, "text-anchor": "middle", "font-size": 12, "font-weight": 600, fill: "ink", text: "Precision–recall" }));
    bcAxes(WK, svg, rx, ry, "FPR", "TPR", [0, 0.5, 1], [0, 0.5, 1]);
    bcAxes(WK, svg, px, py, "Recall", "Precision", [0, 0.5, 1], [0, 0.5, 1]);
    svg.appendChild(WK.h("line", { x1: rx(0), y1: ry(0), x2: rx(1), y2: ry(1), stroke: "muted", "stroke-dasharray": "4 4" }));
    svg.appendChild(WK.h("line", { x1: px(0), y1: py(pi), x2: px(1), y2: py(pi), stroke: "muted", "stroke-dasharray": "4 4" }));
    MODELS.forEach(function (m) {
      var roc = BC.CURVES[m[0]].filter(function (p, i) { return i % 5 === 0; });
      svg.appendChild(WK.h("path", { d: bcPath(roc, rx, ry, "fpr", "tpr"), fill: "none", stroke: m[1], "stroke-width": 2 }));
      var pr = BC.prCurve(m[0], pi).filter(function (p, i) { return i % 5 === 0; });
      svg.appendChild(WK.h("path", { d: bcPath(pr, px, py, "recall", "precision"), fill: "none", stroke: m[1], "stroke-width": 2 }));
    });
    // direct labels on the ROC panel, where the curves sit apart
    var la = BC.pointAtRecall("A", 0.93, pi), lb = BC.pointAtRecall("B", 0.6, pi);
    svg.appendChild(WK.h("text", { x: rx(la.fpr) - 10, y: ry(la.tpr) - 6, "text-anchor": "end", "font-size": 12, "font-weight": 600, fill: "ink", text: "A" }));
    svg.appendChild(WK.h("text", { x: rx(lb.fpr) + 8, y: ry(lb.tpr) + 14, "font-size": 12, "font-weight": 600, fill: "ink", text: "B" }));
    var op = BC.pointAtRecall("A", 0.8, pi);
    svg.appendChild(WK.h("circle", { cx: rx(op.fpr), cy: ry(op.tpr), r: 7, fill: "none", stroke: "accent", "stroke-width": 2.5 }));
    svg.appendChild(WK.h("circle", { cx: px(op.tpr), cy: py(op.precision), r: 7, fill: "none", stroke: "accent", "stroke-width": 2.5 }));
    // legend
    MODELS.forEach(function (m, i) {
      var y = 306;
      svg.appendChild(WK.h("line", { x1: 220 + i * 110, x2: 244 + i * 110, y1: y - 4, y2: y - 4, stroke: m[1], "stroke-width": 3 }));
      svg.appendChild(WK.h("text", { x: 250 + i * 110, y: y, "font-size": 12, fill: "ink", text: "Model " + m[0] }));
    });
    tiles.aucA.set(aucA.toFixed(3));
    tiles.aucB.set(aucB.toFixed(3));
    tiles.apA.set(BC.ap("A", pi).toFixed(3));
    tiles.apB.set(BC.ap("B", pi).toFixed(3));
    tiles.prec.set(bcPct(op.precision, 1));
  }
  draw();
});
