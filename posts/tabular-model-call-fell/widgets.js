/* widgets.js -- the covered option price and the 115 days of "What Should We Ask the
 * Model?". Four quoted closes and 115 undated changes (RM_DATA.call); the split of a
 * price is RM.split, the drawing parts are RD.
 */
"use strict";

// ---------------------------------------------------------------------------
// 1. SPY's two closes are open, the call's second close is covered.
WK.mount("widget-call", function (root) {
  var el = WK.el, h = WK.h, Q = RM_DATA.call.quoted, K = RM_DATA.call.strike;
  var names = ["Wed 10 Dec", "Thu 11 Dec", "Fri 12 Dec", "Mon 15 Dec"], at = 0, open = false;
  var frame = WK.frame({ title: "Guess the call", badge: "real closes, December 2025" });
  root.appendChild(frame.root);

  var pick = WK.toggle({ label: "From one close to the next", value: 0, options: [
    { value: 0, label: "Wed 10 → Thu 11" }, { value: 1, label: "Thu 11 → Fri 12" }, { value: 2, label: "Fri 12 → Mon 15" }],
    onchange: function (v) { at = v; open = false; ask.reset(); draw(); } });
  var show = RD.button("Uncover the call", function () { open = true; draw(); }, true);
  var reset = RD.button("Start again", function () { at = 0; open = false; pick.set(0, true); ask.reset(); draw(); });
  pick.root.classList.add("rm-wider");
  frame.controls.appendChild(pick.root);
  frame.controls.appendChild(el("div", { class: "widget-control rm-buttons" }, show, reset));

  var ask = RD.guess({ ask: "", options: [{ value: 1, label: "The call went up" }, { value: -1, label: "The call went down" }],
    onpick: function () { if (!open) ask.say("Noted. Now uncover the call."); else judge(); } });
  frame.body.appendChild(ask.root);

  var t = RD.table({ head: ["Per share", "", "", "Change"], rows: 4, label: "The two closes, taken apart" });
  frame.body.appendChild(t.root);

  var W = 720, svg = WK.svg(W, 128, { "aria-label": "The change in what the call would pay now, the change in the rest, and the two added up" });
  var x = WK.lin([-11.5, 11.5], [150, W - 20]);   // room for a label between the longest bar and its name
  svg.appendChild(h("line", { x1: x(0), x2: x(0), y1: 4, y2: 124, stroke: "muted", "stroke-width": 1.5 }));
  var bars = [["if used now", "c5"], ["the rest", "c4"], ["the call", "ink"]].map(function (b, i) {
    var y = 10 + 39 * i;
    svg.appendChild(RD.text(140, y + 19, b[0], { anchor: "end", weight: i === 2 ? 700 : 400 }));
    var rect = h("rect", { y: y, height: 28, rx: 3, fill: b[1] }), txt = RD.label(0, y + 19, "", { weight: 700 });
    svg.appendChild(rect); svg.appendChild(txt);
    return function (v, hide) {
      rect.setAttribute("x", hide ? x(0) : Math.min(x(0), x(v))); rect.setAttribute("width", hide ? 0 : Math.max(1, Math.abs(x(v) - x(0))));
      txt.textContent = hide ? "?" : RD.dollars(v, true); txt.setAttribute("x", hide ? x(0) + 8 : v < 0 ? x(v) - 8 : x(v) + 8);
      txt.setAttribute("text-anchor", !hide && v < 0 ? "end" : "start");
    };
  });
  frame.body.appendChild(svg);
  var say = RD.say(); frame.body.appendChild(say.root);
  frame.note.textContent = "The call is SPY251219C00600000: the right to buy a share of SPY for $600 until 19 December 2025. Closing prices from ChartExchange, in dollars per share.";

  function judge() {
    var up = Q[at + 1].call > Q[at].call ? 1 : -1, spy = Q[at + 1].spy > Q[at].spy ? 1 : -1;
    if (ask.get()) ask.say((ask.get() === up ? "You were right: it went " : "It went ") + (up > 0 ? "up" : "down") + (up === spy ? ", as SPY did." : ", the opposite of SPY."));
  }
  function draw() {
    var a = Q[at], b = Q[at + 1], sa = RM.split(a.spy, a.call, K), sb = RM.split(b.spy, b.call, K), move = b.spy - a.spy;
    ask.ask("SPY closed at $" + a.spy.toFixed(2) + ", and then at $" + b.spy.toFixed(2) + ". What did the call do?");
    t.head[1].textContent = names[at]; t.head[2].textContent = names[at + 1];
    var cover = function (v) { return open ? v : el("span", { class: "rm-blank", text: "?" }); };
    [["SPY closed at", a.spy, b.spy, true], ["The call would pay, if used now", sa.now, sb.now, true],
      ["The rest of its price", sa.rest, sb.rest, false], ["The call closed at", a.call, b.call, false]].forEach(function (r, i) {
      t.set(i, 0, r[0]); t.set(i, 1, RD.dollars(r[1]));
      t.set(i, 2, r[3] ? RD.dollars(r[2]) : cover(RD.dollars(r[2]))); t.set(i, 3, r[3] ? RD.dollars(r[2] - r[1], true) : cover(RD.dollars(r[2] - r[1], true)));
    });
    t.row(3).style.fontWeight = 700;
    bars[0](sb.now - sa.now); bars[1](sb.rest - sa.rest, !open); bars[2](b.call - a.call, !open);
    show.disabled = open;
    say.set(!open ? "SPY " + (move > 0 ? "rose" : "fell") + " by $" + Math.abs(move).toFixed(2) + ", so using the call would pay $" + Math.abs(move).toFixed(2) + (move > 0 ? " more" : " less") + ". The last two rows are covered."
      : "What the call would pay changed by " + RD.dollars(sb.now - sa.now, true) + " and the rest of its price by " + RD.dollars(sb.rest - sa.rest, true) + ". Together that is " + RD.dollars(b.call - a.call, true) + ".");
    if (open) judge();
  }
  draw();
});

// ---------------------------------------------------------------------------
// 2. The same question put to 115 days, and three ways to divide.
WK.mount("widget-signs", function (root) {
  var el = WK.el, h = WK.h, pts = RM_DATA.call.changes, group = "all", box = null;
  var frame = WK.frame({ title: "Out of which days?", badge: "115 real changes" });
  root.appendChild(frame.root);
  var pick = WK.toggle({ label: "Count among", value: "all", options: [{ value: "all", label: "all days" },
    { value: "up", label: "days when SPY rose" }, { value: "down", label: "days when the call fell" }],
    onchange: function (v) { group = v; draw(); } });
  pick.root.classList.add("rm-wide"); frame.controls.appendChild(pick.root);

  var p = RD.plot({ w: 420, h: 330, x: [-2.9, 1.8], y: [-21, 17], live: true, pad: { l: 50, r: 8 },
    xLabel: "SPY, change in %", yLabel: "the call, change in %", label: "115 daily changes of SPY and of the call" });
  var shade = h("rect", { fill: "c3", "fill-opacity": 0.16 }); p.marks.appendChild(shade);
  RD.seg(p.marks, p.sx(0), p.box.y0, p.sx(0), p.box.y1, { stroke: "muted", width: 1.3 });
  RD.seg(p.marks, p.box.x0, p.sy(0), p.box.x1, p.sy(0), { stroke: "muted", width: 1.3 });
  var dots = pts.map(function (d) { var c = h("circle", { cx: p.sx(d[0]), cy: p.sy(d[1]), r: 4, stroke: "surface", "stroke-width": 0.8 }); p.marks.appendChild(c); return c; });

  var t = RD.table({ head: ["", "call fell", "call rose", "total"], rows: 3, label: "How often the two moved together" });
  [["SPY fell", 0], ["SPY rose", 1]].forEach(function (r) {
    t.set(r[1], 0, r[0]);
    [0, 1].forEach(function (c) {
      var n = pts.filter(function (d) { return d[2] === r[1] && d[3] === c; }).length;
      var b = el("button", { type: "button", class: "rm-cell", text: String(n), "aria-label": r[0] + ", call " + (c ? "rose" : "fell") + ": " + n + " days",
        onclick: function () { box = [r[1], c]; draw(); } });
      b.where = [r[1], c]; t.set(r[1], c + 1, b);
    });
    t.set(r[1], 3, pts.filter(function (d) { return d[2] === r[1]; }).length);
  });
  t.set(2, 0, "total"); [0, 1].forEach(function (c) { t.set(2, c + 1, pts.filter(function (d) { return d[3] === c; }).length); }); t.set(2, 3, pts.length);
  var big = RD.tile({ token: "c3", label: "" }), say = RD.say();
  big.root.style.marginTop = "0.6rem";
  frame.body.appendChild(RD.columns(p.svg, el("div", {}, t.root, big.root), [360, 280, 1]));
  frame.body.appendChild(say.root);
  frame.note.textContent = "Press a number in the table to count those days. Closes from 9 July to 19 December 2025, the last 116 sessions of this contract’s life. The points carry no dates.";
  box = [1, 0];

  function inGroup(d) { return group === "all" || (group === "up" ? d[2] === 1 : d[3] === 0); }
  function draw() {
    var all = pts.filter(inGroup), hit = all.filter(function (d) { return d[2] === box[0] && d[3] === box[1]; });
    dots.forEach(function (c, i) { var d = pts[i], on = inGroup(d), m = d[2] === box[0] && d[3] === box[1];
      c.style.fill = "var(--w-" + (m ? "c3" : "c5") + ")"; c.style.opacity = on ? 0.9 : 0.13; });
    shade.setAttribute("x", box[0] ? p.sx(0) : p.box.x0); shade.setAttribute("width", box[0] ? p.box.x1 - p.sx(0) : p.sx(0) - p.box.x0);
    shade.setAttribute("y", box[1] ? p.box.y0 : p.sy(0)); shade.setAttribute("height", box[1] ? p.sy(0) - p.box.y0 : p.box.y1 - p.sy(0));
    t.root.querySelectorAll("button").forEach(function (b) { var on = b.where[0] === box[0] && b.where[1] === box[1];
      b.style.borderColor = on ? "var(--w-c3)" : ""; b.style.borderWidth = on ? "2px" : ""; b.setAttribute("aria-pressed", String(on)); });
    var what = "SPY " + (box[0] ? "rose" : "fell") + " and the call " + (box[1] ? "rose" : "fell");
    big.set(hit.length + " / " + all.length + " = " + WK.fmt.pct(hit.length / all.length, 1));
    big.root.querySelector(".widget-stat-label").textContent = what;
    say.set("Out of " + all.length + (group === "all" ? " days in all" : group === "up" ? " days when SPY rose" : " days when the call fell") + ", " + hit.length + " are days when " + what + ".");
  }
  draw();
});
