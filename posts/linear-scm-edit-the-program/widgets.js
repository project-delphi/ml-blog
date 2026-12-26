/* widgets.js -- the two widgets of "A Causal Model Is a Program You Can Edit".
 * The arithmetic is in series/linear-scm-mixed-effects/widgets/model.js (LS) and the
 * drawing parts in draw.js beside it (LD). The simulated students' luck is balanced, so a
 * fitted slope comes out at the value the formula gives.
 */
"use strict";

// ------------------------------------- 1. watch the students, or overwrite line 2
WK.mount("widget-edit-line-2", function (root) {
  var N = 800, el = WK.el, h = WK.h;
  var luck = LS.balanced(N, 3, 42), E = luck[0];
  var X = E.map(function (e, i) { return 6 + e + luck[1][i]; });
  var shake = (function () { var r = LS.rng(7); return E.map(function () { return 0.26 * (r() - 0.5); }); })();
  function score(i, x) { return 40 + 2 * x + 3 * E[i] + 4 * luck[2][i]; }
  var seen = X.map(function (x, i) { return score(i, x); });
  var naive = LS.line(seen, X);

  var state = { mode: "watch", x: 6 }, trail = { watch: {}, set: {} }, stop = null;

  /** The students a setting speaks about, with their average score and parents. */
  function group(mode, x) {
    var n = 0, y = 0, e = 0, i;
    for (i = 0; i < N; i++) {
      if (mode === "watch" && Math.abs(X[i] - x) > 0.5) continue;
      n += 1; e += E[i]; y += mode === "watch" ? seen[i] : score(i, x);
    }
    return { n: n, score: y / n, parents: e / n };
  }

  var f = WK.frame({ title: "Watch the students, or overwrite line 2",
    note: "800 simulated students from the three-line program. The stronger the dot's colour, the more education the parents have. When every student is set to the same hours, the dots are spread a little sideways so that you can see them." });
  root.appendChild(f.root);

  var mode = WK.toggle({ label: "What we do", value: "watch", options: [
    { value: "watch", label: "Watch" }, { value: "set", label: "Set the hours: do(X = x)" }],
    onchange: function (v) { state.mode = v; draw(450); } });
  var slide = WK.slider({ label: "Study hours x", min: 4, max: 8, step: 0.5, value: state.x,
    fmt: function (v) { return v.toFixed(1) + " hours"; },
    oninput: function (v) { state.x = v; draw(0); } });
  var wipe = LD.button("Clear the diamonds", function () { trail = { watch: {}, set: {} }; draw(0); });
  f.controls.appendChild(mode.root); f.controls.appendChild(slide.root); f.controls.appendChild(wipe);

  // the program, with line 2 in two versions
  var mono = { fontFamily: "var(--bs-font-monospace, monospace)", fontSize: "0.83rem", lineHeight: "1.75", whiteSpace: "pre" };
  function row(s) { return el("div", { text: s, style: { padding: "0 0.45rem", borderRadius: "5px" } }); }
  var line1 = row("E := noise"), line2 = row("X := 6 + 1\u00b7E + noise"), line2do = row(""), line3 = row("Y := 40 + 2\u00b7X + 3\u00b7E + noise");
  Object.assign(line2do.style, { background: LD.tint("c6", 0.2), fontWeight: 700 });
  var program = el("div", { style: Object.assign({ background: "var(--w-paper)", borderRadius: "8px", padding: "0.5rem 0.4rem", overflowX: "auto" }, mono) },
    line1, line2, line2do, line3);
  var graph = LD.graph({ w: 260, h: 190, label: "Arrows of the program: E to X, E to Y, X to Y",
    nodes: { E: { x: 130, y: 48, name: "E", words: "parents\u2019 education", above: true },
      X: { x: 48, y: 142, name: "X", words: "study hours" }, Y: { x: 212, y: 142, name: "Y", words: "score" } },
    arrows: [{ from: "E", to: "X", label: "1", side: 1 }, { from: "E", to: "Y", label: "3", side: -1 }, { from: "X", to: "Y", label: "2", side: 1 }] });

  var p = LD.plot({ w: 470, h: 340, x: [1.6, 10.4], y: [30, 78], xTicks: [2, 4, 6, 8, 10], yTicks: [30, 40, 50, 60, 70],
    xLabel: "study hours", yLabel: "score", label: "Study hours against score for 800 simulated students" });
  var band = h("rect", { y: p.box.y0, height: p.box.y1 - p.box.y0 });
  band.style.fill = LD.tint("c3", 0.16);
  p.marks.appendChild(band);
  var place = X.map(function (x, i) { return [x, seen[i]]; });
  var dots = E.map(function (e, i) {
    var c = h("circle", { r: 2.7, cx: p.sx(X[i]), cy: p.sy(seen[i]) });
    c.style.fill = LD.tint("c1", Math.max(0.2, Math.min(1, 0.55 + e / 4)));
    p.marks.appendChild(c);
    return c;
  });
  var naiveLine = LD.seg(p.marks, { stroke: "c3", width: 2.6 });
  LD.through(p, naiveLine, naive.slope, 6, 52, 1.6, 10.4);
  var causeLine = LD.seg(p.marks, { stroke: "c6", width: 2.6 });
  LD.through(p, causeLine, 2, 6, 52, 3.6, 8.4);
  var trailLayer = h("g"); trailLayer.style.pointerEvents = "none"; p.over.appendChild(trailLayer);

  var keys = LD.key([{ mark: "line", token: "c3", label: "line fitted to the students as they are" },
    { mark: "diamond", token: "c3", label: "average of the students seen near x" },
    { mark: "diamond", token: "c6", label: "average when all are set to x" }]);
  f.body.appendChild(keys);
  f.body.appendChild(LD.columns(el("div", {}, program, graph.svg), p.svg));

  var tScore = LD.tile({ label: "average score" }), tParents = LD.tile({ label: "their parents\u2019 education, against the average" }),
    tSlope = LD.tile({ label: "points per extra hour, from your diamonds" });
  [tScore, tParents, tSlope].forEach(function (t) { f.stats.appendChild(t.root); });

  function draw(ms) {
    var set = state.mode === "set", now = group(state.mode, state.x);
    trail[state.mode][state.x] = now.score;
    line2.style.textDecoration = set ? "line-through" : "none"; line2.style.opacity = set ? 0.55 : 1;
    line2do.style.display = set ? "block" : "none"; line2do.textContent = "X := " + state.x.toFixed(1);
    graph["E>X"].show(!set);
    band.style.display = set ? "none" : "";
    band.setAttribute("x", p.sx(state.x - 0.5)); band.setAttribute("width", p.sx(1) - p.sx(0));

    var from = place.map(function (q) { return q.slice(); });
    var to = X.map(function (x, i) { return set ? [state.x + shake[i], score(i, state.x)] : [x, seen[i]]; });
    if (stop) stop();
    stop = LD.tween(ms, function (t) {
      dots.forEach(function (c, i) {
        place[i] = [from[i][0] + t * (to[i][0] - from[i][0]), from[i][1] + t * (to[i][1] - from[i][1])];
        c.setAttribute("cx", p.sx(place[i][0])); c.setAttribute("cy", p.sy(place[i][1]));
      });
    });
    dots.forEach(function (c, i) { c.style.opacity = set || Math.abs(X[i] - state.x) <= 0.5 ? 0.95 : 0.4; });

    WK.clear(trailLayer);
    ["watch", "set"].forEach(function (m) {
      Object.keys(trail[m]).forEach(function (k) {
        var here = m === state.mode && Number(k) === state.x;
        LD.at(LD.diamond(trailLayer, { r: here ? 9 : 6, fill: m === "watch" ? "c3" : "c6", ring: 2 }), p.sx(Number(k)), p.sy(trail[m][k]));
      });
    });
    var hours = Object.keys(trail[state.mode]).map(Number);
    causeLine.style.display = Object.keys(trail.set).length > 1 ? "" : "none";

    var token = "4px solid var(--w-" + (set ? "c6" : "c3") + ")";
    [tScore, tParents, tSlope].forEach(function (t) { t.root.style.borderTop = token; t.root.firstChild.style.color = "var(--w-ink)"; });
    tScore.set(now.score.toFixed(1));
    tParents.set(Math.abs(now.parents) < 0.005 ? "no different" : LD.signed(now.parents, 2) + " steps");
    tSlope.set(hours.length < 2 ? "move x" :
      LS.line(hours.map(function (k) { return trail[state.mode][k]; }), hours).slope.toFixed(2));
  }
  draw(0);
});

// ------------------------------------- 2. the bias has a formula, and needs two arrows
WK.mount("widget-bias-staircase", function (root) {
  var N = 800, el = WK.el, h = WK.h, start = { alpha: 1, gamma: 3, beta: 2 };
  var s = Object.assign({}, start), luck = LS.balanced(N, 3, 42);

  var f = WK.frame({ title: "Build the naive slope from its two parts",
    note: "\u03b4 is the slope of parents\u2019 education on study hours. In this program it follows from \u03b1: \u03b4 = \u03b1 / (\u03b1\u00b2 + 1)." });
  root.appendChild(f.root);
  function two(v) { return LD.num(v, 2); }
  var sa = WK.slider({ label: "\u03b1, the arrow E \u2192 X", min: -1, max: 1, step: 0.1, value: s.alpha, fmt: two, oninput: function (v) { s.alpha = v; draw(); } });
  var sg = WK.slider({ label: "\u03b3, the arrow E \u2192 Y", min: -6, max: 6, step: 0.5, value: s.gamma, fmt: two, oninput: function (v) { s.gamma = v; draw(); } });
  var sb = WK.slider({ label: "\u03b2\u2081, the arrow X \u2192 Y", min: -1, max: 4, step: 0.5, value: s.beta, fmt: two, oninput: function (v) { s.beta = v; draw(); } });
  [sa, sg, sb].forEach(function (c) { f.controls.appendChild(c.root); });
  f.controls.appendChild(LD.button("Back to the start", function () {
    s = Object.assign({}, start); sa.set(s.alpha, true); sg.set(s.gamma, true); sb.set(s.beta, true); draw();
  }));

  var graph = LD.graph({ w: 260, h: 200, label: "Arrows E to X, E to Y and X to Y, as thick as their numbers",
    nodes: { E: { x: 130, y: 48, name: "E", words: "parents\u2019 education", above: true },
      X: { x: 48, y: 150, name: "X", words: "study hours" }, Y: { x: 212, y: 150, name: "Y", words: "score" } },
    arrows: [{ from: "E", to: "X", token: "c3" }, { from: "E", to: "Y", token: "c3", side: -1 }, { from: "X", to: "Y", token: "c6" }] });

  var p = LD.plot({ w: 470, h: 330, x: [0, 1.62], y: [-4, 7], xTicks: [0, 1], yTicks: [-4, -2, 0, 2, 4, 6],
    xFmt: function (t) { return t ? "one more hour" : "now"; }, yFmt: function (t) { return LD.num(t, 0); },
    yLabel: "change in score", label: "The naive slope as two steps" });
  p.marks.appendChild(h("line", { x1: p.box.x0, x2: p.box.x1, y1: p.sy(0), y2: p.sy(0), stroke: "muted", "stroke-width": 1 }));
  var cause = LD.seg(p.marks, { stroke: "c6", width: 2.6 }), naive = LD.seg(p.marks, { stroke: "c3", width: 2.6 });
  function riser(token) {
    var line = LD.seg(p.marks, { stroke: token, width: 6 }), head = h("path", { d: "M-8,-1L0,12L8,-1Z", fill: token });
    line.setAttribute("stroke-linecap", "butt"); p.marks.appendChild(head);
    var t = LD.label(0, 0, "", { size: 13.5, weight: 600 }); p.over.appendChild(t);
    return function (x, a, b, words, y) {
      var up = b > a, flat = Math.abs(b - a) < 0.02, tip = p.sy(b), len = Math.abs(p.sy(b) - p.sy(a));
      LD.place(line, p.sx(x), p.sy(a), p.sx(x), tip + (up ? 1 : -1) * Math.min(len, 11));
      head.setAttribute("transform", "translate(" + p.sx(x) + "," + (tip + (up ? 12 : -12)) + ") rotate(" + (up ? 180 : 0) + ")");
      line.style.display = head.style.display = flat ? "none" : "";
      t.setAttribute("x", p.sx(1.1)); t.setAttribute("y", y); t.textContent = words;
    };
  }
  var stepHour = riser("c6"), stepParents = riser("c3");

  f.body.appendChild(LD.key([{ mark: "line", token: "c6", label: "what the extra hour does" },
    { mark: "line", token: "c3", label: "what the line fitted to X alone says" }]));
  f.body.appendChild(LD.columns(graph.svg, p.svg));
  var tHour = LD.tile({ token: "c6", label: "\u03b2\u2081, the hour itself" }), tParents = LD.tile({ label: "\u03b3 \u00d7 \u03b4, the parents who come with it" }),
    tNaive = LD.tile({ token: "c3", label: "naive slope, the two added", hint: " " });
  [tHour, tParents, tNaive].forEach(function (t) { f.stats.appendChild(t.root); });
  tParents.root.style.borderTop = "4px dashed var(--w-c3)"; tParents.root.firstChild.style.color = "var(--w-ink)";
  var check = tNaive.root.lastChild;

  function draw() {
    var X = luck[0].map(function (e, i) { return s.alpha * e + luck[1][i]; });
    var Y = X.map(function (x, i) { return s.beta * x + s.gamma * luck[0][i] + 4 * luck[2][i]; });
    var delta = LS.line(luck[0], X).slope, extra = s.gamma * delta, total = s.beta + extra;
    graph["E>X"].say("\u03b1 = " + LD.num(s.alpha, 1)); graph["E>Y"].say("\u03b3 = " + LD.num(s.gamma, 1)); graph["X>Y"].say("\u03b2\u2081 = " + LD.num(s.beta, 1));
    graph["E>X"].show(Math.abs(s.alpha) > 0.01); graph["E>Y"].show(Math.abs(s.gamma) > 0.01); graph["X>Y"].show(Math.abs(s.beta) > 0.01);
    graph["E>X"].width(1.4 + 2.6 * Math.abs(s.alpha)); graph["E>Y"].width(1.4 + 0.75 * Math.abs(s.gamma)); graph["X>Y"].width(1.4 + 0.9 * Math.abs(s.beta));
    LD.place(cause, p.sx(0), p.sy(0), p.sx(1), p.sy(s.beta)); LD.place(naive, p.sx(0), p.sy(0), p.sx(1), p.sy(total));
    // labels sit beside their steps, at least 20 units apart
    var y1 = p.sy(s.beta / 2) + 4, y2 = p.sy(s.beta + extra / 2) + 4, gap = 20 - Math.abs(y1 - y2);
    if (gap > 0) { var up = y2 <= y1 ? 1 : -1; y1 += up * gap / 2; y2 -= up * gap / 2; }
    stepHour(1, 0, s.beta, "the hour: " + LD.signed(s.beta, 2), y1);
    stepParents(1.045, s.beta, total, "the parents: " + LD.signed(extra, 2), y2);
    tHour.set(LD.num(s.beta, 2)); tParents.set(LD.num(extra, 2)); tNaive.set(LD.num(total, 2));
    tParents.root.children[1].textContent = "\u03b3 \u00d7 \u03b4 = " + LD.num(s.gamma, 1) + " \u00d7 " + LD.num(delta, 2) + ", the parents who come with it";
    check.textContent = "Least squares on 800 simulated students: " + LD.num(LS.line(Y, X).slope, 2);
  }
  draw();
});
