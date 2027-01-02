// The explorer: one widget for all six posts.
//
// An {ojs} cell hands over Observable Plot and the data files, and gets back an element:
//
//   import {explorer} from "./widgets/explorer.js"
//   explorer({Plot, files: {adult: FileAttachment("artifacts/explorer/adult.json")}})
//
// The files are written by `python -m fit_scaling.run_sweeps` and follow
// artifacts/schemas/explorer.schema.json. Every colour is a CSS token of the site's theme,
// so the reader's light or dark choice repaints the charts without a redraw.

import {
  INK, MUTED, RULE, element, finite, panel, quiet, reliability, room, roundTicks, select, show, split, tick, tile, toggle,
} from "./parts.js";

// The name of each model for a yes-or-no outcome, and for a number.
const FAMILIES = {
  mle: ["Logistic regression", "Linear regression"],
  ridge: ["Ridge logistic", "Ridge regression"],
  bayes: ["Bayesian logistic", "Bayesian linear"],
  forest: ["Random forest", "Random forest"],
  boost: ["Boosted trees", "Boosted trees"],
  mlp: ["Neural network", "Neural network"],
};
const PATHS = {signal: "Signal only", noise: "Noise only", interleaved: "Interleaved"};
const CHARGES = {
  aic: {name: "AIC", color: "var(--w-c3)"},
  aicc: {name: "AICc", color: "var(--w-c5)"},
  bic: {name: "BIC", color: "var(--w-c4)"},
  loo: {name: "PSIS-LOO", color: "var(--w-c6)"},
  oob: {name: "Out of bag", color: "var(--w-c6)"},
};
// The rows a line is scored on, short enough for its end. The menu has the whole name.
const ROWS = {
  train: "Training",
  cv5: "Dev rows",
  cv2: "Dev rows",
  test: "Test rows",
  expanding: "Expanding",
  rolling: "Rolling",
  purged: "Purged",
  shuffled: "Shuffled",
};
const ORDERS = {
  variance: "pixels by variance",
  random: "pixels at random",
  pca: "principal components",
  importance: "best features first",
  published: "textbook features first",
};
const KINDS = {
  gaussian: "normal noise",
  uniform: "uniform noise",
  permuted: "shuffled copies",
  knockoff: "knockoff copies",
  orthogonal: "orthogonal noise",
  walk: "slow-moving noise",
};

const OUTCOMES = {real: "", twin: ", known truth", shuffled: ", shuffled outcomes"};

/** What tells one sweep from the others with the same path. */
function variant(sweep) {
  const columns = sweep.path === "signal" ? ORDERS[sweep.order] : KINDS[sweep.kind];
  return columns[0].toUpperCase() + columns.slice(1) + OUTCOMES[sweep.labels];
}

/** Where a sweep stands in the menu: the lists above begin with the main one. */
function place(sweep) {
  const at = (list, name) => Object.keys(list).indexOf(name);
  return 100 * at(OUTCOMES, sweep.labels) + 10 * at(ORDERS, sweep.order) + at(KINDS, sweep.kind);
}

/** The size at which a list of values is smallest. */
export function pick(p, values) {
  let best = null;
  values.forEach((v, i) => {
    if (finite(v) && (best === null || v < values[best])) best = i;
  });
  return best === null ? null : p[best];
}

/** Lines over p, with a cursor that can move without drawing the chart again. */
function linesOverP(Plot, {p, lines, rules = [], y, width, height, right = 78, picks = [], marks = []}) {
  const points = lines.flatMap((line) =>
    line.values.map((v, i) => ({p: p[i], v: finite(v) ? v : NaN, name: line.name})),
  );
  const inside = (v) => finite(v) && v >= y.domain[0] && v <= y.domain[1];
  // Name every line at the last point that is still on the chart.
  const ends = lines
    .map((line) => {
      const i = line.values.findLastIndex(inside);
      return i < 0 ? null : {name: line.name, p: p[i], v: line.values[i]};
    })
    .filter(Boolean);
  const [left, top, bottom] = [36, picks.length || marks.length ? 26 : 10, 32];
  const domain = [p[0], p[p.length - 1]];
  const yTicks = y.type === "log" ? roundTicks(y.domain, height - top - bottom, 16) : 4;
  const stroke = (line) => ({
    x: "p",
    y: "v",
    stroke: line.reference ? MUTED : line.color,
    strokeWidth: line.reference ? 1.5 : line.wide ? 3 : 2,
    strokeDasharray: line.reference ? "6 4" : null,
    strokeLinejoin: "round",
    strokeLinecap: "round",
    clip: true,
  });
  const chart = Plot.plot({
    width,
    height,
    marginLeft: left,
    marginRight: right,
    marginTop: top,
    marginBottom: bottom,
    style: quiet,
    x: {
      type: "log",
      label: "features p",
      labelArrow: "none",
      domain,
      ticks: roundTicks(domain, width - left - right, 30),
      tickFormat: tick,
    },
    y: {...y, label: null, grid: true, ticks: yTicks, tickFormat: tick},
    marks: [
      Plot.ruleY(rules, {y: "v", stroke: MUTED, strokeWidth: 1.5, strokeDasharray: "6 4"}),
      Plot.ruleX(marks, {x: "p", stroke: MUTED, strokeWidth: 1, strokeDasharray: "2 3"}),
      ...lines.filter((line) => line.reference).map((line) => Plot.line(points.filter((d) => d.name === line.name), stroke(line))),
      ...lines.filter((line) => !line.reference).map((line) => Plot.line(points.filter((d) => d.name === line.name), stroke(line))),
      Plot.dot(ends, {
        x: "p",
        y: "v",
        r: 3.5,
        fill: (d) => lines.find((line) => line.name === d.name).color ?? MUTED,
        stroke: "var(--w-surface)",
        strokeWidth: 1.5,
      }),
      Plot.tip(
        points.filter((d) => inside(d.v)),
        Plot.pointer({
          x: "p",
          y: "v",
          fill: "var(--w-surface)",
          stroke: RULE,
          title: (d) => `${d.name}: ${show(d.v)}\np = ${d.p.toLocaleString("en-US")}`,
        }),
      ),
    ],
  });
  const x = chart.scale("x");
  // The markers' words go above the chart, or a line lower when two would run together.
  const taken = [];
  for (const mark of marks) {
    const at = x.apply(mark.p), late = at > (left + width - right) / 2, wide = 6 * mark.text.length;
    const box = {x: late ? at - 4 - wide : at + 4, y: top - 8, width: wide};
    if (taken.some((other) => box.x < other.x + other.width && other.x < box.x + wide)) box.y += 13;
    write(chart, late ? at - 4 : at + 4, box.y, mark.text, late ? "end" : "start", MUTED).setAttribute("class", "fs-halo");
    taken.push(box);
  }
  nameEnds(chart, ends, taken);
  namePicks(chart, picks, top);
  const cursor = draw(chart, "line", {y1: top, y2: height - bottom, class: "fs-cursor"});
  chart.moveTo = (value) => {
    cursor.setAttribute("x1", x.apply(value));
    cursor.setAttribute("x2", x.apply(value));
  };
  return chart;
}

function draw(chart, tag, attributes) {
  const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [key, value] of Object.entries(attributes)) node.setAttribute(key, value);
  chart.append(node);
  return node;
}

function write(chart, x, y, text, anchor = "start", fill = INK) {
  const node = draw(chart, "text", {x, y, dy: "0.32em", "text-anchor": anchor, fill, "font-size": 11});
  node.textContent = text;
  return node;
}

/** Above the chart: a triangle for every criterion, at the size it picks, and its name. */
function namePicks(chart, picks, top) {
  const x = chart.scale("x"), groups = new Map();
  for (const pick of picks) if (pick.p !== null) groups.set(pick.p, [...(groups.get(pick.p) ?? []), pick]);
  let taken = -Infinity;
  for (const [p, group] of [...groups].sort((a, b) => a[0] - b[0])) {
    const at = x.apply(p), start = at - 5 * (group.length - 1);
    group.forEach(({color}, i) => {
      draw(chart, "path", {d: `M${start + 10 * i} ${top - 1}l-4.5 -8h9z`, fill: color});
    });
    // Names that would run into the ones before them move to the right of these.
    const label = group.map((d) => d.name).join(", "), half = 3 * label.length;
    const middle = Math.max(at, taken + half + 6, Math.min(...x.range) + half - 14);
    write(chart, middle, top - 18, label, "middle");
    taken = middle + half;
  }
}

/** Write the names of the lines where these end, pushed apart until none overlap. */
function nameEnds(chart, ends, taken) {
  const x = chart.scale("x"), y = chart.scale("y"), edge = Math.max(...x.range), floor = Math.max(...y.range) - 4;
  const labels = ends.map((d) => {
    // A line that stops halfway, or leaves the chart, is named where it stops.
    const at = x.apply(d.p), inside = at < edge - 30;
    return {name: d.name, inside, x: (inside ? at : edge) + 7, y: y.apply(d.v), width: 6.2 * d.name.length};
  });
  // `boxes` holds the labels themselves, so that pushing a box moves its label.
  const boxes = [...labels, ...taken.map((box) => ({...box, fixed: true}))];
  for (let round = 0, moved = true; moved && round < 80; round++) {
    moved = false;
    boxes.forEach((a, i) => boxes.slice(i + 1).forEach((b) => {
      const overlap = 12 - Math.abs(b.y - a.y);
      if (overlap < 0.1 || a.x > b.x + b.width || b.x > a.x + a.width) return;
      if (b.fixed) {
        // The words above the chart stay, and a name that meets them moves below.
        if (a.fixed) return;
        a.y = b.y + 12;
      } else {
        const [above, below] = a.y <= b.y ? [a, b] : [b, a];
        above.y -= overlap / 2;
        below.y += overlap / 2;
      }
      moved = true;
    }));
    for (const label of labels) label.y = Math.min(label.y, floor); // clear of the numbers on the axis
  }
  for (const label of labels) {
    const node = write(chart, label.x, label.y, label.name);
    if (label.inside) node.setAttribute("class", "fs-halo");
  }
}

/** Markers of double descent: a perfect fit to the training rows, a peak on the others. */
function turns({perfect, held: {peak}}) {
  const marks = [];
  const fits = "fits all training rows", tops = "peak";
  if (perfect !== null) marks.push({p: perfect, text: peak === perfect ? `${fits}, ${tops}` : fits});
  if (peak !== null && peak !== perfect) marks.push({p: peak, text: tops});
  return marks;
}

/** A range that shows the chosen curve whole and cuts what runs away above it. */
function lossRange({split, held, best, charges, regression}, key) {
  const seen = [...held[key], ...(best[key] ?? [])].filter(finite);
  const low = Math.min(...seen), high = Math.max(...seen);
  // On training rows the loss of a perfect fit has no end, so the range hangs from the top.
  if (split === "train") return regression ? [high - 2, high + 1] : [high / 40, 2.5 * high];
  if (regression) {
    // Room for the coloured lines too, where they run far under the chosen curve.
    const middle = (values) => values.filter(finite).sort((a, b) => a - b)[values.filter(finite).length >> 1];
    const coloured = Object.keys(CHARGES).filter((name) => charges[name]).map((name) => middle(charges[name]));
    const floor = Math.max(low - 2, Math.min(low, ...coloured.filter(finite))), top = Math.min(high, low + 2);
    return [floor - 0.35 * (top - low) - 0.1, top + 0.1];
  }
  return [low * 0.5, Math.max(low * 2, Math.min(high, low * 16)) * 1.15];
}

/** The thick line of the rows the reader has chosen, over the thin one of the training rows. */
function scored({split, held, inside}, key) {
  const chosen = {name: ROWS[split], values: held[key], color: INK, wide: true};
  return split === "train" ? [chosen] : [{name: ROWS.train, values: inside[key], color: MUTED}, chosen];
}

// What a choice in the menus and the coloured lines mean, for a reader who meets them outside
// the text.
const EXPLAIN = {
  "synth-rbf": "No weighted sum of the features can match this outcome.",
  "ff-explain":
    "The real features are six factor returns of the same month: the five of Fama and French (2015), and momentum, " +
    "the return of recent winners minus that of recent losers. They explain the outcome but cannot forecast it.",
  twin: "The outcomes are simulated, so the best possible score is known (dashed line).",
  shuffled: "The outcomes are shuffled, so there is nothing to learn.",
  permuted: "Shuffled copies are real features with their rows in random order.",
  knockoff: "Knockoff copies are noise features correlated with the real ones (Candès et al. 2018).",
  orthogonal: "Orthogonal noise is uncorrelated with the real features.",
  walk: "Slow-moving noise keeps 98% of last month’s value.",
  aic: "AIC, AICc and BIC are the training loss plus a penalty for every parameter.",
  loo: "PSIS-LOO estimates the loss of each row as if the model had not seen it.",
  oob: "The out-of-bag loss scores each row with the trees that never saw it.",
};

/** The note under the charts: what was averaged, and what the current choices mean. */
function remarks({data, sweep, charges, classes, regression}, family) {
  const needed = (name) => charges[name] || [data.dataset, sweep.labels, sweep.kind].includes(name);
  // The probabilities of a leaf sum to 1, so one of them is not free.
  const times = classes > 2 ? `, times the ${classes - 1} free probabilities in each leaf` : "";
  const runs = `Averages over ${sweep.seeds} ${sweep.seeds === 1 ? "run" : "runs"}`, rows = data.n.toLocaleString("en-US");
  // Every month of a time series is forecast, so only the training scores use all of them at once.
  const criteria = ["aic", "loo", "oob"].some((name) => charges[name]) ? " and the coloured lines" : "";
  return [
    "expanding" in data.splits
      ? `${runs} of ${rows} months. The training scores${criteria} come from one fit to all of them.`
      : `${runs}, ${rows} training rows.`,
    "α and β are fitted to the forecasts that are scored.",
    ...Object.keys(EXPLAIN).filter(needed).map((name) => EXPLAIN[name]),
    classes > 2 ? `With ${classes} classes, the Brier score is the sum of ${classes} squared errors, and every class has an α of its own.` : "",
    family === "mle" && !regression ? "Where the training loss can reach 0, a penalty of 0.0001 keeps the weights finite." : "",
    family === "forest" ? `For a forest, d is the average number of leaves of a tree${times}.` : "",
    "The condition number says how strongly a fit without a penalty can magnify noise.",
    data.smoke ? "Smoke run: toy sizes, not results." : "",
  ]
    .filter(Boolean)
    .join(" ");
}

/** What the coloured lines and the triangles stand for, if the model has any. */
function notes(charges) {
  const names = Object.keys(CHARGES).filter((name) => charges[name]);
  if (names.length > 1) return ["in colour: information criteria", "triangles: the size each criterion picks"];
  if (!names.length) return ["", ""];
  const name = names[0] === "oob" ? "out-of-bag loss" : CHARGES[names[0]].name;
  return [`in colour: ${name}`, `triangle: the size ${name} picks`];
}

function lossChart(Plot, view, width) {
  const {p, held, best, charges, regression} = view;
  const key = regression ? "log_score" : "log_loss";
  const domain = lossRange(view, key);
  const lines = [
    ...scored(view, key),
    // On top, because a good criterion runs along the line it estimates.
    ...Object.entries(CHARGES)
      .filter(([name]) => charges[name])
      .map(([name, {name: label, color}]) => ({name: label, values: charges[name], color})),
  ];
  if (best[key]) lines.unshift({name: "Best possible", values: best[key], reference: true});
  const y = {type: regression ? "linear" : "log", domain};
  return linesOverP(Plot, {p, lines, y, width, height: 232, marks: turns(view)});
}

function secondChart(Plot, view, width) {
  const {p, held, best, charges, regression} = view;
  const key = regression ? "rmse" : "brier";
  const seen = [...held[key], ...(best[key] ?? [])].filter(finite);
  const high = Math.max(...seen);
  const domain = [0, 1.08 * (view.split === "train" ? high : Math.min(high, 4 * Math.min(...seen)))];
  const picks = Object.entries(CHARGES)
    .filter(([name]) => charges[name])
    .map(([name, {name: label, color}]) => ({name: label, color, p: pick(p, charges[name])}));
  const lines = scored(view, key);
  if (best[key]) lines.unshift({name: "Best possible", values: best[key], reference: true});
  return linesOverP(Plot, {p, lines, y: {domain}, width, height: 232, picks});
}

function slopeChart(Plot, view, width) {
  const {p, held} = view;
  const seen = [...held.beta, ...held.alpha].filter(finite);
  // A little room, so that no line runs along the frame.
  const domain = [
    Math.max(-2, Math.min(-0.25, 1.08 * Math.min(...seen))),
    Math.min(4, Math.max(1.25, 1.04 * Math.max(...seen))),
  ];
  return linesOverP(Plot, {
    p,
    lines: [
      {name: "α", values: held.alpha, color: "var(--w-c3)"},
      {name: "β", values: held.beta, color: "var(--w-c5)", wide: true},
    ],
    rules: [{v: 0}, {v: 1}],
    y: {domain},
    width,
    height: 204,
    right: 24,
  });
}

function reliabilityChart(Plot, view, index, width) {
  const scale = view.data.curve_scale;
  const read = (curve) =>
    Array.from({length: curve.length / 3}, (_, i) => ({
      f: curve[3 * i] / scale,
      y: curve[3 * i + 1] / scale,
      share: curve[3 * i + 2] / 1000,
    }));
  let domain = [0, 1];
  if (view.regression) {
    const all = view.held.curve.flatMap(read).flatMap((d) => [d.f, d.y]).sort((a, b) => a - b);
    const at = (q) => all[Math.floor(q * (all.length - 1))];
    const middle = (at(0.05) + at(0.95)) / 2, half = Math.max(0.6 * (at(0.95) - at(0.05)), 1e-6);
    domain = [middle - half, middle + half];
  }
  const labels = view.regression
    ? ["mean forecast", "mean outcome"]
    : view.classes > 2
      ? ["confidence", "accuracy"]
      : ["forecast", "share of yes"];
  return reliability(Plot, {bins: read(view.held.curve[index]), domain, labels, width});
}

function splitChart(Plot, view, index, width) {
  const {held, regression} = view, scores = regression ? held.mse : held.brier;
  const at = (name) => held[name][index] ?? 0;
  const sizes = scores.map((v, i) => Math.max(v ?? 0, held.uncertainty[i] ?? 0));
  const most = regression ? Math.min(Math.max(...sizes), 3 * Math.max(...held.uncertainty)) : Math.max(...sizes);
  return split(Plot, {
    uncertainty: at("uncertainty"),
    // The leftover inside the bins is part of the resolution as a reader would count it.
    resolution: at("resolution") - at("within"),
    score: scores[index],
    total: regression ? "= Mean square" : "= Brier score",
    most,
    width,
  });
}

function table(view) {
  const {p, held, charges, regression} = view;
  const columns = [
    ["p", p.map((v) => v.toLocaleString("en-US"))],
    ["real", view.sweep.real],
    ["noise", view.sweep.noise],
    ["log loss", regression ? held.log_score : held.log_loss],
    regression ? ["RMSE", held.rmse] : ["Brier", held.brier],
    ...(regression ? [["R²", held.r2]] : [["accuracy", held.accuracy], ["AUC", held.auc]]),
    ["α", held.alpha],
    ["β", held.beta],
    ...Object.entries(CHARGES).filter(([k]) => charges[k]).map(([k, c]) => [c.name, charges[k]]),
  ];
  const head = element("tr", {}, ...columns.map(([name]) => element("th", {}, name)));
  const rows = p.map((_, i) =>
    element(
      "tr",
      {},
      ...columns.map(([name, values]) =>
        element("td", {}, typeof values[i] === "string" ? values[i] : ["real", "noise"].includes(name) ? String(values[i]) : show(values[i])),
      ),
    ),
  );
  return element(
    "details",
    {class: "fs-table"},
    element("summary", {}, "The same numbers as a table"),
    element("div", {class: "fs-scroll"}, element("table", {}, element("thead", {}, head), element("tbody", {}, ...rows))),
  );
}

/** The distance from the training loss, and the words that say which way it goes. */
export function gapWords(loss, learned) {
  if (!finite(loss) || !finite(learned)) return ["none", "gap to the training loss"];
  const gap = show(Math.abs(loss - learned));
  const way = Number(gap) === 0 ? "away from" : loss < learned ? "less than" : "more than";
  return [gap, `${way} the training loss, ${show(learned)}`];
}

/** Build the widget. `start` may set dataset, family, split, path, variant and p. */
export function explorer({Plot, files, start = {}, title = "Scores as features are added"}) {
  const names = Object.keys(files);
  const state = {
    dataset: names[0],
    family: "mle",
    split: null,
    path: "noise",
    variant: null,
    p: null,
    ...start,
  };
  const cache = {};
  const controls = element("div", {class: "fs-controls fs-selects"});
  const slider = element("input", {type: "range", min: 0, step: 1, "aria-label": "Number of features p"});
  const reading = element("span", {class: "widget-control-value"});
  const scrub = element(
    "div",
    {class: "widget-control fs-scrub"},
    element("div", {class: "widget-control-head"}, element("span", {}, "Features p"), reading),
    slider,
  );
  const paths = element("div", {class: "fs-paths"});
  const charts = element("div", {class: "fs-charts", "aria-live": "off"});
  const badge = element("span", {class: "widget-badge"}, "interactive");
  const root = element(
    "div",
    {class: "widget-container fs-explorer"},
    element("div", {class: "widget-header"}, element("span", {class: "widget-title"}, title), badge),
    controls,
    element("div", {class: "fs-controls"}, paths, scrub),
    charts,
  );
  let view = null, live = null, drawnAt = 0;

  /** Keep the reader's choices where they exist in this data set, and fill in the rest. */
  function settle(data) {
    // Begin with the test rows, or with the first split of a time series, which has none.
    const splits = Object.keys(data.splits);
    const first = splits.includes("test") ? "test" : splits.find((s) => s !== "train");
    if (!splits.includes(state.split)) state.split = first;
    const paths = Object.keys(PATHS).filter((path) => data.sweeps.some((s) => s.path === path));
    if (!paths.includes(state.path)) state.path = paths[0];
    const sweeps = data.sweeps.filter((s) => s.path === state.path).sort((a, b) => place(a) - place(b));
    const options = Object.fromEntries(sweeps.map((s) => [variant(s), variant(s)]));
    if (!(state.variant in options)) state.variant = Object.keys(options)[0];
    const sweep = sweeps.find((s) => variant(s) === state.variant);
    if (!(state.family in sweep.families)) state.family = Object.keys(sweep.families)[0];
    const family = sweep.families[state.family];
    view = {
      data,
      sweep,
      p: sweep.p,
      best: sweep.best,
      charges: family.charges,
      perfect: family.perfect,
      split: state.split,
      held: family.splits[state.split],
      inside: family.splits.train,
      regression: data.task === "regression",
      classes: data.classes,
      paths,
      options,
    };
  }

  function drawControls() {
    const focused = root.contains(document.activeElement) ? document.activeElement.getAttribute("aria-label") : null;
    const {data, sweep, options} = view;
    const datasets = Object.fromEntries(names.map((n) => [n, cache[n]?.title ?? TITLES[n] ?? n]));
    const families = Object.fromEntries(Object.keys(sweep.families).map((f) => [f, FAMILIES[f][+view.regression]]));
    const set = (key) => (value) => {
      state[key] = value;
      refresh();
    };
    const row = [];
    if (names.length > 1) row.push(select("Data set", datasets, state.dataset, set("dataset")));
    row.push(
      select("Model", families, state.family, set("family")),
      select("Scored on", data.splits, state.split, set("split")),
    );
    if (Object.keys(options).length > 1) {
      const what = state.path === "signal" ? "Order of the features" : "Noise features";
      row.push(select(what, options, state.variant, set("variant")));
    }
    controls.replaceChildren(...row);
    const growths = Object.fromEntries(view.paths.map((path) => [path, PATHS[path]]));
    paths.replaceChildren(toggle("Features that enter", growths, state.path, set("path")));
    if (focused) root.querySelector(`[aria-label="${focused}"]`)?.focus();
  }

  function redraw() {
    const {p, regression, sweep, charges} = view;
    const {full, wide} = room(charts);
    drawnAt = full;
    const half = wide ? Math.floor((full - 16) / 2) : full;
    const third = wide ? Math.floor((full - 32) / 3) : full;
    const loss = lossChart(Plot, view, half), second = secondChart(Plot, view, half);
    const slope = slopeChart(Plot, view, third);
    const [colours, triangles] = notes(charges);
    const away = view.held.alpha.filter(finite).every((v) => v < -2 || v > 4); // as in slopeChart
    const spots = {reliability: element("div"), split: element("div")};
    const tiles = element("div", {class: "widget-stats fs-tiles"});
    charts.replaceChildren(
      element(
        "div",
        {class: "fs-row fs-two"},
        panel(
          regression ? "Log loss of a normal forecast" : "Log loss",
          ["nats per row", colours].filter(Boolean).join("; "),
          loss,
          "loss",
        ),
        panel(regression ? "Root mean squared error" : "Brier score", triangles, second, "second"),
      ),
      element(
        "div",
        {class: "fs-row fs-three"},
        panel("Reliability", "dashed line: calibrated", spots.reliability, "reliability"),
        panel("Recalibration", away ? "calibrated: β = 1; α is off the scale" : "calibrated: α = 0, β = 1", slope, "slope"),
        panel(regression ? "Squared error, split" : "Brier score, split", "resolution lowers it", spots.split, "split"),
      ),
      tiles,
      element("p", {class: "widget-note"}, remarks(view, state.family)),
      table(view),
    );
    live = (index) => {
      for (const chart of [loss, second, slope]) chart.moveTo(p[index]);
      spots.reliability.replaceChildren(reliabilityChart(Plot, view, index, third));
      spots.split.replaceChildren(splitChart(Plot, view, index, third));
      const {held, inside} = view, key = regression ? "log_score" : "log_loss";
      reading.textContent =
        `${p[index].toLocaleString("en-US")} ` +
        `(${sweep.real[index].toLocaleString("en-US")} real, ${sweep.noise[index].toLocaleString("en-US")} noise)`;
      slider.setAttribute("aria-valuetext", reading.textContent);
      tiles.replaceChildren(
        ...(regression
          ? [tile(show(held.rmse[index]), "RMSE"), tile(show(held.r2[index]), "R²")]
          : [
              tile(show(held.log_loss[index]), "log loss"),
              tile(show(held.accuracy[index]), "accuracy"),
              tile(show(held.auc[index]), "AUC"),
            ]),
        ...(view.split !== "train"
          ? [tile(...gapWords(held[key][index], inside[key][index]))]
          : regression
            ? [tile(show(held[key][index]), "log loss")]
            : []),
        tile(show(held.alpha[index]), view.classes > 2 ? "α, typical size" : "α"),
        tile(show(held.beta[index]), "β"),
        ...(charges.d ? [tile(show(charges.d[index]), "effective parameters d")] : []),
        tile(show(sweep.condition[index]), "condition number"),
      );
    };
    slider.max = p.length - 1;
    slider.value = nearest(p, state.p ?? p[Math.floor(p.length / 2)]);
    live(+slider.value);
  }

  async function refresh() {
    root.setAttribute("aria-busy", "true");
    charts.style.opacity = view ? 0.5 : 1;
    const wanted = state.dataset;
    cache[wanted] ??= await files[wanted].json();
    if (wanted !== state.dataset) return; // the reader has moved on meanwhile
    settle(cache[wanted]);
    drawControls();
    redraw();
    charts.style.opacity = 1;
    root.setAttribute("aria-busy", "false");
  }

  slider.addEventListener("input", () => {
    state.p = view.p[+slider.value];
    live(+slider.value);
  });
  new ResizeObserver(() => {
    if (view && charts.clientWidth && Math.abs(charts.clientWidth - drawnAt) > 4) redraw();
  }).observe(root);
  refresh();
  return root;
}

const TITLES = {
  "synth-logit": "Synthetic, yes or no",
  "synth-linear": "Synthetic, a number",
  "synth-rbf": "Synthetic, curved",
  mnist: "MNIST digits",
  fashion: "Fashion-MNIST",
  adult: "Adult income",
  housing: "House prices",
  "ff-direction": "Market up or down",
  "ff-forecast": "Market, next month",
  "ff-annual": "Market, next year",
  "ff-explain": "Industry, same month",
};

function nearest(p, value) {
  let best = 0;
  p.forEach((v, i) => {
    if (Math.abs(Math.log(v / value)) < Math.abs(Math.log(p[best] / value))) best = i;
  });
  return best;
}
