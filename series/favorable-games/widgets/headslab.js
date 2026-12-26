// headslab.js: the drawing of the lab on the page "Count the Heads". The numbers are in
// headskit.js, which check_headslab.mjs checks; this file only shows them. A page mounts the lab in
// an OJS cell:
//
//   import {headsLab} from "../widgets/headslab.js"
//   headsLab()
//
// You stake by a chance of heads that you believe in. A hundred games are tossed with a coin that
// may be another one. The picture follows, toss by toss, how many times your money the learner of
// Part 5.3 holds, and stops a game when that reaches the bar. A switch draws the same games by the
// other rule: the count of heads two standard deviations from the middle.
// It needs the widget kit (window.WK), which every page of the series loads.

import { TOSSES, GAMES, BELIEFS, TRUTHS, BARS, SDS, FLOOR, logLead, sdsOff, games, summary, fmtIn100, fmtLeadOf, fmtTiny } from "./headskit.js";
import { logBinomPmf, coinGrowth } from "./favkit.js";

const W = 720;
const H = 340;
const L = 62;
const R = 18;
const T = 20;
const B = 42;
const FIRST = 1961; // the seed of the games that the page describes

const CSS = `
.fg-heads-caption{font-size:.86rem;color:var(--w-ink);margin:.2rem 0 .3rem}
.fg-heads-buttons{display:flex;flex-wrap:wrap;gap:.5rem;flex:1 1 100%}
.fg-heads-btn{font:inherit;font-size:.9rem;font-weight:600;padding:.4rem 1rem;border-radius:999px;
  border:1px solid var(--w-rule);background:var(--w-surface);color:var(--w-ink);cursor:pointer}
.fg-heads-btn:hover{border-color:var(--w-accent)}
.fg-heads-btn:focus-visible{outline:3px solid var(--w-accent);outline-offset:1px}
.fg-heads-btn[aria-disabled="true"]{opacity:.45;cursor:default}
.fg-heads-tiles{margin:.6rem 0 0}
.fg-heads-yours{font-size:.9rem;color:var(--w-ink);margin:.8rem 0 0;padding:.6rem .8rem;border-left:3px solid var(--w-c2);background:var(--w-paper);font-variant-numeric:tabular-nums}
.fg-heads-yours b{color:var(--w-c2)}
`;
let styled = false;
function style() {
  if (styled) return;
  styled = true;
  const s = document.createElement("style");
  s.textContent = CSS;
  document.head.appendChild(s);
}

const two = (v) => v.toFixed(2);
const times = (bar) => `${bar} times`;
const signed = (v) => (v > 0 ? "+" : v < 0 ? "−" : "") + Math.abs(v).toFixed(4);
// a small chance, as the page writes it: 0.0215, 0.00044
const small = (v) => (v >= 0.01 ? v.toFixed(4) : v >= 0.0001 ? v.toFixed(5) : fmtTiny(v));
// the tosses at which a path gets a point: all of the first 40, then every fourth, and the last one
function grid(last) {
  const out = [];
  for (let n = 0; n <= last; n++) if (n <= 40 || n % 4 === 0 || n === last) out.push(n);
  return out;
}

export function headsLab({ g = 0.6, p = 0.6, bar = 20, view = "lead", toss = 100 } = {}) {
  const WK = window.WK;
  style();
  const frame = WK.frame({
    title: "A hundred games, and the learner beside each of them",
    note: `Each line is one game of ${TOSSES.toLocaleString("en-US")} tosses. The green line is your game. A line ends with a dot at the toss where the rule stops the game. The games are tossed by the coin in truth. What you believe moves only the lines, never the tosses. The numbers called exact are worked out from the chances, and not from these hundred games.`,
  });
  const state = { g, p, bar, view, toss, seed: FIRST };
  const pick = (name, label, options) =>
    WK.toggle({
      label,
      options,
      value: state[name],
      onchange: (v) => {
        state[name] = v;
        draw();
      },
    });
  const gT = pick("g", "You believe that the coin lands heads with chance g", BELIEFS.map((v) => ({ value: v, label: two(v) })));
  const pT = pick("p", "In truth it lands heads with chance p", TRUTHS.map((v) => ({ value: v, label: two(v) })));
  const bT = pick("bar", "Stop when the learner holds", BARS.map((v) => ({ value: v, label: `${times(v)} your money` })));
  const vT = pick("view", "The picture draws", [
    { value: "lead", label: "the learner's money over yours" },
    { value: "sds", label: "the count of heads, in standard deviations" },
  ]);
  const button = (text, onclick) =>
    WK.el("button", {
      type: "button",
      class: "fg-heads-btn",
      text,
      onclick: (ev) => {
        // aria-disabled, and not disabled, so that the keyboard keeps its place
        if (ev.currentTarget.getAttribute("aria-disabled") !== "true") onclick();
      },
    });
  const fresh = button("A hundred new games", () => {
    state.seed += 1;
    draw();
  });
  const first = button("Back to the first games", () => {
    state.seed = FIRST;
    draw();
  });
  const nS = WK.slider({
    label: "Read your game after toss",
    min: 1,
    max: TOSSES,
    step: 1,
    value: state.toss,
    fmt: (v) => v.toLocaleString("en-US"),
    oninput: (v) => {
      state.toss = v;
      draw();
    },
  });
  frame.controls.append(gT.root, pT.root, bT.root, vT.root, WK.el("div", { class: "fg-heads-buttons" }, fresh, first), nS.root);

  const caption = WK.el("p", { class: "fg-heads-caption" });
  const chart = WK.svg(W, H, { "aria-label": "A hundred games, toss by toss, and the tosses at which the rule stops them" });
  const yours = WK.el("p", { class: "fg-heads-yours" });
  frame.body.append(caption, chart);
  const tile = (label) => {
    const s = WK.stat({ label, value: "–", hint: " " });
    return { root: s.root, set: s.set, hint: s.root.querySelector(".widget-note") };
  };
  const shown = {
    learner: tile("Stopped by the learner's test"),
    sd: tile("Stopped by the two-standard-deviation rule"),
    half: tile("Half of all games are stopped by toss"),
    growth: tile("Your growth rate on the coin in truth"),
  };
  frame.body.append(WK.el("div", { class: "widget-stats fg-heads-tiles" }, ...Object.values(shown).map((s) => s.root)), yours);

  const sums = new Map();
  const sumOf = (g, p, bar) => {
    const key = `${g}|${p}|${bar}`;
    if (!sums.has(key)) sums.set(key, summary(g, p, bar));
    return sums.get(key);
  };
  let last = null; // what the hook reads

  function draw() {
    const { g, p, bar, view, toss, seed } = state;
    const all = games(g, p, bar, { seed });
    const sum = sumOf(g, p, bar);
    const byLearner = all.filter((game) => game.byLearner).length;
    const bySd = all.filter((game) => game.bySd).length;
    const stake = 2 * g - 1;
    first.setAttribute("aria-disabled", String(seed === FIRST));

    // the words above the picture
    const right = sum.right;
    const parts = [
      right
        ? `You are right about the coin. So you are the Kelly gambler, and at most ${fmtIn100(sum.bound)} ${fmtIn100(sum.bound) === "1" ? "game" : "games"} in 100 may ever see the learner ${times(bar)} ahead.`
        : `You stake ${Math.round(100 * stake)}% as if the coin landed heads ${Math.round(100 * g)}% of the time, and it lands heads ${Math.round(100 * p)}% of the time.`,
      view === "lead"
        ? `The picture draws the learner's money over yours, on a log scale. The dashed line is the bar, ${times(bar)} your money.`
        : `The picture draws how far the count of heads is from the count that you expect, in standard deviations of the coin that you believe in. The dashed lines are ${SDS} standard deviations above and below.`,
    ];
    caption.textContent = parts.join(" ");

    // the tiles
    shown.learner.set(`${byLearner} of ${GAMES}`);
    shown.learner.hint.textContent = `of these games, within ${TOSSES.toLocaleString("en-US")} tosses. Exact: ${fmtIn100(sum.learnerEnd)} in 100${right ? `, under the ceiling of ${fmtIn100(sum.bound)}` : ""}`;
    shown.sd.set(`${bySd} of ${GAMES}`);
    shown.sd.hint.textContent = `the same games, looked at after every toss. Exact: ${fmtIn100(sum.sdEnd)} in 100`;
    shown.half.set(sum.learnerHalf ? sum.learnerHalf.toLocaleString("en-US") : "never");
    shown.half.hint.textContent = sum.learnerHalf ? "by the learner's test, worked out exactly" : `the learner's test stops fewer than half of all games within ${TOSSES.toLocaleString("en-US")} tosses`;
    const growth = coinGrowth(stake, p);
    shown.growth.set(signed(growth));
    shown.growth.hint.textContent = `a toss, at your stake of ${Math.round(100 * stake)}%: the gambler in the middle ${growth > 0 ? "grows" : "shrinks"}`;

    // your game, read after the toss of the slider
    const me = all[0];
    const h = me.heads[toss];
    const chance = Math.exp(logBinomPmf(toss, h, g));
    const lead = logLead(toss, h, g);
    const off = sdsOff(toss, h, g);
    const stoppedAt = me.byLearner;
    // a lead a hair under the bar must not print as the bar
    const leadWords = (log) => {
      const text = fmtLeadOf(log).slice(1);
      return log < Math.log(bar) - 1e-12 && Number(text.replace(/,/g, "")) >= bar ? `just under ${bar}` : text;
    };
    // the slider may stand before the stop, on it, or after it
    const playedOn = stoppedAt > 0 && toss > stoppedAt;
    const atStop = stoppedAt ? `${fmtLeadOf(logLead(stoppedAt, me.heads[stoppedAt], g)).slice(1)} times` : "";
    const verdict = !stoppedAt
      ? "The learner's test has not stopped this game."
      : toss < stoppedAt
        ? `The learner's test stops this game later, at toss ${stoppedAt.toLocaleString("en-US")}.`
        : toss === stoppedAt
          ? "Here the learner's test stops this game."
          : `The learner's test stopped this game at toss ${stoppedAt.toLocaleString("en-US")}, when the learner held ${atStop} your money.`;
    WK.clear(yours);
    yours.append(
      WK.el("b", { text: `Your game after toss ${toss.toLocaleString("en-US")}${playedOn ? ", had you played on" : ""}: ${h.toLocaleString("en-US")} heads. ` }),
      `On the coin that you believe in, exactly ${h.toLocaleString("en-US")} heads in ${toss.toLocaleString("en-US")} tosses has the chance ${small(chance)}. Times ${(toss + 1).toLocaleString("en-US")}, that is ${small2((toss + 1) * chance)}. So the learner holds `,
      WK.el("b", { text: `${leadWords(lead)} times` }),
      ` your money. The count is ${Math.abs(off).toFixed(2)} standard deviations ${off < 0 ? "below" : "above"} the count that you expect. `,
      verdict,
      me.bySd ? ` The two-standard-deviation rule stops it at toss ${me.bySd.toLocaleString("en-US")}.` : " The two-standard-deviation rule does not stop it.",
    );

    paint(all, sum);
    last = {
      caption: caption.textContent,
      tiles: Object.fromEntries(Object.entries(shown).map(([k, s]) => [k, s.root.querySelector(".widget-stat-value").textContent])),
      hints: Object.fromEntries(Object.entries(shown).map(([k, s]) => [k, s.hint.textContent])),
      yours: yours.textContent,
      byLearner,
      bySd,
      lines: chart.querySelectorAll("polyline").length,
      dots: chart.querySelectorAll("circle.fg-heads-stop").length,
    };
  }
  // the product (n + 1) × chance, as the page writes it
  const small2 = (v) => (v >= 10 ? v.toFixed(1) : v >= 0.1 ? v.toFixed(2) : v >= 0.001 ? v.toFixed(4) : fmtTiny(v));

  function paint(all) {
    const { g, bar, view, toss } = state;
    WK.clear(chart);
    const text = (px, py, s, anchor = "middle", fill = "muted", size = 12) => chart.appendChild(WK.h("text", { x: px, y: py, "text-anchor": anchor, "font-size": size, fill }, s));
    const x = WK.lin([0, TOSSES], [L, W - R]);
    const lead10 = Math.log10(bar);
    const [lo, hi] = view === "lead" ? [Math.log10(FLOOR), lead10 + 0.7] : [-5, 5];
    const y = WK.lin([lo, hi], [H - B, T]);
    const clamp = (v) => Math.max(lo, Math.min(hi, v));
    const valueAt = view === "lead" ? (n, h) => (n === 0 ? 0 : logLead(n, h, g) / Math.LN10) : (n, h) => (n === 0 ? 0 : sdsOff(n, h, g));
    // the axes
    if (view === "lead") {
      for (let k = Math.ceil(lo); k <= hi; k++) {
        chart.appendChild(WK.h("line", { x1: L, x2: W - R, y1: y(k), y2: y(k), stroke: "rule", "stroke-width": 1 }));
        text(L - 6, y(k) + 4, k === 0 ? "×1" : k > 0 ? `×${Math.pow(10, k).toLocaleString("en-US")}` : `×${Number(Math.pow(10, k).toPrecision(1))}`, "end");
      }
      chart.appendChild(WK.h("line", { x1: L, x2: W - R, y1: y(lead10), y2: y(lead10), stroke: "c3", "stroke-width": 2, "stroke-dasharray": "6 4" }));
      text(W - R, y(lead10) - 6, `the bar: ${times(bar)} your money`, "end", "c3");
    } else {
      for (let k = -4; k <= 4; k += 2) {
        chart.appendChild(WK.h("line", { x1: L, x2: W - R, y1: y(k), y2: y(k), stroke: "rule", "stroke-width": 1 }));
        text(L - 6, y(k) + 4, k === 0 ? "0" : `${k > 0 ? "+" : "−"}${Math.abs(k)}`, "end");
      }
      for (const k of [-SDS, SDS]) chart.appendChild(WK.h("line", { x1: L, x2: W - R, y1: y(k), y2: y(k), stroke: "c3", "stroke-width": 2, "stroke-dasharray": "6 4" }));
      text(W - R, y(SDS) - 6, `${SDS} standard deviations above what you expect`, "end", "c3");
      text(W - R, y(-SDS) + 16, `${SDS} standard deviations below what you expect`, "end", "c3");
    }
    for (let n = 0; n <= TOSSES; n += 200) {
      chart.appendChild(WK.h("line", { x1: x(n), x2: x(n), y1: H - B, y2: H - B + 5, stroke: "ink", "stroke-width": 1 }));
      text(x(n), H - B + 19, n.toLocaleString("en-US"));
    }
    chart.appendChild(WK.h("line", { x1: L, x2: W - R, y1: H - B, y2: H - B, stroke: "ink", "stroke-width": 1 }));
    text((L + W - R) / 2, H - 6, "tosses");
    // the games: yours last, so that it lies on top
    const order = all.map((_, i) => i).reverse();
    for (const i of order) {
      const game = all[i];
      const stop = view === "lead" ? game.byLearner : game.bySd;
      const end = stop || TOSSES;
      const pts = grid(end).map((n) => `${x(n).toFixed(1)},${y(clamp(valueAt(n, game.heads[n]))).toFixed(1)}`);
      const mine = i === 0;
      chart.appendChild(
        WK.h("polyline", {
          points: pts.join(" "),
          fill: "none",
          stroke: mine ? "c2" : "c1",
          "stroke-width": mine ? 2.2 : 1,
          "stroke-opacity": mine ? 1 : stop ? 0.75 : 0.3,
          "stroke-linejoin": "round",
        }),
      );
      if (stop) chart.appendChild(WK.h("circle", { class: "fg-heads-stop", cx: x(stop), cy: y(clamp(valueAt(stop, game.heads[stop]))), r: mine ? 4.5 : 3, fill: mine ? "c2" : "c1" }));
    }
    // where the slider reads your game
    chart.appendChild(WK.h("line", { x1: x(toss), x2: x(toss), y1: T, y2: H - B, stroke: "c2", "stroke-width": 1, "stroke-dasharray": "2 3" }));
  }

  // for the checks in the browser
  frame.root.fgHeads = {
    set(next) {
      Object.assign(state, next);
      for (const [name, tg] of [
        ["g", gT],
        ["p", pT],
        ["bar", bT],
        ["view", vT],
      ])
        tg.set(state[name], true);
      nS.set(state.toss, true);
      draw();
    },
    read: () => last,
  };
  draw();
  return frame.root;
}
