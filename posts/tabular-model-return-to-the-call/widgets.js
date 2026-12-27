/* widgets.js -- the evening, the bill and the last day, for "A Good Forecast Is Not a Good
 * Trade". Closes come from RM_DATA.call and forecasts from RM_DATA.forecasts. The share
 * prices on the slider of the last widget are imagined, and it says so.
 */
"use strict";

// ---------------------------------------------------------------------------
// 1. Three evenings: forecasts, three outcomes to uncover, and what follows from them.
WK.mount("widget-evening", function (root) {
  var el = WK.el, D = RM_DATA.forecasts, Q = RM_DATA.call.quoted, at = 0, open = [false, false, false], picked = {};
  var INDEX = [0.208, -1.066, -0.160], DAYS = ["10 to 11 December", "11 to 12 December", "12 to 15 December"];
  var WHO = [["the plain count", "rate64"], ["VIX alone", "vix"], ["Causilo, long table", "causilo_all"], ["Causilo, short table", "causilo_64"], ["our small reader", "reader7"]];
  var frame = WK.frame({ title: "Uncover one outcome at a time", badge: "real closes" });
  root.appendChild(frame.root);
  var pick = WK.toggle({ label: "From one close to the next", value: 0, options: DAYS.map(function (d, i) { return { value: i, label: d }; }), onchange: function (v) { at = v; open = [false, false, false]; picked = {}; draw(); } });
  pick.root.classList.add("rm-wide"); frame.controls.appendChild(pick.root);
  var left = el("div"), right = el("div"); frame.body.appendChild(RD.columns(left, right, [330, 330, 1]));
  var f = RD.table({ head: ["Forecaster", "Chance of a big move", "Loss"], rows: 5, label: "Forecasts" });
  WHO.forEach(function (w, i) { f.set(i, 0, w[0]); }); left.appendChild(f.root);
  var o = RD.table({ head: ["Outcome", "Change", ""], rows: 3, label: "Outcomes" });
  ["the index", "one share of SPY", "the call"].forEach(function (n, i) { o.set(i, 0, n); });
  var buttons = [0, 1, 2].map(function (i) { var b = RD.button("uncover", function () { open[i] = true; draw(); }); b.style.padding = "0.1rem 0.7rem"; o.set(i, 2, b); return b; });
  right.appendChild(o.root);
  var s = RD.table({ head: ["Does it follow from what you see?", "", ""], rows: 4, label: "Conclusions" });
  frame.body.appendChild(s.root);
  var CLAIMS = [
    ["Every forecast was on the right side of 50%.", function () { return Math.abs(INDEX[at]) < 1; }, function (t) { return t ? "It does. All were below 50%, and the move was smaller than 1%." : "It does not. The index moved more than 1%, and all were below 50%."; }, 0],
    ["The call moved the same way as SPY.", function () { return (Q[at + 1].spy > Q[at].spy) === (Q[at + 1].call > Q[at].call); }, function (t) { return t ? "It does, on this day." : "It does not. They went opposite ways."; }, 1],
    ["The forecaster with the smallest loss is the best one.", function () { return false; }, function () { return "It does not. This is one evening. Part 11 needed 502, and even they did not settle it."; }, 0],
    ["Buying the call at the first close and selling at the second would have brought the difference.", function () { return false; }, function () { return "It does not. A close is the last trade that somebody made. Nobody promised you that price."; }, 2]
  ];
  var rows = CLAIMS.map(function (c, i) {
    var text = el("span", { text: c[0] }), note = el("div", { class: "rm-answer", "aria-live": "polite", style: { fontWeight: 600 } });
    s.cell(i, 0).classList.add("rm-wrap"); s.set(i, 0, el("div", {}, text, note));
    var b = [["follows", true], ["does not", false]].map(function (x, j) {
      var y = RD.button(x[0], function () { picked[i] = x[1]; draw(); }); y.style.padding = "0.1rem 0.7rem"; s.set(i, j + 1, y); return y;
    });
    return { note: note, b: b };
  });
  var say = RD.say(); frame.body.appendChild(say.root);
  frame.note.textContent = "Closes of the S&P 500, of SPY and of the call with strike $600 and expiry 19 December 2025. The forecasts are those of Part 11.";
  function draw() {
    var i = D.dates.indexOf(Q[at].date), y = +D.y[i];
    WHO.forEach(function (w, r) { var p = D.p[w[1]][i]; f.set(r, 1, WK.fmt.pct(p, 1)); f.set(r, 2, open[0] ? RM.logLoss(p, y).toFixed(3) : "?"); });
    var text = [RD.signed(INDEX[at], 2) + "%", RD.dollars(Q[at + 1].spy - Q[at].spy, true), RD.dollars(Q[at + 1].call - Q[at].call, true)];
    text.forEach(function (x, r) { o.set(r, 1, open[r] ? x : "?"); buttons[r].disabled = open[r]; });
    CLAIMS.forEach(function (c, r) {
      var ready = open[c[3]] && (r !== 1 || open[2]), t = c[1]();
      rows[r].b.forEach(function (b, j) { b.disabled = !ready; b.setAttribute("aria-pressed", String(picked[r] === (j === 0))); });
      rows[r].note.textContent = ready && picked[r] !== undefined ? (picked[r] === t ? "Right. " : "") + c[2](t) : "";
    });
    say.set(open.every(Boolean) ? "Three outcomes of the same night. The forecasts were about the first one only." : open[0] ? "The question of the forecasts is settled: " + (y ? "a big move." : "no big move.") + " It says nothing yet about the other two rows." : "Start with the index. That is what the forecasts were about.");
  }
  draw();
});

// ---------------------------------------------------------------------------
// 2. When can you buy, and which numbers does the bill need?
WK.mount("widget-bill", function (root) {
  var el = WK.el, when = "close", ticked = {}, checked = false;
  var ITEMS = [["the price a seller asked when you bought", true], ["the call’s closing price on Thursday", false], ["the price a buyer offered when you sold", true], ["how often the model was right last year", false], ["the exact times of both", true], ["how many contracts were on offer at those prices", true], ["the reason why the call fell", false], ["the fees", true]];
  var frame = WK.frame({ title: "Write the bill for one trade", badge: "your turn" });
  root.appendChild(frame.root);
  var pick = WK.toggle({ label: "You buy the call", value: when, options: [{ value: "close", label: "on Wednesday, at the closing price" }, { value: "open", label: "on Thursday, after the opening" }], onchange: function (v) { when = v; draw(); } });
  pick.root.classList.add("rm-wide"); frame.controls.appendChild(pick.root);
  var holder = el("div"), first = RD.say(); frame.body.appendChild(holder); frame.body.appendChild(first.root);
  frame.body.appendChild(el("p", { class: "rm-ask", text: "Which numbers do you need to know what the trade brought in?", style: { margin: "0.9rem 0 0.3rem" } }));
  var list = el("div", { style: { display: "grid", gridTemplateColumns: "1fr 1fr", gap: "0.2rem 1rem", fontSize: "0.92rem" } });
  var boxes = ITEMS.map(function (x, i) { var c = WK.check({ label: x[0], value: false, onchange: function (v) { ticked[i] = v; checked = false; draw(); } }); list.appendChild(c.root); return c; });
  frame.body.appendChild(list);
  frame.body.appendChild(el("div", { style: { marginTop: "0.7rem" } }, RD.buttons(RD.button("Check my list", function () { checked = true; draw(); }, true))));
  var say = RD.say(); frame.body.appendChild(say.root);
  frame.note.textContent = "Our data has the closing prices of the call and how many contracts changed hands each day. It has no asked or offered prices at all.";
  function draw() {
    WK.clear(holder);
    var svg = WK.svg(760, 118, { "aria-label": "A time line from Wednesday’s close to Thursday’s close", role: "img" }), X = [90, 250, 420, 590, 700];
    RD.seg(svg, 30, 62, 730, 62, { stroke: "muted", width: 2 });
    [["Wednesday’s close", X[0], "c5"], ["the table is ready", X[1] - 20, "c5"], ["the forecast is ready", X[2] - 20, "c1"], ["Thursday opens", X[3], "c5"]].forEach(function (m) {
      svg.appendChild(WK.h("circle", { cx: m[1], cy: 62, r: 6, fill: m[2] })); svg.appendChild(RD.text(m[1], 88, m[0], { anchor: "middle", size: 12.5 }));
    });
    var x = when === "close" ? X[0] : X[3] + 50, bad = when === "close";
    RD.arrow(svg, x, 24, x, 52, { stroke: bad ? "c3" : "c6", width: 2.5 });
    svg.appendChild(RD.text(x, 17, bad ? "you buy here?" : "you buy here", { anchor: "middle", weight: 700, fill: bad ? "c3" : "c6" }));
    holder.appendChild(svg);
    first.set(bad ? "Not possible. The forecast is made out of Wednesday’s closing values, so it does not exist yet when Wednesday closes." : "Possible. But now you pay Thursday’s price, and by then the whole market has slept on the same news.");
    var missing = ITEMS.filter(function (it, i) { return it[1] && !ticked[i]; }), extra = ITEMS.filter(function (it, i) { return !it[1] && ticked[i]; });
    say.set(!checked ? "" : missing.length || extra.length
      ? (missing.length ? "Still missing: " + missing.map(function (i) { return i[0]; }).join("; ") + ". " : "") + (extra.length ? "Not part of the bill: " + extra.map(function (i) { return i[0]; }).join("; ") + "." : "")
      : "That is the whole bill, and we have none of these numbers. So the result of this trade is unknown. It is not −$0.99.");
  }
  draw();
});

// ---------------------------------------------------------------------------
// 3. Keep the call to its last day, or sell it before.
WK.mount("widget-expiry", function (root) {
  var el = WK.el, K = RM_DATA.call.strike, paid = RM_DATA.call.quoted[0].call, keep = true, spy = 720;
  var frame = WK.frame({ title: "What does the call bring in?", badge: "imagined share prices" });
  root.appendChild(frame.root);
  var way = WK.toggle({ label: "You bought at $" + paid.toFixed(2) + " and", value: "keep", options: [{ value: "keep", label: "keep it to the last day" }, { value: "sell", label: "sell it before" }], onchange: function (v) { keep = v === "keep"; draw(); } });
  way.root.classList.add("rm-wider"); frame.controls.appendChild(way.root);
  var s = WK.slider({ label: "Imagine SPY at", min: 540, max: 800, step: 1, value: spy, fmt: function (v) { return "$" + (+v).toFixed(v % 1 ? 2 : 0); }, oninput: function (v) { spy = v; draw(); } });
  frame.controls.appendChild(s.root);
  frame.controls.appendChild(RD.buttons(RD.button("The real last day: $680.59", function () { spy = 680.59; RD.place(s, spy, "$680.59"); draw(); })));
  var holder = el("div"), tiles = [RD.tile({ label: "using the call pays" }), RD.tile({ label: "you paid" }), RD.tile({ token: "c1", label: "result per share" })];
  frame.body.appendChild(holder); frame.body.appendChild(el("div", { class: "widget-stats" }, tiles.map(function (t) { return t.root; })));
  var say = RD.say(); frame.body.appendChild(say.root);
  frame.note.textContent = "The strike is $600. We pretend that somebody paid Wednesday’s closing price of $90.43 a share, without fees. A contract is for 100 shares.";
  function draw() {
    WK.clear(holder);
    var pay = Math.max(spy - K, 0), result = pay - paid;
    var p = RD.plot({ w: 760, h: 260, x: [540, 800], y: [-100, 120], xTicks: [550, 600, 650, 700, 750, 800], xFmt: function (v) { return "$" + v; }, yTicks: [-100, -50, 0, 50, 100], yFmt: function (v) { return RD.num(v, 0); }, xLabel: keep ? "SPY on the last day" : "SPY on the day you sell", yLabel: "result, $ per share", label: "Result against the price of SPY" });
    holder.appendChild(p.svg);
    RD.seg(p.marks, p.sx(540), p.sy(0), p.sx(800), p.sy(0), { stroke: "muted", width: 1.2 });
    if (keep) {
      p.marks.appendChild(WK.h("path", { d: RD.curve(p, [[540, -paid], [K, -paid], [800, 800 - K - paid]]), fill: "none", stroke: "c1", "stroke-width": 2.8 }));
      p.marks.appendChild(WK.h("circle", { cx: p.sx(spy), cy: p.sy(result), r: 7, fill: "c1" }));
      p.marks.appendChild(WK.h("circle", { cx: p.sx(K + paid), cy: p.sy(0), r: 4.5, fill: "ink" }));
      p.over.appendChild(RD.label(p.sx(K + paid) + 9, p.sy(0) + 18, "even at $" + (K + paid).toFixed(2)));
    } else {
      p.marks.appendChild(WK.h("path", { d: RD.curve(p, [[540, -paid], [K, -paid], [800, 800 - K - paid]]), fill: "none", stroke: "muted", "stroke-width": 1.6, "stroke-dasharray": "3 6" }));
      p.over.appendChild(RD.label((p.box.x0 + p.box.x1) / 2, p.sy(62), "execution unknown", { anchor: "middle", weight: 700, size: 17, fill: "c3" }));
    }
    tiles[0].set("$" + pay.toFixed(2)); tiles[1].set("$" + paid.toFixed(2)); tiles[2].set(keep ? RD.dollars(result, true) : "unknown");
    say.set(keep ? (pay ? "On the last day only one thing counts: SPY is $" + pay.toFixed(2) + " over the strike." : "SPY is not above the strike, so the call is not used and pays nothing.") + " After the price of the call, that is " + RD.dollars(result, true) + " a share."
      : "Before the last day the line is no help. What you get is what a buyer offers at that moment, and that also depends on the time left and on the moves that people expect. We would need a real offer.");
  }
  draw();
});
