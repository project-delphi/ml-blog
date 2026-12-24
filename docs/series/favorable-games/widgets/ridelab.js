// ridelab.js: the drawing of the lab on Part 1.5, "One game, and how deep it falls". The numbers
// are in ridekit.js, which check_ridelab.mjs checks; this file only shows them. A page mounts the
// lab in an OJS cell:
//
//   import {rideLab} from "../../series/favorable-games/widgets/ridelab.js"
//   rideLab()
//
// It opens with the game of the page's figure. A stake or a coin changes the money and never the
// tosses, and the money axis stays where it is as long as the game fits, so that a calm ride
// looks calm. It needs the widget kit (window.WK), which every post loads.

import { FIRST, TOSSES, newDraws, shuffled, play, tiles, fmtMoney } from "./ridekit.js";

const W = 720;
const H = 330;
const L = 64;
const R = 16;
const T = 34;
const B = 60;

const CSS = `
.fg-ride-buttons{display:flex;flex-wrap:wrap;gap:.5rem;flex:1 1 100%}
.fg-ride-btn{font:inherit;font-size:.9rem;font-weight:600;padding:.4rem 1rem;border-radius:999px;
  border:1px solid var(--w-rule);background:var(--w-paper);color:var(--w-ink);cursor:pointer}
.fg-ride-btn:hover{border-color:var(--w-accent)}
.fg-ride-btn:focus-visible{outline:3px solid var(--w-accent);outline-offset:1px}
.fg-ride-btn[aria-disabled="true"]{opacity:.45;cursor:default}
`;
let styled = false;
function style() {
  if (styled) return;
  styled = true;
  const s = document.createElement("style");
  s.textContent = CSS;
  document.head.appendChild(s);
}

const freshSeed = () => Math.floor(Math.random() * 4294967296);
const SUP = { "-": "⁻", 0: "⁰", 1: "¹", 2: "²", 3: "³", 4: "⁴", 5: "⁵", 6: "⁶", 7: "⁷", 8: "⁸", 9: "⁹" };

// The ticks of the money axis: 1, 2, 5, 10 while the axis is short, and powers of ten after that.
function moneyTicks(lo, hi) {
  const out = [];
  if (hi - lo < 3.2) {
    for (let k = Math.floor(lo); k <= hi; k++)
      for (const m of [1, 2, 5]) if (Math.log10(m) + k >= lo && Math.log10(m) + k <= hi) out.push(Math.log10(m) + k);
    return out;
  }
  const step = [1, 2, 5, 10].find((s) => (hi - lo) / s <= 7) || 20;
  for (let k = Math.ceil(lo / step) * step; k <= hi; k += step) out.push(k);
  return out;
}
const tickLabel = (d) => {
  const v = Math.pow(10, d);
  if (d < -2.001 || d > 5.999) return "$10" + String(Math.round(d)).split("").map((c) => SUP[c]).join("");
  return v < 0.995 ? "$" + v.toFixed(2) : "$" + Math.round(v).toLocaleString("en-US");
};

export function rideLab({ stake = 0.2, chance = 0.6 } = {}) {
  const WK = window.WK;
  style();
  const frame = WK.frame({
    title: "One game, and how deep it falls",
    note: `The money of one gambler, on a log scale. The dashed line is the most that they have held so far, and the shaded gap is how far the money is below it. Each stroke under the chart is one toss: up for a head, down for a tail. The two chances count every game that could be played, and not only the one that is drawn.`,
  });
  let draws = FIRST;
  const fS = WK.slider({ label: "Stake, f", min: 0, max: 0.6, step: 0.01, value: stake, fmt: (v) => `${Math.round(100 * v)}%`, oninput: draw });
  const pS = WK.slider({ label: "Chance of heads, p", min: 0.55, max: 0.75, step: 0.01, value: chance, fmt: (v) => v.toFixed(2), oninput: draw });
  const button = (text, onclick) =>
    WK.el("button", {
      type: "button",
      class: "fg-ride-btn",
      text,
      onclick: (ev) => {
        // aria-disabled, and not disabled, so that the keyboard keeps its place
        if (ev.currentTarget.getAttribute("aria-disabled") !== "true") onclick();
      },
    });
  const use = (list) => {
    draws = list;
    draw();
  };
  const first = button("Back to the first game", () => use(FIRST));
  frame.controls.append(
    fS.root,
    pS.root,
    WK.el(
      "div",
      { class: "fg-ride-buttons" },
      button("Shuffle these tosses", () => use(shuffled(draws, freshSeed()))),
      button("Toss new coins", () => use(newDraws(freshSeed()))),
      first,
    ),
  );
  const chart = WK.svg(W, H, { "aria-label": "The money of one gambler after every toss, the most that they have held so far, and the deepest fall" });
  frame.body.append(chart);

  const tile = (label) => {
    const s = WK.stat({ label, value: "–", hint: " " });
    return { root: s.root, set: s.set, hint: s.root.querySelector(".widget-note") };
  };
  const shown = {
    fall: tile("Deepest fall in this game"),
    most: tile("Chance of a fall to half of the most held"),
    start: tile("Chance of ever being down to half of the start"),
    growth: tile("The growth rate of this stake"),
  };
  frame.stats.append(...Object.values(shown).map((t) => t.root));

  function draw() {
    const f = fS.get();
    const p = pS.get();
    const game = play(draws, p, f);
    const says = tiles(draws, p, f);
    for (const key of Object.keys(shown)) {
      shown[key].set(says[key].value);
      shown[key].hint.textContent = says[key].hint;
    }
    first.setAttribute("aria-disabled", String(draws === FIRST));
    paint(game);
  }

  function paint({ heads, money, most, deepest }) {
    WK.clear(chart);
    const logs = money.map((v) => Math.log10(v));
    const lo = Math.min(-0.7, Math.min(...logs) - 0.12);
    const hi = Math.max(1.35, Math.max(...logs) + 0.12);
    const x = WK.lin([0, TOSSES], [L, W - R]);
    const y = WK.lin([lo, hi], [H - B, T]);
    const text = (px, py, s, anchor = "middle", fill = "muted") =>
      chart.appendChild(WK.h("text", { x: px, y: py, "text-anchor": anchor, "font-size": 12, fill }, s));
    const across = (d, attrs) => chart.appendChild(WK.h("line", { x1: L, x2: W - R, y1: y(d), y2: y(d), "stroke-width": 1, ...attrs }));
    for (const d of moneyTicks(lo, hi)) {
      across(d, { stroke: "rule" });
      text(L - 6, y(d) + 4, tickLabel(d), "end");
    }
    // the tosses, one short stroke each: heads above the line, tails below it
    const yc = H - B + 21;
    chart.appendChild(WK.h("line", { x1: L, x2: W - R, y1: yc, y2: yc, stroke: "rule", "stroke-width": 1 }));
    heads.forEach((head, i) =>
      chart.appendChild(WK.h("line", { x1: x(i + 1), x2: x(i + 1), y1: head ? yc - 7 : yc, y2: head ? yc : yc + 7, stroke: head ? "c1" : "muted", "stroke-width": 2 })),
    );
    text(L - 6, yc + 4, "coins", "end");
    for (const t of [0, 20, 40, 60, 80, 100]) text(x(t), H - 18, String(t));
    text((L + W - R) / 2, H - 3, "tosses");
    // the gap to the most held so far, then the two lines
    const pts = (vs) => vs.map((v, k) => `${x(k).toFixed(1)},${y(Math.log10(v)).toFixed(1)}`);
    chart.appendChild(WK.h("polygon", { points: [...pts(most), ...pts(money).reverse()].join(" "), fill: "c3", "fill-opacity": 0.16, stroke: "none" }));
    across(0, { stroke: "ink", "stroke-dasharray": "4 3" });
    const line = (vs, attrs) => chart.appendChild(WK.h("polyline", { points: pts(vs).join(" "), fill: "none", "stroke-linejoin": "round", ...attrs }));
    line(most, { stroke: "c3", "stroke-width": 1.6, "stroke-dasharray": "5 4" });
    line(money, { stroke: "c1", "stroke-width": 2.4 });
    // the deepest fall: from where, and to where
    if (deepest.at > 0) {
      const a = [x(deepest.from), y(logs[deepest.from])];
      const b = [x(deepest.at), y(logs[deepest.at])];
      chart.appendChild(WK.h("line", { x1: b[0], x2: b[0], y1: a[1], y2: b[1], stroke: "c3", "stroke-width": 2 }));
      for (const [cx, cy] of [a, b]) chart.appendChild(WK.h("circle", { cx, cy, r: 4.5, fill: "c1" }));
      const beside = (px) => (px < L + 40 ? "start" : px > W - R - 40 ? "end" : "middle");
      // a rim in the colour of the card, so that a line behind the number does not cross it
      for (const [px, py, v] of [[a[0], a[1] - 10, money[deepest.from]], [b[0], b[1] + 19, money[deepest.at]]]) {
        const label = text(px, py, fmtMoney(v), beside(px), "c1");
        Object.assign(label.style, { paintOrder: "stroke", stroke: "var(--w-surface)", strokeWidth: "4px", strokeLinejoin: "round" });
      }
    }
    // the names of the two lines
    chart.appendChild(WK.h("line", { x1: L, x2: L + 20, y1: 10, y2: 10, stroke: "c1", "stroke-width": 2.4 }));
    text(L + 26, 14, "the money", "start", "c1");
    chart.appendChild(WK.h("line", { x1: L + 112, x2: L + 132, y1: 10, y2: 10, stroke: "c3", "stroke-width": 1.6, "stroke-dasharray": "5 4" }));
    text(L + 138, 14, "the most held so far", "start", "c3");
    chart.appendChild(WK.h("line", { x1: L + 280, x2: L + 300, y1: 10, y2: 10, stroke: "ink", "stroke-width": 1, "stroke-dasharray": "4 3" }));
    text(L + 306, 14, "the start, $1", "start");
    text(W - R, 14, `at the end: ${fmtMoney(money[money.length - 1])}`, "end", "c1");
  }

  draw();
  // a hook for the browser checks: the settings, the coins, and what the tiles read
  frame.root.fgRide = {
    set: ({ f, p }) => {
      if (f !== undefined) fS.set(f, true);
      if (p !== undefined) pS.set(p, true);
      draw();
    },
    shuffle: (seed) => use(shuffled(draws, seed)),
    fresh: (seed) => use(newDraws(seed)),
    first: () => use(FIRST),
    tiles: () => Object.values(shown).map((t) => t.root.querySelector(".widget-stat-value").textContent),
  };
  return frame.root;
}
