/* widgets.js -- the price of being wrong and the two knobs of "Two Knobs Learn Bayes' Rule".
 * All live arithmetic: RM.expectedLoss for the first, RM.play and RM.twoRates for the second.
 */
"use strict";

// ---------------------------------------------------------------------------
// 1. One forecast, two possible answers, and the average over many days.
WK.mount("widget-score", function (root) {
  var el = WK.el, h = WK.h, state = { q: 0.2, p: 0.625 };
  var frame = WK.frame({ title: "The price of a forecast", badge: "live arithmetic" });
  root.appendChild(frame.root);
  var ask = RD.guess({ ask: "On days like these, a big move comes 62.5% of the time. Which forecast has the lowest average loss?",
    options: [{ value: 0.5, label: "50%, to be safe" }, { value: 0.625, label: "62.5%" }, { value: 1, label: "100%, the likelier side" }],
    onpick: function (v) { state.p = 0.625; p.set(62.5, true); draw(); ask.say(v === 0.625 ? "Yes. Slide the forecast to either side and the average goes up."
      : v === 0.5 ? "It is close: 50% costs 0.693 on average, and 62.5% costs 0.662. Slide the forecast to see the lowest point."
      : "On the 37.5% of days without a big move, 100% has a loss without limit. Slide the forecast to the right and watch."); } });
  frame.body.appendChild(ask.root);
  var q = WK.slider({ label: "Your forecast, q", min: 1, max: 99, step: 0.5, value: 20, fmt: function (v) { return v + "%"; }, oninput: function (v) { state.q = v / 100; draw(); } });
  var p = WK.slider({ label: "How often a big move really comes, p", min: 5, max: 95, step: 0.5, value: 62.5, fmt: function (v) { return v + "%"; }, oninput: function (v) { state.p = v / 100; draw(); } });
  var nudge = RD.button("Take one step", function () {
    var slope = state.q - state.p, z = RM.logit(state.q) - 2 * slope;
    state.q = Math.max(0.01, Math.min(0.99, RM.sigmoid(z))); RD.place(q, 100 * state.q, WK.fmt.pct(state.q, 1)); draw();
    say.set("The slope was " + RD.num(slope, 3) + ", so the step went " + (Math.abs(slope) < 0.0005 ? "nowhere" : slope < 0 ? "up" : "down") + ". The forecast is now " + WK.fmt.pct(state.q, 1) + ".");
  });
  var reset = RD.button("Start again", function () { state = { q: 0.2, p: 0.625 }; q.set(20, true); p.set(62.5, true); ask.reset(); draw(); });
  frame.controls.appendChild(q.root); frame.controls.appendChild(p.root);
  frame.controls.appendChild(el("div", { class: "rm-wide rm-buttons" }, nudge, reset));

  frame.body.appendChild(RD.key([{ mark: "line", token: "c3", label: "loss if a big move comes" }, { mark: "line", token: "c5", label: "loss if it does not" },
    { mark: "line", token: "c1", label: "average loss" }, { mark: "dash", token: "c6", label: "the true rate p" }]));
  var plot = RD.plot({ w: 720, h: 250, x: [0, 1], y: [0, 3], xFmt: function (v) { return WK.fmt.pct(v); }, xLabel: "forecast q", yLabel: "loss", label: "Loss against forecast" });
  function path(token, width) { var e = h("path", { fill: "none", stroke: token, "stroke-width": width }); plot.marks.appendChild(e); return e; }
  var lines = [path("c3", 1.8), path("c5", 1.8), path("c1", 3)];
  var truth = RD.seg(plot.marks, 0, plot.box.y0, 0, plot.box.y1, { stroke: "c6", dash: "6 5" }), dot = h("circle", { r: 7, fill: "c1", stroke: "surface", "stroke-width": 2 });
  plot.over.appendChild(dot); frame.body.appendChild(plot.svg);
  var say = RD.say(); frame.body.appendChild(say.root);
  var tiles = [RD.tile({ token: "c3", label: "loss if a big move comes" }), RD.tile({ token: "c5", label: "loss if it does not" }),
    RD.tile({ token: "c1", label: "average loss" }), RD.tile({ label: "slope, q − p" })];
  tiles.forEach(function (t) { frame.stats.appendChild(t.root); });
  function curve(f) { var pts = [], i; for (i = 1; i < 400; i++) pts.push([i / 400, Math.min(4, f(i / 400))]); return RD.curve(plot, pts); }
  lines[0].setAttribute("d", curve(function (x) { return RM.logLoss(x, 1); }));
  lines[1].setAttribute("d", curve(function (x) { return RM.logLoss(x, 0); }));
  function draw() {
    var avg = RM.expectedLoss(state.q, state.p), s = RD.num(state.p, 3) + " × " + WK.fmt.num(RM.logLoss(state.q, 1), 3) + " + " + RD.num(1 - state.p, 3) + " × " + WK.fmt.num(RM.logLoss(state.q, 0), 3) + " = " + WK.fmt.num(avg, 3);
    lines[2].setAttribute("d", curve(function (x) { return RM.expectedLoss(x, state.p); }));
    truth.setAttribute("x1", plot.sx(state.p)); truth.setAttribute("x2", plot.sx(state.p));
    dot.setAttribute("cx", plot.sx(state.q)); dot.setAttribute("cy", plot.sy(Math.min(3, avg)));
    tiles[0].set(WK.fmt.num(RM.logLoss(state.q, 1), 3)); tiles[1].set(WK.fmt.num(RM.logLoss(state.q, 0), 3)); tiles[2].set(WK.fmt.num(avg, 3)); tiles[3].set(RD.num(state.q - state.p, 3));
    say.set("Average: " + s + ". " + (Math.abs(state.q - state.p) < 0.0026 ? "This is the lowest point: the forecast equals the true rate." : "The forecast is too " + (state.q < state.p ? "low" : "high") + "."));
  }
  draw();
});

// ---------------------------------------------------------------------------
// 2. Twenty thousand rounds, two knobs, and no formula.
WK.mount("widget-knobs", function (root) {
  var el = WK.el, h = WK.h, N = 20000, seed = 1, state = { wild: 0.5, at: 0 }, rounds;
  function start() { rounds = RM.play(seed, N, state.wild); state.at = 0; }
  start();
  var frame = WK.frame({ title: "Two knobs and a practice world", badge: "live arithmetic" });
  root.appendChild(frame.root);
  function more(n) { return function () { state.at = Math.min(N, state.at + n); draw(); }; }
  var plays = [RD.button("Play 1 round", more(1), true), RD.button("Play 100", more(100)), RD.button("Play 5,000", more(5000))];
  var other = RD.button("Other random markets", function () { var at = state.at; seed += 1; start(); state.at = at; draw(); });
  var reset = RD.button("Start again", function () { seed = 1; state.wild = 0.5; wild.set(0.5, true); start(); draw(); });
  var wild = WK.toggle({ label: "The practice world", value: 0.5, options: [{ value: 0.5, label: "half of the markets are wild" }, { value: 0.1, label: "one in ten is wild" }],
    onchange: function (v) { var at = state.at; state.wild = v; start(); state.at = at; draw(); } });
  wild.root.classList.add("rm-wider");
  frame.controls.appendChild(el("div", { class: "rm-wide rm-buttons" }, plays, other, reset));
  frame.controls.appendChild(wild.root);

  var last = RD.table({ head: ["Round", "Day shown", "Forecast", "Day hidden", "Loss", "Slope, q − y", "Market"], rows: 1, label: "The last round" });
  frame.body.appendChild(last.root);
  frame.body.appendChild(RD.key([{ mark: "line", token: "c3", label: "knob 1: after a big move" }, { mark: "line", token: "c5", label: "knob 2: after a quiet day" }, { mark: "dash", token: "c6", label: "Bayes' rule" }]));
  var X = function (i) { return Math.log10(i + 1); };
  var p = RD.plot({ w: 720, h: 260, x: [0, X(N)], y: [0, 1], xTicks: [0, 10, 100, 1000, 10000].map(X), xFmt: function (t) { return RD.count(Math.pow(10, t) - 1); },
    yFmt: function (v) { return WK.fmt.pct(v); }, xLabel: "rounds played", yLabel: "forecast", label: "What the two knobs say as the rounds go by" });
  var exact = [0, 1].map(function () { return RD.seg(p.marks, p.box.x0, 0, p.box.x1, 0, { stroke: "c6", dash: "7 5" }); });
  var paths = ["c3", "c5"].map(function (c) { var e = h("path", { fill: "none", stroke: c, "stroke-width": 2.4 }); p.marks.appendChild(e); return e; });
  var dots = ["c3", "c5"].map(function (c) { var e = h("circle", { r: 6, fill: c, stroke: "surface", "stroke-width": 2 }); p.over.appendChild(e); return e; });
  frame.body.appendChild(p.svg);
  var say = RD.say(); frame.body.appendChild(say.root);
  var tiles = [RD.tile({ label: "rounds played" }), RD.tile({ token: "c3", label: "after a big move" }), RD.tile({ token: "c5", label: "after a quiet day" }), RD.tile({ token: "c6", label: "Bayes' rule says" })];
  tiles.forEach(function (t) { frame.stats.appendChild(t.root); });
  frame.note.textContent = "The market is uncovered here for you. The knobs never see it: they see the day shown, and the slope from the day hidden.";
  function word(v) { return v ? "big move" : "quiet"; }
  function draw() {
    var best = RM.twoRates(state.wild), n = state.at, r = n ? rounds[n - 1] : null, now = r ? [r[4], r[5]] : [0.5, 0.5], i;
    [0, 1].forEach(function (k) {
      var pts = [[0, 0.5]];
      for (i = 1; i <= n; i = i < 200 ? i + 1 : Math.ceil(i * 1.01)) pts.push([X(i), rounds[i - 1][4 + k]]);
      if (n) pts.push([X(n), now[k]]);
      paths[k].setAttribute("d", RD.curve(p, pts));
      dots[k].setAttribute("cx", p.sx(X(n))); dots[k].setAttribute("cy", p.sy(now[k]));
      exact[k].setAttribute("y1", p.sy(best[k])); exact[k].setAttribute("y2", p.sy(best[k]));
    });
    (r ? [RD.count(n), word(r[1]), WK.fmt.pct(r[3], 1), word(r[2]), WK.fmt.num(RM.logLoss(r[3], r[2]), 3), RD.num(r[3] - r[2], 3), r[0] ? "wild" : "calm"] : ["0", "–", "–", "–", "–", "–", "–"])
      .forEach(function (v, c) { last.set(0, c, v); });
    plays.forEach(function (b) { b.disabled = n >= N; });
    tiles[0].set(RD.count(n)); tiles[1].set(WK.fmt.pct(now[0], 1)); tiles[2].set(WK.fmt.pct(now[1], 1)); tiles[3].set(WK.fmt.pct(best[0], 1) + ", " + WK.fmt.pct(best[1], 1));
    say.set(!r ? "Both knobs say 50%. Play a round." : n < 200 ? "The day shown was " + (r[1] ? "a big move, so knob 1" : "quiet, so knob 2") + " made the forecast. Then the hidden day was uncovered: " + word(r[2]) + ". That knob moved " + (r[2] ? "up" : "down") + ", and the other one stayed."
      : "After " + RD.count(n) + " rounds the knobs are " + WK.fmt.num(100 * Math.abs(now[0] - best[0]), 1) + " and " + WK.fmt.num(100 * Math.abs(now[1] - best[1]), 1) + " points away from Bayes' rule. Nobody showed it to them.");
  }
  draw();
});
