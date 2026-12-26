/* Model behind the VaDE density mesh in "Deep Clustering, Part 2".
 *
 * VaDE's prior is a mixture of ten diagonal Gaussians in a 10-D latent space.
 * The widget draws that mixture on a plane: the two principal directions of
 * the final ten means (V, 10 x 2) through their centre (origin). A linear
 * projection of a Gaussian is Gaussian, so each component projects to a 2-D
 * Gaussian with mean V'(mu - origin) and covariance V' diag(var) V, and the
 * surface is the exact density of the projected latent codes under the prior.
 *
 * Exports VadeModel in the browser and under node (src/check_model.js).
 */
"use strict";

var VadeModel = (function () {
  /** Project every component of one snapshot onto the plane. */
  function project(snap, V, origin) {
    var K = snap.pi.length, d = origin.length, comps = [];
    for (var k = 0; k < K; k++) {
      var m0 = 0, m1 = 0, a = 0, b = 0, c = 0;
      for (var j = 0; j < d; j++) {
        var dx = snap.mu[k][j] - origin[j], v0 = V[j][0], v1 = V[j][1], s = snap["var"][k][j];
        m0 += v0 * dx; m1 += v1 * dx;
        a += v0 * v0 * s; b += v0 * v1 * s; c += v1 * v1 * s;
      }
      var det = a * c - b * b;
      comps.push({ w: snap.pi[k], m: [m0, m1], ia: c / det, ib: -b / det, ic: a / det,
                   norm: 1 / (2 * Math.PI * Math.sqrt(det)) });
    }
    return comps;
  }

  /** Each projected component's weighted density at (x, y). */
  function parts(comps, x, y) {
    return comps.map(function (q) {
      var dx = x - q.m[0], dy = y - q.m[1];
      return q.w * q.norm * Math.exp(-0.5 * (q.ia * dx * dx + 2 * q.ib * dx * dy + q.ic * dy * dy));
    });
  }

  function density(comps, x, y) {
    return parts(comps, x, y).reduce(function (s, v) { return s + v; }, 0);
  }

  /** Share of the density at (x, y) that component k carries: p(c = k | point). */
  function resp(comps, k, x, y) {
    var p = parts(comps, x, y), t = p.reduce(function (s, v) { return s + v; }, 0);
    return t > 0 ? p[k] / t : 0;
  }

  /** Riemann sum of the density over a square of half-width R, n x n cells. */
  function mass(comps, R, n) {
    var h = 2 * R / n, tot = 0;
    for (var i = 0; i < n; i++) for (var j = 0; j < n; j++)
      tot += density(comps, -R + (i + 0.5) * h, -R + (j + 0.5) * h);
    return tot * h * h;
  }

  return { project: project, density: density, resp: resp, mass: mass };
})();

if (typeof module !== "undefined") module.exports = VadeModel;
