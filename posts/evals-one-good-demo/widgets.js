/* widgets.js -- 96 conversations before and after, for "One Good Demo Proves Very Little".
 * Replies and verdicts are EV_DATA.flips; the parts are EV.
 */
"use strict";

WK.mount("widget-flips", function (root) {
  var el = WK.el, D = EV_DATA.flips, N = D.messages.length, OLD = D.runs["first-0"];
  var rows = ["price", "book", "change a booking", "broken bike", "complaint", "not our work"];
  var run = "patched-0", at = 55;
  var frame = WK.frame({ title: "All 96 messages, before and after", badge: "real runs, invented shop" });
  root.appendChild(frame.root);

  var pick = WK.toggle({ label: "Compare the old prompt with", value: run, options: [
    { value: "patched-0", label: "the new line" }, { value: "first-1", label: "the old prompt, run again" }],
    onchange: function (v) { run = v; draw(); } });
  var worse = EV.button("Next one that got worse", function () { step("worse"); });
  var better = EV.button("Next one that got better", function () { step("better"); });
  var reset = EV.button("Start again", function () { at = 55; pick.set("patched-0", true); run = "patched-0"; draw(); });
  frame.controls.appendChild(pick.root);
  frame.controls.appendChild(el("div", { class: "widget-control" }, EV.buttons(worse, better, reset)));

  frame.body.appendChild(EV.key([{ token: "c6", sign: "+", label: "got better" }, { token: "c3", sign: "\u2212", label: "got worse" },
    { sign: "\u2713", label: "passed both times" }, { sign: "\u2717", label: "failed both times" }]));
  var grid = EV.squares({ n: N, columns: 16, rows: rows, label: "The 96 messages, one square each", onpick: function (i) { at = i; draw(); } });
  frame.body.appendChild(grid.root);
  var say = EV.say(); frame.body.appendChild(say.root);
  var who = el("p", { class: "ev-name", style: { margin: "0.9rem 0 0.2rem" } }), text = el("p", { class: "ev-bubble" });
  var left = el("div"), right = el("div");
  frame.body.appendChild(who); frame.body.appendChild(text);
  frame.body.appendChild(EV.columns(left, right, [300, 300, 1]));
  frame.note.textContent = "Each row is one thing that customers want. Press a square to read both conversations.";

  function change(i) {
    var a = OLD[i].verdict === "pass", b = D.runs[run][i].verdict === "pass";
    return a === b ? (a ? "pass" : "fail") : b ? "better" : "worse";
  }
  function step(kind) {
    for (var k = 1; k <= N; k++) if (change((at + k) % N) === kind) { at = (at + k) % N; break; }
    draw();
  }
  function side(box, title, r) {
    WK.clear(box);
    box.appendChild(el("p", { class: "ev-name", text: title }));
    var t = EV.trace({ steps: r.steps, reply: r.reply });
    t.removeChild(t.firstChild); t.removeChild(t.firstChild);   // the message stands above both
    box.appendChild(t);
    box.appendChild(el("p", { style: { margin: "0.5rem 0 0", fontSize: "0.92rem" } }, EV.verdict(r.verdict === "pass"), " " + EV.nice(EV.why(r))));
  }
  function draw() {
    var look = { better: { token: "c6", sign: "+" }, worse: { token: "c3", sign: "\u2212" }, pass: { sign: "\u2713" }, fail: { sign: "\u2717" } };
    var words = { better: "got better", worse: "got worse", pass: "passed both times", fail: "failed both times" };
    var n = { better: 0, worse: 0, pass: 0, fail: 0 };
    for (var i = 0; i < N; i++) {
      var c = change(i); n[c]++;
      grid.set(i, { token: look[c].token, sign: look[c].sign, label: "Message " + (i + 1) + ": " + words[c] });
    }
    grid.pick(at);
    say.set("Passed with the old prompt: " + (n.pass + n.worse) + ". " + (run === "patched-0" ? "With the new line: " : "With the old prompt again: ") +
      (n.pass + n.better) + ". " + n.better + " got better and " + n.worse + " got worse.");
    who.textContent = "Message " + (at + 1) + ", which " + words[change(at)];
    text.textContent = D.messages[at];
    side(left, "Old prompt", OLD[at]);
    side(right, run === "patched-0" ? "With the new line" : "Old prompt, run again", D.runs[run][at]);
  }
  draw();
});
