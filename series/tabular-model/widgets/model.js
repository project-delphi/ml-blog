/* model.js -- the arithmetic behind the widgets of "Inside a Tabular Foundation Model".
 *
 * One global, `RM`. Nothing is drawn here, so Node can test all of it against the Python
 * labs (checks/check_model.mjs). A forecast is always the probability that the answer is 1.
 */
"use strict";

var RM = (function () {
  // -------------------------------------------------------------- small tools
  function sum(v) { return v.reduce(function (a, b) { return a + b; }, 0); }
  function mean(v) { return sum(v) / v.length; }
  function sigmoid(z) { return 1 / (1 + Math.exp(-z)); }
  function logit(p) { return Math.log(p / (1 - p)); }
  function dot(a, b) { return sum(a.map(function (x, i) { return x * b[i]; })); }

  /** Weights that add up to 1. Taking off the largest score first keeps exp() in range. */
  function softmax(scores) {
    var top = Math.max.apply(null, scores), e = scores.map(function (s) { return Math.exp(s - top); });
    var total = sum(e);
    return e.map(function (x) { return x / total; });
  }

  /** A repeatable stream of numbers in [0, 1): mulberry32. */
  function rng(seed) {
    var a = seed >>> 0;
    return function () {
      a = (a + 0x6D2B79F5) | 0;
      var t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  // ------------------------------------------------------------------ scoring
  /** Minus the logarithm of the probability given to what happened. */
  function logLoss(q, y) { return -Math.log(y ? q : 1 - q); }
  function brier(q, y) { return (q - y) * (q - y); }
  /** The average loss of forecast q when 1 comes up with probability p. */
  function expectedLoss(q, p) { return p * logLoss(q, 1) + (1 - p) * logLoss(q, 0); }

  /** The chance that a random event outranks a random non-event. A tie counts half. */
  function auroc(q, y) {
    var order = q.map(function (_, i) { return i; }).sort(function (a, b) { return q[a] - q[b]; });
    var ranks = 0, ones = sum(y), n = y.length, i = 0, j, k;
    if (!ones || ones === n) return null;
    while (i < n) {
      for (j = i; j + 1 < n && q[order[j + 1]] === q[order[i]]; j++) { /* a run of ties */ }
      for (k = i; k <= j; k++) if (y[order[k]]) ranks += (i + j) / 2 + 1;
      i = j + 1;
    }
    return (ranks - ones * (ones + 1) / 2) / (ones * (n - ones));
  }

  /** The loss of a forecast `q` for quantile `tau` when `y` turns up. */
  function pinball(y, q, tau) { return y >= q ? tau * (y - q) : (1 - tau) * (q - y); }

  // ------------------------------------------------------- one rate, many beliefs
  /** Belief over a list of rates after k events and m quiet days. */
  function weigh(rates, prior, k, m) {
    var w = rates.map(function (r, i) { return prior[i] * Math.pow(r, k) * Math.pow(1 - r, m); });
    var total = sum(w);
    return w.map(function (x) { return x / total; });
  }

  function lnGamma(x) {
    var c = [76.18009172947146, -86.50532032941677, 24.01409824083091, -1.231739572450155,
      0.001208650973866179, -0.000005395239384953], s = 1.000000000190015, t = x + 5.5, j;
    t -= (x + 0.5) * Math.log(t);
    for (j = 0; j < 6; j++) s += c[j] / (x + 1 + j);
    return -t + Math.log(2.5066282746310005 * s / x);
  }
  function betaPdf(x, a, b) {
    if (x <= 0 || x >= 1) return (x <= 0 ? a : b) < 1 ? Infinity : (x <= 0 ? a : b) > 1 ? 0 : (x <= 0 ? b : a);
    return Math.exp(lnGamma(a + b) - lnGamma(a) - lnGamma(b) + (a - 1) * Math.log(x) + (b - 1) * Math.log(1 - x));
  }
  /** The middle `level` of a Beta(a, b), from a fine grid. */
  function betaInterval(a, b, level) {
    var n = 4000, c = [], total = 0, i, lo = null, hi = null, tail = (1 - level) / 2;
    for (i = 0; i < n; i++) { total += betaPdf((i + 0.5) / n, a, b); c.push(total); }
    for (i = 0; i < n; i++) {
      if (lo === null && c[i] >= tail * total) lo = (i + 0.5) / n;
      if (hi === null && c[i] >= (1 - tail) * total) hi = (i + 0.5) / n;
    }
    return [lo, hi];
  }

  // ------------------------------------------------- two knobs and a practice world
  /** The game of Part 4. A market is wild (rate 3/4) with chance `wild`, else calm (1/4);
   *  one day is shown, the next is hidden, and the knob for the day that was seen moves.
   *  Every round is kept: [wild, seen, hidden, forecast, knob after a big move, after a quiet day]. */
  function play(seed, n, wild) {
    var random = rng(seed), z = [0, 0], rounds = [], i, w, seen, hidden, q;
    for (i = 0; i < n; i++) {
      w = random() < wild ? 1 : 0;
      seen = random() < (w ? 0.75 : 0.25) ? 1 : 0; hidden = random() < (w ? 0.75 : 0.25) ? 1 : 0;
      q = sigmoid(z[seen]); z[seen] -= 8 / (i + 40) * (q - hidden);
      rounds.push([w, seen, hidden, q, sigmoid(z[1]), sigmoid(z[0])]);
    }
    return rounds;
  }
  /** What the two knobs should say, by Bayes' rule: [after a big move, after a quiet day]. */
  function twoRates(wild) {
    return [[1, 0], [0, 1]].map(function (d) {
      return dot(weigh([0.25, 0.75], [1 - wild, wild], d[0], d[1]), [0.25, 0.75]);
    });
  }

  // ------------------------------------------------------------ one day reads another
  /** Six old days vote on a new one. Close days count for more; `h` says how fast that fades. */
  function vote(query, values, labels, h) {
    var distance = values.map(function (v) { return Math.abs(v - query); });
    var score = distance.map(function (d) { return -d / h; });
    var weight = softmax(score);
    var part = weight.map(function (w, i) { return w * labels[i]; });
    return { distance: distance, score: score, weight: weight, part: part, total: sum(part) };
  }

  /** Scaled dot-product attention for one query. */
  function attend(q, keys, values) {
    var scores = keys.map(function (k) { return dot(q, k) / Math.sqrt(q.length); });
    var weight = softmax(scores);
    return { score: scores, weight: weight, out: values[0].map(function (_, j) {
      return sum(weight.map(function (w, i) { return w * values[i][j]; }));
    }) };
  }

  // -------------------------------------------------- the coin that copies or flips
  function xor(a, b) { return a === b ? 0 : 1; }
  /** One row of the small recipe: h is hidden, e is noise, b is the table's rule. */
  function row(h, e, b) { return { h: h, e: e, b: b, x: xor(h, e), y: xor(h, b) }; }
  function drawRow(random, b) { return row(random() < 0.5 ? 1 : 0, random() < 0.25 ? 1 : 0, b); }

  /** What the reader may see: labelled pairs and the query's x. Nothing else is passed on. */
  function visible(context, query) {
    return { pairs: context.map(function (r) { return [r.x, r.y]; }), x: query.x };
  }
  /** Matches minus mismatches. */
  function matches(pairs) { return sum(pairs.map(function (p) { return p[0] === p[1] ? 1 : -1; })); }
  /** The reader's one clue: the tally, turned over when the query's x is 0. */
  function clue(pairs, x) { return (2 * x - 1) * matches(pairs); }
  function read(w, pairs, x) { return sigmoid(w * clue(pairs, x)); }

  /** Bayes' rule for the same table, when "copy" had probability `prior`. */
  function exact(pairs, x, prior) {
    var copy = prior === undefined ? 0.5 : prior, flip = 1 - copy;
    pairs.forEach(function (p) {
      copy *= p[0] === p[1] ? 0.75 : 0.25;
      flip *= p[0] === p[1] ? 0.25 : 0.75;
    });
    var post = copy / (copy + flip);
    return { copy: post, p: post * (x ? 0.75 : 0.25) + (1 - post) * (x ? 0.25 : 0.75) };
  }

  /** One update of the weight from one scored forecast. */
  function learn(w, pairs, x, y, rate) {
    var s = clue(pairs, x), q = sigmoid(w * s);
    return { s: s, q: q, loss: logLoss(q, y), slope: (q - y) * s, w: w - rate * (q - y) * s };
  }

  /** A fresh table: two labelled rows and one question. `shared` keeps one rule for all three. */
  function drawTable(random, shared) {
    var b = random() < 0.5 ? 1 : 0, rows = [], i;
    for (i = 0; i < 3; i++) rows.push(drawRow(random, shared ? b : (random() < 0.5 ? 1 : 0)));
    return { context: rows.slice(0, 2), query: rows[2] };
  }

  /** Every table of two labelled rows and one question that the recipe can show, with its
   *  probability and the chance that the hidden answer is 1. Nothing is sampled. */
  function allTables(shared) {
    var seen = {}, list = [];
    function rows(b) {
      return [[0, 0], [0, 1], [1, 0], [1, 1]].map(function (v) {
        return [row(v[0], v[1], b), 0.5 * (v[1] ? 0.25 : 0.75)];
      });
    }
    var mixed = rows(0).concat(rows(1)).map(function (r) { return [r[0], r[1] / 2]; });
    [0, 1].forEach(function (b) {
      var options = shared ? rows(b) : mixed;
      options.forEach(function (r1) { options.forEach(function (r2) { options.forEach(function (r3) {
        var v = visible([r1[0], r2[0]], r3[0]), k = JSON.stringify(v), p = 0.5 * r1[1] * r2[1] * r3[1];
        if (!seen[k]) { seen[k] = { pairs: v.pairs, x: v.x, p: 0, one: 0 }; list.push(seen[k]); }
        seen[k].p += p; seen[k].one += p * r3[0].y;
      }); }); });
    });
    list.forEach(function (t) { t.one /= t.p; });
    return list;
  }
  /** The average loss of weight w over all those tables; without w, of the exact answers. */
  function averageLoss(list, w) {
    return sum(list.map(function (t) {
      return t.p * expectedLoss(w === undefined ? t.one : read(w, t.pairs, t.x), t.one);
    }));
  }

  /** The weight after each practice table: n tables, one update each, as in python/scm_lab.py. */
  function practise(seed, n, shared) {
    var random = rng(seed), w = 0, path = [0], i, t, v;
    for (i = 0; i < n; i++) {
      t = drawTable(random, shared); v = visible(t.context, t.query);
      w = learn(w, v.pairs, v.x, t.query.y, 0.15 / (1 + i / 160)).w;
      path.push(w);
    }
    return path;
  }

  // -------------------------------------------------- the recipe with bigger nodes
  /** One row of the vector recipe. `direct` keeps the arrow from h0 to h2. */
  function vectorRow(u, v, draw, direct) {
    var h1 = [2 * u + v, u - v], h2 = direct ? h1[0] - 3 * v + u : h1[0];
    var p = 0.5 + 0.2 * h1[1];
    return { u: u, v: v, draw: draw, h1: h1, h2: h2, x1: h1[0] / 2, p: p,
      x2: draw < p ? "blue" : "amber", y: h2 > 0 ? 1 : 0 };
  }

  // ---------------------------------------------------------------- Causilo's inputs
  /** The share of the context below v, counting ties as half. */
  function midrank(context, v) {
    return sum(context.map(function (c) { return c < v ? 1 : c === v ? 0.5 : 0; })) / context.length;
  }

  // ------------------------------------------------------------ reading a whole table
  /** Who has heard whom, step by step, in a table of 7 rows (6 with answers) and 4 columns.
   *  A number's id is 5 * row + column, and column 4 is the answer. Plans: "keep" (every
   *  cell stays, the answers are a column), "early" (each row becomes one list after one
   *  pass), "report" (summaries of the rows report back to the cells). */
  function walk(plan) {
    var known = [0, 1, 2, 3, 4, 5], wide = plan === "keep" ? 5 : 4, steps = [], rows = null;
    function join(sets) { return Object.assign.apply(null, [{}].concat(sets)); }
    function one(id) { var o = {}; o[id] = true; return o; }
    var cells = [0, 1, 2, 3, 4, 5, 6].map(function (r) {
      return [0, 1, 2, 3, 4].slice(0, wide).map(function (c) {
        if (r === 6 && c === 4) return {};
        return plan === "report" && r < 6 ? join([one(5 * r + c), one(5 * r + 4)]) : one(5 * r + c);
      });
    });
    function log(kind) { steps.push({ kind: kind, cells: cells, rows: rows }); }
    function column() {
      var pools = cells[0].map(function (_, c) { return join(known.map(function (r) { return cells[r][c]; })); });
      cells = cells.map(function (row) { return row.map(function (cell, c) { return join([cell, pools[c]]); }); });
    }
    function row() { cells = cells.map(function (line) { var all = join(line); return line.map(function () { return all; }); }); }
    function squeeze() {
      rows = cells.map(function (line, r) { return join(plan === "early" && r < 6 ? line.concat(one(5 * r + 4)) : line); });
      cells = null;
    }
    function meet() { var pool = join(known.map(function (r) { return rows[r]; })); rows = rows.map(function (x) { return join([x, pool]); }); }
    var run = { column: column, row: row, squeeze: squeeze, meet: meet };
    log("start");
    ({ keep: ["row", "column", "row", "column"], early: ["column", "squeeze", "meet"],
      report: ["column", "row", "column", "row", "column", "squeeze", "meet"] })[plan].forEach(function (k) { run[k](); log(k); });
    return steps;
  }

  /** Scores for one vote over a table of n rows and f columns, by who may read whom, with
   *  m summaries for a column and k for a row. */
  function costs(n, f, m, k) {
    return { all: n * f * n * f, axes: f * n * n + n * f * f, summaries: 2 * n * m * f + 2 * n * k * (f + k), rows: n * n };
  }

  /** Are the summaries dearer or cheaper than reading directly? `column` compares 2m with n for
   *  one cell of a column, `all` the whole count with the rows added: 1 dearer, -1 cheaper, and
   *  0 for the same (within one part in twenty for the whole). */
  function weighUp(n, f, m, k) {
    var c = costs(n, f, m, k), r = c.summaries / c.axes;
    return { column: Math.sign(2 * m - n), all: r > 1.05 ? 1 : r < 0.95 ? -1 : 0 };
  }

  /** A price of a call split into what it would pay now and what is left. */
  function split(spot, call, strike) {
    var now = Math.max(spot - strike, 0);
    return { now: now, rest: call - now };
  }

  return { sum: sum, mean: mean, dot: dot, sigmoid: sigmoid, logit: logit, softmax: softmax, rng: rng,
    logLoss: logLoss, brier: brier, expectedLoss: expectedLoss, auroc: auroc, pinball: pinball,
    weigh: weigh, betaPdf: betaPdf, betaInterval: betaInterval, play: play, twoRates: twoRates, vote: vote, attend: attend,
    xor: xor, row: row, drawRow: drawRow, visible: visible, matches: matches, clue: clue, read: read,
    exact: exact, learn: learn, drawTable: drawTable, allTables: allTables,
    averageLoss: averageLoss, practise: practise, vectorRow: vectorRow, midrank: midrank,
    walk: walk, costs: costs, weighUp: weighUp, split: split };
})();

if (typeof module !== "undefined") module.exports = RM;
