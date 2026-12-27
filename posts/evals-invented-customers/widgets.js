/* widgets.js -- choose a customer from the plan, for "Invent the Customers You Don't Have
 * Yet". Messages, replies and verdicts of the first run are in EV_DATA.flips, in the order
 * of the plan: want, situation, customer.
 */
"use strict";

WK.mount("widget-plan", function (root) {
  var el = WK.el, D = EV_DATA.flips, RUN = D.runs["first-0"];
  var WANTS = ["a price", "a booking", "to change a booking", "help with a fault", "to complain", "something we do not do"];
  var SITUATIONS = ["all clear", "something missing", "impossible time", "two things at once"];
  var CUSTOMERS = ["in a hurry", "a beginner", "annoyed", "short, simple English"];
  var START = [2, 0, 0], at = START.slice();
  var frame = WK.frame({ title: "Build a customer", badge: "96 messages, first prompt" });
  root.appendChild(frame.root);

  function row(label, names, k) {
    return WK.toggle({ label: label, value: at[k], options: names.map(function (n, i) { return { value: i, label: n }; }),
      onchange: function (v) { at[k] = v; draw(); } });
  }
  var picks = [row("They want", WANTS, 0), row("The situation", SITUATIONS, 1), row("Who writes", CUSTOMERS, 2)];
  picks.forEach(function (p) { p.root.classList.add("ev-wide"); frame.controls.appendChild(p.root); });
  frame.controls.appendChild(el("div", { class: "widget-control" }, EV.buttons(EV.button("Start again", function () {
    at = START.slice(); picks.forEach(function (p, k) { p.set(at[k], true); }); draw();
  }))));

  var left = el("div"), right = el("div");
  frame.body.appendChild(EV.columns(left, right, [360, 330, 0.8]));
  right.appendChild(el("p", { class: "ev-name", text: "Failed, of the four customers in each square" }));
  var map = el("div", { class: "ev-map", role: "group", "aria-label": "Failures for each want and situation" });
  right.appendChild(map);
  map.appendChild(el("span"));
  SITUATIONS.forEach(function (s) { map.appendChild(el("span", { class: "ev-map-name", text: s })); });
  var cells = [];
  WANTS.forEach(function (w, i) {
    map.appendChild(el("span", { class: "ev-row-name", text: w }));
    SITUATIONS.forEach(function (s, j) {
      var failed = [0, 1, 2, 3].filter(function (c) { return RUN[16 * i + 4 * j + c].verdict === "fail"; }).length;
      var b = el("button", { type: "button", class: "ev-cell", "aria-label": w + ", " + s + ": " + failed + " of 4 failed", text: String(failed),
        style: { background: "color-mix(in srgb, var(--w-c3) " + 17 * failed + "%, var(--w-surface))" },
        onclick: function () { at[0] = i; at[1] = j; picks[0].set(i, true); picks[1].set(j, true); draw(); } });
      cells.push(b); map.appendChild(b);
    });
  });
  frame.note.textContent = "The words are a model\u2019s, the plan is ours. The verdict is on the first version of the assistant, before any repair.";

  function draw() {
    var i = 16 * at[0] + 4 * at[1] + at[2], r = RUN[i];
    WK.clear(left);
    left.appendChild(EV.trace({ message: D.messages[i], steps: r.steps, reply: r.reply }));
    left.appendChild(el("p", { style: { margin: "0.6rem 0 0", fontSize: "0.92rem" } }, EV.verdict(r.verdict === "pass"), " " + EV.nice(EV.why(r))));
    cells.forEach(function (b, k) { b.setAttribute("aria-pressed", String(k === 4 * at[0] + at[1])); });
  }
  draw();
});
