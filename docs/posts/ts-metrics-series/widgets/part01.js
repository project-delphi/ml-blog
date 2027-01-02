// Part 1: move the origin, the horizon and the gap, and watch the score of one fold
// against the score over all folds.
//
// The file holds the series and, for every origin, each method's forecast path for
// the next 18 months. The widget only slices those paths and averages errors.

import {COLORS, INK, MUTED, element, frame, keepDrawn, monthName, panel, quiet, read, room, show, slider, tick, tile, toggle} from "./parts.js";

/** Mean absolute error of one fold: the `horizon` months after the gap. */
export function foldError(y, path, origin, horizon, gap) {
  let total = 0;
  for (let i = 0; i < horizon; i++) total += Math.abs(y[origin + gap + 1 + i] - path[gap + i]);
  return total / horizon;
}

/** Every fold that fits in the series: its origin and its error. */
export function allFolds(data, window, model, horizon, gap) {
  const last = data.y.length - 1 - gap - horizon;
  const folds = [];
  for (let origin = data.first_origin; origin <= last; origin++) {
    const path = data.paths[window][model][origin - data.first_origin];
    folds.push({origin, error: foldError(data.y, path, origin, horizon, gap)});
  }
  return folds;
}

export async function origins({Plot, file, start = {}}) {
  const data = await read(file);
  const n = data.y.length;
  const state = {window: "expanding", model: "ridge", origin: 119, horizon: 12, gap: 0, ...start};
  const lastOrigin = () => n - 1 - state.gap - state.horizon;

  const controls = {
    window: toggle("Training window", data.windows, state.window, (key) => update({window: key})),
    model: toggle("Forecaster", data.models, state.model, (key) => update({model: key})),
    origin: slider(
      "Origin",
      {min: data.first_origin, max: lastOrigin(), value: state.origin, format: (v) => monthName(data.start, v)},
      (v) => update({origin: v}),
    ),
    horizon: slider("Horizon H, months", {min: 1, max: 12, value: state.horizon}, (v) => update({horizon: v})),
    gap: slider("Gap, months", {min: 0, max: 6, value: state.gap}, (v) => update({gap: v})),
  };
  const tiles = {
    fold: tile("this fold", "fold"),
    all: tile("all folds", "all"),
    low: tile("best fold", "low"),
    high: tile("worst fold", "high"),
  };
  const series = panel("Passengers per month, thousands", "", "series");
  const folds = panel("Error of every fold", "", "folds");
  const root = frame({
    name: "origins",
    title: "One split is one draw",
    controls: Object.values(controls),
    tiles: Object.values(tiles),
    body: [series, folds],
    note: "Errors are mean absolute errors in thousand passengers, over the H months after the gap. A fold counts only if all of its H months are in the series.",
  });

  function update(change) {
    Object.assign(state, change);
    state.origin = controls.origin.range(data.first_origin, lastOrigin());
    draw();
  }

  function draw() {
    const {y} = data;
    const {origin, horizon, gap, window, model} = state;
    const path = data.paths[window][model][origin - data.first_origin];
    const every = allFolds(data, window, model, horizon, gap);
    const errors = every.map((d) => d.error);
    const here = every[origin - data.first_origin].error;
    const average = errors.reduce((a, b) => a + b, 0) / errors.length;
    const low = every.reduce((a, b) => (b.error < a.error ? b : a));
    const high = every.reduce((a, b) => (b.error > a.error ? b : a));
    tiles.fold.set(show(here), monthName(data.start, origin));
    tiles.all.set(show(average), `${every.length} folds`);
    tiles.low.set(show(low.error), monthName(data.start, low.origin));
    tiles.high.set(show(high.error), monthName(data.start, high.origin));

    const {full} = room(root);
    const lo = window === "sliding" ? origin - 71 : 0;
    const top = 660;
    const bands = [
      {from: lo - 0.5, to: origin + 0.5, fill: COLORS[0], name: "train"},
      {from: origin + 0.5, to: origin + gap + 0.5, fill: MUTED, name: "gap"},
      {from: origin + gap + 0.5, to: origin + gap + horizon + 0.5, fill: COLORS[1], name: "test"},
    ].filter((band) => band.to > band.from);
    const forecast = [];
    for (let i = 0; i < gap + horizon; i++) forecast.push({t: origin + 1 + i, v: path[i], scored: i >= gap});
    const years = Array.from({length: 12}, (_, i) => 12 * i);
    series.note(
      `Blue: the ${origin - lo + 1} months of training, up to the origin. Orange: the ${horizon} test ${horizon === 1 ? "month" : "months"}, with the forecast as dots.` +
        (gap ? ` Grey: a gap of ${gap}.` : ""),
    );
    series.spot.replaceChildren(
      Plot.plot({
        width: full,
        height: 250,
        marginLeft: 36,
        marginRight: 12,
        marginTop: 20,
        marginBottom: 26,
        style: quiet,
        x: {domain: [-0.5, n - 0.5], ticks: years, tickFormat: (i) => String(data.start[0] + i / 12), label: null},
        y: {domain: [0, top], ticks: 4, grid: true, label: null, tickFormat: tick},
        marks: [
          Plot.rect(bands, {x1: "from", x2: "to", y1: 0, y2: top, fill: "fill", fillOpacity: 0.14}),
          Plot.text(bands.filter((band) => band.name !== "gap" && band.to - band.from >= 5), {
            x: (d) => (d.from + d.to) / 2,
            y: top,
            text: "name",
            dy: -8,
            fill: MUTED,
            fontSize: 11,
          }),
          Plot.line(y, {x: (d, i) => i, y: (d) => d, stroke: INK, strokeWidth: 1.5}),
          Plot.line(forecast, {x: "t", y: "v", stroke: COLORS[1], strokeWidth: 2, strokeOpacity: 0.55}),
          Plot.dot(forecast, {
            x: "t",
            y: "v",
            r: 3,
            fill: (d) => (d.scored ? COLORS[1] : MUTED),
            stroke: "var(--w-surface)",
            strokeWidth: 1,
          }),
        ],
      }),
    );

    const most = Math.max(...errors);
    folds.note(`Each dot is one origin. The line across is the average, ${show(average)}. The ring is the fold above.`);
    folds.spot.replaceChildren(
      Plot.plot({
        width: full,
        height: 150,
        marginLeft: 36,
        marginRight: 12,
        marginTop: 10,
        marginBottom: 26,
        style: quiet,
        x: {domain: [-0.5, n - 0.5], ticks: years, tickFormat: (i) => String(data.start[0] + i / 12), label: null},
        y: {domain: [0, most * 1.12], ticks: 3, grid: true, label: null, tickFormat: tick},
        marks: [
          Plot.ruleY([average], {stroke: MUTED, strokeWidth: 1.5, strokeDasharray: "6 4"}),
          Plot.line(every, {x: "origin", y: "error", stroke: COLORS[1], strokeWidth: 1.5, strokeOpacity: 0.5}),
          Plot.dot(every, {x: "origin", y: "error", r: 2.5, fill: COLORS[1]}),
          Plot.dot([every[origin - data.first_origin]], {x: "origin", y: "error", r: 7, stroke: INK, strokeWidth: 2, fill: "none"}),
        ],
      }),
    );
  }

  keepDrawn(root, draw);
  return root;
}
