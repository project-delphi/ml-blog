/* widgets.js -- whom a cell can hear, and what the reading costs, for "A Cell Asks Its
 * Column, Then Its Row". The spread of the numbers is worked out live by RM.walk, and the
 * counts by RM.costs. The table is the real one of February 2020 (RM_DATA.days).
 */
"use strict";

// ---------------------------------------------------------------------------
// 1. Follow one cell through three ways of reading a table.
WK.mount("widget-reach", function (root) {
  var el = WK.el, plan = "report", at = 0, pick = [6, 0], steps = RM.walk(plan), need = reach();
  var data = RM_DATA.days.days.slice(0, 7), COLS = ["VIX", "size of move, %", "20-day average, %", "return, %", "big next?"];
  var WORDS = {
    keep: { start: "35 lists, one per cell. The answers are a column of their own, and tonight's blank answer gets a list too.",
      row: "Every cell reads the other cells of its own row, answers included.",
      column: "Every cell reads the labelled cells of its own column.",
      again: "The same again, and so on for many rounds. No cell is ever given up. At the end, the forecast is read off tonight's blank cell." },
    early: { start: "28 lists, one per cell. The answers wait outside.",
      column: "Every cell reads down its own column.",
      squeeze: "Four summaries read each row, and together they become its one list. The cells are gone. Only now is each answer added to its row.",
      meet: "The rows read the six labelled rows. From tonight's row comes the forecast." },
    report: { start: "28 lists, one per cell. A cell of a labelled row also carries the answer of its row.",
      column: "Every cell reads down its own column, from the labelled rows only.",
      row: "Four summaries read each row, and then report back to its cells.",
      again: "Round 2: the same again, but now every cell already knows its row and its column. Rounds 3 to 7 go the same way.",
      last: "Round 8, the last one, starts by reading down the columns once more.",
      squeeze: "At the end of round 8 the summaries do not report back. They become the one list of their row, and the cells are gone.",
      meet: "The rows read the six labelled rows, 24 times over. From tonight's row comes the forecast." } };
  var NAMES = { start: "the start", column: "reading down the columns", row: "reading along the rows", squeeze: "squeezing the rows", meet: "rows reading rows" };
  var frame = WK.frame({ title: "Whose numbers has this cell heard?", badge: "worked out live" });
  root.appendChild(frame.root);
  var toggle = WK.toggle({ label: "The plan", value: plan, options: [{ value: "keep", label: "keep every cell" }, { value: "early", label: "squeeze early" }, { value: "report", label: "summaries report back" }],
    onchange: function (v) { plan = v; steps = RM.walk(v); need = reach(); at = 0; ask.reset(); if (v !== "keep" && pick[1] === 4) pick = [6, 0]; draw(); } });
  toggle.root.classList.add("rm-wider"); frame.controls.appendChild(toggle.root);
  var back = RD.button("Back", function () { at--; draw(); }), next = RD.button("Next step", function () { at++; draw(); }, true), again = RD.button("Start again", function () { at = 0; pick = [6, 0]; ask.reset(); draw(); });
  frame.controls.appendChild(RD.buttons(back, next, again));
  var ask = RD.guess({ ask: "With this plan, after how many steps has tonight's VIX heard every number in the table?", options: [1, 2, 3, 8].map(function (n) { return { value: n, label: String(n) }; }),
    onpick: function () { if (at >= need) judge(); else ask.say("Noted. Now step through the plan."); } });
  frame.body.appendChild(ask.root);
  var t = RD.table({ head: ["Day"].concat(COLS), rows: 7, label: "The table. Shaded numbers have reached the one you follow" });
  var cells = data.map(function (d, r) {
    t.row(r).className = r < 6 ? "rm-context" : "rm-query";
    t.set(r, 0, r < 6 ? +d.date.slice(8) + " Feb" : "tonight, 26 Feb");
    var words = [d.vix.toFixed(2), Math.abs(d.today).toFixed(2), d.trailing.toFixed(2), RD.signed(d.today, 2), r < 6 ? String(Math.abs(d.next) >= 1 ? 1 : 0) : "?"];
    return words.map(function (w, c) {
      var b = el("button", { type: "button", class: "rm-cell", style: { minWidth: "4.4rem" }, text: w, onclick: function () { pick = [r, c]; draw(); } });
      t.set(r, c + 1, b); return b;
    });
  });
  frame.body.appendChild(t.root);
  var tiles = [RD.tile({ token: "c5", label: "numbers heard, of 34" }), RD.tile({ label: "step" }), RD.tile({ token: "c1", label: "lists in memory" })];
  frame.body.appendChild(el("div", { class: "widget-stats" }, tiles.map(function (x) { return x.root; })));
  var say = RD.say(); frame.body.appendChild(say.root);
  frame.note.textContent = "Press a cell to follow another one. Shaded means that the number can have had an influence, not that it had a large one.";

  // The first step after which tonight's VIX, or the list of its row, has heard all 34.
  function reach() { for (var i = 0; ; i++) if (Object.keys(steps[i].cells ? steps[i].cells[6][0] : steps[i].rows[6]).length === 34) return i; }
  function judge() {
    if (ask.get()) ask.say((ask.get() === need ? "Right: " : "It takes ") + need + ". " + (plan === "report" ? "One step down the column, one along the row."
      : plan === "keep" ? "One step along the row, one down the column." : "The answers join their rows only at the squeeze, and the rows read each other after that. By then the VIX is part of its row's one list."));
  }
  function draw() {
    var s = steps[at], gone = !s.cells, heard = gone ? s.rows[pick[0]] : s.cells[pick[0]][pick[1]], n = Object.keys(heard).length;
    cells.forEach(function (line, r) {
      line.forEach(function (b, c) {
        var id = 5 * r + c, hit = !!heard[id], me = gone ? r === pick[0] : r === pick[0] && c === pick[1];
        b.style.background = hit ? RD.tint("c5", 0.3) : ""; b.style.fontWeight = hit ? 700 : 400;
        b.style.outline = me ? "3px solid var(--w-c4)" : "";
        b.disabled = plan !== "keep" && c === 4;
        b.setAttribute("aria-label", COLS[c] + " " + b.textContent + (hit ? ", heard" : ", not heard") + (me ? ", followed" : ""));
      });
    });
    var known = at && s.kind !== "squeeze" && s.kind !== "meet" && steps.slice(1, at).some(function (x) { return x.kind === s.kind; });
    tiles[0].set(String(n)); tiles[1].set(at + " of " + (steps.length - 1)); tiles[2].set(gone ? "7, one per row" : (plan === "keep" ? 35 : 28) + ", one per cell");
    say.set((at ? "Step " + at + ", " + NAMES[s.kind] + ". " : "") + (known ? (WORDS[plan].last && steps[at + 1].kind === "squeeze" ? WORDS[plan].last : WORDS[plan].again) : WORDS[plan][s.kind]));
    back.disabled = at === 0; next.disabled = at === steps.length - 1;
    if (at >= need) judge();
  }
  draw();
});

// ---------------------------------------------------------------------------
// 2. How many pairs are compared.
WK.mount("widget-cost", function (root) {
  var el = WK.el, n = 6, f = 4, m = 8;
  var frame = WK.frame({ title: "How many pairs does one vote compare?", badge: "exact counts" });
  root.appendChild(frame.root);
  function slider(label, lo, hi, v, fmt, set) { var s = WK.slider({ label: label, min: lo, max: hi, step: 1, value: v, fmt: fmt, oninput: function (x) { set(x); draw(); } }); frame.controls.appendChild(s.root); return s; }
  function power(v) { return RD.count(Math.pow(2, v)); }
  var sn = slider("Rows, N", 3, 14, n, power, function (v) { n = v; });
  var sf = slider("Columns, F", 1, 128, f, String, function (v) { f = v; });
  var sm = slider("Summaries per column, M", 2, 9, m, power, function (v) { m = v; });
  function preset(a, b, c) { return function () { n = a; f = b; m = c; sn.set(a); sf.set(b); sm.set(c); draw(); }; }
  frame.controls.appendChild(el("div", { class: "rm-wide rm-buttons" }, RD.button("Our market table", preset(6, 4, 8)), RD.button("16,384 rows, 100 columns", preset(14, 100, 8))));
  var ask = RD.guess({ ask: "We double the columns from 4 to 8. What does the count for “columns, then rows” do?", options: [{ value: "two", label: "it doubles" }, { value: "more", label: "a bit more than double" }, { value: "four", label: "times four" }],
    onpick: function (v) { ask.say((v === "more" ? "Right. " : "It goes up 2.1 times. ") + "With 64 rows: 4 × 64² + 64 × 4² = 17,408, and 8 × 64² + 64 × 8² = 36,864. The first part doubles and the second goes up four times."); } });
  frame.body.appendChild(ask.root);
  var t = RD.table({ head: ["Who reads whom", "Pairs compared", "", "Against columns, then rows"], rows: 4, left: [0, 2], label: "Pairs compared" });
  var KEYS = ["all", "axes", "summaries", "rows"], NAMES = ["every cell reads every cell", "columns, then rows, directly", "columns, then rows, through summaries", "rows only, after squeezing"];
  var bars = KEYS.map(function (k, i) { var b = RD.bar(["c4", "c5", "c1", "c6"][i]); t.set(i, 0, NAMES[i]); t.set(i, 2, b.root); return b; });
  frame.body.appendChild(t.root);
  var say = RD.say(); frame.body.appendChild(say.root);
  frame.note.textContent = "The bars are on a log scale: one tenth of the width is a factor of 20. The counts are for one vote of one round. They are not running times.";
  function times(v) { return v >= 10 ? RD.count(v) + "×" : v >= 0.095 ? v.toFixed(1) + "×" : "1/" + RD.count(1 / v); }
  function draw() {
    var N = Math.pow(2, n), M = Math.pow(2, m), c = RM.costs(N, f, M, 4), top = Math.log(1e13);
    KEYS.forEach(function (k, i) { t.set(i, 1, RD.count(c[k])); bars[i].set(Math.log(c[k]) / top); t.set(i, 3, k === "axes" ? "1" : times(c[k] / c.axes)); });
    var w = RM.weighUp(N, f, M, 4), each = RD.count(2 * M) + " comparisons for each cell";
    say.set("Down a column, " + (w.column > 0 ? "the summaries are dearer: " + each + ", where reading directly takes " + RD.count(N)
      : w.column < 0 ? "the summaries save work: " + each + ", where reading directly takes " + RD.count(N) : "both ways cost the same: " + each)
      + ". " + (w.all && w.column && w.all !== w.column ? "But with the rows added" : "With the rows added") + ", they compare " + (w.all > 0 ? "more pairs" : w.all < 0 ? "fewer pairs" : "about as many pairs") + " in all.");
  }
  draw();
});
