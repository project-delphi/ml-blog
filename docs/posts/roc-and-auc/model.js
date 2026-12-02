/* posts/roc-and-auc/model.js -- the numbers behind the threshold widget.
 *
 * The equal-variance binormal model of signal detection theory: a negative
 * case's score is drawn from N(0, 1) and a positive case's from N(d, 1), where
 * d (d-prime) is the separation between the two humps in standard deviations.
 * A threshold t flags every score at or above t.
 *
 *   TPR(t) = 1 - Phi(t - d)        FPR(t) = 1 - Phi(t)
 *   AUC    = Phi(d / sqrt(2))      precision = pi TPR / (pi TPR + (1 - pi) FPR)
 *
 * No drawing here, so `node posts/roc-and-auc/src/check_model.js` can print every
 * number the post quotes from the widget. In the browser it is one global,
 * `RocModel`; under node it is `module.exports`.
 */
"use strict";

(function () {
  // erf, Abramowitz and Stegun 7.1.26 (absolute error below 1.5e-7).
  function erf(x) {
    var s = x < 0 ? -1 : 1;
    x = Math.abs(x);
    var t = 1 / (1 + 0.3275911 * x);
    var y = 1 - ((((1.061405429 * t - 1.453152027) * t + 1.421413741) * t
      - 0.284496736) * t + 0.254829592) * t * Math.exp(-x * x);
    return s * y;
  }

  function Phi(z) { return 0.5 * (1 + erf(z / Math.SQRT2)); }
  function pdf(z) { return Math.exp(-0.5 * z * z) / Math.sqrt(2 * Math.PI); }

  function tpr(t, d) { return 1 - Phi(t - d); }
  function fpr(t) { return 1 - Phi(t); }
  function auc(d) { return Phi(d / Math.SQRT2); }

  /** Share of flagged cases that are positive; null when nothing is flagged. */
  function precision(t, d, prev) {
    var tp = prev * tpr(t, d), fp = (1 - prev) * fpr(t);
    return tp + fp > 0 ? tp / (tp + fp) : null;
  }

  /** The ROC curve as [fpr, tpr] pairs, swept from a high threshold to a low one. */
  function curve(d, n) {
    n = n || 241;
    var lo = Math.min(0, d) - 5, hi = Math.max(0, d) + 5, out = [];
    for (var i = 0; i < n; i++) {
      var t = hi - (hi - lo) * i / (n - 1);
      out.push([fpr(t), tpr(t, d)]);
    }
    return out;
  }

  /** Everything the widget shows for one setting of its controls. */
  function state(t, d, prev) {
    return { t: t, d: d, prev: prev, tpr: tpr(t, d), fpr: fpr(t),
             precision: precision(t, d, prev), auc: auc(d) };
  }

  var api = { erf: erf, Phi: Phi, pdf: pdf, tpr: tpr, fpr: fpr, auc: auc,
              precision: precision, curve: curve, state: state };
  if (typeof window !== "undefined") window.RocModel = api;
  if (typeof module !== "undefined" && module.exports) module.exports = api;
})();
