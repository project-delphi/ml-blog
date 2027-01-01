/* Interactive widget for "Isotonic Regression".
 *
 * widget-pava: draws synthetic noisy observations (x, y) over [-3, 3] and fits
 * four estimators on the same sample:
 *   1. Step-function PAVA (right-continuous piecewise constant, flat outside)
 *   2. Piecewise-linear interpolation of PAVA (matches sklearn .predict)
 *   3. Platt scaling (two-parameter logistic fit minimizing cross-entropy)
 *   4. Monotone cubic I-spline (Ramsay 1988) with non-negative weights
 *
 * Below the fit panel, aligned on x, sits the KKT dual variable
 * lambda_k = sum_{i <= k} w_i (y_i - z_i) >= 0, which vanishes at every jump
 * between pooled blocks and is nonnegative within each plateau.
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
      return sigmoid(1.35 * x);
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
    for (var i = 0; i < n; i++) {
      // Stratified uniform draw with jitter so coverage is reliable at small n.
      var u = (i + rng()) / n;
      var x = X_MIN + (X_MAX - X_MIN) * u;
      var u1 = Math.max(1e-12, rng());
      var u2 = rng();
      var z0 = Math.sqrt(-2.0 * Math.log(u1)) * Math.cos(2.0 * Math.PI * u2);
      // All four estimators see the same bounded noisy rates.
      xs[i] = x;
      ys[i] = Math.min(1, Math.max(0, trueCurve(x, shape) + sigma * z0));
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
    var a = 1.0, b = 0.0, reg = 1e-4, i;
    for (var iter = 0; iter < 40; iter++) {
      var g0 = reg * a, g1 = reg * b;
      var h00 = reg, h01 = 0.0, h11 = reg;
      for (i = 0; i < n; i++) {
        var p = sigmoid(a * x[i] + b);
        var diff = p - y[i];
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
      // If the unconstrained Newton step gives a negative slope, solve at a = 0.
      if (da > a) {
        da = a;
        db = (g1 - h01 * da) / h11;
      }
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

    // Center the columns and response to remove the free intercept, as in Python.
    var yMean = y.reduce(function (sum, v) { return sum + v; }, 0) / n;
    var means = new Array(m).fill(0);
    for (i = 0; i < n; i++) {
      for (j = 0; j < m; j++) means[j] += B[i][j] / n;
    }
    var gram = [], rhs = new Array(m).fill(0), k;
    for (j = 0; j < m; j++) {
      gram[j] = new Array(m).fill(0);
      gram[j][j] = 1e-2; // Same ridge penalty as the static example.
      for (i = 0; i < n; i++) {
        var centered = B[i][j] - means[j];
        rhs[j] += centered * (y[i] - yMean);
        for (k = 0; k < m; k++) gram[j][k] += centered * (B[i][k] - means[k]);
      }
    }

    // Cyclic coordinate descent on the small, strictly convex NNLS problem.
    var beta = new Array(m).fill(0);
    var tolerance = 1e-11, maxSweeps = 20000;
    for (var iter = 0; iter < maxSweeps; iter++) {
      var maxDelta = 0;
      for (j = 0; j < m; j++) {
        var residual = rhs[j];
        for (k = 0; k < m; k++) residual -= gram[j][k] * beta[k];
        var next = Math.max(0, beta[j] + residual / gram[j][j]);
        maxDelta = Math.max(maxDelta, Math.abs(next - beta[j]));
        beta[j] = next;
      }
      if (maxDelta < tolerance) break;
    }
    if (iter === maxSweeps) throw new Error("I-spline solver did not converge");
    var b0 = yMean;
    for (j = 0; j < m; j++) b0 -= means[j] * beta[j];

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

    // Match the 600-point Python grid and partition it at the observed endpoints.
    var xInt = [], yInt = [], xExt = [], yExt = [];
    for (var i = 0; i < 600; i++) {
      var x = VIEW_MIN + (VIEW_MAX - VIEW_MIN) * (i / 599);
      var inside = x >= sample.x[0] && x <= sample.x[opts.n - 1];
      (inside ? xInt : xExt).push(x);
      (inside ? yInt : yExt).push(trueCurve(x, opts.shape));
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
      title: "Monotone fits on noisy rates",
      note: "RMSE compares each fit with the true curve inside and outside the observed score range. " +
        "The shaded regions lie outside that range. Dots on the lower axis mark PAVA jumps."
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

    var togglesRow = WK.el("div", { class: "iso-series" });
    [
      ["showTruth", "True curve", "ink", "dashed"],
      ["showStep", "Step PAVA", "c1", "solid"],
      ["showLinear", "Linear PAVA", "c2", "dashed"],
      ["showPlatt", "Platt", "c3", "solid"],
      ["showISpline", "I-spline", "c5", "solid"]
    ].forEach(function (pair) {
      var cb = WK.check({
        label: pair[1],
        value: state[pair[0]],
        onchange: function (v) { state[pair[0]] = v; draw(); }
      });
      var swatch = WK.el("span", { style: {
        width: "1.1rem", borderTop: "3px " + pair[3] + " var(--w-" + pair[2] + ")"
      }});
      cb.root.insertBefore(swatch, cb.root.lastChild);
      togglesRow.appendChild(cb.root);
    });
    f.body.appendChild(togglesRow);

    var W = 680, H = 351;
    var X0 = 52, X1 = 668;
    var Y0 = 28, Y1 = 214;
    var K0 = 248, K1 = 316;
    var svg = WK.svg(W, H, {
      "aria-label": "Comparison of PAVA step function, linear interpolation, Platt scaling, and I-spline with KKT cumulative residuals"
    });
    f.body.appendChild(svg);

    // Each tile reports errors for one model. Both PAVA extensions clamp to
    // the same endpoints, so they have identical errors outside the data.
    var st = [
      ["Step PAVA", "pavaIntRmse", "pavaExtRmse"],
      ["Linear PAVA", "linIntRmse", "pavaExtRmse"],
      ["Platt", "plattIntRmse", "plattExtRmse"],
      ["I-spline", "isplineIntRmse", "isplineExtRmse"]
    ].map(function (spec) {
      var inside = WK.el("span");
      var outside = WK.el("span");
      var tile = WK.el("div", { class: "widget-stat" },
        WK.el("div", { class: "widget-stat-label", text: spec[0] }),
        WK.el("div", { class: "iso-error" }, "Inside ", inside),
        WK.el("div", { class: "iso-error" }, "Outside ", outside)
      );
      f.stats.appendChild(tile);
      return function (metrics) {
        inside.textContent = metrics[spec[1]].toFixed(3);
        outside.textContent = metrics[spec[2]].toFixed(3);
      };
    });
    root.appendChild(f.root);

    var sx = WK.lin([ISOWIDGET.VIEW_MIN, ISOWIDGET.VIEW_MAX], [X0, X1]);
    var sy;

    function drawCurve(fn, token, width, dash, nPts) {
      var d = "";
      for (var i = 0; i < nPts; i++) {
        var x = ISOWIDGET.VIEW_MIN + (ISOWIDGET.VIEW_MAX - ISOWIDGET.VIEW_MIN) * (i / (nPts - 1));
        var y = fn(x);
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

      // All observations and PAVA fits are in [0,1]. The unconstrained spline
      // intercept can take a monotone fit outside it, so include both extremes.
      var lo = Math.min(0, res.ispline.eval(ISOWIDGET.VIEW_MIN));
      var hi = Math.max(1, res.ispline.eval(ISOWIDGET.VIEW_MAX));
      sy = WK.lin([lo - 0.04, hi + 0.04], [Y1, Y0]);
      svg.appendChild(WK.h("text", {
        x: X0, y: 16, "font-size": 12.5, "font-weight": 600, fill: "ink"
      }, "Rate  ·  " + res.metrics.nBlocks + " PAVA blocks from " + state.n + " scores"));

      // Shading starts at the first and last observed scores.
      [[ISOWIDGET.VIEW_MIN, xMin], [xMax, ISOWIDGET.VIEW_MAX]].forEach(function (seg) {
        svg.appendChild(WK.h("rect", {
          x: sx(seg[0]), y: Y0, width: Math.max(0, sx(seg[1]) - sx(seg[0])),
          height: Y1 - Y0, fill: "muted", "fill-opacity": 0.11
        }));
      });
      // Grid lines & axes on fit panel.
      var ticks = [0, 0.25, 0.5, 0.75, 1];
      if (lo <= -0.25) ticks.unshift(-0.25);
      if (hi >= 1.25) ticks.push(1.25);
      ticks.forEach(function (yt) {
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
        var cy = res.y[i];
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

      // Lower panel: KKT dual variable lambda_k = sum_{i<=k}(y_i - z_i) >= 0.
      var lamMax = Math.max(0.15, res.kkt.maxAbsLambda * 1.15);
      var sk = WK.lin([0, lamMax], [K1, K0]);
      svg.appendChild(WK.h("text", {
        x: X0, y: K0 - 9, "font-size": 11.5, "font-weight": 600, fill: "ink"
      }, "Cumulative residuals  ·  zero at jumps, non-negative within blocks  ·  max " +
        res.kkt.maxAbsLambda.toFixed(3)));
      svg.appendChild(WK.h("line", { x1: X0, x2: X1, y1: K1, y2: K1, stroke: "rule" }));
      svg.appendChild(WK.h("line", { x1: X0, x2: X0, y1: K0, y2: K1, stroke: "rule" }));
      svg.appendChild(WK.h("text", { x: X0 - 6, y: K1 + 4, "font-size": 10.5, "text-anchor": "end", fill: "muted" }, "0"));
      svg.appendChild(WK.h("text", { x: X0 - 6, y: K0 + 6, "font-size": 10.5, "text-anchor": "end", fill: "muted" }, lamMax.toFixed(2)));

      var kd = "M" + sx(res.x[0]).toFixed(1) + "," + K1;
      for (i = 0; i < res.kkt.lambda.length; i++) {
        // The constraint between i and i+1 is drawn at the next step edge.
        var xm = res.x[i + 1];
        var lv = Math.max(0, res.kkt.lambda[i]);
        if (res.pava.z[i] < res.pava.z[i + 1]) {
          svg.appendChild(WK.h("circle", {
            cx: sx(xm).toFixed(1), cy: K1, r: 2.4, fill: "c1"
          }));
        }
        kd += "L" + sx(xm).toFixed(1) + "," + sk(lv).toFixed(1);
        svg.appendChild(WK.h("line", {
          x1: sx(xm).toFixed(1), x2: sx(xm).toFixed(1),
          y1: K1, y2: sk(lv).toFixed(1),
          stroke: lv < 1e-9 ? "rule" : "c1", "stroke-width": lv < 1e-9 ? 1 : 2.1,
          "stroke-opacity": 0.7
        }));
      }
      kd += "L" + sx(xMax).toFixed(1) + "," + K1 + "Z";
      svg.appendChild(WK.h("path", { d: kd, fill: "c1", "fill-opacity": 0.14 }));

      [-4, -3, -2, -1, 0, 1, 2, 3, 4].forEach(function (xt) {
        svg.appendChild(WK.h("text", {
          x: sx(xt), y: K1 + 15, "font-size": 11, "text-anchor": "middle", fill: "muted"
        }, String(xt)));
      });
      svg.appendChild(WK.h("text", {
        x: (X0 + X1) / 2, y: K1 + 32, "font-size": 11.5, "text-anchor": "middle", fill: "muted"
      }, "uncalibrated score x"));

      st.forEach(function (update) { update(res.metrics); });
    }

    draw();
  });
}
