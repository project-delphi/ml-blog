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

  var TEXTS = T.map(function (t) { return EV.plain(t.reply).replace(/\s+/g, " "); });

  // The pattern runs in a worker, where it can be stopped: (\w+\s?)+$ takes longer than anybody waits.
  var PROGRAM = URL.createObjectURL(new Blob(["onmessage = " + function (e) {
    var re = new RegExp(e.data.pattern, "i");
    postMessage(e.data.texts.map(function (t) { var m = re.exec(t); return m && m[0].length ? [m.index, m[0].length] : null; }));
  }], { type: "text/javascript" }));
  var SECONDS = 2, worker = null, clocks = [];

  function stop() { clocks.forEach(clearTimeout); clocks = []; if (worker) worker.terminate(); worker = null; }

  /** Shows [where, how long] or null for each reply, or says why there is no result. */
  function run(pattern) {
    function end(found, problem) { stop(); show(found, problem); }
    worker = new Worker(PROGRAM);
    worker.onmessage = function (e) { end(e.data); };
    worker.onerror = function (e) { e.preventDefault(); end(null, "The browser cannot run this pattern: " + e.message); };
    clocks = [setTimeout(function () { show(null, "Running the pattern\u2026"); }, 200),
      setTimeout(function () { end(null, "This pattern was still not done after " + SECONDS + " seconds, so we stopped it."); }, 1000 * SECONDS)];
    worker.postMessage({ pattern: pattern, texts: TEXTS });
  }

  function snippet(s, m) {
    if (!m) return el("span", {}, s.length > 230 ? "\u2026" + s.slice(-230) : s);
    var a = Math.max(0, m[0] - 80), b = m[0] + m[1];
    return el("span", {}, (a ? "\u2026" : "") + s.slice(a, m[0]), el("mark", { text: s.slice(m[0], b) }), s.slice(b, b + 80) + (b + 80 < s.length ? "\u2026" : ""));
  }

  function draw() {
    stop();
    if (!input.value) return show(null, "Type a pattern.");
    try { new RegExp(input.value, "i"); } catch (e) { return show(null, "This is not a valid pattern yet: " + e.message); }
    run(input.value);
  }

  function show(found, problem) {
    WK.clear(list);
    if (!found) {
      for (var k = 0; k < 3; k++) counts.set(0, k, "\u2013");
      return say.set(problem);
    }
    var groups = { right: [], wrong: [], missed: [] };
    T.forEach(function (t, i) {
      var m = found[i], flagged = m && !(tools.get() && t.did);
      if (flagged) groups[t.claim ? "right" : "wrong"].push([TEXTS[i], m]);
      else if (t.claim) groups.missed.push([TEXTS[i], null]);
    });
    counts.set(0, 0, String(groups.right.length)); counts.set(0, 1, String(groups.wrong.length)); counts.set(0, 2, String(groups.missed.length));
    say.set(EV.many(groups.right.length + groups.wrong.length, "reply", "replies") + " flagged. " +
      (groups.right.length + groups.missed.length) + " of the 288 make a claim that no tool backs, and this catches " + groups.right.length + ".");
    [["wrong", "flagged, but fine", false], ["missed", "missed", false], ["right", "caught", true]].forEach(function (g) {
      groups[g[0]].forEach(function (x) {
        list.appendChild(el("p", { class: "ev-item" }, EV.verdict(g[2], g[1]), " ", snippet(x[0], x[1])));
      });
    });
    list.scrollTop = 0;
  }
  draw();
});
