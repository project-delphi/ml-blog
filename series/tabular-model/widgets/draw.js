/* draw.js -- the drawing parts the series' widgets share, on top of widget-kit/kit.js.
 *
 * One global, `RD`. The arithmetic is in model.js (`RM`) and the results of real runs are
 * in the data-*.js files (`RM_DATA`). The look of the HTML parts is in ../reads.css.
 * Colour roles, the same in every part (tokens, so light and dark both follow):
 *   c5 blue     the labelled rows, the evidence
 *   c4 magenta  the row with the question
 *   c3 amber    a big move, or a 1 in the answer column
 *   c1 purple   a model's forecast
 *   c6 green    the exact answer, worked out by counting
 */
"use strict";

var RD = (function () {
  var h = WK.h, el = WK.el, uid = 0;

  /** Typographic apostrophes, as in the text around the widget. */
  function nice(s) { return String(s).replace(/'/g, "\u2019"); }

  // ------------------------------------------------------------------ figures
  /** Axes, a clipped layer for marks and an unclipped one for labels. Pass `live` when it
   *  holds things to press: a screen reader takes an image as one thing. */
  function plot(o) {
    var p = Object.assign({ l: o.yLabel ? 58 : 46, r: 22, t: 12, b: 42 }, o.pad || {});
    var svg = WK.svg(o.w, o.h, { "aria-label": o.label, role: o.live ? "group" : "img" });
    var sx = WK.lin(o.x, [p.l, o.w - p.r]), sy = WK.lin(o.y, [o.h - p.b, p.t]);
    var clip = "rd-clip-" + (++uid);
    var box = { x0: p.l, x1: o.w - p.r, y0: p.t, y1: o.h - p.b };
    svg.appendChild(h("defs", {}, h("clipPath", { id: clip },
      h("rect", { x: box.x0, y: box.y0, width: box.x1 - box.x0, height: box.y1 - box.y0 }))));
    (o.yTicks || WK.ticks(o.y[0], o.y[1], 5)).forEach(function (t) {
      svg.appendChild(h("line", { x1: box.x0, x2: box.x1, y1: sy(t), y2: sy(t), stroke: "rule", "stroke-width": 1 }));
      svg.appendChild(text(box.x0 - 7, sy(t) + 4, o.yFmt ? o.yFmt(t) : String(t).replace("-", "\u2212"), { anchor: "end", fill: "muted" }));
    });
    (o.xTicks || WK.ticks(o.x[0], o.x[1], 6)).forEach(function (t) {
      svg.appendChild(text(sx(t), box.y1 + 17, o.xFmt ? o.xFmt(t) : String(t).replace("-", "\u2212"), { anchor: "middle", fill: "muted" }));
    });
    if (o.xLabel) svg.appendChild(text((box.x0 + box.x1) / 2, o.h - 6, o.xLabel, { anchor: "middle", fill: "muted" }));
    if (o.yLabel) svg.appendChild(h("text", {
      x: 0, y: 0, transform: "translate(13," + (box.y0 + box.y1) / 2 + ") rotate(-90)",
      "text-anchor": "middle", "font-size": 12.5, fill: "muted", text: nice(o.yLabel)
    }));
    var marks = h("g", { "clip-path": "url(#" + clip + ")" }), over = h("g");
    svg.appendChild(marks); svg.appendChild(over);
    return { svg: svg, sx: sx, sy: sy, box: box, marks: marks, over: over };
  }

  function text(x, y, s, o) {
    o = o || {};
    return h("text", { x: x, y: y, "text-anchor": o.anchor || "start", "font-size": o.size || 12.5,
      "font-weight": o.weight || 400, fill: o.fill || "ink", text: nice(s === undefined ? "" : s) });
  }

  /** Text that stays readable on top of marks: a halo in the surface colour. */
  function label(x, y, s, o) {
    var t = text(x, y, s, o);
    Object.assign(t.style, { paintOrder: "stroke", stroke: "var(--w-surface)", strokeWidth: "4px",
      strokeLinejoin: "round", pointerEvents: "none" });
    return t;
  }

  function seg(parent, x1, y1, x2, y2, o) {
    o = o || {};
    var e = h("line", { x1: x1, y1: y1, x2: x2, y2: y2, stroke: o.stroke || "ink", "stroke-width": o.width || 2,
      "stroke-linecap": "round", "stroke-dasharray": o.dash || null });
    e.style.pointerEvents = "none";
    parent.appendChild(e);
    return e;
  }

  /** An arrow with its head at (x2, y2). Returns the group. */
  function arrow(parent, x1, y1, x2, y2, o) {
    o = o || {};
    var d = Math.hypot(x2 - x1, y2 - y1) || 1, ux = (x2 - x1) / d, uy = (y2 - y1) / d;
    var g = h("g"), token = o.stroke || "ink";
    seg(g, x1, y1, x2 - 7 * ux, y2 - 7 * uy, { stroke: token, width: o.width || 2, dash: o.dash });
    g.appendChild(h("path", { d: "M-10,-5.5L1,0L-10,5.5Z", fill: token,
      transform: "translate(" + x2 + "," + y2 + ") rotate(" + Math.atan2(uy, ux) * 180 / Math.PI + ")" }));
    parent.appendChild(g);
    return g;
  }

  /** The path of a curve through points given in data units. */
  function curve(p, points) {
    return points.map(function (q, i) {
      return (i ? "L" : "M") + p.sx(q[0]).toFixed(2) + "," + p.sy(q[1]).toFixed(2);
    }).join("");
  }

  /** `share` of a token colour mixed into the surface: 0 vanishes, 1 is the full colour. */
  function tint(token, share) {
    return "color-mix(in srgb, var(--w-" + token + ") " + Math.round(100 * share) + "%, var(--w-surface))";
  }

  /** The key above a figure: key([{mark: "dot"|"line"|"dash"|"box", token, label}]). */
  function key(items) {
    var row = el("div", { class: "rm-key" });
    items.forEach(function (it) {
      var s = h("svg", { viewBox: "0 0 26 14", width: 26, height: 14, "aria-hidden": "true" });
      if (it.mark === "dot") s.appendChild(h("circle", { cx: 13, cy: 7, r: 5, fill: it.token }));
      else if (it.mark === "box") s.appendChild(h("rect", { x: 5, y: 1, width: 16, height: 12, rx: 2, fill: it.token }));
      else s.appendChild(h("line", { x1: 2, x2: 24, y1: 7, y2: 7, stroke: it.token, "stroke-width": 3,
        "stroke-linecap": "round", "stroke-dasharray": it.mark === "dash" ? "5 5" : null }));
      row.appendChild(el("span", {}, s, el("span", { text: nice(it.label) })));
    });
    return row;
  }

  // --------------------------------------------------------------- HTML parts
  /** A stat tile that wears its colour role: tile({token, label, hint}) with .set(value). */
  function tile(o) {
    var s = WK.stat({ label: nice(o.label), value: "", hint: o.hint });
    if (o.token) s.root.style.borderTop = "4px solid var(--w-" + o.token + ")";
    s.root.firstChild.style.color = "var(--w-ink)";
    return s;
  }

  /** Put a slider on a value between its steps: the handle goes to the nearest step, and the
   *  number beside it says the value itself. */
  function place(slider, v, words) {
    slider.set(v, true);
    slider.root.querySelector(".widget-control-value").textContent = words;
  }

  function button(label, onclick, strong) {
    return el("button", { type: "button", class: "rm-button" + (strong ? " rm-strong" : ""), text: nice(label), onclick: onclick });
  }

  /** Buttons on one line. */
  function buttons() { return el("div", { class: "rm-buttons" }, Array.prototype.slice.call(arguments)); }

  /** A sentence that says what changed and what did not. Read out when it changes. */
  function say(first) {
    var p = el("p", { class: "rm-say", "aria-live": "polite", text: nice(first || "") });
    return { root: p, set: function (s) { s = nice(s); if (p.textContent !== s) p.textContent = s; } };
  }

  /** "Your guess first": a question, buttons that stay pressed, and a place for the answer.
   *  guess({ask, options: [{value, label}], onpick}) */
  function guess(o) {
    var answer = el("span", { class: "rm-answer", "aria-live": "polite" }), picked = null;
    var all = o.options.map(function (op) {
      var b = button(op.label, function () {
        picked = op.value;
        all.forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); });
        if (o.onpick) o.onpick(op.value, op.label);
      });
      b.setAttribute("aria-pressed", "false");
      return b;
    });
    var ask = el("span", { class: "rm-ask", text: nice(o.ask) });
    var root = el("div", { class: "rm-guess", role: "group", "aria-label": o.ask }, ask, buttons(all), answer);
    return { root: root, get: function () { return picked; },
      ask: function (s) { ask.textContent = nice(s); root.setAttribute("aria-label", s); },
      say: function (s) { answer.textContent = nice(s); },
      reset: function () { picked = null; answer.textContent = "";
        all.forEach(function (x) { x.setAttribute("aria-pressed", "false"); }); } };
  }

  /** A table whose cells can be changed: table({head: [..], rows: n, label, left: [columns]}).
   *  `cell(r, c)` is a td, `row(r)` a tr, `set(r, c, text or node)` fills one. */
  function table(o) {
    var left = o.left || [0], cells = [], trs = [];
    function side(c) { return left.indexOf(c) >= 0 ? "rm-left" : ""; }
    var body = el("tbody");
    for (var r = 0; r < o.rows; r++) {
      var tr = el("tr"), line = [];
      for (var c = 0; c < o.head.length; c++) { var td = el("td", { class: side(c) }); line.push(td); tr.appendChild(td); }
      cells.push(line); trs.push(tr); body.appendChild(tr);
    }
    var heads = o.head.map(function (s, c) {
      var th = el("th", { scope: "col", class: side(c) });
      if (typeof s === "string") th.textContent = s; else th.appendChild(s);
      return th;
    });
    var root = el("table", { class: "rm-table", "aria-label": o.label },
      el("thead", {}, el("tr", {}, heads)), body);
    return { root: root, head: heads, cell: function (r, c) { return cells[r][c]; }, row: function (r) { return trs[r]; },
      set: function (r, c, v) {
        var td = cells[r][c];
        if (v && v.nodeType) { WK.clear(td); td.appendChild(v); }
        else if (td.textContent !== String(v) || td.firstElementChild) td.textContent = v;
        return td;
      } };
  }

  /** A bar inside a table cell: bar(token) with .set(share of the full width). */
  function bar(token) {
    var fill = el("span", { style: { background: "var(--w-" + token + ")" } });
    return { root: el("span", { class: "rm-bar", "aria-hidden": "true" }, fill),
      set: function (share) { fill.style.width = (100 * Math.max(0, Math.min(1, share))).toFixed(1) + "%"; } };
  }

  /** Runs step(t) for t from 0 to 1 over `ms`, or once at 1 when the reader wants no motion.
   *  Returns a function that stops it. */
  function tween(ms, step) {
    var still = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (still || !ms) { step(1); return function () {}; }
    var t0 = null, id = null, live = true;
    function tick(now) {
      if (!live) return;
      if (t0 === null) t0 = now;
      var t = Math.min(1, (now - t0) / ms);
      step(t * t * (3 - 2 * t));
      if (t < 1) id = requestAnimationFrame(tick);
    }
    id = requestAnimationFrame(tick);
    return function () { live = false; if (id) cancelAnimationFrame(id); };
  }

  /** Two blocks side by side on a laptop: columns(a, b, [narrowest a, narrowest b, share of b]). */
  function columns(a, b, basis) {
    basis = basis || [250, 400, 2];
    return el("div", { class: "rm-columns" },
      el("div", { style: { flex: "1 1 " + basis[0] + "px" } }, a),
      el("div", { style: { flex: (basis[2] || 1) + " 1 " + basis[1] + "px" } }, b));
  }

  // ------------------------------------------------------------------ numbers
  /** A number that always shows its sign, except when it rounds to 0. */
  function signed(v, d) {
    var s = Math.abs(v).toFixed(d === undefined ? 2 : d);
    return (Number(s) === 0 ? "" : v < 0 ? "\u2212" : "+") + s;
  }
  /** A number with a true minus sign, and no "-0.00". */
  function num(v, d) {
    var s = Math.abs(v).toFixed(d === undefined ? 2 : d);
    return (v < 0 && Number(s) !== 0 ? "\u2212" : "") + s;
  }
  /** Dollars with a sign in front: +$1.60, or −$0.99, never split at the end of a line. */
  function dollars(v, sign) {
    return (v < 0 && Math.abs(v) >= 0.005 ? "\u2212\u2060" : sign ? "+" : "") + "$" + Math.abs(v).toFixed(2);
  }
  /** 65536 as 65,536. */
  function count(n) { return Math.round(n).toLocaleString("en-GB"); }

  return { nice: nice, plot: plot, text: text, label: label, seg: seg, arrow: arrow, curve: curve, tint: tint, key: key,
    tile: tile, place: place, button: button, buttons: buttons, say: say, guess: guess, table: table, bar: bar,
    tween: tween, columns: columns, signed: signed, num: num, dollars: dollars, count: count };
})();
