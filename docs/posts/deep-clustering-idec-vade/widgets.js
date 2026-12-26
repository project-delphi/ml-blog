/* Widget for "Deep Clustering, Part 2". One 3D scene on widget-kit's stage.
 *
 *   widget-vade-mesh   VaDE's mixture prior on MNIST (seed 0), drawn as the
 *                      density of the latent codes projected onto a plane,
 *                      with 600 codes (60 per digit) on the floor beneath it.
 *
 * Numbers come from widget-data/data.js (src/export_widget_data.py in Part 1)
 * and the projection from model.js (VadeModel); this file only draws.
 */
"use strict";

WK.mount("widget-vade-mesh", function (root) {
  var D = WK.data("vade-mesh"), M = VadeModel;
  if (!D) throw new Error("vade-mesh data missing");
  var S = D.snaps, y = D.y, n = y.length, K = S[0].pi.length;
  var comps = S.map(function (s) { return M.project(s, D.V, D.origin); });

  // One extent and one height scale for every epoch, so a taller peak is a real change.
  var R = 0;
  // Every epoch's codes, not just the last: early codes spread wider and would fall off the floor.
  S.forEach(function (s) { s.pts.forEach(function (p) { R = Math.max(R, Math.abs(p[0]), Math.abs(p[1])); }); });
  R *= 1.08;
  var NU = 70, peak = 0, last = comps[comps.length - 1];
  for (var i = 0; i <= NU; i++) for (var j = 0; j <= NU; j++)
    peak = Math.max(peak, M.density(last, -R + 2 * R * i / NU, -R + 2 * R * j / NU));
  var XY = 3.2 / R, HZ = 1.8 / peak;

  var f = WK.frame({
    title: "VaDE's mixture prior, seen on a plane through its ten means",
    note: "Height is the prior's density for the codes projected onto the plane. Each component is " +
      "labelled with the digit most of its members are. The surface is shaded by how much of the " +
      "density belongs to the chosen digit's components. Dots on the floor are codes of real " +
      "digits: the chosen digit is filled when VaDE puts it in one of its own components, in the " +
      "second colour when it does not."
  });
  root.appendChild(f.root);

  var cur = S.length - 1, digit = 4, stage = null, surf, dOther, dOk, dBad, tags = [], shade;

  var ep = WK.slider({
    label: "Epoch", min: 0, max: S.length - 1, step: 1, value: cur,
    fmt: function (v) { return v === 0 ? "start (GMM fitted to AE codes)" : "epoch " + S[v].epoch; },
    oninput: function (v) { cur = v; draw(); }
  });
  var pick = WK.slider({
    label: "Highlight digit", min: 0, max: 9, step: 1, value: digit,
    fmt: function (v) { return String(v); },
    oninput: function (v) { digit = v; draw(); }
  });
  f.controls.appendChild(ep.root);
  f.controls.appendChild(pick.root);

  var tAcc = WK.stat({ label: "accuracy (all 70,000)" });
  var tElbo = WK.stat({ label: "ELBO per image (nats)" });
  var tPi = WK.stat({ label: "prior weight π of the chosen digit's components" });
  var tShare = WK.stat({ label: "spread of the means this plane shows",
                         value: Math.round(100 * D.plane_share) + "%" });
  [tAcc, tElbo, tPi, tShare].forEach(function (t) { f.stats.appendChild(t.root); });

  // A digit can own two components (a split class) or none (a merged one).
  function compsOf(s) {
    var out = [];
    s.comp_class.forEach(function (c, j) { if (c === digit) out.push(j); });
    return out;
  }

  function draw() {
    var s = S[cur], q = comps[cur], ks = compsOf(s);
    tAcc.set((100 * s.acc).toFixed(1) + "%");
    tElbo.set(s.elbo === null ? "–" : s.elbo.toFixed(1));
    tPi.set(ks.length ? ks.reduce(function (a, j) { return a + s.pi[j]; }, 0).toFixed(3) +
      (ks.length > 1 ? " (" + ks.length + " components)" : "") : "no component");
    if (!stage) return;
    surf.set(function (u, v) {
      var x = -R + 2 * R * u, yy = -R + 2 * R * v;
      return [x * XY, yy * XY, Math.min(M.density(q, x, yy) * HZ, 2.6)];
    }, function (u, v) {
      var x = -R + 2 * R * u, yy = -R + 2 * R * v;
      return shade(ks.reduce(function (a, j) { return a + M.resp(q, j, x, yy); }, 0));
    });
    var other = [], ok = [], bad = [];
    for (var i = 0; i < n; i++) {
      var p = [s.pts[i][0] * XY, s.pts[i][1] * XY, -0.02];
      if (y[i] !== digit) other.push(p);
      else if (s.comp_class[s.pred[i]] === digit) ok.push(p);
      else bad.push(p);
    }
    dOther.set(other); dOk.set(ok); dBad.set(bad);
    q.forEach(function (c, j) {
      var h = Math.min(M.density(q, c.m[0], c.m[1]) * HZ, 2.6);
      tags[j].set([c.m[0] * XY, c.m[1] * XY, h + 0.15], s.comp_class[j] < 0 ? "–" : String(s.comp_class[j]));
    });
    stage.render();
  }

  draw();
  WKStage.create(f.body, {
    label: "A density surface over a plane, with ten peaks for VaDE's mixture components and digit codes on the floor; a slider steps through training epochs.",
    view: { az: 30, el: 32, dist: 13 }
  }, function (s) {
    stage = s;
    shade = s.ramp(["paper", "c2", "c1"]);
    surf = s.surface(NU, NU, { wire: 5, wireOpacity: 0.18, opacity: 0.92 });
    s.grid([-3.2, 3.2], [-3.2, 3.2], 0.8, -0.03, "rule", 0.5);
    dOther = s.dots("muted", { radius: 0.03, max: n, opacity: 0.4 });
    dOk = s.dots("c1", { radius: 0.055, max: 100 });
    dBad = s.dots("c4", { radius: 0.065, max: 100 });
    for (var j = 0; j < K; j++) tags.push(s.label("", "ink"));
    s.onTheme(draw);
    draw();
  });
});
