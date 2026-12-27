/* widgets.js -- the six edits and the permission table of "Which Shuffles Does a Model
 * Notice?". The forecasts are recorded: RM_DATA.causilo.symmetries, from
 * series/tabular-model/python/causilo_lab.py. The cells are shown by name, not by value.
 */
"use strict";

// ---------------------------------------------------------------------------
// 1. Six edits to one real table, two models.
WK.mount("widget-edits", function (root) {
  var el = WK.el, S = {}, done = {}, edit = "reverse whole rows", run = false;
  RM_DATA.causilo.symmetries.forEach(function (r) { S[r.edit] = r; });
  // each edit as [row names, answer names, column order for the examples, column order for tonight]
  var COLS = ["VIX", "move size", "20-day avg", "return"], OWN = [0, 1, 2, 3], SWAP = [1, 0, 2, 3];
  var E = {
    "reverse whole rows": { rows: [64, 63, 2, 1], y: [64, 63, 2, 1], c: OWN, q: OWN, label: "reverse the rows",
      kept: "Every row still has its own answer. Only the order of the rows changed." },
    "shuffle the labels only": { rows: [1, 2, 63, 64], y: [38, 5, 21, 50], c: OWN, q: OWN, label: "shuffle the answers",
      kept: "The features stay, and there are still 10 big moves among 64 days. But the answers now sit beside the wrong days." },
    "copy the last row": { rows: [1, 2, 63, 64, 64], y: [1, 2, 63, 64, 64], c: OWN, q: OWN, label: "copy the last row",
      kept: "No new fact. One day is in the table twice." },
    "swap two columns everywhere": { rows: [1, 2, 63, 64], y: [1, 2, 63, 64], c: SWAP, q: SWAP, label: "swap two columns",
      kept: "Every number is still in the column of its kind. The first two columns changed places, for the 64 days and for tonight." },
    "swap two columns in the query only": { rows: [1, 2, 63, 64], y: [1, 2, 63, 64], c: OWN, q: SWAP, label: "swap them for tonight only",
      kept: "The 64 days are as before. For tonight, the VIX sits where the move should be, and the other way round." }
  };
  var frame = WK.frame({ title: "Rearrange one real table", badge: "recorded forecasts" });
  root.appendChild(frame.root);
  var pick = WK.toggle({ label: "The edit", value: edit, options: Object.keys(E).map(function (k) { return { value: k, label: E[k].label }; }),
    onchange: function (v) { edit = v; run = false; ask.reset(); draw(); } });
  pick.root.classList.add("rm-wide"); frame.controls.appendChild(pick.root);
  var ask = RD.guess({ ask: "Whose forecast will change by more than one point?", options: [{ value: "none", label: "nobody's" }, { value: "small", label: "only the small reader's" },
    { value: "big", label: "only Causilo's" }, { value: "both", label: "both" }], onpick: function () { if (run) judge(); else ask.say("Noted. Run both models."); } });
  frame.body.appendChild(ask.root);
  var holder = el("div"); frame.body.appendChild(holder);
  var go = RD.button("Run both models", function () { run = true; done[edit] = true; draw(); }, true);
  frame.body.appendChild(RD.buttons(go));
  var say = RD.say(); frame.body.appendChild(say.root);
  var t = RD.table({ head: ["Forecast for 11 December 2025", "Before", "After", "Change"], rows: 2, label: "Forecasts before and after the edit" });
  t.set(0, 0, "the small reader (1,473 weights)"); t.set(1, 0, "Causilo 1.5 Light (275 million)");
  frame.body.appendChild(t.root);
  frame.note.textContent = "The table is the evening of 10 December 2025 with the 64 evenings before it. We show the names of its cells: VIX 63 is the VIX of day 63, and answer 63 is what followed that day.";

  function truth() { var r = S[edit], o = S.original, a = Math.abs(r.reader - o.reader) > 0.01, b = Math.abs(r.causilo - o.causilo) > 0.01; return a && b ? "both" : a ? "small" : b ? "big" : "none"; }
  function judge() { var names = { none: "nobody's", small: "only the small reader's", big: "only Causilo's", both: "both" };
    if (ask.get()) ask.say((ask.get() === truth() ? "You were right: " : "It was ") + names[truth()] + "."); }
  function draw() {
    var e = E[edit], n = e.rows.length, r = S[edit], o = S.original;
    WK.clear(holder);
    var g = RD.table({ head: ["Day"].concat(e.c.map(function (c) { return COLS[c]; }), ["Answer"]), rows: n + 2, left: [0], label: "The table after the edit" });
    var home = [1, 2, 63, 64];
    function cell(row, col, text, moved) { g.set(row, col, moved ? el("span", { class: "rm-leak", text: text }) : text); }
    e.rows.forEach(function (d, i) {
      var at = i < 2 ? i : i + 1, movedRow = edit === "reverse whole rows" || (edit === "copy the last row" && i === 4);
      g.row(at).className = "rm-context";
      cell(at, 0, "day " + d, movedRow);
      e.c.forEach(function (c, j) { cell(at, j + 1, COLS[c] + " " + d, c !== j); });
      cell(at, 5, "answer " + e.y[i], e.y[i] !== d);
    });
    for (var j = 0; j < 6; j++) g.set(2, j, "…");
    g.row(n + 1).className = "rm-query"; g.set(n + 1, 0, "tonight");
    e.q.forEach(function (c, k) { cell(n + 1, k + 1, COLS[c], c !== k); });
    g.set(n + 1, 5, el("span", { class: "rm-blank", text: "?" }));
    holder.appendChild(g.root);
    [["reader", 0], ["causilo", 1]].forEach(function (m) {
      t.set(m[1], 1, WK.fmt.pct(o[m[0]], 1)); t.set(m[1], 2, run ? WK.fmt.pct(r[m[0]], 1) : "?");
      t.set(m[1], 3, run ? (Math.abs(r[m[0]] - o[m[0]]) < 5e-7 ? "none" : RD.signed(100 * (r[m[0]] - o[m[0]]), 1) + " points") : "");
    });
    go.disabled = run;
    say.set(e.kept + (run ? " " + ({ none: "Neither forecast moved by more than a point.", small: "The small reader's forecast moved. Causilo's did not.", big: "Causilo's forecast moved. The small reader's hardly did.", both: "Both forecasts moved." })[truth()] : ""));
    if (run) judge();
  }
  draw();
});

// ---------------------------------------------------------------------------
// 2. Who may read whom: a permission table for attention.
WK.mount("widget-mask", function (root) {
  var el = WK.el, names = ["day 1", "day 2", "day 3", "tonight A", "tonight B"], legal, on;
  function good() { return names.map(function (_, i) { return names.map(function (_, j) { return j < 3; }); }); }
  legal = good(); on = good();
  var frame = WK.frame({ title: "Who may read whom?", badge: "live check" });
  root.appendChild(frame.root);
  frame.controls.appendChild(el("div", { class: "rm-wide rm-buttons" }, RD.button("The usual rule", function () { on = good(); draw("Everybody reads the days with answers, and nobody reads a question."); }),
    RD.button("Let everybody read everybody", function () { on = names.map(function () { return names.map(function () { return true; }); }); draw(); }),
    RD.button("Close every door for tonight A", function () { on = good(); on[3] = [false, false, false, false, false]; draw(); })));
  var t = RD.table({ head: ["reads ↓  is read →"].concat(names), rows: 5, label: "Permissions" });
  var cells = names.map(function (n, i) {
    t.set(i, 0, n); t.row(i).className = i < 3 ? "rm-context" : "rm-query";
    return names.map(function (m, j) {
      var b = el("button", { type: "button", class: "rm-cell", style: { minWidth: "4.2rem" }, onclick: function () { on[i][j] = !on[i][j]; draw(); } });
      t.set(i, j + 1, b); return b;
    });
  });
  frame.body.appendChild(t.root);
  var say = RD.say(); frame.body.appendChild(say.root);
  frame.note.textContent = "Press a cell to open or close it. A closed cell gets a score of minus infinity before the softmax, so its weight is 0.";
  function cap(s) { return s.charAt(0).toUpperCase() + s.slice(1); }
  function draw(message) {
    var wrong = [], empty = [];
    names.forEach(function (n, i) {
      names.forEach(function (m, j) {
        var b = cells[i][j], bad = on[i][j] && !legal[i][j];
        b.textContent = on[i][j] ? "may read" : "closed"; b.setAttribute("aria-pressed", String(on[i][j]));
        b.setAttribute("aria-label", n + (on[i][j] ? " may read " : " may not read ") + m);
        b.style.background = on[i][j] ? RD.tint(bad ? "c3" : "c5", 0.22) : ""; b.style.borderColor = bad ? "var(--w-c3)" : ""; b.style.color = on[i][j] ? "" : "var(--w-muted)";
        if (bad) wrong.push([i, j]);
      });
      if (!on[i].some(Boolean)) empty.push(n);
    });
    if (message) { say.set(message); return; }
    var other = wrong.filter(function (w) { return w[0] >= 3 && w[0] !== w[1]; })[0], self = wrong.filter(function (w) { return w[0] === w[1]; })[0], day = wrong.filter(function (w) { return w[0] < 3; })[0];
    say.set(empty.length ? cap(empty.join(" and ")) + " may read nothing. All scores are minus infinity, the weights would be 0 divided by 0, and the forecast is not a number. Code has to catch this case."
      : other ? cap(names[other[0]]) + " may read " + names[other[1]] + ". Now the forecast for one question depends on which other questions you happened to ask. Ask them one at a time, and you get another answer."
      : day ? cap(names[day[0]]) + " may read " + names[day[1]] + ", a row without an answer. The examples now shift with the questions, and so does every forecast."
      : self ? cap(names[self[0]]) + " may read itself. That is harmless, since its answer is not in the table. But its weight adds no evidence."
      : "Everybody reads only days with answers. The forecast for one question does not depend on the others.");
  }
  draw("Everybody reads the days with answers, and nobody reads a question.");
});

// ---------------------------------------------------------------------------
// 3. Shuffling the closes before the moves are worked out. The levels are the real daily
//    changes of RM_DATA.days, chained from 100 on 18 February 2020.
WK.mount("widget-prices", function (root) {
  var el = WK.el, days = RM_DATA.days.days.slice(0, 7), seed = 0, order = null;
  var level = [100], home = days.map(function (_, i) { return i; });
  for (var i = 1; i < 7; i++) level.push(level[i - 1] * (1 + days[i].today / 100));
  var name = days.map(function (d) { return +d.date.slice(8) + " Feb"; });
  var frame = WK.frame({ title: "Shuffle the closes first, then work out the moves", badge: "real changes" });
  root.appendChild(frame.root);
  frame.controls.appendChild(el("div", { class: "rm-wide rm-buttons" },
    RD.button("As it happened", function () { order = home; draw(); }),
    RD.button("Shuffle the closes", function () { order = mix(); draw(); }, true)));
  var holder = el("div"); frame.body.appendChild(holder);
  var t = RD.table({ head: ["Place"].concat(["1st", "2nd", "3rd", "4th", "5th", "6th", "7th"]), rows: 2, label: "Closes in this order, and the moves between them" });
  t.set(0, 0, "day"); t.set(1, 0, "move from the place before"); frame.body.appendChild(t.root);
  var say = RD.say(); frame.body.appendChild(say.root);
  frame.note.textContent = "The close of the S&P 500 on 18 February 2020 is set to 100. The other levels follow from the index’s real daily changes.";
  function mix() {
    var r = RM.rng(++seed), a = home.slice();
    for (var i = 6; i > 0; i--) { var j = Math.floor(r() * (i + 1)), x = a[i]; a[i] = a[j]; a[j] = x; }
    return a;
  }
  function draw() {
    WK.clear(holder);
    var p = RD.plot({ w: 720, h: 210, x: [0.6, 7.4], y: [90, 102], xTicks: home.map(function (i) { return i + 1; }), xFmt: function (v) { return name[order[v - 1]]; }, yTicks: [90, 95, 100], yLabel: "close", label: "Seven closes in the chosen order" });
    holder.appendChild(p.svg);
    p.marks.appendChild(WK.h("path", { d: RD.curve(p, order.map(function (o, i) { return [i + 1, level[o]]; })), fill: "none", stroke: "c5", "stroke-width": 2.5 }));
    var big = 0, most = 0, real = 0;
    order.forEach(function (o, i) {
      p.marks.appendChild(WK.h("circle", { cx: p.sx(i + 1), cy: p.sy(level[o]), r: 5, fill: "c5" }));
      t.set(0, i + 1, name[o]);
      if (!i) { t.set(1, 1, "–"); return; }
      var m = 100 * (level[o] / level[order[i - 1]] - 1);
      if (o === order[i - 1] + 1) real++;
      if (Math.abs(m) >= 1) big++;
      if (Math.abs(m) > Math.abs(most)) most = m;
      t.set(1, i + 1, Math.abs(m) >= 1 ? el("span", { class: "rm-one", text: RD.signed(m, 1) + "%" }) : RD.signed(m, 1) + "%");
    });
    say.set(big + " of 6 moves are big. The largest is " + RD.signed(most, 1) + "%. " + (order === home ? "This is what the market did." : "The seven closes are all real, but " + (real ? "only " + real : "none") + " of these six moves took place."));
  }
  order = home; draw();
});
