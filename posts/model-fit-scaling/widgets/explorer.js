// The sweep explorer: one widget for all six posts.
//
// An {ojs} cell hands over Observable Plot and the data files, and gets back an element:
//
//   import {explorer} from "./widgets/explorer.js"
//   explorer({Plot, files: {adult: FileAttachment("artifacts/explorer/adult.json")}})
//
// The files are written by `python -m fit_scaling.run_sweeps` and follow
// artifacts/schemas/explorer.schema.json. Every colour is a CSS token of the site's theme,
// so the reader's light or dark choice repaints the charts without a redraw.

const FAMILIES = {
  mle: "Unpenalised GLM",
  ridge: "Ridge GLM",
  bayes: "Bayesian GLM",
  forest: "Random forest",
  boost: "Boosted trees",
  mlp: "Neural network",
};
const PATHS = {signal: "Signal only", noise: "Noise only", interleaved: "Interleaved"};
const CHARGES = {
  aic: {name: "AIC", color: "var(--w-c3)"},
  aicc: {name: "AICc", color: "var(--w-c5)"},
  bic: {name: "BIC", color: "var(--w-c4)"},
  loo: {name: "ELPD (LOO)", color: "var(--w-c6)"},
  oob: {name: "Out of bag", color: "var(--w-c6)"},
};
const INK = "var(--w-ink)", MUTED = "var(--w-muted)", RULE = "var(--w-rule)";
const ORDERS = {
  variance: "pixels by variance",
  random: "pixels in random order",
  pca: "principal components",
  importance: "best features first",
  published: "textbook predictors first",
};
const KINDS = {
  gaussian: "normal noise",
  uniform: "uniform noise",
  permuted: "shuffled copies",
  knockoff: "knockoff copies",
  orthogonal: "noise orthogonal to the real factors",
  walk: "slow-moving noise",
};

/** What tells one sweep from the others with the same path. */
function variant(sweep) {
  const labels = {
    real: "real outcomes",
    twin: "redrawn outcomes, truth known",
    shuffled: "shuffled outcomes",
  }[sweep.labels];
  const columns = sweep.path === "signal" ? ORDERS[sweep.order] : KINDS[sweep.kind];
  return `${columns[0].toUpperCase()}${columns.slice(1)}, ${labels}`;
}

const finite = (v) => v !== null && Number.isFinite(v);

/** Three significant digits, without exponents. */
function show(v) {
  if (!finite(v)) return "none";
  const size = Math.abs(v);
  if (size >= 1000) return Math.round(v).toLocaleString("en-US");
  const digits = size >= 100 ? 0 : size >= 10 ? 1 : size >= 1 ? 2 : 3;
  return v.toFixed(digits).replace("-", "−");
}

/** A number on an axis: no zeros at its end. */
const tick = (v) => (Math.abs(v) >= 1000 ? v.toLocaleString("en-US") : String(+v.toPrecision(3)).replace("-", "−"));

/** Round numbers for a logarithmic axis, the roundest first, none closer than `gap` pixels. */
function roundTicks([low, high], pixels, gap) {
  const place = (v) => (pixels * Math.log(v / low)) / Math.log(high / low);
  const kept = [];
  for (const lead of [1, 2, 5, 3]) {
    for (let power = -4; power < 7; power++) {
      const v = +(lead * 10 ** power).toPrecision(1);
      if (v >= low * 0.999 && v <= high * 1.001 && kept.every((k) => Math.abs(place(k) - place(v)) >= gap)) kept.push(v);
    }
  }
  return kept.sort((a, b) => a - b);
}

/** The size at which a list of values is smallest. */
export function pick(p, values) {
  let best = null;
  values.forEach((v, i) => {
    if (finite(v) && (best === null || v < values[best])) best = i;
  });
  return best === null ? null : p[best];
}

function element(tag, attributes = {}, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(attributes)) {
    if (key.startsWith("on")) node.addEventListener(key.slice(2), value);
    else node.setAttribute(key, value);
  }
  node.append(...children);
  return node;
}

function select(label, options, value, onchange) {
  const menu = element("select", {class: "fs-select", onchange: () => onchange(menu.value)});
  for (const [key, name] of Object.entries(options)) {
    const option = element("option", {value: key}, name);
    option.selected = key === value;
    menu.append(option);
  }
  return element("label", {class: "fs-control"}, element("span", {}, label), menu);
}

function toggle(label, options, value, onchange) {
  const row = element("div", {class: "widget-toggle", role: "group", "aria-label": label});
  for (const [key, name] of Object.entries(options)) {
    const on = key === value;
    row.append(
      element(
        "button",
        {
          type: "button",
          class: "widget-toggle-btn",
          "aria-pressed": String(on),
          "data-value": key,
          onclick: () => onchange(key),
        },
        name,
      ),
    );
  }
  return element("div", {class: "fs-control"}, element("span", {}, label), row);
}

/** Put a chart's title, and a line of text about it, above the chart. */
function panel(title, note, chart, name) {
  return element(
    "figure",
    {class: "fs-panel", "data-panel": name},
    element("figcaption", {}, element("strong", {}, title), element("span", {}, note)),
    chart,
  );
}

const quiet = {background: "transparent", color: MUTED, fontSize: "11px", overflow: "visible"};

/** Lines over p, with a cursor that can move without drawing the chart again. */
function linesOverP(Plot, {p, lines, rules = [], y, width, height, picks = [], perfect = null}) {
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
  const [left, right, top, bottom] = [36, 74, picks.length || perfect ? 26 : 10, 32];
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
      perfect === null ? null : Plot.ruleX([perfect], {stroke: MUTED, strokeWidth: 1, strokeDasharray: "2 3"}),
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
  nameEnds(chart, ends);
  if (perfect !== null) {
    const at = x.apply(perfect), late = at > (left + width - right) / 2;
    write(chart, late ? at - 4 : at + 4, top - 8, "fits every training row", late ? "end" : "start", MUTED);
  }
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
  draw(chart, "text", {x, y, dy: "0.32em", "text-anchor": anchor, fill, "font-size": 11}).textContent = text;
}

/** Above the chart: a triangle for every criterion, at the size it picks, and its name. */
function namePicks(chart, picks, top) {
  const x = chart.scale("x"), groups = new Map();
  for (const pick of picks) groups.set(pick.p, [...(groups.get(pick.p) ?? []), pick]);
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

/** Write the names of the lines at their right ends, pushed apart until none overlap. */
function nameEnds(chart, ends) {
  const x = chart.scale("x"), y = chart.scale("y");
  const labels = ends.map((d) => ({name: d.name, at: y.apply(d.v)})).sort((a, b) => a.at - b.at);
  const step = 12;
  for (let round = 0; round < 60; round++) {
    let moved = false;
    for (let i = 1; i < labels.length; i++) {
      const overlap = step - (labels[i].at - labels[i - 1].at);
      if (overlap > 0.1) {
        labels[i - 1].at -= overlap / 2;
        labels[i].at += overlap / 2;
        moved = true;
      }
    }
    if (!moved) break;
  }
  for (const label of labels) write(chart, Math.max(...x.range) + 7, label.at, label.name);
}

/** The first size at which the model reproduces every training row, if there is one. */
function firstPerfect({p, inside, regression}) {
  const i = regression
    ? inside.r2.findIndex((v) => finite(v) && v > 0.9995)
    : inside.accuracy.findIndex((v) => finite(v) && v > 0.9995);
  return i < 0 ? null : p[i];
}

/** A range that shows the held-out curve whole and cuts what runs away above it. */
function lossRange(held, best, regression) {
  const seen = [...held, ...best].filter(finite);
  const low = Math.min(...seen), high = Math.max(...seen);
  if (regression) return [low - 0.35 * (Math.min(high, low + 2) - low) - 0.1, Math.min(high, low + 2) + 0.1];
  return [low * 0.5, Math.max(low * 2, Math.min(high, low * 16)) * 1.15];
}

function lossChart(Plot, view, width) {
  const {p, held, inside, best, charges, regression} = view;
  const key = regression ? "log_score" : "log_loss";
  const domain = lossRange(held[key], best[key] ?? [], regression);
  const lines = [
    {name: "In-sample", values: inside[key], color: MUTED},
    ...Object.entries(CHARGES)
      .filter(([name]) => charges[name])
      .map(([name, {name: label, color}]) => ({name: label, values: charges[name], color})),
    {name: "Held out", values: held[key], color: INK, wide: true},
  ];
  if (best[key]) lines.unshift({name: "Best possible", values: best[key], reference: true});
  const y = {type: regression ? "linear" : "log", domain};
  return linesOverP(Plot, {p, lines, y, width, height: 232, perfect: firstPerfect(view)});
}

function secondChart(Plot, view, width) {
  const {p, held, inside, best, charges, regression} = view;
  const key = regression ? "rmse" : "brier";
  const seen = [...held[key], ...(best[key] ?? [])].filter(finite);
  const domain = [0, 1.08 * Math.min(Math.max(...seen), 4 * Math.min(...seen))];
  const picks = Object.entries(CHARGES)
    .filter(([name]) => charges[name])
    .map(([name, {name: label, color}]) => ({name: label, color, p: pick(p, charges[name])}));
  const lines = [
    {name: "In-sample", values: inside[key], color: MUTED},
    {name: "Held out", values: held[key], color: INK, wide: true},
  ];
  if (best[key]) lines.unshift({name: "Best possible", values: best[key], reference: true});
  return linesOverP(Plot, {p, lines, y: {domain}, width, height: 232, picks});
}

function slopeChart(Plot, view, width) {
  const {p, held} = view;
  const seen = [...held.beta, ...held.alpha].filter(finite);
  const domain = [Math.max(-2, Math.min(-0.25, ...seen)), Math.min(4, Math.max(1.25, ...seen))];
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
  });
}

function reliabilityChart(Plot, view, index, width) {
  const scale = view.data.curve_scale;
  const bins = view.held.curve[index].map(([f, y, share]) => ({f: f / scale, y: y / scale, share}));
  let domain = [0, 1];
  if (view.regression) {
    const all = view.held.curve.flat().flatMap(([f, y]) => [f / scale, y / scale]);
    const sorted = all.sort((a, b) => a - b);
    const at = (q) => sorted[Math.floor(q * (sorted.length - 1))];
    const middle = (at(0.05) + at(0.95)) / 2, half = Math.max(0.6 * (at(0.95) - at(0.05)), 1e-6);
    domain = [middle - half, middle + half];
  }
  const labels = view.regression
    ? ["mean forecast", "mean outcome"]
    : view.classes > 2
      ? ["confidence in top class", "share right"]
      : ["forecast", "share of yes"];
  return Plot.plot({
    width,
    height: 204,
    marginLeft: 32,
    marginRight: 10,
    marginTop: 22,
    marginBottom: 32,
    style: quiet,
    x: {domain, label: labels[0], labelArrow: "none", ticks: 4, tickFormat: tick},
    y: {domain, label: labels[1], labelArrow: "none", ticks: 4, grid: true, tickFormat: tick},
    marks: [
      Plot.line([[domain[0], domain[0]], [domain[1], domain[1]]], {
        stroke: MUTED,
        strokeWidth: 1.5,
        strokeDasharray: "6 4",
      }),
      Plot.line(bins, {x: "f", y: "y", stroke: "var(--w-c5)", strokeWidth: 2, clip: true}),
      Plot.dot(bins, {
        x: "f",
        y: "y",
        r: (d) => 2.5 + 9 * Math.sqrt(d.share),
        fill: "var(--w-c5)",
        stroke: "var(--w-surface)",
        strokeWidth: 1.5,
        title: (d) => `forecast ${show(d.f)}, happened ${show(d.y)}, ${Math.round(100 * d.share)}% of rows`,
        tip: {fill: "var(--w-surface)", stroke: RULE},
      }),
    ],
    r: {type: "identity"},
  });
}

function splitChart(Plot, view, index, width) {
  const {held, regression} = view;
  const scores = regression ? held.mse : held.brier, score = scores[index];
  const at = (name) => held[name][index] ?? 0;
  const start = at("uncertainty"), sharp = at("resolution");
  // The leftover inside the bins is part of the resolution as a reader would count it.
  const middle = start - sharp + at("within");
  const steps = [
    {name: "Uncertainty", from: 0, to: start, color: MUTED, sign: ""},
    {name: "− Resolution", from: start, to: middle, color: "var(--w-c5)", sign: "−"},
    {name: "+ Reliability", from: middle, to: score, color: "var(--w-c3)", sign: "+"},
    {name: regression ? "= Mean square" : "= Brier score", from: 0, to: score, color: INK, sign: ""},
  ].map((d) => ({...d, size: Math.abs(d.to - d.from), low: Math.min(d.from, d.to), high: Math.max(d.from, d.to)}));
  const sizes = scores.map((v, i) => Math.max(v ?? 0, held.uncertainty[i] ?? 0));
  const top = 1.3 * (regression ? Math.min(Math.max(...sizes), 3 * Math.max(...held.uncertainty)) : Math.max(...sizes));
  return Plot.plot({
    width,
    height: 204,
    marginLeft: 82,
    marginRight: 8,
    marginTop: 10,
    marginBottom: 32,
    style: quiet,
    x: {domain: [0, top], label: null, ticks: 3, grid: true, tickFormat: tick},
    y: {domain: steps.map((d) => d.name), label: null, tickSize: 0, padding: 0.45},
    marks: [
      Plot.barX(steps, {x1: "low", x2: "high", y: "name", fill: "color", rx: 3, clip: true}),
      Plot.text(steps, {
        x: (d) => Math.min(d.high, top * 0.8),
        y: "name",
        text: (d) => d.sign + show(d.size),
        dx: 5,
        textAnchor: "start",
        fill: INK,
        fontSize: 11,
      }),
    ],
  });
}

function tile(value, label) {
  return element(
    "div",
    {class: "widget-stat"},
    element("div", {class: "widget-stat-value"}, value),
    element("div", {class: "widget-stat-label"}, label),
  );
}

function table(view) {
  const {p, held, charges, regression} = view;
  const columns = [
    ["p", p.map((v) => v.toLocaleString("en-US"))],
    ["real", view.sweep.real],
    ["noise", view.sweep.noise],
    regression ? ["log score", held.log_score] : ["log loss", held.log_loss],
    regression ? ["RMSE", held.rmse] : ["Brier", held.brier],
    ["α", held.alpha],
    ["β", held.beta],
    regression ? ["R²", held.r2] : ["AUC", held.auc],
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

/** Build the widget. `start` may set dataset, family, split, path, variant and p. */
export function explorer({Plot, files, start = {}, title = "Sweep explorer"}) {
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
  const controls = element("div", {class: "fs-controls"});
  const slider = element("input", {type: "range", min: 0, step: 1, "aria-label": "Number of features p"});
  const reading = element("span", {class: "widget-control-value"});
  const scrub = element(
    "div",
    {class: "widget-control fs-scrub"},
    element("div", {class: "widget-control-head"}, element("span", {}, "Number of features p"), reading),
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
    const splits = Object.keys(data.splits);
    if (!splits.includes(state.split) || state.split === "train") {
      state.split = splits.includes(state.split) ? state.split : splits.find((s) => s !== "train");
    }
    const paths = Object.keys(PATHS).filter((path) => data.sweeps.some((s) => s.path === path));
    if (!paths.includes(state.path)) state.path = paths[0];
    const sweeps = data.sweeps.filter((s) => s.path === state.path);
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
      held: family.splits[state.split],
      inside: family.splits.train,
      regression: data.task === "regression",
      classes: data.classes,
      paths,
      options,
    };
  }

  function drawControls() {
    const {data, sweep, options} = view;
    const datasets = Object.fromEntries(names.map((n) => [n, cache[n]?.title ?? TITLES[n] ?? n]));
    const families = Object.fromEntries(Object.keys(sweep.families).map((f) => [f, FAMILIES[f]]));
    const set = (key) => (value) => {
      state[key] = value;
      refresh();
    };
    const row = [];
    if (names.length > 1) row.push(select("Data set", datasets, state.dataset, set("dataset")));
    row.push(
      select("Model", families, state.family, set("family")),
      select("Forecasts scored on", data.splits, state.split, set("split")),
    );
    if (Object.keys(options).length > 1) {
      row.push(select("Version", options, state.variant, set("variant")));
    }
    controls.replaceChildren(...row);
    const growths = Object.fromEntries(view.paths.map((path) => [path, PATHS[path]]));
    paths.replaceChildren(toggle("Features that enter", growths, state.path, set("path")));
  }

  function redraw() {
    const {p, regression, sweep, data, charges} = view;
    const full = Math.max(320, charts.clientWidth || 700), wide = full >= 620;
    drawnAt = full;
    const half = wide ? Math.floor((full - 16) / 2) : full;
    const third = wide ? Math.floor((full - 32) / 3) : full;
    const loss = lossChart(Plot, view, half), second = secondChart(Plot, view, half);
    const slope = slopeChart(Plot, view, third);
    const spots = {reliability: element("div"), split: element("div")};
    const tiles = element("div", {class: "widget-stats fs-tiles"});
    charts.replaceChildren(
      element(
        "div",
        {class: "fs-row fs-two"},
        panel(regression ? "Log score" : "Log loss", "nats per row; coloured lines estimate it", loss, "loss"),
        panel(
          regression ? "Root mean squared error" : "Brier score",
          "triangles: the size each criterion picks",
          second,
          "second",
        ),
      ),
      element(
        "div",
        {class: "fs-row fs-three"},
        panel("Reliability", "dashed line: calibrated", spots.reliability, "reliability"),
        panel("Recalibration", "calibrated: α = 0, β = 1", slope, "slope"),
        panel(regression ? "Squared error, split" : "Brier score, split", "resolution lowers it", spots.split, "split"),
      ),
      tiles,
      element(
        "p",
        {class: "widget-note"},
        `Averages over ${sweep.seeds} ${sweep.seeds === 1 ? "run" : "runs"}, ` +
          `${data.n.toLocaleString("en-US")} training rows.` +
          (data.smoke ? " Smoke run: toy sizes, not results." : ""),
      ),
      table(view),
    );
    live = (index) => {
      for (const chart of [loss, second, slope]) chart.moveTo(p[index]);
      spots.reliability.replaceChildren(reliabilityChart(Plot, view, index, third));
      spots.split.replaceChildren(splitChart(Plot, view, index, third));
      const {held, inside} = view, key = regression ? "log_score" : "log_loss";
      const gap = finite(held[key][index]) && finite(inside[key][index]) ? held[key][index] - inside[key][index] : null;
      reading.textContent =
        `${p[index].toLocaleString("en-US")} ` +
        `(${sweep.real[index].toLocaleString("en-US")} real, ${sweep.noise[index].toLocaleString("en-US")} noise)`;
      slider.setAttribute("aria-valuetext", reading.textContent);
      tiles.replaceChildren(
        ...(regression
          ? [tile(show(held.rmse[index]), "RMSE"), tile(show(held.r2[index]), "R²")]
          : [tile(show(held.log_loss[index]), "log loss"), tile(show(held.auc[index]), "AUC")]),
        tile(show(gap), "gap to in-sample"),
        tile(show(held.alpha[index]), "α"),
        tile(show(held.beta[index]), "β"),
        ...(charges.d ? [tile(show(charges.d[index]), "effective parameters")] : []),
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
  adult: "Adult census income",
  housing: "California house prices",
  "ff-direction": "Market up or down",
  "ff-forecast": "Market return, next month",
  "ff-annual": "Market return, next year",
  "ff-explain": "Industry return, same month",
};

function nearest(p, value) {
  let best = 0;
  p.forEach((v, i) => {
    if (Math.abs(Math.log(v / value)) < Math.abs(Math.log(p[best] / value))) best = i;
  });
  return best;
}
