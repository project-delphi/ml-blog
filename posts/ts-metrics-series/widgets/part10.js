// Part 10: which metric notices which fault. Choose a fault, its size and the part
// of the test that is scored, and see how often each metric raises an alarm.
//
// The file holds the shares. For every fault, size and part of the test: on what
// share of 20,000 made-up series each metric scored the damaged forecast worse
// than 95% of the clean ones. The page only looks them up and sums them up.

import {COLORS, INK, MUTED, frame, keepDrawn, panel, percent, quiet, read, room, slider, tile, toggle} from "./parts.js";

/** Below this share a metric counts as silent: a clean forecast gets 5%. */
export const SILENT = 0.1;

/** The index of the metric that rings most often. The first one wins a tie. */
export function loudest(power) {
  let at = 0;
  for (let i = 1; i < power.length; i++) if (power[i] > power[at]) at = i;
  return at;
}

/** The indices of the metrics that stay silent. */
export const silent = (power) => power.map((_, i) => i).filter((i) => power[i] < SILENT);

/** Names in a row: "MAE, RMSE and CRPS". */
export function listed(names) {
  if (names.length < 2) return names.join("");
  return `${names.slice(0, -1).join(", ")} and ${names[names.length - 1]}`;
}

export async function alarms({Plot, file, start = {}}) {
  const data = await read(file);
  const first = Object.keys(data.faults)[0];
  const state = {fault: first, regime: Object.keys(data.regimes)[0], size: data.faults[first].shown, ...start};
  const names = data.metrics.map((key) => data.metric_labels[key]);

  const controls = {
    fault: toggle("Fault", Object.fromEntries(Object.entries(data.faults).map(([key, fault]) => [key, fault.label])), state.fault, (key) => {
      // Each fault has its own sizes: start at the one the tables of the page use.
      state.fault = key;
      state.size = data.faults[key].shown;
      controls.size.set(state.size);
      draw();
    }),
    regime: toggle("Scored on", Object.fromEntries(Object.entries(data.regimes).map(([key, regime]) => [key, regime.label])), state.regime, (key) => {
      state.regime = key;
      draw();
    }),
    size: slider(
      "Size of the fault",
      {min: 0, max: data.faults[first].sizes.length - 1, step: 1, value: state.size, format: (i) => data.faults[state.fault].sizes[i]},
      (value) => {
        state.size = value;
        draw();
      },
    ),
  };
  const tiles = {
    loudest: tile("Loudest alarm", "loudest"),
    silent: tile("Silent metrics", "silent"),
    coverage: tile(`Coverage of the ${percent(data.level)} interval`, "coverage"),
    scored: tile("Forecasts scored", "scored"),
  };
  const chart = panel("", "", "alarms");
  const root = frame({
    name: "alarms",
    title: "Which metric notices the fault",
    controls: Object.values(controls),
    tiles: Object.values(tiles),
    body: [chart],
    note: "A made-up series of 720 hourly forecasts: calm hours, a jump that was announced, and a loud last third. The clean forecast is the generator's own, and each fault is planted in a copy of it.",
  });

  function draw() {
    const fault = data.faults[state.fault];
    const regime = data.regimes[state.regime];
    const power = fault.power[state.regime][state.size];
    const top = loudest(power);
    const quiet_ones = silent(power);
    const runs = data.runs.toLocaleString("en-US");

    tiles.loudest.set(names[top], `on ${percent(power[top])} of the series`);
    tiles.silent.set(`${quiet_ones.length} of ${power.length}`, quiet_ones.length ? listed(quiet_ones.map((i) => names[i])) : "every metric rings on 10% or more");
    tiles.coverage.set(percent(fault.coverage[state.regime][state.size], 1), `promised: ${percent(data.level)}`);
    tiles.scored.set(regime.n.toLocaleString("en-US"), regime.label.toLowerCase());

    const {full} = room(root);
    const rows = names.map((name, i) => ({name, share: power[i], still: power[i] < SILENT}));
    chart.node.querySelector("strong").textContent = `${fault.label}: ${fault.sizes[state.size]}`;
    chart.note(
      `Share of ${runs} series on which the metric scores the damaged forecast worse than 95% of clean ones. Dashed: the ${percent(data.alarm)} that a clean forecast gets.` +
        (regime.n < 100 ? ` Over ${regime.n} forecasts coverage takes few values, so its share is rough.` : ""),
    );
    chart.spot.replaceChildren(
      Plot.plot({
        width: full,
        height: 40 + 30 * rows.length,
        marginLeft: 104,
        marginRight: 46,
        marginTop: 8,
        marginBottom: 36,
        style: quiet,
        x: {domain: [0, 1], ticks: [0, 0.25, 0.5, 0.75, 1], tickFormat: (d) => percent(d), grid: true, label: "share of the series that raise the alarm", labelAnchor: "center", labelArrow: "none"},
        y: {domain: rows.map((d) => d.name), label: null, tickSize: 0, padding: 0.28},
        marks: [
          Plot.barX(rows, {y: "name", x: "share", fill: (d) => (d.still ? MUTED : COLORS[0]), fillOpacity: (d) => (d.still ? 0.55 : 1)}),
          Plot.ruleX([data.alarm], {stroke: INK, strokeDasharray: "4 3", strokeWidth: 1}),
          Plot.text(rows, {y: "name", x: "share", text: (d) => percent(d.share), dx: 6, textAnchor: "start", fill: INK}),
        ],
      }),
    );
  }

  keepDrawn(root, draw);
  return root;
}
