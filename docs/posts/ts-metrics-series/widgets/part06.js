// Part 6: the error at every step ahead. Choose a stretch of steps, and the hours
// of the day the forecasts were made in, and see who wins there.
//
// The file holds each method's mean absolute and root mean squared error at each of
// 48 steps, for all origins and for the origins of each quarter of the day. The
// error over the chosen steps and the ranking are computed in the page.

import {COLORS, INK, MUTED, element, frame, keepDrawn, legend, panel, quiet, read, room, show, slider, tick, tile, toggle} from "./parts.js";

// A colour per kind of model; the direct version of a model is dashed.
const LOOK = {
  naive: {color: MUTED, dashed: true},
  snaive: {color: INK, dashed: false},
  ridge_rec: {color: COLORS[0], dashed: false},
  ridge_dir: {color: COLORS[0], dashed: true},
  trees_rec: {color: COLORS[1], dashed: false},
  trees_dir: {color: COLORS[1], dashed: true},
  sarima: {color: COLORS[2], dashed: false},
  ets: {color: COLORS[3], dashed: false},
};

/**
 * Each method's error over the given steps ahead. Every step has the same number of
 * forecasts, so the MAE over the steps is the mean of their MAEs. The RMSE is not the
 * mean of their RMSEs: the squares are averaged, then the root is taken.
 */
export function windowErrors(curves, metric, steps) {
  const power = metric === "rmse" ? 2 : 1;
  return Object.fromEntries(
    Object.entries(curves).map(([key, c]) => [
      key,
      (steps.reduce((total, h) => total + c[metric][h - 1] ** power, 0) / steps.length) ** (1 / power),
    ]),
  );
}

/**
 * Methods from the lowest error to the highest. At steps 24 and 48 the naive and the
 * seasonal naive state the same value and tie. The seasonal one then comes first, as
 * it does on the page, which asks what beats it.
 */
export const ranking = (means) =>
  Object.entries(means).sort((a, b) => a[1] - b[1] || (b[0] === "snaive") - (a[0] === "snaive"));

export async function horizons({Plot, file, start = {}}) {
  const data = await read(file);
  const last = data.horizon;
  const state = {block: "all", metric: "mae", from: 1, to: last, ...start};

  const redraw = (key) => (value) => {
    state[key] = value;
    draw();
  };
  const controls = {
    block: toggle(
      "Forecasts made in the",
      {all: "Whole day", night: "Night", morning: "Morning", afternoon: "Afternoon", evening: "Evening"},
      state.block,
      redraw("block"),
    ),
    metric: toggle("Error", {mae: "MAE", rmse: "RMSE"}, state.metric, redraw("metric")),
    from: slider("From step", {min: 1, max: last, step: 1, value: state.from, format: String}, (h) => {
      state.from = h;
      // The stretch keeps at least one step: the other end moves along.
      if (state.to < h) {
        state.to = h;
        controls.to.set(h);
      }
      draw();
    }),
    to: slider("To step", {min: 1, max: last, step: 1, value: state.to, format: String}, (h) => {
      state.to = h;
      if (state.from > h) {
        state.from = h;
        controls.from.set(h);
      }
      draw();
    }),
  };
  const tiles = {
    best: tile("Lowest error", "best"),
    snaive: tile("Seasonal naive", "snaive"),
    first: tile("", "first"),
    last: tile("", "last"),
  };
  const chart = panel("", "", "curves");
  const key = legend(Object.entries(data.labels).map(([name, label]) => ({name: label, ...LOOK[name]})));
  const table = element("table", {class: "tsm-table", "data-table": "ranking"});
  const root = frame({
    name: "horizons",
    title: "Who wins depends on the step",
    controls: Object.values(controls),
    tiles: Object.values(tiles),
    body: [chart, key, table],
    note: "Hourly temperature in Jena, in °C. The table gives each method's error over the shaded steps.",
  });

  function draw() {
    const block = data.blocks[state.block];
    const name = state.metric === "mae" ? "MAE" : "RMSE";
    const [low, high] = [state.from, state.to];
    const steps = Array.from({length: high - low + 1}, (_, i) => low + i);
    const means = windowErrors(block.curves, state.metric, steps);
    const order = ranking(means);
    const at = (h) => ranking(windowErrors(block.curves, state.metric, [h]))[0];

    const stretch = low === high ? `step ${low}` : `steps ${low} to ${high}`;
    tiles.best.set(show(order[0][1]), `${data.labels[order[0][0]]}, ${stretch}`);
    const gain = order[0][1] / means.snaive - 1;
    tiles.snaive.set(show(means.snaive), order[0][0] === "snaive" ? "nothing beats it here" : `the best is ${show(100 * Math.abs(gain), 0)}% ${gain < 0 ? "lower" : "higher"}`);
    // The two ends of the stretch. On a single step the second tile would repeat
    // the first, so it names the method with the highest error there.
    const [first, last] = [at(low), low === high ? order[order.length - 1] : at(high)];
    tiles.first.set(data.labels[first[0]], `${show(first[1])} °C`, `Best at step ${low}`);
    tiles.last.set(data.labels[last[0]], `${show(last[1])} °C`, `${low === high ? "Worst" : "Best"} at step ${high}`);

    const {full} = room(root);
    const lines = Object.entries(block.curves).flatMap(([method, c]) =>
      c[state.metric].map((value, i) => ({method, h: i + 1, value})),
    );
    const top = Math.max(...lines.map((d) => d.value));
    chart.node.querySelector("strong").textContent = `${name} at each step ahead, ${block.label.toLowerCase()}`;
    chart.note(`${block.n.toLocaleString("en-US")} forecasts of the next 48 hours. Shaded: the steps in the table.`);
    chart.spot.replaceChildren(
      Plot.plot({
        width: full,
        height: 250,
        marginLeft: 40,
        marginRight: 14,
        marginTop: 12,
        marginBottom: 34,
        style: quiet,
        x: {domain: [1, 48], ticks: [1, 6, 12, 18, 24, 30, 36, 42, 48], label: "hours ahead", labelAnchor: "center", labelArrow: "none"},
        y: {domain: [0, top * 1.05], ticks: 5, grid: true, label: null, tickFormat: tick},
        marks: [
          Plot.rect([0], {x1: Math.max(1, low - 0.5), x2: Math.min(48, high + 0.5), y1: 0, y2: top * 1.05, fill: INK, fillOpacity: 0.07}),
          ...Object.keys(block.curves).map((method) =>
            Plot.line(lines.filter((d) => d.method === method), {
              x: "h",
              y: "value",
              stroke: LOOK[method].color,
              strokeWidth: method === order[0][0] ? 2.6 : 1.6,
              strokeDasharray: LOOK[method].dashed ? "5 3" : null,
            }),
          ),
        ],
      }),
    );

    table.replaceChildren(
      element("thead", {}, element("tr", {}, element("th", {}, "Method"), element("th", {}, `${name}, ${stretch}`), element("th", {}, "Against seasonal naive"))),
      element(
        "tbody",
        {},
        ...order.map(([method, value], i) => {
          const ratio = value / means.snaive - 1;
          // A difference that rounds to nothing carries no sign.
          const size = show(100 * Math.abs(ratio), 0);
          return element(
            "tr",
            {},
            element("td", {class: i === 0 ? "tsm-win" : null}, data.labels[method]),
            element("td", {class: i === 0 ? "tsm-win" : null}, show(value)),
            element("td", {class: ratio > 0 ? "tsm-miss" : null}, method === "snaive" ? "" : size === "0" ? "0%" : `${ratio > 0 ? "+" : "−"}${size}%`),
          );
        }),
      ),
    );
  }

  keepDrawn(root, draw);
  return root;
}
