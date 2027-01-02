// Part 2: pick a series, a method and a horizon; see the error in the series' own
// unit, as a scaled error, and against the best baseline on the same folds.
//
// The file holds, per series and method, the error at each step ahead averaged
// over the folds (plain, scaled, and squared-and-scaled). A score for horizon h is
// the average of the first h steps.

import {COLORS, INK, MUTED, frame, keepDrawn, panel, quiet, read, room, select, show, slider, tick, tile, toggle} from "./parts.js";
import {mean} from "./metrics.js";

/** The three scores of one method over steps 1..horizon. */
export function scores(series, method, horizon) {
  const head = (values) => values.slice(0, horizon);
  return {
    mae: mean(head(series.abs[method])),
    mase: mean(head(series.sabs[method])),
    rmsse: Math.sqrt(mean(head(series.ssq[method]))),
  };
}

/** The baseline with the lowest mean absolute error over steps 1..horizon. */
export function bestBaseline(series, baselines, horizon) {
  return baselines.reduce((a, b) => (scores(series, b, horizon).mae < scores(series, a, horizon).mae ? b : a));
}

const SCORES = {mase: "MASE", rmsse: "RMSSE", mae: "MAE, in the series' unit"};

export async function baselines({Plot, file, start = {}}) {
  const data = await read(file);
  const names = Object.fromEntries(Object.entries(data.series).map(([key, s]) => [key, s.label]));
  const state = {series: "airpassengers", method: "ridge", horizon: 12, score: "mase", ...start};

  const controls = {
    series: select("Series", names, state.series, (key) => update({series: key, horizon: data.series[key].horizon})),
    method: toggle("Method", data.methods, state.method, (key) => update({method: key})),
    horizon: slider("Horizon H, steps", {min: 1, max: data.series[state.series].horizon, value: state.horizon}, (v) => update({horizon: v})),
    score: toggle("Bars show", SCORES, state.score, (key) => update({score: key})),
  };
  const tiles = {
    mae: tile("MAE", "mae"),
    mase: tile("MASE", "mase"),
    rmsse: tile("RMSSE", "rmsse"),
    relative: tile("of the best baseline", "relative"),
  };
  const path = panel("", "", "path");
  const bars = panel("", "", "bars");
  const root = frame({
    name: "baselines",
    title: "Against the best baseline",
    controls: Object.values(controls),
    tiles: Object.values(tiles),
    body: [path, bars],
    note: "Scores average steps 1 to H over all folds. MASE and RMSSE divide each fold's errors by the seasonal naive error inside that fold's training values.",
  });

  function update(change) {
    Object.assign(state, change);
    if (change.series) {
      controls.horizon.range(1, data.series[state.series].horizon);
      controls.horizon.set(state.horizon);
    }
    draw();
  }

  function draw() {
    const s = data.series[state.series];
    const {method, horizon, score} = state;
    const mine = scores(s, method, horizon);
    const best = bestBaseline(s, data.baselines, horizon);
    const ratio = mine.mae / scores(s, best, horizon).mae;
    tiles.mae.set(show(mine.mae), s.unit);
    tiles.mase.set(show(mine.mase, 2), mine.mase < 1 ? "below 1" : "not below 1");
    tiles.rmsse.set(show(mine.rmsse, 2), "");
    tiles.relative.set(
      method === best ? "100%" : `${Math.round(100 * ratio)}%`,
      method === best ? "this is the best baseline" : `${data.methods[best].toLowerCase()}, ${s.folds} folds`,
    );
    tiles.relative.node.classList.toggle("tsm-best", ratio < 1);

    const {full} = room(root);
    const n = s.values.length, split = s.origin - s.start;
    const actual = s.values.map((v, i) => ({t: i, v}));
    const forecast = s.paths[method].slice(0, horizon).map((v, i) => ({t: split + 1 + i, v}));
    const low = Math.min(...s.values, ...forecast.map((d) => d.v));
    const high = Math.max(...s.values, ...forecast.map((d) => d.v));
    const pad = 0.06 * (high - low);
    path.node.querySelector("strong").textContent = `${s.label}: the last fold`;
    path.note(`Line: what happened, per ${s.step}. Dots: the ${data.methods[method].toLowerCase()} forecast for the next ${horizon} ${horizon === 1 ? "step" : "steps"}.`);
    path.spot.replaceChildren(
      Plot.plot({
        width: full,
        height: 210,
        marginLeft: 48,
        marginRight: 12,
        marginTop: 12,
        marginBottom: 24,
        style: quiet,
        x: {domain: [-0.5, n - 0.5], ticks: [], label: null},
        y: {domain: [low - pad, high + pad], ticks: 4, grid: true, label: null, tickFormat: tick},
        marks: [
          Plot.rect([{from: split + 0.5, to: split + horizon + 0.5}], {
            x1: "from",
            x2: "to",
            y1: low - pad,
            y2: high + pad,
            fill: COLORS[1],
            fillOpacity: 0.14,
          }),
          Plot.line(actual, {x: "t", y: "v", stroke: INK, strokeWidth: 1.5}),
          Plot.line(forecast, {x: "t", y: "v", stroke: COLORS[1], strokeWidth: 2, strokeOpacity: 0.55}),
          Plot.dot(forecast, {x: "t", y: "v", r: 3, fill: COLORS[1], stroke: "var(--w-surface)", strokeWidth: 1}),
        ],
      }),
    );

    const rows = Object.keys(data.methods).map((key) => ({
      key,
      name: data.methods[key],
      value: scores(s, key, horizon)[score],
    }));
    const most = Math.max(...rows.map((d) => d.value));
    const line = rows.find((d) => d.key === best).value;
    bars.node.querySelector("strong").textContent = `${SCORES[score].split(",")[0]} of every method, ${s.folds} folds`;
    bars.note(`Dashed line: ${data.methods[best].toLowerCase()}, the best baseline here. A model has to end left of it.`);
    bars.spot.replaceChildren(
      Plot.plot({
        width: full,
        height: 170,
        marginLeft: 104,
        marginRight: 56,
        marginTop: 8,
        marginBottom: 24,
        style: quiet,
        x: {domain: [0, most * 1.02], ticks: 4, grid: true, label: null, tickFormat: tick},
        y: {domain: rows.map((d) => d.name), label: null, tickSize: 0, padding: 0.3},
        marks: [
          Plot.barX(rows, {
            x: "value",
            y: "name",
            fill: (d) => (d.key === method ? COLORS[1] : MUTED),
            fillOpacity: (d) => (d.key === method ? 1 : 0.45),
            rx: 3,
          }),
          Plot.ruleX([line], {stroke: INK, strokeWidth: 1.5, strokeDasharray: "5 4"}),
          Plot.text(rows, {
            x: "value",
            y: "name",
            text: (d) => show(d.value, score === "mae" ? undefined : 2),
            dx: 6,
            textAnchor: "start",
            fill: INK,
            fontSize: 11,
          }),
        ],
      }),
    );
  }

  keepDrawn(root, draw);
  return root;
}
