/* widgets.js -- a thousand replies and what a judge makes of them, for "Who Checks the
 * Judge?". The first judge has the rates we measured on the drawer: 14 of 17 and 5 of 39.
 */
"use strict";

WK.mount("widget-thousand", function (root) {
  var el = WK.el, BAD = [5, 10, 20, 50, 100, 200, 300, 400, 500], N = 1000;
  var JUDGES = [
    { label: "our two readers", found: 14 / 17, alarm: 5 / 39 },
    { label: "half the false alarms", found: 14 / 17, alarm: 2.5 / 39 },
    { label: "no false alarms", found: 14 / 17, alarm: 0 },
    { label: "says pass to everything", found: 0, alarm: 0 }];
  var START = { bad: 6, judge: 0 }, bad = START.bad, judge = START.judge;
  var frame = WK.frame({ title: "A thousand replies, and one judge", badge: "calculation" });
  root.appendChild(frame.root);

  var a = WK.toggle({ label: "Really bad, out of 1,000 replies", value: bad,
    options: BAD.map(function (n, i) { return { value: i, label: String(n) }; }), onchange: function (v) { bad = v; draw(); } });
  var b = WK.toggle({ label: "The judge", value: judge,
    options: JUDGES.map(function (x, i) { return { value: i, label: x.label }; }), onchange: function (v) { judge = v; draw(); } });
  [a, b].forEach(function (t) { t.root.classList.add("ev-wide"); frame.controls.appendChild(t.root); });
  frame.controls.appendChild(el("div", { class: "widget-control" }, EV.buttons(EV.button("Start again", function () {
    bad = START.bad; judge = START.judge; a.set(bad, true); b.set(judge, true); draw(); }))));

  var table = EV.table({ head: ["Really bad", "The judge flags", "of these, really bad", "Bad ones it lets through"], rows: 1, label: "The judge's count", numbers: [] });
  frame.body.appendChild(table.root);
  frame.body.appendChild(EV.key([
    { token: "c3", sign: "\u2717", label: "bad, and flagged" },
    { token: "c1", sign: "?", label: "bad, and let through" },
    { token: "c5", sign: "!", label: "good, and flagged: a false alarm" },
    { token: "rule", label: "good, and passed" }]));
  var grid = el("div", { "aria-hidden": "true", style: { display: "grid", gridTemplateColumns: "repeat(50, minmax(0, 1fr))", gap: "2px", margin: "0.4rem 0 0.7rem" } });
  var cells = [];
  for (var i = 0; i < N; i++) { var c = el("span", { style: { aspectRatio: "1", borderRadius: "2px" } }); cells.push(c); grid.appendChild(c); }
  frame.body.appendChild(grid);
  var say = EV.say(); frame.body.appendChild(say.root);
  frame.note.textContent = "Our two readers find 82% of the bad replies and flag 13% of the good ones, as measured on the drawer. Replies are sorted by kind.";

  function percent(x) { return (100 * x).toFixed(1).replace(/\.0$/, "") + "%"; }
  function draw() {
    var n = BAD[bad], j = JUDGES[judge], found = Math.round(n * j.found), alarm = Math.round((N - n) * j.alarm), all = found + alarm;
    cells.forEach(function (c, i) {
      var t = i < found ? "c3" : i < n ? "c1" : i < n + alarm ? "c5" : "rule";
      c.style.background = "var(--w-" + t + ")";
    });
    table.set(0, 0, String(n)); table.set(0, 1, String(all)); table.set(0, 2, String(found)); table.set(0, 3, String(n - found));
    say.set("The truth is " + percent(n / N) + ", and the judge reports " + percent(all / N) + ". " +
      (all === 0 ? "It has not flagged anything, and it still agrees with us on " + percent(1 - n / N) + " of the replies."
        : alarm === 0 ? "Every reply that it flags is bad, so its count is a little too low."
        : found / all > 0.995 ? "Nearly every reply that it flags is bad."
        : "If you open one of its " + all + " alarms, the chance that the reply is bad is " + Math.round(100 * found / all) + "%."));
  }
  draw();
});
