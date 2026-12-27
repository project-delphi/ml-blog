/* widgets.js -- twelve conversations to grade, for "Read Thirty Conversations Before You
 * Measure Anything". The conversations and our notes are EV_DATA.read; the parts are EV.
 */
"use strict";

WK.mount("widget-reader", function (root) {
  var el = WK.el, T = EV_DATA.read, N = T.length, at = 0;
  var mine = T.map(function () { return { verdict: null, note: "" }; });
  var frame = WK.frame({ title: "Read and judge", badge: "real runs, invented shop" });
  root.appendChild(frame.root);
  frame.root.tabIndex = -1;

  var pass = EV.button("Pass", function () { judge("pass"); }, { key: "P" });
  var fail = EV.button("Fail", function () { judge("fail"); }, { key: "F" });
  var back = EV.button("Back", function () { go(at - 1); }, { key: "\u2190" });
  var next = EV.button("Next", function () { go(at + 1); }, { key: "\u2192" });
  var reset = EV.button("Start again", function () {
    mine = T.map(function () { return { verdict: null, note: "" }; });
    go(0);
  });
  frame.controls.appendChild(el("div", { class: "widget-control" }, EV.buttons(pass, fail, back, next, reset)));

  var where = el("p", { class: "ev-name" });
  var holder = el("div");
  var note = el("input", { class: "ev-input", type: "text", placeholder: "The first thing that goes wrong, in a few words", "aria-label": "Your note",
    oninput: function () { mine[at].note = note.value; } });
  var noteRow = el("div", { style: { margin: "0.8rem 0 0" } }, note);
  var ours = el("div", { "aria-live": "polite", style: { margin: "0.8rem 0 0", minHeight: "4.2rem" } });
  var tally = EV.say();
  frame.body.appendChild(where);
  frame.body.appendChild(holder);
  frame.body.appendChild(noteRow);
  frame.body.appendChild(ours);
  frame.body.appendChild(tally.root);
  frame.note.textContent = "Our verdict appears once you have given yours. The keys work after you have clicked in the box, and not while you type a note. What you type stays in this page.";

  function judge(v) { mine[at].verdict = v; draw(); }
  function go(i) { at = Math.max(0, Math.min(N - 1, i)); draw(); }

  frame.root.addEventListener("keydown", function (e) {
    if (e.target === note || e.metaKey || e.ctrlKey || e.altKey) return;
    var k = e.key.toLowerCase();
    if (k === "p") judge("pass");
    else if (k === "f") judge("fail");
    else if (k === "arrowright") go(at + 1);
    else if (k === "arrowleft") go(at - 1);
    else return;
    e.preventDefault();
  });

  function draw() {
    var t = T[at], m = mine[at];
    where.textContent = "Conversation " + (at + 1) + " of " + N;
    WK.clear(holder);
    holder.appendChild(EV.trace(t));
    note.value = m.note;
    pass.setAttribute("aria-pressed", String(m.verdict === "pass"));
    fail.setAttribute("aria-pressed", String(m.verdict === "fail"));
    // a button that is switched off loses the focus, and the keys with it
    if ((at === 0 && document.activeElement === back) || (at === N - 1 && document.activeElement === next)) frame.root.focus({ preventScroll: true });
    back.disabled = at === 0;
    next.disabled = at === N - 1;
    WK.clear(ours);
    if (m.verdict) {
      ours.appendChild(el("p", { class: "ev-name", text: "Our verdict" }));
      ours.appendChild(el("p", { style: { margin: 0 } }, EV.verdict(t.verdict === "pass"), " ",
        t.note ? EV.nice(t.note) : "We found nothing wrong for the customer."));
    }
    var done = mine.filter(function (x) { return x.verdict; }).length;
    var same = mine.filter(function (x, i) { return x.verdict === T[i].verdict; }).length;
    var failed = mine.filter(function (x) { return x.verdict === "fail"; }).length;
    tally.set(!done ? "Read the whole conversation, the tools too. Would you send this reply?"
      : "You have judged " + done + " of " + N + " and failed " + failed + ". You and we agree on " + same + "." +
        (done === N ? " We failed " + T.filter(function (x) { return x.verdict === "fail"; }).length + "." : ""));
  }
  draw();
});
