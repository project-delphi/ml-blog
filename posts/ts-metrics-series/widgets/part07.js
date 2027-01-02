// Part 7: what the errors still hold. Choose a forecast and a step ahead, and read
// the autocorrelations of its errors. Choose how many lags the test takes in.
//
// The file holds, for each forecast and step, the number of errors and their
// autocorrelations at lags 1 to 72. The band, the test and the count of
// independent errors are computed in the page.

import {chiSquareTail} from "./metrics.js";
import {COLORS, INK, MUTED, element, frame, keepDrawn, panel, percent, quiet, read, room, show, slider, tick, tile, toggle} from "./parts.js";

/** Half the width of the band that holds 95% of a white noise's autocorrelations. */
export const band = (n) => 1.959963984540054 / Math.sqrt(n);

/** Ljung-Box Q and its p-value, from the autocorrelations r[1..m] of n values. */
export function ljungBox(r, n, m) {
  let total = 0;
  for (let k = 1; k <= m; k++) total += r[k - 1] ** 2 / (n - k);
  const q = n * (n + 2) * total;
  return {q, p: chiSquareTail(q, m)};
}

/** How many independent values n autocorrelated ones are worth, for their mean. */
export function worth(r, n, m) {
  let total = 1;
  for (let k = 1; k <= m; k++) total += 2 * (1 - k / (m + 1)) * r[k - 1];
  return n / total;
}

/** The largest autocorrelation, by size, among the first m. */
export function largest(r, m) {
  let at = 0;
  for (let k = 1; k < m; k++) if (Math.abs(r[k]) > Math.abs(r[at])) at = k;
  return {lag: at + 1, r: r[at]};
}

const SHORT = {truth: "True model", naive: "Naive", snaive: "Seasonal naive", short: "Ridge, 2 hours", ridge: "Ridge, 24 hours", sarima: "SARIMA"};

export async function residuals({Plot, file, start = {}}) {
  const data = await read(file);
  const state = {forecast: "truth", step: String(data.steps[0]), lags: 48, ...start};

  const redraw = (key) => (value) => {
    state[key] = value;
    draw();
  };
  const controls = {
    forecast: toggle("Errors of", Object.fromEntries(Object.keys(data.labels).map((k) => [k, SHORT[k] ?? data.labels[k]])), state.forecast, redraw("forecast")),
    step: toggle("Hours ahead", Object.fromEntries(data.steps.map((h) => [String(h), String(h)])), state.step, redraw("step")),
    lags: slider("Lags in the test", {min: 1, max: data.lags, step: 1, value: state.lags}, redraw("lags")),
  };
  const tiles = {
    p: tile("Ljung–Box p-value", "p"),
    outside: tile("Bars outside the band", "outside"),
    largest: tile("Largest bar", "largest"),
    worth: tile("For the mean error, counts as", "worth"),
  };
  const chart = panel("", "", "acf");
  const root = frame({
    name: "residuals",
    title: "What is left in the errors",
    controls: Object.values(controls),
    tiles: Object.values(tiles),
    body: [chart],
    note: "Jena's temperature, forecast from every hour. The made-up series is as long, and its true model is known. Between the dashed lines: where 95% of the bars of pure noise fall.",
  });

  function draw() {
    const {n, acf: r} = data.by[state.forecast][state.step];
    const [m, h, edge] = [state.lags, +state.step, band(n)];
    const test = ljungBox(r, n, m);
    const isOut = (k) => Math.abs(r[k - 1]) > edge;
    const tested = Array.from({length: m}, (_, i) => i + 1);
    const out = tested.filter(isOut).length;
    const past = tested.filter((k) => k >= h);
    const top = largest(r, m);

    tiles.p.set(test.p < 0.001 ? "< 0.001" : show(test.p, 3), `Q = ${show(test.q)} on ${m} lag${m === 1 ? "" : "s"}`);
    tiles.outside.set(
      `${out} of ${m}`,
      h === 1 || !past.length ? `noise alone: about ${show(0.05 * m, 1)}` : `${past.filter(isOut).length} of ${past.length} from lag ${h} on`,
    );
    tiles.largest.set(show(top.r, 2), `lag ${top.lag}: ${percent(top.r ** 2, 1)} of the squared error`);
    tiles.worth.set(`${show(worth(r, n, m), 0)} errors`, `of ${n.toLocaleString("en-US")}`);

    const {full} = room(root);
    const limit = 1.1 * Math.max(0.1, ...r.map(Math.abs));
    const bars = r.map((value, i) => ({lag: i + 1, value}));
    const fill = (d) => (d.lag > m ? MUTED : d.lag < h ? COLORS[2] : isOut(d.lag) ? COLORS[1] : COLORS[0]);
    chart.node.querySelector("strong").textContent = `${data.labels[state.forecast]}, ${h} hour${h === 1 ? "" : "s"} ahead`;
    chart.note(
      `Autocorrelation of ${n.toLocaleString("en-US")} errors at each lag. Shaded: the lags in the test.` +
        (h > 1 ? ` Green: lags below ${h}, where two forecasts share hours.` : ""),
    );
    chart.spot.replaceChildren(
      Plot.plot({
        width: full,
        height: 240,
        marginLeft: 44,
        marginRight: 14,
        marginTop: 12,
        marginBottom: 34,
        style: quiet,
        x: {domain: [0.3, data.lags + 0.7], ticks: [1, 12, 24, 36, 48, 60, 72], label: "lag, in hours", labelAnchor: "center", labelArrow: "none"},
        y: {domain: [-limit, limit], ticks: 5, grid: true, label: null, tickFormat: tick},
        marks: [
          Plot.rect([0], {x1: 0.5, x2: m + 0.5, y1: -limit, y2: limit, fill: INK, fillOpacity: 0.07}),
          Plot.rect(bars, {x1: (d) => d.lag - 0.36, x2: (d) => d.lag + 0.36, y1: 0, y2: "value", fill, fillOpacity: (d) => (d.lag > m ? 0.45 : 1)}),
          Plot.ruleY([-edge, edge], {stroke: INK, strokeDasharray: "4 3", strokeWidth: 1}),
          Plot.ruleY([0], {stroke: MUTED}),
        ],
      }),
    );
  }

  keepDrawn(root, draw);
  return root;
}
