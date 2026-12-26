/* widgets.js -- the widget of "One Dial Runs from Pooled OLS to Fixed Effects".
 * The arithmetic is in series/linear-scm-mixed-effects/widgets/model.js (LS), the drawing
 * parts in draw.js (LD) and the students in data.js (LS_DATA), all beside it. The students
 * are the ones the post's Python works on, so the slopes agree with its tables.
 */
"use strict";

WK.mount("widget-one-dial", function (root) {
  var h = WK.h, el = WK.el;
  var state = { set: "B", theta: 0, own: false };
  var cases = {};
  ["A", "B", "nels"].forEach(function (k) {
    var d = LS_DATA[k], g = LS.sums(d.score, d.hours, d.school), e = LS.estimates(g), curve = [];
    for (var t = 0; t <= 100; t++) curve.push(LS.slopeAt(g, t / 100).slope);
    cases[k] = { d: d, g: g, e: e, curve: curve, mx: LS.mean(d.hours), my: LS.mean(d.score),
      lo: Math.min.apply(null, e.theta), hi: Math.max.apply(null, e.theta) };
  });

  var f = WK.frame({ title: "Turn the dial from pooled OLS to fixed effects",
    note: "The same students as in the tables. Each student moves toward the common centre by the share \u03b8 of the distance between their school\u2019s average and that centre. That changes the slope as taking the share \u03b8 off does: exactly with one \u03b8 for every school, and very nearly when random effects gives each real school its own." });
  root.appendChild(f.root);
  var pick = WK.toggle({ label: "Which students", value: state.set, options: [
    { value: "A", label: "World A" }, { value: "B", label: "World B" }, { value: "nels", label: "Real students" }],
    onchange: function (v) { state.set = v; build(); if (state.own) ownSetting(); else draw(); } });
  /** Real schools of different sizes get a setting each, so there the dial shows a range. */
  function range() { var c = cases[state.set]; return state.own && c.hi - c.lo > 0.01; }
  function settings(c) { return c.hi - c.lo < 0.01 ? c.lo.toFixed(2) : c.lo.toFixed(2) + " to " + c.hi.toFixed(2); }
  var slide = WK.slider({ label: "the share \u03b8", min: 0, max: 1, step: 0.01, value: 0,
    fmt: function (v) { return range() ? settings(cases[state.set]) : v.toFixed(2); },
    oninput: function (v) { state.theta = v; state.own = false; slide.set(v, true); draw(); } });
  slide.root.querySelector(".widget-control-value").style.whiteSpace = "nowrap";
  function ownSetting() {
    var c = cases[state.set];
    state.own = true; state.theta = (c.lo + c.hi) / 2; slide.set(state.theta, true); draw();
  }
  var auto = LD.button("Random effects\u2019 setting", ownSetting);
  [pick.root, slide.root, auto].forEach(function (e) { f.controls.appendChild(e); });
  pick.root.style.flex = "0 0 auto";
  var key = LD.key([{ mark: "dot", token: "muted", label: "a student" }, { mark: "diamond", token: "c4", label: "a school\u2019s average" },
    { mark: "line", token: "c1", label: "the slope at this setting" }, { mark: "dash", token: "ink", label: "the true effect" }]);
  f.body.appendChild(key);
  var stage = el("div"), dialStage = el("div");
  f.body.appendChild(LD.columns(stage, dialStage, [330, 330, 1]));

  var tSlope = LD.tile({ token: "c1", label: "points per extra hour, at this setting" }),
    tShare = LD.tile({ token: "c4", label: "share of the answer that comes from comparing schools" }),
    tAsk = LD.tile({ label: "the setting that random effects picks" });
  [tSlope, tShare, tAsk].forEach(function (t) { f.stats.appendChild(t.root); });
  tAsk.root.firstChild.style.color = "var(--w-ink)";

  var p, q, dots, diamonds, fit, knob, reading;

  function build() {
    var c = cases[state.set], real = state.set === "nels";
    key.lastChild.style.display = real ? "none" : "inline-flex";   // nobody knows it for real students
    p = LD.plot(real ?
      { w: 390, h: 330, x: [-1.6, 10.4], y: [26, 78], xTicks: [0, 2, 4, 6, 8, 10], yTicks: [30, 40, 50, 60, 70], xLabel: "hours, after the move", yLabel: "score, after the move", label: "Students after the share theta is taken off" } :
      { w: 390, h: 330, x: [0, 11], y: [18, 82], xTicks: [2, 4, 6, 8, 10], yTicks: [20, 30, 40, 50, 60, 70, 80], xLabel: "hours, after the move", yLabel: "score, after the move", label: "Students after the share theta is taken off" });
    WK.clear(stage); stage.appendChild(p.svg);
    dots = c.d.hours.map(function () {
      var e = h("circle", { r: 2 }); e.style.fill = LD.tint("muted", 0.55); p.marks.appendChild(e); return e;
    });
    diamonds = c.g.map(function () { return LD.diamond(p.marks, { r: 4.5, ring: 1 }); });
    fit = LD.seg(p.marks, { stroke: "c1", width: 3.2 });

    q = LD.plot({ w: 390, h: 330, x: [0, 1], y: [1.5, 3.4], xTicks: [0, 0.25, 0.5, 0.75, 1], yTicks: [1.5, 2, 2.5, 3], yFmt: function (t) { return t.toFixed(1); },
      xLabel: "\u03b8, the share taken off", yLabel: "points per extra hour", label: "The slope at every setting of the dial", pad: { l: 50, r: 22 } });
    WK.clear(dialStage); dialStage.appendChild(q.svg);
    if (!real) LD.place(LD.seg(q.marks, { stroke: "ink", width: 1.6, dash: "6 6" }), q.sx(0), q.sy(2), q.sx(1), q.sy(2));
    var path = c.curve.map(function (s, t) { return (t ? "L" : "M") + q.sx(t / 100) + "," + q.sy(s); }).join("");
    q.over.appendChild(h("path", { d: path, fill: "none", stroke: "c1", "stroke-width": 2.6, opacity: 0.55 }));
    q.over.appendChild(h("circle", { cx: q.sx(0), cy: q.sy(c.e.pooled), r: 5.5, fill: "c3" }));
    q.over.appendChild(LD.label(q.sx(0) + 11, q.sy(c.e.pooled) - 9, "pooled OLS " + c.e.pooled.toFixed(2), { weight: 600 }));
    q.over.appendChild(h("circle", { cx: q.sx(1), cy: q.sy(c.e.within), r: 5.5, fill: "c6" }));
    q.over.appendChild(LD.label(q.sx(1) + 6, q.sy(c.e.within) + 22, "fixed effects " + c.e.within.toFixed(2), { anchor: "end", weight: 600 }));
    // random effects: one setting for equal schools, a range of settings for unequal ones
    var bar = LD.seg(q.over, { stroke: "c1", width: 7 });
    LD.place(bar, q.sx(c.lo) - (c.hi - c.lo < 0.01 ? 0.1 : 0), q.sy(c.e.re), q.sx(c.hi) + (c.hi - c.lo < 0.01 ? 0.1 : 0), q.sy(c.e.re));
    q.over.appendChild(LD.label(q.sx((c.lo + c.hi) / 2) + (real ? 30 : 6), q.sy(c.e.re) - (real ? 32 : 13), "random effects " + c.e.re.toFixed(2), { weight: 600, anchor: real ? "middle" : "start" }));
    reading = LD.seg(q.over, { stroke: "c1", width: 1.4, dash: "3 4" });
    knob = h("circle", { r: 7, fill: "surface", stroke: "c1", "stroke-width": 3 }); q.over.appendChild(knob);
  }

  function draw() {
    var c = cases[state.set], theta = state.own ? c.e.theta : state.theta;
    var share = function (j) { return state.own ? theta[j] : theta; };
    // the point that stays put: with a share per school, the centre that the fit itself uses
    var r = LS.slopeAt(c.g, theta), mx = state.own ? r.mx : c.mx, my = state.own ? r.my : c.my;
    c.d.hours.forEach(function (x, i) {
      var j = c.d.school[i], s = c.g[j];
      dots[i].setAttribute("cx", p.sx(x - share(j) * (s.xm - mx))); dots[i].setAttribute("cy", p.sy(c.d.score[i] - share(j) * (s.ym - my)));
    });
    c.g.forEach(function (s, j) { LD.at(diamonds[j], p.sx(s.xm - share(j) * (s.xm - mx)), p.sy(s.ym - share(j) * (s.ym - my))); });
    LD.through(p, fit, r.slope, mx, my, p.sx.domain[0] + 0.4, p.sx.domain[1] - 0.4);
    knob.setAttribute("cx", q.sx(state.theta)); knob.setAttribute("cy", q.sy(r.slope));
    LD.place(reading, q.sx(state.theta), q.box.y1, q.sx(state.theta), q.sy(r.slope) + 7);
    knob.style.display = reading.style.display = range() ? "none" : "";   // the bar marks a range
    tSlope.set(r.slope.toFixed(2)); tShare.set(WK.fmt.pct(r.share)); tAsk.set(settings(c));
  }
  build(); draw();
});
