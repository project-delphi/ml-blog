// ticketgame.js: the drawing of the game of Part 7.2. The rules are in ticketkit.js, which
// check_ticketgame.mjs plays; this file only shows them. A page mounts the game in an OJS cell:
//
//   import {ticketGame} from "../../series/favorable-games/widgets/ticketgame.js"
//   ticketGame()
//
// Three tosses, a goal of $1,000. The ladder shows the stepping stones and where the reader
// stands on it; the eight boxes under it are the tickets, filled when the chosen bet owns them.
// It needs the widget kit (window.WK), which every post loads.

import {
  RULES, newGame, tossesMade, tossesLeft, moneyNow, isOver, isThere, mostNow, breimansBet, bestNow,
  chanceNow, tickets, stones, onStone, toss, tossWords, standWords, tally,
} from "./ticketkit.js";
import { fmtDollars } from "./favkit.js";

const W = 720;
const L = 96;
const R = 34;
const TOP = 34; // the row with three tosses left
const STEP = 62; // from one row to the next
const CHIPS = 268; // the line above the tickets
const H = 340;

const CSS = `
.fg-tick-say{min-height:4.6em;margin:.2rem 0 .3rem;font-size:.95rem;line-height:1.5;color:var(--w-ink)}
.fg-tick-buttons{display:flex;flex-wrap:wrap;gap:.5rem;flex:1 1 100%}
.fg-tick-btn{font:inherit;font-size:.9rem;font-weight:600;padding:.4rem 1rem;border-radius:999px;
  border:1px solid var(--w-rule);background:var(--w-paper);color:var(--w-ink);cursor:pointer}
.fg-tick-btn:hover{border-color:var(--w-accent)}
.fg-tick-btn:focus-visible{outline:3px solid var(--w-accent);outline-offset:1px}
.fg-tick-btn.fg-main{background:var(--w-accent);border-color:var(--w-accent);color:var(--w-surface)}
.fg-tick-btn[aria-disabled="true"]{opacity:.45;cursor:default}
`;
let styled = false;
function style() {
  if (styled) return;
  styled = true;
  const s = document.createElement("style");
  s.textContent = CSS;
  document.head.appendChild(s);
}

const freshSeed = () => Math.floor(Math.random() * 4294967296);
const percent = (c) => `${(100 * c).toFixed(1)}%`;

export function ticketGame(rules = RULES) {
  const WK = window.WK;
  style();
  const frame = WK.frame({
    title: "Your turn: three tosses to reach $1,000",
    note: "The coin lands heads with chance 0.6, and every bet is on heads, at even money. The dots are the stepping stones. The thin lines from your place show where a head and a tail would take you. A box is filled if you would win with that ticket, as long as you play on as well as possible. Its percentage is the chance of the ticket from here on.",
  });

  let game = newGame(freshSeed(), rules.start, rules);
  let chosen = false; // the reader has chosen a bet for this toss
  let last = null;
  const results = [];

  const start = WK.slider({
    label: "You start with",
    min: rules.least,
    max: rules.most,
    step: rules.startStep,
    value: rules.start,
    fmt: fmtDollars,
    oninput: () => begin(freshSeed()),
  });
  const bet = WK.slider({
    label: "Your bet on heads",
    min: 0,
    max: mostNow(game),
    step: rules.betStep,
    value: 0,
    fmt: fmtDollars,
    oninput: () => {
      chosen = true;
      draw();
    },
  });

  const button = (text, onclick) =>
    WK.el("button", {
      type: "button",
      class: "fg-tick-btn",
      text,
      onclick: (ev) => {
        // aria-disabled, and not disabled, so that the keyboard keeps its place
        if (ev.currentTarget.getAttribute("aria-disabled") !== "true") onclick();
      },
    });
  const flip = button("Toss the coin", () => go(bet.get()));
  const rule = button("Breiman's bet", () => {
    bet.set(breimansBet(game), true);
    chosen = true;
    draw();
  });
  const again = button("New game", () => begin(freshSeed()));
  frame.controls.append(start.root, bet.root, WK.el("div", { class: "fg-tick-buttons" }, flip, rule, again));

  const words = WK.el("p", { class: "fg-tick-say", role: "status", "aria-live": "polite" });
  const chart = WK.svg(W, H, { "aria-label": "The stepping stones, your place among them, and the eight tickets" });
  frame.body.append(words, chart);

  const tile = (label) => WK.stat({ label, value: "–" });
  const tiles = { hold: tile("You hold"), mine: tile("Your chance with this bet"), best: tile("The best chance from here") };
  frame.stats.append(...Object.values(tiles).map((t) => t.root));

  function say() {
    WK.clear(words);
    if (last) {
      const [face, rest] = tossWords(last);
      words.append(WK.el("b", { text: face }), ` ${rest} `);
    }
    words.append(standWords(game) + " ");
    if (isOver(game)) words.append(WK.el("br"), tally(results));
    else if (!chosen) words.append(tossesMade(game) ? "Choose your next bet." : "Choose your bet, and toss the coin.");
    else words.append("Now toss the coin.");
  }

  function buttons() {
    const over = isOver(game);
    flip.setAttribute("aria-disabled", String(over || !chosen));
    rule.setAttribute("aria-disabled", String(over));
    again.setAttribute("aria-disabled", String(tossesMade(game) === 0));
    // the next thing to do is the coloured button
    flip.classList.toggle("fg-main", !over && chosen);
    again.classList.toggle("fg-main", over);
    bet.input.disabled = over;
  }

  const x = WK.lin([0, rules.goal], [L, W - R]);
  const y = (left) => TOP + STEP * (rules.tosses - left);
  const add = (tag, attrs, ...rest) => chart.appendChild(WK.h(tag, attrs, ...rest));
  const text = (px, py, s, attrs = {}) =>
    add("text", { x: px, y: py, "text-anchor": "middle", "font-size": 12, fill: "muted", ...attrs }, s);
  // the same with a rim in the colour of the page, for a label that lies on a line
  const label = (px, py, s, attrs = {}) => text(px, py, s, { stroke: "surface", "stroke-width": 4, "paint-order": "stroke", ...attrs });

  function draw() {
    const amount = bet.get();
    const over = isOver(game);
    tiles.hold.set(fmtDollars(moneyNow(game)));
    tiles.mine.set(over ? (isThere(game) ? "100%" : "0%") : percent(chanceNow(game, amount)));
    tiles.best.set(over ? (isThere(game) ? "100%" : "0%") : percent(bestNow(game)));
    WK.clear(chart);
    ladder(amount, over);
    boxes(over ? 0 : amount);
    say();
    buttons();
  }

  function ladder(amount, over) {
    const n0 = rules.tosses;
    const rows = Array.from({ length: n0 + 1 }, (_, n) => stones(n, rules.goal));
    // every stone lies in the middle between two stones of the next row
    for (let n = n0; n > 0; n--)
      for (let j = 1; j < rows[n].length - 1; j++)
        for (const there of [rows[n - 1][j - 1], rows[n - 1][j]])
          add("line", { x1: x(rows[n][j]), y1: y(n), x2: x(there), y2: y(n - 1), stroke: "muted", "stroke-width": 1, "stroke-opacity": 0.35 });
    for (let n = n0; n >= 0; n--) {
      text(L - 26, y(n) + 4, n === n0 ? `${n} tosses left` : `${n} left`, { "text-anchor": "end" });
      for (const s of rows[n]) {
        add("circle", { cx: x(s), cy: y(n), r: 4, fill: "ink" });
        label(x(s), y(n) - 9, fmtDollars(s));
      }
    }
    // the way so far
    const way = game.money.map((m, k) => `${x(m).toFixed(1)},${y(n0 - k).toFixed(1)}`).join(" ");
    if (game.money.length > 1) add("polyline", { points: way, fill: "none", stroke: "c1", "stroke-width": 3.5, "stroke-linejoin": "round" });
    const n = tossesLeft(game);
    const here = moneyNow(game);
    // where a head and a tail would take you
    if (!over)
      for (const [to, face, side] of [[here + amount, "after a head", "start"], [here - amount, "after a tail", "end"]]) {
        add("line", { x1: x(here), y1: y(n), x2: x(to), y2: y(n - 1), stroke: "c1", "stroke-width": 1.6, "stroke-dasharray": "5 4" });
        add("circle", { cx: x(to), cy: y(n - 1), r: 5.5, fill: "surface", stroke: "c1", "stroke-width": 2 });
        if (amount > 0) label(x(to), y(n - 1) + 19, `${fmtDollars(to)} ${face}`, { fill: "c1", "text-anchor": edge(x(to), side) });
      }
    if (!over && amount === 0) label(x(here), y(n - 1) + 19, `${fmtDollars(here)} either way`, { fill: "c1", "text-anchor": edge(x(here), "middle") });
    add("circle", { cx: x(here), cy: y(n), r: 7, fill: "c1", stroke: "surface", "stroke-width": 1.5 });
    if (!onStone(here, n, rules.goal)) label(x(here), y(n) - 12, fmtDollars(here), { fill: "c1", "font-weight": 700 });
  }
  // a label near the left or the right edge stays inside the picture
  function edge(px, side) {
    if (px < L + 60) return "start";
    if (px > W - R - 60) return "end";
    return side === "start" ? "start" : side === "end" ? "end" : "middle";
  }

  function boxes(amount) {
    const all = tickets(game, amount);
    text(L - 26, CHIPS + 32, "tickets", { "text-anchor": "end" });
    const wide = (W - R + 24 - (L - 12)) / all.length;
    all.forEach((t, i) => {
      const left = L - 12 + i * wide;
      add("rect", {
        x: left, y: CHIPS, width: wide - 7, height: 50, rx: 7,
        fill: t.owned ? "c1" : "surface", stroke: t.owned ? "c1" : "muted", "stroke-width": 1.4, "stroke-opacity": t.alive ? 1 : 0.4,
      });
      const mid = left + (wide - 7) / 2;
      const ink = t.owned ? "surface" : t.alive ? "ink" : "muted";
      text(mid, CHIPS + 21, t.name, { fill: ink, "font-size": 15, "font-weight": 700, "fill-opacity": t.alive ? 1 : 0.55 });
      text(mid, CHIPS + 39, t.alive ? percent(t.chance) : "out", { fill: ink, "fill-opacity": t.alive ? 1 : 0.55 });
    });
  }

  // The next toss: the bet slider starts again at $0, with the new most.
  function next() {
    chosen = false;
    bet.input.max = mostNow(game);
    bet.set(0, true);
    draw();
  }

  function go(amount) {
    last = toss(game, amount);
    if (isOver(game)) results.push(isThere(game));
    next();
  }

  function begin(seed) {
    game = newGame(seed, start.get(), rules);
    last = null;
    next();
  }

  draw();
  // a hook for the browser checks: play a game whose coins are known
  frame.root.fgGame = {
    start: (seed, money = rules.start) => {
      start.set(money, true);
      begin(seed);
    },
    choose: (amount) => bet.set(amount),
    bet: (amount) => go(amount),
    say: () => words.textContent,
    owned: () => tickets(game, bet.get()).filter((t) => t.owned).map((t) => t.name).join(" "),
    tiles: () => Object.values(tiles).map((t) => t.root.querySelector(".widget-stat-value").textContent),
  };
  return frame.root;
}
