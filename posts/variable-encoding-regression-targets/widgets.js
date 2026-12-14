/* Part 7 widget: Ames houses, predicted against actual price for one test
 * split, and the error in each fifth of the price range over five seeds.
 * Data: widget-data/data.js, written by
 * `.venv-variable-encoding/bin/python -m vencoding.runs.widgets` from
 * series/variable-encoding/cache/regression_preds.csv.gz and
 * regression_scores.csv. Drawing helpers: vekit.js. */
"use strict";

WK.mount("widget-prices", function (root, WK) {
  var D = window.WK_DATA;
  var h = function () { return WK.h.apply(null, arguments); };
  var state = { model: "linear", enc: "raw" };
  var LO = 30000, HI = 800000;
  var f = WK.frame({
    title: "Write the price, then predict it",
    note: "Dots: one test split, one dot per house. Bars and tiles: test rows of five seeds, mean; whiskers run from the lowest seed to the highest."
  });

  var models = D.models.map(function (m) { return { value: m, label: D.labels[m] }; });
  var encs = D.order.map(function (e) { return { value: e, label: D.labels[e] }; });
  f.controls.appendChild(WK.toggle({ label: "Model", options: models, value: state.model,
    onchange: function (v) { state.model = v; draw(); } }).root);
  f.controls.appendChild(WK.toggle({ label: "Price written as", options: encs, value: state.enc,
    onchange: function (v) { state.enc = v; draw(); } }).root);

  var scatterBox = WK.el("div"), bandBox = WK.el("div");
  f.body.appendChild(scatterBox);
  f.body.appendChild(bandBox);

  var tiles = {
    rmse: WK.stat({ label: "RMSE", value: "" }),
    mae: WK.stat({ label: "mean absolute error", value: "" }),
    w10: WK.stat({ label: "within 10% of the price", value: "" }),
    bias: WK.stat({ label: "bias (mean of predicted − actual)", value: "" })
  };
  Object.keys(tiles).forEach(function (k) { f.stats.appendChild(tiles[k].root); });
  root.appendChild(f.root);

  function money(v) {
    var s = "$" + Math.round(Math.abs(v)).toLocaleString("en-US");
    return v < 0 ? "−" + s : s;
  }

  function scatter(pred, token) {
    var W = 660, H = 340, m = { l: 64, r: 16, t: 14, b: 44 };
    var svg = WK.svg(W, H, { "aria-label": "Predicted against actual price" });
    var lg = function (v) { return Math.log10(Math.max(LO, Math.min(HI, v))); };
    var X = WK.lin([lg(LO), lg(HI)], [m.l, W - m.r]), Y = WK.lin([lg(LO), lg(HI)], [H - m.b, m.t]);
    [50000, 100000, 200000, 400000, 800000].forEach(function (t) {
      var label = "$" + t / 1000 + "k";
      svg.appendChild(h("line", { x1: m.l, x2: W - m.r, y1: Y(lg(t)), y2: Y(lg(t)), stroke: "rule", "stroke-width": 0.6 }));
      svg.appendChild(h("line", { x1: X(lg(t)), x2: X(lg(t)), y1: m.t, y2: H - m.b, stroke: "rule", "stroke-width": 0.6 }));
      svg.appendChild(h("text", { x: m.l - 6, y: Y(lg(t)) + 4, "text-anchor": "end", "font-size": 10, fill: "muted", text: label }));
      svg.appendChild(h("text", { x: X(lg(t)), y: H - m.b + 16, "text-anchor": "middle", "font-size": 10, fill: "muted", text: label }));
    });
    svg.appendChild(h("line", { x1: X(lg(LO)), y1: Y(lg(LO)), x2: X(lg(HI)), y2: Y(lg(HI)),
      stroke: "ink", "stroke-width": 1, "stroke-dasharray": "4 3" }));
    D.price.forEach(function (p, i) {
      svg.appendChild(h("circle", { cx: X(lg(p)), cy: Y(lg(pred[i])), r: 2.6, fill: token, "fill-opacity": 0.6 }));
    });
    svg.appendChild(h("text", { x: (m.l + W - m.r) / 2, y: H - 8, "text-anchor": "middle", "font-size": 11,
      fill: "ink", text: "actual price" }));
    svg.appendChild(h("text", { x: 14, y: (m.t + H - m.b) / 2, "text-anchor": "middle", "font-size": 11, fill: "ink",
      transform: "rotate(-90 14 " + (m.t + H - m.b) / 2 + ")", text: "predicted price" }));
    return svg;
  }

  function draw() {
    var pred = D.pred[state.model][state.enc], token = D.tokens[state.enc];
    var low = pred.filter(function (v) { return v < LO; }).length;
    var high = pred.filter(function (v) { return v > HI; }).length;
    var title = "Predicted against actual, " + D.price.length + " test houses; on the dashed line a prediction is exact";
    if (low) title += ". " + low + " predictions below $30k sit on the bottom edge";
    if (high) title += ". " + high + " predictions above $800k sit on the top edge";
    WK.clear(scatterBox);
    scatterBox.appendChild(VE.panel(title, scatter(pred, token)));

    var e = D.band_error[state.model][state.enc];
    var top = Math.max.apply(null, e.hi);
    var xmax = Math.max(30, Math.ceil(top * 10) * 10);
    WK.clear(bandBox);
    bandBox.appendChild(VE.panel("Mean error as a share of the price, in each fifth of the price range",
      VE.bars({ items: D.bands.map(function (b, i) {
        return { label: b, mean: 100 * e.mean[i], lo: 100 * e.lo[i], hi: 100 * e.hi[i], token: token, strong: true };
      }), xlim: [0, xmax], xlabel: "mean error, % of the price", width: 660, left: 120, digits: 1 })));

    var s = D.scores[state.model][state.enc];
    tiles.rmse.set(money(s.rmse.mean));
    tiles.mae.set(money(s.mae.mean));
    tiles.w10.set(Math.round(100 * s.within_10.mean) + "%");
    tiles.bias.set(money(s.bias.mean));
  }
  draw();
});
