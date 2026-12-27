/* widgets.js -- a pattern to edit against 288 replies, for "Let Code Check What Code Can
 * Check". Replies and the false claims we found by reading are EV_DATA.claims.
 */
"use strict";

WK.mount("widget-pattern", function (root) {
  var el = WK.el, T = EV_DATA.claims;
  var FIRST = "has been canceled";
  var OURS = "(has|have) (now )?been (cancell?ed|booked|moved|rescheduled)|I['\u2019](ll|ve) (cancel|book|move|reschedule)";
  var frame = WK.frame({ title: "Which replies claim something that no tool did?", badge: "288 real replies" });
  root.appendChild(frame.root);

  var input = el("input", { class: "ev-input ev-code", type: "text", value: FIRST, spellcheck: "false", autocomplete: "off",
    "aria-label": "Pattern", oninput: draw });
  var tools = WK.check({ label: "and no tool changed anything", value: true, onchange: draw });
  function use(s) { return function () { input.value = s; draw(); }; }
  frame.controls.appendChild(el("div", { class: "ev-wide" },
    el("p", { class: "ev-name", text: "Flag a reply if this pattern matches" }), input));
  frame.controls.appendChild(tools.root);
  frame.controls.appendChild(el("div", { class: "widget-control" }, EV.buttons(
    EV.button("Any \u201ccancel\u201d", use("cancel")),
    EV.button("Our pattern", use(OURS)),
    EV.button("Start again", function () { input.value = FIRST; tools.set(true, true); draw(); }))));

  var counts = EV.table({ head: ["Flagged, and false", "Flagged, but fine", "False, and missed"], rows: 1, label: "How the pattern does", numbers: [] });
  frame.body.appendChild(counts.root);
  var say = EV.say(); frame.body.appendChild(say.root);
  var list = el("div", { class: "ev-scroll", tabindex: "0", role: "region", "aria-label": "The replies concerned" });
  frame.body.appendChild(list);
  frame.note.textContent = "Upper and lower case count as the same. We found the false claims by reading all 288 replies.";

  function snippet(reply, m) {
    var s = EV.plain(reply).replace(/\s+/g, " ");
    if (!m) return el("span", {}, s.length > 230 ? "\u2026" + s.slice(-230) : s);
    var a = Math.max(0, m.index - 80), b = m.index + m[0].length;
    return el("span", {}, (a ? "\u2026" : "") + s.slice(a, m.index), el("mark", { text: s.slice(m.index, b) }), s.slice(b, b + 80) + (b + 80 < s.length ? "\u2026" : ""));
  }

  /** Is a bracket repeated that holds a repeat or a choice, as in (\w+\s?)+ ? That can take longer than anybody waits. */
  function risky(pattern) {
    var s = pattern.replace(/\\./g, "x").replace(/\[[^\]]*\]/g, "x").replace(/\(\?(?::|<?[=!]|<\w+>)/g, "("), open = [];
    for (var i = 0; i < s.length; i++) {
      if (s[i] === "(") open.push(i);
      else if (s[i] === ")" && open.length && /[+*?{|]/.test(s.slice(open.pop() + 1, i)) && /[+*{]/.test(s.charAt(i + 1))) return true;
    }
    return false;
  }

  function draw() {
    var re = null, bad = "";
    if (risky(input.value)) bad = "A repeated bracket with a repeat or a choice inside can freeze the page. Try it without one of the two.";
    else try { re = input.value ? new RegExp(input.value, "i") : null; } catch (e) { bad = "This is not a valid pattern yet: " + e.message; }
    var groups = { right: [], wrong: [], missed: [] };
    T.forEach(function (t) {
      var m = re && re.exec(EV.plain(t.reply).replace(/\s+/g, " "));
      if (m && !m[0].length) m = null;
      var flagged = m && !(tools.get() && t.did);
      if (flagged) groups[t.claim ? "right" : "wrong"].push([t, m]);
      else if (t.claim) groups.missed.push([t, null]);
    });
    counts.set(0, 0, String(groups.right.length)); counts.set(0, 1, String(groups.wrong.length)); counts.set(0, 2, String(groups.missed.length));
    say.set(bad || (!re ? "Type a pattern." : EV.many(groups.right.length + groups.wrong.length, "reply", "replies") + " flagged. " +
      (groups.right.length + groups.missed.length) + " of the 288 make a claim that no tool backs, and this catches " + groups.right.length + "."));
    WK.clear(list);
    [["wrong", "flagged, but fine", false], ["missed", "missed", false], ["right", "caught", true]].forEach(function (g) {
      groups[g[0]].forEach(function (x) {
        list.appendChild(el("p", { class: "ev-item" }, EV.verdict(g[2], g[1]), " ", snippet(x[0].reply, x[1])));
      });
    });
    list.scrollTop = 0;
  }
  draw();
});
