// Part 4: how wide should an interval be? Choose who forecasts, the level asked
// for, and a multiple of the forecaster's spread.
//
// The file holds, for every scored day and forecast, how many spreads the outcome
// lay from the centre (z) and the spread itself (sd), sorted by z. Coverage, width
// and the interval score are computed in the page from those two lists.

import {COLORS, INK, MUTED, element, frame, keepDrawn, panel, percent, quiet, read, room, select, show, slider, tick, tile, toggle} from "./parts.js";
import {quantileNormal} from "./metrics.js";

/** Scores of the central interval: centre ± k · (normal quantile of the level) · sd. */
export function scores(z, sd, level, k) {
  const alpha = 1 - level, q = quantileNormal(0.5 + level / 2) * k;
  let below = 0, above = 0, width = 0, penalty = 0;
  for (let i = 0; i < z.length; i++) {
    width += 2 * q * sd[i];
    if (z[i] < -q) {
      below++;
      penalty += (2 / alpha) * sd[i] * (-q - z[i]);
    } else if (z[i] > q) {
      above++;
      penalty += (2 / alpha) * sd[i] * (z[i] - q);
    }
  }
  const n = z.length;
  return {coverage: 1 - (below + above) / n, below: below / n, above: above / n, width: width / n, score: (width + penalty) / n};
}

/** The multiple of the spread with the lowest interval score, on a fine grid. */
export function bestMultiple(z, sd, level, grid) {
  let best = {k: grid[0], score: Infinity};
  for (const k of grid) {
    const s = scores(z, sd, level, k).score;
    if (s < best.score) best = {k, score: s};
  }
  return best;
}

const DAY = 86400000;
const FINE = Array.from({length: 121}, (_, i) => 2 ** (-2 + (5 * i) / 120)); // 0.25 to 8

export async function intervals({Plot, file, start = {}}) {
  const data = await read(file);
  const multiples = data.multipliers;
  const names = Object.fromEntries(Object.entries(data.series).map(([key, s]) => [key, s.label]));
  const state = {series: "births", who: "ridge", level: 80, at: multiples.indexOf(1), ...start};
  const current = () => data.series[state.series];
  const times = (k) => `×${k.toFixed(2)}`;

  const controls = {
    series: toggle("Series", names, state.series, (key) => {
      state.series = key;
      draw();
    }),
    who: select("Forecast", data.labels, state.who, (key) => {
      state.who = key;
      draw();
    }),
    level: slider("Level asked for", {min: 50, max: 99, step: 1, value: state.level, format: (v) => `${v}%`}, (v) => {
      state.level = v;
      draw();
    }),
    k: slider("Spread", {min: 0, max: multiples.length - 1, step: 1, value: state.at, format: (i) => times(multiples[i])}, (i) => {
      state.at = i;
      draw();
    }),
  };
  const tiles = {
    coverage: tile("Coverage", "coverage"),
    width: tile("Mean width", "width"),
    score: tile("Interval score", "score"),
    misses: tile("Misses below / above", "misses"),
  };
  const band = panel("", "", "band");
  const cover = panel("Coverage at each multiple of the spread", "", "cover");
  const cost = panel("Interval score at each multiple", "", "cost");
  const root = frame({
    name: "intervals",
    title: "One forecast, many possible intervals",
    controls: Object.values(controls),
    tiles: Object.values(tiles),
    body: [band, element("div", {class: "tsm-row tsm-two"}, cover.node, cost.node)],
    note: "An interval is the forecast's centre plus and minus its spread, times the normal quantile for the level, times the multiple chosen here. At ×1.00 it is the forecaster's own interval.",
  });

  function draw() {
    const s = current(), f = s.by[state.who];
    const level = state.level / 100, k = multiples[state.at];
    const now = scores(f.z, f.sd, level, k);
    const best = bestMultiple(f.z, f.sd, level, FINE);
    const side = (1 - level) / 2;

    tiles.coverage.set(percent(now.coverage, 1), `asked for ${state.level}%`);
    tiles.width.set(show(now.width), s.unit);
    const over = now.score / best.score - 1;
    tiles.score.set(show(now.score), over < 0.005 ? `lowest near ${times(best.k)}: here` : `+${show(100 * over, 0)}%, lowest near ${times(best.k)}`);
    tiles.score.node.classList.toggle("tsm-best", over < 0.005);
    tiles.misses.set(`${percent(now.below, 1)} / ${percent(now.above, 1)}`, `${percent(side, 1)} each, if the interval is right`);

    // The last days of the series, with the interval of the chosen forecast.
    const {full, half} = room(root);
    const q = quantileNormal(0.5 + level / 2) * k;
    const end = Date.parse(s.end);
    const days = s.tail.actual.map((y, i) => {
      const centre = f.tail.mean[i], spread = f.tail.sd[i];
      const lower = centre - q * spread, upper = centre + q * spread;
      return {date: new Date(end - (s.tail.actual.length - 1 - i) * DAY), y, centre, lower, upper, out: y < lower || y > upper};
    });
    const missed = days.filter((d) => d.out).length;
    band.node.querySelector("strong").textContent = `${s.label}: the last ${days.length} days, and the ${state.level}% interval`;
    band.note(
      `${missed} of these ${days.length} outcomes fall outside (filled dots). The tiles count all ${s.origins.toLocaleString("en-US")} scored days.`,
    );
    band.spot.replaceChildren(
      Plot.plot({
        width: full,
        height: 200,
        marginLeft: 40,
        marginRight: 14,
        marginTop: 12,
        marginBottom: 26,
        style: quiet,
        x: {type: "utc", label: null},
        y: {grid: true, ticks: 4, label: null, tickFormat: tick, domain: s.range},
        marks: [
          Plot.areaY(days, {x: "date", y1: "lower", y2: "upper", fill: COLORS[1], fillOpacity: 0.22, clip: true}),
          Plot.line(days, {x: "date", y: "centre", stroke: COLORS[1], strokeWidth: 1.5, clip: true}),
          Plot.dot(days.filter((d) => !d.out), {x: "date", y: "y", r: 2.2, stroke: INK, strokeWidth: 1, fill: "var(--w-surface)"}),
          Plot.dot(days.filter((d) => d.out), {x: "date", y: "y", r: 3, fill: COLORS[3], stroke: "var(--w-surface)", strokeWidth: 0.8}),
        ],
      }),
    );

    // The two curves over the multiple of the spread.
    const curve = FINE.map((m) => ({k: m, ...scores(f.z, f.sd, level, m)}));
    const x = {type: "log", domain: [0.25, 8], ticks: [0.25, 0.5, 1, 2, 4, 8], label: null, tickFormat: (v) => `×${v}`};
    const common = {width: half, height: 170, marginLeft: 44, marginRight: 14, marginTop: 12, marginBottom: 26, style: quiet};
    cover.note(`Dashed: the ${state.level}% asked for. Wider always covers more.`);
    cover.spot.replaceChildren(
      Plot.plot({
        ...common,
        x,
        y: {domain: [0, 1], ticks: 4, grid: true, label: null, tickFormat: (v) => `${Math.round(100 * v)}%`},
        marks: [
          Plot.ruleY([level], {stroke: MUTED, strokeDasharray: "4 3"}),
          Plot.line(curve, {x: "k", y: "coverage", stroke: COLORS[0], strokeWidth: 2}),
          Plot.ruleX([k], {stroke: INK, strokeWidth: 1.5}),
          Plot.dot([now], {x: () => k, y: "coverage", r: 4.5, fill: COLORS[0], stroke: "var(--w-surface)", strokeWidth: 1.5}),
        ],
      }),
    );
    const top = best.score * 3;
    cost.note(`Lowest near ${times(best.k)}, where coverage is ${percent(scores(f.z, f.sd, level, best.k).coverage, 0)}.`);
    cost.spot.replaceChildren(
      Plot.plot({
        ...common,
        x,
        y: {domain: [0, top], ticks: 4, grid: true, label: null, tickFormat: tick},
        marks: [
          Plot.line(curve, {x: "k", y: "score", stroke: COLORS[3], strokeWidth: 2, clip: true}),
          Plot.ruleX([k], {stroke: INK, strokeWidth: 1.5}),
          Plot.dot([best], {x: "k", y: "score", r: 4, stroke: COLORS[3], strokeWidth: 2, fill: "var(--w-surface)"}),
          Plot.dot(now.score <= top ? [now] : [], {x: () => k, y: "score", r: 4.5, fill: COLORS[3], stroke: "var(--w-surface)", strokeWidth: 1.5}),
        ],
      }),
    );
  }

  keepDrawn(root, draw);
  return root;
}
