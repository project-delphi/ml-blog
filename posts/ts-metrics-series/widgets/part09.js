// Part 9: one number for many series. Choose a set of series, the error of each
// series and the rule that turns them into one number, and see which method comes
// first, and in how many of 1,000 bootstrap samples of the series it still does.
//
// The file holds each method's mean absolute error on each series, and each series'
// scale. The rules, the bootstrap and the share of the largest series are computed in
// the page, by the functions that tests/test_widgets.py compares with aggregate.py.

import {aggregate, bootstrap, topShare} from "./metrics.js";
import {COLORS, INK, MUTED, element, frame, keepDrawn, panel, percent, quiet, read, room, show, tick, tile, toggle} from "./parts.js";

const RULES = {mean: "Mean", median: "Median", gmean: "Geometric mean", rank: "Mean rank", best: "Series won"};
const ERRORS = {mae: "MAE", scaled: "Scaled MAE"};
// The same names inside a sentence.
const INLINE = {mae: "MAE", scaled: "scaled MAE"};

/**
 * The table a rule is applied to: a row per series, a column per method.
 * A missing error is null in the file. It stays missing when scaled: null / 2 is 0
 * in JavaScript, and a 0 would win every rank.
 */
export function errorsOf(set, error) {
  if (error !== "scaled") return set.mae;
  return set.mae.map((row, i) => row.map((v) => (v === null || set.scale[i] === null ? NaN : v / set.scale[i])));
}

/** Four digits that matter: two methods a rule cannot separate should look it. */
export function fine(value, rule) {
  if (rule === "best") return percent(value, 1);
  const size = Math.abs(value);
  return show(value, size >= 1000 ? 0 : size >= 100 ? 1 : size >= 10 ? 2 : size >= 1 ? 3 : 4);
}

/** What the rule computes, in words, for a heading. */
export function named(rule, error) {
  if (rule === "gmean") return "Geometric mean of the ratio to the naive";
  if (rule === "rank") return "Mean rank among the methods";
  if (rule === "best") return "Share of the series won";
  return `${RULES[rule]} ${INLINE[error]} over the series`;
}

export async function manySeries({Plot, file, start = {}}) {
  const data = await read(file);
  const state = {set: Object.keys(data.sets)[0], error: "mae", rule: "mean", ...start};

  // A verdict depends only on the three choices, and the bootstrap takes a moment.
  const kept = new Map();
  function verdict() {
    const name = `${state.set}/${state.error}/${state.rule}`;
    if (!kept.has(name)) {
      const set = data.sets[state.set];
      const table = errorsOf(set, state.error);
      const now = aggregate(table, state.rule, 0);
      const leader = aggregate(table, "mean", 0).order[0];
      kept.set(name, {
        ...now,
        ...bootstrap(table, state.rule, 0, data.draws, data.seed),
        leader,
        top: topShare(table.map((row) => row[leader]), data.top),
      });
    }
    return kept.get(name);
  }

  const redraw = (key) => (value) => {
    state[key] = value;
    draw();
  };
  const controls = {
    set: toggle("Series", Object.fromEntries(Object.entries(data.sets).map(([key, set]) => [key, set.label])), state.set, redraw("set")),
    error: toggle("Error of a series", ERRORS, state.error, redraw("error")),
    rule: toggle("Rule over the series", RULES, state.rule, redraw("rule")),
  };
  const tiles = {
    first: tile("Comes first", "first"),
    sure: tile("Stays first", "sure"),
    next: tile("Second", "next"),
    top: tile("", "top"),
  };
  const chart = panel("", "", "verdict");
  const table = element("table", {class: "tsm-table", "data-table": "verdict"});
  const root = frame({
    name: "many-series",
    title: "Which method comes first, and how surely",
    controls: Object.values(controls),
    tiles: Object.values(tiles),
    body: [chart, table],
    note: "Each series keeps its last values for the test, and each method forecasts them once. A bootstrap sample takes as many series as the set has, with repeats.",
  });

  function draw() {
    const set = data.sets[state.set];
    const v = verdict();
    const label = (j) => set.labels[set.methods[j]];
    const [winner, second] = v.order;
    const direction = v.higher ? "higher is better" : "lower is better";

    tiles.first.set(label(winner), `${fine(v.values[winner], state.rule)}, ${direction}`);
    tiles.sure.set(percent(v.first[winner], 1), `of ${data.draws.toLocaleString("en-US")} bootstrap samples of the ${v.used} series`);
    tiles.next.set(label(second), `${fine(v.values[second], state.rule)}; first in ${percent(v.first[second], 1)} of samples`);
    tiles.top.set(percent(v.top), `of the summed ${INLINE[state.error]} of ${label(v.leader)}`, `${data.top} largest series`);

    const {full} = room(root);
    const rows = set.methods.map((key, j) => ({method: set.labels[key], value: v.values[j], low: v.low[j], high: v.high[j], won: j === winner}));
    const heading = named(state.rule, state.error);
    chart.node.querySelector("strong").textContent = `${set.label}: ${heading[0].toLowerCase()}${heading.slice(1)}`;
    chart.note(`${v.used} series, ${direction}. Dot: this set. Line: where 90% of the bootstrap samples fall.`);
    chart.spot.replaceChildren(
      Plot.plot({
        width: full,
        height: 64 + 34 * rows.length,
        marginLeft: 118,
        marginRight: 24,
        marginTop: 10,
        marginBottom: 30,
        style: quiet,
        x: {grid: true, ticks: 6, label: null, tickFormat: state.rule === "best" ? (d) => percent(d) : tick, nice: true},
        y: {domain: rows.map((d) => d.method), label: null, tickSize: 0, padding: 0.5},
        marks: [
          Plot.ruleY(rows, {y: "method", x1: "low", x2: "high", stroke: (d) => (d.won ? COLORS[0] : MUTED), strokeWidth: 3, strokeLinecap: "round"}),
          Plot.dot(rows, {y: "method", x: "value", r: 5, fill: (d) => (d.won ? COLORS[0] : INK), stroke: "var(--w-surface)", strokeWidth: 1.5}),
        ],
      }),
    );

    table.replaceChildren(
      element("thead", {}, element("tr", {}, element("th", {}, "Method"), element("th", {}, named(state.rule, state.error)), element("th", {}, "First in samples"))),
      element(
        "tbody",
        {},
        ...v.order.map((j, place) =>
          element(
            "tr",
            {},
            element("td", {class: place === 0 ? "tsm-win" : null}, label(j)),
            element("td", {class: place === 0 ? "tsm-win" : null}, fine(v.values[j], state.rule)),
            element("td", {class: v.first[j] === 0 ? "tsm-miss" : null}, percent(v.first[j], 1)),
          ),
        ),
      ),
    );
  }

  keepDrawn(root, draw);
  return root;
}
