/* Part 1 widget: the scorecard at any threshold, for two encodings of the same data.
 * Data: widget-data/data.js (confusion counts on one test split, thresholds 0.05..0.95),
 * written by `.venv-variable-encoding/bin/python -m vencoding.runs.widgets`.
 * Drawing helpers: vekit.js. */
"use strict";

WK.mount("widget-scorecard", function (root, WK) {
  var D = window.WK_DATA;
  var state = { model: "logistic", enc: "onehot", t: 0.5 };
  var r0 = D.thresholds.logistic.onehot[0];  // [t, tp, fp, fn, tn]
  var people = r0[1] + r0[2] + r0[3] + r0[4], earners = r0[1] + r0[3];
  var f = WK.frame({
    title: "The scorecard at any threshold",
    note: "One test split of " + people.toLocaleString("en-US") + " people (seed 0), " +
      earners.toLocaleString("en-US") + " of whom earn over $50K. " +
      "The model outputs a probability; the threshold turns it into a yes or no."
  });

  f.controls.appendChild(WK.toggle({ label: "Model", value: state.model,
    options: [{ value: "logistic", label: D.labels.logistic }, { value: "mlp", label: D.labels.mlp }],
    onchange: function (v) { state.model = v; draw(); } }).root);
  f.controls.appendChild(WK.toggle({ label: "Encoding of the seven categorical columns", value: state.enc,
    options: [{ value: "integer", label: D.labels.integer }, { value: "onehot", label: D.labels.onehot }],
    onchange: function (v) { state.enc = v; draw(); } }).root);
  var slider = WK.slider({ label: "Threshold", min: 0.05, max: 0.95, step: 0.01, value: state.t,
    fmt: function (v) { return Number(v).toFixed(2); },
    oninput: function (v) { state.t = v; draw(); } });
  f.controls.appendChild(slider.root);

  var cmBox = WK.el("div"), curveBox = WK.el("div");
  f.body.appendChild(cmBox);
  f.body.appendChild(curveBox);
  var tiles = {};
  ["accuracy", "precision", "recall", "f1"].forEach(function (k) {
    tiles[k] = WK.stat({ label: k === "f1" ? "F1" : k, value: "" });
    f.stats.appendChild(tiles[k].root);
  });
  var best = WK.stat({ label: "best F1 at any threshold", value: "" });
  f.stats.appendChild(best.root);
  root.appendChild(f.root);

  function scores(r) {
    var tp = r[1], fp = r[2], fn = r[3], tn = r[4];
    var p = tp + fp ? tp / (tp + fp) : 0, rec = tp / (tp + fn);
    return { t: r[0], tp: tp, fp: fp, fn: fn, tn: tn,
      accuracy: (tp + tn) / (tp + fp + fn + tn), precision: p, recall: rec,
      f1: p + rec ? 2 * p * rec / (p + rec) : 0 };
  }

  function draw() {
    var rows = D.thresholds[state.model][state.enc].map(scores);
    var cur = rows.reduce(function (a, b) { return Math.abs(b.t - state.t) < Math.abs(a.t - state.t) ? b : a; });
    var top = rows.reduce(function (a, b) { return b.f1 > a.f1 ? b : a; });

    WK.clear(cmBox);
    cmBox.appendChild(VE.panel("Confusion matrix at threshold " + cur.t.toFixed(2),
      VE.confusion({ labels: ["over $50K", "under $50K"],
        counts: [[cur.tp, cur.fn], [cur.fp, cur.tn]],
        names: [["true positive", "false negative"], ["false positive", "true negative"]],
        cell: 130, label: "Confusion matrix" })));

    WK.clear(curveBox);
    var x = rows.map(function (r) { return r.t; });
    curveBox.appendChild(VE.panel("Precision, recall and F1 at every threshold",
      VE.lines({ width: 660, height: 250, xlabel: "threshold", ylabel: "score", ylim: [0, 1],
        vline: cur.t,
        series: [
          { label: "precision", token: "c2", x: x, y: rows.map(function (r) { return r.precision; }) },
          { label: "recall", token: "c4", x: x, y: rows.map(function (r) { return r.recall; }) },
          { label: "F1", token: "c1", x: x, y: rows.map(function (r) { return r.f1; }) },
          { label: "accuracy", token: "muted", dash: "5 4", x: x,
            y: rows.map(function (r) { return r.accuracy; }) }
        ] })));

    ["accuracy", "precision", "recall", "f1"].forEach(function (k) { tiles[k].set(VE.num(cur[k])); });
    best.set(VE.num(top.f1) + " at " + top.t.toFixed(2));
  }
  draw();
});
