/* widgets.js -- the widget of "When the Effect Itself Varies".
 * The arithmetic is in series/linear-scm-mixed-effects/widgets/model.js (LS), the drawing
 * parts in draw.js (LD) and the 519 real students in data.js (LS_DATA), all beside it.
 */
"use strict";

WK.mount("widget-second-dial", function (root) {
  var h = WK.h, d = LS_DATA.nels, g = LS.sums(d.score, d.hours, d.school), own = LS.ownSlopes(g);
  var J = g.length, order = own.slope.map(function (_, j) { return j; }).sort(function (a, b) { return own.slope[a] - own.slope[b]; });
  var asked = LS.setTau1(own.slope, own.se), tau1 = 0;
  var biggest = g.map(function (s) { return s.n; }).reduce(function (best, n, j, all) { return n > all[best] ? j : best; }, 0);

  var f = WK.frame({ title: "Turn the second dial",
    note: "The 23 real schools, sorted by their own slope. A whisker runs two standard errors to either side. The purple band is the average effect, again with two standard errors to either side." });
  root.appendChild(f.root);
  var slide = WK.slider({ label: "\u03c4\u2081, how much the true effect differs between schools", min: 0, max: 10, step: 0.1, value: 0,
    fmt: function (v) { return v.toFixed(1) + " points"; }, oninput: function (v) { tau1 = v; draw(); } });
  f.controls.appendChild(slide.root);
  // the slider moves in tenths, and this button sets the exact value, as the post's Python does
  f.controls.appendChild(LD.button("Set it so that the gaps fit", function () { slide.set(asked, true); tau1 = asked; draw(); }));

  var row = 16, top = 14, H = top + J * row + 44;
  var p = LD.plot({ w: 720, h: H, x: [-22, 16], y: [0, J], pad: { l: 126, r: 16, t: top, b: 44 }, yTicks: [], xTicks: [-20, -15, -10, -5, 0, 5, 10, 15],
    xFmt: function (t) { return LD.num(t, 0); }, xLabel: "points per extra hour of homework", label: "The slope of each of the 23 schools, and the average effect" });
  var y = function (k) { return top + (k + 0.5) * row; };
  p.marks.appendChild(h("line", { x1: p.sx(0), x2: p.sx(0), y1: p.box.y0, y2: p.box.y1, stroke: "rule", "stroke-width": 1.5 }));
  var band = h("rect", { y: p.box.y0, height: p.box.y1 - p.box.y0 });
  band.style.fill = LD.tint("c1", 0.2);
  p.marks.appendChild(band);
  var middle = LD.seg(p.marks, { stroke: "c1", width: 2.4 });
  var marks = order.map(function (j, k) {
    p.svg.appendChild(LD.text(p.box.x0 - 8, y(k) + 4, g[j].n + " students", { anchor: "end", fill: "muted", size: 11.5 }));
    LD.place(LD.seg(p.marks, { stroke: "muted", width: 1.6, opacity: 0.75 }), p.sx(own.slope[j] - 2 * own.se[j]), y(k), p.sx(own.slope[j] + 2 * own.se[j]), y(k));
    p.marks.appendChild(h("circle", { cx: p.sx(own.slope[j]), cy: y(k), r: 4.2, fill: "ink" }));
    var c = h("circle", { cy: y(k), r: 5, fill: "surface", stroke: "c1", "stroke-width": 2.4 });
    p.marks.appendChild(c);
    return c;
  });

  // the kit's key has no hollow dot, so this one is drawn here
  var key = LD.key([{ mark: "dot", token: "ink", label: "the slope a school shows on its own" }, { mark: "line", token: "c1", label: "average effect" }]);
  var ring = h("svg", { viewBox: "0 0 26 14", width: 26, height: 14, "aria-hidden": "true" }, h("circle", { cx: 13, cy: 7, r: 5, fill: "surface", stroke: "c1", "stroke-width": 2.4 }));
  Object.assign(ring.style, { display: "inline-block", width: "26px", height: "14px", flex: "none" });
  key.appendChild(WK.el("span", { style: { display: "inline-flex", alignItems: "center", gap: "0.35rem" } }, ring, WK.el("span", { text: "the model\u2019s best guess at its true effect" })));
  f.body.appendChild(key);
  f.body.appendChild(p.svg);

  var tGaps = LD.tile({ token: "ink", label: "squared gaps, against what \u03c4\u2081 and luck predict", hint: " " }),
    tMean = LD.tile({ token: "c1", label: "average effect", hint: " " }),
    tVoice = LD.tile({ label: "weight of the largest school, with " + g[biggest].n + " students" });
  [tGaps, tMean, tVoice].forEach(function (t) { f.stats.appendChild(t.root); });
  tVoice.root.firstChild.style.color = "var(--w-ink)";

  function draw() {
    var a = LS.average(own.slope, own.se, tau1);
    marks.forEach(function (c, k) { c.setAttribute("cx", p.sx(a.pulled[order[k]])); });
    band.setAttribute("x", p.sx(a.average - 2 * a.se)); band.setAttribute("width", p.sx(4 * a.se) - p.sx(0));
    LD.place(middle, p.sx(a.average), p.box.y0, p.sx(a.average), p.box.y1);
    tGaps.set(a.gaps.toFixed(1) + " \u00d7");
    tGaps.root.lastChild.textContent = a.gaps > 1.05 ? "Too far apart for this dial." : a.gaps < 0.95 ? "Closer together than this dial says." : "The dial explains the gaps.";
    tMean.set(LD.num(a.average));
    tMean.root.lastChild.textContent = "Two standard errors either side: " + LD.num(a.average - 2 * a.se, 1) + " to " + LD.num(a.average + 2 * a.se, 1);
    tVoice.set(WK.fmt.pct(a.weight[biggest]));
  }
  draw();
});
