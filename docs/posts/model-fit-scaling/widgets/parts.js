// What the widgets of the series share: small DOM helpers and the two charts that take a
// forecast apart. Colours are CSS tokens of the site's theme.

export const INK = "var(--w-ink)", MUTED = "var(--w-muted)", RULE = "var(--w-rule)";

/** Lay charts side by side where there is room; say whether there is, and how wide the box is. */
export function room(box) {
  const full = Math.max(320, box.clientWidth || 700), wide = full >= 560;
  box.classList.toggle("fs-wide", wide);
  return {full, wide};
}

export const finite = (v) => v !== null && Number.isFinite(v);

/** Three significant digits, without exponents. */
export function show(v) {
  if (!finite(v)) return "none";
  const size = Math.abs(v);
  if (size >= 1000) return Math.round(v).toLocaleString("en-US");
  const digits = size >= 100 ? 0 : size >= 10 ? 1 : size >= 1 ? 2 : 3;
  const text = v.toFixed(digits);
  return +text === 0 ? text.replace("-", "") : text.replace("-", "−");
}

/** A number on an axis: no zeros at its end. */
export const tick = (v) => (Math.abs(v) >= 1000 ? v.toLocaleString("en-US") : String(+v.toPrecision(3)).replace("-", "−"));

/** Round numbers for a logarithmic axis, the roundest first, none closer than `gap` pixels. */
export function roundTicks([low, high], pixels, gap) {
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

export function element(tag, attributes = {}, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(attributes)) {
    if (key.startsWith("on")) node.addEventListener(key.slice(2), value);
    else node.setAttribute(key, value);
  }
  node.append(...children);
  return node;
}

export function select(label, options, value, onchange) {
  const menu = element("select", {class: "fs-select", "aria-label": label, onchange: () => onchange(menu.value)});
  for (const [key, name] of Object.entries(options)) {
    const option = element("option", {value: key}, name);
    option.selected = key === value;
    menu.append(option);
  }
  return element("label", {class: "fs-control"}, element("span", {}, label), menu);
}

export function toggle(label, options, value, onchange) {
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
          "aria-label": name,
          onclick: () => onchange(key),
        },
        name,
      ),
    );
  }
  return element("div", {class: "fs-control"}, element("span", {}, label), row);
}

/** Put a chart's title, and a line of text about it, above the chart. */
export function panel(title, note, chart, name) {
  return element(
    "figure",
    {class: "fs-panel", "data-panel": name},
    element("figcaption", {}, element("strong", {}, title), element("span", {}, note)),
    chart,
  );
}

export function tile(value, label) {
  return element(
    "div",
    {class: "widget-stat"},
    element("div", {class: "widget-stat-value"}, value),
    element("div", {class: "widget-stat-label"}, label),
  );
}

export const quiet = {background: "transparent", color: MUTED, fontSize: "11px", overflow: "visible"};

/** Reliability diagram: mean forecast against what happened, a dot for every bin. */
export function reliability(Plot, {bins, domain, labels, width, height = 204}) {
  // A group outside the frame has no dot: the line runs out of the chart towards it.
  const inside = bins.filter((d) => [d.f, d.y].every((v) => v >= domain[0] && v <= domain[1]));
  return Plot.plot({
    width,
    height,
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
      Plot.dot(inside, {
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

/** A squared score as uncertainty, minus resolution, plus reliability. */
export function split(Plot, {uncertainty, resolution, score, total, most, width, height = 204}) {
  const middle = uncertainty - resolution;
  const steps = [
    {name: "Uncertainty", from: 0, to: uncertainty, color: MUTED, sign: ""},
    {name: "− Resolution", from: uncertainty, to: middle, color: "var(--w-c5)", sign: "−"},
    {name: "+ Reliability", from: middle, to: score, color: "var(--w-c3)", sign: "+"},
    {name: total, from: 0, to: score, color: INK, sign: ""},
  ].map((d) => ({...d, size: Math.abs(d.to - d.from), low: Math.min(d.from, d.to), high: Math.max(d.from, d.to)}));
  const top = 1.3 * most;
  return Plot.plot({
    width,
    height,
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
