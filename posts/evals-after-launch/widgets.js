/* widgets.js -- draw a random sample of conversations and see whether a rare problem is in
 * it, for "Keep Reading After Launch". The share is ours to set, which nobody can do in life.
 */
"use strict";

WK.mount("widget-sample", function (root) {
  var el = WK.el, ONE_IN = [5, 10, 20, 50, 100, 200, 500], READ = [10, 30, 50, 100, 200, 300], CELLS = 300;
  var START = { share: 3, read: 1 }, share = START.share, read = START.read, seed = 1, seen = [];
  var frame = WK.frame({ title: "Will you meet the problem?", badge: "simulation" });
  root.appendChild(frame.root);

  var a = WK.toggle({ label: "The problem is in one conversation out of", value: share,
    options: ONE_IN.map(function (n, i) { return { value: i, label: String(n) }; }), onchange: function (v) { share = v; seen = []; draw(); } });
  var b = WK.toggle({ label: "You read, picked at random", value: read,
    options: READ.map(function (n, i) { return { value: i, label: String(n) }; }), onchange: function (v) { read = v; seen = []; draw(); } });
  [a, b].forEach(function (t) { t.root.classList.add("ev-wide"); frame.controls.appendChild(t.root); });
  frame.controls.appendChild(el("div", { class: "widget-control" }, EV.buttons(
    EV.button("Draw another sample", function () { seed += 1; draw(); }, { strong: true }),
    EV.button("Start again", function () { share = START.share; read = START.read; seed = 1; seen = []; a.set(share, true); b.set(read, true); draw(); }))));

  var big = el("p", { class: "ev-say", style: { fontSize: "1.05rem" } });
  frame.body.appendChild(big);
  var grid = el("div", { "aria-hidden": "true", style: { display: "grid", gridTemplateColumns: "repeat(50, minmax(0, 1fr))", gap: "3px", margin: "0.7rem 0" } });
  var cells = [];
  for (var i = 0; i < CELLS; i++) { var c = el("span", { style: { aspectRatio: "1", borderRadius: "2px" } }); cells.push(c); grid.appendChild(c); }
  frame.body.appendChild(EV.key([{ token: "c3", sign: "\u2717", label: "has the problem" }, { token: "rule", label: "does not" }]));
  frame.body.appendChild(grid);
  var say = EV.say(); frame.body.appendChild(say.root);
  frame.note.textContent = "One square is one conversation that you read. The range is the 95% range of Wilson, which also works when you have found none.";

  /** Repeatable chance: the same seed and settings give the same sample. */
  function random(s) {
    return function () {
      s = (s + 0x6D2B79F5) | 0;
      var t = Math.imul(s ^ (s >>> 15), 1 | s);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function wilson(k, n) {
    var z = 1.96, p = k / n, d = 1 + z * z / n, m = p + z * z / (2 * n), w = z * Math.sqrt(p * (1 - p) / n + z * z / (4 * n * n));
    return [Math.max(0, (m - w) / d), (m + w) / d];
  }
  function percent(x) { return x < 0.0995 ? (100 * x).toFixed(1).replace(/\.0$/, "") + "%" : Math.round(100 * x) + "%"; }

  function draw() {
    var p = 1 / ONE_IN[share], n = READ[read], r = random(1000 * seed + 37 * share + read), k = 0;
    for (var i = 0; i < CELLS; i++) {
      var hit = i < n && r() < p;
      if (hit) k++;
      cells[i].style.visibility = i < n ? "visible" : "hidden";
      cells[i].style.background = "var(--w-" + (hit ? "c3" : "rule") + ")";
    }
    grid.style.gridTemplateRows = "";
    for (i = 0; i < CELLS; i++) cells[i].style.display = i < 50 * Math.ceil(n / 50) ? "" : "none";
    seen.push(k > 0);
    var chance = 1 - Math.pow(1 - p, n);
    big.textContent = "The chance that you meet it at least once is " + (chance > 0.995 ? "more than 99%" : Math.round(100 * chance) + "%") + ".";
    var w = wilson(k, n), met = seen.filter(Boolean).length;
    say.set("In this sample you " + (k ? "met it " + (k === 1 ? "once" : k + " times") : "did not meet it") + ". All you could say from it is that it happens in " +
      (k ? "somewhere between " + percent(w[0]) + " and " : "at most ") + percent(w[1]) + " of conversations. The truth is " + percent(p) + "." +
      (seen.length > 1 ? " So far, " + met + " of your " + seen.length + " samples had it." : ""));
  }
  draw();
});
