// Part 3: one forecast for a whole series. Drag it, and see which value each of
// four metrics likes best.
//
// The file holds each series without its order: the distinct values and how often
// each occurred. Every score here is computed in the page from those.

import {COLORS, INK, MUTED, frame, keepDrawn, legend, panel, quiet, read, room, show, slider, tick, tile, toggle} from "./parts.js";

/** The four scores of the constant forecast c, for values with counts. */
export function score(values, counts, c) {
  let n = 0, abs = 0, square = 0, percent = 0, symmetric = 0;
  for (let i = 0; i < values.length; i++) {
    const y = values[i], w = counts[i], gap = Math.abs(y - c);
    n += w;
    abs += w * gap;
    square += w * gap * gap;
    percent += gap === 0 ? 0 : y === 0 ? Infinity : (w * gap) / Math.abs(y);
    symmetric += gap === 0 ? 0 : (w * gap) / (Math.abs(y) + Math.abs(c));
  }
  return {mae: abs / n, rmse: Math.sqrt(square / n), mape: (100 * percent) / n, smape: (200 * symmetric) / n};
}

/** How many values of a series are 0. MAPE divides by each value. */
export const zerosOf = (values, counts) => values.reduce((total, v, i) => total + (v === 0 ? counts[i] : 0), 0);

const METRICS = {
  mae: {name: "MAE", color: COLORS[0], unit: false},
  rmse: {name: "RMSE", color: COLORS[1], unit: false},
  mape: {name: "MAPE", color: COLORS[3], unit: true},
  smape: {name: "sMAPE", color: COLORS[2], unit: true},
};

export async function points({Plot, file, start = {}}) {
  const data = await read(file);
  const names = Object.fromEntries(Object.entries(data.series).map(([key, s]) => [key, s.label]));
  const state = {series: "lynx", c: null, ...start};
  const current = () => data.series[state.series];
  const opening = (s) => Math.round(s.mean / s.step) * s.step;
  state.c = state.c ?? opening(current());

  const ends = (s) => ({min: s.values[0], max: s.values[s.values.length - 1]});
  const jumps = Object.fromEntries(Object.entries(METRICS).map(([key, m]) => [key, m.name]));
  const format = (v) => (current().step < 1 ? show(v, 1) : show(v, 0));
  const controls = {
    series: toggle("Series", names, state.series, (key) => {
      state.series = key;
      const s = current();
      controls.c.input.step = s.step;
      controls.c.range(ends(s).min, ends(s).max);
      state.c = opening(s);
      controls.c.set(state.c);
      controls.jump.set(null);
      draw();
    }),
    // Pressing a name moves the forecast to the value that metric scores best.
    jump: toggle("Jump to the favourite of", jumps, null, (metric) => {
      state.c = current().best[metric];
      controls.c.set(state.c);
      draw();
    }),
    c: slider(
      "One forecast for every step",
      {...ends(current()), step: current().step, value: state.c, format},
      (v) => {
        state.c = v;
        controls.jump.set(null);
        draw();
      },
    ),
  };
  controls.c.node.classList.add("tsm-full");
  const tiles = Object.fromEntries(Object.entries(METRICS).map(([key, m]) => [key, tile(m.name, key)]));
  const shape = panel("", "", "shape");
  const curves = panel("Each score, as a multiple of its lowest value", "", "curves");
  const key = legend(Object.values(METRICS).map((m) => ({name: m.name, color: m.color})));
  const root = frame({
    name: "points",
    title: "Four metrics, four favourite forecasts",
    controls: Object.values(controls),
    tiles: Object.values(tiles),
    body: [shape, key, curves],
    note: "Every score compares the one forecast with all values of the series. MAPE and sMAPE are in percent; MAE and RMSE are in the unit of the series.",
  });

  // Scores of a grid of forecasts, once per series: the curves do not change.
  const cache = {};
  function grid(name) {
    if (cache[name]) return cache[name];
    const s = data.series[name];
    const {min, max} = ends(s);
    const at = Array.from({length: 241}, (_, i) => min + ((max - min) * i) / 240);
    const rows = at.map((c) => ({c, ...score(s.values, s.counts, c)}));
    const lowest = {};
    for (const metric of Object.keys(METRICS)) lowest[metric] = score(s.values, s.counts, s.best[metric])[metric];
    return (cache[name] = {rows, lowest});
  }

  function draw() {
    const s = current();
    const {min, max} = ends(s);
    const now = score(s.values, s.counts, state.c);
    const {rows, lowest} = grid(state.series);
    for (const [metric, m] of Object.entries(METRICS)) {
      const value = now[metric];
      const over = value / lowest[metric] - 1;
      const where = `lowest at ${format(s.best[metric])}`;
      tiles[metric].set(
        Number.isFinite(value) ? show(value) + (m.unit ? "%" : "") : "∞",
        !Number.isFinite(value) ? where : over < 0.0005 ? `${where}: here` : `+${show(100 * over, over < 0.1 ? 1 : 0)}%, ${where}`,
      );
      tiles[metric].node.classList.toggle("tsm-best", Number.isFinite(value) && over < 0.0005);
    }

    const {full} = room(root);
    const width = (max - min) / s.bins;
    const bins = Array.from({length: s.bins}, (_, i) => ({from: min + i * width, to: min + (i + 1) * width, count: 0}));
    s.values.forEach((v, i) => {
      bins[Math.min(s.bins - 1, Math.floor((v - min) / width))].count += s.counts[i];
    });
    const tallest = Math.max(...bins.map((b) => b.count));
    const marks = Object.entries(METRICS).map(([metric, m]) => ({c: s.best[metric], color: m.color}));
    shape.node.querySelector("strong").textContent = `${s.label}: how often each value occurred`;
    shape.note(
      `${s.n.toLocaleString("en-US")} values, in ${s.unit}. Black line: the forecast. Coloured ticks: the forecast each metric likes best.`,
    );
    shape.spot.replaceChildren(
      Plot.plot({
        width: full,
        height: 170,
        marginLeft: 40,
        marginRight: 14,
        marginTop: 14,
        marginBottom: 26,
        style: quiet,
        x: {domain: [min, max], ticks: 6, label: null, tickFormat: tick},
        y: {domain: [0, tallest * 1.1], ticks: 3, grid: true, label: null, tickFormat: tick},
        marks: [
          Plot.rect(bins, {x1: "from", x2: "to", y1: 0, y2: "count", fill: MUTED, fillOpacity: 0.45, insetLeft: 0.5, insetRight: 0.5}),
          Plot.ruleX(marks, {x: "c", y1: tallest * 0.94, y2: tallest * 1.1, stroke: "color", strokeWidth: 3}),
          Plot.ruleX([state.c], {stroke: INK, strokeWidth: 2}),
        ],
      }),
    );

    const top = 2.5;
    const zeros = zerosOf(s.values, s.counts);
    const lines = Object.entries(METRICS).flatMap(([metric, m]) =>
      rows.map((row) => ({c: row.c, ratio: Number.isFinite(row[metric]) ? row[metric] / lowest[metric] : NaN, metric, color: m.color})),
    );
    curves.note(
      Number.isFinite(now.mape)
        ? "1 is the lowest a score can get on this series. A curve that leaves the top has more than 2.5 times its lowest."
        : `MAPE has no curve: ${zeros === 1 ? "1 value is" : `${zeros.toLocaleString("en-US")} values are`} 0, and it is infinite for every forecast except 0.`,
    );
    curves.spot.replaceChildren(
      Plot.plot({
        width: full,
        height: 190,
        marginLeft: 40,
        marginRight: 14,
        marginTop: 10,
        marginBottom: 26,
        style: quiet,
        x: {domain: [min, max], ticks: 6, label: null, tickFormat: tick},
        y: {domain: [1, top], ticks: 4, grid: true, label: null, tickFormat: (v) => `${tick(v)}×`},
        marks: [
          ...Object.entries(METRICS).map(([metric, m]) =>
            Plot.line(lines.filter((d) => d.metric === metric), {x: "c", y: "ratio", stroke: m.color, strokeWidth: 2, clip: true}),
          ),
          Plot.ruleX([state.c], {stroke: INK, strokeWidth: 2}),
          Plot.dot(
            Object.entries(METRICS)
              .map(([metric, m]) => ({ratio: now[metric] / lowest[metric], color: m.color}))
              .filter((d) => Number.isFinite(d.ratio) && d.ratio <= top),
            {x: () => state.c, y: "ratio", r: 4, fill: "color", stroke: "var(--w-surface)", strokeWidth: 1.5},
          ),
        ],
      }),
    );
  }

  keepDrawn(root, draw);
  return root;
}
