/* widgets.js -- one table on its way through Causilo 1.5, for "Follow 27.56 Through
 * Causilo 1.5". Shapes, scores, quantiles and the nudge come from a real pass of the
 * released weights (RM_DATA.causilo, series/tabular-model/python/causilo_lab.py). The
 * widget that averages two forecasts is plain arithmetic and says so.
 */
"use strict";

// ---------------------------------------------------------------- shared drawing
// Groups of boxes with arrows between them: flow([{x, title, items: [[text, token]]}],
// [[from group, [items], to group, [items], token, dash]]).
function flow(label, h, groups, links) {
  var W = 760, BH = 23, svg = WK.svg(W, h, { "aria-label": label, role: "img" }), under = WK.h("g");
  svg.appendChild(under);
  var place = groups.map(function (g) {
    var n = g.items.length, gap = Math.min(30, (h - 34) / n), top = 28 + (h - 34 - n * gap) / 2, w = g.w || 132;
    svg.appendChild(RD.text(g.x, 14, g.title, { anchor: "middle", weight: 600, size: 12.5 }));
    return g.items.map(function (it, i) {
      var y = top + gap * i + gap / 2;
      svg.appendChild(WK.h("rect", { x: g.x - w / 2, y: y - BH / 2, width: w, height: BH, rx: 5, fill: it[1] ? "var(--w-surface)" : "none", stroke: it[1] || "rule", "stroke-width": it[1] ? 1.6 : 0 }));
      if (it[1]) svg.lastChild.style.fill = RD.tint(it[1], it[2] ? 0.38 : 0.13);
      svg.appendChild(RD.text(g.x, y + 4, it[0], { anchor: "middle", size: 12, weight: it[2] ? 700 : 400, fill: it[1] ? "ink" : "muted" }));
      return { l: g.x - w / 2, r: g.x + w / 2, y: y };
    });
  });
  links.forEach(function (k) {
    k[1].forEach(function (a) {
      k[3].forEach(function (b) {
        var p = place[k[0]][a], q = place[k[2]][b], right = k[0] < k[2];
        RD.arrow(under, right ? p.r + 2 : p.l - 2, p.y, right ? q.l - 3 : q.r + 3, q.y, { stroke: k[4], width: 1.3, dash: k[5] });
      });
    });
  });
  return svg;
}

// ---------------------------------------------------------------------------
// 1. Eight stations.
WK.mount("widget-pass", function (root) {
  var el = WK.el, at = 0, DAYS = ["18 Feb", "19 Feb", "20 Feb", "21 Feb", "24 Feb", "25 Feb"], SIX = [0, 1, 2, 3, 4, 5], ALL = SIX.concat(6);
  var days = DAYS.map(function (d) { return [d, "c5"]; }).concat([["tonight", "c4", true]]);
  var row = [["VIX 27.56", "c4", true], ["move 0.38", "c4"], ["average 0.86", "c4"], ["return −0.38", "c4"]];
  var P = RM_DATA.causilo.parameters, s = RM_DATA.causilo.logits;
  var S = [
    { name: "the cell", shape: "7 rows × 4 columns", weights: 0,
      one: "one number that was measured", next: "nobody yet",
      calc: "The lab feeds in the logarithm of the VIX. Of the six labelled days it has mean 2.915 and standard deviation 0.261, so tonight's value is (ln 27.56 − 2.915) / 0.261 = 1.54.",
      draw: function () { return flow("Tonight's row with four cells", 250, [{ x: 200, title: "tonight's row", items: row }, { x: 520, title: "scaled by the labelled days", items: [["1.54", "c4", true]] }], [[0, [0], 1, [0], "c4"]]); } },
    { name: "41 numbers", shape: "7 × 4 × 41", weights: 0,
      one: "a reading of the same 27.56 on one more dial", next: "nobody yet",
      calc: "Rank: 5 of the 6 labelled days are lower and none is equal, so 5/6 = 0.833. Sines and cosines at 16 speeds of the value and 4 of the rank: 1 + 2 × 16 + 2 × 4 = 41.",
      draw: function () { return flow("One cell becomes 41 numbers", 250, [{ x: 130, title: "the cell", items: [["27.56", "c4", true]] }, { x: 390, w: 240, title: "three views of it", items: [["value 1.54 → 1 number", "c4"], ["waves of the value → 32 numbers", "c4"], ["waves of the rank 0.833 → 8 numbers", "c4"]] }, { x: 660, title: "together", items: [["41 numbers", "c4", true]] }], [[0, [0], 1, [0, 1, 2], "c4"], [1, [0, 1, 2], 2, [0], "c4"]]); } },
    { name: "a list of 256", shape: "7 × 4 × 256", weights: P.feature_embedding,
      one: "nothing by itself. Only the whole list means something", next: "its column",
      calc: "One table of weights turns 41 numbers into 256, the same table for every cell. Cells of labelled rows get their answer added. Tonight has no answer to add.",
      draw: function () { return flow("41 numbers become a list of 256", 250, [{ x: 150, w: 170, title: "goes in", items: [["41 numbers", "c4"], ["answer, labelled rows only", "c5"]] }, { x: 400, title: "learned weights", items: [["one table", "c1"]] }, { x: 640, title: "comes out", items: [["256 numbers", "c4", true]] }], [[0, [0, 1], 1, [0], "c1"], [1, [0], 2, [0], "c1"]]); } },
    { name: "down the column", shape: "7 × 4 × 256", weights: P.columns, note: "in all eight rounds",
      one: "what this cell knows about itself and its column", next: "its row",
      calc: "256 summaries read the six labelled VIX cells. Then all seven cells read the 256 summaries, tonight's too. No arrow leaves tonight's cell on the way in.",
      draw: function () { return flow("Labelled cells are read by summaries, and all cells read the summaries", 250, [{ x: 110, title: "the VIX column", items: days }, { x: 380, title: "256 summaries", items: [["summary 1", "c1"], ["summary 2", "c1"], ["…", null], ["summary 256", "c1"]] }, { x: 650, title: "the VIX column again", items: days }], [[0, SIX, 1, [0, 1, 3], "c5"], [1, [0, 1, 3], 2, ALL, "c1"]]); } },
    { name: "along the row", shape: "7 × 4 × 256", weights: P.row, note: "in all eight rounds, with the next station",
      one: "what this cell knows about itself, its column and its row", next: "its column again, in the next round",
      calc: "Four summaries read tonight's four cells and report back to them. That was round 1. Rounds 2 to 7 repeat both stations.",
      draw: function () { return flow("Four summaries read the row and report back", 250, [{ x: 110, title: "tonight's row", items: row }, { x: 380, title: "4 summaries", items: [["summary 1", "c1"], ["summary 2", "c1"], ["summary 3", "c1"], ["summary 4", "c1"]] }, { x: 650, title: "tonight's row again", items: row }], [[0, [0, 1, 2, 3], 1, [0, 1, 2, 3], "c4"], [1, [0, 1, 2, 3], 2, [0, 1, 2, 3], "c1"]]); } },
    { name: "squeeze", shape: "7 × 1,024", weights: 0, note: "counted with the row weights",
      one: "nothing by itself. The list describes one whole evening", next: "the rows",
      calc: "In round 8 the four summaries read the row twice and do not report back. Side by side they are the row's list: 4 × 256 = 1,024 numbers. The cells are gone.",
      draw: function () { return flow("Four summaries become one list", 250, [{ x: 110, title: "tonight's row", items: row }, { x: 380, title: "4 summaries × 256", items: [["summary 1", "c1"], ["summary 2", "c1"], ["summary 3", "c1"], ["summary 4", "c1"]] }, { x: 650, title: "one list", items: [["1,024 numbers", "c4", true]] }], [[0, [0, 1, 2, 3], 1, [0, 1, 2, 3], "c4"], [1, [0, 1, 2, 3], 2, [0], "c1"]]); } },
    { name: "rows read rows", shape: "7 × 1,024", weights: P.prediction, note: "with the last station",
      one: "nothing by itself. The list is an evening seen beside the others", next: "the last station",
      calc: "Each labelled row gets its answer added once more. Then 24 layers with 8 votes each: everybody reads the six labelled rows, and nobody reads tonight.",
      draw: function () { return flow("Tonight reads the six labelled rows", 250, [{ x: 200, title: "six labelled evenings", items: days.slice(0, 6) }, { x: 560, title: "the question", items: [["tonight", "c4", true]] }], [[0, SIX, 1, [0], "c5"]]); } },
    { name: "the forecast", shape: "10 scores", weights: 0, note: "counted with the station before",
      one: "how strongly the model leans to one class", next: "you",
      calc: "The model has room for ten classes and we use two. The scores are " + s[0].toFixed(2) + " for quiet and " + s[1].toFixed(2) + " for a big move. The softmax of Part 6 turns them into " + WK.fmt.pct(1 - RM.sigmoid(s[1] - s[0]), 1) + " and " + WK.fmt.pct(RM.sigmoid(s[1] - s[0]), 1) + ".",
      draw: function () { return flow("Ten scores, two of them used", 250, [{ x: 130, title: "tonight's list", items: [["1,024 numbers", "c4", true]] }, { x: 390, title: "10 scores", items: [["quiet " + s[0].toFixed(2), "c1"], ["big move " + s[1].toFixed(2), "c1"], ["8 more, not used", null]] }, { x: 640, title: "after the softmax", items: [[WK.fmt.pct(RM.sigmoid(s[1] - s[0]), 1) + " big move", "c1", true]] }], [[0, [0], 1, [0, 1], "c1"], [1, [0, 1], 2, [0], "c1"]]); } }
  ];
  var frame = WK.frame({ title: "One cell, eight stations", badge: "a real pass" });
  root.appendChild(frame.root);
  var jump = S.map(function (x, i) { return RD.button((i + 1) + " " + x.name, function () { at = i; draw(); }); });
  jump.forEach(function (b) { b.style.padding = "0.25rem 0.6rem"; });
  frame.controls.appendChild(el("div", { class: "rm-wide rm-buttons" }, jump));
  var back = RD.button("Back", function () { at--; draw(); }), next = RD.button("Next station", function () { at++; draw(); }, true), again = RD.button("Start again", function () { at = 0; draw(); });
  frame.controls.appendChild(el("div", { class: "rm-wide rm-buttons" }, back, next, again));
  var holder = el("div", { style: { minHeight: "255px" } }), calc = RD.say();
  frame.body.appendChild(holder); frame.body.appendChild(calc.root);
  var t = RD.table({ head: ["At this station", ""], rows: 4, left: [0, 1], label: "The station in words" });
  ["what exists now", "one number means", "who reads it next", "learned weights"].forEach(function (x, i) { t.set(i, 0, x); t.cell(i, 1).classList.add("rm-wrap"); });
  frame.body.appendChild(t.root);
  frame.note.textContent = "The six labelled days of February 2020 and tonight, 26 February. Shapes and scores were read from Causilo 1.5 Light, package 1.5.1.";
  function draw() {
    var x = S[at];
    jump.forEach(function (b, i) { b.setAttribute("aria-pressed", String(i === at)); });
    WK.clear(holder); holder.appendChild(x.draw()); calc.set(x.calc);
    t.set(0, 1, x.shape); t.set(1, 1, x.one); t.set(2, 1, x.next);
    t.set(3, 1, x.weights ? RD.count(x.weights) + (x.note ? ", " + x.note : "") : x.note || "none");
    back.disabled = !at; next.disabled = at === S.length - 1;
  }
  draw();
});

// ---------------------------------------------------------------------------
// 2. Nudge one cell of 25 February and see who notices.
WK.mount("widget-nudge", function (root) {
  var el = WK.el, D = RM_DATA.causilo.spread, back = true, at = 0;
  var inside = RM_DATA.causilo.columns, SHOW = ["VIX", "today's move", "20-day average move", "today's return"], from = SHOW.map(function (n) { return inside.indexOf(n); });
  var DAYS = ["18 Feb", "19 Feb", "20 Feb", "21 Feb", "24 Feb", "25 Feb", "tonight"];
  var steps = D["with broadcast"];
  var frame = WK.frame({ title: "Nudge the return of 25 February. Who notices?", badge: "measured" });
  root.appendChild(frame.root);
  var way = WK.toggle({ label: "The way back from the row summaries to the cells", value: "on", options: [{ value: "on", label: "open" }, { value: "off", label: "cut" }], onchange: function (v) { back = v === "on"; draw(); } });
  var s = WK.slider({ label: "Watch after", min: 0, max: steps.length - 1, step: 1, value: 0, fmt: function (v) { return name(v); }, oninput: function (v) { at = v; draw(); } });
  way.root.classList.add("rm-wider"); frame.controls.appendChild(way.root); frame.controls.appendChild(s.root);
  var ask = RD.guess({ ask: "With the way back cut, after how many rounds does tonight's VIX notice?", options: [{ value: 1, label: "1" }, { value: 2, label: "2" }, { value: 0, label: "never" }],
    onpick: function (v) { ask.say((v === 0 ? "Right. " : "It never does. ") + "Without the way back, a cell reads only its own column. Cut it and pull the slider to the end."); } });
  frame.body.appendChild(ask.root);
  var t = RD.table({ head: ["Day", "VIX", "move", "20-day average", "return", "row summaries"], rows: 7, label: "How much each list changed" });
  DAYS.forEach(function (d, r) { t.set(r, 0, d); t.row(r).className = r < 6 ? "rm-context" : "rm-query"; });
  frame.body.appendChild(t.root);
  var say = RD.say(); frame.body.appendChild(say.root);
  frame.note.textContent = "We added random numbers to one cell’s list, about as large as the list itself, and ran the real network twice. The table shows by how much each list changed, in percent of its size.";
  function name(i) { var x = steps[i]; return !i ? "the start" : "round " + x.block + ", " + x.stage; }
  function show(v) { var p = 100 * v; return p === 0 ? "0" : p < 0.95 ? p.toFixed(1) + "%" : p.toFixed(0) + "%"; }
  function draw() {
    var x = D[back ? "with broadcast" : "without broadcast"][at], touched = 0;
    x.cells.forEach(function (line, r) {
      from.forEach(function (m, c) {
        var v = line[m], td = t.set(r, c + 1, show(v)), me = r === 5 && c === 3;
        if (v > 0) touched++;
        td.style.background = v > 0 ? RD.tint("c3", 0.08 + 0.42 * Math.min(1, Math.sqrt(v))) : ""; td.style.fontWeight = me ? 700 : 400;
        td.style.boxShadow = me ? "inset 0 0 0 2px var(--w-c3)" : "";
      });
      t.set(r, 5, show(x.cls[r]));
    });
    var vix = x.cells[6][from[0]];
    say.set(!at ? "Only the nudged cell is different." : touched + " of 28 cells noticed. Tonight's VIX " + (vix ? "changed by " + show(vix) + "." : "did not change at all.") + (back ? "" : " The nudge stays in its column" + (x.cls[6] ? ", and only the summaries carry it to the forecast." : ".")));
  }
  draw();
});

// ---------------------------------------------------------------------------
// 3. The regressor: 999 quantiles and what one of them costs.
WK.mount("widget-quantiles", function (root) {
  var el = WK.el, Q = RM_DATA.causilo.quantiles, which = 1, tau = 0.9, real = Q[0].move, mine = null;
  var frame = WK.frame({ title: "How big will the move be?", badge: "a real pass" });
  root.appendChild(frame.root);
  var days = WK.toggle({ label: "Labelled evenings", value: 1, options: [{ value: 0, label: "64" }, { value: 1, label: "771" }], onchange: function (v) { which = v; mine = null; draw(); } });
  var s = WK.slider({ label: "Level", min: 0.05, max: 0.95, step: 0.01, value: tau, fmt: function (v) { return Math.round(100 * v) + "%"; }, oninput: function (v) { tau = v; mine = null; draw(); } });
  var b = WK.slider({ label: "Try a forecast of your own", min: 0, max: 7, step: 0.05, value: 2, fmt: function (v) { return v.toFixed(2) + "%"; }, oninput: function (v) { mine = v; draw(); } });
  [days, s, b].forEach(function (c) { frame.controls.appendChild(c.root); });
  var left = el("div"), right = el("div"); frame.body.appendChild(RD.columns(left, right, [330, 330, 1]));
  var say = RD.say(); frame.body.appendChild(say.root);
  frame.note.textContent = "Left: the quantiles of Causilo 1.5’s regressor for the move of 27 February 2020, 101 of the 999. Right: what a forecast costs at the chosen level, now that we know the move was 4.42%.";
  function draw() {
    var q = Q[which], own, i = 0;
    while (i < q.levels.length - 2 && q.levels[i + 1] < tau) i++;
    var a = q.levels[i], z = q.levels[i + 1]; own = q.values[i] + (q.values[i + 1] - q.values[i]) * (tau - a) / (z - a);
    var f = mine === null ? own : mine, cost = RM.pinball(real, f, tau);
    if (mine === null) RD.place(b, own, own.toFixed(2) + "%");
    WK.clear(left); WK.clear(right);
    var p = RD.plot({ w: 380, h: 270, x: [0, 1], y: [-0.5, 6], xTicks: [0, 0.25, 0.5, 0.75, 1], xFmt: function (v) { return 100 * v + "%"; }, yTicks: [0, 1, 2, 3, 4, 5], yFmt: function (v) { return v + "%"; }, xLabel: "level", yLabel: "size of the move", label: "Quantile curve" });
    left.appendChild(p.svg);
    p.marks.appendChild(WK.h("path", { d: RD.curve(p, q.levels.map(function (l, k) { return [l, q.values[k]]; })), fill: "none", stroke: "c1", "stroke-width": 2.6 }));
    RD.seg(p.marks, p.box.x0, p.sy(real), p.box.x1, p.sy(real), { stroke: "c3", width: 2, dash: "5 5" });
    p.over.appendChild(RD.label(p.sx(0.03), p.sy(real) - 7, "what happened, 4.42%", { fill: "c3" }));
    p.marks.appendChild(WK.h("circle", { cx: p.sx(tau), cy: p.sy(own), r: 6, fill: "c1" }));
    var r = RD.plot({ w: 380, h: 270, x: [0, 7], y: [0, 4.5], xTicks: [0, 2, 4, 6], xFmt: function (v) { return v + "%"; }, yTicks: [0, 1, 2, 3, 4], xLabel: "forecast", yLabel: "cost", label: "Cost of a forecast at this level" });
    right.appendChild(r.svg);
    r.marks.appendChild(WK.h("path", { d: RD.curve(r, [[0, RM.pinball(real, 0, tau)], [real, 0], [7, RM.pinball(real, 7, tau)]]), fill: "none", stroke: "ink", "stroke-width": 2.2 }));
    r.marks.appendChild(WK.h("circle", { cx: r.sx(f), cy: r.sy(cost), r: 6, fill: mine === null ? "c1" : "c4" }));
    r.over.appendChild(RD.label(r.sx(real) + 6, r.sy(0) - 24, "4.42%", { fill: "c3" }));
    var under = f < real;
    say.set((mine === null ? "Causilo's " + Math.round(100 * tau) + "% quantile is " + own.toFixed(2) + "%: it gives a chance of " + Math.round(100 * tau) + "% that the move stays under that. " : "Your forecast is " + f.toFixed(2) + "%. ") +
      "The move was " + Math.abs(real - f).toFixed(2) + " points " + (under ? "higher" : "lower") + ", and at this level every point " + (under ? "too low costs " + tau.toFixed(2) : "too high costs " + (1 - tau).toFixed(2)) + ". The cost is " + cost.toFixed(2) + ".");
  }
  draw();
});

// ---------------------------------------------------------------------------
// 4. Averaging two forecasts in two ways.
WK.mount("widget-average", function (root) {
  var a = 0.8, b = 0.5, frame = WK.frame({ title: "Two estimators disagree. What is the average?", badge: "arithmetic, not a model" });
  root.appendChild(frame.root);
  function slide(label, v, set) { var s = WK.slider({ label: label, min: 1, max: 99, step: 1, value: v, fmt: function (x) { return x + "%"; }, oninput: function (x) { set(x / 100); draw(); } }); frame.controls.appendChild(s.root); }
  slide("The first says", 80, function (v) { a = v; }); slide("The second says", 50, function (v) { b = v; });
  var t = RD.table({ head: ["", "First", "Second", "Average", "As a chance"], rows: 2, label: "Two averages" });
  t.set(0, 0, "average the chances"); t.set(1, 0, "average the scores z (Causilo)");
  frame.body.appendChild(t.root); var say = RD.say(); frame.body.appendChild(say.root);
  function draw() {
    var za = RM.logit(a), zb = RM.logit(b), m = (a + b) / 2, g = RM.sigmoid((za + zb) / 2);
    [[a, b, m, m], [za, zb, (za + zb) / 2, g]].forEach(function (v, i) { v.forEach(function (x, j) { t.set(i, j + 1, i && j < 3 ? RD.num(x, 2) : WK.fmt.pct(x, 1)); }); });
    say.set(Math.abs(m - g) < 0.0005 ? "Both ways agree here." : "Averaging the scores gives " + (Math.abs(g - 0.5) > Math.abs(m - 0.5) ? "more" : "less") + " weight to the surer of the two estimators: " + WK.fmt.pct(g, 1) + " instead of " + WK.fmt.pct(m, 1) + ".");
  }
  draw();
});

// ---------------------------------------------------------------------------
// 5. The same network in practice and on your table.
WK.mount("widget-lives", function (root) {
  var el = WK.el, practice = true, frame = WK.frame({ title: "The same network, twice", badge: "a drawing" });
  root.appendChild(frame.root);
  var pick = WK.toggle({ label: "Show the network", value: "practice", options: [{ value: "practice", label: "in practice" }, { value: "yours", label: "on your table" }], onchange: function (v) { practice = v === "practice"; draw(); } });
  frame.controls.appendChild(pick.root);
  var holder = el("div"), say = RD.say(); frame.body.appendChild(holder); frame.body.appendChild(say.root);
  function draw() {
    WK.clear(holder);
    holder.appendChild(practice ? flow("In practice: a recipe makes the table and the hidden answers, and the loss changes the weights", 200, [
      { x: 80, title: "a hidden recipe", items: [["arrows", "c6"], ["functions", "c6"], ["luck", "c6"]] },
      { x: 270, w: 150, title: "makes the table", items: [["rows with answers", "c5"], ["question rows", "c4"], ["hidden answers", "c3"]] },
      { x: 480, title: "network", items: [["275 M weights", "c1", true]] },
      { x: 675, title: "scorer", items: [["forecasts", "c1"], ["loss", "c3"]] }],
      [[0, [0, 1, 2], 1, [0, 1, 2], "c6"], [1, [0, 1], 2, [0], "c5"], [2, [0], 3, [0], "c1"], [1, [2], 3, [1], "c3", "4 4"], [3, [1], 2, [0], "c3", "4 4"]])
      : flow("On your table: the world is unknown, there is no loss, and the weights are frozen", 200, [
      { x: 80, title: "the world", items: [["unknown", null]] },
      { x: 270, w: 150, title: "your table", items: [["rows with answers", "c5"], ["question rows", "c4"]] },
      { x: 480, title: "network", items: [["275 M weights, frozen", "c1", true]] },
      { x: 675, title: "you get", items: [["forecasts", "c1", true]] }],
      [[0, [0], 1, [0, 1], "muted", "2 5"], [1, [0, 1], 2, [0], "c5"], [2, [0], 3, [0], "c1"]]));
    say.set(practice ? "Solid arrows carry the table. Dashed amber arrows belong to the scorer: the hidden answers reach the loss, and the loss changes the weights. The network never gets the recipe."
      : "The recipe, the hidden answers, the loss and the change of weights are gone. What is left is a table, a frozen network and a forecast.");
  }
  draw();
});
