// The metric lab: distort the Bayes-optimal forecast in three ways and see which metrics move.
//
//   import {lab} from "./widgets/lab.js"
//   lab({Plot})
//
// The true log-odds of a "yes" are normal with mean 0 and variance 1.8. The forecast states
// scale * (true log-odds) + noise * (standard normal) + shift. Every number is an average
// over the whole distribution, not over a sample, so nothing here is luck.

import {element, panel, reliability, room, show, split, tile, toggle} from "./parts.js";

const SPREAD = Math.sqrt(1.8);
const OPTIMAL = {scale: 1, noise: 0, shift: 0};

// "Noise" is what large-sample theory gives an unpenalised logistic regression with 200
// features, 10 of them real, on 1,000 rows. tests/test_widgets.py checks it.
export const PRESETS = {
  optimal: {name: "Best possible", ...OPTIMAL},
  overconfident: {name: "Overconfident", ...OPTIMAL, scale: 2},
  biased: {name: "Biased up", ...OPTIMAL, shift: 1},
  noisy: {name: "190 noise features", scale: 1.35, noise: 1.6, shift: 0},
};

const METRICS = {
  log_loss: "log loss",
  brier: "Brier score",
  ece: "ECE",
  alpha: "α",
  beta: "β",
  auc: "AUC",
  accuracy: "accuracy",
};

const expit = (v) => 1 / (1 + Math.exp(-v));
const softplus = (v) => (v > 0 ? v + Math.log1p(Math.exp(-v)) : Math.log1p(Math.exp(v)));

/** Points of a standard normal curve and their weights. */
function curve(count) {
  const points = Array.from({length: count}, (_, i) => -5 + (10 * i) / (count - 1));
  const weights = points.map((v) => Math.exp((-v * v) / 2));
  const total = weights.reduce((a, b) => a + b, 0);
  return points.map((v, i) => [v, weights[i] / total]);
}

/** Every metric of the distorted forecast. */
export function measure({scale, noise, shift}) {
  const cells = [];
  const noises = noise > 0 ? curve(61) : [[0, 1]];
  for (const [t, share] of curve(noise > 0 ? 401 : 4001)) {
    const truth = SPREAD * t, chance = expit(truth);
    for (const [z, weight] of noises) {
      cells.push({odds: scale * truth + noise * z + shift, chance, weight: share * weight});
    }
  }
  const out = {log_loss: 0, brier: 0, accuracy: 0, ece: 0, reliability: 0, resolution: 0};
  const bins = Array.from({length: 10}, () => [0, 0, 0]);
  let yes = 0;
  for (const {odds, chance, weight} of cells) {
    const f = expit(odds);
    out.log_loss += weight * (softplus(odds) - chance * odds);
    out.brier += weight * ((f - chance) ** 2 + chance * (1 - chance));
    out.accuracy += weight * (odds > 0 ? chance : 1 - chance);
    yes += weight * chance;
    const bin = bins[Math.min(9, Math.floor(10 * f))];
    bin[0] += weight * f;
    bin[1] += weight * chance;
    bin[2] += weight;
  }
  out.bins = [];
  for (const [f, y, share] of bins) {
    if (share < 1e-4) continue;
    out.ece += Math.abs(f - y);
    out.reliability += (f - y) ** 2 / share;
    out.resolution += share * (y / share - yes) ** 2;
    out.bins.push({f: f / share, y: y / share, share});
  }
  out.uncertainty = yes * (1 - yes);

  // Chance that a random yes outranks a random no.
  cells.sort((a, b) => a.odds - b.odds);
  let below = 0, wins = 0;
  for (const {chance, weight} of cells) {
    wins += weight * chance * (below + (weight * (1 - chance)) / 2);
    below += weight * (1 - chance);
  }
  out.auc = wins / (yes * (1 - yes));

  // Cox's recalibration: the line alpha + beta * odds that fits the outcomes best. Newton's
  // steps start at a flat line, because from beta = 1 they run away when odds are extreme.
  let alpha = 0, beta = 0;
  for (let round = 0; round < 50; round++) {
    let [ga, gb, haa, hab, hbb] = [0, 0, 0, 0, 0];
    for (const {odds, chance, weight} of cells) {
      const f = expit(alpha + beta * odds), slope = weight * f * (1 - f), gap = weight * (f - chance);
      ga += gap;
      gb += gap * odds;
      haa += slope;
      hab += slope * odds;
      hbb += slope * odds * odds;
    }
    const det = haa * hbb - hab * hab;
    const da = (hbb * ga - hab * gb) / det, db = (haa * gb - hab * ga) / det;
    alpha -= da;
    beta -= db;
    if (Math.abs(da) + Math.abs(db) < 1e-10) break;
  }
  return {...out, alpha, beta};
}

/** Build the widget. */
export function lab({Plot, start = "optimal", title = "Which metrics move?"}) {
  const optimal = measure(OPTIMAL);
  const state = {...(PRESETS[start] ?? PRESETS.optimal)};
  const presets = element("div", {class: "fs-presets"});
  const tiles = element("div", {class: "widget-stats fs-tiles"});
  const spots = {reliability: element("div"), split: element("div")};
  const charts = element(
    "div",
    {},
    element(
      "div",
      {class: "fs-row fs-two"},
      panel("Reliability", "dashed line: calibrated", spots.reliability, "reliability"),
      panel("Brier score, split", "resolution is a gain, reliability a loss", spots.split, "split"),
    ),
  );
  const sliders = {
    scale: slider("scale", "Scale of the log-odds", 0.3, 3, 0.05),
    noise: slider("noise", "Noise in the log-odds (SD)", 0, 3, 0.05),
    shift: slider("shift", "Shift of the log-odds", -2, 2, 0.1),
  };
  const root = element(
    "div",
    {class: "widget-container fs-explorer fs-lab"},
    element(
      "div",
      {class: "widget-header"},
      element("span", {class: "widget-title"}, title),
      element("span", {class: "widget-badge"}, "interactive"),
    ),
    element("div", {class: "fs-controls"}, presets, ...Object.values(sliders).map((s) => s.node)),
    tiles,
    charts,
    element(
      "p",
      {class: "widget-note"},
      "Under each number: the change from the best possible forecast. " +
        "ECE is the average distance between the curve and the dashed line. " +
        "Uncertainty is the Brier score of giving everyone the same forecast, the base rate. " +
        "All are exact averages, for true log-odds that are normal with mean 0 and variance 1.8.",
    ),
  );

  function slider(key, name, min, max, step) {
    const reading = element("span", {class: "widget-control-value"});
    const input = element("input", {
      type: "range",
      min,
      max,
      step,
      "aria-label": name,
      oninput: () => {
        state[key] = +input.value;
        refresh();
      },
    });
    const head = element("div", {class: "widget-control-head"}, element("span", {}, name), reading);
    return {input, reading, node: element("div", {class: "widget-control fs-scrub"}, head, input)};
  }

  function change(key, value) {
    const gap = value - optimal[key];
    if (Math.abs(gap) < 0.0005) return "no change";
    return `${gap > 0 ? "+" : "−"}${show(Math.abs(gap))}`;
  }

  let drawnAt = 0;
  function refresh() {
    const active = Object.keys(PRESETS).find((name) =>
      ["scale", "noise", "shift"].every((key) => Math.abs(PRESETS[name][key] - state[key]) < 1e-9),
    );
    const names = Object.fromEntries(Object.entries(PRESETS).map(([key, {name}]) => [key, name]));
    const focused = presets.contains(document.activeElement);
    presets.replaceChildren(
      toggle("Forecast", names, active, (key) => {
        Object.assign(state, PRESETS[key]);
        refresh();
      }),
    );
    if (focused) presets.querySelector('[aria-pressed="true"]')?.focus();
    for (const [key, {input, reading}] of Object.entries(sliders)) {
      input.value = state[key];
      reading.textContent = show(state[key]).replace(/(\.\d*?)0+$/, "$1").replace(/\.$/, "");
    }
    const now = measure(state);
    tiles.replaceChildren(
      ...Object.entries(METRICS).map(([key, label]) => {
        const moved = change(key, now[key]);
        const node = tile(show(now[key]), label);
        node.append(element("div", {class: "fs-change"}, moved));
        node.classList.toggle("fs-moved", moved !== "no change");
        node.dataset.metric = key;
        return node;
      }),
    );
    const {full, wide} = room(charts);
    drawnAt = full;
    const width = wide ? Math.floor((full - 16) / 2) : full;
    spots.reliability.replaceChildren(
      reliability(Plot, {bins: now.bins, domain: [0, 1], labels: ["forecast", "share of yes"], width}),
    );
    spots.split.replaceChildren(
      split(Plot, {
        uncertainty: now.uncertainty,
        resolution: now.uncertainty + now.reliability - now.brier,
        score: now.brier,
        total: "= Brier score",
        most: 0.4,
        width,
      }),
    );
  }
  new ResizeObserver(() => {
    if (charts.clientWidth && Math.abs(charts.clientWidth - drawnAt) > 4) refresh();
  }).observe(root);
  refresh();
  return root;
}
