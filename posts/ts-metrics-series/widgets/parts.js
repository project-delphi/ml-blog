// What the widgets of the series share: small DOM helpers, the controls, and the
// look of a chart. An {ojs} cell imports a widget, hands it Observable Plot and a
// file of saved results, and gets an element back:
//
//   import {origins} from "./widgets/part01.js"
//   origins({Plot, file: FileAttachment("artifacts/widgets/part01.json")})
//
// Every colour is a CSS token of the site's theme (--w-*), so the reader's choice of
// light or dark repaints a chart without drawing it again.

export const INK = "var(--w-ink)", MUTED = "var(--w-muted)", RULE = "var(--w-rule)";
export const SURFACE = "var(--w-surface)";
// One colour per role, the same in every widget: the outcome is ink, then the methods.
export const COLORS = ["var(--w-c5)", "var(--w-c3)", "var(--w-c6)", "var(--w-c4)", "var(--w-c2)", "var(--w-c1)"];

export const finite = (v) => v !== null && v !== undefined && Number.isFinite(v);

/** A number for a tile: three significant digits, a true minus sign, no exponent. */
export function show(v, digits) {
  if (!finite(v)) return v === Infinity ? "∞" : "n/a";
  const size = Math.abs(v);
  if (digits === undefined) digits = size >= 100 ? 0 : size >= 10 ? 1 : size >= 1 ? 2 : 3;
  // toFixed rounds a tie away from zero, as report.num does. Thousands get commas.
  const fixed = v.toFixed(digits);
  const [whole, rest] = fixed.split(".");
  const text = whole.replace(/\B(?=(\d{3})+$)/g, ",") + (rest === undefined ? "" : `.${rest}`);
  return (+fixed === 0 ? text.replace("-", "") : text).replace("-", "−");
}

/** A share, 0.12, as a percentage, 12%. */
export const percent = (v, digits = 0) => (finite(v) ? show(100 * v, digits) + "%" : show(v));

/** A number on an axis: no zeros at its end. */
export const tick = (v) =>
  Math.abs(v) >= 1000 ? v.toLocaleString("en-US") : String(+v.toPrecision(3)).replace("-", "−");

export function element(tag, attributes = {}, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(attributes)) {
    if (key.startsWith("on")) node.addEventListener(key.slice(2), value);
    else if (value !== null && value !== undefined) node.setAttribute(key, value);
  }
  node.append(...children.filter((child) => child !== null && child !== undefined));
  return node;
}

/** A row of buttons, one pressed. `set` moves the pressed one without a rebuild. */
export function toggle(label, options, value, onchange) {
  const row = element("div", {class: "widget-toggle", role: "group", "aria-label": label});
  const buttons = {};
  const set = (key) => {
    for (const [name, button] of Object.entries(buttons)) button.setAttribute("aria-pressed", String(name === key));
  };
  for (const [key, name] of Object.entries(options)) {
    buttons[key] = element(
      "button",
      {
        type: "button",
        class: "widget-toggle-btn",
        "data-key": key,
        onclick: () => {
          set(key);
          onchange(key);
        },
      },
      name,
    );
    row.append(buttons[key]);
  }
  set(value);
  const node = element("div", {class: "tsm-control"}, element("span", {}, label), row);
  return {node, set};
}

/** A menu. */
export function select(label, options, value, onchange) {
  const menu = element("select", {class: "tsm-select", "aria-label": label, onchange: () => onchange(menu.value)});
  for (const [key, name] of Object.entries(options)) {
    const option = element("option", {value: key}, name);
    option.selected = key === value;
    menu.append(option);
  }
  const node = element("label", {class: "tsm-control"}, element("span", {}, label), menu);
  return {node, set: (key) => (menu.value = key)};
}

/** A slider with its value written beside its name. */
export function slider(label, {min, max, step = 1, value, format = String}, oninput) {
  const reading = element("span", {class: "widget-control-value"});
  const input = element("input", {type: "range", min, max, step, "aria-label": label});
  const set = (v) => {
    input.value = v;
    reading.textContent = format(+input.value);
  };
  input.addEventListener("input", () => {
    reading.textContent = format(+input.value);
    oninput(+input.value);
  });
  const head = element("div", {class: "widget-control-head"}, element("span", {}, label), reading);
  set(value);
  return {
    node: element("div", {class: "widget-control tsm-slider"}, head, input),
    input,
    set,
    /** Change the ends, and pull the value back between them. Returns the value. */
    range(low, high) {
      input.min = low;
      input.max = high;
      set(Math.min(high, Math.max(low, +input.value)));
      return +input.value;
    },
  };
}

/** A number with its name under it. `set(value, detail)` rewrites it. */
export function tile(label, key) {
  const value = element("div", {class: "widget-stat-value"});
  const name = element("div", {class: "widget-stat-label"}, label);
  const detail = element("div", {class: "tsm-detail"});
  const node = element("div", {class: "widget-stat", "data-tile": key ?? label}, value, name, detail);
  return {
    node,
    set(text, more = "", rename) {
      value.textContent = text;
      detail.textContent = more;
      if (rename !== undefined) name.textContent = rename;
    },
  };
}

/** A chart's title and one line about it, above the chart. */
export function panel(title, note, key) {
  const spot = element("div", {class: "tsm-chart"});
  const caption = element("span", {}, note);
  const node = element(
    "figure",
    {class: "tsm-panel", "data-panel": key},
    element("figcaption", {}, element("strong", {}, title), caption),
    spot,
  );
  return {node, spot, note: (text) => (caption.textContent = text)};
}

/** A row of colour swatches with names: the key to the lines of a chart. */
export function legend(items) {
  return element(
    "div",
    {class: "tsm-legend"},
    ...items.map(({name, color, dashed}) =>
      element(
        "span",
        {class: "tsm-key"},
        element("span", {class: dashed ? "tsm-swatch tsm-dashed" : "tsm-swatch", style: `--swatch: ${color}`}),
        name,
      ),
    ),
  );
}

/** The box around a widget: title, controls, tiles, charts and a closing note. */
export function frame({name, title, controls = [], tiles = [], body = [], note}) {
  return element(
    "div",
    {class: `widget-container tsm-widget tsm-${name}`},
    element(
      "div",
      {class: "widget-header"},
      element("span", {class: "widget-title"}, title),
      element("span", {class: "widget-badge"}, "interactive"),
    ),
    element("div", {class: "tsm-controls"}, ...controls.map((c) => c.node ?? c)),
    tiles.length ? element("div", {class: "widget-stats tsm-tiles"}, ...tiles.map((t) => t.node ?? t)) : null,
    ...body.map((b) => b.node ?? b),
    note ? element("p", {class: "widget-note"}, note) : null,
  );
}

/** Width of a box, and whether two charts fit side by side in it. */
export function room(box) {
  const full = Math.max(320, Math.floor(box.clientWidth) || 700);
  const wide = full >= 600;
  box.classList.toggle("tsm-wide", wide);
  return {full, wide, half: wide ? Math.floor((full - 18) / 2) : full};
}

/** Draw now, and again whenever the box changes its width. */
export function keepDrawn(root, draw) {
  let drawnAt = 0;
  const redraw = () => {
    drawnAt = root.clientWidth;
    draw();
  };
  new ResizeObserver(() => {
    if (root.clientWidth && Math.abs(root.clientWidth - drawnAt) > 4) redraw();
  }).observe(root);
  redraw();
  return redraw;
}

/** The style of every chart: no background, small muted labels. */
export const quiet = {background: "transparent", color: MUTED, fontSize: "11px", overflow: "visible"};

const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

/** Name of the month that is `index` months after the start [year, month]. */
export function monthName([year, month], index) {
  const at = month - 1 + index;
  return `${MONTHS[((at % 12) + 12) % 12]} ${year + Math.floor(at / 12)}`;
}

/** Read the saved results that a FileAttachment (or a plain object) stands for. */
export async function read(file) {
  return typeof file?.json === "function" ? await file.json() : file;
}
