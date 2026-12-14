/* Part 6 widget: one shared threshold trades precision for recall across
 * fourteen yeast labels.
 * Data: widget-data/data.js, written by
 * `.venv-variable-encoding/bin/python -m vencoding.runs.widgets` from
 * series/variable-encoding/cache/multilabel_thresholds.csv. Drawing helpers: vekit.js. */
"use strict";

WK.mount("widget-threshold", function (root, WK) {
  var D = window.WK_DATA;
  var state = { model: "mlp", enc: "sigmoid", t: 0.5 };
  var f = WK.frame({
    title: "Move the threshold",
    note: "Test rows of five seeds: lines show the mean, bands run from the lowest seed to the highest. One threshold is shared by all fourteen labels."
  });

  var models = ["logistic", "mlp", "gbdt"].map(function (m) { return { value: m, label: D.labels[m] }; });
  var encs = D.order.map(function (e) { return { value: e, label: D.labels[e] }; });
  f.controls.appendChild(WK.toggle({ label: "Model", options: models, value: state.model,
    onchange: function (v) { state.model = v; draw(); } }).root);
  f.controls.appendChild(WK.toggle({ label: "Training", options: encs, value: state.enc,
    onchange: function (v) { state.enc = v; draw(); } }).root);
  f.controls.appendChild(WK.slider({ label: "Threshold", min: D.thresholds[0],
    max: D.thresholds[D.thresholds.length - 1], step: 0.05, value: state.t,
    fmt: function (v) { return v.toFixed(2); },
    oninput: function (v) { state.t = Math.round(v * 20) / 20; draw(); } }).root);

  var microBox = WK.el("div"), macroBox = WK.el("div");
  f.body.appendChild(microBox);
  f.body.appendChild(macroBox);

  var tiles = {
    p: WK.stat({ label: "precision (micro)", value: "" }),
    r: WK.stat({ label: "recall (micro)", value: "" }),
    f: WK.stat({ label: "F1, micro / macro", value: "" }),
    n: WK.stat({ label: "labels per gene (" + D.true_labels + " are true)", value: "" })
  };
  Object.keys(tiles).forEach(function (k) { f.stats.appendChild(tiles[k].root); });
  root.appendChild(f.root);

  function series(C, keys) {
    return keys.map(function (k) {
      var c = C[k[0]];
      return { label: k[1], token: k[2], dash: k[3], x: D.thresholds, y: c.y, lo: c.lo, hi: c.hi };
    });
  }

  function draw() {
    var C = D.sweep[state.model][state.enc];
    WK.clear(microBox);
    microBox.appendChild(VE.panel(
      "Pooled over all labels (micro): every gene-label pair counts once",
      VE.lines({ series: series(C, [["micro_precision", "precision", "c1", null],
        ["micro_recall", "recall", "c4", null], ["micro_f1", "F1", "ink", "5 4"]]),
        width: 660, height: 230, ylim: [0, 1], vline: state.t, xlabel: "threshold", ylabel: "score" })));
    WK.clear(macroBox);
    macroBox.appendChild(VE.panel(
      "Averaged over labels (macro): every label counts once, however rare",
      VE.lines({ series: series(C, [["macro_precision", "precision", "c1", null],
        ["macro_recall", "recall", "c4", null], ["macro_f1", "F1", "ink", "5 4"]]),
        width: 660, height: 230, ylim: [0, 1], vline: state.t, xlabel: "threshold", ylabel: "score" })));

    var i = Math.round((state.t - D.thresholds[0]) * 20);
    tiles.p.set(VE.num(C.micro_precision.y[i]));
    tiles.r.set(VE.num(C.micro_recall.y[i]));
    tiles.f.set(VE.num(C.micro_f1.y[i]) + " / " + VE.num(C.macro_f1.y[i]));
    tiles.n.set(C.labels_per_row.y[i].toFixed(1));
  }
  draw();
});
