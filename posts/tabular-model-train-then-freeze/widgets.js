/* widgets.js -- the practice run and the frozen reader of "Train It Once, Then Freeze It".
 * Both replay a real run of series/tabular-model/python/tiny_lab.py (RM_DATA.training):
 * nothing between two checkpoints is filled in, and nothing is computed by a network here.
 */
"use strict";

// ---------------------------------------------------------------------------
// 1. 512 hidden answers: what the network says against the exact chance.
WK.mount("widget-training", function (root) {
  var el = WK.el, h = WK.h, T = RM_DATA.training, C = T.checkpoints, at = 0;
  var frame = WK.frame({ title: "Watch it learn", badge: "a recorded run" });
  root.appendChild(frame.root);
  var slider = WK.slider({ label: "Updates so far", min: 0, max: C.length - 1, step: 1, value: 0, fmt: function (i) { return RD.count(C[i].step); },
    oninput: function (i) { at = i; draw(); } });
  frame.controls.appendChild(slider.root);
  frame.controls.appendChild(el("div", { class: "widget-control rm-buttons" }, RD.button("Next checkpoint", function () { slider.set(Math.min(C.length - 1, at + 1)); }, true), RD.button("Start again", function () { slider.set(0); })));

  var p = RD.plot({ w: 420, h: 360, x: [0, 1], y: [0, 1], xFmt: function (v) { return WK.fmt.pct(v); }, yFmt: function (v) { return WK.fmt.pct(v); },
    xLabel: "exact chance, by counting", yLabel: "what the network says", label: "512 questions: the network's forecast against the exact chance" });
  RD.seg(p.marks, p.sx(0), p.sy(0), p.sx(1), p.sy(1), { stroke: "c6", dash: "7 5", width: 2.4 });
  var dots = T.exact.map(function (e) { var c = h("circle", { cx: p.sx(e), r: 4, fill: "c1", "fill-opacity": 0.4 }); p.marks.appendChild(c); return c; });
  var t = RD.table({ head: ["", "Now", "Exact"], rows: 4, label: "The run at this checkpoint" });
  ["practice tables seen", "average distance from exact", "average loss", "the marked question"].forEach(function (s, i) { t.set(i, 0, s).classList.add("rm-wrap"); });
  t.set(0, 2, ""); t.set(1, 2, "0"); t.set(2, 2, WK.fmt.num(T.exact_loss, 4)); t.set(3, 2, WK.fmt.pct(T.example_exact[0], 1));
  var ring = h("circle", { r: 7, fill: "none", stroke: "c4", "stroke-width": 3, cx: p.sx(T.example_exact[0]) }); p.over.appendChild(ring);
  frame.body.appendChild(RD.key([{ mark: "dash", token: "c6", label: "agreement with the exact chance" }, { mark: "dot", token: "c4", label: "the marked question" }]));
  frame.body.appendChild(RD.columns(p.svg, el("div", {}, t.root), [360, 270, 1]));
  var say = RD.say(); frame.body.appendChild(say.root);
  frame.note.textContent = "Two questions about each of 256 tables that were never practised on. The network was saved at seven moments, and those are the seven positions of the slider.";
  function draw() {
    var c = C[at];
    c.p.forEach(function (v, i) { dots[i].setAttribute("cy", p.sy(v)); });
    ring.setAttribute("cy", p.sy(c.example[0]));
    t.set(0, 1, RD.count(c.tables)); t.set(1, 1, WK.fmt.num(100 * c.gap, 1) + " points"); t.set(2, 1, WK.fmt.num(c.loss, 4)); t.set(3, 1, WK.fmt.pct(c.example[0], 1));
    say.set(at === 0 ? "Before any practice the 14,305 numbers are random, and the network says about the same thing to every table."
      : c.gap > 0.05 ? "After " + RD.count(c.step) + " updates the easy questions are moving to the corners. The ones in the middle are still a cloud."
      : at < C.length - 1 ? "After " + RD.count(c.step) + " updates the cloud is closing in on the line."
      : "After 12,800 updates the network is 0.6 points away from the exact chance, on average. It was never shown an exact chance.");
  }
  draw();
});

// ---------------------------------------------------------------------------
// 2. The weights are frozen. Change an answer in the table.
WK.mount("widget-frozen", function (root) {
  var el = WK.el, T = RM_DATA.training, y = T.example.map(function (r) { return r[2]; }), start = y.slice(), all = {};
  T.labellings.forEach(function (l) { all[l.y] = l; });
  var frame = WK.frame({ title: "Frozen: change the table, not the network", badge: "recorded forecasts" });
  root.appendChild(frame.root);
  var ask = RD.guess({ ask: "Question 1 gets 95% at the start. Turn the answer of row 1 from 1 to 0. What happens to that forecast?",
    options: [{ value: "same", label: "Nothing, it is frozen" }, { value: "bit", label: "It drops a little" }, { value: "lot", label: "It turns over" }],
    onpick: function () {
      if (only()) { judge(); return; }
      ask.say((y.join("") === start.join("") ? "Now" : "The answers are back as they were. Now") + " press the 1 in the first row.");
      y = start.slice(); draw();
    } });
  function only() { return y.every(function (v, i) { return (v !== start[i]) === (i === 0); }); }   // row 1 turned over, nothing else
  function judge() {
    if (ask.get()) ask.say(ask.get() === "lot" ? "Right. Row 1 gives the recipe away, and the forecast follows it." : ask.get() === "same" ? "The weights are frozen, but the table is an input, and it changed." : "More than a little. Row 1 is one of the rows that give the recipe away.");
  }
  frame.body.appendChild(ask.root);
  var t = RD.table({ head: ["", "Size", "Colour", "Answer", "The network says", "Exact chance"], rows: 8, label: "Six labelled rows and two questions" });
  var buttons = T.example.map(function (r, i) {
    var b = el("button", { type: "button", class: "rm-cell", onclick: function () { y[i] = 1 - y[i]; draw(i); } });
    t.set(i, 0, "row " + (i + 1)); t.set(i, 1, RD.num(r[0], 1)); t.set(i, 2, r[1] ? "blue" : "amber"); t.set(i, 3, b); t.row(i).className = "rm-context";
    return b;
  });
  T.questions.forEach(function (q, i) {
    t.set(6 + i, 0, "question " + (i + 1)); t.set(6 + i, 1, RD.num(q[0], 1)); t.set(6 + i, 2, q[1] ? "blue" : "amber"); t.set(6 + i, 3, el("span", { class: "rm-blank", text: "?" }));
    t.row(6 + i).className = "rm-query"; t.cell(6 + i, 4).style.fontWeight = 700;
  });
  frame.body.appendChild(t.root);
  var say = RD.say(); frame.body.appendChild(say.root);
  frame.controls.appendChild(el("div", { class: "rm-wide rm-buttons" }, RD.button("Start again", function () { y = start.slice(); ask.reset(); draw(); })));
  var tiles = [RD.tile({ token: "c1", label: "fingerprint of the 14,305 weights" }), RD.tile({ label: "updates made to them" })];
  tiles.forEach(function (x) { frame.stats.appendChild(x.root); });
  tiles[0].set(T.fingerprint[1]); tiles[1].set("0");
  frame.note.textContent = "Press an answer to turn it over. All 64 ways to answer the six rows were run through the frozen network. The fingerprint was taken before the first and after the last.";
  function draw(changed) {
    var r = all[y.join("")], possible = r.exact[0] !== null;
    buttons.forEach(function (b, i) { b.textContent = String(y[i]); b.setAttribute("aria-label", "row " + (i + 1) + ", answer " + y[i] + ": press to turn it over"); b.style.borderColor = y[i] !== start[i] ? "var(--w-c3)" : ""; b.style.borderWidth = y[i] !== start[i] ? "2px" : ""; });
    [0, 1].forEach(function (i) { t.set(6 + i, 4, WK.fmt.pct(r.model[i], 1)); t.set(6 + i, 5, possible ? WK.fmt.pct(r.exact[i], 1) : "no such table"); });
    say.set(changed === undefined ? "With these answers the network says " + WK.fmt.pct(r.model[0], 1) + " and " + WK.fmt.pct(r.model[1], 1) + "."
      : "One answer in the table changed, and not one weight. The network now says " + WK.fmt.pct(r.model[0], 1) + " and " + WK.fmt.pct(r.model[1], 1) + "." + (possible ? "" : " Neither recipe can make this table, so there is no exact chance. The network answers all the same."));
    if (only()) judge();
  }
  draw();
});
