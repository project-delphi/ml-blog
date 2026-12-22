// crowdlab.js: the drawing of Part 3's lab, "Watch the mean escape". The numbers come from
// favkit.js (crowdBlocks, crowdPath, crowdTiles), which check_part3.mjs checks; this file
// only shows them. A post mounts the lab in an OJS cell:
//
//   import {crowdLab} from "../../series/favorable-games/widgets/crowdlab.js"
//   crowdLab({doubling: false})    // the all-in crowd only, for a page that has no debts yet
//   crowdLab({kind: "doubling"})   // both crowds, opening on the one that doubles its bets
//
// It needs the widget kit (window.WK), which every post loads.

import { CROWD, crowdBlocks, crowdValue, crowdLongRun, crowdPath, crowdLabel, crowdTiles } from "./favkit.js";

const W = 720;
const L = 54;
const R = 16;
const T = 24;
const B = 36;
const NMAX = 5;
const LAST = 16;
const HT = 260;
const HB = 200;

// The upper panel's scale stays fixed for each crowd, so equal areas look equal.
const RANGE = { allin: [0, 14], doubling: [-33, 5] };
const UNIT = { allin: "ratio to Kelly", doubling: "dollars ahead, or owed below 0" };
const NOTE_BOTH =
  "Upper panel: 1,000 gamblers in a line, with the longest run of heads at the front, or the longest run of losses in the second crowd. The mean is the shaded area above 0 less the shaded area below it, shared among the 1,000. The dashed line marks the gambler that you picked. Lower panel: that gambler, toss by toss.";
const NOTE_ALLIN =
  "Upper panel: 1,000 all-in gamblers in a line, with the longest run of heads at the front. The mean is the shaded area, shared among the 1,000. The dashed line marks the gambler that you picked. Lower panel: that gambler, toss by toss.";

export function crowdLab({ doubling = true, kind: startKind = "allin" } = {}) {
  const WK = window.WK;
  const frame = WK.frame({ title: "Watch the mean escape", note: doubling ? NOTE_BOTH : NOTE_ALLIN });
  const kindT = doubling
    ? WK.toggle({
        label: "The crowd",
        value: startKind,
        onchange: draw,
        options: [
          { value: "allin", label: "All-in, measured against Kelly" },
          { value: "doubling", label: "Doubling the bet, on credit" },
        ],
      })
    : null;
  const nS = WK.slider({ label: "Tosses so far, n", min: 0, max: NMAX, step: 1, value: 2, fmt: (v) => String(v), oninput: draw });
  const gS = WK.slider({
    label: "Gambler number",
    min: 1,
    max: CROWD,
    step: 1,
    value: 300,
    fmt: (v) => v.toLocaleString("en-US"),
    oninput: draw,
  });
  if (kindT) {
    kindT.root.style.flexBasis = "100%";
    frame.controls.append(kindT.root);
  }
  frame.controls.append(nS.root, gS.root);
  const top = WK.svg(W, HT);
  const bottom = WK.svg(W, HB);
  frame.body.append(top, bottom);
  const tile = (label) => WK.stat({ label, value: "–" });
  const tiles = {
    mean: tile("Mean after n tosses"),
    mine: tile("This gambler after n tosses"),
    end: tile("This gambler in the long run"),
    longRun: tile("Mean of the long run"),
  };
  frame.stats.append(...Object.values(tiles).map((t) => t.root));
  const text = (svg, x, y, s, anchor = "middle", fill = "muted") =>
    svg.appendChild(WK.h("text", { x, y, "text-anchor": anchor, "font-size": 12, fill }, s));
  const tickLabel = (kind, v) => (kind === "doubling" ? (v < 0 ? "−$" : "$") + Math.abs(v) : String(v));

  function grid(svg, kind, y, lo, hi, count) {
    for (const v of WK.ticks(lo, hi, count)) {
      if (kind === "doubling" && !Number.isInteger(v)) continue;
      svg.appendChild(WK.h("line", { x1: L, x2: W - R, y1: y(v), y2: y(v), stroke: "rule", "stroke-width": 1 }));
      text(svg, L - 6, y(v) + 4, tickLabel(kind, +v.toFixed(2)), "end");
    }
  }

  function drawTop(kind, n, g) {
    WK.clear(top);
    const [lo, hi] = RANGE[kind];
    const x = WK.lin([0, 1], [L, W - R]);
    const y = WK.lin([lo, hi], [HT - B, T]);
    grid(top, kind, y, lo, hi, 5);
    text(top, 4, 12, UNIT[kind], "start");
    [0, 200, 400, 600, 800, 1000].forEach((v) =>
      text(top, x(v / CROWD), HT - B + 16, v === 0 ? "front" : v.toLocaleString("en-US")),
    );
    text(top, (L + W - R) / 2, HT - 4, "place in the line");
    for (const b of crowdBlocks(kind, n)) {
      const y0 = y(0);
      const y1 = y(b.value);
      const c = b.value < 0 ? "c3" : "c1";
      if (b.value === 0) continue;
      top.appendChild(
        WK.h("rect", {
          x: x(b.from),
          y: Math.min(y0, y1),
          width: x(b.to) - x(b.from),
          height: Math.abs(y1 - y0),
          fill: c,
          "fill-opacity": 0.25,
          stroke: c,
          "stroke-width": 1.5,
        }),
      );
    }
    top.appendChild(WK.h("line", { x1: L, x2: W - R, y1: y(0), y2: y(0), stroke: "ink", "stroke-width": 1 }));
    const xg = x((g - 0.5) / CROWD);
    top.appendChild(
      WK.h("line", { x1: xg, x2: xg, y1: T, y2: HT - B, stroke: "c2", "stroke-dasharray": "4 3", "stroke-width": 1.5 }),
    );
    top.appendChild(WK.h("circle", { cx: xg, cy: y(crowdValue(kind, n, g)), r: 5, fill: "c2" }));
  }

  function drawBottom(kind, n, g) {
    WK.clear(bottom);
    const path = crowdPath(kind, g, LAST);
    const end = crowdLongRun(kind);
    const most = Math.max(1, ...path);
    const least = Math.min(0, ...path);
    const pad = 0.12 * (most - least);
    const x = WK.lin([0, LAST], [L + 8, W - R - 8]);
    const y = WK.lin([least - pad, most + pad], [HB - B, T]);
    grid(bottom, kind, y, least - pad, most + pad, 4);
    text(bottom, W - R, y(end) - 6, `settles at ${crowdLabel(kind, end)}`, "end", "c3");
    text(bottom, 4, 12, `gambler number ${g.toLocaleString("en-US")}: ${UNIT[kind]}`, "start");
    for (let k = 0; k <= LAST; k += 2) text(bottom, x(k), HB - B + 16, String(k));
    text(bottom, (L + W - R) / 2, HB - 4, "tosses");
    bottom.appendChild(
      WK.h("line", { x1: L, x2: W - R, y1: y(end), y2: y(end), stroke: "c3", "stroke-dasharray": "5 4", "stroke-width": 1.5 }),
    );
    const points = path.map((v, k) => `${x(k).toFixed(1)},${y(v).toFixed(1)}`).join(" ");
    bottom.appendChild(WK.h("polyline", { points, fill: "none", stroke: "c1", "stroke-opacity": 0.4, "stroke-width": 1.5 }));
    path.forEach((v, k) => bottom.appendChild(WK.h("circle", { cx: x(k), cy: y(v), r: 3, fill: "c1" })));
    bottom.appendChild(WK.h("circle", { cx: x(n), cy: y(path[n]), r: 6, fill: "c2" }));
  }

  function draw() {
    const kind = kindT ? kindT.get() : "allin";
    const n = nS.get();
    const g = gS.get();
    const t = crowdTiles(kind, n, g);
    for (const k of Object.keys(tiles)) tiles[k].set(t[k]);
    drawTop(kind, n, g);
    drawBottom(kind, n, g);
  }
  draw();
  return frame.root;
}
