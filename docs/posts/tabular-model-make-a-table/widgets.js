/* widgets.js -- the machine, the practice run, the bigger recipe and the pushed needle of
 * "How to Make a Table Nobody Has Seen". The arithmetic is RM (series/tabular-model/
 * widgets/model.js), the drawing parts RD (draw.js). Everything here is computed live.
 */
"use strict";

// ---------------------------------------------------------------------------
// 1. One table, from the machine to a changed weight.
WK.mount("widget-machine", function (root) {
  var el = WK.el, RATE = 0.1;
  var random = RM.rng(2026), state;

  function fresh() {
    state = { b: 0, rows: [[0, 0], [1, 0], [1, 0]], w: 0, q: null, scored: false, learned: false };
  }
  fresh();

  function rows() { return state.rows.map(function (r) { return RM.row(r[0], r[1], state.b); }); }
  function seen() { var r = rows(); return RM.visible(r.slice(0, 2), r[2]); }   // all the reader gets

  var frame = WK.frame({ title: "One table, four boxes", badge: "live arithmetic" });
  root.appendChild(frame.root);

  // ---- controls
  var predict = RD.button("1. Predict", function () {
    var v = seen(); state.q = RM.read(state.w, v.pairs, v.x); state.scored = state.learned = false;
    draw("The reader multiplied its clue by its weight and turned the result into a probability. Nobody has looked at the hidden lamp.");
  });
  var score = RD.button("2. Score", function () {
    state.scored = true;
    draw("The scorer opened the hidden answer. It worked out the loss and the slope, and changed nothing yet.");
  });
  var learn = RD.button("3. Learn once", function () {
    var v = seen(), old = state.w, step = RM.learn(state.w, v.pairs, v.x, rows()[2].y, RATE);
    state.w = step.w; state.learned = true;
    draw(step.slope === 0 ? "The clue was 0, so the slope was 0 and the weight stayed at " + RD.num(old, 3) + "."
      : "One number changed: the weight went from " + RD.num(old, 3) + " to " + RD.num(state.w, 3) + ". The table, the wiring and the answer are as they were. Press Predict to use the new weight.");
  });
  function change(f, message) { return function () {
    var before = JSON.stringify(seen()); f();
    state.q = null; state.scored = state.learned = false;
    draw(message(before === JSON.stringify(seen())) + " The weight stayed at " + RD.num(state.w, 3) + ".");
  }; }
  var newMachine = RD.button("New machine", change(function () {
    var t = RM.drawTable(random, true), all = t.context.concat(t.query);
    state.b = t.query.b; state.rows = all.map(function (r) { return [r.h, r.e]; });
  }, function () { return "A new wiring was drawn for the whole table, and new states and misreadings for its three rows. The old forecast is gone."; }));
  var rewire = RD.button("Swap the wiring", change(function () { state.b = 1 - state.b; }, function () {
    return "Same states, same misreadings, other wiring: every lamp turned over, the hidden one too."; }));
  var disguise = RD.button("Same gauge, other state", change(function () {
    state.rows[2] = [1 - state.rows[2][0], 1 - state.rows[2][1]];
  }, function (same) { return "The query's hidden state turned over, and so did its misreading. " + (same ? "The reader's table has not changed at all, but the hidden lamp has." : ""); }));
  var reset = RD.button("Start again", function () { fresh(); inside.set(false, true); oracle.set(false, true); ask.reset(); draw("Back to the first table, with a weight of 0."); });
  var inside = WK.check({ label: "Look inside the machine", value: false, onchange: function () { draw(); } });
  var oracle = WK.check({ label: "Show the exact answer", value: false, onchange: function () { draw(); } });
  frame.controls.appendChild(el("div", { class: "rm-wide rm-buttons" }, predict, score, learn, inside.root, oracle.root));
  frame.controls.appendChild(el("div", { class: "rm-wide rm-buttons" }, newMachine, rewire, disguise, reset));

  var ask = RD.guess({ ask: "When you press Learn once, what will change?", options: [
    { value: "b", label: "the wiring" }, { value: "y", label: "the hidden lamp" }, { value: "w", label: "the weight" }],
    onpick: function (v) {
      ask.say(v === "w" ? "Yes. Practice changes the reader, never the machine or its table."
        : v === "b" ? "The wiring belongs to the machine. The reader cannot see it, let alone change it. Only the weight moves."
        : "The lamp is what it is. The reader has to move towards it, by changing its weight.");
    } });
  frame.body.appendChild(ask.root);

  // ---- four panels
  function panel(name, token) {
    var p = el("div", { class: "rm-panel", style: { borderTop: "4px solid var(--w-" + token + ")" } }, el("p", { class: "rm-name", text: name }));
    return p;
  }
  var machine = panel("The machine (hidden from the reader)", "muted"), table = panel("The table (all that the reader sees)", "c5");
  var reader = panel("The reader", "c1"), scorer = panel("The scorer", "c3");
  var mt = RD.table({ head: ["", "State", "Misread?", "Gauge", "Lamp"], rows: 3, label: "What happened inside the machine" });
  var wiring = el("p", { class: "rm-sum" });
  machine.appendChild(wiring); machine.appendChild(mt.root);
  var tt = RD.table({ head: ["", "Gauge", "Lamp"], rows: 3, label: "The visible table" });
  table.appendChild(tt.root);
  var names = ["example 1", "example 2", "question"];
  names.forEach(function (n, i) {
    mt.set(i, 0, n); tt.set(i, 0, n);
    tt.row(i).className = i < 2 ? "rm-context" : "rm-query";
  });
  var lines = [0, 1, 2, 3].map(function () { return el("p", { class: "rm-sum" }); });
  lines.forEach(function (l) { reader.appendChild(l); });
  var sums = [0, 1, 2, 3].map(function () { return el("p", { class: "rm-sum" }); });
  sums.forEach(function (l) { scorer.appendChild(l); });
  frame.body.appendChild(RD.columns(machine, table, [330, 280, 1]));
  frame.body.appendChild(el("div", { style: { height: "0.8rem" } }));
  frame.body.appendChild(RD.columns(reader, scorer, [330, 280, 1]));
  var say = RD.say(); frame.body.appendChild(say.root);
  frame.note.textContent = "Clue: examples where gauge and lamp match, minus examples where they do not. If the question’s gauge shows 0, the sign turns over. The step size is 0.1.";

  function hidden() { return el("span", { class: "rm-blank", text: "?" }); }

  function draw(message) {
    var all = rows(), v = seen(), s = RM.clue(v.pairs, v.x), open = inside.get(), answer = all[2].y;
    wiring.textContent = "Wiring of this machine: " + (open ? (state.b ? "the lamp shows the opposite of the state." : "the lamp copies the state.") : "?");
    all.forEach(function (r, i) {
      mt.set(i, 1, open ? r.h : hidden()); mt.set(i, 2, open ? (r.e ? "yes" : "no") : hidden());
      mt.set(i, 3, r.x); mt.set(i, 4, i < 2 || open ? r.y : hidden());
      tt.set(i, 1, r.x); tt.set(i, 2, i < 2 ? r.y : hidden());
    });
    var exact = RM.exact(v.pairs, v.x);
    lines[0].textContent = RD.nice("Clue: " + RD.num(s, 0));
    lines[1].textContent = "Weight: " + RD.num(state.w, 3);
    lines[2].textContent = state.q === null ? "Chance that the lamp is on: press Predict" :
      "Chance that the lamp is on: " + WK.fmt.pct(state.q, 1) + (state.learned ? " (with the old weight)" : "");
    lines[2].style.fontWeight = 700;
    lines[3].textContent = oracle.get() ? "Exact answer: " + WK.fmt.pct(exact.p, 1) + ", being " + WK.fmt.pct(exact.copy, 1) + " sure that the lamp copies" : "";
    var step = state.scored ? RM.logLoss(state.q, answer) : 0, slope = state.scored ? (state.q - answer) * s : 0;
    sums[0].textContent = "Hidden lamp: " + (state.scored ? answer : "?");
    sums[1].textContent = "Loss: " + (state.scored ? "−ln(" + WK.fmt.num(answer ? state.q : 1 - state.q, 3) + ") = " + WK.fmt.num(step, 3) : "");
    sums[2].textContent = "Slope: " + (state.scored ? "(" + WK.fmt.num(state.q, 3) + " − " + answer + ") × " + (s < 0 ? "(" + RD.num(s, 0) + ")" : s) + " = " + RD.num(slope, 3) : "");
    sums[3].textContent = "New weight: " + (state.learned ? RD.num(state.w, 3) : "");
    score.disabled = state.q === null || state.scored; learn.disabled = !state.scored || state.learned;
    [predict, score, learn].forEach(function (b) { b.classList.remove("rm-strong"); });
    (!score.disabled ? score : !learn.disabled ? learn : predict).classList.add("rm-strong");
    if (message !== undefined) say.set(message);
  }
  draw("Two examples and one question. The reader starts with a weight of 0, which means it has no opinion. Press Predict.");
});

// ---------------------------------------------------------------------------
// 2. Fifteen thousand machines, with one wiring per table or a new one on every row.
WK.mount("widget-practice", function (root) {
  var el = WK.el, h = WK.h, N = 15000, seed = 17;
  var lists = { shared: RM.allTables(true), redrawn: RM.allTables(false) };
  var state = { kind: "shared", at: 100 }, paths;
  var STOPS = [0, 1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 15000];
  function run() { paths = { shared: RM.practise(seed, N, true), redrawn: RM.practise(seed, N, false) }; }
  run();

  var frame = WK.frame({ title: "Practise on thousands of machines", badge: "live arithmetic" });
  root.appendChild(frame.root);
  var kind = WK.toggle({ label: "How a table is made", value: "shared", options: [
    { value: "shared", label: "one wiring for the whole table" }, { value: "redrawn", label: "a new wiring on every row" }],
    onchange: function (v) { state.kind = v; draw(); } });
  var slider = WK.slider({ label: "Tables practised on", min: 0, max: STOPS.length - 1, step: 1, value: 7,
    fmt: function (i) { return RD.count(STOPS[i]); }, oninput: function (i) { state.at = STOPS[i]; draw(); } });
  kind.root.classList.add("rm-wide");
  frame.controls.appendChild(kind.root); frame.controls.appendChild(slider.root);
  frame.controls.appendChild(el("div", { class: "widget-control rm-buttons" }, RD.button("Other random machines", function () { seed += 1; run(); draw(); })));
  frame.body.appendChild(RD.key([{ mark: "line", token: "c1", label: "the reader's forecast" }, { mark: "dash", token: "c6", label: "the exact answer" }]));

  var X = function (i) { return Math.log10(i + 1); };
  var p = RD.plot({ w: 720, h: 270, x: [0, X(N)], y: [0.2, 1], pad: { l: 52 }, xTicks: [1, 10, 100, 1000, 10000].map(X),
    xFmt: function (t) { return RD.count(Math.pow(10, t) - 1); }, yFmt: function (v) { return WK.fmt.pct(v); },
    xLabel: "tables practised on", yLabel: "chance that the lamp is on",
    label: "The reader's forecast for a table with two matches, as practice goes on, against the exact answer" });
  var line = h("path", { fill: "none", stroke: "c1", "stroke-width": 2 }), best = RD.seg(p.marks, 0, 0, 0, 0, { stroke: "c6", dash: "7 5", width: 2.5 });
  p.marks.appendChild(line);
  var cursor = RD.seg(p.marks, 0, p.box.y0, 0, p.box.y1, { stroke: "muted", width: 1.2 }), dot = h("circle", { r: 6, fill: "c1", stroke: "surface", "stroke-width": 2 });
  p.over.appendChild(dot);
  frame.body.appendChild(p.svg);
  var tiles = [RD.tile({ token: "c1", label: "forecast, two matches and gauge 1" }), RD.tile({ token: "c6", label: "exact answer for that table" }),
    RD.tile({ label: "average loss, all possible tables" }), RD.tile({ label: "lowest average loss there is" })];
  tiles.forEach(function (t) { frame.stats.appendChild(t.root); });
  var say = RD.say(); frame.body.appendChild(say.root);
  frame.note.textContent = "The two losses are exact averages over the 32 tables that this program can show, not samples. Always saying 50% has a loss of 0.6931.";

  function draw() {
    var path = paths[state.kind], w = path[state.at], q = RM.sigmoid(2 * w), exact = state.kind === "shared" ? 0.7 : 0.5, pts = [], i;
    for (i = 0; i <= N; i = i < 60 ? i + 1 : Math.ceil(i * 1.02)) pts.push([X(i), RM.sigmoid(2 * path[i])]);
    line.setAttribute("d", RD.curve(p, pts));
    [["x1", p.box.x0], ["x2", p.box.x1], ["y1", p.sy(exact)], ["y2", p.sy(exact)]].forEach(function (a) { best.setAttribute(a[0], a[1]); });
    cursor.setAttribute("x1", p.sx(X(state.at))); cursor.setAttribute("x2", p.sx(X(state.at)));
    dot.setAttribute("cx", p.sx(X(state.at))); dot.setAttribute("cy", p.sy(q));
    tiles[0].set(WK.fmt.pct(q, 1)); tiles[1].set(WK.fmt.pct(exact, 1));
    tiles[2].set(WK.fmt.num(RM.averageLoss(lists[state.kind], w), 4)); tiles[3].set(WK.fmt.num(RM.averageLoss(lists[state.kind]), 4));
    say.set(state.kind === "shared" ? "The two examples and the question come from the same machine, so matches among the examples say something about the question."
      : "Every row comes from a machine with its own wiring, so the examples say nothing about the question. The best possible answer is 50%.");
  }
  draw();
});

// ---------------------------------------------------------------------------
// 3. A bigger recipe: nodes that hold several numbers, and readouts that make the cells.
WK.mount("widget-recipe", function (root) {
  var el = WK.el, h = WK.h, state = { u: 1, v: 0, draw: 0.6, direct: true };
  var frame = WK.frame({ title: "A bigger recipe", badge: "teaching example" });
  root.appendChild(frame.root);
  function pick(name, label) {
    return WK.toggle({ label: label, value: state[name], options: [-1, 0, 1].map(function (v) { return { value: v, label: RD.num(v, 0) }; }),
      onchange: function (v) { move(function () { state[name] = v; }); } });
  }
  var u = pick("u", "First number of A"), v = pick("v", "Second number of A");
  var draw = WK.slider({ label: "Random draw for the colour", min: 0, max: 0.95, step: 0.05, value: 0.6, fmt: function (x) { return x.toFixed(2); },
    oninput: function (x) { move(function () { state.draw = x; }); } });
  var arrow = WK.check({ label: "Keep the arrow from A to C", value: true, onchange: function (on) { move(function () { state.direct = on; }); } });
  var reset = RD.button("Start again", function () {
    state = { u: 1, v: 0, draw: 0.6, direct: true }; u.set(1, true); v.set(0, true); draw.set(0.6, true); arrow.set(true, true); show(); say.set("Back to A = (1, 0).");
  });
  [u.root, v.root, draw.root].forEach(function (r) { frame.controls.appendChild(r); });
  frame.controls.appendChild(el("div", { class: "widget-control rm-buttons" }, arrow.root, reset));

  // ---- the graph: three hidden nodes on the left, three visible cells on the right
  var W = 720, svg = WK.svg(W, 262, { "aria-label": "Three hidden nodes A, B and C feed three visible cells: size, colour and answer" });
  var at = { A: [90, 58], B: [300, 130], C: [90, 205] }, cells = { size: [600, 78], colour: [600, 140], answer: [600, 212] };
  function edge(a, b) { return RD.arrow(svg, a[0], a[1], b[0], b[1], { stroke: "ink", width: 2 }); }
  edge([158, 72], [230, 110]);
  edge([245, 152], [160, 188]);
  var direct = edge([90, 88], [90, 172]);
  [[370, 120, 528, 82], [370, 136, 528, 140], [160, 210, 528, 212]].forEach(function (e) {
    RD.arrow(svg, e[0], e[1], e[2], e[3], { stroke: "c5", width: 2, dash: "5 4" });
  });
  svg.appendChild(RD.text(300, 28, "hidden: no column shows A, B or C", { anchor: "middle", fill: "muted" }));
  svg.appendChild(RD.text(600, 28, "one row of the table", { anchor: "middle", fill: "muted" }));
  var says = {};
  Object.keys(at).forEach(function (k) {
    svg.appendChild(h("rect", { x: at[k][0] - 70, y: at[k][1] - 30, width: 140, height: 56, rx: 28, fill: "surface", stroke: "ink", "stroke-width": 1.8, "stroke-dasharray": "5 4" }));
    svg.appendChild(RD.text(at[k][0], at[k][1] - 8, k, { anchor: "middle", weight: 700, size: 14 }));
    says[k] = RD.text(at[k][0], at[k][1] + 13, "", { anchor: "middle", size: 14 }); svg.appendChild(says[k]);
  });
  Object.keys(cells).forEach(function (k) {
    var box = h("rect", { x: cells[k][0] - 68, y: cells[k][1] - 24, width: 136, height: 46, rx: 4, fill: "surface", stroke: "c5", "stroke-width": 2 });
    svg.appendChild(box);
    svg.appendChild(RD.text(cells[k][0], cells[k][1] - 6, k, { anchor: "middle", fill: "muted" }));
    says[k] = RD.text(cells[k][0], cells[k][1] + 13, "", { anchor: "middle", weight: 700, size: 15 }); svg.appendChild(says[k]);
    says[k].box = box;
  });
  frame.body.appendChild(svg);
  var sums = el("p", { class: "rm-sum" }); frame.body.appendChild(sums);
  var say = RD.say("Change one input at a time and see which cells follow."); frame.body.appendChild(say.root);

  function now() { return RM.vectorRow(state.u, state.v, state.draw, state.direct); }
  function visible(r) { return { size: RD.num(r.x1, 1), colour: r.x2, answer: String(r.y) }; }
  function move(f) {
    var a = visible(now()); f(); var b = visible(now());
    var moved = Object.keys(a).filter(function (k) { return a[k] !== b[k]; }), stay = Object.keys(a).filter(function (k) { return a[k] === b[k]; });
    show(moved);
    say.set((moved.length ? "Changed: " + moved.join(" and ") + "." : "No visible cell changed.") + (stay.length && moved.length ? " Not changed: " + stay.join(" and ") + "." : ""));
  }
  function show(moved) {
    var r = now(), cells = visible(r);
    says.A.textContent = "(" + RD.num(r.u, 0) + ", " + RD.num(r.v, 0) + ")";
    says.B.textContent = "(" + RD.num(r.h1[0], 0) + ", " + RD.num(r.h1[1], 0) + ")";
    says.C.textContent = RD.num(r.h2, 0);
    Object.keys(cells).forEach(function (k) { says[k].textContent = cells[k];
      says[k].box.style.fill = moved && moved.indexOf(k) >= 0 ? RD.tint("c3", 0.25) : "var(--w-surface)"; });
    direct.style.opacity = state.direct ? 1 : 0.15;
    var n = function (x) { return x < 0 ? "(" + RD.num(x, 0) + ")" : RD.num(x, 0); };
    sums.textContent = "B = (2 × " + n(r.u) + " + " + n(r.v) + ", " + n(r.u) + " − " + n(r.v) + ").  C = " +
      (state.direct ? n(r.h1[0]) + " − 3 × " + n(r.v) + " + " + n(r.u) : "first number of B") + " = " + RD.num(r.h2, 0) +
      ".  Chance of blue = 0.5 + 0.2 × " + n(r.h1[1]) + " = " + r.p.toFixed(1) + ", and the draw is " + r.draw.toFixed(2) + ".";
  }
  show();
});

// ---------------------------------------------------------------------------
// 4. Rows where the gauge says 1, against a gauge that is pushed to 1.
WK.mount("widget-push", function (root) {
  var frame = WK.frame({ title: "Pick the rows, or push the needle", badge: "exact counts" });
  root.appendChild(frame.root);
  // state, misread, how many of 8 machines (this machine's lamp copies the state)
  var worlds = [[0, 0, 3], [0, 1, 1], [1, 0, 3], [1, 1, 1]], mode = "look";
  var toggle = WK.toggle({ label: "What we do", value: "look", options: [
    { value: "look", label: "look at all rows" }, { value: "filter", label: "keep rows where the gauge says 1" }, { value: "push", label: "push every needle to 1" }],
    onchange: function (v) { mode = v; draw(); } });
  toggle.root.classList.add("rm-wide");
  frame.controls.appendChild(toggle.root);
  var t = RD.table({ head: ["State", "Misread?", "Rows out of 8", "Gauge", "Lamp"], rows: 4, label: "Eight rows of a machine whose lamp copies the state", left: [] });
  frame.body.appendChild(t.root);
  var say = RD.say(); frame.body.appendChild(say.root);
  function draw() {
    var kept = 0, on = 0;
    worlds.forEach(function (w, i) {
      var r = RM.row(w[0], w[1], 0), gauge = mode === "push" ? 1 : r.x, keep = mode !== "filter" || r.x === 1;
      t.set(i, 0, r.h); t.set(i, 1, r.e ? "yes" : "no"); t.set(i, 2, w[2]);
      t.set(i, 3, mode === "push" ? WK.el("span", { class: "rm-leak", text: "1" }) : gauge); t.set(i, 4, r.y);
      t.row(i).className = keep ? "" : "rm-off";
      if (keep) { kept += w[2]; on += w[2] * r.y; }
    });
    say.set(mode === "look" ? "In all 8 rows, the lamp is on in " + on + ": that is " + WK.fmt.pct(on / kept) + "."
      : mode === "filter" ? "The gauge says 1 in " + kept + " rows, and the lamp is on in " + on + " of them: " + WK.fmt.pct(on / kept) + ". We picked rows, and mostly picked machines whose state is 1."
      : "All " + kept + " needles now stand at 1, and the lamp is on in " + on + ": still " + WK.fmt.pct(on / kept) + ". The lamp follows the state, and a push on the needle does not reach the state.");
  }
  draw();
});
