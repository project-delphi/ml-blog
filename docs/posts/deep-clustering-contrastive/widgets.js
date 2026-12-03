/* Widget for "Deep Clustering, Part 3". A 3D scene on widget-kit's stage
 * plus two SVG heat maps.
 *
 *   widget-cc-dual   CC on MNIST (seed 0): 20 probe images (two per digit),
 *                    each augmented twice. The cluster head turns each view
 *                    into a row of 10 probabilities, so a batch is two
 *                    20 x 10 matrices. CC contrasts their rows (instances)
 *                    and their columns (clusters).
 *
 * Numbers come from widget-data/data.js (src/export_widget_data.py in Part 1);
 * this file only draws.
 */
"use strict";

WK.mount("widget-cc-dual", function (root) {
  var D = WK.data("cc-dual");
  if (!D) throw new Error("cc-dual data missing");
  var S = D.snaps, y = D.y, N = y.length, K = S[0].ca[0].length;

  var f = WK.frame({
    title: "Rows and columns of CC's assignment matrices",
    note: "Two slabs of cubes are the cluster head's output for two augmented views of the same " +
      "20 images (rows, grouped by digit) over 10 clusters (columns); a cube's size is the " +
      "probability. The left heat map compares the instance head's vectors across the two views " +
      "(rows), the right compares the cluster head's columns across the two views. Training pushes both towards a bright diagonal."
  });
  root.appendChild(f.root);

  var cur = 0, col = 0, stage = null, cubes;
  var ep = WK.slider({
    label: "Epoch", min: 0, max: S.length - 1, step: 1, value: 0,
    fmt: function (v) { return S[v].epoch === 0 ? "start (random weights)" : "epoch " + S[v].epoch; },
    oninput: function (v) { cur = v; draw(); }
  });
  var pc = WK.slider({
    label: "Highlight cluster column", min: 0, max: K - 1, step: 1, value: 0,
    fmt: function (v) { return "cluster " + v; },
    oninput: function (v) { col = v; draw(); }
  });
  f.controls.appendChild(ep.root);
  f.controls.appendChild(pc.root);

  // Two heat maps side by side.
  var W = 300, Hh = 330;
  var svg = WK.svg(2 * W + 40, Hh);
  svg.style.maxWidth = "100%";
  var heat = WK.el("div", { style: { marginTop: "0.5rem" } }, svg);
  f.body.appendChild(heat);

  var tAcc = WK.stat({ label: "accuracy (all 70,000)" });
  var tConf = WK.stat({ label: "row confidence: mean top probability" });
  var tBal = WK.stat({ label: "column balance: entropy of cluster sizes / log 10" });
  var tGap = WK.stat({ label: "column similarity: matching pair minus others" });
  [tAcc, tConf, tBal, tGap].forEach(function (t) { f.stats.appendChild(t.root); });

  function map(M, x0, title, rowsAre) {
    var n = M.length, cell = (W - 20) / n, g = WK.h("g", {});
    g.appendChild(WK.h("text", { x: x0, y: 14, fill: "ink", "font-size": 12, text: title }));
    for (var i = 0; i < n; i++) for (var j = 0; j < n; j++) {
      var v = Math.max(0, M[i][j]);
      g.appendChild(WK.h("rect", { x: x0 + j * cell, y: 24 + i * cell, width: cell - 1, height: cell - 1,
        fill: "c1", "fill-opacity": (0.06 + 0.94 * v).toFixed(3),
      }));
    }
    g.appendChild(WK.h("text", { x: x0, y: 24 + n * cell + 14, fill: "muted", "font-size": 11,
      text: rowsAre ? "instance head: view A rows × view B rows" : "cluster head: view A columns × view B columns" }));
    return g;
  }

  function draw() {
    var s = S[cur], i, j;
    tAcc.set(s.acc === null || s.acc === undefined ? "–" : (100 * s.acc).toFixed(1) + "%");
    var conf = 0, mass = new Array(K).fill(0), tot = 0;
    for (i = 0; i < N; i++) {
      conf += Math.max.apply(null, s.ca[i]);
      for (j = 0; j < K; j++) { mass[j] += s.ca[i][j]; tot += s.ca[i][j]; }
    }
    tConf.set((conf / N).toFixed(2));
    var h = 0;
    mass.forEach(function (m) { var p = m / tot; if (p > 0) h -= p * Math.log(p); });
    tBal.set((h / Math.log(K)).toFixed(2));
    var dg = 0, off = 0;
    for (i = 0; i < K; i++) for (j = 0; j < K; j++) { if (i === j) dg += s.clus[i][j]; else off += s.clus[i][j]; }
    tGap.set((dg / K - off / (K * (K - 1))).toFixed(2));

    WK.clear(svg);
    svg.appendChild(map(s.inst, 0, "Instance level: 20 images", true));
    svg.appendChild(map(s.clus, W + 40, "Cluster level: 10 clusters", false));

    if (!stage) return;
    var list = [], dx = 0.55, dy = 0.3;
    for (i = 0; i < N; i++) for (j = 0; j < K; j++) {
      var on = j === col;
      [[s.ca, 0, "c1"], [s.cb, 1.6, "c2"]].forEach(function (v) {
        list.push({ at: [(j - (K - 1) / 2) * dx, ((N - 1) / 2 - i) * dy, v[1]],
                    size: 0.03 + 0.25 * v[0][i][j], token: on ? "accent" : v[2], mix: on ? 0 : 0.35 });
      });
    }
    cubes.set(list);
    stage.render();
  }

  draw();
  WKStage.create(f.body, {
    label: "Two stacked 20 by 10 grids of cubes, one per augmented view; cube size is the probability an image belongs to a cluster.",
    view: { az: -60, el: 28, dist: 13 }
  }, function (s) {
    stage = s;
    cubes = s.boxes(2 * N * K, {});
    var lA = s.label("view A", "c1"), lB = s.label("view B", "c2");
    lA.set([-(K / 2 + 1) * 0.55, (N / 2) * 0.3, 0]);
    lB.set([-(K / 2 + 1) * 0.55, (N / 2) * 0.3, 1.6]);
    for (var i = 0; i < N; i += 2) s.label(String(y[i]), "muted").set([-(K / 2 + 0.3) * 0.55, ((N - 1) / 2 - i - 0.5) * 0.3, 0]);
    draw();
  });
  // The stage box goes in before the heat maps.
  f.body.appendChild(heat);
});
