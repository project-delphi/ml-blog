// yearslab.js: the drawing of the lab "Which years, and how much in stocks?" on Parts 9.3 and 9.6.
// The numbers come from favkit.js, which check_part9.mjs checks; this file only shows them. A page
// mounts the lab in an OJS cell, with the days of the S&P 500:
//
//   import {yearsLab, sp500Read} from "../../series/favorable-games/widgets/yearslab.js"
//   yearsLab(sp500Read(await FileAttachment("../../series/favorable-games/widgets/sp500-lab.json").json()))
//
// `start` may set the first and the last year, the stake (2.65 is 265%), and whether the stake
// follows the risk. With `rule: false` the lab has no switch for that rule: Part 9.3 comes before
// it. It needs the widget kit (window.WK), which every post loads.

import { sp500Read, sp500Range, sp500Play, sp500Hill, sp500Tiles, untilItLeaves } from "./favkit.js";

export { sp500Read };

const W = 720;
const H = 500;
const L = 72;
const R = 18;
const UP = [30, 236]; // top and bottom of the upper panel, the money
const LOW = [300, 452]; // and of the lower one, the hill

export function yearsLab(market, start = {}) {
  const WK = window.WK;
  const FIRST = market.years[0];
  const LAST = market.years[market.years.length - 1];
  const rule = start.rule !== false;
  const frame = WK.frame({
    title: "Which years, and how much in stocks?",
    note: `You start with $1. The stake is the money that you have in stocks, as a share of what you own. ${rule ? '"Less when it is wild" means: twice as wild, half the stake. Then your stake is the average over all years. ' : ""}Every step on the left axis of the upper panel multiplies the money by 10. There are no costs in this lab.`,
  });
  const firstS = WK.slider({
    label: "First year", min: FIRST, max: LAST, step: 1, value: start.from ?? FIRST, fmt: String,
    oninput: () => {
      if (lastS.get() < firstS.get()) lastS.set(firstS.get(), true);
      redraw();
    },
  });
  const lastS = WK.slider({
    label: "Last year", min: FIRST, max: LAST, step: 1, value: start.to ?? LAST, fmt: String,
    oninput: () => {
      if (lastS.get() < firstS.get()) firstS.set(lastS.get(), true);
      redraw();
    },
  });
  const stakeS = WK.slider({
    label: "Your stake", min: 0, max: 700, step: 5, value: Math.round(100 * (start.stake ?? 2.65)), fmt: (v) => `${v}%`,
    oninput: () => redraw(),
  });
  const followT = WK.toggle({
    label: "Your stake is", value: start.follow ? "wild" : "same", onchange: () => redraw(),
    options: [{ value: "same", label: "the same every day" }, { value: "wild", label: "less when it is wild" }],
  });
  frame.controls.append(firstS.root, lastS.root, stakeS.root, ...(rule ? [followT.root] : []));
  const svg = WK.svg(W, H);
  frame.body.append(svg);
  const tile = (label) => WK.stat({ label, value: "–" });
  const tiles = {
    dollar: tile("What became of your $1"),
    growth: tile("Growth rate per year"),
    fall: tile("Your worst fall"),
    best: tile("Best stake of these years"),
  };
  frame.stats.append(...Object.values(tiles).map((t) => t.root));

  const add = (tag, attrs, ...rest) => svg.appendChild(WK.h(tag, attrs, ...rest));
  const text = (px, py, s, anchor = "start", fill = "ink", size = 13) =>
    add("text", { x: px, y: py, "text-anchor": anchor, "font-size": size, fill }, s);
  const line = (points, attrs) =>
    add("path", { d: points.map(([px, py], i) => `${i ? "L" : "M"}${px.toFixed(1)},${py.toFixed(1)}`).join(""), fill: "none", ...attrs });
  const money = (d) => (d >= 0 ? `$${(10 ** d).toLocaleString("en-US")}` : `$${(10 ** d).toFixed(-d)}`);

  let hillFor = "";
  let hill = null; // the hill only changes with the years and the switch

  function redraw() {
    const from = firstS.get();
    const to = lastS.get();
    const stake = stakeS.get() / 100;
    const follow = followT.get() === "wild";
    const you = sp500Play(market, { from, to, stake, follow });
    const stocks = sp500Play(market, { from, to, stake: 1 });
    const saved = sp500Play(market, { from, to, stake: 0 });
    if (hillFor !== `${from} ${to} ${follow}`) {
      hill = sp500Hill(market, { from, to, follow });
      hillFor = `${from} ${to} ${follow}`;
    }
    WK.clear(svg);

    // the upper panel: the money on a log axis
    const all = [you, stocks, saved].flatMap((p) => p.path.map(([, v]) => v));
    const high = Math.max(1, Math.ceil(Math.max(...all) / Math.LN10 - 0.02));
    const low = Math.max(-6, Math.min(-1, Math.floor(Math.min(...all.filter(Number.isFinite)) / Math.LN10 + 0.02)));
    const x = WK.lin([0, stocks.days], [L, W - R]);
    const y = WK.lin([low, high], [UP[1], UP[0]]);
    for (let d = low; d <= high; d++) {
      add("line", { x1: L, x2: W - R, y1: y(d), y2: y(d), stroke: d ? "rule" : "muted", "stroke-width": 1 });
      text(L - 8, y(d) + 4, money(d), "end", "muted", 12);
    }
    const years = market.years.filter((v) => v >= from && v <= to);
    const every = Math.ceil(years.length / 8);
    const begin = sp500Range(market, from, to)[0];
    years.forEach((v, i) => {
      if (i % every === 0) text(x(sp500Range(market, v, v)[0] - begin), UP[1] + 17, String(v), i ? "middle" : "start", "muted", 12);
    });
    text(L, UP[0] - 12, "Your money");
    [["savings account", "c3"], ["stocks", "c2"], ["you", "c1"]].forEach(([name, colour], i) =>
      text(W - R - [0, 112, 168][i], UP[0] - 12, name, "end", colour, 13));
    for (const [p, colour, width] of [[saved, "c3", 1.8], [stocks, "c2", 1.5], [you, "c1", 2.2]]) {
      const points = untilItLeaves(p.path.map(([day, v]) => [day, v / Math.LN10]), low, high);
      line(points.map(([day, v]) => [x(day), y(v)]), { stroke: colour, "stroke-width": width });
    }
    if (you.broke) text(W - R, UP[1] - 8, `broke in ${you.broke}`, "end", "c1", 13);

    // the lower panel: the hill of these years
    const ceiling = Math.max(0.06, hill.rates[hill.top]) * 1.18;
    const floor = -0.6 * ceiling;
    const xs = WK.lin([0, 7], [L, W - R]);
    const yg = WK.lin([floor, ceiling], [LOW[1], LOW[0]]);
    for (const g of WK.ticks(floor, ceiling, 4)) {
      add("line", { x1: L, x2: W - R, y1: yg(g), y2: yg(g), stroke: Math.abs(g) < 1e-9 ? "muted" : "rule", "stroke-width": 1 });
      text(L - 8, yg(g) + 4, (g < -1e-9 ? "−" : g > 1e-9 ? "+" : "") + Math.abs(g).toFixed(2), "end", "muted", 12);
    }
    for (let v = 0; v <= 7; v++) text(xs(v), LOW[1] + 17, `${100 * v}%`, v === 7 ? "end" : v ? "middle" : "start", "muted", 12);
    text(L, LOW[0] - 12, "The hill of these years: the growth rate for every stake");
    text((L + W - R) / 2, H - 6, "stake", "middle", "muted", 12);
    const shown = untilItLeaves(market.stakes.map((v, i) => [v, hill.rates[i]]).filter(([, g]) => Number.isFinite(g)), floor, ceiling);
    line(shown.map(([v, g]) => [xs(v), yg(g)]), { stroke: "c1", "stroke-width": 2.2 });
    const best = market.stakes[hill.top];
    add("line", { x1: xs(best), x2: xs(best), y1: yg(hill.rates[hill.top]), y2: LOW[1], stroke: "muted", "stroke-width": 1, "stroke-dasharray": "4 4" });
    if (you.growth >= floor) {
      add("circle", { cx: xs(stake), cy: yg(you.growth), r: 6, fill: "c1", stroke: "surface", "stroke-width": 1.5 });
    } else {
      text(W - R, LOW[0] - 12, "your dot is below this picture", "end", "c1", 12);
    }
    const now = sp500Tiles(market, you, hill);
    for (const key of Object.keys(tiles)) tiles[key].set(now[key]);
  }

  redraw();
  // a hook for the browser checks: the settings, and what the tiles read
  frame.root.fgYears = {
    set: ({ from, to, stake, follow }) => {
      if (from !== undefined) firstS.set(from, true);
      if (to !== undefined) lastS.set(to, true);
      if (stake !== undefined) stakeS.set(Math.round(100 * stake), true);
      if (follow !== undefined) followT.set(follow ? "wild" : "same", true);
      redraw();
    },
    tiles: () => Object.values(tiles).map((t) => t.root.querySelector(".widget-stat-value").textContent),
  };
  return frame.root;
}
