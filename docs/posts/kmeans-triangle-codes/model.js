/* The numbers behind the triangle-code widget.
 *
 * Kept apart from the drawing (widgets.js) so the prose can be checked against
 * it: every figure the post quotes from the widget is a call into this file,
 * and `node posts/kmeans-triangle-codes/src/check_model.js` sweeps the controls
 * and prints them. Plain JavaScript with no dependencies; exposes one global,
 * `TriangleModel`, and `module.exports` under node.
 *
 * A k-means codebook gives K centroids C[0..K-1] for a point x. Everything is a
 * function of the distances
 *
 *     z_k = ||x - c_k||_2,        mu(z) = (1/K) sum_k z_k,
 *     m(z) = median_k z_k,
 *
 * and the four codes
 *
 *     one-hot  h_k(x) = 1 if k = argmin_j z_j else 0
 *     triangle f_k(x) = max(0, mu(z) - z_k)
 *     median   f~_k(x) = max(0, m(z) - z_k)
 *     RBF      r_k(x) = exp(-z_k^2 / (2 sigma^2)).
 *
 * A unit is "active" when z_k is below the chosen threshold t, i.e. when its
 * code is positive, so a(x) = #{k : z_k < t}. For the mean threshold a varies
 * with x; for the median it is floor(K/2) at every x (distinct distances).
 *
 * Two identities the widget displays:
 *
 *     ||f(x)||_1 = sum_k max(0, mu - z_k) = K/2 * MAD(z),
 *     MAD(z) = (1/K) sum_k |z_k - mu(z)|,
 *
 * which holds because the mean balances the signed deviations exactly. It does
 * NOT hold for the median threshold: a median balances the count of points on
 * each side, not the sum of their deviations.
 */
"use strict";

var TriangleModel = (function () {

  // Where the probe starts: a point on the Voronoi boundary between centroids
  // 1 (0.484, 0.099) and 6 (-0.414, -0.434) of the K = 8 codebook, nudged
  // along that boundary (towards the upper moon) until only those two are
  // nearer than the mean distance. z_1 = z_6 = 0.539 and mu = 1.288, so the
  // reader opens on two equally strong units and a = 2. check_model.js asserts
  // exactly that.
  var PROBE = [-0.033, -0.053];

  function distances(x, C) {
    var z = [], k, dx, dy;
    for (k = 0; k < C.length; k++) {
      dx = x[0] - C[k][0];
      dy = x[1] - C[k][1];
      z.push(Math.sqrt(dx * dx + dy * dy));
    }
    return z;
  }

  function mean(z) {
    var s = 0;
    for (var k = 0; k < z.length; k++) s += z[k];
    return s / z.length;
  }

  function median(z) {
    var a = z.slice().sort(function (p, q) { return p - q; }), n = a.length, h = n >> 1;
    return n % 2 ? a[h] : 0.5 * (a[h - 1] + a[h]);
  }

  /** mu(z), the mean distance to the K centroids. */
  function mu(z) { return mean(z); }

  /** The threshold the reader picked: the mean or the median of z. */
  function threshold(z, which) { return which === "median" ? median(z) : mu(z); }

  /** h_k(x): one unit on, at the nearest centroid. */
  function onehot(z) {
    var h = [], best = 0, k;
    for (k = 1; k < z.length; k++) if (z[k] < z[best]) best = k;
    for (k = 0; k < z.length; k++) h.push(k === best ? 1 : 0);
    return h;
  }

  /** f_k(x) = max(0, mu(z) - z_k). */
  function triangle(z) {
    var t = mu(z);
    return z.map(function (v) { return Math.max(0, t - v); });
  }

  /** f~_k(x) = max(0, m(z) - z_k), the median-threshold code. */
  function triangleMedian(z) {
    var t = median(z);
    return z.map(function (v) { return Math.max(0, t - v); });
  }

  /** r_k(x) = exp(-z_k^2 / (2 sigma^2)). */
  function rbf(z, sigma) {
    var s2 = 2 * sigma * sigma;
    return z.map(function (v) { return Math.exp(-(v * v) / s2); });
  }

  /** The code for the reader's encoding choice, as an array of length K.
   *  `which` picks the triangle code's threshold: "mean" (default) or "median". */
  function code(z, encoding, sigma, which) {
    if (encoding === "onehot") return onehot(z);
    if (encoding === "rbf") return rbf(z, sigma);
    return which === "median" ? triangleMedian(z) : triangle(z);
  }

  /** a(x) = #{k : z_k < t}, and the mask it comes from. */
  function activeMask(z, which) {
    var t = threshold(z, which);
    return z.map(function (v) { return v < t; });
  }
  function activeCount(z, which) {
    var m = activeMask(z, which), n = 0;
    for (var k = 0; k < m.length; k++) if (m[k]) n++;
    return n;
  }

  /** MAD(z) = (1/K) sum_k |z_k - mu(z)|, the mean absolute deviation from mu. */
  function mad(z) {
    var t = mu(z);
    return z.reduce(function (s, v) { return s + Math.abs(v - t); }, 0) / z.length;
  }

  /** ||f||_1 = sum_k max(0, mu - z_k), and the identity's right-hand side. */
  function l1(z) { return triangle(z).reduce(function (s, v) { return s + v; }, 0); }
  function l1Identity(z) { return 0.5 * z.length * mad(z); }

  /** sigma = median over the points of their distance to the nearest centroid.
   *  The widget passes the 400 fitted points; the sweep uses held-out rows. */
  function sigmaFor(points, C) {
    var nearest = points.map(function (p) { return Math.min.apply(null, distances(p, C)); });
    nearest.sort(function (a, b) { return a - b; });
    var n = nearest.length, h = n >> 1;
    return n % 2 ? nearest[h] : 0.5 * (nearest[h - 1] + nearest[h]);
  }

  /** A coarse field over `bounds` = [x0, x1, y0, y1].
   *
   * fn(x, y, z, C) -> number, evaluated at the centre of each of nx*ny cells.
   * Rows run from y0 up, so values[j][i] is the cell at
   * x = x0 + (i + 1/2) dx, y = y0 + (j + 1/2) dy. */
  function grid(C, nx, ny, bounds, fn) {
    var x0 = bounds[0], x1 = bounds[1], y0 = bounds[2], y1 = bounds[3];
    var dx = (x1 - x0) / nx, dy = (y1 - y0) / ny;
    var values = [], j, i, row, x, y;
    for (j = 0; j < ny; j++) {
      row = [];
      y = y0 + (j + 0.5) * dy;
      for (i = 0; i < nx; i++) {
        x = x0 + (i + 0.5) * dx;
        row.push(fn(x, y, distances([x, y], C), C));
      }
      values.push(row);
    }
    return { nx: nx, ny: ny, x0: x0, y0: y0, dx: dx, dy: dy, values: values };
  }

  // ------------------------------------------------------ the nudge widget
  // x moves along one horizontal line through PROBE in the K = 8 codebook,
  // from x1 = -2 to x1 = 2. The line crosses the cells of centroids 2, 6, 1
  // and 7, in that order. The reader opens just inside cell 6, where a nudge
  // of 0.1 to the right lands in cell 1, so the first reading already shows
  // the one-hot code jumping while the triangle code barely moves.
  var PATH = { y: PROBE[1], from: -2.0, to: 2.0, start: -0.1, nudge: 0.1 };

  function onPath(s) { return [s, PATH.y]; }

  function nearest(z) { return z.indexOf(Math.min.apply(null, z)); }

  /** sum_k |u_k - v_k|, how much a code moved. */
  function l1Diff(u, v) {
    var s = 0;
    for (var k = 0; k < u.length; k++) s += Math.abs(u[k] - v[k]);
    return s;
  }

  /** max_k |u_k - v_k|, the largest change in any one feature. */
  function maxDiff(u, v) {
    var s = 0;
    for (var k = 0; k < u.length; k++) s = Math.max(s, Math.abs(u[k] - v[k]));
    return s;
  }

  /** Where the nearest centroid changes along the path: a scan, then bisection.
   * Returns [{s, left, right}] with left/right the 0-based centroid indices. */
  function boundaries(C) {
    var out = [], n = 800, prevS = PATH.from;
    var prevK = nearest(distances(onPath(prevS), C));
    for (var i = 1; i <= n; i++) {
      var s = PATH.from + (i / n) * (PATH.to - PATH.from);
      var k = nearest(distances(onPath(s), C));
      if (k !== prevK) {
        var lo = prevS, hi = s;
        for (var it = 0; it < 50; it++) {
          var mid = 0.5 * (lo + hi);
          if (nearest(distances(onPath(mid), C)) === prevK) lo = mid; else hi = mid;
        }
        out.push({ s: 0.5 * (lo + hi), left: prevK, right: k });
      }
      prevS = s; prevK = k;
    }
    return out;
  }

  var api = {
    PROBE: PROBE, PATH: PATH, onPath: onPath, nearest: nearest, l1Diff: l1Diff,
    maxDiff: maxDiff, boundaries: boundaries,
    distances: distances, mean: mean, median: median, mu: mu, threshold: threshold,
    onehot: onehot, triangle: triangle, triangleMedian: triangleMedian, rbf: rbf,
    code: code, activeMask: activeMask, activeCount: activeCount, mad: mad,
    l1: l1, l1Identity: l1Identity, sigmaFor: sigmaFor, grid: grid
  };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  return api;
})();
