/* Widget for "Deep Clustering, Part 1". One 3D scene on widget-kit's stage
 * (WKStage) with the kit's frame and controls (WK).
 *
 *   widget-dec-stage   600 MNIST codes (60 per digit) and DEC's ten centroids
 *                      at about two dozen of DEC's target updates, seed 0.
 *
 * Every number comes from widget-data/data.js, which
 * src/export_widget_data.py writes from the training run's snapshots; this
 * file only draws. The 10-D codes are shown on the top three principal axes
 * of the final codes, and each update is rescaled to the same average radius,
 * so the scene shows shape; the "spread" tile reports the size it hides.
 */
"use strict";

WK.mount("widget-dec-stage", function (root) {
  var D = WK.data("dec-stage");
  if (!D) throw new Error("dec-stage data missing");
  var S = D.snaps, y = D.y, n = y.length;

  var f = WK.frame({
    title: "DEC pulling MNIST codes towards ten centroids",
    note: "Each dot is one handwritten digit's 10-D code, seen on three axes. Cubes are DEC's " +
      "centroids, each labelled with the digit most of its cluster's members are, so a split digit " +
      "shows two labels and a merged one shows none. Highlighted dots are the chosen digit: filled " +
      "when DEC puts them in a cluster made mostly of that digit, the second colour when it does not."
  });
  root.appendChild(f.root);

  var cur = 0, digit = 4, stage = null, dOther, dOk, dBad, cubes, tags = [], cancel = null;
  var shown = S[0];

  var step = WK.slider({
    label: "Target update", min: 0, max: S.length - 1, step: 1, value: 0,
    fmt: function (v) { return v === 0 ? "start (k-means on AE codes)" : "iteration " + S[v].iter.toLocaleString("en-US"); },
    oninput: function (v) { go(v, true); }
  });
  var pick = WK.slider({
    label: "Highlight digit", min: 0, max: 9, step: 1, value: digit,
    fmt: function (v) { return String(v); },
    oninput: function (v) { digit = v; paint(shown); }
  });
  var play = WK.el("button", { type: "button", class: "widget-toggle-btn", text: "Play",
    onclick: function () { run(); } });
  f.controls.appendChild(step.root);
  f.controls.appendChild(pick.root);
  f.controls.appendChild(WK.el("div", { class: "widget-control" }, play));

  var tAcc = WK.stat({ label: "accuracy (all 70,000)" });
  var tNmi = WK.stat({ label: "NMI (all 70,000)" });
  var tDig = WK.stat({ label: "chosen digit in a cluster of its own kind (of 60)" });
  var tSpread = WK.stat({ label: "code spread vs start" });
  var tShown = WK.stat({ label: "variance these three axes show" });
  [tAcc, tNmi, tDig, tSpread, tShown].forEach(function (t) { f.stats.appendChild(t.root); });

  function stats(s) {
    tAcc.set((100 * s.acc).toFixed(1) + "%");
    tNmi.set(s.nmi.toFixed(3));
    var tot = 0, ok = 0;
    for (var i = 0; i < n; i++) if (y[i] === digit) { tot++; ok += s.ok[i]; }
    tDig.set(ok + " / " + tot);
    tSpread.set("× " + (s.spread / S[0].spread).toFixed(2));
    tShown.set(Math.round(100 * s.shown) + "%");
  }

  function lerp(a, b, t) { return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]; }

  function paint(s, from, t) {
    shown = s;
    stats(s);
    if (!stage) return;
    var other = [], ok = [], bad = [], i, p;
    for (i = 0; i < n; i++) {
      p = from ? lerp(from.pts[i], s.pts[i], t) : s.pts[i];
      if (y[i] !== digit) other.push(p);
      else if (s.ok[i]) ok.push(p);
      else bad.push(p);
    }
    dOther.set(other); dOk.set(ok); dBad.set(bad);
    cubes.set(s.mu.map(function (m, j) {
      var at = from ? lerp(from.mu[j], m, t) : m;
      var mine = s.mu_class[j] === digit;
      return { at: at, size: mine ? 0.16 : 0.1, token: mine ? "accent" : "ink" };
    }));
    s.mu.forEach(function (m, j) {
      tags[j].set(from ? lerp(from.mu[j], m, t) : m, s.mu_class[j] < 0 ? "–" : String(s.mu_class[j]));
    });
    stage.render();
  }

  function go(v, animate) {
    var from = shown, to = S[v];
    cur = v;
    if (cancel) cancel();
    if (!stage || !animate) { paint(to); return; }
    cancel = stage.animate(350, function (t) { paint(to, from, t); });
  }

  var timer = null;
  function run() {
    if (timer) { clearInterval(timer); timer = null; play.textContent = "Play"; return; }
    if (cur === S.length - 1) { step.set(0, true); go(0, false); }
    play.textContent = "Pause";
    timer = setInterval(function () {
      if (cur >= S.length - 1) { clearInterval(timer); timer = null; play.textContent = "Play"; return; }
      step.set(cur + 1, true);
      go(cur + 1, true);
    }, 600);
  }

  stats(S[0]);
  WKStage.create(f.body, {
    label: "600 MNIST digit codes and ten DEC centroids in three dimensions; a slider steps through training.",
    view: { az: 35, el: 20, dist: 11 }
  }, function (s) {
    stage = s;
    dOther = s.dots("muted", { radius: 0.035, max: n, opacity: 0.35 });
    dOk = s.dots("c1", { radius: 0.06, max: 100 });
    dBad = s.dots("c4", { radius: 0.07, max: 100 });
    cubes = s.boxes(10, {});
    for (var j = 0; j < 10; j++) tags.push(s.label("", "ink", { dy: -14 }));
    paint(S[cur]);
  });
});
