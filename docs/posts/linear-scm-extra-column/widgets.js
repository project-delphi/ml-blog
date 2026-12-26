/* widgets.js -- the two widgets of "One Extra Column Repairs Random Effects".
 * The arithmetic is in series/linear-scm-mixed-effects/widgets/model.js (LS), the drawing
 * parts in draw.js (LD) and the simulated students in data.js (LS_DATA), all beside it.
 */
"use strict";

// ----------------------------------------------- 1. one slope for two comparisons
WK.mount("widget-two-jobs", function (root) {
  var h = WK.h, el = WK.el, cases = {};
  ["A", "B"].forEach(function (k) {
    var d = LS_DATA[k], g = LS.sums(d.score, d.hours, d.school), e = LS.estimates(g), r = LS.slopeAt(g, e.theta);
    cases[k] = { d: d, g: g, e: e, r: r, mx: LS.mean(d.hours), my: LS.mean(d.score) };
  });
  var state = { set: "B", split: false, inside: 1.5, outside: 1.5 };
  // over this range of slopes no miss is larger than 52, the full width of a bar
  var LOW = 1, HIGH = 4.5, FULL = 52;
  var halt = function () {};                     // stops the move that "Smallest miss" started

  var f = WK.frame({ title: "Find one slope for two comparisons",
    note: "The 500 students of the tables. A miss is the extra squared error, on top of what the best slope for that comparison leaves, in units of the students\u2019 own variance \u03c3\u00b2. Random effects adds up these two misses and makes the sum as small as it can." });
  root.appendChild(f.root);
  var world = WK.toggle({ label: "Which students", value: "B", options: [{ value: "A", label: "World A" }, { value: "B", label: "World B" }],
    onchange: function (v) { halt(); state.set = v; build(); draw(); } });
  var mode = WK.toggle({ label: "What the model may use", value: "one", options: [{ value: "one", label: "One slope" }, { value: "two", label: "Two slopes" }],
    onchange: function (v) { halt(); state.split = v === "two"; if (!state.split) { state.outside = state.inside; } show(); draw(); } });
  var fmt = function (v) { return v.toFixed(2) + " points"; };
  var sIn = WK.slider({ label: "slope", min: LOW, max: HIGH, step: 0.01, value: state.inside, fmt: fmt, oninput: function (v) { halt(); state.inside = v; if (!state.split) state.outside = v; draw(); } });
  var sOut = WK.slider({ label: "slope between schools, \u03b2\u2081 + \u03c0", min: LOW, max: HIGH, step: 0.01, value: state.outside, fmt: fmt, oninput: function (v) { halt(); state.outside = v; draw(); } });
  var best = LD.button("Smallest miss", function () {
    var c = cases[state.set], a = [state.inside, state.outside], b = state.split ? [c.e.within, c.r.between] : [c.e.re, c.e.re];
    halt();
    halt = LD.tween(500, function (t) {
      state.inside = a[0] + t * (b[0] - a[0]); state.outside = a[1] + t * (b[1] - a[1]);
      sIn.set(state.inside, true); sOut.set(state.outside, true); draw();
    });
  });
  [world.root, mode.root].forEach(function (e) { f.controls.appendChild(e); });
  var second = el("div", { class: "widget-controls" }, sIn.root, sOut.root, best);
  f.root.insertBefore(second, f.body);
  var left = el("div"), right = el("div");
  f.body.appendChild(LD.columns(left, right, [330, 330, 1]));

  // one bar per comparison, under its own panel
  function meter(token, words) {
    var fill = el("div", { style: { height: "10px", width: "0%", borderRadius: "5px", background: "var(--w-" + token + ")" } });
    var value = el("strong", { style: { fontVariantNumeric: "tabular-nums" } });
    var e = el("div", { style: { padding: "0.2rem 0 0.5rem", fontSize: "0.86rem" } }, el("div", { style: { display: "flex", justifyContent: "space-between" } }, el("span", { text: words }), value),
      el("div", { style: { background: "var(--w-paper)", borderRadius: "5px", marginTop: "0.25rem" } }, fill));
    return { root: e, set: function (v) { fill.style.width = Math.min(100, 100 * v / FULL) + "%"; value.textContent = v.toFixed(1); } };
  }
  var missIn = meter("c6", "miss inside schools"), missOut = meter("c4", "miss between schools");
  var tIn = LD.tile({ label: "\u03b2\u2081, the slope inside schools" }), tPi = LD.tile({ label: "\u03c0, the extra slope of the averages" }), tSum = LD.tile({ label: "the two misses added" });
  [tIn, tPi, tSum].forEach(function (t) { f.stats.appendChild(t.root); t.root.firstChild.style.color = "var(--w-ink)"; });
  var p, q, lineIn, lineOut;

  function build() {
    var c = cases[state.set];
    p = LD.plot({ w: 390, h: 280, x: [-3.6, 3.6], y: [-24, 24], xTicks: [-2, 0, 2], yTicks: [-20, -10, 0, 10, 20], xFmt: function (t) { return LD.num(t, 0); }, yFmt: function (t) { return LD.num(t, 0); },
      xLabel: "hours, from the school\u2019s average", yLabel: "score, from the school\u2019s average", label: "Inside schools: students against their schoolmates" });
    q = LD.plot({ w: 390, h: 280, x: [1, 10.5], y: [28, 76], xTicks: [2, 4, 6, 8, 10], yTicks: [30, 40, 50, 60, 70],
      xLabel: "average hours of a school", yLabel: "average score of a school", label: "Between schools: averages against averages" });
    c.d.hours.forEach(function (x, i) {
      var s = c.g[c.d.school[i]], e = h("circle", { cx: p.sx(x - s.xm), cy: p.sy(c.d.score[i] - s.ym), r: 2 });
      e.style.fill = LD.tint("muted", 0.6); p.marks.appendChild(e);
    });
    c.g.forEach(function (s) { LD.at(LD.diamond(q.marks, { r: 5, ring: 1, opacity: 0.85 }), q.sx(s.xm), q.sy(s.ym)); });
    lineIn = LD.seg(p.marks, { width: 3.4 }); lineOut = LD.seg(q.marks, { width: 3.4 });
    p.over.appendChild(LD.label(p.box.x0 + 8, p.box.y0 + 14, "inside schools", { weight: 700 }));
    q.over.appendChild(LD.label(q.box.x0 + 8, q.box.y0 + 14, "between schools", { weight: 700 }));
    WK.clear(left); left.appendChild(p.svg); left.appendChild(missIn.root);
    WK.clear(right); right.appendChild(q.svg); right.appendChild(missOut.root);
  }

  function show() {
    sOut.root.style.visibility = state.split ? "visible" : "hidden";
    sIn.root.querySelector(".widget-control-head span").textContent = state.split ? "slope inside schools, \u03b2\u2081" : "the one slope, \u03b2\u2081";
    tIn.root.children[1].textContent = state.split ? "\u03b2\u2081, the slope inside schools" : "\u03b2\u2081, the one slope for both";
    sIn.set(state.inside, true); sOut.set(state.outside, true);
  }

  function draw() {
    var c = cases[state.set], a = state.inside, b = state.split ? state.outside : a;
    LD.through(p, lineIn, a, 0, 0, -3.4, 3.4); LD.through(q, lineOut, b, c.mx, c.my, 1.4, 10.2);
    [[lineIn, "c6"], [lineOut, "c4"]].forEach(function (v) {
      v[0].style.stroke = "var(--w-" + (state.split ? v[1] : "c1") + ")";
      v[0].setAttribute("stroke-dasharray", state.split && v[1] === "c4" ? "9 7" : "none");
    });
    var m1 = c.r.inside * Math.pow(a - c.e.within, 2) / c.e.sigma2, m2 = c.r.outside * Math.pow(b - c.r.between, 2) / c.e.sigma2;
    missIn.set(m1); missOut.set(m2);
    tIn.set(a.toFixed(2)); tPi.set(state.split ? LD.num(b - a) : "none"); tSum.set((m1 + m2).toFixed(1));
  }
  build(); show(); draw();
});

// ---------------------------------------------- 2. five hundred surveys, any world
WK.mount("widget-many-surveys", function (root) {
  var h = WK.h, REPEATS = 500, state = { alpha: 0.25, schools: 100, students: 5, seed: 42 };
  var f = WK.frame({ title: "Run 500 surveys of a world you choose",
    note: "The programs of the text, with luck of their own, so the last digits differ from the tables. Fixed effects and Mundlak give the same slope and share a row. Answers beyond the ends of the axis are stacked in the last bar. Schools differ by 4 points and students by 8, as before." });
  root.appendChild(f.root);
  var change = function (k) { return function (v) { state[k] = v; run(); }; };
  // up to 0.35: past it the hours spread faster than the bias of pooled OLS grows
  var alpha = WK.slider({ label: "\u03b1, the arrow from the hidden number to the hours", min: 0, max: 0.35, step: 0.05, value: state.alpha, fmt: function (v) { return v.toFixed(2); }, oninput: change("alpha") });
  var schools = WK.toggle({ label: "Schools in a survey", value: 100, options: [10, 30, 100, 300].map(function (v) { return { value: v, label: String(v) }; }), onchange: change("schools") });
  var students = WK.toggle({ label: "Students per school", value: 5, options: [2, 5, 20].map(function (v) { return { value: v, label: String(v) }; }), onchange: change("students") });
  [alpha.root, schools.root, students.root].forEach(function (e) { f.controls.appendChild(e); });
  schools.root.style.flex = students.root.style.flex = "0 1 auto";
  f.controls.appendChild(LD.button("New luck", function () { state.seed += 1; run(); }));

  var ROWS = [{ k: "pooled", name: "Pooled OLS", token: "c3" }, { k: "re", name: "Random effects", token: "c1" }, { k: "fe", name: "Fixed effects, Mundlak", token: "c6" }];
  var lo = 0, hi = 5, BINS = 75, W = 720, rowH = 78, top = 8;
  var p = LD.plot({ w: W, h: top + 3 * rowH + 44, x: [lo, hi], y: [0, 1], pad: { l: 168, r: 16, t: top, b: 44 }, yTicks: [], xTicks: [0, 1, 2, 3, 4, 5],
    xLabel: "estimated points per hour", label: "What three estimators answer in 500 surveys" });
  f.body.appendChild(LD.key([{ mark: "dash", token: "ink", label: "the true effect, 2" }, { mark: "line", token: "ink", label: "the average answer" }]));
  f.body.appendChild(p.svg);
  ROWS.forEach(function (r, i) {
    r.base = top + (i + 1) * rowH - 6;
    p.svg.appendChild(LD.text(p.box.x0 - 12, r.base - 14, r.name, { anchor: "end", weight: 600, size: 13 }));
    p.marks.appendChild(h("line", { x1: p.box.x0, x2: p.box.x1, y1: r.base, y2: r.base, stroke: "rule", "stroke-width": 1 }));
    r.path = h("path", { fill: r.token, opacity: 0.8 }); p.marks.appendChild(r.path);
  });
  LD.place(LD.seg(p.marks, { stroke: "ink", width: 1.6, dash: "6 6" }), p.sx(2), p.box.y0, p.sx(2), p.box.y1);
  ROWS.forEach(function (r) {
    r.tick = LD.seg(p.marks, { stroke: "ink", width: 3.6 });
    r.tile = LD.tile({ token: r.token, label: "typical miss, " + r.name.replace("Pooled", "pooled").replace("Random", "random").replace("Fixed", "fixed"), hint: " " });
    f.stats.appendChild(r.tile.root);
  });

  function run() {
    var all = LS.surveys({ alpha: state.alpha, schools: state.schools, students: state.students, repeats: REPEATS, seed: state.seed });
    var counts = ROWS.map(function (r) {
      var c = new Array(BINS).fill(0);
      all[r.k].forEach(function (a) { c[Math.max(0, Math.min(BINS - 1, Math.floor((a - lo) / (hi - lo) * BINS)))] += 1; });
      return c;
    });
    var scores = ROWS.map(function (r) { return LS.score(all[r.k], 2); });
    var least = scores.reduce(function (b, s, i) { return s.miss < scores[b].miss ? i : b; }, 0);
    ROWS.forEach(function (r, i) {
      // every row holds 500 answers; its tallest bar fills the row, so width shows the spread
      var tall = Math.max.apply(null, counts[i]), d = "M" + p.sx(lo) + "," + r.base;
      counts[i].forEach(function (c, b) {
        var y = r.base - c / tall * (rowH - 18);
        d += "V" + y + "H" + p.sx(lo + (b + 1) * (hi - lo) / BINS);
      });
      r.path.setAttribute("d", d + "V" + r.base + "Z");
      LD.place(r.tick, p.sx(scores[i].mean), r.base + 3, p.sx(scores[i].mean), r.base - 13);
      r.tile.set(scores[i].miss.toFixed(2) + (i === least ? "  smallest" : ""));
      r.tile.root.lastChild.textContent = "bias " + LD.signed(scores[i].bias) + ", spread " + scores[i].spread.toFixed(2);
    });
  }
  run();
});
