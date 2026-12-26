/* model.js -- the arithmetic behind the series' widgets, kept apart from the drawing.
 *
 * One global, `LS`. It also loads in node, where checks/check_model.mjs compares every
 * estimator here with the numbers that the posts' own Python prints.
 *
 * All the estimators work from six sums per school, because that is all they need:
 *   n         students in the school
 *   xm, ym    the school's average hours and average score
 *   sxx, sxy, syy   sums of squares and products around those two averages
 */
"use strict";

var LS = (function () {
  // ------------------------------------------------------------------ luck
  /** Uniform numbers in (0, 1) that repeat for the same seed (mulberry32). */
  function rng(seed) {
    var a = seed >>> 0;
    return function () {
      a = (a + 0x6D2B79F5) >>> 0;
      var t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return (((t ^ (t >>> 14)) >>> 0) + 0.5) / 4294967296;
    };
  }

  /** Standard normal draws from a uniform source (Box-Muller). */
  function normals(random) {
    var spare = null;
    return function () {
      if (spare !== null) { var s = spare; spare = null; return s; }
      var r = Math.sqrt(-2 * Math.log(random())), a = 2 * Math.PI * random();
      spare = r * Math.sin(a);
      return r * Math.cos(a);
    };
  }

  /** One gamma(shape) draw (Marsaglia and Tsang), for shape >= 1/2. */
  function gamma(shape, random, normal) {
    if (shape < 1) return gamma(shape + 1, random, normal) * Math.pow(random(), 1 / shape);
    var d = shape - 1 / 3, c = 1 / Math.sqrt(9 * d), x, v, u;
    for (;;) {
      x = normal(); v = 1 + c * x;
      if (v <= 0) continue;
      v = v * v * v; u = random();
      if (Math.log(u) < 0.5 * x * x + d - d * v + d * Math.log(v)) return d * v;
    }
  }

  function mean(v) { var s = 0, i; for (i = 0; i < v.length; i++) s += v[i]; return s / v.length; }
  function dot(a, b) { var s = 0, i; for (i = 0; i < a.length; i++) s += a[i] * b[i]; return s; }

  /** `k` lists of `n` normal draws whose luck is balanced: average 0, variance 1, and no
   *  correlation with one another. A slope fitted to them comes out at its true value. */
  function balanced(n, k, seed) {
    var random = rng(seed), normal = normals(random), out = [], j, i, l, v, m, s;
    for (j = 0; j < k; j++) {
      v = [];
      for (i = 0; i < n; i++) v.push(normal());
      for (var pass = 0; pass < 2; pass++) {       // twice, to shed the rounding error
        m = mean(v);
        for (i = 0; i < n; i++) v[i] -= m;
        for (l = 0; l < j; l++) {
          s = dot(v, out[l]) / n;
          for (i = 0; i < n; i++) v[i] -= s * out[l][i];
        }
      }
      s = Math.sqrt(dot(v, v) / n);
      out.push(v.map(function (x) { return x / s; }));
    }
    return out;
  }

  // ------------------------------------------------------- one line, one column
  /** Least squares of y on x: {intercept, slope}. */
  function line(y, x) {
    var mx = mean(x), my = mean(y), sxy = 0, sxx = 0, i;
    for (i = 0; i < x.length; i++) { sxy += (x[i] - mx) * (y[i] - my); sxx += (x[i] - mx) * (x[i] - mx); }
    return { slope: sxy / sxx, intercept: my - sxy / sxx * mx };
  }

  // --------------------------------------------------------- students in schools
  /** The six sums, one record per school. `school` numbers the schools from 0. */
  function sums(y, x, school) {
    var g = [], i, j, s;
    for (i = 0; i < y.length; i++) {
      j = school[i];
      s = g[j] || (g[j] = { n: 0, xm: 0, ym: 0, sxx: 0, sxy: 0, syy: 0 });
      s.n += 1; s.xm += x[i]; s.ym += y[i];
    }
    g.forEach(function (r) { r.xm /= r.n; r.ym /= r.n; });
    for (i = 0; i < y.length; i++) {
      s = g[school[i]];
      var dx = x[i] - s.xm, dy = y[i] - s.ym;
      s.sxx += dx * dx; s.sxy += dx * dy; s.syy += dy * dy;
    }
    return g;
  }

  /** The slope after taking the share `theta` of its school's average off every student.
   *  `theta` is one number, or one per school. The answer is a blend of two slopes:
   *  (1 - share) * within + share * between, and `share` is what this returns. The fitted
   *  line goes through (mx, my), the averages as this fit weights the schools. */
  function slopeAt(g, theta) {
    var sxx = 0, sxy = 0, w = 0, mx = 0, my = 0, bxx = 0, bxy = 0;
    function weight(s, j) {
      var t = typeof theta === "number" ? theta : theta[j];
      return s.n * (1 - t) * (1 - t);
    }
    g.forEach(function (s, j) {
      var q = weight(s, j);
      sxx += s.sxx; sxy += s.sxy; w += q; mx += q * s.xm; my += q * s.ym;
    });
    if (w > 0) { mx /= w; my /= w; }
    g.forEach(function (s, j) {
      var q = weight(s, j);
      bxx += q * (s.xm - mx) * (s.xm - mx); bxy += q * (s.xm - mx) * (s.ym - my);
    });
    return {
      slope: (sxy + bxy) / (sxx + bxx), within: sxy / sxx, between: bxx > 0 ? bxy / bxx : NaN,
      share: bxx / (sxx + bxx), inside: sxx, outside: bxx, mx: mx, my: my
    };
  }

  /** The two spreads the data show, as variances: students within a school (sigma2) and
   *  schools (tau2). Swamy and Arora's recipe, as in Part 3. */
  function spreads(g) {
    var J = g.length, N = 0, sxx = 0, sxy = 0, syy = 0, inv = 0;
    g.forEach(function (s) { N += s.n; sxx += s.sxx; sxy += s.sxy; syy += s.syy; inv += 1 / s.n; });
    var sigma2 = (syy - sxy * sxy / sxx) / (N - J - 1);
    var x = g.map(function (s) { return s.xm; }), y = g.map(function (s) { return s.ym; });
    var b = line(y, x), rss = 0;
    x.forEach(function (v, j) { var r = y[j] - b.intercept - b.slope * v; rss += r * r; });
    return { sigma2: sigma2, tau2: Math.max(0, rss / (J - 2) - sigma2 * inv / J) };
  }

  /** The dial each school gets: 1 - sqrt(sigma2 / (sigma2 + n tau2)). */
  function dial(g, sp) {
    sp = sp || spreads(g);
    return g.map(function (s) { return 1 - Math.sqrt(sp.sigma2 / (sp.sigma2 + s.n * sp.tau2)); });
  }

  /** Every estimator of the series, from the six sums. */
  function estimates(g) {
    var sp = spreads(g), theta = dial(g, sp), pooled = slopeAt(g, 0), re = slopeAt(g, theta);
    return {
      pooled: pooled.slope, within: pooled.within, between: pooled.between, share: pooled.share,
      re: re.slope, theta: theta, sigma2: sp.sigma2, tau2: sp.tau2,
      // the extra column lets the averages have a slope of their own
      mundlak: re.within, pi: re.between - re.within
    };
  }

  // ------------------------------------------------------------- many surveys
  /** Repeats a whole survey and returns the slopes that pooled OLS, random effects and
   *  fixed effects give each time. It draws the six sums themselves (averages are normal,
   *  sums of squares are chi-square), which gives the same slopes as drawing the students. */
  function surveys(o) {
    var random = rng(o.seed || 1), normal = normals(random);
    var beta = 2, tau = 4, sigma = 8, J = o.schools, n = o.students;
    var pooled = [], re = [], fe = [], r, j;
    for (r = 0; r < o.repeats; r++) {
      var free = J * (n - 1);
      var sxx = 2 * gamma(free / 2, random, normal);
      var b = beta + normal() * sigma / Math.sqrt(sxx);
      var sse = free > 1 ? sigma * sigma * 2 * gamma((free - 1) / 2, random, normal) : 0;
      var g = [];
      for (j = 0; j < J; j++) {
        var u = tau * normal(), xm = 6 + o.alpha * u + normal() + normal() / Math.sqrt(n);
        // the first school carries the within sums, which only ever enter as totals
        g.push({ n: n, xm: xm, ym: 40 + beta * xm + u + sigma * normal() / Math.sqrt(n),
          sxx: j ? 0 : sxx, sxy: j ? 0 : b * sxx, syy: j ? 0 : b * b * sxx + sse });
      }
      var e = estimates(g);
      pooled.push(e.pooled); re.push(e.re); fe.push(e.within);
    }
    return { pooled: pooled, re: re, fe: fe };
  }

  /** What 500 answers have to say about an estimator whose target is `truth`. */
  function score(answers, truth) {
    var m = mean(answers), v = 0, e = 0;
    answers.forEach(function (a) { v += (a - m) * (a - m); e += (a - truth) * (a - truth); });
    return { mean: m, bias: m - truth, spread: Math.sqrt(v / answers.length), miss: Math.sqrt(e / answers.length) };
  }

  // --------------------------------------------------------- slopes that vary
  /** Each school's own slope and its standard error, from the six sums. */
  function ownSlopes(g) {
    var N = 0, sse = 0;
    g.forEach(function (s) { N += s.n; sse += s.syy - s.sxy * s.sxy / s.sxx; });
    var sigma2 = sse / (N - 2 * g.length);
    return { slope: g.map(function (s) { return s.sxy / s.sxx; }),
      se: g.map(function (s) { return Math.sqrt(sigma2 / s.sxx); }), sigma2: sigma2 };
  }

  /** The average effect when the schools' true slopes are taken to differ by `tau1`.
   *  `gaps` is the average squared gap between a school and the average, in units of what
   *  noise and `tau1` together lead us to expect: 1 means the dial explains the gaps. */
  function average(slope, se, tau1) {
    var w = se.map(function (s) { return 1 / (tau1 * tau1 + s * s); });
    var total = w.reduce(function (a, b) { return a + b; }, 0);
    var m = dot(w, slope) / total, q = 0;
    slope.forEach(function (b, j) { q += w[j] * (b - m) * (b - m); });
    return {
      average: m, se: 1 / Math.sqrt(total), gaps: q / (slope.length - 1),
      weight: w.map(function (x) { return x / total; }),
      pulled: slope.map(function (b, j) {
        return m + (b - m) * tau1 * tau1 / (tau1 * tau1 + se[j] * se[j]);
      })
    };
  }

  /** The dial setting at which the gaps are the size we expect. */
  function setTau1(slope, se) {
    var lo = 0, hi = 50, i, mid;
    if (average(slope, se, 0).gaps <= 1) return 0;
    for (i = 0; i < 60; i++) {
      mid = (lo + hi) / 2;
      if (average(slope, se, mid).gaps > 1) lo = mid; else hi = mid;
    }
    return (lo + hi) / 2;
  }

  var api = {
    rng: rng, normals: normals, balanced: balanced, mean: mean, dot: dot, line: line, sums: sums,
    slopeAt: slopeAt, spreads: spreads, dial: dial, estimates: estimates,
    surveys: surveys, score: score,
    ownSlopes: ownSlopes, average: average, setTau1: setTau1
  };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  return api;
})();
