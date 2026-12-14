/* Part 8 widget: four pipelines on the Adult income data, each model's
 * confusion matrix and scores.
 * Data: widget-data/data.js, written by
 * `.venv-variable-encoding/bin/python -m vencoding.runs.widgets` from
 * series/variable-encoding/cache/head_to_head_scores.csv. Drawing helpers: vekit.js. */
"use strict";

WK.mount("widget-h2h", function (root, WK) {
  var D = window.WK_DATA;
  var state = { model: "logistic", pipe: "naive" };
  var first = D.confusion[D.models[0]][D.order[0]];
  var n = first[0][0] + first[0][1] + first[1][0] + first[1][1];
  var f = WK.frame({
    title: "Add the advice one step at a time",
    note: "Test rows of five seeds: counts are the mean per test set of about " + n.toLocaleString("en-US") +
      " people; bars show the mean F1, whiskers run from the lowest seed to the highest."
  });

  var models = D.models.map(function (m) { return { value: m, label: D.labels[m] }; });
  var pipes = D.order.map(function (p) { return { value: p, label: D.labels[p] }; });
  f.controls.appendChild(WK.toggle({ label: "Model", options: models, value: state.model,
    onchange: function (v) { state.model = v; draw(); } }).root);
  f.controls.appendChild(WK.toggle({ label: "Pipeline", options: pipes, value: state.pipe,
    onchange: function (v) { state.pipe = v; draw(); } }).root);

  var confBox = WK.el("div"), barBox = WK.el("div");
  f.body.appendChild(confBox);
  f.body.appendChild(barBox);

  var tiles = {
    acc: WK.stat({ label: "accuracy", value: "" }),
    p: WK.stat({ label: "precision", value: "" }),
    r: WK.stat({ label: "recall", value: "" }),
    t: WK.stat({ label: "threshold", value: "" })
  };
  Object.keys(tiles).forEach(function (k) { f.stats.appendChild(tiles[k].root); });
  root.appendChild(f.root);

  function draw() {
    var S = D.scores[state.model];
    WK.clear(confBox);
    confBox.appendChild(VE.panel("Who earns over $50K, predicted against actual",
      VE.confusion({ labels: ["≤ $50K", "> $50K"], counts: D.confusion[state.model][state.pipe],
        names: [["right", "false alarm"], ["missed", "found"]] })));
    WK.clear(barBox);
    barBox.appendChild(VE.panel("F1 for each pipeline, " + D.labels[state.model],
      VE.bars({ items: D.order.map(function (p) {
        return { label: D.labels[p], mean: S[p].f1.mean, lo: S[p].f1.lo, hi: S[p].f1.hi,
                 token: D.tokens[p], strong: p === state.pipe };
      }), xlim: [0, 0.8], xlabel: "F1 on the test rows", width: 660, left: 240 })));
    var s = S[state.pipe];
    tiles.acc.set(VE.num(s.accuracy.mean));
    tiles.p.set(VE.num(s.precision.mean));
    tiles.r.set(VE.num(s.recall.mean));
    tiles.t.set(state.pipe === "tuned" ? VE.num(s.threshold.mean, 2) + " (mean)" : "0.50");
  }
  draw();
});
