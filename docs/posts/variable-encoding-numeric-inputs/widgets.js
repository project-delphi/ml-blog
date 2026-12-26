/* Part 4 widget: what each encoding of a number hands a model, and what a
 * logistic regression learns from it.
 * Data: widget-data/data.js, written by
 * `.venv-variable-encoding/bin/python -m vencoding.runs.widgets` from
 * series/variable-encoding/cache/numeric_*.csv. Drawing helpers: vekit.js. */
"use strict";

WK.mount("widget-numeric", function (root, WK) {
  var D = window.WK_DATA;
  var state = { column: "age", enc: "standard" };
  var f = WK.frame({
    title: "Write a number six ways",
    note: "Columns from one split's training rows. The learned effect is the mean of five seeds; the band runs from the lowest seed to the highest."
  });

  var columns = D.columns.map(function (c) { return { value: c, label: D.names[c] }; });
  var encs = D.order.map(function (e) { return { value: e, label: D.labels[e] }; });
  f.controls.appendChild(WK.toggle({ label: "Input", options: columns, value: state.column,
    onchange: function (v) { state.column = v; draw(); } }).root);
  f.controls.appendChild(WK.toggle({ label: "Encoding", options: encs, value: state.enc,
    onchange: function (v) { state.enc = v; draw(); } }).root);

  var seeBox = WK.el("div"), learnBox = WK.el("div");
  f.body.appendChild(seeBox);
  f.body.appendChild(learnBox);

  var tiles = {
    cols: WK.stat({ label: "columns for this input", value: "" }),
    logistic: WK.stat({ label: "F1, logistic regression", value: "" }),
    mlp: WK.stat({ label: "F1, MLP", value: "" }),
    gbdt: WK.stat({ label: "F1, boosted trees", value: "" })
  };
  Object.keys(tiles).forEach(function (k) { f.stats.appendChild(tiles[k].root); });
  root.appendChild(f.root);

  var YLIM = [-5, 7];

  function xlabel(c) {
    return c === "capital_gain" ? "capital gain, as log10(1 + dollars)" : D.names[c];
  }

  function draw() {
    var c = state.column, e = state.enc, x = D.x[c], tok = D.tokens[e];

    // 1. The columns the model receives as the input moves across its range.
    var B = D.basis[c][e];
    // Bins are 0 or 1: stack them one row per column so they don't overlap.
    var stacked = e === "bins" && B.length > 1;
    var series = B.map(function (col, j) {
      return { label: "", token: tok, x: x,
        y: stacked ? col.map(function (v) { return j + 0.85 * v; }) : col };
    });
    WK.clear(seeBox);
    seeBox.appendChild(VE.panel(
      "What the model sees: " + B.length + (B.length === 1 ? " column" : " columns") +
        " for " + D.names[c] + ", one line each",
      VE.lines({ series: series, width: 660, height: 220, legend: false,
        xlabel: xlabel(c), ylabel: stacked ? "column (raised where 1)" : "value" })));

    // 2. What logistic regression learned, against the raw log-odds.
    var E = D.effect[c][e], emp = D.empirical[c];
    var title = "What logistic regression learned: change in log-odds of a high income, other inputs at their medians";
    // The chart keeps one scale so encodings compare; say when a line leaves it.
    var top = Math.max.apply(null, E.y), bottom = Math.min.apply(null, E.y);
    if (top > YLIM[1]) title += ". The line leaves the top of the chart and reaches " + VE.num(top, 0);
    if (bottom < YLIM[0]) title += ". The line leaves the bottom of the chart and reaches " + VE.num(bottom, 0);
    WK.clear(learnBox);
    learnBox.appendChild(VE.panel(
      title,
      VE.lines({
        series: [
          { label: "the data, raw", token: "muted", x: emp.x, y: emp.y, strong: false, dash: "2 3" },
          { label: D.labels[e], token: tok, x: x, y: E.y, lo: E.lo, hi: E.hi }
        ],
        width: 660, height: 250, ylim: YLIM, xlabel: xlabel(c), ylabel: "change in log-odds"
      })));

    tiles.cols.set(String(B.length));
    ["logistic", "mlp", "gbdt"].forEach(function (m) {
      tiles[m].set(VE.num(D.f1[m][e].f1.mean));
    });
  }
  draw();
});
