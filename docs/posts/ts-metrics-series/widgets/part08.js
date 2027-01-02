// Part 8: the way back from a transform. A model forecasts on a Box-Cox scale.
// Choose the transform, and how its forecasts are scored: left on the model's scale,
// brought back, or brought back and corrected for the mean.
//
// The file holds each series' outcomes and, for each transform, the forecast's mean
// and sd on the transformed scale at each origin. The way back and the four scores
// are computed in the page.

import {COLORS, INK, MUTED, frame, keepDrawn, legend, monthName, panel, percent, quiet, read, room, show, slider, tick, tile, toggle} from "./parts.js";

/** Box-Cox transform of a positive value. lam = 0 is the logarithm. */
export const forward = (y, lam) => (lam === 0 ? Math.log(y) : (y ** lam - 1) / lam);

/** Undo `forward`. Applied to a mean on the transformed scale, it gives a median. */
export const inverse = (w, lam) => (lam === 0 ? Math.exp(w) : lam === 1 ? w + 1 : Math.max(lam * w + 1, 0) ** (1 / lam));

/** The mean on the original scale of a forecast that is normal on the transformed one. */
export function inverseMean(mean, sd, lam) {
  if (lam === 0) return Math.exp(mean + sd ** 2 / 2);
  return inverse(mean, lam) * (1 + (sd ** 2 * (1 - lam)) / (2 * (lam * mean + 1) ** 2));
}

/** Outcomes and forecasts on the scale that a way of scoring uses. */
export function onScale(actual, mu, sd, lam, way) {
  if (way === "scale") return {y: actual.map((v) => forward(v, lam)), f: mu};
  return {y: actual, f: mu.map((m, i) => (way === "plain" ? inverse(m, lam) : inverseMean(m, sd[i], lam)))};
}

/** MAE, RMSE, mean error, and the share of outcomes above their forecast. */
export function scores({y, f}) {
  const n = y.length;
  const errors = f.map((v, i) => v - y[i]);
  return {
    mae: errors.reduce((a, e) => a + Math.abs(e), 0) / n,
    rmse: Math.sqrt(errors.reduce((a, e) => a + e * e, 0) / n),
    bias: errors.reduce((a, e) => a + e, 0) / n,
    above: errors.filter((e) => e < 0).length / n,
  };
}

const NAMES = {0: "log", 0.5: "square root", 1: "none"};
const scaleName = (lam) => (lam === 0 ? "the log scale" : lam === 1 ? "its own scale" : `the Box-Cox scale, λ = ${lam}`);

export async function wayBack({Plot, file, start = {}}) {
  const data = await read(file);
  const lambdas = data.lambdas;
  const state = {series: Object.keys(data.series)[0], at: 0, way: "plain", ...start};

  const redraw = (key) => (value) => {
    state[key] = value;
    draw();
  };
  const controls = {
    series: toggle("Series", Object.fromEntries(Object.entries(data.series).map(([k, v]) => [k, v.label])), state.series, redraw("series")),
    at: slider(
      "Transform",
      {min: 0, max: lambdas.length - 1, step: 1, value: state.at, format: (i) => `λ = ${lambdas[i]}${NAMES[lambdas[i]] ? `: ${NAMES[lambdas[i]]}` : ""}`},
      redraw("at"),
    ),
    way: toggle("Forecasts are", data.ways, state.way, redraw("way")),
  };
  const tiles = {
    mae: tile("MAE", "mae"),
    rmse: tile("RMSE", "rmse"),
    bias: tile("Mean error", "bias"),
    above: tile("Outcomes above the forecast", "above"),
  };
  const chart = panel("", "", "path");
  const key = legend([
    {name: "Outcome", color: INK},
    {name: "Forecast", color: COLORS[0]},
  ]);
  const root = frame({
    name: "way-back",
    title: "The way back from a transform",
    controls: Object.values(controls),
    tiles: Object.values(tiles),
    body: [chart, key],
    note: "Each forecast is for the next step, from an autoregression fitted on the transformed scale to the values before it. λ = 1 leaves the series as it is.",
  });

  function draw() {
    const series = data.series[state.series];
    const lam = lambdas[state.at];
    const {mu, sd} = series.by[String(lam)];
    const pairs = onScale(series.actual, mu, sd, lam, state.way);
    const s = scores(pairs);
    const back = state.way !== "scale";
    const unit = back ? series.unit : `on ${scaleName(lam)}`;

    tiles.mae.set(show(s.mae), unit);
    tiles.rmse.set(show(s.rmse), unit);
    tiles.bias.set(show(s.bias), s.bias < 0 ? "forecasts too low on average" : "forecasts too high on average");
    tiles.above.set(percent(s.above), "half, if the forecast is a median");

    const {full} = room(root);
    const {kind, at} = series.first;
    const label = (i) => (kind === "month" ? monthName(at, i) : kind === "year" ? String(at + i) : `step ${at + i}`);
    const points = pairs.y.map((y, i) => ({i, y, f: pairs.f[i]}));
    const every = Math.max(1, Math.round(points.length / 6));
    chart.node.querySelector("strong").textContent = `${series.label}: outcomes and forecasts, ${back ? `in ${series.unit}` : `on ${scaleName(lam)}`}`;
    chart.note(
      `${points.length} forecasts. ` +
        (state.way === "scale"
          ? "Scored where the model works: the unit changes with the transform."
          : state.way === "plain"
            ? "The way back alone turns the model's mean into a median."
            : "The correction lifts each forecast to the mean."),
    );
    chart.spot.replaceChildren(
      Plot.plot({
        width: full,
        height: 240,
        marginLeft: 52,
        marginRight: 14,
        marginTop: 12,
        marginBottom: 30,
        style: quiet,
        x: {ticks: points.filter((d) => d.i % every === 0).map((d) => d.i), tickFormat: label, label: null},
        y: {ticks: 5, grid: true, label: null, tickFormat: tick},
        marks: [
          Plot.line(points, {x: "i", y: "y", stroke: INK, strokeWidth: 1.4}),
          Plot.line(points, {x: "i", y: "f", stroke: COLORS[0], strokeWidth: 1.8}),
          points.length <= 80 ? Plot.dot(points, {x: "i", y: "y", fill: INK, r: 2}) : null,
          back ? Plot.ruleY([0], {stroke: MUTED}) : null,
        ],
      }),
    );
  }

  keepDrawn(root, draw);
  return root;
}
