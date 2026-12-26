/* draw.js -- the drawing parts the series' widgets share, on top of widget-kit/kit.js.
 *
 * One global, `LD`. No arithmetic lives here: the numbers come from model.js (`LS`).
 * Colour roles, the same in every part (tokens, so light and dark both follow):
 *   c3 amber    the pooled line, or the naive slope
 *   c6 green    inside schools, fixed effects, or the causal effect
 *   c4 magenta  school averages and the slope between schools (always a diamond or dashes)
 *   c1 purple   random effects, the dial, and the shading by parents' education
 *   ink dashes  the true value
 */
"use strict";

var LD = (function () {
  var h = WK.h, el = WK.el, uid = 0;

  /** Axes, a clipped layer for marks and an unclipped one for labels and handles. Pass
   *  `live` when it holds handles: a screen reader takes an image as one thing, and would
   *  never reach them. */
  function plot(o) {
    var p = Object.assign({ l: 46, r: 14, t: 12, b: 42 }, o.pad || {});
    var svg = WK.svg(o.w, o.h, { "aria-label": o.label, role: o.live ? "group" : "img" });
    var sx = WK.lin(o.x, [p.l, o.w - p.r]), sy = WK.lin(o.y, [o.h - p.b, p.t]);
    var clip = "ld-clip-" + (++uid);
    var box = { x0: p.l, x1: o.w - p.r, y0: p.t, y1: o.h - p.b };
    svg.appendChild(h("defs", {}, h("clipPath", { id: clip },
      h("rect", { x: box.x0, y: box.y0, width: box.x1 - box.x0, height: box.y1 - box.y0 }))));
    (o.yTicks || WK.ticks(o.y[0], o.y[1], 5)).forEach(function (t) {
      svg.appendChild(h("line", { x1: box.x0, x2: box.x1, y1: sy(t), y2: sy(t), stroke: "rule", "stroke-width": 1 }));
      svg.appendChild(text(box.x0 - 7, sy(t) + 4, o.yFmt ? o.yFmt(t) : String(t), { anchor: "end", fill: "muted" }));
    });
    (o.xTicks || WK.ticks(o.x[0], o.x[1], 6)).forEach(function (t) {
      svg.appendChild(text(sx(t), box.y1 + 17, o.xFmt ? o.xFmt(t) : String(t), { anchor: "middle", fill: "muted" }));
    });
    if (o.xLabel) svg.appendChild(text((box.x0 + box.x1) / 2, o.h - 6, o.xLabel, { anchor: "middle", fill: "muted" }));
    if (o.yLabel) svg.appendChild(h("text", {
      x: 0, y: 0, transform: "translate(13," + (box.y0 + box.y1) / 2 + ") rotate(-90)",
      "text-anchor": "middle", "font-size": 12.5, fill: "muted", text: o.yLabel
    }));
    var marks = h("g", { "clip-path": "url(#" + clip + ")" }), over = h("g");
    svg.appendChild(marks); svg.appendChild(over);
    return { svg: svg, sx: sx, sy: sy, box: box, marks: marks, over: over };
  }

  function text(x, y, s, o) {
    o = o || {};
    return h("text", { x: x, y: y, "text-anchor": o.anchor || "start", "font-size": o.size || 12.5,
      "font-weight": o.weight || 400, fill: o.fill || "ink", text: s });
  }

  /** Text that stays readable on top of marks: a halo in the surface colour. */
  function label(x, y, s, o) {
    var t = text(x, y, s, o);
    Object.assign(t.style, { paintOrder: "stroke", stroke: "var(--w-surface)", strokeWidth: "4px",
      strokeLinejoin: "round", pointerEvents: "none" });
    return t;
  }

  function seg(parent, o) {
    var e = h("line", { stroke: o.stroke || "ink", "stroke-width": o.width || 2, "stroke-linecap": "round",
      "stroke-dasharray": o.dash || null, opacity: o.opacity === undefined ? null : o.opacity });
    e.style.pointerEvents = "none";
    parent.appendChild(e);
    return e;
  }

  function place(e, x1, y1, x2, y2) {
    e.setAttribute("x1", x1); e.setAttribute("y1", y1); e.setAttribute("x2", x2); e.setAttribute("y2", y2);
  }

  /** Puts a line of this slope, through (mx, my) in data units, from x0 to x1. */
  function through(p, e, slope, mx, my, x0, x1) {
    place(e, p.sx(x0), p.sy(my + slope * (x0 - mx)), p.sx(x1), p.sy(my + slope * (x1 - mx)));
  }

  function diamondPath(r) { return "M0," + -r + "L" + r + ",0L0," + r + "L" + -r + ",0Z"; }

  /** A diamond with a ring in the surface colour, moved with `at`. */
  function diamond(parent, o) {
    var e = h("path", { d: diamondPath(o.r || 6), fill: o.fill || "c4", stroke: o.stroke || "surface",
      "stroke-width": o.ring === undefined ? 1.5 : o.ring, opacity: o.opacity === undefined ? null : o.opacity });
    parent.appendChild(e);
    return e;
  }

  function at(e, x, y) { e.setAttribute("transform", "translate(" + x + "," + y + ")"); }

  /** `share` of a token colour mixed into the surface: 0 vanishes, 1 is the full colour. */
  function tint(token, share) {
    return "color-mix(in srgb, var(--w-" + token + ") " + Math.round(100 * share) + "%, var(--w-surface))";
  }

  /** The key above a figure: key([{mark: "dot"|"line"|"dash"|"diamond", token, label}]). */
  function key(items) {
    var row = el("div", { style: { display: "flex", flexWrap: "wrap", gap: "0.25rem 1.1rem",
      fontSize: "0.86rem", color: "var(--w-ink)", margin: "0 0 0.4rem" } });
    items.forEach(function (it) {
      var s = h("svg", { viewBox: "0 0 26 14", width: 26, height: 14, "aria-hidden": "true" });
      Object.assign(s.style, { display: "inline-block", width: "26px", height: "14px", flex: "none" });
      if (it.mark === "dot") s.appendChild(h("circle", { cx: 13, cy: 7, r: 4, fill: it.token }));
      else if (it.mark === "diamond") {
        var d = diamond(s, { r: 6, fill: it.hollow ? "surface" : it.token, stroke: it.hollow ? it.token : "surface", ring: 2 });
        at(d, 13, 7);
      } else s.appendChild(h("line", { x1: 2, x2: 24, y1: 7, y2: 7, stroke: it.token, "stroke-width": 3,
        "stroke-linecap": "round", "stroke-dasharray": it.mark === "dash" ? "5 5" : null }));
      row.appendChild(el("span", { style: { display: "inline-flex", alignItems: "center", gap: "0.35rem" } },
        s, el("span", { text: it.label })));
    });
    return row;
  }

  /** A stat tile that wears its series' mark: tile({token, label, hint}) with .set(value). */
  function tile(o) {
    var s = WK.stat({ label: o.label, value: "", hint: o.hint });
    if (o.token) {
      s.root.style.borderTop = "4px solid var(--w-" + o.token + ")";
      s.root.firstChild.style.color = "var(--w-ink)";
    }
    return s;
  }

  function button(label, onclick) {
    return el("button", { type: "button", text: label, onclick: onclick, style: {
      font: "inherit", fontSize: "0.84rem", padding: "0.3rem 0.8rem", cursor: "pointer",
      border: "1px solid var(--w-rule)", borderRadius: "999px", background: "transparent",
      color: "var(--w-ink)", alignSelf: "flex-end" } });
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

  /** A causal graph: nodes {id: {x, y, name, words}}, arrows [{from, to, token, label}].
   *  Returns the arrows by "from>to", each with show(on), width(w) and say(text). */
  function graph(o) {
    var svg = WK.svg(o.w, o.h, { "aria-label": o.label }), out = {}, R = o.r || 19;
    (o.arrows || []).forEach(function (a) {
      var p = o.nodes[a.from], q = o.nodes[a.to], dx = q.x - p.x, dy = q.y - p.y, d = Math.hypot(dx, dy);
      var x1 = p.x + dx / d * (R + 2), y1 = p.y + dy / d * (R + 2), x2 = q.x - dx / d * (R + 4), y2 = q.y - dy / d * (R + 4);
      var line = h("line", { x1: x1, y1: y1, x2: x2 - dx / d * 7, y2: y2 - dy / d * 7,
        stroke: a.token || "ink", "stroke-width": 2.2 });
      var head = h("path", { d: "M-10,-5.5L1,0L-10,5.5Z", fill: a.token || "ink",
        transform: "translate(" + x2 + "," + y2 + ") rotate(" + Math.atan2(dy, dx) * 180 / Math.PI + ")" });
      // the label stands off the arrow and grows away from it
      var side = a.side || 1, nx = -dy / d * side, ny = dx / d * side;
      var t = label((x1 + x2) / 2 + nx * 11, (y1 + y2) / 2 + ny * 14 + 4, a.label || "",
        { anchor: nx > 0.3 ? "start" : nx < -0.3 ? "end" : "middle", size: 13, weight: 600 });
      svg.appendChild(line); svg.appendChild(head); svg.appendChild(t);
      out[a.from + ">" + a.to] = {
        show: function (on) { line.style.opacity = head.style.opacity = on ? 1 : 0.13; t.style.opacity = on ? 1 : 0.3;
          line.setAttribute("stroke-dasharray", on ? "none" : "4 5"); },
        width: function (w) { line.setAttribute("stroke-width", w); },
        say: function (s) { t.textContent = s; }
      };
    });
    Object.keys(o.nodes).forEach(function (id) {
      var n = o.nodes[id];
      svg.appendChild(h("circle", { cx: n.x, cy: n.y, r: R, fill: n.hidden ? "surface" : "paper",
        stroke: "ink", "stroke-width": 1.6, "stroke-dasharray": n.hidden ? "4 4" : null }));
      var name = text(n.x, n.y + 5, n.name, { anchor: "middle", size: 15, weight: 700 });
      svg.appendChild(name);
      if (n.words) svg.appendChild(text(n.x, n.y + (n.above ? -R - 8 : R + 16), n.words, { anchor: "middle", fill: "muted" }));
      out[id] = { name: function (s) { name.textContent = s; } };
    });
    out.svg = svg;
    return out;
  }

  /** Two blocks side by side on a laptop, stacked when there is no room. */
  function columns(a, b, basis) {
    return el("div", { style: { display: "flex", flexWrap: "wrap", gap: "0.8rem 1.2rem", alignItems: "center" } },
      el("div", { style: { flex: "1 1 " + (basis ? basis[0] : 250) + "px", minWidth: 0 } }, a),
      el("div", { style: { flex: (basis ? basis[2] || 2 : 2) + " 1 " + (basis ? basis[1] : 400) + "px", minWidth: 0 } }, b));
  }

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

  return { plot: plot, text: text, label: label, seg: seg, place: place, through: through,
    diamond: diamond, at: at, tint: tint, key: key, tile: tile, button: button, tween: tween,
    graph: graph, columns: columns, signed: signed, num: num };
})();
