// Part 11: projections of a ten-stock portfolio, against what happened. Choose which
// earlier days the projection is built from, how far ahead it looks, and one day it
// was made on.
//
// The file holds portfolio-level numbers only: for each forecast, seven quantiles of
// the projected return, the return that followed, and where that return fell among
// the projection's draws. Coverage, the histogram and the averages are computed in
// the page.

import {pitHistogram} from "./metrics.js";
import {COLORS, INK, MUTED, frame, keepDrawn, legend, panel, percent, quiet, read, room, show, slider, tile, toggle} from "./parts.js";

const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

/** "2020-02-07" as "7 Feb 2020". */
export function dayName(day) {
  const [year, month, date] = day.split("-").map(Number);
  return `${date} ${MONTHS[month - 1]} ${year}`;
}

/** A return, 0.052, as "+5.2%". */
export const signed = (v, digits = 1) => (v > 0 ? "+" : "") + percent(v, digits);

/** Share of outcomes inside, below and above the central interval of a level. */
export function inside(outcome, quantiles, levels, level) {
  const [low, high] = [levels.indexOf(+((1 - level) / 2).toFixed(3)), levels.indexOf(+((1 + level) / 2).toFixed(3))];
  let [below, above] = [0, 0];
  outcome.forEach((y, k) => {
    if (y < quantiles[k][low]) below += 1;
    else if (y > quantiles[k][high]) above += 1;
  });
  const n = outcome.length;
  return {low, high, below: below / n, above: above / n, coverage: 1 - (below + above) / n};
}

const SHORT = {all: "All earlier days", one: "The last year", mixed: "Mixed", independent: "Independent", bootstrap: "Drawn again"};
const AHEAD = {month: "1 month", quarter: "1 quarter", year: "1 year"};

export async function portfolio({Plot, file, start = {}}) {
  const data = await read(file);
  const names = Object.keys(data.horizons);
  const state = {model: "all", horizon: names[0], origin: data.days.length - 1, ...start};

  const redraw = (key) => (value) => {
    state[key] = value;
    draw();
  };
  const controls = {
    model: toggle("Projection built from", Object.fromEntries(Object.keys(data.labels).map((k) => [k, SHORT[k]])), state.model, redraw("model")),
    horizon: toggle("Looking ahead", Object.fromEntries(names.map((k) => [k, AHEAD[k]])), state.horizon, redraw("horizon")),
    origin: slider("Projection made on", {min: 0, max: data.days.length - 1, step: 1, value: state.origin, format: (k) => dayName(data.days[k])}, redraw("origin")),
  };
  const tiles = {
    coverage: tile("Inside the 80% interval", "coverage"),
    crps: tile("CRPS", "crps"),
    forecast: tile("", "forecast"),
    outcome: tile("What happened", "outcome"),
  };
  const path = panel("", "", "path");
  const key = legend([
    {name: "80% interval", color: COLORS[0]},
    {name: "Outcome inside", color: INK},
    {name: "Outcome outside", color: COLORS[1]},
  ]);
  const histogram = panel("", "", "pit");
  const root = frame({
    name: "portfolio",
    title: "Projections of the portfolio, against what happened",
    controls: Object.values(controls),
    tiles: Object.values(tiles),
    body: [path, key, histogram],
    note: "Equal money in ten stocks, held. Each projection is 4,000 draws from a model of the stocks' daily returns, fitted to days before the one it was made on.",
  });

  function draw() {
    const j = names.indexOf(state.horizon);
    const [outcome, quantiles] = [data.outcome[j], data.quantiles[state.model][j]];
    const [pit, crps] = [data.pit[state.model][j], data.crps[state.model][j]];
    const n = outcome.length;
    const at = inside(outcome, quantiles, data.levels, 0.8);
    const k = state.origin;
    const [low, high] = [quantiles[k][at.low], quantiles[k][at.high]];
    const missed = outcome[k] < low ? "below the interval" : outcome[k] > high ? "above the interval" : "inside the interval";

    tiles.coverage.set(percent(at.coverage, 1), `${percent(at.below, 1)} below it, ${percent(at.above, 1)} above`);
    tiles.crps.set(show(crps.reduce((a, b) => a + b, 0) / n), "percentage points, all projections");
    tiles.forecast.set(`${signed(low)} to ${signed(high)}`, `return ${AHEAD[state.horizon]} on`, `80% interval, ${dayName(data.days[k])}`);
    tiles.outcome.set(signed(outcome[k]), missed);

    const {full} = room(root);
    const rows = outcome.map((y, i) => ({day: new Date(data.days[i]), y: 100 * y, low: 100 * quantiles[i][at.low], high: 100 * quantiles[i][at.high], out: y < quantiles[i][at.low] || y > quantiles[i][at.high]}));
    path.node.querySelector("strong").textContent = `${data.labels[state.model]}: the return ${AHEAD[state.horizon]} on, %`;
    path.note(`${n} projections, one every 21 trading days. The line marks ${dayName(data.days[k])}.`);
    path.spot.replaceChildren(
      Plot.plot({
        width: full,
        height: 250,
        marginLeft: 44,
        marginRight: 14,
        marginTop: 12,
        marginBottom: 28,
        style: quiet,
        x: {type: "utc", label: null},
        y: {ticks: 6, grid: true, label: null},
        marks: [
          Plot.areaY(rows, {x: "day", y1: "low", y2: "high", fill: COLORS[0], fillOpacity: 0.3, curve: "step-after"}),
          Plot.ruleY([0], {stroke: MUTED}),
          Plot.ruleX([rows[k].day], {stroke: INK, strokeDasharray: "4 3"}),
          Plot.dot(rows.filter((d) => !d.out), {x: "day", y: "y", fill: INK, r: 1.8}),
          Plot.dot(rows.filter((d) => d.out), {x: "day", y: "y", fill: COLORS[1], r: 2.6}),
        ],
      }),
    );

    const counts = pitHistogram(pit, 10);
    const bars = counts.map((count, b) => ({x1: b / 10, x2: (b + 1) / 10, share: (100 * count) / n}));
    histogram.node.querySelector("strong").textContent = "Where the outcomes fell inside their projections";
    histogram.note("Share of outcomes in each tenth of the projection, %. Level at 10: the projections are right.");
    histogram.spot.replaceChildren(
      Plot.plot({
        width: full,
        height: 158,
        marginLeft: 44,
        marginRight: 14,
        marginTop: 10,
        marginBottom: 38,
        style: quiet,
        x: {domain: [0, 1], ticks: [0, 0.2, 0.4, 0.6, 0.8, 1], label: "lowest draw to highest draw", labelAnchor: "center", labelArrow: "none"},
        y: {domain: [0, Math.max(25, ...bars.map((d) => d.share)) * 1.05], ticks: 4, grid: true, label: null},
        marks: [
          Plot.rect(bars, {x1: "x1", x2: "x2", y1: 0, y2: "share", fill: COLORS[0], insetLeft: 1, insetRight: 1}),
          Plot.ruleY([10], {stroke: INK, strokeDasharray: "4 3"}),
          Plot.ruleY([0], {stroke: MUTED}),
        ],
      }),
    );
  }

  keepDrawn(root, draw);
  return root;
}
