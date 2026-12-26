/* Part 3 widget: target encoding leaks more as a column's levels get rarer.
 * Data: widget-data/data.js, written by
 * `.venv-variable-encoding/bin/python -m vencoding.runs.widgets` from
 * series/variable-encoding/cache/leakage_*.csv. Drawing helpers: vekit.js. */
"use strict";

WK.mount("widget-leakage", function (root, WK) {
  var D = window.WK_DATA;
  var state = { column: "job", model: "gbdt", enc: "naive" };
  var f = WK.frame({
    title: "Watch a target encoding leak",
    note: "Five seeds per setting. Lines and bars show the mean; bands and whiskers run from the lowest seed to the highest."
  });

  var columns = D.columns.map(function (c) { return { value: c, label: D.labels[c] }; });
  var models = ["logistic", "mlp", "gbdt"].map(function (m) { return { value: m, label: D.labels[m] }; });
  var encs = D.order.map(function (e) { return { value: e, label: D.labels[e] }; });
  f.controls.appendChild(WK.toggle({ label: "Column", options: columns, value: state.column,
    onchange: function (v) { state.column = v; draw(); } }).root);
  f.controls.appendChild(WK.toggle({ label: "Model", options: models, value: state.model,
    onchange: function (v) { state.model = v; draw(); } }).root);
  f.controls.appendChild(WK.toggle({ label: "Target encoding", options: encs, value: state.enc,
    onchange: function (v) { state.enc = v; draw(); } }).root);

  var trainBox = WK.el("div"), scoreBox = WK.el("div");
  f.body.appendChild(trainBox);
  f.body.appendChild(scoreBox);

  var tiles = {
    levels: WK.stat({ label: "levels, all rows", value: "" }),
    alone: WK.stat({ label: "training rows alone in their level", value: "" }),
    train: WK.stat({ label: "F1, training rows", value: "" }),
    test: WK.stat({ label: "F1, test rows", value: "" })
  };
  Object.keys(tiles).forEach(function (k) { f.stats.appendChild(tiles[k].root); });
  root.appendChild(f.root);

  function draw() {
    var unit = state.model === "gbdt" ? "boosting round" : "epoch";

    // 1. Training and validation loss for the chosen encoding.
    var C = D.curves[state.column][state.model][state.enc];
    var series = [["train_loss", "training rows", "5 4"], ["val_loss", "validation rows", null]]
      .map(function (p) {
        var c = C[p[0]];
        var start = c.x[0] === 0 ? 1 : 0;
        return { label: p[1], token: D.tokens[state.enc], dash: p[2], x: c.x.slice(start),
          y: c.y.slice(start), lo: c.lo.slice(start), hi: c.hi.slice(start) };
      });
    WK.clear(trainBox);
    trainBox.appendChild(VE.panel(
      "Training: log loss on the training rows (dashed) and the validation rows (solid) after each " +
        unit + "; lower is better",
      VE.lines({ series: series, width: 660, height: 250, xlabel: unit, ylabel: "log loss" })));

    // 2. F1 on the training rows against F1 on the test rows, for all three encodings.
    var S = D.scores[state.column][state.model];
    var items = [];
    D.order.forEach(function (e) {
      var tr = S[e].train_f1, te = S[e].f1;
      items.push({ label: D.labels[e] + ", training", mean: tr.mean, lo: tr.lo, hi: tr.hi,
        token: D.tokens[e], strong: false });
      items.push({ label: D.labels[e] + ", test", mean: te.mean, lo: te.lo, hi: te.hi,
        token: D.tokens[e], strong: true });
    });
    WK.clear(scoreBox);
    scoreBox.appendChild(VE.panel(
      "F1 on the training rows (pale) and on the test rows (solid), threshold 0.5",
      VE.bars({ items: items, xlim: [0, 1], width: 660, left: 250, xlabel: "F1" })));

    var r = D.rarity[state.column];
    tiles.levels.set(r.levels.toLocaleString("en-US"));
    tiles.alone.set(Math.round(100 * r.alone) + "%");
    tiles.train.set(VE.num(S[state.enc].train_f1.mean));
    tiles.test.set(VE.num(S[state.enc].f1.mean));
  }
  draw();
});
