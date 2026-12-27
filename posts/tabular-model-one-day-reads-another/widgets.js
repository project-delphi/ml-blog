/* widgets.js -- the vote and the arrow of "One Day Reads Another".
 * The six labelled days and the query are real (RM_DATA.days); the arithmetic is live, in
 * series/tabular-model/widgets/model.js (RM), and the drawing parts are in draw.js (RD).
 */
"use strict";

var READ_DAYS = (function () {
  var all = RM_DATA.days.days.slice(0, 7);
  return { past: all.slice(0, 6), now: all[6], names: ["18 Feb", "19 Feb", "20 Feb", "21 Feb", "24 Feb", "25 Feb"],
    y: all.slice(0, 6).map(function (d) { return Math.abs(d.next) >= 1 ? 1 : 0; }) };
})();

// ---------------------------------------------------------------------------
// 1. Six old days vote on tonight.
WK.mount("widget-vote", function (root) {
  var el = WK.el, D = READ_DAYS, STOPS = [0.1, 0.2, 0.5, 1, 2, 3, 5, 8, 12, 20, 50, 100];
  var state = { h: 5, on: [1, 1, 1, 1, 1, 1], twin: false };
  var frame = WK.frame({ title: "Six days vote on tonight", badge: "live arithmetic" });
  root.appendChild(frame.root);

  var slider = WK.slider({ label: "How far a vote carries, h, in VIX points", min: 0, max: STOPS.length - 1, step: 1, value: 6,
    fmt: function (i) { return String(STOPS[i]); }, oninput: function (i) { state.h = STOPS[i]; draw(); } });
  var twin = WK.check({ label: "Count 24 February twice", value: false, onchange: function (v) { state.twin = v; draw(); } });
  var reset = RD.button("Start again", function () {
    state = { h: 5, on: [1, 1, 1, 1, 1, 1], twin: false }; slider.set(6, true); twin.set(false, true); ask.reset(); draw(); });
  frame.controls.appendChild(slider.root);
  frame.controls.appendChild(el("div", { class: "widget-control rm-buttons" }, twin.root, reset));

  var ask = RD.guess({ ask: "25 February is the nearest day, and a quiet day followed it. If only the nearest day counts, what is the forecast?",
    options: [{ value: "0", label: "0%" }, { value: "50", label: "50%" }, { value: "100", label: "100%" }],
    onpick: function (_, label) { ask.say("You said " + label + ". Drag h down to 0.1 and see."); draw(); } });
  frame.body.appendChild(ask.root);

  var t = RD.table({ head: ["Evening", "VIX", "Distance", "Score", "Weight", "", "Answer", "Weight × answer"], rows: 8,
    label: "The six days, their weights and their votes" });
  var bars = [];
  for (var i = 0; i < 7; i++) { bars.push(RD.bar("c5")); t.set(i, 5, bars[i].root); t.cell(i, 5).style.width = "24%"; }
  frame.body.appendChild(t.root);
  var picks = D.names.map(function (name, k) {
    var box = WK.check({ label: name, value: true, onchange: function (v) { state.on[k] = v ? 1 : 0; draw(); } });
    t.set(k, 0, box.root); return box;
  });
  var twinName = el("span", { text: "24 Feb, again" }); t.set(6, 0, twinName);
  var say = RD.say(); frame.body.appendChild(say.root);
  var tiles = [RD.tile({ token: "c1", label: "forecast: the votes added up" }), RD.tile({ label: "forecast if all days counted the same" })];
  tiles.forEach(function (x) { frame.stats.appendChild(x.root); });
  frame.note.textContent = "Untick a day to leave it out. Tonight’s VIX is 27.56. Score = −distance ÷ h.";

  function draw() {
    var idx = [0, 1, 2, 3, 4, 5].filter(function (k) { return state.on[k]; });
    var used = idx.slice(); if (state.twin && state.on[4]) used.push(6);
    var vix = function (k) { return D.past[k === 6 ? 4 : k].vix; }, y = function (k) { return D.y[k === 6 ? 4 : k]; };
    var r = used.length ? RM.vote(D.now.vix, used.map(vix), used.map(y), state.h) : null;
    [0, 1, 2, 3, 4, 5, 6].forEach(function (k) {
      var at = used.indexOf(k), on = at >= 0;
      t.row(k).style.display = k === 6 && !state.twin ? "none" : "";
      t.row(k).className = on ? "rm-context" : "rm-off";
      t.set(k, 1, vix(k).toFixed(2));
      t.set(k, 2, Math.abs(vix(k) - D.now.vix).toFixed(2));
      t.set(k, 3, on ? RD.num(r.score[at], 2) : "");
      t.set(k, 4, on ? r.weight[at].toFixed(4) : "0");
      bars[k].set(on ? r.weight[at] : 0);
      t.set(k, 6, y(k) ? el("span", { class: "rm-one", text: "1" }) : "0");
      t.set(k, 7, on ? r.part[at].toFixed(4) : "");
      if (k < 6) picks[k].set(!!state.on[k], true);
    });
    t.row(7).className = "rm-query";
    t.set(7, 0, "sum"); t.set(7, 4, r ? RM.sum(r.weight).toFixed(4) : ""); t.set(7, 7, r ? r.total.toFixed(4) : "");
    tiles[0].set(r ? WK.fmt.pct(r.total, 1) : "–");
    tiles[1].set(used.length ? WK.fmt.pct(RM.mean(used.map(y)), 1) : "–");
    if (!r) { say.set("No day is left to ask. Tick one."); return; }
    var best = r.weight.indexOf(Math.max.apply(null, r.weight)), name = used[best] === 6 ? "24 Feb" : D.names[used[best]];
    var spread = Math.max.apply(null, r.weight) * used.length;
    say.set(spread < 1.12 && used.length > 1 ? "With h at " + state.h + " all days weigh nearly the same, so the forecast is close to a plain count."
      : r.weight[best] > 0.99 ? "With h at " + state.h + " only " + name + " is heard, and the forecast is its answer."
      : name + " has the largest weight, " + WK.fmt.pct(r.weight[best], 1) + ". Its answer is " + y(used[best]) + ", so it adds " + r.part[best].toFixed(4) + " to the forecast.");
    if (ask.get() && state.h === 0.1) ask.say("You said " + ({ 0: "0%", 50: "50%", 100: "100%" })[ask.get()] + (state.on[5] ? ". It is 0%: the nearest day has nearly all the weight, and its answer is 0." : ". Tick 25 February again and see."));
  }
  draw();
});

// ---------------------------------------------------------------------------
// 2. Scores from a dot product: drag the query and watch who is heard.
WK.mount("widget-arrow", function (root) {
  var el = WK.el, h = WK.h, D = READ_DAYS;
  /** Two numbers for a day: how nervous it is, and how much it shook. */
  function key(d) { return [(d.vix - 20) / 5, Math.abs(d.today) - 1]; }
  var keys = D.past.map(key), start = key(D.now), q = start.slice();
  var values = D.y.map(function (y) { return [1 - y, y]; });

  var frame = WK.frame({ title: "Turn the question, hear other days", badge: "live arithmetic" });
  root.appendChild(frame.root);
  function preset(label, v) { return RD.button(label, function () { q = v.slice(); draw(); }); }
  frame.controls.appendChild(el("div", { class: "rm-wide rm-buttons" }, preset("Tonight's own numbers", start),
    preset("Ask for nervous days", [2, 0]), preset("Ask for shaky days", [0, 2]), preset("Ask for calm days", [-2, 0]), preset("Ask for nothing", [0, 0])));

  var p = RD.plot({ w: 400, h: 330, x: [-2.6, 2.9], y: [-2.2, 2.9], live: true, pad: { l: 40, r: 8, t: 10, b: 42 },
    xLabel: "nervous: (VIX − 20) ÷ 5", yLabel: "shaken: size of today's move − 1", label: "The six days as points and the question as an arrow" });
  RD.seg(p.marks, p.sx(-2.6), p.sy(0), p.sx(2.9), p.sy(0), { stroke: "muted", width: 1 });
  RD.seg(p.marks, p.sx(0), p.sy(-2.2), p.sx(0), p.sy(2.9), { stroke: "muted", width: 1 });
  var dots = keys.map(function (k) { var c = h("circle", { cx: p.sx(k[0]), cy: p.sy(k[1]), stroke: "surface", "stroke-width": 1.5, "fill-opacity": 0.85 }); c.style.pointerEvents = "none"; p.marks.appendChild(c); return c; });
  var shift = [[-8, 18, "end"], [-10, -4, "end"], [10, 14, "start"], [10, -6, "start"], [-12, -8, "end"], [12, 5, "start"]];
  keys.forEach(function (k, i) { p.over.appendChild(RD.label(p.sx(k[0]) + shift[i][0], p.sy(k[1]) + shift[i][1], D.names[i] + ": " + D.y[i], { anchor: shift[i][2], size: 12 })); });
  var shaft = h("g"); p.over.appendChild(shaft);
  var grip = h("circle", { r: 9, fill: "c4", stroke: "surface", "stroke-width": 2, tabindex: 0, role: "slider", "aria-label": "The question: use the arrow keys to move it", "aria-valuetext": "" });
  var hit = h("circle", { r: 22, fill: "transparent" }); grip.style.pointerEvents = "none";
  p.over.appendChild(hit); p.over.appendChild(grip);
  function put(a, b) { q = [Math.max(-2.4, Math.min(2.7, a)), Math.max(-2, Math.min(2.7, b))]; draw(); }
  WK.drag(hit, p.svg, { move: function (x, y) { put(p.sx.invert(x), p.sy.invert(y)); } });
  grip.addEventListener("keydown", function (ev) {
    var d = { ArrowLeft: [-0.1, 0], ArrowRight: [0.1, 0], ArrowUp: [0, 0.1], ArrowDown: [0, -0.1] }[ev.key];
    if (d) { ev.preventDefault(); put(q[0] + d[0], q[1] + d[1]); }
  });

  var t = RD.table({ head: ["Day", "Key", "q · k", "Weight", "", "Says"], rows: 6, label: "Dot products, weights and messages" }), bars = [];
  D.names.forEach(function (n, i) {
    bars.push(RD.bar("c5")); t.set(i, 0, n); t.set(i, 1, "(" + RD.num(keys[i][0], 2) + ", " + RD.num(keys[i][1], 2) + ")");
    bars[i].root.style.minWidth = "44px"; t.set(i, 4, bars[i].root); t.set(i, 5, "[" + values[i].join(", ") + "]"); t.row(i).className = "rm-context";
  });
  var sums = el("p", { class: "rm-sum" });
  frame.body.appendChild(RD.columns(p.svg, el("div", {}, t.root, sums), [290, 390, 1]));
  var say = RD.say(); frame.body.appendChild(say.root);
  frame.note.textContent = "Drag the magenta dot, or press Tab to reach it and use the arrow keys. A bigger dot has a bigger weight. The number after each date is its answer.";

  function draw() {
    var r = RM.attend(q, keys, values), raw = keys.map(function (k) { return RM.dot(q, k); });
    dots.forEach(function (c, i) { c.setAttribute("r", 3 + 22 * Math.sqrt(r.weight[i])); c.style.fill = "var(--w-" + (D.y[i] ? "c3" : "c5") + ")"; });
    WK.clear(shaft);
    if (Math.hypot(q[0], q[1]) > 0.12) RD.arrow(shaft, p.sx(0), p.sy(0), p.sx(q[0]), p.sy(q[1]), { stroke: "c4", width: 3 });
    [hit, grip].forEach(function (e) { e.setAttribute("cx", p.sx(q[0])); e.setAttribute("cy", p.sy(q[1])); });
    grip.setAttribute("aria-valuetext", "nervous " + q[0].toFixed(1) + ", shaken " + q[1].toFixed(1));
    r.weight.forEach(function (w, i) { t.set(i, 2, RD.num(raw[i], 2)); t.set(i, 3, w.toFixed(3)); bars[i].set(w); });
    sums.textContent = "q = (" + RD.num(q[0], 2) + ", " + RD.num(q[1], 2) + ").  Weighted sum of the messages: [" + r.out[0].toFixed(3) + ", " + r.out[1].toFixed(3) + "].";
    var size = Math.hypot(q[0], q[1]), top = r.weight.indexOf(Math.max.apply(null, r.weight));
    say.set(size < 0.05 ? "The question has no direction, so every dot product is 0 and all six days weigh the same. The forecast is the plain count, 50.0%."
      : "The loudest day is " + D.names[top] + ", with a weight of " + WK.fmt.pct(r.weight[top]) + ". The forecast for a big move is " + WK.fmt.pct(r.out[1], 1) + ".");
  }
  draw();
});
