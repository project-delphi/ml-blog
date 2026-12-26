/* widgets.js -- the widget of "A Random Effect Is a Hidden Parent".
 * The arithmetic is in series/linear-scm-mixed-effects/widgets/model.js (LS), the drawing
 * parts in draw.js (LD) and the real students in data.js (LS_DATA), all beside it.
 *
 * Twelve simulated schools with eight students each. Their luck is balanced, so the slope
 * inside schools is 2.00, and worlds A and B show the slopes that the program implies. The
 * reader's drag sets a school's hidden number u0.
 */
"use strict";

WK.mount("widget-hidden-parent", function (root) {
  var J = 12, n = 8, h = WK.h, el = WK.el, BETA = 2;

  // ---- the twelve schools: fixed luck, with the hidden numbers left open
  var bySchool = LS.balanced(J, 2, 11);
  var policy = bySchool[1], startU = bySchool[0].map(function (z) { return 4 * z; });
  var school = [], luck = LS.balanced(J * n, 2, 4), i;
  for (i = 0; i < J * n; i++) school.push(Math.floor(i / n));
  /** Distances from the school's own average, scaled back to variance 1. */
  function centred(v, against) {
    var g = LS.sums(v, v, school), w = v.map(function (x, k) { return x - g[school[k]].xm; });
    if (against) { var s = LS.dot(w, against) / LS.dot(against, against); w = w.map(function (x, k) { return x - s * against[k]; }); }
    var size = Math.sqrt(LS.dot(w, w) / w.length);
    return w.map(function (x) { return x / size; });
  }
  var ownHours = centred(luck[0]), ownScore = centred(luck[1], ownHours).map(function (z) { return 8 * z; });

  var state = { world: "A", alpha: 0, u: startU.slice() };
  var HOURS = [0, 11.5], SCORES = [22, 82];   // the axes of the simulated worlds
  /** The hidden number that school j shows: the one the reader set, held back where it
   *  would take the school's diamond off the chart, out of the mouse's reach. */
  function hidden(j) {
    var u = Math.max(-24, Math.min(24, state.u[j]));
    function hold(base, rate, axis, edge) {      // keeps base + rate * u on the axis
      if (Math.abs(rate) < 1e-9) return;
      var a = (axis[0] + edge - base) / rate, b = (axis[1] - edge - base) / rate;
      u = Math.max(Math.min(a, b), Math.min(Math.max(a, b), u));
    }
    hold(6 + policy[j], state.alpha, HOURS, 0.3);
    hold(40 + BETA * (6 + policy[j]), 1 + BETA * state.alpha, SCORES, 2);
    return u;
  }
  function students() {
    if (state.world === "real") {
      var d = LS_DATA.nels;
      return { x: d.hours, y: d.score, school: d.school };
    }
    var u = state.u.map(function (_, j) { return hidden(j); });
    var x = school.map(function (j, k) { return 6 + state.alpha * u[j] + policy[j] + ownHours[k]; });
    var y = school.map(function (j, k) { return 40 + BETA * x[k] + u[j] + ownScore[k]; });
    return { x: x, y: y, school: school };
  }

  var f = WK.frame({ title: "Move the schools, watch the slopes",
    note: "The simulated worlds have twelve schools with eight students each. Their luck is balanced, so the slope inside schools comes out at the true 2. The real students are spread a little sideways, because the survey recorded their hours in bands." });
  root.appendChild(f.root);
  var worlds = WK.toggle({ label: "Which schools", value: "A", options: [
    { value: "A", label: "World A" }, { value: "B", label: "World B" }, { value: "flip", label: "Flipped" }, { value: "real", label: "Real students" }],
    onchange: function (w) { choose(w); } });
  // up to World B's 0.25: past it the hours spread faster than the bias grows, and the slopes turn back
  var arrow = WK.slider({ label: "\u03b1, hours that one point of u\u2080 adds", min: -0.2, max: 0.25, step: 0.05, value: 0,
    fmt: function (v) { return state.world === "real" ? "unknown" : LD.num(v); },
    oninput: function (v) { state.alpha = v; worlds.set("own", true); draw(); } });
  f.controls.appendChild(worlds.root); f.controls.appendChild(arrow.root);
  worlds.root.style.flex = "2 1 330px";

  var graph = LD.graph({ w: 230, h: 200, label: "The hidden school number points at the score, and at the hours unless alpha is 0",
    nodes: { U: { x: 115, y: 50, name: "u\u2080", words: "hidden, one per school", above: true, hidden: true },
      X: { x: 38, y: 148, name: "X", words: "study hours" }, Y: { x: 192, y: 148, name: "Y", words: "score" } },
    arrows: [{ from: "U", to: "X", token: "c3" }, { from: "U", to: "Y", side: -1 }, { from: "X", to: "Y", label: "2" }] });
  var hint = el("p", { style: { fontSize: "0.84rem", color: "var(--w-muted)", margin: "0.3rem 0 0", textAlign: "center" } });
  var stage = el("div");
  f.body.appendChild(LD.key([{ mark: "diamond", token: "c4", label: "a school\u2019s average" },
    { mark: "line", token: "c6", label: "inside each school" }, { mark: "dash", token: "c4", label: "between schools" },
    { mark: "line", token: "c3", label: "pooled" }]));
  f.body.appendChild(LD.columns(el("div", {}, graph.svg, hint), stage, [210, 440, 2.6]));

  var tPooled = LD.tile({ token: "c3", label: "pooled slope" }), tInside = LD.tile({ token: "c6", label: "slope inside schools" }),
    tBetween = LD.tile({ token: "c4", label: "slope between schools" });
  [tPooled, tInside, tBetween].forEach(function (t) { f.stats.appendChild(t.root); });

  var p, dots, dashes, diamonds, pooledLine, betweenLine;

  /** Axes and marks for the simulated schools or for the real ones. */
  function build() {
    var real = state.world === "real", d = students(), count = Math.max.apply(null, d.school) + 1;
    p = LD.plot(real ?
      { w: 520, h: 370, x: [-0.4, 10.4], y: [27, 78], xTicks: [0, 2, 4, 6, 8, 10], yTicks: [30, 40, 50, 60, 70], xLabel: "hours of maths homework a week", yLabel: "maths score", label: "Real students: homework against score" } :
      { w: 520, h: 370, x: HOURS, y: SCORES, xTicks: [2, 4, 6, 8, 10], yTicks: [30, 40, 50, 60, 70, 80], xLabel: "study hours", yLabel: "score", label: "Twelve simulated schools: study hours against score", live: true });
    WK.clear(stage); stage.appendChild(p.svg);
    var shake = LS.rng(3);
    dots = d.x.map(function () {
      var c = h("circle", { r: real ? 2.3 : 2.8 });
      c.style.fill = LD.tint("muted", 0.62); c.style.pointerEvents = "none"; c.shake = real ? 0.3 * (shake() - 0.5) : 0;
      p.marks.appendChild(c);
      return c;
    });
    dashes = []; diamonds = [];
    var j;
    for (j = 0; j < count; j++) dashes.push(LD.seg(p.marks, { stroke: "c6", width: real ? 2 : 2.4 }));
    betweenLine = LD.seg(p.marks, { stroke: "c4", width: 2.6, dash: "8 6" });
    pooledLine = LD.seg(p.marks, { stroke: "c3", width: 3 });
    for (j = 0; j < count; j++) diamonds.push(handle(j, !real));
  }

  /** Gives school j the hidden number u, as far as the chart lets its diamond go. */
  function set(j, u) { state.u[j] = u; state.u[j] = hidden(j); worlds.set("own", true); draw(); }

  /** The school whose diamond is nearest to a point of the chart. */
  function nearest(x, y) {
    var far = diamonds.map(function (d) { return Math.hypot(d.x - x, d.y - y); });
    return far.indexOf(Math.min.apply(null, far));
  }

  /** A school's diamond. With `live`, a drag up or down sets the school's hidden number. */
  function handle(j, live) {
    var g = h("g"), grip = null;
    if (live) {
      grip = h("circle", { r: 15, fill: "transparent", tabindex: 0, role: "slider",
        "aria-label": "Hidden number of school " + (j + 1), "aria-valuemin": -24, "aria-valuemax": 24 });
      g.appendChild(grip);
    }
    var mark = LD.diamond(g, { r: live ? 8 : 5.5, ring: 2 });
    mark.style.pointerEvents = "none";
    p.over.appendChild(g);
    if (live) {
      var held = j;      // where schools stand close, this grip also covers a neighbour's diamond
      WK.drag(grip, p.svg, {
        start: function (x, y) { held = nearest(x, y); },
        // the average score of a school is 40 + 2 (6 + alpha u + policy) + u
        move: function (x, y) {
          set(held, (p.sy.invert(y) - 40 - BETA * (6 + policy[held])) / (1 + BETA * state.alpha));
        }
      });
      grip.addEventListener("keydown", function (ev) {
        var step = { ArrowUp: 1, ArrowRight: 1, ArrowDown: -1, ArrowLeft: -1 }[ev.key];
        if (step) { ev.preventDefault(); set(j, hidden(j) + step); }
      });
      grip.style.cursor = "ns-resize";
    }
    return { g: g, grip: grip };
  }

  function choose(world) {
    var was = state.world;
    state.world = world;
    if (world === "A" || world === "B") { state.alpha = world === "B" ? 0.25 : 0; state.u = startU.slice(); }
    // a negative arrow, and hidden numbers with a spread of 8.66 instead of 4: the pooled slope is 2 - 3
    if (world === "flip") { state.alpha = -0.2; state.u = startU.map(function (u) { return u * Math.sqrt(75) / 4; }); }
    arrow.input.disabled = world === "real"; arrow.root.style.opacity = world === "real" ? 0.4 : 1;
    arrow.set(state.alpha, true);
    if (!p || (was === "real") !== (world === "real")) build();
    draw();
  }

  function draw() {
    var real = state.world === "real", d = students(), g = LS.sums(d.y, d.x, d.school), e = LS.estimates(g);
    dots.forEach(function (c, k) { c.setAttribute("cx", p.sx(d.x[k] + c.shake)); c.setAttribute("cy", p.sy(d.y[k])); });
    var lo = [], hi = [];
    d.x.forEach(function (x, k) { var j = d.school[k]; lo[j] = lo[j] === undefined ? x : Math.min(lo[j], x); hi[j] = hi[j] === undefined ? x : Math.max(hi[j], x); });
    g.forEach(function (s, j) {
      LD.through(p, dashes[j], e.within, s.xm, s.ym, lo[j], hi[j]);
      var mark = diamonds[j];
      mark.x = p.sx(s.xm); mark.y = p.sy(s.ym);
      LD.at(mark.g, mark.x, mark.y);
      if (mark.grip) mark.grip.setAttribute("aria-valuenow", hidden(j).toFixed(1));
    });
    var mx = LS.mean(d.x), my = LS.mean(d.y), xs = g.map(function (s) { return s.xm; });
    var left = Math.min.apply(null, lo), right = Math.max.apply(null, hi);
    LD.through(p, pooledLine, e.pooled, mx, my, left, right);
    LD.through(p, betweenLine, e.between, mx, my, Math.min.apply(null, xs) - 0.25, Math.max.apply(null, xs) + 0.25);
    tPooled.set(LD.num(e.pooled)); tInside.set(LD.num(e.within)); tBetween.set(LD.num(e.between));
    graph["U>X"].say(real ? "?" : "\u03b1 = " + LD.num(state.alpha));
    graph["U>X"].show(real || Math.abs(state.alpha) > 0.001);
    graph["U>X"].width(real ? 2.2 : 1.8 + 7 * Math.abs(state.alpha));
    graph["X>Y"].say(real ? "?" : "2");
    hint.textContent = real ? "Nobody can see u\u2080, so nobody can see this arrow." : "Drag a diamond up or down.";
  }

  choose("A");
});
