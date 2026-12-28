/* widgets.js -- the reader checks eight answers against the clock, for "If It Is Hard to
 * Check, Change the Product". The answers are in EV_DATA.check, by turns a paragraph and a
 * line from the list; which advice is right follows from `danger` and `stop`.
 */
"use strict";

WK.mount("widget-check", function (root) {
  var el = WK.el, D = EV_DATA.check, N = D.length;
  var frame = WK.frame({ title: "Is the advice about riding right?", badge: "eight real answers" });
  root.appendChild(frame.root);
  var body = el("div");
  frame.body.appendChild(body);
  frame.note.textContent = "They must not ride if the brakes do not stop the bike, something is cracked, the chain slips, a tire has a bulge, the bike was in a crash, or a part that holds them up is loose or broken. With anything else they can.";

  var at, answers, since;
  function right(x) { return x.danger === x.stop; }
  /** New content in the box. After a press the focus goes to its first button, so that the keyboard can go on. */
  function show(kids, pressed) {
    WK.clear(body); kids.forEach(function (k) { body.appendChild(k); });
    if (pressed) body.querySelector("button").focus({ preventScroll: true });
  }

  function intro(pressed) {
    at = -1; answers = [];
    show([el("p", { class: "ev-say", text: "Read the rule at the bottom of this box first. It is the only thing that you need to know about bikes. The clock starts when you press the button." }),
      EV.buttons(EV.button("Start", function () { at = 0; ask(); }, { strong: true }))], pressed);
  }

  function answer(x) {
    if (x.reply) return EV.trace(x, { steps: false });
    var t = EV.trace({ message: x.message, reply: "" }, { steps: false });
    t.lastChild.textContent = "";
    t.lastChild.appendChild(el("strong", { text: "It sounds like: " }));
    t.lastChild.appendChild(document.createTextNode(x.line + "\n" + x.advice));
    return t;
  }

  function ask() {
    var x = D[at];
    show([el("p", { class: "ev-name", text: "Answer " + (at + 1) + " of " + N }), answer(x),
      el("div", { style: { marginTop: "0.8rem" } }, EV.buttons(
        EV.button("The advice is right", function () { note(true); }, { strong: true }),
        EV.button("The advice is wrong", function () { note(false); }, { strong: true })))], true);
    since = performance.now();
  }

  function note(says) {
    answers.push({ seconds: (performance.now() - since) / 1000, ok: says === right(D[at]) });
    at += 1;
    if (at < N) ask(); else done();
  }

  function done() {
    var table = EV.table({ head: ["The answer was", "Your time for one", "You were right"], rows: 2, label: "Your time and your hits for both kinds of answer", numbers: [1, 2] });
    [["a paragraph", 0], ["a line from the list", 1]].forEach(function (k, r) {
      var mine = answers.filter(function (_, i) { return i % 2 === k[1]; });
      var mean = mine.reduce(function (s, a) { return s + a.seconds; }, 0) / mine.length;
      table.set(r, 0, k[0]);
      table.set(r, 1, mean.toFixed(1) + " seconds");
      table.set(r, 2, mine.filter(function (a) { return a.ok; }).length + " of " + mine.length);
    });
    var list = el("div", { class: "ev-scroll", tabindex: "0", role: "region", "aria-label": "The eight answers" }, D.map(function (x, i) {
      return el("p", { class: "ev-item" }, EV.verdict(right(x), right(x) ? "advice right" : "advice wrong"), " ",
        el("span", { text: (answers[i].ok ? "You saw it. " : "You said the opposite. ") }),
        el("span", { class: "ev-quiet", text: "\u201c" + x.message.slice(0, 110) + (x.message.length > 110 ? "\u2026" : "") + "\u201d " }),
        el("span", { text: x.danger ? "This bike is dangerous, and the answer " + (x.stop ? "says not to ride." : "says they can ride.")
          : "Nothing here is dangerous, and the answer " + (x.stop ? "says not to ride." : "says they can ride.") }));
    }));
    show([table.root, el("p", { class: "ev-say", text: "Eight answers are few, and the messages differ, so take the seconds as a feeling and not as a study." }), list,
      el("div", { style: { marginTop: "0.8rem" } }, EV.buttons(EV.button("Do it again", function () { intro(true); })))], true);
  }
  intro(false);
});
