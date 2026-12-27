/* widgets.js -- the scale of rates in "What Six Examples Can Teach".
 * The reader chooses which rates are possible and how many days have been seen; the belief
 * and the forecast are worked out live (RM.weigh, RM.betaPdf). The 2, 6 and 64 real days
 * are the ones that were finished on 26 February 2020.
 */
"use strict";

WK.mount("widget-rates", function (root) {
  var el = WK.el, h = WK.h;
  var SETS = { two: [0.25, 0.75], nine: [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9] };
  var START = { set: "two", k: 0, m: 0, a: 1, b: 1 };
  var state = Object.assign({}, START);

  var frame = WK.frame({ title: "What is the rate of big moves?", badge: "live arithmetic" });
  root.appendChild(frame.root);
  var ask = RD.guess({ ask: "One big move in 2 days, or three in 6. Which should make us surer that the rate is near 50%?",
    options: [{ value: 2, label: "1 in 2" }, { value: 6, label: "3 in 6" }, { value: 0, label: "Same share, same evidence" }],
    onpick: function (v) { state.a = state.b = 1; a.set(1, true); b.set(1, true); draw(); ask.say(v === 6 ? "Good. Allow every rate, and compare the width of the two beliefs."
      : "Allow every rate, then switch between the last 2 days and the last 6. The peak stays put. Watch the width."); } });
  frame.body.appendChild(ask.root);

  // ---- controls
  var set = WK.toggle({ label: "Rates we allow", value: "two", options: [{ value: "two", label: "two" }, { value: "nine", label: "nine" }, { value: "all", label: "every rate" }],
    onchange: function (v) { state.set = v; draw(); } });
  function preset(label, k, m) { return RD.button(label, function () { state.k = k; state.m = m; draw(); }); }
  var add1 = RD.button("+ a big move", function () { state.k = Math.min(60, state.k + 1); draw(); });
  var add0 = RD.button("+ a quiet day", function () { state.m = Math.min(120, state.m + 1); draw(); });
  var a = WK.slider({ label: "Imaginary big moves, a", min: 1, max: 20, step: 1, value: 1, oninput: function (v) { state.a = v; draw(); } });
  var b = WK.slider({ label: "Imaginary quiet days, b", min: 1, max: 40, step: 1, value: 1, oninput: function (v) { state.b = v; draw(); } });
  var reset = RD.button("Start again", function () { state = Object.assign({}, START); set.set("two", true); a.set(1, true); b.set(1, true); ask.reset(); draw(); });
  frame.controls.appendChild(set.root);
  frame.controls.appendChild(el("div", { class: "rm-wide rm-buttons" }, add1, add0, preset("the last 2 days", 1, 1), preset("the last 6 days", 3, 3), preset("the last 64 days", 8, 56), reset));
  [a.root, b.root].forEach(function (r) { frame.controls.insertBefore(r, frame.controls.lastChild); });

  // ---- the figure
  var keyBox = el("div"); frame.body.appendChild(keyBox);
  var W = 720, H = 235, holder = el("div"); frame.body.appendChild(holder);
  var say = RD.say(); frame.body.appendChild(say.root);
  var tiles = [RD.tile({ label: "big moves seen" }), RD.tile({ token: "c1", label: "forecast for the next day" }), RD.tile({ token: "c5", label: "" })];
  tiles.forEach(function (t) { frame.stats.appendChild(t.root); });
  frame.note.textContent = "The imaginary days work once every rate is allowed. With 1 and 1, every rate starts out equally likely. The last 2, 6 and 64 days are those that were finished on 26 February 2020.";

  function draw() {
    var n = state.k + state.m, smooth = state.set === "all", forecast, low;
    WK.clear(holder); WK.clear(keyBox);
    [a.root, b.root].forEach(function (r) { r.style.visibility = smooth ? "visible" : "hidden"; });
    if (!smooth) {
      var rates = SETS[state.set], start = rates.map(function () { return 1 / rates.length; }), w = RM.weigh(rates, start, state.k, state.m);
      forecast = RM.dot(w, rates);
      var p = RD.plot({ w: W, h: H, x: [0, 1], y: [0, 1], xTicks: rates, xFmt: function (v) { return WK.fmt.pct(v); }, yFmt: function (v) { return WK.fmt.pct(v); },
        xLabel: "rate of big moves", yLabel: "belief", label: "Belief in each allowed rate, before and after the days", pad: { t: 26 } });
      var wide = state.set === "two" ? 70 : 44;
      rates.forEach(function (r, i) {
        p.marks.appendChild(h("rect", { x: p.sx(r) - wide / 2, y: p.sy(w[i]), width: wide, height: p.sy(0) - p.sy(w[i]), fill: "c5", rx: 2 }));
        RD.seg(p.marks, p.sx(r) - wide / 2, p.sy(start[i]), p.sx(r) + wide / 2, p.sy(start[i]), { stroke: "ink", width: 2, dash: "5 4" });
        p.over.appendChild(RD.label(p.sx(r), p.sy(w[i]) - 6, WK.fmt.pct(w[i], w[i] < 0.995 && w[i] > 0.005 ? 1 : 0), { anchor: "middle", weight: 600 }));
      });
      mark(p, forecast); holder.appendChild(p.svg);
      low = w.indexOf(Math.max.apply(null, w));
      var even = w[low] - Math.min.apply(null, w) < 1e-9;
      tiles[2].set(even ? "all equal" : WK.fmt.pct(rates[low]));
      tiles[2].root.querySelector(".widget-stat-label").textContent = (even ? "belief in each rate: " + WK.fmt.pct(w[low], 0) : "most believed rate (belief " + WK.fmt.pct(w[low], 0) + ")");
      keyBox.appendChild(RD.key([{ mark: "dash", token: "ink", label: "belief before the days" }, { mark: "box", token: "c5", label: "belief after the days" }, { mark: "line", token: "c1", label: "forecast" }]));
    } else {
      var A = state.a + state.k, B = state.b + state.m, i, x, top = 0, before = [], after = [], like = [], peak = n ? state.k / n : 0;
      var lnL = function (r) { return (state.k ? state.k * Math.log(r) : 0) + (state.m ? state.m * Math.log(1 - r) : 0); };
      for (i = 1; i < 500; i++) { x = i / 500; before.push([x, RM.betaPdf(x, state.a, state.b)]); after.push([x, RM.betaPdf(x, A, B)]); top = Math.max(top, before[i - 1][1], after[i - 1][1]); }
      top *= 1.12;
      for (i = 1; i < 500; i++) { x = i / 500; like.push([x, 0.5 * top * Math.exp(lnL(x) - (n && peak > 0 && peak < 1 ? lnL(peak) : 0))]); }
      forecast = A / (A + B);
      var q = RD.plot({ w: W, h: H, x: [0, 1], y: [0, top], xFmt: function (v) { return WK.fmt.pct(v); }, yFmt: function () { return ""; }, pad: { l: 30 },
        xLabel: "rate of big moves", yLabel: "belief", label: "Belief spread over every rate, before and after the days" });
      var range = RM.betaInterval(A, B, 0.9);
      q.marks.appendChild(h("path", { d: RD.curve(q, after) + "L" + q.sx(1) + "," + q.sy(0) + "L" + q.sx(0) + "," + q.sy(0) + "Z", fill: "c5", "fill-opacity": 0.22 }));
      q.marks.appendChild(h("path", { d: RD.curve(q, after), fill: "none", stroke: "c5", "stroke-width": 2.6 }));
      q.marks.appendChild(h("path", { d: RD.curve(q, before), fill: "none", stroke: "ink", "stroke-width": 2, "stroke-dasharray": "5 4" }));
      if (n) q.marks.appendChild(h("path", { d: RD.curve(q, like), fill: "none", stroke: "c3", "stroke-width": 1.8 }));
      RD.seg(q.over, q.sx(range[0]), q.box.y1 - 5, q.sx(range[1]), q.box.y1 - 5, { stroke: "c5", width: 7 });
      mark(q, forecast); holder.appendChild(q.svg);
      tiles[2].set(WK.fmt.pct(range[0]) + " to " + WK.fmt.pct(range[1])); tiles[2].root.querySelector(".widget-stat-label").textContent = "holds 90% of the belief";
      keyBox.appendChild(RD.key([{ mark: "dash", token: "ink", label: "belief before the days" }, { mark: "line", token: "c5", label: "belief after the days" },
        { mark: "line", token: "c3", label: "how well a rate explains the days (own scale)" }, { mark: "line", token: "c1", label: "forecast" }]));
    }
    tiles[0].set(state.k + " in " + n); tiles[1].set(WK.fmt.pct(forecast, 1));
    if (n === 0) say.set("No day seen yet. The forecast is the average of the rates, each weighed by our belief in it.");
    else if (smooth) say.set("(" + state.k + " + " + state.a + ") ÷ (" + n + " + " + state.a + " + " + state.b + ") = " + WK.fmt.pct(forecast, 1) + ". The big moves seen and imagined, out of the days seen and imagined.");
    else if (state.set === "two") say.set("Add up belief × rate: " + w.map(function (v, j) { return WK.fmt.num(v, 3) + " × " + SETS.two[j]; }).join(" + ") + " = " + WK.fmt.num(forecast, 3) + ".");
    else say.set("Add up belief × rate over the nine rates, and the forecast is " + WK.fmt.pct(forecast, 1) + ".");
  }
  function mark(p, f) {
    RD.seg(p.over, p.sx(f), p.box.y0, p.sx(f), p.box.y1, { stroke: "c1", width: 2.5 });
    p.over.appendChild(RD.label(p.sx(f) + (f > 0.8 ? -7 : 7), p.box.y0 + 12, "forecast " + WK.fmt.pct(f, 1), { anchor: f > 0.8 ? "end" : "start", weight: 700, fill: "c1" }));
  }
  draw();
});
