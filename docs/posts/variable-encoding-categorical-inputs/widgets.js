/* Part 2 widget: encode a few-level column, train three models, read the scorecard.
 * Data: widget-data/data.js, written by
 * `.venv-variable-encoding/bin/python -m vencoding.runs.widgets` from
 * series/variable-encoding/cache/categorical_*.csv. Drawing helpers: vekit.js. */
"use strict";

WK.mount("widget-categorical", function (root, WK) {
  var D = window.WK_DATA;
  var state = { model: "logistic", enc: "onehot", variable: "workclass", metric: "recall" };
  var f = WK.frame({
    title: "Encode, train, score",
    note: "Five seeds per setting. Lines and bars show the mean; bands and whiskers run from the lowest seed to the highest."
  });

  var models = ["logistic", "mlp", "gbdt"].map(function (m) { return { value: m, label: D.labels[m] }; });
  var encs = D.order.map(function (e) { return { value: e, label: D.labels[e] }; });
  var vars = D.examples.variables.map(function (v) { return { value: v, label: v.replace("_", " ") }; });
  var metrics = ["accuracy", "precision", "recall", "f1"].map(function (m) {
    return { value: m, label: m === "f1" ? "F1" : m };
  });
  f.controls.appendChild(WK.toggle({ label: "Model", options: models, value: state.model,
    onchange: function (v) { state.model = v; draw(); } }).root);
  f.controls.appendChild(WK.toggle({ label: "Encoding", options: encs, value: state.enc,
    onchange: function (v) { state.enc = v; draw(); } }).root);

  var look = WK.el("div"), trainBox = WK.el("div"), scoreBox = WK.el("div");
  var varToggle = WK.toggle({ label: "Column to look at", options: vars, value: state.variable,
    onchange: function (v) { state.variable = v; draw(); } });
  var metricToggle = WK.toggle({ label: "Score", options: metrics, value: state.metric,
    onchange: function (v) { state.metric = v; draw(); } });
  f.body.appendChild(varToggle.root);
  f.body.appendChild(look);
  f.body.appendChild(trainBox);
  f.body.appendChild(metricToggle.root);
  f.body.appendChild(scoreBox);

  var tiles = {
    accuracy: WK.stat({ label: "accuracy", value: "" }),
    precision: WK.stat({ label: "precision", value: "" }),
    recall: WK.stat({ label: "recall", value: "" }),
    f1: WK.stat({ label: "F1", value: "" }),
    columns: WK.stat({ label: "input columns", value: "" })
  };
  Object.keys(tiles).forEach(function (k) { f.stats.appendChild(tiles[k].root); });
  root.appendChild(f.root);

  function draw() {
    // 1. What the model receives.
    var block = D.examples.blocks[state.enc][state.variable];
    var rowLabels = D.examples.raw.map(function (r) { return r[state.variable]; });
    WK.clear(look);
    look.appendChild(VE.panel(
      "What the model receives: " + state.variable.replace("_", " ") + " for six people, " +
        block.columns.length + (block.columns.length === 1 ? " column" : " columns") +
        " (all seven variables: " + D.examples.width[state.enc] + ")",
      VE.heat({ rows: rowLabels, cols: block.columns, values: block.values, width: 660,
        left: 150, top: block.columns.length === 1 ? 40 : 100,
        label: "Encoded " + state.variable })));

    // 2. Training curves for every encoding, the chosen one drawn strong.
    var series = D.order.map(function (e) {
      var c = D.curves[state.model][e].val_loss;
      var start = c.x[0] === 0 ? 1 : 0;
      return { label: D.labels[e], token: D.tokens[e], x: c.x.slice(start), y: c.y.slice(start),
        lo: c.lo.slice(start), hi: c.hi.slice(start), strong: e === state.enc };
    });
    WK.clear(trainBox);
    trainBox.appendChild(VE.panel(
      "Training: validation loss (log loss) after each " +
        (state.model === "gbdt" ? "boosting round" : "epoch") + "; lower is better",
      VE.lines({ series: series, width: 660, height: 260,
        xlabel: state.model === "gbdt" ? "boosting round" : "epoch", ylabel: "validation loss" })));

    // 3. The scorecard.
    var S = D.scores[state.model];
    var items = D.order.map(function (e) {
      var s = S[e][state.metric];
      return { label: D.labels[e], mean: s.mean, lo: s.lo, hi: s.hi, token: D.tokens[e],
        strong: e === state.enc };
    });
    WK.clear(scoreBox);
    scoreBox.appendChild(VE.panel(
      "Scores on held-out rows: " + (state.metric === "f1" ? "F1" : state.metric) +
        " (threshold 0.5), on a 0 to 1 scale",
      VE.bars({ items: items, xlim: [0, 1], width: 660, xlabel: state.metric === "f1" ? "F1" : state.metric })));

    var cur = S[state.enc];
    ["accuracy", "precision", "recall", "f1"].forEach(function (k) {
      tiles[k].set(VE.num(cur[k].mean));
    });
    tiles.columns.set(String(cur.columns.mean));
  }
  draw();
});
