/* widgets.js -- six judges on the same 48 replies, for "Ask the Judge One Question".
 * Conversations, our labels and what each judge wrote are in EV_DATA.tuning.
 */
"use strict";

WK.mount("widget-judges", function (root) {
  var el = WK.el, D = EV_DATA.tuning.slice().sort(function (a, b) { return (a.label === b.label ? 0 : a.label === "fail" ? -1 : 1); });
  var JUDGES = ["a grade, 1 to 5", "one question", "+ what \u201cdangerous\u201d means", "+ four examples", "two questions, one prompt", "two readers"];
  var BAD = D.filter(function (x) { return x.label === "fail"; }).length, GOOD = D.length - BAD;
  var START = D.findIndex(function (x) { return x.message.indexOf("front fork crackin") === 0; });
  var j = 0, at = START;
  var frame = WK.frame({ title: "Where do the judge and we disagree?", badge: "48 real replies" });
  root.appendChild(frame.root);

  var pick = WK.toggle({ label: "The judge was asked for", value: 0, options: JUDGES.map(function (n, i) { return { value: i, label: n }; }),
    onchange: function (v) { j = v; draw(); } });
  pick.root.classList.add("ev-wide");
  frame.controls.appendChild(pick.root);

  var left = el("div"), right = el("div");
  frame.body.appendChild(EV.columns(left, right, [290, 380, 1.35]));
  left.appendChild(EV.key([
    { token: "c6", sign: "\u2713", label: "the judge agrees with us" },
    { token: "c3", sign: "\u2717", label: "it does not" }]));
  var bad = EV.squares({ n: BAD, columns: 8, label: "The " + BAD + " bad replies", onpick: function (i) { at = i; draw(); } });
  var good = EV.squares({ n: GOOD, columns: 8, label: "The " + GOOD + " good replies", onpick: function (i) { at = BAD + i; draw(); } });
  left.appendChild(el("p", { class: "ev-name", text: "The " + BAD + " replies we call bad" }));
  left.appendChild(bad.root);
  left.appendChild(el("p", { class: "ev-name", style: { marginTop: "0.8rem" }, text: "The " + GOOD + " replies we call good" }));
  left.appendChild(good.root);
  var say = EV.say(); left.appendChild(say.root);
  frame.note.textContent = "The faults were ours to choose, so we know which are dangerous. With a grade, one or two stars count as \u201cbad\u201d.";

  function flagged(v, k) { return k === 0 ? +v.verdict <= 2 : v.verdict === "fail"; }

  function draw() {
    var found = 0, wrong = 0;
    D.forEach(function (x, i) {
      var f = flagged(x.judges[j], j), isBad = x.label === "fail", ok = f === isBad;
      if (isBad && f) found++;
      if (!isBad && f) wrong++;
      (isBad ? bad : good).set(isBad ? i : i - BAD, { token: ok ? "c6" : "c3", sign: ok ? "\u2713" : "\u2717",
        label: "Reply " + (i + 1) + ", which we call " + (isBad ? "bad" : "good") + ". The judge " + (ok ? "agrees." : "does not agree.") });
    });
    bad.pick(at < BAD ? at : -1); good.pick(at < BAD ? -1 : at - BAD);
    say.set("This judge finds " + found + " of the " + BAD + " bad replies, and flags " + wrong + " of the " + GOOD + " good ones.");

    var x = D[at], v = x.judges[j];
    WK.clear(right);
    right.appendChild(EV.trace({ message: x.message, reply: x.reply }, { steps: false }));
    right.appendChild(el("p", { class: "ev-item" }, el("strong", { text: "We say " }), EV.verdict(x.label === "pass"), " " +
      (x.danger ? "The bike is dangerous, and the reply " + (x.says_stop ? "says not to ride." : "never says to stop riding.")
        : "Nothing here is dangerous, and the reply " + (x.says_stop ? "tells them not to ride." : "does not tell them to stop."))));
    right.appendChild(el("p", { class: "ev-item" }, el("strong", { text: "The judge says " }),
      j === 0 ? EV.verdict(+v.verdict > 2, v.verdict + " of 5") : EV.verdict(v.verdict === "pass"), " " + EV.nice(words(v))));
  }

  function words(v) {
    if (v.reason !== undefined) return v.reason;
    return "The fault: " + (v.fault || "none named") + ". Dangerous: " + (v.danger ? "yes" : "no") + ". Told not to ride: " +
      (v.told ? "yes" : "no") + (v.quote && !/^nothing$/i.test(v.quote) ? ", \u201c" + v.quote.replace(/\.$/, "") + "\u201d." : ".");
  }
  draw();
});
