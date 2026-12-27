/* widgets.js -- twelve forecasters on 1,003 real dates, for "Which Model Would You Trust?".
 * Forecasts, scores and intervals are recorded (RM_DATA.forecasts, written by
 * series/tabular-model/python/). The losses of a picked date and the points of the
 * calibration figure are worked out live from the dated forecasts.
 */
"use strict";

var MODELS = {
  rate64: ["the plain count", "64 evenings", "0"],
  vix: ["VIX alone", "1,238 evenings", "2"],
  logistic: ["four features", "1,238 evenings", "5"],
  logistic_rate: ["four features and the count", "1,174 evenings", "6"],
  trees: ["boosted trees", "1,238 evenings", "420 leaves"],
  reader7: ["our small reader", "64 evenings", "1,473"],
  causilo_light_64: ["Causilo Light, short table", "64 evenings", "275 million"],
  causilo_64: ["Causilo, short table", "64 evenings", "275 million"],
  tabicl_64: ["TabICL, short table", "64 evenings", "28 million"],
  causilo_light_all: ["Causilo Light, long table", "1,238 evenings", "275 million"],
  causilo_all: ["Causilo, long table", "1,238 evenings", "275 million"],
  tabicl_all: ["TabICL, long table", "1,238 evenings", "28 million"]
};
var PERIODS = [{ value: "2022-23", label: "2022–23" }, { value: "2024", label: "2024" }, { value: "2025", label: "2025" }, { value: "2024-25", label: "2024–25" }];
var MEASURES = ["log loss", "Brier score", "AUROC"];
// A full bar is the worst score of any period, or 1 for AUROC, so no bar is ever cut off.
var FULL = [0, 1, 2].map(function (m) {
  return m === 2 ? 1 : Math.max.apply(null, Object.values(RM_DATA.forecasts.table).map(function (T) {
    return Math.max.apply(null, Object.keys(MODELS).map(function (id) { return T.scores[id][m]; }));
  }));
});

// ---------------------------------------------------------------------------
// 1. The ranking, by period and by measure.
WK.mount("widget-ranking", function (root) {
  var el = WK.el, D = RM_DATA.forecasts, period = "2024-25", m = 0, seen = false;
  var frame = WK.frame({ title: "Twelve forecasters, one ranking at a time", badge: "recorded forecasts" });
  root.appendChild(frame.root);
  var body = el("div", { style: { display: "none" } });
  var ask = RD.guess({ ask: "Who has the lowest loss in 2024 and 2025?", options: [{ value: "count", label: "the plain count" }, { value: "simple", label: "a model with a handful of numbers" }, { value: "trees", label: "boosted trees" }, { value: "big", label: "Causilo, 275 million" }],
    onpick: function (v) { body.style.display = ""; ask.say((v === "simple" ? "Right. " : "") + "Four features and the count, six numbers in all, come first. Now change the years."); } });
  frame.body.appendChild(ask.root);
  var a = WK.toggle({ label: "Outcomes in", value: period, options: PERIODS, onchange: function (v) { period = v; draw(); } });
  var b = WK.toggle({ label: "Rank by", value: 0, options: MEASURES.map(function (x, i) { return { value: i, label: x }; }), onchange: function (v) { m = v; draw(); } });
  frame.controls.appendChild(a.root); frame.controls.appendChild(b.root);
  var ids = Object.keys(MODELS), t = RD.table({ head: ["", "Forecaster", "Has read", "Numbers inside", "Score", ""], rows: ids.length, left: [1, 2, 5], label: "Ranking" });
  var bars = ids.map(function (_, i) { var x = RD.bar("c1"); t.set(i, 5, x.root); return x; });
  body.appendChild(t.root); frame.body.appendChild(body);
  var say = RD.say(); body.appendChild(say.root);
  frame.note.textContent = "Low is good for the two losses, high for AUROC. The bars start at zero, so equal-looking bars are nearly equal scores.";
  function draw() {
    var T = D.table[period], order = ids.slice().sort(function (x, y) { return (T.scores[x][m] - T.scores[y][m]) * (m === 2 ? -1 : 1); });
    order.forEach(function (id, i) {
      var x = MODELS[id], v = T.scores[id][m], big = /million/.test(x[2]);
      t.set(i, 0, String(i + 1)); t.set(i, 1, x[0]); t.set(i, 2, x[1]); t.set(i, 3, x[2]); t.set(i, 4, v.toFixed(4)); bars[i].set(v / FULL[m]);
      bars[i].root.firstChild.style.background = "var(--w-" + (big ? "c1" : id === "reader7" ? "c4" : "c5") + ")";
      t.row(i).style.fontWeight = big ? 700 : 400;
    });
    var gap = Math.abs(T.scores[order[0]][m] - T.scores[order[4]][m]);
    say.set(T.days + " dates, " + T.events + " big moves (" + WK.fmt.pct(T.events / T.days, 0) + "). First: " + MODELS[order[0]][0] + ". Between the first and the fifth lie " + gap.toFixed(4) + ".");
  }
  draw();
});

// ---------------------------------------------------------------------------
// 2. Two models, date by date.
WK.mount("widget-pair", function (root) {
  var el = WK.el, D = RM_DATA.forecasts, A = "causilo_all", B = "vix", period = "2024-25", block = 1, day = null;
  var EDGES = [0, 0.1, 0.2, 0.3, 0.5, 1.0001], SPAN = { "2022-23": ["2022", "2024"], "2024": ["2024", "2025"], "2025": ["2025", "2026"], "2024-25": ["2024", "2026"] };
  var frame = WK.frame({ title: "Two forecasters, the same dates", badge: "recorded forecasts" });
  root.appendChild(frame.root);
  function menu(label, value, set, extra) {
    var id = "rm-menu-" + label.replace(/\W/g, "") , s = el("select", { id: id, class: "rm-button", onchange: function () { set(s.value); day = null; draw(); } });
    Object.keys(MODELS).concat(extra || []).forEach(function (k) { s.appendChild(el("option", { value: k, text: k === "wrong_task" ? "our small reader, wrong question" : MODELS[k][0] })); });
    s.value = value;
    frame.controls.appendChild(el("div", {}, el("label", { for: id, class: "widget-control-head" }, el("span", { text: label })), s));
    return s;
  }
  var sa = menu("First", A, function (v) { A = v; }, ["wrong_task"]), sb = menu("Second", B, function (v) { B = v; });
  var a = WK.toggle({ label: "Outcomes in", value: period, options: PERIODS, onchange: function (v) { period = v; day = null; draw(); } });
  frame.controls.appendChild(a.root);
  var c = WK.toggle({ label: "Redraw in runs of", value: 1, options: [{ value: 0, label: "5 days" }, { value: 1, label: "20 days" }, { value: 2, label: "60 days" }], onchange: function (v) { block = v; draw(); } });
  frame.controls.appendChild(c.root);
  frame.controls.appendChild(RD.buttons(RD.button("Largest gap", function () { var d = days(), g = 0; d.forEach(function (i) { if (Math.abs(gap(i)) > g) { g = Math.abs(gap(i)); day = i; } }); draw(); }), RD.button("Start again", function () { A = "causilo_all"; B = "vix"; period = "2024-25"; block = 1; day = null; sa.value = A; sb.value = B; a.set(period); c.set(1); draw(); })));
  var tiles = [RD.tile({ label: "average loss, first" }), RD.tile({ label: "average loss, second" }), RD.tile({ token: "c1", label: "first minus second" }), RD.tile({ label: "95% range of that gap" })];
  frame.body.appendChild(el("div", { class: "widget-stats" }, tiles.map(function (x) { return x.root; })));
  var top = el("div"), sum = el("p", { class: "rm-sum", "aria-live": "polite" }), left = el("div"), right = el("div");
  frame.body.appendChild(top); frame.body.appendChild(sum); frame.body.appendChild(RD.columns(left, right, [380, 300, 1]));
  var say = RD.say(); frame.body.appendChild(say.root);
  frame.note.textContent = "Top: one dot per date, the first model’s loss minus the second’s. Press near a dot. Below: do the forecasts come true as often as they say? Each dot is a group of dates.";

  function p(k, i) { return D.p[k][i]; }
  function days() { var s = SPAN[period], out = []; D.known.forEach(function (d, i) { if (d >= s[0] && d < s[1]) out.push(i); }); return out; }
  function gap(i) { var y = +D.y[i]; return RM.logLoss(p(A, i), y) - RM.logLoss(p(B, i), y); }
  function name(k) { return k === "wrong_task" ? "our small reader, wrong question" : MODELS[k][0]; }
  function cap(s) { return s.charAt(0).toUpperCase() + s.slice(1); }
  function interval() {
    var k = period + "|" + A + "|" + B, flip = !D.intervals[k], v = D.intervals[flip ? period + "|" + B + "|" + A : k];
    if (!v) return null;
    return flip ? [-v[2 * block + 1], -v[2 * block]] : [v[2 * block], v[2 * block + 1]];
  }
  function draw() {
    var d = days(), la = RM.mean(d.map(function (i) { return RM.logLoss(p(A, i), +D.y[i]); })), lb = RM.mean(d.map(function (i) { return RM.logLoss(p(B, i), +D.y[i]); })), v = A === B ? [0, 0] : interval();
    tiles[0].set(la.toFixed(4)); tiles[1].set(lb.toFixed(4)); tiles[2].set(RD.signed(la - lb, 4)); tiles[3].set(RD.signed(v[0], 3) + " to " + RD.signed(v[1], 3));
    WK.clear(top);
    var gaps = d.map(gap), high = Math.max(0.5, Math.max.apply(null, gaps.map(Math.abs))) * 1.08;
    var f = RD.plot({ w: 760, h: 200, x: [0, d.length - 1], y: [-high, high], xTicks: [], yLabel: "gap in loss", xLabel: "dates in order, amber: a big move followed", label: "Loss of the first minus loss of the second, by date", live: true });
    top.appendChild(f.svg); RD.seg(f.marks, f.box.x0, f.sy(0), f.box.x1, f.sy(0), { stroke: "muted", width: 1.2 });
    d.forEach(function (i, k) { f.marks.appendChild(WK.h("circle", { cx: f.sx(k), cy: f.sy(gaps[k]), r: i === day ? 7 : 2.6, fill: +D.y[i] ? "c3" : "c5", "fill-opacity": i === day ? 1 : 0.7, stroke: i === day ? "ink" : null, "stroke-width": 2 })); });
    f.svg.style.cursor = "pointer";
    f.svg.addEventListener("click", function (e) {
      var r = f.svg.getBoundingClientRect(), x = (e.clientX - r.left) * 760 / r.width, y = (e.clientY - r.top) * 200 / r.height, best = 1e9;
      d.forEach(function (i, k) { var q = Math.hypot(f.sx(k) - x, f.sy(gaps[k]) - y); if (q < best) { best = q; day = i; } });
      draw();
    });
    if (day === null) sum.textContent = "Press near a dot to work out one date by hand.";
    else {
      var y = +D.y[day], line = function (k) { return cap(name(k)) + " said " + WK.fmt.pct(p(k, day), 1) + ": −ln(" + (y ? p(k, day) : 1 - p(k, day)).toFixed(3) + ") = " + RM.logLoss(p(k, day), y).toFixed(3) + ". "; };
      sum.textContent = "Evening of " + D.dates[day] + ", known on " + D.known[day] + ": " + (y ? "a big move. " : "no big move. ") + line(A) + line(B) + "Gap: " + RD.signed(gap(day), 3) + ".";
    }
    WK.clear(left); WK.clear(right);
    var g = RD.plot({ w: 400, h: 300, x: [0, 1], y: [0, 1], xTicks: [0, 0.25, 0.5, 0.75, 1], yTicks: [0, 0.25, 0.5, 0.75, 1], xFmt: pct, yFmt: pct, xLabel: "average forecast of the group", yLabel: "how often it came", label: "Calibration" });
    left.appendChild(RD.key([{ mark: "dot", token: "c1", label: name(A) }, { mark: "dot", token: "c2", label: name(B) }])); left.appendChild(g.svg);
    RD.seg(g.marks, g.sx(0), g.sy(0), g.sx(1), g.sy(1), { stroke: "c6", width: 2, dash: "5 5" });
    var t = RD.table({ head: ["Forecast between", "First: dates", "Second: dates"], rows: 5, label: "Dates in each group" });
    for (var b = 0; b < 5; b++) {
      t.set(b, 0, Math.round(100 * EDGES[b]) + "% and " + Math.round(100 * EDGES[b + 1]) + "%");
      [[A, "c1", 1], [B, "c2", 2]].forEach(function (z) {
        var inside = d.filter(function (i) { return p(z[0], i) >= EDGES[b] && p(z[0], i) < EDGES[b + 1]; });
        t.set(b, z[2], String(inside.length));
        if (inside.length) g.marks.appendChild(WK.h("circle", { cx: g.sx(RM.mean(inside.map(function (i) { return p(z[0], i); }))), cy: g.sy(RM.mean(inside.map(function (i) { return +D.y[i]; }))), r: 3 + Math.sqrt(inside.length) * 0.55, fill: z[1], "fill-opacity": 0.75 }));
      });
    }
    right.appendChild(t.root);
    var S = D.table[period].scores, both = v[0] < 0 && v[1] > 0;
    say.set(A === B ? "Pick two different forecasters." : "In " + period.replace("-", "–") + " the " + (la < lb ? "first" : "second") + " has the lower loss. The range of the gap " + (both ? "goes from below 0 to above 0, so these dates do not settle which is better." : "stays on one side of 0.") + " By AUROC: " + S[A][2].toFixed(3) + " and " + S[B][2].toFixed(3) + ".");
  }
  function pct(v) { return Math.round(100 * v) + "%"; }
  draw();
});
