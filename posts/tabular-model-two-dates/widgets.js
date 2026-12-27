/* widgets.js -- the market clock of "Every Row Has Two Dates".
 * Real sessions of February 2020 (RM_DATA.days). Moving the clock fills one answer and
 * adds one row. The drawing parts are in series/tabular-model/widgets/draw.js (RD).
 */
"use strict";

WK.mount("widget-clock", function (root) {
  var el = WK.el, h = WK.h, days = RM_DATA.days.days, WED = 6;
  var state = { now: WED, rule: 1, leak: false };
  var names = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];
  var full = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];

  function day(iso) { return new Date(iso + "T12:00:00Z"); }
  function short(iso) { var d = day(iso); return names[d.getUTCDay()] + " " + d.getUTCDate() + (d.getUTCMonth() === 1 ? " Feb" : " Mar"); }
  function long(iso) { var d = day(iso); return full[d.getUTCDay()] + " " + d.getUTCDate() + (d.getUTCMonth() === 1 ? " February" : " March"); }
  function answer(i) { return Math.abs(days[i].next) >= state.rule ? 1 : 0; }

  var frame = WK.frame({ title: "The market clock", badge: "real closes, February 2020" });
  root.appendChild(frame.root);

  // ---- the guess
  var ask = RD.guess({ ask: "It is Wednesday evening. When Thursday's close arrives, which row gets its answer?",
    options: [{ value: "wed", label: "Wednesday's" }, { value: "thu", label: "Thursday's" }],
    onpick: function (_, label) { ask.say("You said " + label + ". Now press Next evening."); } });
  frame.body.appendChild(ask.root);

  // ---- controls
  var back = RD.button("Previous evening", function () { go(state.now - 1); });
  var next = RD.button("Next evening", function () { go(state.now + 1); }, true);
  var reset = RD.button("Start again", function () {
    state.now = WED; rule.set(1, true); state.rule = 1; leak.set(false, true); state.leak = false; ask.reset();
    draw("It is Wednesday evening again. Six rows are finished and one is not.");
  });
  var rule = WK.toggle({ label: "What counts as a big move", value: 1,
    options: [0.5, 1, 1.5, 2].map(function (v) { return { value: v, label: v + "%" }; }),
    onchange: function (v) {
      var before = answers(); state.rule = v;
      var moved = answers().filter(function (a, i) { return a !== before[i]; }).length;
      draw("A big move is now " + v + "% or more. " + (moved ? moved + (moved === 1 ? " answer" : " answers") + " changed" : "Not one answer changed") +
        ". The features are the same, because no feature uses the rule.");
    } });
  var leak = WK.check({ label: "Use the next close too early", value: false, onchange: function (on) {
    state.leak = on;
    draw(on ? "The last row now has an answer. It came from the close of " + long(days[state.now].known) +
      ", and that close does not exist yet. A model given this row is told tomorrow's answer."
      : "The last answer is blank again, as it has to be tonight.");
  } });
  frame.controls.appendChild(el("div", { class: "rm-wide rm-buttons" }, back, next, reset));
  frame.controls.appendChild(rule.root);
  frame.controls.appendChild(leak.root);

  // ---- the calendar strip: a tick per calendar day, a dot per session
  var W = 720, strip = WK.svg(W, 76, { "aria-label": "A calendar from 18 February to 2 March 2020 with the trading sessions, tonight, and the weekends without trading" });
  var first = day(days[0].date), sx = function (iso) { return 36 + Math.round((day(iso) - first) / 864e5) * 49.5; };
  strip.appendChild(h("line", { x1: 20, x2: W - 14, y1: 40, y2: 40, stroke: "rule", "stroke-width": 2 }));
  ["2020-02-22", "2020-02-29"].forEach(function (d) {
    strip.appendChild(h("rect", { x: sx(d) - 22, y: 28, width: 94, height: 24, rx: 6, fill: "paper" }));
    strip.appendChild(RD.text(sx(d) + 25, 44, "weekend", { anchor: "middle", fill: "muted" }));
  });
  var sessions = days.map(function (d) { return d.date; }).concat(days[days.length - 1].known);
  var dots = sessions.map(function (d) {
    var c = h("circle", { cx: sx(d), cy: 40, r: 6, stroke: "ink", "stroke-width": 1.6 });
    strip.appendChild(c);
    strip.appendChild(RD.text(sx(d), 68, short(d).replace(" Feb", "").replace(" Mar", ""), { anchor: "middle", fill: "muted" }));
    return c;
  });
  var tonight = RD.text(0, 16, "tonight", { anchor: "middle", weight: 700 });
  strip.appendChild(tonight);
  frame.body.appendChild(strip);

  // ---- the table
  var table = RD.table({ head: ["Evening", "VIX", "Today’s move, %", "Next move, %", "Big move?", "Answer known on", "Role"],
    rows: days.length, left: [0, 5, 6], label: "The rows that exist tonight" });
  frame.body.appendChild(table.root);
  var say = RD.say(); frame.body.appendChild(say.root);

  var tiles = [RD.tile({ token: "c5", label: "context features" }), RD.tile({ token: "c5", label: "context answers" }),
    RD.tile({ token: "c4", label: "query features" })];
  tiles.forEach(function (t) { frame.stats.appendChild(t.root); });
  frame.note.textContent = "The three numbers at the bottom count rows and columns: 6 × 4 is six rows with four features each. " +
    "The table shows two of the four. Closes: S&P 500 and VIX, from FRED.";

  function answers() { return days.slice(0, state.now + (state.leak ? 1 : 0)).map(function (_, i) { return answer(i); }); }
  function blank() { return el("span", { class: "rm-blank", text: "?" }); }

  function go(to) {
    var forward = to > state.now; state.now = Math.max(0, Math.min(days.length - 1, to));
    var i = state.now, was = i - 1;
    if (forward) {
      var size = Math.abs(days[was].next).toFixed(3) + "%";
      draw("The close of " + long(days[i].date) + " is in. It finishes the row of " + long(days[was].date) + ": the index moved " + size +
        ", so the answer is " + answer(was) + ". The row of " + long(days[i].date) + (state.leak ? " should start with a blank, but the box is still ticked, so the close of " + long(days[i].known) + " is already in it." : " starts with a blank."));
      if (ask.get()) ask.say(ask.get() === "wed" && was === WED ? "You said Wednesday's, and that is the row that got its answer. Thursday's row has only just begun."
        : ask.get() === "thu" && was === WED ? "You said Thursday's. But Thursday's row asks about Friday, so its answer is not known yet. Thursday's close finished Wednesday's row."
        : "");
    } else draw("One evening back. The answer of " + long(days[i].date) + " is unknown again" + (state.leak ? ", but the box is still ticked and shows it anyway." : "."));
  }

  function draw(message) {
    var now = state.now;
    days.forEach(function (d, i) {
      var tr = table.row(i), query = i === now;
      tr.style.display = i > now ? "none" : "";
      tr.className = query ? "rm-query" : "rm-context";
      table.set(i, 0, short(d.date));
      table.set(i, 1, d.vix.toFixed(2));
      table.set(i, 2, RD.signed(d.today, 3));
      table.set(i, 3, query ? (state.leak ? el("span", { class: "rm-leak", text: RD.signed(d.next, 3) }) : blank()) : RD.signed(d.next, 3));
      table.set(i, 4, query ? (state.leak ? el("span", { class: "rm-leak", text: String(answer(i)) }) : blank())
        : answer(i) ? el("span", { class: "rm-one", text: "1" }) : "0");
      table.set(i, 5, query && state.leak ? el("span", { class: "rm-leak", text: short(d.known) + ", too late" }) : short(d.known));
      table.set(i, 6, query ? "query" : "context");
    });
    dots.forEach(function (c, i) {
      c.style.fill = i === now ? "var(--w-c4)" : i < now ? "var(--w-c5)" : "var(--w-surface)";
      c.style.strokeDasharray = i > now ? "3 3" : "none";
    });
    tonight.setAttribute("x", sx(days[now].date));
    back.disabled = now === 0; next.disabled = now === days.length - 1;
    var n = now + (state.leak ? 1 : 0);
    tiles[0].set(n + " × 4"); tiles[1].set(String(n)); tiles[2].set("1 × 4");
    say.set(message || "");
  }
  draw("It is Wednesday 26 February 2020. Six rows are finished. Wednesday's own row has its features, and a blank where the answer goes.");
});
