// Part 7: what the errors still hold. Choose a forecast and a step ahead, and read
// the autocorrelations of its errors. Choose how many lags the test takes in.
//
// The file holds, for each forecast and step, the number of errors and their
// autocorrelations at lags 1 to 72. The band, the test and the count of
// independent errors are computed in the page.
//
// Errors h hours ahead share hours up to lag h - 1, whatever the forecast. So at
// h > 1 the band starts at lag h and is wider, and the bars below lag h are
// drawn apart: they are the overlap, not a fault.

import {chiSquareTail} from "./metrics.js";
import {COLORS, INK, MUTED, element, frame, keepDrawn, panel, percent, quiet, read, room, show, slider, tick, tile, toggle} from "./parts.js";

/** Half the width of the band that holds 95% of a white noise's autocorrelations. */
export const band = (n) => 1.959963984540054 / Math.sqrt(n);

/**
 * Half the width of the band for errors h steps ahead, from lag h on. A series
 * correlated up to lag h - 1 and not beyond has autocorrelations past it with
 * variance (1 + 2 (r[1]^2 + ... + r[h-1]^2)) / n (Bartlett, 1946).
 */
export function wideBand(r, n, h) {
  let total = 0;
  for (let j = 1; j < h; j++) total += r[j - 1] ** 2;
  return band(n) * Math.sqrt(1 + 2 * total);
}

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

/** The largest autocorrelation, by size, from lag first to lag m. Null if there is none. */
export function largest(r, m, first = 1) {
  if (first > m) return null;
  let at = first - 1;
  for (let k = first; k < m; k++) if (Math.abs(r[k]) > Math.abs(r[at])) at = k;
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
    note: "Jena's temperature, forecast from every hour. The made-up series is as long, and its true model is known. Between the dashed lines: where 95% of the bars fall when nothing is left. Several hours ahead, the band starts at the first lag with no shared hours, and is wider.",
  });

  function draw() {
    const {n, acf: r} = data.by[state.forecast][state.step];
    const [m, h, edge] = [state.lags, +state.step, wideBand(r, n, +state.step)];
    const test = ljungBox(r, n, m);
    const isOut = (k) => Math.abs(r[k - 1]) > edge;
    // The lags that can be judged: those in the test at which no hour is shared.
    const judged = Array.from({length: Math.max(0, m - h + 1)}, (_, i) => h + i);
    const top = largest(r, m, h);

    tiles.p.set(
      test.p < 0.001 ? "< 0.001" : show(test.p, 3),
      h === 1 ? `Q = ${show(test.q)} on ${m} lag${m === 1 ? "" : "s"}` : "not valid here: the forecasts overlap",
    );
    tiles.outside.set(
      judged.length ? `${judged.filter(isOut).length} of ${judged.length}` : "–",
      judged.length ? `${h === 1 ? "" : `from lag ${h} on; `}nothing left: about ${show(0.05 * judged.length, 1)}` : `the test stops before lag ${h}`,
    );
    tiles.largest.set(top ? show(top.r, 2) : "–", top ? `lag ${top.lag}: ${percent(top.r ** 2, 1)} of the squared error` : `the test stops before lag ${h}`);
    // Errors that offset each other make the mean steadier than independent ones would.
    const counts = worth(r, n, m);
    const all = n.toLocaleString("en-US");
    tiles.worth.set(`${show(counts, 0)} errors`, counts > n ? `more than the ${all}: errors offset each other` : `of ${all}`);

    const {full} = room(root);
    // At least 0.1 each way, so that small bars look small, and no empty half
    // under a set of bars that are all positive.
    const high = 1.1 * Math.max(0.1, 1.2 * edge, ...r);
    const low = -1.1 * Math.max(0.1, 1.2 * edge, ...r.map((value) => -value));
    const bars = r.map((value, i) => ({lag: i + 1, value}));
    const fill = (d) => (d.lag > m ? MUTED : d.lag < h ? COLORS[2] : isOut(d.lag) ? COLORS[1] : COLORS[0]);
    chart.node.querySelector("strong").textContent = `${data.labels[state.forecast]}, ${h} hour${h === 1 ? "" : "s"} ahead`;
    chart.note(
      `Autocorrelation of ${all} errors at each lag. Shaded: the lags in the test. Orange: outside the band.` +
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
        y: {domain: [low, high], ticks: 5, grid: true, label: null, tickFormat: tick},
        marks: [
          Plot.rect([0], {x1: 0.5, x2: m + 0.5, y1: low, y2: high, fill: INK, fillOpacity: 0.07}),
          Plot.rect(bars, {x1: (d) => d.lag - 0.36, x2: (d) => d.lag + 0.36, y1: 0, y2: "value", fill, fillOpacity: (d) => (d.lag > m ? 0.45 : 1)}),
          Plot.ruleY([-edge, edge], {x1: h - 0.5, x2: data.lags + 0.5, stroke: INK, strokeDasharray: "4 3", strokeWidth: 1}),
          Plot.ruleY([0], {stroke: MUTED}),
        ],
      }),
    );
  }

  keepDrawn(root, draw);
  return root;
}
