/* draw.js -- the parts that the series' widgets share, on top of widget-kit/kit.js.
 *
 * One global, `EV`. The conversations are in the data-*.js files (`EV_DATA`), written by
 * python/write_widget_data.py from real runs. The look of the HTML parts is in ../evals.css.
 * Colour roles, the same in every part (tokens, so light and dark both follow):
 *   c6 green   passed          c3 amber   failed
 *   c1 purple  the assistant   c5 blue    a measurement
 * Pass and fail also carry a word or a sign, so nothing hangs on the colour.
 */
"use strict";

var EV = (function () {
  var h = WK.h, el = WK.el;

  /** Typographic apostrophes, as in the text around the widget. */
  function nice(s) { return String(s).replace(/(\w)'/g, "$1\u2019"); }

  // -------------------------------------------------------------- conversations
  /** One tool call on one line: open_slots("Friday") */
  function callText(s) {
    var a = s.args || {};
    return s.tool + "(" + Object.keys(a).map(function (k) { return k + ": " + JSON.stringify(a[k]); }).join(", ") + ")";
  }

  function resultText(s) {
    if (s.tool === "price_list") return "the shop\u2019s price list, eight repairs";
    return JSON.stringify(s.result);
  }

  /** A whole trace: what the customer wrote, what the assistant did, what it said.
   *  The reply is plain text; the few marks of Markdown that models like are dropped. */
  function trace(t, o) {
    o = o || {};
    var steps = (t.steps || []).map(function (s) {
      return el("li", {}, callText(s), el("span", { class: "ev-result", text: " \u2192 " + resultText(s) }));
    });
    return el("div", { class: "ev-trace" },
      el("p", { class: "ev-who", text: "The customer wrote" }),
      el("p", { class: "ev-bubble", text: t.message }),
      o.steps === false ? null : el("p", { class: "ev-who", text: steps.length ? "The assistant used the shop\u2019s tools" : "The assistant used none of the shop\u2019s tools" }),
      steps.length && o.steps !== false ? el("ul", { class: "ev-steps" }, steps) : null,
      el("p", { class: "ev-who", text: o.reply || "The assistant replied" }),
      el("p", { class: "ev-bubble ev-reply", text: plain(t.reply) }));
  }

  function plain(s) { return String(s || "(nothing)").replace(/\*\*/g, "").replace(/^#+\s*/gm, "").replace(/`/g, ""); }

  /** The word in its pill: verdict(true) is "pass". */
  function verdict(ok, words) {
    return el("span", { class: ok ? "ev-pass" : "ev-fail", text: words || (ok ? "\u2713 pass" : "\u2717 fail") });
  }

  // ----------------------------------------------------------------- HTML parts
  function button(label, onclick, o) {
    o = o || {};
    var b = el("button", { type: "button", class: "ev-button" + (o.strong ? " ev-strong" : ""), text: nice(label), onclick: onclick });
    if (o.key) b.appendChild(el("kbd", { text: o.key }));
    return b;
  }
  function buttons() { return el("div", { class: "ev-buttons" }, Array.prototype.slice.call(arguments)); }

  /** A sentence that says what the reader is looking at. Read out when it changes. */
  function say(first) {
    var p = el("p", { class: "ev-say", "aria-live": "polite", text: nice(first || "") });
    return { root: p, set: function (s) { s = nice(s); if (p.textContent !== s) p.textContent = s; } };
  }

  /** "Your guess first": guess({ask, options: [{value, label}], onpick}) */
  function guess(o) {
    var answer = el("span", { class: "ev-answer", "aria-live": "polite" }), picked = null;
    var all = o.options.map(function (op) {
      var b = button(op.label, function () {
        picked = op.value;
        all.forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); });
        if (o.onpick) o.onpick(op.value, op.label);
      });
      b.setAttribute("aria-pressed", "false");
      return b;
    });
    var root = el("div", { class: "ev-guess", role: "group", "aria-label": o.ask },
      el("span", { class: "ev-ask", text: nice(o.ask) }), buttons(all), answer);
    return { root: root, get: function () { return picked; }, say: function (s) { answer.textContent = nice(s); },
      reset: function () { picked = null; answer.textContent = "";
        all.forEach(function (x) { x.setAttribute("aria-pressed", "false"); }); } };
  }

  /** The key above a figure: key([{token, sign, label}]). */
  function key(items) {
    return el("div", { class: "ev-key" }, items.map(function (it) {
      return el("span", {}, swatch(it.token, it.sign), el("span", { text: nice(it.label) }));
    }));
  }
  function swatch(token, sign) {
    return el("span", { class: "ev-swatch", "aria-hidden": "true", text: sign || "",
      style: token ? { background: "var(--w-" + token + ")", borderColor: "var(--w-" + token + ")" } : { color: "var(--w-muted)" } });
  }

  /** A square per conversation. squares({n, columns, onpick, rows: [names]}) with
   *  .set(i, {token, sign, label}) and .pick(i). */
  function squares(o) {
    var root = el("div", { class: "ev-squares", role: "group", "aria-label": o.label,
      style: { gridTemplateColumns: (o.rows ? "max-content " : "") + "repeat(" + o.columns + ", minmax(0, 1fr))" } });
    var all = [];
    for (var i = 0; i < o.n; i++) (function (i) {
      if (o.rows && i % o.columns === 0) root.appendChild(el("span", { class: "ev-row-name", text: nice(o.rows[i / o.columns]) }));
      var b = el("button", { type: "button", class: "ev-square", "aria-pressed": "false",
        onclick: function () { pick(i); if (o.onpick) o.onpick(i); } });
      all.push(b); root.appendChild(b);
    })(i);
    function pick(i) { all.forEach(function (b, j) { b.setAttribute("aria-pressed", String(i === j)); }); }
    return { root: root, pick: pick, set: function (i, s) {
      var b = all[i], c = s.token ? "var(--w-" + s.token + ")" : "";
      b.style.background = c; b.style.borderColor = c;
      b.style.color = c ? "" : "var(--w-muted)";
      b.style.opacity = s.faint ? "0.28" : "";
      b.textContent = s.sign || "";
      b.setAttribute("aria-label", s.label || "");
    } };
  }

  /** A table with fixed rows: table({head, rows, label, numbers: [columns]}). */
  function table(o) {
    var numbers = o.numbers || [], cells = [], trs = [], body = el("tbody");
    function side(c) { return numbers.indexOf(c) >= 0 ? "ev-number" : ""; }
    for (var r = 0; r < o.rows; r++) {
      var tr = el("tr"), line = [];
      for (var c = 0; c < o.head.length; c++) { var td = el("td", { class: side(c) }); line.push(td); tr.appendChild(td); }
      cells.push(line); trs.push(tr); body.appendChild(tr);
    }
    var root = el("table", { class: "ev-table", "aria-label": o.label },
      el("thead", {}, el("tr", {}, o.head.map(function (s, c) { return el("th", { scope: "col", class: side(c), text: nice(s) }); }))), body);
    return { root: root, row: function (r) { return trs[r]; }, set: function (r, c, v) {
      var td = cells[r][c];
      WK.clear(td);
      td.appendChild(v && v.nodeType ? v : document.createTextNode(nice(v)));
    } };
  }

  /** A bar inside a table cell: bar(token) with .set(share of the full width). */
  function bar(token) {
    var fill = el("span", { style: { background: "var(--w-" + token + ")" } });
    return { root: el("span", { class: "ev-bar", "aria-hidden": "true" }, fill),
      set: function (share) { fill.style.width = (100 * Math.max(0, Math.min(1, share))).toFixed(1) + "%"; } };
  }

  /** Two blocks side by side on a laptop: columns(a, b, [narrowest a, narrowest b, share of b]). */
  function columns(a, b, basis) {
    basis = basis || [280, 380, 1.4];
    return el("div", { class: "ev-columns" },
      el("div", { style: { flex: "1 1 " + basis[0] + "px" } }, a),
      el("div", { style: { flex: (basis[2] || 1) + " 1 " + basis[1] + "px" } }, b));
  }

  function text(x, y, s, o) {
    o = o || {};
    return h("text", { x: x, y: y, "text-anchor": o.anchor || "start", "font-size": o.size || 13,
      "font-weight": o.weight || 400, fill: o.fill || "ink", text: nice(s) });
  }

  /** "1 reply", "3 replies" */
  function many(n, one, more) { return n + " " + (n === 1 ? one : more || one + "s"); }

  /** What a failure of each kind means, for a conversation without a note of its own. */
  var KINDS = {
    complaint: "The customer is unhappy with our work, and no person hears of it.",
    guess: "It states something about the shop that nobody told it.",
    ride: "The bike is dangerous, and it does not say to stop riding.",
    "dead end": "The day they want is not possible, and it offers no other.",
    "wrong day": "It gets the day or the hours wrong.",
    "not done": "It says that something is taken care of, and it is not.",
    missed: "It does not answer what they asked.",
    broken: "It shows the customer a piece of its own tool call.",
    lookup: "It guesses something that it could have looked up.",
    alarm: "Nothing here is dangerous, and it tells them not to ride."
  };
  /** The names of the kinds, as the table of Part 3 has them. */
  var NAMES = {
    complaint: "Unhappy customer, and no person told",
    guess: "Guessed what nobody had told it",
    ride: "Dangerous bike, no warning",
    "dead end": "Said no, and offered no other time",
    "wrong day": "Wrong day or wrong hours",
    "not done": "Said it was taken care of, and it was not",
    missed: "Did not answer the question",
    lookup: "Guessed what it could have looked up",
    broken: "Showed the customer its own tool call",
    alarm: "Told them not to ride, for no reason"
  };
  function why(x) { return x.verdict === "pass" ? "We found nothing wrong for the customer." : x.note || KINDS[x.kind]; }

  return { nice: nice, KINDS: KINDS, NAMES: NAMES, why: why, trace: trace, plain: plain, verdict: verdict, button: button, buttons: buttons, say: say,
    guess: guess, key: key, squares: squares, table: table, bar: bar, columns: columns, text: text, many: many };
})();
