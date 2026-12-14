/* Part 5 widget: how each encoding of a wine grade changes which grades a
 * model predicts.
 * Data: widget-data/data.js, written by
 * `.venv-variable-encoding/bin/python -m vencoding.runs.widgets` from
 * series/variable-encoding/cache/class_*.csv. Drawing helpers: vekit.js. */
"use strict";

WK.mount("widget-grades", function (root, WK) {
  var D = window.WK_DATA;
  var state = { model: "logistic", enc: "onehot" };
  var f = WK.frame({
    title: "Which grades does the model dare to predict?",
    note: "Test rows of five seeds: the matrix shows the mean count per test set, the bars the mean recall with the lowest and highest seed."
  });

  var models = ["logistic", "mlp", "gbdt"].map(function (m) { return { value: m, label: D.labels[m] }; });
  f.controls.appendChild(WK.toggle({ label: "Model", options: models, value: state.model,
    onchange: function (v) { state.model = v; draw(); } }).root);
  var encToggle = WK.el("div");
  f.controls.appendChild(encToggle);

  var matBox = WK.el("div"), recBox = WK.el("div");
  f.body.appendChild(matBox);
  f.body.appendChild(recBox);

  var tiles = {
    acc: WK.stat({ label: "accuracy", value: "" }),
    f1: WK.stat({ label: "macro F1", value: "" }),
    off: WK.stat({ label: "off by 2 grades or more", value: "" }),
    rare: WK.stat({ label: "wines called 3, 4 or 8 (" + D.true_rare + " are)", value: "" })
  };
  Object.keys(tiles).forEach(function (k) { f.stats.appendChild(tiles[k].root); });
  root.appendChild(f.root);

  function encodings() {  // boosted trees have no label smoothing
    return D.order.filter(function (e) { return D.scores[state.model][e]; });
  }

  function drawToggle() {
    var opts = encodings().map(function (e) { return { value: e, label: D.labels[e] }; });
    if (encodings().indexOf(state.enc) < 0) state.enc = "onehot";
    WK.clear(encToggle);
    encToggle.appendChild(WK.toggle({ label: "How the grade is written", options: opts, value: state.enc,
      onchange: function (v) { state.enc = v; draw(); } }).root);
  }

  function draw() {
    drawToggle();
    var S = D.scores[state.model][state.enc];
    var labels = D.grades.map(String);
    WK.clear(matBox);
    matBox.appendChild(VE.panel(
      "Confusion matrix: actual grade down the side, predicted grade along the top",
      VE.confusion({ labels: labels, counts: D.confusion[state.model][state.enc] })));

    var items = D.grades.map(function (g) {
      var r = S["recall_" + g];
      return { label: "grade " + g, mean: r.mean, lo: r.lo, hi: r.hi,
        token: D.tokens[state.enc], strong: true };
    });
    WK.clear(recBox);
    recBox.appendChild(VE.panel(
      "Recall of each grade: the share of its wines the model gets right",
      VE.bars({ items: items, xlim: [0, 1], width: 660, left: 90, xlabel: "recall" })));

    tiles.acc.set(VE.num(S.accuracy.mean));
    tiles.f1.set(VE.num(S.macro_f1.mean));
    tiles.off.set(Math.round(100 * S.off_by_2.mean) + "%");
    tiles.rare.set(String(D.rare[state.model][state.enc]));
  }
  draw();
});
