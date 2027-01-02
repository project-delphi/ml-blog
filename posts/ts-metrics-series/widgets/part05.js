// Part 5: damage a perfect forecast, and watch two scores and one histogram react.
//
// The series is made up, so the true distribution of every next day is known: a
// normal with the centre and the spread held in the file. The reader picks whose
// spread to use, stretches it, shifts the centre, and picks the days to score.
// Everything shown is computed in the page.

import {COLORS, INK, MUTED, element, frame, keepDrawn, panel, percent, quiet, read, room, show, slider, tick, tile, toggle} from "./parts.js";
import {cdf, crpsGaussianEach, logScoreGaussianEach, quantileNormal} from "./metrics.js";

const BINS = 10, LEVEL = 0.8;

/** Scores of normal forecasts over the days where keep[i] is true. */
export function scores(y, centre, spread, keep) {
  const half = quantileNormal(0.5 + LEVEL / 2);
  const pit = new Array(BINS).fill(0);
  let n = 0, crps = 0, logs = 0, inside = 0;
  for (let i = 0; i < y.length; i++) {
    if (!keep[i]) continue;
    const z = (y[i] - centre[i]) / spread[i];
    n++;
    crps += crpsGaussianEach(y[i], centre[i], spread[i]);
    logs += logScoreGaussianEach(y[i], centre[i], spread[i]);
    inside += Math.abs(z) <= half ? 1 : 0;
    pit[Math.min(BINS - 1, Math.floor(cdf(z) * BINS))]++;
  }
  return {n, crps: crps / n, logs: logs / n, coverage: inside / n, pit: pit.map((count) => count / n)};
}

const MULTIPLES = Array.from({length: 17}, (_, i) => +(2 ** ((i - 8) / 4)).toFixed(2)); // 0.25 to 4
const signed = (v) => (v === 0 ? "0" : `${v > 0 ? "+" : "−"}${Math.abs(v).toFixed(1)}`);

export async function distributions({Plot, file, start = {}}) {
  const data = await read(file);
  const state = {spread: "oracle", days: "all", at: MULTIPLES.indexOf(1), shift: 0, ...start};
  const keepers = {
    all: data.y.map(() => true),
    quiet: data.loud.map((flag) => !flag),
    loud: data.loud.map((flag) => !!flag),
  };

  const redraw = (key) => (value) => {
    state[key] = value;
    draw();
  };
  const controls = {
    spread: toggle("Spread of the forecast", {oracle: "True", one: "One, from all past errors", rolling: "From the last 30 errors"}, state.spread, redraw("spread")),
    days: toggle("Days scored", {all: "All", quiet: "Quiet", loud: "Loud"}, state.days, redraw("days")),
    k: slider("Stretch the spread", {min: 0, max: MULTIPLES.length - 1, step: 1, value: state.at, format: (i) => `×${MULTIPLES[i].toFixed(2)}`}, redraw("at")),
    shift: slider("Shift the centre", {min: -6, max: 6, step: 0.5, value: state.shift, format: signed}, redraw("shift")),
  };
  const tiles = {
    crps: tile("CRPS", "crps"),
    logs: tile("Log score", "logs"),
    coverage: tile("Coverage", "coverage"),
    pit: tile("Tallest PIT bar", "pit"),
  };
  const histogram = panel("PIT histogram", "", "pit");
  const picture = panel("", "", "band");
  const root = frame({
    name: "distributions",
    title: "Damage a perfect forecast",
    controls: Object.values(controls),
    tiles: Object.values(tiles),
    body: [element("div", {class: "tsm-row tsm-two"}, histogram.node, picture.node)],
    note: "The true forecast is the distribution the series was drawn from. On average no forecast scores better, so each score is compared with it on the same days.",
  });

  function draw() {
    const k = MULTIPLES[state.at];
    const keep = keepers[state.days];
    const centre = data.mean.map((m) => m + state.shift);
    const spread = data.spread[state.spread].map((s) => s * k);
    const now = scores(data.y, centre, spread, keep);
    const truth = scores(data.y, data.mean, data.spread.oracle, keep);

    const over = now.crps / truth.crps - 1;
    tiles.crps.set(show(now.crps), Math.abs(over) < 0.0005 ? "the true forecast" : `${over > 0 ? "+" : "−"}${show(100 * Math.abs(over), 1)}% against the true forecast`);
    const extra = now.logs - truth.logs;
    tiles.logs.set(show(now.logs), Math.abs(extra) < 0.0005 ? "the true forecast" : `${extra > 0 ? "+" : "−"}${show(Math.abs(extra), 2)} against the true forecast`);
    tiles.coverage.set(percent(now.coverage, 1), "of an 80% interval");
    const tallest = Math.max(...now.pit);
    tiles.pit.set(percent(tallest, 1), "10% each, if the forecast is right");

    const {half} = room(root);
    const bars = now.pit.map((share, i) => ({from: i / BINS, to: (i + 1) / BINS, share}));
    // Two standard errors of one bar's share when the forecast is right.
    const noise = 2 * Math.sqrt((0.1 * 0.9) / now.n);
    histogram.note(`${now.n.toLocaleString("en-US")} days. Each bar: the share of outcomes in one tenth of the forecast distribution. Band: what chance alone does.`);
    const common = {width: half, height: 210, marginLeft: 40, marginRight: 12, marginTop: 12, marginBottom: 28, style: quiet};
    histogram.spot.replaceChildren(
      Plot.plot({
        ...common,
        x: {domain: [0, 1], ticks: 5, label: null, tickFormat: tick},
        y: {domain: [0, Math.max(0.3, tallest * 1.08)], ticks: 4, grid: true, label: null, tickFormat: (v) => `${Math.round(100 * v)}%`},
        marks: [
          Plot.rect(bars, {x1: "from", x2: "to", y1: 0, y2: "share", fill: COLORS[1], fillOpacity: 0.75, insetLeft: 1, insetRight: 1}),
          Plot.rect([0], {x1: 0, x2: 1, y1: 0.1 - noise, y2: 0.1 + noise, fill: INK, fillOpacity: 0.12}),
          Plot.ruleY([0.1], {stroke: INK, strokeDasharray: "4 3"}),
        ],
      }),
    );

    const [from, to] = data.picture;
    const q = quantileNormal(0.5 + LEVEL / 2);
    const days = [];
    for (let t = from; t < to; t++) {
      const i = t - data.first;
      days.push({t, y: data.y[i], centre: centre[i], lower: centre[i] - q * spread[i], upper: centre[i] + q * spread[i]});
    }
    const change = 1800;
    picture.node.querySelector("strong").textContent = `Days ${from.toLocaleString("en-US")} to ${to.toLocaleString("en-US")}, and the 80% interval`;
    picture.note(`The noise turns loud at day ${change.toLocaleString("en-US")} (dashed). Dots: outcomes.`);
    picture.spot.replaceChildren(
      Plot.plot({
        ...common,
        x: {label: null, ticks: 4, tickFormat: (v) => v.toLocaleString("en-US")},
        y: {domain: [70, 130], ticks: 4, grid: true, label: null, tickFormat: tick},
        marks: [
          Plot.areaY(days, {x: "t", y1: "lower", y2: "upper", fill: COLORS[1], fillOpacity: 0.25, clip: true}),
          Plot.ruleX([change], {stroke: MUTED, strokeDasharray: "4 3"}),
          Plot.dot(days, {x: "t", y: "y", r: 1.8, fill: INK, clip: true}),
        ],
      }),
    );
  }

  keepDrawn(root, draw);
  return root;
}
