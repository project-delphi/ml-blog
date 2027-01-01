/* Interactive widget for "Isotonic Regression".
 *
 * widget-pava: draws synthetic noisy observations (x, y) over [-3, 3] and fits
 * four estimators on the same sample:
 *   1. Step-function PAVA (right-continuous piecewise constant, flat outside)
 *   2. Piecewise-linear interpolation of PAVA (matches sklearn .predict)
 *   3. Platt scaling (two-parameter logistic fit minimizing cross-entropy)
 *   4. Monotone quadratic I-spline (Ramsay 1988) with non-negative weights
 *
 * Below the fit panel, aligned on x, sits the KKT dual variable
 * lambda_k = sum_{i <= k} w_i (y_i - z_i) >= 0, which vanishes at every jump
 * between pooled blocks and stays positive inside active plateaus.
 *
 * The numerical core lives in `ISOWIDGET`, exported under Node so
 * `src/check_model.js` can check monotonicity, KKT optimality, and every
 * regime across the control space. Built on widget-kit (WK); colours are
 * theme tokens only.
 */
"use strict";

var ISOWIDGET = (function () {
  var X_MIN = -3.0;
  var X_MAX = 3.0;
  var VIEW_MIN = -4.2;
  var VIEW_MAX = 4.2;

  function sigmoid(z) {
    if (z >= 0) {
      var e = Math.exp(-z);
      return 1 / (1 + e);
    }
    var ep = Math.exp(z);
    return ep / (1 + ep);
  }

  function trueCurve(x, shape) {
    if (shape === "step") {
      if (x < -1.0) return 0.16;
      if (x < 1.0) return 0.52;
      return 0.88;
    }
    if (shape === "scurve") {
      return 0.05 + 0.90 * sigmoid(1.35 * x);
    }
    // "skew": asymmetric S-curve where symmetric Platt scaling has visible bias
    return 0.04 + 0.92 * Math.pow(sigmoid(1.35 * (x + 0.35)), 2.2);
  }

  // Seeded PRNG (Mulberry32) + Box-Muller normals for reproducible samples.
  function mulberry32(seed) {
    var a = seed >>> 0;
    return function () {
      a = (a + 0x6D2B79F5) | 0;
      var t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function sampleData(n, sigma, shape, seed) {
    var rng = mulberry32(seed * 2654435761 + 17);
    var xs = new Array(n);
    var ys = new Array(n);
    var pairs = new Array(n);
    for (var i = 0; i < n; i++) {
      // Stratified uniform draw with jitter so coverage is reliable at small n.
      var u = (i + rng()) / n;
      var x = X_MIN + (X_MAX - X_MIN) * u;
      var u1 = Math.max(1e-12, rng());
      var u2 = rng();
      var z0 = Math.sqrt(-2.0 * Math.log(u1)) * Math.cos(2.0 * Math.PI * u2);
      var y = trueCurve(x, shape) + sigma * z0;
      pairs[i] = { x: x, y: y };
    }
    pairs.sort(function (a, b) { return a.x - b.x; });
    for (i = 0; i < n; i++) {
      xs[i] = pairs[i].x;
      ys[i] = pairs[i].y;
    }
    return { x: xs, y: ys };
  }

  // Stack-based Pool Adjacent Violators Algorithm on sorted inputs.
  function pavaSorted(y, w) {
    var n = y.length;
    var stack = [];
    for (var i = 0; i < n; i++) {
      var wi = w ? w[i] : 1.0;
      stack.push({ start: i, end: i, sumW: wi, sumWY: wi * y[i] });
      while (stack.length >= 2) {
        var b = stack[stack.length - 1];
        var a = stack[stack.length - 2];
        if (a.sumWY / a.sumW >= b.sumWY / b.sumW) {
          a.end = b.end;
          a.sumW += b.sumW;
          a.sumWY += b.sumWY;
          stack.pop();
        } else {
          break;
        }
      }
    }
    var z = new Array(n);
    var blocks = [];
    for (var k = 0; k < stack.length; k++) {
      var blk = stack[k];
      var mean = blk.sumWY / blk.sumW;
      blocks.push({ start: blk.start, end: blk.end, sumW: blk.sumW, mean: mean });
      for (var j = blk.start; j <= blk.end; j++) z[j] = mean;
    }
    return { z: z, blocks: blocks };
  }

  // Upper-bound binary search: returns rightmost index i with xs[i] <= q (or 0).
  function evalStep(xs, z, q) {
    var n = xs.length;
    if (q <= xs[0]) return z[0];
    if (q >= xs[n - 1]) return z[n - 1];
    var lo = 0, hi = n - 1;
    while (lo < hi) {
      var mid = (lo + hi + 1) >> 1;
      if (xs[mid] <= q) lo = mid;
      else hi = mid - 1;
    }
    return z[lo];
  }

  function evalLinear(xs, z, q) {
    var n = xs.length;
    if (q <= xs[0]) return z[0];
    if (q >= xs[n - 1]) return z[n - 1];
    var lo = 0, hi = n - 1;
    while (lo < hi - 1) {
      var mid = (lo + hi) >> 1;
      if (xs[mid] <= q) lo = mid;
      else hi = mid;
    }
    var dx = xs[hi] - xs[lo];
    if (dx <= 0) return 0.5 * (z[lo] + z[hi]);
    var t = (q - xs[lo]) / dx;
    return z[lo] + t * (z[hi] - z[lo]);
  }

  // Platt scaling: fit sigmoid(a * x + b) minimizing Bernoulli cross-entropy
  // with tiny L2 regularization so small/clean samples stay numerically bounded.
  function fitPlatt(x, y) {
    var n = x.length;
    var yc = new Array(n);
    for (var i = 0; i < n; i++) yc[i] = Math.min(1, Math.max(0, y[i]));
    var a = 1.0, b = 0.0, reg = 1e-4;
    for (var iter = 0; iter < 40; iter++) {
      var g0 = reg * a, g1 = reg * b;
      var h00 = reg, h01 = 0.0, h11 = reg;
      for (i = 0; i < n; i++) {
        var p = sigmoid(a * x[i] + b);
        var diff = p - yc[i];
        var wt = Math.max(1e-6, p * (1 - p));
        g0 += diff * x[i];
        g1 += diff;
        h00 += wt * x[i] * x[i];
        h01 += wt * x[i];
        h11 += wt;
      }
      var det = h00 * h11 - h01 * h01;
      if (det <= 1e-12) break;
      var da = (h11 * g0 - h01 * g1) / det;
      var db = (-h01 * g0 + h00 * g1) / det;
      a -= da;
      b -= db;
      if (Math.abs(da) + Math.abs(db) < 1e-9) break;
    }
    return {
      a: a,
      b: b,
      eval: function (q) { return sigmoid(a * q + b); }
    };
  }

  // Exact Cox-de Boor evaluation for B-splines of order p.
  function bSplineOrder(t, knots, j, order) {
    if (order === 1) {
      var left = knots[j], right = knots[j + 1];
      if (t >= left && t < right) return 1.0;
      if (t === knots[knots.length - 1] && right === t && left < right) return 1.0;
      return 0.0;
    }
    var denom1 = knots[j + order - 1] - knots[j];
    var denom2 = knots[j + order] - knots[j + 1];
    var v1 = denom1 > 0 ? ((t - knots[j]) / denom1) * bSplineOrder(t, knots, j, order - 1) : 0.0;
    var v2 = denom2 > 0 ? ((knots[j + order] - t) / denom2) * bSplineOrder(t, knots, j + 1, order - 1) : 0.0;
    return v1 + v2;
  }

  // Exact Ramsay (1988) cubic I-spline basis from telescoping B-spline tail sums.
  // For clamped knots of multiplicity p = 4, summing B_{m,p} from m = j to nB - 1
  // yields a C^2 monotone curve rising from 0 to 1 with derivative M_{j,p-1} >= 0.
  function makeISplineBasis(xMin, xMax, nInterior) {
    var p = 4;
    var t = [];
    var i;
    for (i = 0; i < p; i++) t.push(xMin);
    for (i = 1; i <= nInterior; i++) {
      t.push(xMin + (xMax - xMin) * (i / (nInterior + 1)));
    }
    for (i = 0; i < p; i++) t.push(xMax);
    var nB = t.length - p; // total B-splines; drop index 0 (absorbed into intercept)
    var nI = nB - 1;
    function evalRow(val) {
      var clamped = Math.min(xMax, Math.max(xMin, val));
      var bs = new Array(nB);
      for (var m = 0; m < nB; m++) bs[m] = bSplineOrder(clamped, t, m, p);
      var out = new Array(nI);
      var acc = 0.0;
      for (m = nB - 1; m >= 1; m--) {
        acc += bs[m];
        out[m - 1] = acc;
      }
      return out;
    }
    return { nI: nI, evalRow: evalRow, knots: t };
  }

  // Fit y ≈ b0 + sum_j b_j I_j(x), b_j >= 0, tiny L2 penalty for conditioning.
  function fitISpline(x, y, nInterior) {
    var n = x.length;
    var basis = makeISplineBasis(X_MIN, X_MAX, nInterior === undefined ? 5 : nInterior);
    var m = basis.nI;
    var B = new Array(n);
    var i, j;
    for (i = 0; i < n; i++) B[i] = basis.evalRow(x[i]);

    // Precompute column norms + Gram matrix and B^T y for fast cyclic CD.
    var colSq = new Array(m);
    var reg = 1e-2;
    for (j = 0; j < m; j++) {
      var s = reg;
      for (i = 0; i < n; i++) s += B[i][j] * B[i][j];
      colSq[j] = s;
    }
    var beta = new Array(m);
    for (j = 0; j < m; j++) beta[j] = 0.0;
    var b0 = 0.0;
    var pred = new Array(n);
    for (i = 0; i < n; i++) pred[i] = 0.0;

    for (var iter = 0; iter < 300; iter++) {
      var maxDelta = 0.0;
      // Update free intercept b0
      var rSum = 0.0;
      for (i = 0; i < n; i++) rSum += y[i] - pred[i];
      var db0 = rSum / n;
      b0 += db0;
      for (i = 0; i < n; i++) pred[i] += db0;
      if (Math.abs(db0) > maxDelta) maxDelta = Math.abs(db0);

      // Update each non-negative coefficient beta[j] >= 0
      for (j = 0; j < m; j++) {
        var grad = -reg * beta[j];
        for (i = 0; i < n; i++) grad += B[i][j] * (y[i] - pred[i]);
        var next = Math.max(0.0, beta[j] + grad / colSq[j]);
        var dj = next - beta[j];
        if (dj !== 0.0) {
          beta[j] = next;
          for (i = 0; i < n; i++) pred[i] += B[i][j] * dj;
          if (Math.abs(dj) > maxDelta) maxDelta = Math.abs(dj);
        }
      }
      if (maxDelta < 1e-8) break;
    }

    return {
      b0: b0,
      beta: beta,
      eval: function (q) {
        var row = basis.evalRow(q);
        var val = b0;
        for (var k = 0; k < m; k++) val += beta[k] * row[k];
        return val;
      }
    };
  }

  function kktDiagnostics(y, z) {
    var n = y.length;
    var lambda = new Array(Math.max(0, n - 1));
    var cum = 0.0;
    var maxPrimalViol = 0.0;
    var minLambda = 0.0;
    var maxSlack = 0.0;
    var maxAbsLambda = 0.0;
    for (var i = 0; i < n - 1; i++) {
      cum += y[i] - z[i];
      lambda[i] = cum;
      if (cum < minLambda) minLambda = cum;
      if (Math.abs(cum) > maxAbsLambda) maxAbsLambda = Math.abs(cum);
      var viol = z[i] - z[i + 1];
      if (viol > maxPrimalViol) maxPrimalViol = viol;
      var slack = Math.abs(cum * viol);
      if (slack > maxSlack) maxSlack = slack;
    }
    var totalResidual = cum + (n > 0 ? y[n - 1] - z[n - 1] : 0.0);
    return {
      lambda: lambda,
      minLambda: minLambda,
      maxAbsLambda: maxAbsLambda,
      maxPrimalViol: maxPrimalViol,
      maxSlack: maxSlack,
      totalResidual: totalResidual
    };
  }

  function rmseOn(xs, truth, fn) {
    var s = 0.0;
    for (var i = 0; i < xs.length; i++) {
      var d = fn(xs[i]) - truth[i];
      s += d * d;
    }
    return Math.sqrt(s / xs.length);
  }

  function evaluate(opts) {
    var sample = sampleData(opts.n, opts.sigma, opts.shape, opts.seed);
    var pava = pavaSorted(sample.y);
    var platt = fitPlatt(sample.x, sample.y);
    var ispline = fitISpline(sample.x, sample.y, 5);
    var kkt = kktDiagnostics(sample.y, pava.z);

    // Dense interior and extrapolation grids for noiseless RMSE vs trueCurve.
    var xInt = [], yInt = [];
    var xExt = [], yExt = [];
    var i, x;
    for (i = 0; i < 121; i++) {
      x = sample.x[0] + (sample.x[sample.x.length - 1] - sample.x[0]) * (i / 120);
      xInt.push(x);
      yInt.push(trueCurve(x, opts.shape));
    }
    for (i = 0; i < 40; i++) {
      x = VIEW_MIN + (X_MIN - 0.1 - VIEW_MIN) * (i / 39);
      xExt.push(x);
      yExt.push(trueCurve(x, opts.shape));
      x = X_MAX + 0.1 + (VIEW_MAX - (X_MAX + 0.1)) * (i / 39);
      xExt.push(x);
      yExt.push(trueCurve(x, opts.shape));
    }

    var stepFn = function (q) { return evalStep(sample.x, pava.z, q); };
    var linFn = function (q) { return evalLinear(sample.x, pava.z, q); };

    return {
      x: sample.x,
      y: sample.y,
      pava: pava,
      platt: platt,
      ispline: ispline,
      kkt: kkt,
      stepFn: stepFn,
      linFn: linFn,
      metrics: {
        nBlocks: pava.blocks.length,
        pavaIntRmse: rmseOn(xInt, yInt, stepFn),
        linIntRmse: rmseOn(xInt, yInt, linFn),
        plattIntRmse: rmseOn(xInt, yInt, platt.eval),
        isplineIntRmse: rmseOn(xInt, yInt, ispline.eval),
        pavaExtRmse: rmseOn(xExt, yExt, stepFn),
        plattExtRmse: rmseOn(xExt, yExt, platt.eval),
        isplineExtRmse: rmseOn(xExt, yExt, ispline.eval)
      }
    };
  }

  return {
    X_MIN: X_MIN,
    X_MAX: X_MAX,
    VIEW_MIN: VIEW_MIN,
    VIEW_MAX: VIEW_MAX,
    trueCurve: trueCurve,
    sampleData: sampleData,
    pavaSorted: pavaSorted,
    evalStep: evalStep,
    evalLinear: evalLinear,
    fitPlatt: fitPlatt,
    fitISpline: fitISpline,
    kktDiagnostics: kktDiagnostics,
    evaluate: evaluate
  };
})();

if (typeof module === "object" && module.exports) module.exports = ISOWIDGET;

if (typeof WK !== "undefined") {
  WK.mount("widget-pava", function (root, WK) {
    var state = {
      n: 60,
      sigma: 0.10,
      shape: "skew",
      seed: 3,
      showStep: true,
      showLinear: true,
      showPlatt: true,
      showISpline: true,
      showTruth: true
    };

    var f = WK.frame({
      title: "PAVA, linear interpolation, Platt scaling, and cubic I-spline",
      note: "Shaded margins lie outside the training sample [x_min, x_max], where PAVA and the clamped I-spline flatten out while Platt extrapolates. " +
        "The lower panel aligns the KKT cumulative residual λ_k = Σ_{i≤k} (y_i − z_i) ≥ 0 on the same x axis: " +
        "λ_k hits zero at every jump between pooled blocks and stays positive inside active plateaus."
    });

    var slN = WK.slider({
      label: "Sample size n", min: 20, max: 160, step: 10, value: state.n, fmt: WK.fmt.int,
      oninput: function (v) { state.n = v; draw(); }
    });
    var slSig = WK.slider({
      label: "Noise σ", min: 0.02, max: 0.25, step: 0.01, value: state.sigma, fmt: WK.fmt.num,
      oninput: function (v) { state.sigma = v; draw(); }
    });
    var slSeed = WK.slider({
      label: "Sample seed", min: 1, max: 10, step: 1, value: state.seed, fmt: WK.fmt.int,
      oninput: function (v) { state.seed = v; draw(); }
    });
    var togShape = WK.toggle({
      label: "True curve",
      value: state.shape,
      options: [
        { value: "skew", label: "Asymmetric" },
        { value: "step", label: "3-level step" },
        { value: "scurve", label: "Logistic" }
      ],
      onchange: function (v) { state.shape = v; draw(); }
    });

    f.controls.appendChild(slN.root);
    f.controls.appendChild(slSig.root);
    f.controls.appendChild(slSeed.root);
    f.controls.appendChild(togShape.root);

    var togglesRow = WK.el("div", {
      style: {
        display: "flex", flexWrap: "wrap", gap: "0.75rem 1.25rem",
        padding: "0.35rem 0 0.5rem 0", fontSize: "0.86rem"
      }
    });
    [
      ["showTruth", "True curve"],
      ["showStep", "Step PAVA"],
      ["showLinear", "Linear interp"],
      ["showPlatt", "Platt scaling"],
      ["showISpline", "I-spline"]
    ].forEach(function (pair) {
      var cb = WK.check({
        label: pair[1],
        value: state[pair[0]],
        onchange: function (v) { state[pair[0]] = v; draw(); }
      });
      togglesRow.appendChild(cb.root);
    });
    f.body.appendChild(togglesRow);

    var W = 680, H = 435;
    var X0 = 52, X1 = 660;
    var Y0 = 26, Y1 = 276;      // top panel: fit comparison
    var K0 = 316, K1 = 398;     // bottom panel: KKT dual variable lambda_k
    var svg = WK.svg(W, H, {
      "aria-label": "Comparison of PAVA step function, linear interpolation, Platt scaling, and I-spline with KKT cumulative residuals"
    });
    f.body.appendChild(svg);

    var st = {};
    [
      ["blocks", "Pooled plateaus"],
      ["pavaInt", "PAVA interp RMSE"],
      ["splineInt", "I-spline interp RMSE"],
      ["pavaExt", "PAVA extrap RMSE"],
      ["plattExt", "Platt extrap RMSE"],
      ["maxLam", "Max dual λ_k"]
    ].forEach(function (d) {
      st[d[0]] = WK.stat({ label: d[1], value: "" });
      f.stats.appendChild(st[d[0]].root);
    });
    root.appendChild(f.root);

    var sx = WK.lin([ISOWIDGET.VIEW_MIN, ISOWIDGET.VIEW_MAX], [X0, X1]);
    var sy = WK.lin([-0.25, 1.25], [Y1, Y0]);

    function drawCurve(fn, token, width, dash, nPts) {
      var d = "";
      for (var i = 0; i < nPts; i++) {
        var x = ISOWIDGET.VIEW_MIN + (ISOWIDGET.VIEW_MAX - ISOWIDGET.VIEW_MIN) * (i / (nPts - 1));
        var y = Math.max(-0.28, Math.min(1.28, fn(x)));
        d += (i === 0 ? "M" : "L") + sx(x).toFixed(1) + "," + sy(y).toFixed(1);
      }
      svg.appendChild(WK.h("path", {
        d: d, fill: "none", stroke: token, "stroke-width": width,
        "stroke-dasharray": dash || null, "stroke-linejoin": "round"
      }));
    }

    function draw() {
      var res = ISOWIDGET.evaluate(state);
      WK.clear(svg);

      var xMin = res.x[0], xMax = res.x[res.x.length - 1];

      // Extrapolation margin shading on both panels.
      [[ISOWIDGET.VIEW_MIN, xMin], [xMax, ISOWIDGET.VIEW_MAX]].forEach(function (seg) {
        svg.appendChild(WK.h("rect", {
          x: sx(seg[0]), y: Y0, width: Math.max(0, sx(seg[1]) - sx(seg[0])),
          height: Y1 - Y0, fill: "muted", "fill-opacity": 0.11
        }));
      });
      svg.appendChild(WK.h("text", {
        x: (sx(ISOWIDGET.VIEW_MIN) + sx(xMin)) / 2, y: Y0 + 14,
        "font-size": 10.5, "text-anchor": "middle", fill: "muted"
      }, "extrapolation"));
      svg.appendChild(WK.h("text", {
        x: (sx(xMax) + sx(ISOWIDGET.VIEW_MAX)) / 2, y: Y0 + 14,
        "font-size": 10.5, "text-anchor": "middle", fill: "muted"
      }, "extrapolation"));

      // Grid lines & axes on fit panel.
      [0, 0.25, 0.5, 0.75, 1].forEach(function (yt) {
        svg.appendChild(WK.h("line", {
          x1: X0, x2: X1, y1: sy(yt), y2: sy(yt),
          stroke: "rule", "stroke-width": 0.8, "stroke-dasharray": "3 3"
        }));
        svg.appendChild(WK.h("text", {
          x: X0 - 6, y: sy(yt) + 4, "font-size": 11,
          "text-anchor": "end", fill: "muted"
        }, yt.toFixed(2)));
      });
      svg.appendChild(WK.h("line", { x1: X0, x2: X0, y1: Y0, y2: Y1, stroke: "rule" }));
      svg.appendChild(WK.h("line", { x1: X0, x2: X1, y1: Y1, y2: Y1, stroke: "rule" }));

      // Raw noisy observations.
      for (var i = 0; i < res.x.length; i++) {
        var cy = Math.max(-0.24, Math.min(1.24, res.y[i]));
        svg.appendChild(WK.h("circle", {
          cx: sx(res.x[i]).toFixed(1), cy: sy(cy).toFixed(1), r: 2.7,
          fill: "muted", "fill-opacity": 0.55
        }));
      }

      if (state.showTruth) {
        drawCurve(function (x) { return ISOWIDGET.trueCurve(x, state.shape); }, "ink", 1.5, "6 4", 260);
      }
      if (state.showPlatt) {
        drawCurve(res.platt.eval, "c3", 2.0, null, 240);
      }
      if (state.showISpline) {
        drawCurve(res.ispline.eval, "c5", 2.0, null, 240);
      }
      if (state.showLinear) {
        var dl = "M" + sx(ISOWIDGET.VIEW_MIN).toFixed(1) + "," + sy(res.pava.z[0]).toFixed(1);
        for (i = 0; i < res.x.length; i++) {
          dl += "L" + sx(res.x[i]).toFixed(1) + "," + sy(res.pava.z[i]).toFixed(1);
        }
        dl += "L" + sx(ISOWIDGET.VIEW_MAX).toFixed(1) + "," + sy(res.pava.z[res.pava.z.length - 1]).toFixed(1);
        svg.appendChild(WK.h("path", {
          d: dl, fill: "none", stroke: "c2", "stroke-width": 1.9, "stroke-dasharray": "4 3"
        }));
      }
      if (state.showStep) {
        var ds = "M" + sx(ISOWIDGET.VIEW_MIN).toFixed(1) + "," + sy(res.pava.z[0]).toFixed(1);
        for (i = 0; i < res.x.length; i++) {
          var px = sx(res.x[i]), py = sy(res.pava.z[i]);
          if (i > 0) ds += "L" + px.toFixed(1) + "," + sy(res.pava.z[i - 1]).toFixed(1);
          ds += "L" + px.toFixed(1) + "," + py.toFixed(1);
        }
        ds += "L" + sx(ISOWIDGET.VIEW_MAX).toFixed(1) + "," + sy(res.pava.z[res.pava.z.length - 1]).toFixed(1);
        svg.appendChild(WK.h("path", { d: ds, fill: "none", stroke: "c1", "stroke-width": 2.3 }));
      }

      // Legend along the top of the fit panel.
      var leg = [
        ["ink", "true curve", "6 4", state.showTruth],
        ["c1", "step PAVA", null, state.showStep],
        ["c2", "linear PAVA", "4 3", state.showLinear],
        ["c3", "Platt", null, state.showPlatt],
        ["c5", "I-spline", null, state.showISpline]
      ];
      var lx = X0 + 6;
      leg.forEach(function (item) {
        if (!item[3]) return;
        svg.appendChild(WK.h("line", {
          x1: lx, x2: lx + 18, y1: 12, y2: 12,
          stroke: item[0], "stroke-width": 2.1, "stroke-dasharray": item[2] || null
        }));
        svg.appendChild(WK.h("text", { x: lx + 23, y: 16, "font-size": 11, fill: "ink" }, item[1]));
        lx += 23 + item[1].length * 6.4 + 14;
      });

      // Lower panel: KKT dual variable lambda_k = sum_{i<=k}(y_i - z_i) >= 0.
      var lamMax = Math.max(0.15, res.kkt.maxAbsLambda * 1.15);
      var sk = WK.lin([0, lamMax], [K1, K0]);
      svg.appendChild(WK.h("text", {
        x: X0, y: K0 - 9, "font-size": 11.5, "font-weight": 600, fill: "ink"
      }, "KKT dual multipliers λ_k = Σ_{i≤k} (y_i − z_i)  (zero at jumps, positive inside plateaus)"));
      svg.appendChild(WK.h("line", { x1: X0, x2: X1, y1: K1, y2: K1, stroke: "rule" }));
      svg.appendChild(WK.h("line", { x1: X0, x2: X0, y1: K0, y2: K1, stroke: "rule" }));
      svg.appendChild(WK.h("text", { x: X0 - 6, y: K1 + 4, "font-size": 10.5, "text-anchor": "end", fill: "muted" }, "0"));
      svg.appendChild(WK.h("text", { x: X0 - 6, y: K0 + 6, "font-size": 10.5, "text-anchor": "end", fill: "muted" }, lamMax.toFixed(2)));

      var kd = "M" + sx(res.x[0]).toFixed(1) + "," + K1;
      for (i = 0; i < res.kkt.lambda.length; i++) {
        var xm = 0.5 * (res.x[i] + res.x[i + 1]);
        var lv = Math.max(0, res.kkt.lambda[i]);
        kd += "L" + sx(xm).toFixed(1) + "," + sk(lv).toFixed(1);
        svg.appendChild(WK.h("line", {
          x1: sx(xm).toFixed(1), x2: sx(xm).toFixed(1),
          y1: K1, y2: sk(lv).toFixed(1),
          stroke: lv < 1e-9 ? "rule" : "c1", "stroke-width": lv < 1e-9 ? 1 : 2.1,
          "stroke-opacity": 0.7
        }));
      }
      kd += "L" + sx(res.x[res.x.length - 1]).toFixed(1) + "," + K1 + "Z";
      svg.appendChild(WK.h("path", { d: kd, fill: "c1", "fill-opacity": 0.14 }));

      [-4, -3, -2, -1, 0, 1, 2, 3, 4].forEach(function (xt) {
        svg.appendChild(WK.h("text", {
          x: sx(xt), y: K1 + 15, "font-size": 11, "text-anchor": "middle", fill: "muted"
        }, String(xt)));
      });
      svg.appendChild(WK.h("text", {
        x: (X0 + X1) / 2, y: K1 + 32, "font-size": 11.5, "text-anchor": "middle", fill: "muted"
      }, "uncalibrated score x"));

      // Stats tiles.
      st.blocks.set(res.metrics.nBlocks + " / " + state.n);
      st.pavaInt.set(res.metrics.pavaIntRmse.toFixed(3));
      st.splineInt.set(res.metrics.isplineIntRmse.toFixed(3));
      st.pavaExt.set(res.metrics.pavaExtRmse.toFixed(3));
      st.plattExt.set(res.metrics.plattExtRmse.toFixed(3));
      st.maxLam.set(res.kkt.maxAbsLambda.toFixed(3));
    }

    draw();
  });
}
