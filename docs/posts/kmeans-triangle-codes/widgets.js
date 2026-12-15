/* Widget for "Triangle codes". Every number comes from model.js
 * (TriangleModel); this file only draws. The data is the synthetic two-moons
 * set and its K-means codebooks from widget-data/data.js.
 *
 * The picture: the 400 points in muted, the K centroids numbered, and a
 * draggable probe x. Each centroid is joined to x by a line that is solid
 * accent when z_k = ||x - c_k|| is below the threshold t and thin dashed muted
 * when it is not; the dashed circle around x has radius t, so the centroids
 * inside it are exactly the active ones. The bar chart below shows z_k with the
 * threshold drawn across it, and the second one shows the code for the
 * selected encoding. Built on widget-kit (WK); colours are theme tokens.
 */
"use strict";

(function () {
  var M = TriangleModel;

  var SIZE = 560, PAD = 28;
  var BW = 360, BH = 168, BLEFT = 38, BRIGHT = 10, BTOP = 16, BBOT = 22;

  function sig(x, d) {
    var a = Math.abs(x);
    var digits = d === undefined ? 2 : d;
    if (digits > 0 && a < 0.5 * Math.pow(10, -digits)) x = 0;   // no "-0.00"
    if (a >= 1000) return Math.round(x).toLocaleString("en-US");
    if (a >= 100) return x.toFixed(0);
    if (a >= 10) return x.toFixed(1);
    return x.toFixed(digits);
  }

  WK.mount("widget-triangle", function (root) {
    var D = WK.data("triangles");
    if (!D) {
      root.appendChild(WK.el("p", { class: "widget-note",
        text: "The widget data (widget-data/data.js) did not load." }));
      return;
    }
    var bounds = D.bounds;
    var state = {
      K: 8, encoding: "triangle", threshold: "mean",
      background: "count", selected: 0, probe: M.PROBE.slice()
    };

    // Data units to SVG units: one scale for both axes, so the threshold
    // circle is a circle and distances can be compared by eye.
    var spanX = bounds[1] - bounds[0], spanY = bounds[3] - bounds[2];
    var s = (SIZE - 2 * PAD) / Math.max(spanX, spanY);
    var ox = PAD + ((SIZE - 2 * PAD) - s * spanX) / 2;
    var oy = PAD + ((SIZE - 2 * PAD) - s * spanY) / 2;
    function sx(v) { return ox + (v - bounds[0]) * s; }
    function sy(v) { return SIZE - oy - (v - bounds[2]) * s; }
    function ix(px) { return bounds[0] + (px - ox) / s; }
    function iy(py) { return bounds[2] + (SIZE - oy - py) / s; }
    function clamp(v, lo, hi) { return v < lo ? lo : v > hi ? hi : v; }

    function centroids() { return D.centroids[String(state.K)]; }
    function dist() { return M.distances(state.probe, centroids()); }

    // ------------------------------------------------------------- controls
    var f = WK.frame({
      title: "Triangle codes from a k-means codebook",
      note: "400 points on two moons, standardized, with a k-means codebook fitted for each K. " +
        "Drag x: a centroid is active (solid line, positive code) when it is nearer than the " +
        "threshold, so it falls inside the circle of radius t around x. With the mean threshold " +
        "f_k = max(0, μ − z_k) the active count moves with x; with the median threshold " +
        "f~k = max(0, m − z_k) exactly floor(K/2) centroids are always active. Click a centroid " +
        "to select it for the f_k background. The ||f||_1 tile is the mean-threshold code only."
    });

    var kSlider = WK.slider({
      label: "Clusters K", min: 2, max: 16, step: 1, value: state.K,
      fmt: function (v) { return String(v); },
      oninput: function (v) { state.K = v; if (state.selected >= v) state.selected = 0; build(); }
    });
    var encToggle = WK.toggle({
      label: "Code", value: state.encoding,
      options: [{ value: "onehot", label: "one\u2011hot" },
        { value: "triangle", label: "triangle" },
        { value: "rbf", label: "Gaussian" }],
      onchange: function (v) { state.encoding = v; update(); }
    });
    var thrToggle = WK.toggle({
      label: "Triangle threshold", value: state.threshold,
      options: [{ value: "mean", label: "mean μ" }, { value: "median", label: "median m" }],
      onchange: function (v) { state.threshold = v; build(); }
    });
    var bgToggle = WK.toggle({
      label: "Background", value: state.background,
      options: [{ value: "none", label: "none" },
        { value: "count", label: "active count a(x)" },
        { value: "code", label: "f_k · centroid 1" }],
      onchange: function (v) { state.background = v; drawField(); markSelected(); }
    });
    f.controls.appendChild(kSlider.root);
    f.controls.appendChild(encToggle.root);
    f.controls.appendChild(thrToggle.root);
    f.controls.appendChild(bgToggle.root);

    // ---------------------------------------------------------------- svgs
    var plot = WK.svg(SIZE, SIZE, {
      role: "group",
      "aria-label": "Two moons with a k-means codebook and a draggable probe point x; " +
        "lines to each centroid are solid when that centroid is closer than the threshold."
    });
    var zChart = WK.svg(BW, BH, {
      "aria-label": "Bar chart of the distance z_k from x to each centroid, with the threshold drawn across it."
    });
    var codeChart = WK.svg(BW, BH, {
      "aria-label": "Bar chart of the code produced by the selected encoding."
    });

    var plotBox = WK.el("div", { style: { flex: "1 1 340px", minWidth: "240px" } }, plot);
    var chartsBox = WK.el("div", { style: { flex: "1 1 300px", minWidth: "240px" } },
      zChart, codeChart);
    f.body.appendChild(WK.el("div", {
      style: { display: "flex", flexWrap: "wrap", gap: "1rem", alignItems: "flex-start" }
    }, plotBox, chartsBox));

    var stats = {
      mu: WK.stat({ label: "μ(z), mean distance", value: "" }),
      med: WK.stat({ label: "m(z), median distance", value: "" }),
      act: WK.stat({ label: "active units (z_k < t)", value: "" }),
      near: WK.stat({ label: "nearest centroid", value: "" }),
      l1: WK.stat({ label: "||f||₁, mean-threshold code", value: "" }),
      ident: WK.stat({ label: "(K/2)·MAD(z)", value: "",
        hint: "equals ||f||₁ for the mean threshold only" })
    };
    Object.keys(stats).forEach(function (key) { f.stats.appendChild(stats[key].root); });
    root.appendChild(f.root);

    // ------------------------------------------------------------ drawing
    var fieldG = null, dotsG = null, centG = null, linesG = null, probeG = null;
    var lineEls = [], circleEl = null, probeEl = null;

    function build() {
      WK.clear(plot);
      fieldG = WK.h("g", { "pointer-events": "none" });
      dotsG = WK.h("g", { "pointer-events": "none" });
      linesG = WK.h("g", { "pointer-events": "none" });
      centG = WK.h("g", {});
      plot.appendChild(fieldG);
      plot.appendChild(dotsG);
      plot.appendChild(linesG);
      plot.appendChild(centG);

      var C = centroids(), k;
      for (k = 0; k < C.length; k++) {
        lineEls[k] = WK.h("line", { stroke: "muted", "stroke-width": 1, opacity: 0.8 });
        linesG.appendChild(lineEls[k]);
      }
      circleEl = WK.h("circle", { cx: 0, cy: 0, r: 0, fill: "accent", "fill-opacity": 0.07,
        stroke: "accent", "stroke-width": 1.4, "stroke-dasharray": "5 4",
        "pointer-events": "none" });
      linesG.appendChild(circleEl);

      // The centroids: a marker, its number, and a click target.
      for (k = 0; k < C.length; k++) {
        (function (idx) {
          var g = WK.h("g", {
            role: "button", tabindex: 0,
            "aria-label": "select centroid " + (idx + 1),
            style: { cursor: "pointer" }
          });
          g._marker = WK.h("circle", { cx: sx(C[idx][0]), cy: sy(C[idx][1]), r: 9,
            fill: "surface", stroke: "ink", "stroke-width": 1.5 });
          g._text = WK.h("text", { x: sx(C[idx][0]), y: sy(C[idx][1]) + 3.5,
            "text-anchor": "middle", "font-size": 10, "font-weight": 700, fill: "ink" },
            String(idx + 1));
          g.appendChild(g._marker);
          g.appendChild(g._text);
          g.addEventListener("click", function () { select(idx); });
          g.addEventListener("keydown", function (ev) {
            if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); select(idx); }
          });
          centG.appendChild(g);
        })(k);
      }

      // The probe, with a generous invisible hit circle for dragging. It sits above
      // the centroids, so a press that never moves is passed on as a click to the
      // centroid under it: x can sit on a centroid and both stay usable.
      probeG = WK.h("g", {});
      var hit = WK.h("circle", { cx: sx(state.probe[0]), cy: sy(state.probe[1]), r: 20,
        fill: "accent", "fill-opacity": 0, "pointer-events": "all",
        style: { touchAction: "none" } });
      // The dot and its label sit on top of the hit circle; without
      // pointer-events: none they swallow a press on the dot itself.
      probeEl = WK.h("circle", { cx: sx(state.probe[0]), cy: sy(state.probe[1]), r: 7,
        fill: "accent", stroke: "surface", "stroke-width": 2, "pointer-events": "none" });
      var label = WK.h("text", { x: sx(state.probe[0]) + 12, y: sy(state.probe[1]) - 12,
        "font-size": 13, "font-weight": 700, fill: "accent", "pointer-events": "none" }, "x");
      probeG.appendChild(hit);
      probeG._hit = hit;
      probeG.appendChild(probeEl);
      probeG.appendChild(label);
      probeG._label = label;
      plot.appendChild(probeG);

      var press = null;
      WK.drag(hit, plot, {
        start: function (px, py) { press = { x: px, y: py, moved: false }; },
        move: function (px, py) {
          if (!press.moved && Math.hypot(px - press.x, py - press.y) < 3) return;
          press.moved = true;
          state.probe = [clamp(ix(px), bounds[0], bounds[1]),
            clamp(iy(py), bounds[2], bounds[3])];
          update();
        },
        end: function () {
          if (press.moved) return;
          var C = centroids();
          for (var j = 0; j < C.length; j++) {
            if (Math.hypot(sx(C[j][0]) - press.x, sy(C[j][1]) - press.y) <= 9) { select(j); return; }
          }
        }
      });

      // The points never move, so they are drawn once per K.
      for (var i = 0; i < D.points.length; i++) {
        dotsG.appendChild(WK.h("circle", { cx: sx(D.points[i][0]), cy: sy(D.points[i][1]),
          r: 2.1, fill: "muted", "fill-opacity": 0.5 }));
      }

      drawField();
      markSelected();
      update();
    }

    function markSelected() {
      var C = centroids();
      for (var k = 0; k < C.length; k++) {
        var g = centG.childNodes[k];
        if (!g || !g._marker) continue;
        var on = k === state.selected && state.background === "code";
        g._marker.style.fill = WK.cssVar(on ? "accent" : "surface");
        g._text.style.fill = WK.cssVar(on ? "surface" : "ink");
      }
      var buttons = bgToggle.root.querySelectorAll("button");
      if (buttons.length === 3) {
        buttons[2].textContent = "f_k · centroid " + (state.selected + 1);
      }
    }

    function select(idx) {
      state.selected = idx;
      if (state.background !== "code") {
        state.background = "code";
        bgToggle.set("code", true);
      }
      markSelected();
      drawField();
      update();
    }

    // --------------------------------------------------------- background
    function drawField() {
      if (!fieldG) return;
      WK.clear(fieldG);
      if (state.background === "none") return;
      var C = centroids(), NX = 40, NY = 40, scaleVal = 1;
      var vals;
      if (state.background === "count") {
        vals = M.grid(C, NX, NY, bounds, function (x, y, z) {
          return M.activeCount(z, state.threshold) / state.K;
        });
      } else {
        var k = state.selected;
        vals = M.grid(C, NX, NY, bounds, function (x, y, z) {
          return Math.max(0, M.threshold(z, state.threshold) - z[k]);
        });
        scaleVal = 0;
        for (var j = 0; j < vals.values.length; j++) {
          for (var i = 0; i < vals.values[j].length; i++) {
            if (vals.values[j][i] > scaleVal) scaleVal = vals.values[j][i];
          }
        }
        if (!(scaleVal > 0)) scaleVal = 1;
      }
      var token = state.background === "count" ? "c1" : "c2";
      var w = vals.dx * s + 0.6, h = vals.dy * s + 0.6;
      for (var jj = 0; jj < vals.ny; jj++) {
        var yScreen = sy(vals.y0 + (jj + 1) * vals.dy);
        for (var ii = 0; ii < vals.nx; ii++) {
          var v = vals.values[jj][ii] / scaleVal;
          fieldG.appendChild(WK.h("rect", {
            x: sx(vals.x0 + ii * vals.dx) - 0.3, y: yScreen - 0.3,
            width: w, height: h, fill: token,
            "fill-opacity": (0.04 + 0.8 * v).toFixed(3)
          }));
        }
      }
    }

    // -------------------------------------------------------------- update
    function update() {
      if (!probeEl) return;
      var C = centroids(), z = dist();
      var t = M.threshold(z, state.threshold);
      var mask = M.activeMask(z, state.threshold);
      var a = 0, k;
      for (k = 0; k < mask.length; k++) if (mask[k]) a++;

      // The probe and the circle of radius t: everything inside it is active.
      var px = sx(state.probe[0]), py = sy(state.probe[1]);
      probeEl.setAttribute("cx", px);
      probeEl.setAttribute("cy", py);
      probeG._hit.setAttribute("cx", px);
      probeG._hit.setAttribute("cy", py);
      probeG._label.setAttribute("x", px + 12);
      probeG._label.setAttribute("y", py - 12);
      circleEl.setAttribute("cx", px);
      circleEl.setAttribute("cy", py);
      circleEl.setAttribute("r", (t * s).toFixed(2));

      for (k = 0; k < C.length; k++) {
        var el = lineEls[k];
        el.setAttribute("x1", px);
        el.setAttribute("y1", py);
        el.setAttribute("x2", sx(C[k][0]));
        el.setAttribute("y2", sy(C[k][1]));
        el.style.stroke = WK.cssVar(mask[k] ? "accent" : "muted");
        el.setAttribute("stroke-width", mask[k] ? 2.2 : 1);
        el.setAttribute("opacity", mask[k] ? 0.95 : 0.55);
        if (mask[k]) el.removeAttribute("stroke-dasharray");
        else el.setAttribute("stroke-dasharray", "3 4");
      }

      drawZBars(z, t, mask);
      drawCode(z, mask);

      var nearest = z.indexOf(Math.min.apply(null, z));
      stats.mu.set(sig(M.mu(z), 3));
      stats.med.set(sig(M.median(z), 3));
      stats.act.set(a + " of " + state.K);
      stats.act.root.querySelector(".widget-stat-label").textContent =
        "active units (z_k < " + (state.threshold === "mean" ? "μ" : "m") + ") · a/K = " +
        (a / state.K).toFixed(3);
      stats.near.set("#" + (nearest + 1) + " at " + sig(z[nearest], 3));
      stats.l1.set(M.l1(z).toFixed(4));
      stats.ident.set(M.l1Identity(z).toFixed(4));
    }

    function barGeometry(K) {
      var bw = (BW - BLEFT - BRIGHT) / K;
      return { bw: bw, x: function (k) { return BLEFT + k * bw; } };
    }

    function axes(svgEl, vmax, title) {
      WK.clear(svgEl);
      var base = BH - BBOT;
      svgEl.appendChild(WK.h("text", { x: BLEFT, y: 11, "font-size": 10, fill: "muted" }, title));
      svgEl.appendChild(WK.h("line", { x1: BLEFT, x2: BW - BRIGHT, y1: base, y2: base,
        stroke: "rule", "stroke-width": 1 }));
      var yOf = function (v) { return base - (v / vmax) * (base - BTOP); };
      svgEl.appendChild(WK.h("text", { x: BLEFT - 5, y: base + 3, "text-anchor": "end",
        "font-size": 9, fill: "muted" }, "0"));
      svgEl.appendChild(WK.h("text", { x: BLEFT - 5, y: BTOP + 4, "text-anchor": "end",
        "font-size": 9, fill: "muted" }, sig(vmax, vmax < 2 ? 1 : 0)));
      return { yOf: yOf, base: base };
    }

    function drawZBars(z, t, mask) {
      var K = state.K, geo = barGeometry(K);
      var vmax = Math.max.apply(null, z) * 1.06;
      var ax = axes(zChart, vmax, "z_k = ||x − c_k||, with the threshold");
      for (var k = 0; k < K; k++) {
        var x = geo.x(k), y = ax.yOf(z[k]);
        zChart.appendChild(WK.h("rect", { x: x + 1, y: y, width: Math.max(1, geo.bw - 2),
          height: Math.max(0, ax.base - y), fill: mask[k] ? "accent" : "rule" }));
        zChart.appendChild(WK.h("text", { x: x + geo.bw / 2, y: BH - 7, "text-anchor": "middle",
          "font-size": K > 12 ? 8 : 9, fill: mask[k] ? "ink" : "muted" }, String(k + 1)));
      }
      if (state.threshold === "mean") {
        zChart.appendChild(WK.h("line", { x1: BLEFT, x2: BW - BRIGHT, y1: ax.yOf(t), y2: ax.yOf(t),
          stroke: "accent", "stroke-width": 1.6, "stroke-dasharray": "6 3" }));
        zChart.appendChild(WK.h("line", { x1: BLEFT, x2: BW - BRIGHT, y1: ax.yOf(M.median(z)),
          y2: ax.yOf(M.median(z)), stroke: "muted", "stroke-width": 1, "stroke-dasharray": "2 3",
          opacity: 0.55 }));
      } else {
        zChart.appendChild(WK.h("line", { x1: BLEFT, x2: BW - BRIGHT, y1: ax.yOf(t), y2: ax.yOf(t),
          stroke: "accent", "stroke-width": 1.6, "stroke-dasharray": "6 3" }));
        zChart.appendChild(WK.h("line", { x1: BLEFT, x2: BW - BRIGHT, y1: ax.yOf(M.mu(z)),
          y2: ax.yOf(M.mu(z)), stroke: "muted", "stroke-width": 1, "stroke-dasharray": "2 3",
          opacity: 0.55 }));
      }
    }

    function drawCode(z, mask) {
      var K = state.K, geo = barGeometry(K);
      var sigma = M.sigmaFor(D.points, centroids());
      var values;
      var title;
      if (state.encoding === "onehot") {
        values = M.onehot(z);
        title = "h_k(x), one-hot";
      } else if (state.encoding === "rbf") {
        values = M.rbf(z, sigma);
        title = "r_k(x), Gaussian with σ = " + sig(sigma, 2);
      } else {
        values = state.threshold === "median" ? M.triangleMedian(z) : M.triangle(z);
        title = state.threshold === "median"
          ? "f~k(x) = max(0, m − z_k)" : "f_k(x) = max(0, μ − z_k)";
      }
      var vmax = Math.max(0.001, Math.max.apply(null, values));
      var ax = axes(codeChart, vmax, title);
      // The triangle codes colour by their own active set. The one-hot code
      // has one lit unit, and the RBF code has no zeros, so neither borrows the
      // triangle's mask.
      for (var k = 0; k < K; k++) {
        var x = geo.x(k), y = ax.yOf(values[k]);
        var on = state.encoding === "rbf" ? true
          : state.encoding === "onehot" ? values[k] > 0 : mask[k];
        var barFill = state.encoding === "rbf" ? "c1" : (on ? "accent" : "rule");
        codeChart.appendChild(WK.h("rect", { x: x + 1, y: y, width: Math.max(1, geo.bw - 2),
          height: Math.max(0, ax.base - y), fill: barFill }));
        codeChart.appendChild(WK.h("text", { x: x + geo.bw / 2, y: BH - 7, "text-anchor": "middle",
          "font-size": K > 12 ? 8 : 9, fill: on ? "ink" : "muted" }, String(k + 1)));
      }
      if (state.encoding === "onehot") {
        codeChart.appendChild(WK.h("text", { x: BW - BRIGHT, y: BTOP + 4, "text-anchor": "end",
          "font-size": 9, fill: "muted" }, "Σ = 1"));
      }
    }

    build();
  });
})();

// ======================================================================= nudge
// The opening widget, "widget-nudge": slide x along one line through the K = 8
// codebook and compare the one-hot and triangle codes at x and at x + δ. The
// map shades the four cells the line crosses; the traces below draw every
// feature along the whole line, so the one-hot features read as steps and the
// triangle features as tents. Every number comes from model.js; check_model.js
// prints the ones the post quotes.
(function () {
  var M = TriangleModel;
  var K = 8;
  var TOKENS = ["c2", "c3", "c4", "c5"];   // the crossed cells, in path order

  function fx(v, d) { return (Math.abs(v) < 0.0005 ? 0 : v).toFixed(d === undefined ? 3 : d); }

  WK.mount("widget-nudge", function (root) {
    var D = WK.data("triangles");
    if (!D) {
      root.appendChild(WK.el("p", { class: "widget-note",
        text: "The widget data (widget-data/data.js) did not load." }));
      return;
    }
    var C = D.centroids[String(K)];
    var P = M.PATH;
    var cuts = M.boundaries(C);
    var crossed = [cuts[0].left].concat(cuts.map(function (c) { return c.right; }));
    var tokenOf = {};
    crossed.forEach(function (k, i) { tokenOf[k] = TOKENS[i % TOKENS.length]; });
    function tok(k) { return tokenOf[k] || "muted"; }
    var state = { s: P.start, d: P.nudge };

    // ------------------------------------------------------------ controls
    var f = WK.frame({
      title: "Nudge x: one-hot against triangle",
      note: "The same two moons and K = 8 codebook as the threshold explorer. Slide x along " +
        "the dashed line. A one-hot feature is a step: 1 inside its cell, 0 outside, so a nudge " +
        "changes nothing until x crosses a boundary, then changes the whole code. A triangle " +
        "feature is a tent: it rises as x nears its centroid and falls away, so every nudge " +
        "changes it a little and none changes it a lot."
    });
    var posSlider = WK.slider({
      label: "Position of x along the line, x₁", min: P.from, max: +(P.to - state.d).toFixed(2),
      step: 0.01, value: state.s, fmt: function (v) { return v.toFixed(2); },
      oninput: function (v) { state.s = v; update(); }
    });
    var dSlider = WK.slider({
      label: "Nudge size δ", min: 0.01, max: 0.5, step: 0.01, value: state.d,
      fmt: function (v) { return v.toFixed(2); },
      oninput: function (v) {
        state.d = v;
        var hi = +(P.to - v).toFixed(2);
        posSlider.input.max = hi;
        if (state.s > hi) { state.s = hi; posSlider.set(hi, true); }
        update();
      }
    });
    f.controls.appendChild(posSlider.root);
    f.controls.appendChild(dSlider.root);

    // ----------------------------------------------------------------- map
    var MS = 300, MP = 12, bounds = D.bounds;
    var span = Math.max(bounds[1] - bounds[0], bounds[3] - bounds[2]);
    var sc = (MS - 2 * MP) / span;
    var ox = MP + ((MS - 2 * MP) - sc * (bounds[1] - bounds[0])) / 2;
    var oy = MP + ((MS - 2 * MP) - sc * (bounds[3] - bounds[2])) / 2;
    function sx(v) { return ox + (v - bounds[0]) * sc; }
    function sy(v) { return MS - oy - (v - bounds[2]) * sc; }

    var map = WK.svg(MS, MS, { "aria-label": "Two moons with the K = 8 codebook, the four cells " +
      "the line crosses shaded, and x and x + δ marked on the line." });
    var cells = M.grid(C, 60, 60, bounds, function (x, y, z) { return M.nearest(z); });
    var cw = cells.dx * sc + 0.6, ch = cells.dy * sc + 0.6, j, i, k;
    for (j = 0; j < cells.ny; j++) {
      for (i = 0; i < cells.nx; i++) {
        k = cells.values[j][i];
        if (!(k in tokenOf)) continue;
        map.appendChild(WK.h("rect", { x: sx(cells.x0 + i * cells.dx) - 0.3,
          y: sy(cells.y0 + (j + 1) * cells.dy) - 0.3, width: cw, height: ch,
          fill: tok(k), "fill-opacity": 0.16 }));
      }
    }
    for (i = 0; i < D.points.length; i++) {
      map.appendChild(WK.h("circle", { cx: sx(D.points[i][0]), cy: sy(D.points[i][1]), r: 1.6,
        fill: "muted", "fill-opacity": 0.5 }));
    }
    map.appendChild(WK.h("line", { x1: sx(P.from), x2: sx(P.to), y1: sy(P.y), y2: sy(P.y),
      stroke: "ink", "stroke-width": 1, "stroke-dasharray": "4 3", opacity: 0.6 }));
    for (k = 0; k < K; k++) {
      map.appendChild(WK.h("circle", { cx: sx(C[k][0]), cy: sy(C[k][1]), r: 8, fill: "surface",
        stroke: k in tokenOf ? tok(k) : "ink", "stroke-width": k in tokenOf ? 2.5 : 1.2 }));
      map.appendChild(WK.h("text", { x: sx(C[k][0]), y: sy(C[k][1]) + 3.3, "text-anchor": "middle",
        "font-size": 9, "font-weight": 700, fill: "ink" }, String(k + 1)));
    }
    var seg = WK.h("line", { stroke: "accent", "stroke-width": 2.5 });
    var dotA = WK.h("circle", { r: 5.5, fill: "accent", stroke: "surface", "stroke-width": 1.5 });
    var dotB = WK.h("circle", { r: 5.5, fill: "surface", stroke: "accent", "stroke-width": 2 });
    var labA = WK.h("text", { "font-size": 11, "font-weight": 700, fill: "accent",
      "text-anchor": "end" }, "x");
    var labB = WK.h("text", { "font-size": 11, "font-weight": 700, fill: "accent" }, "x + δ");
    [seg, dotA, dotB, labA, labB].forEach(function (e) { map.appendChild(e); });

    // ---------------------------------------------------------- bar charts
    var BW = 330, BH = 128, BL = 30, BR = 8, BT = 18, BB = 20;
    function barChart(label) {
      return WK.svg(BW, BH, { "aria-label": label });
    }
    var hChart = barChart("One-hot code at x (solid) and at x + δ (pale).");
    var fChart = barChart("Triangle code at x (solid) and at x + δ (pale).");
    // Fixed scales, so a bar's height means the same thing at every position.
    var F_MAX = 2;

    function drawBars(svg, a, b, vmax, title) {
      WK.clear(svg);
      var base = BH - BB, bw = (BW - BL - BR) / K;
      var yOf = function (v) { return base - (v / vmax) * (base - BT); };
      svg.appendChild(WK.h("text", { x: BL, y: 11, "font-size": 10, fill: "muted" }, title));
      svg.appendChild(WK.h("line", { x1: BL, x2: BW - BR, y1: base, y2: base, stroke: "rule" }));
      svg.appendChild(WK.h("text", { x: BL - 4, y: base + 3, "text-anchor": "end", "font-size": 9,
        fill: "muted" }, "0"));
      svg.appendChild(WK.h("text", { x: BL - 4, y: BT + 4, "text-anchor": "end", "font-size": 9,
        fill: "muted" }, String(vmax)));
      for (var k = 0; k < K; k++) {
        var x0 = BL + k * bw, w = (bw - 4) / 2;
        svg.appendChild(WK.h("rect", { x: x0 + 2, y: yOf(a[k]), width: w,
          height: Math.max(0, base - yOf(a[k])), fill: tok(k) }));
        svg.appendChild(WK.h("rect", { x: x0 + 2 + w, y: yOf(b[k]), width: w,
          height: Math.max(0, base - yOf(b[k])), fill: tok(k), "fill-opacity": 0.3,
          stroke: tok(k), "stroke-width": 1 }));
        svg.appendChild(WK.h("text", { x: x0 + bw / 2, y: BH - 6, "text-anchor": "middle",
          "font-size": 9, fill: a[k] > 0 || b[k] > 0 ? "ink" : "muted" }, String(k + 1)));
      }
    }

    // -------------------------------------------------------------- traces
    var TW = 660, TH = 272, TL = 34, TR = 10;
    var H_TOP = 44, H_BOT = 94, F_TOP = 126, F_BOT = 236;
    function tx(v) { return TL + (v - P.from) / (P.to - P.from) * (TW - TL - TR); }
    var traces = WK.svg(TW, TH, { "aria-label": "Every one-hot and triangle feature along the " +
      "line: the one-hot features are steps, the triangle features are tents. The shaded band " +
      "runs from x to x + δ." });
    var N = 400, s, z, xs = [], H = [], Fv = [];
    for (i = 0; i <= N; i++) {
      s = P.from + (i / N) * (P.to - P.from);
      z = M.distances(M.onPath(s), C);
      xs.push(s); H.push(M.onehot(z)); Fv.push(M.triangle(z));
    }
    function hy(v) { return H_BOT - v * (H_BOT - H_TOP); }
    function fy(v) { return F_BOT - (v / F_MAX) * (F_BOT - F_TOP); }
    var band = WK.h("rect", { y: H_TOP - 6, height: F_BOT - H_TOP + 6, fill: "accent",
      "fill-opacity": 0.14 });
    var curA = WK.h("line", { y1: H_TOP - 6, y2: F_BOT, stroke: "accent", "stroke-width": 1.6 });
    var curB = WK.h("line", { y1: H_TOP - 6, y2: F_BOT, stroke: "accent", "stroke-width": 1.6,
      "stroke-dasharray": "4 3" });
    traces.appendChild(band);
    // cell boundaries and cell names
    var edges = [P.from].concat(cuts.map(function (c) { return c.s; })).concat([P.to]);
    cuts.forEach(function (c) {
      traces.appendChild(WK.h("line", { x1: tx(c.s), x2: tx(c.s), y1: H_TOP - 14, y2: F_BOT,
        stroke: "muted", "stroke-width": 1, "stroke-dasharray": "2 3", opacity: 0.7 }));
    });
    crossed.forEach(function (k, idx) {
      traces.appendChild(WK.h("text", { x: tx(0.5 * (edges[idx] + edges[idx + 1])), y: H_TOP - 16,
        "text-anchor": "middle", "font-size": 10, "font-weight": 700, fill: tok(k) },
        "cell " + (k + 1)));
    });
    // panel titles and axes
    traces.appendChild(WK.h("text", { x: TL, y: 12, "font-size": 10, fill: "muted" },
      "one-hot features h_k along the line: steps"));
    traces.appendChild(WK.h("text", { x: TL, y: F_TOP - 8, "font-size": 10, fill: "muted" },
      "triangle features f_k along the line: tents"));
    [[H_BOT, "0"], [H_TOP, "1"], [F_BOT, "0"], [F_TOP, String(F_MAX)]].forEach(function (t) {
      traces.appendChild(WK.h("text", { x: TL - 5, y: t[0] + 3, "text-anchor": "end",
        "font-size": 9, fill: "muted" }, t[1]));
    });
    traces.appendChild(WK.h("line", { x1: TL, x2: TW - TR, y1: H_BOT, y2: H_BOT, stroke: "rule" }));
    traces.appendChild(WK.h("line", { x1: TL, x2: TW - TR, y1: F_BOT, y2: F_BOT, stroke: "rule" }));
    [-2, -1, 0, 1, 2].forEach(function (v) {
      traces.appendChild(WK.h("text", { x: tx(v), y: F_BOT + 13, "text-anchor": "middle",
        "font-size": 9, fill: "muted" }, String(v)));
    });
    traces.appendChild(WK.h("text", { x: TW - TR, y: TH - 4, "text-anchor": "end", "font-size": 9,
      fill: "muted" }, "x₁, position along the line"));
    function poly(vals, yfn) {
      return vals.map(function (v, idx) { return tx(xs[idx]).toFixed(1) + "," + yfn(v).toFixed(1); })
        .join(" ");
    }
    // the triangle features that never fire on the line stay off the chart
    for (k = 0; k < K; k++) {
      var fk = Fv.map(function (row) { return row[k]; });
      if (Math.max.apply(null, fk) <= 0) continue;
      traces.appendChild(WK.h("polyline", { points: poly(fk, fy), fill: "none", stroke: tok(k),
        "stroke-width": k in tokenOf ? 2 : 1.2, opacity: k in tokenOf ? 1 : 0.7 }));
    }
    crossed.forEach(function (k) {
      traces.appendChild(WK.h("polyline", { points: poly(H.map(function (row) { return row[k]; }), hy),
        fill: "none", stroke: tok(k), "stroke-width": 2 }));
    });
    traces.appendChild(curA);
    traces.appendChild(curB);

    // ------------------------------------------------------------- layout
    var mapBox = WK.el("div", { style: { flex: "1 1 260px", minWidth: "220px", maxWidth: "340px" } }, map);
    var barsBox = WK.el("div", { style: { flex: "1 1 300px", minWidth: "240px" } }, hChart, fChart);
    f.body.appendChild(WK.el("div", { style: { display: "flex", flexWrap: "wrap", gap: "1rem",
      alignItems: "flex-start" } }, mapBox, barsBox));
    f.body.appendChild(WK.el("div", { style: { marginTop: "0.5rem" } }, traces));

    var stats = {
      move: WK.stat({ label: "cell of x → cell of x + δ", value: "" }),
      h: WK.stat({ label: "one-hot: entries that change", value: "" }),
      f: WK.stat({ label: "triangle: total change ‖Δf‖₁", value: "", hint: " " }),
      fk: WK.stat({ label: "triangle: largest change in one feature", value: "", hint: " " })
    };
    Object.keys(stats).forEach(function (key) { f.stats.appendChild(stats[key].root); });
    root.appendChild(f.root);

    // ------------------------------------------------------------- update
    function update() {
      var a = M.onPath(state.s), b = M.onPath(state.s + state.d);
      var za = M.distances(a, C), zb = M.distances(b, C);
      var ha = M.onehot(za), hb = M.onehot(zb), fa = M.triangle(za), fb = M.triangle(zb);
      seg.setAttribute("x1", sx(a[0])); seg.setAttribute("x2", sx(b[0]));
      seg.setAttribute("y1", sy(a[1])); seg.setAttribute("y2", sy(b[1]));
      dotA.setAttribute("cx", sx(a[0])); dotA.setAttribute("cy", sy(a[1]));
      dotB.setAttribute("cx", sx(b[0])); dotB.setAttribute("cy", sy(b[1]));
      labA.setAttribute("x", sx(a[0]) - 6); labA.setAttribute("y", sy(a[1]) - 9);
      labB.setAttribute("x", sx(b[0]) + 6); labB.setAttribute("y", sy(b[1]) + 18);
      drawBars(hChart, ha, hb, 1, "one-hot h_k: at x (solid), at x + δ (pale)");
      drawBars(fChart, fa, fb, F_MAX, "triangle f_k: at x (solid), at x + δ (pale)");
      band.setAttribute("x", tx(state.s));
      band.setAttribute("width", Math.max(0.5, tx(state.s + state.d) - tx(state.s)));
      curA.setAttribute("x1", tx(state.s)); curA.setAttribute("x2", tx(state.s));
      curB.setAttribute("x1", tx(state.s + state.d)); curB.setAttribute("x2", tx(state.s + state.d));

      var dh = M.l1Diff(ha, hb), df = M.l1Diff(fa, fb), l1 = M.l1Diff(fa, fa.map(function () { return 0; }));
      stats.move.set("#" + (M.nearest(za) + 1) + " → #" + (M.nearest(zb) + 1));
      stats.h.set(Math.round(dh / 1) + " of " + K + (dh > 0 ? " · the whole code" : ""));
      stats.f.set(fx(df));
      stats.f.root.querySelector(".widget-note").textContent =
        (100 * df / l1).toFixed(0) + "% of ‖f‖₁ at x";
      stats.fk.set(fx(M.maxDiff(fa, fb)));
      stats.fk.root.querySelector(".widget-note").textContent =
        "never more than 2δ = " + (2 * state.d).toFixed(2);
    }
    update();
  });
})();
