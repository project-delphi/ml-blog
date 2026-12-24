// betgame.js: the drawing of the game that opens Part 1.1. The rules are in betkit.js, which
// check_betgame.mjs plays; this file only shows them. A page mounts the game in an OJS cell:
//
//   import {betGame} from "../../series/favorable-games/widgets/betgame.js"
//   betGame()
//
// The reader chooses a share of their money and tosses. When the game is over, Kelly's money on
// the same coins is drawn beside theirs. It needs the widget kit (window.WK), which every post
// loads.

import { RULES, newGame, bet, tossesSoFar, moneyNow, isOver, headsSoFar, result, verdict, tally, fmtMoney } from "./betkit.js";

const W = 720;
const H = 280;
const L = 64;
const R = 16;
const T = 14;
const B = 60;
const PACE = 45; // milliseconds a toss, when several are played at once

const CSS = `
.fg-bet-say{min-height:3.1em;margin:.2rem 0 .5rem;font-size:.95rem;line-height:1.5;color:var(--w-ink)}
.fg-bet-say b{font-variant-numeric:tabular-nums}
.fg-bet-buttons{display:flex;flex-wrap:wrap;gap:.5rem;flex:1 1 100%}
.fg-bet-btn{font:inherit;font-size:.9rem;font-weight:600;padding:.4rem 1rem;border-radius:999px;
  border:1px solid var(--w-rule);background:var(--w-paper);color:var(--w-ink);cursor:pointer}
.fg-bet-btn:hover{border-color:var(--w-accent)}
.fg-bet-btn:focus-visible{outline:3px solid var(--w-accent);outline-offset:1px}
.fg-bet-btn.fg-main{background:var(--w-accent);border-color:var(--w-accent);color:var(--w-surface)}
.fg-bet-btn[aria-disabled="true"]{opacity:.45;cursor:default}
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

export function betGame(rules = RULES) {
  const WK = window.WK;
  style();
  const frame = WK.frame({
    title: `Your turn: ${fmtMoney(rules.money).replace(".00", "")} and ${rules.tosses} tosses`,
    badge: "play",
    note: `The coin lands heads with chance ${rules.chance} at every toss, whatever it did before. A bet is a share of what you hold at that moment, so it grows and shrinks with your money. Below one cent you are broke.`,
  });

  let game = newGame(freshSeed(), rules);
  let chosen = false; // the reader has moved the slider at least once
  let timer = null;
  let last = null; // the tosses of the last click
  const results = [];

  const share = () => slider.get() / 100;
  const slider = WK.slider({
    label: "Your bet on heads, as a share of your money",
    min: 0,
    max: 100,
    step: 1,
    value: 0,
    fmt: (v) => `${v}%, which is ${fmtMoney((v / 100) * moneyNow(game))}`,
    oninput: () => {
      chosen = true;
      buttons();
      if (!last && !isOver(game)) say();
    },
  });
  slider.root.style.flex = "1 1 100%";

  const button = (text, onclick, main) =>
    WK.el("button", {
      type: "button",
      class: `fg-bet-btn${main ? " fg-main" : ""}`,
      text,
      onclick: (ev) => {
        // aria-disabled, and not disabled, so that the keyboard keeps its place
        if (ev.currentTarget.getAttribute("aria-disabled") !== "true") onclick();
      },
    });
  const once = button("Toss once", () => go(1), true);
  const ten = button("Toss 10 times", () => go(10));
  const all = button("Toss to the end", () => go(rules.tosses));
  const again = button("New game", () => start(freshSeed()));
  frame.controls.append(slider.root, WK.el("div", { class: "fg-bet-buttons" }, once, ten, all, again));

  const words = WK.el("p", { class: "fg-bet-say", role: "status", "aria-live": "polite" });
  const chart = WK.svg(W, H, { "aria-label": "Your money after every toss, and at the end Kelly's money on the same tosses" });
  frame.body.append(words, chart);

  const tile = (label, hint) => {
    const s = WK.stat({ label, value: "–", hint: hint || " " });
    return { root: s.root, set: s.set, hint: s.root.querySelector(".widget-note") };
  };
  const tiles = {
    you: tile("You"),
    kelly: tile("Kelly, on the same tosses"),
    allIn: tile("All in, on the same tosses"),
    heads: tile("Heads"),
  };
  frame.stats.append(...Object.values(tiles).map((t) => t.root));

  function buttons() {
    const stop = isOver(game) || !chosen || timer !== null;
    for (const b of [once, ten, all]) b.setAttribute("aria-disabled", String(stop));
    again.setAttribute("aria-disabled", String(timer !== null || tossesSoFar(game) === 0));
    // the next thing to do is the coloured button
    once.classList.toggle("fg-main", !isOver(game));
    again.classList.toggle("fg-main", isOver(game));
  }

  // The line over the chart: what to do, what the last click did, or how the game went.
  function say() {
    WK.clear(words);
    const bold = (s) => WK.el("b", { text: s });
    if (isOver(game)) {
      words.append(verdict(game) + " ", WK.el("br"), tally(results));
      return;
    }
    if (!last) {
      words.append(chosen ? "Now toss the coin." : "Move the slider to choose your first bet.");
      return;
    }
    const won = last.reduce((a, t) => a + t.won, 0);
    if (last.length === 1) {
      const t = last[0];
      if (won === 0) words.append(bold(t.head ? "Heads. " : "Tails. "), "You had no bet on this toss.");
      else words.append(bold(t.head ? "Heads. " : "Tails. "), t.head ? "You win " : "You lose ", bold(fmtMoney(Math.abs(won))), ".");
    } else {
      const heads = last.filter((t) => t.head).length;
      words.append(bold(`${heads} heads and ${last.length - heads} tails. `));
      if (won === 0) words.append("You had no bet on them.");
      else words.append(won > 0 ? "Together they make you " : "Together they cost you ", bold(fmtMoney(Math.abs(won))), ".");
    }
  }

  function draw() {
    const n = tossesSoFar(game);
    const over = isOver(game);
    const r = over ? result(game) : null;
    slider.set(slider.get(), true); // the bet in dollars moves with the money
    tiles.you.set(fmtMoney(moneyNow(game)));
    tiles.you.hint.textContent = over ? (r.how === "broke" ? `broke on toss ${n}` : "after the last toss") : `after ${n} of ${rules.tosses} tosses`;
    tiles.kelly.set(over ? fmtMoney(r.kelly[r.kelly.length - 1]) : "?");
    tiles.kelly.hint.textContent = over ? `bet ${Math.round(100 * rules.kelly)}% on every toss` : "shown when your game is over";
    tiles.allIn.set(over ? (r.allInBroke === null ? fmtMoney(r.allInEnd) : "broke") : "?");
    tiles.allIn.hint.textContent = over ? (r.allInBroke === null ? "bet everything on every toss" : `bet everything, and lost it on toss ${r.allInBroke}`) : "shown when your game is over";
    tiles.heads.set(over ? `${r.heads} of ${rules.tosses}` : n ? `${headsSoFar(game)} of ${n}` : "–");
    tiles.heads.hint.textContent = `${Math.round(100 * rules.chance)} of 100 on average`;
    paint(r);
    buttons();
  }

  function paint(r) {
    WK.clear(chart);
    const n = tossesSoFar(game);
    const lines = r ? [...game.money, ...r.kelly] : game.money;
    const top = Math.max(2 * rules.money, ...lines) * 1.06;
    const x = WK.lin([0, rules.tosses], [L, W - R]);
    const y = WK.lin([0, top], [H - B, T]);
    const text = (px, py, s, anchor = "middle", fill = "muted") =>
      chart.appendChild(WK.h("text", { x: px, y: py, "text-anchor": anchor, "font-size": 12, fill }, s));
    for (const v of WK.ticks(0, top, 4)) {
      chart.appendChild(WK.h("line", { x1: L, x2: W - R, y1: y(v), y2: y(v), stroke: "rule", "stroke-width": 1 }));
      text(L - 6, y(v) + 4, v >= 1e6 ? fmtMoney(v).replace(" million", "m") : "$" + v.toLocaleString("en-US"), "end");
    }
    // the coins, one short stroke each: heads above the line, tails below it
    const yc = H - B + 21;
    chart.appendChild(WK.h("line", { x1: L, x2: W - R, y1: yc, y2: yc, stroke: "rule", "stroke-width": 1 }));
    const shown = r ? rules.tosses : n;
    for (let k = 1; k <= shown; k++) {
      const head = game.coins[k - 1];
      chart.appendChild(WK.h("line", { x1: x(k), x2: x(k), y1: head ? yc - 7 : yc, y2: head ? yc : yc + 7, stroke: head ? "c1" : "muted", "stroke-width": 2, "stroke-opacity": k > n ? 0.35 : 1 }));
    }
    text(L - 6, yc + 4, "coins", "end");
    for (const t of [0, 20, 40, 60, 80, 100].filter((t) => t <= rules.tosses)) text(x(t), H - 18, String(t));
    text((L + W - R) / 2, H - 3, "tosses");
    chart.appendChild(WK.h("line", { x1: L, x2: W - R, y1: y(rules.money), y2: y(rules.money), stroke: "ink", "stroke-dasharray": "4 3", "stroke-width": 1 }));
    const line = (path, stroke, width) =>
      chart.appendChild(WK.h("polyline", { points: path.map((v, k) => `${x(k).toFixed(1)},${y(v).toFixed(1)}`).join(" "), fill: "none", stroke, "stroke-width": width, "stroke-linejoin": "round" }));
    if (r) line(r.kelly, "c2", 2.2);
    if (n > 0) line(game.money, "c1", 2.4);
    chart.appendChild(WK.h("circle", { cx: x(n), cy: y(moneyNow(game)), r: 4.5, fill: "c1" }));
    // the names of the two lines, once there are two
    if (r) {
      chart.appendChild(WK.h("line", { x1: L + 10, x2: L + 28, y1: T + 8, y2: T + 8, stroke: "c1", "stroke-width": 2.4 }));
      text(L + 33, T + 12, "you", "start", "c1");
      chart.appendChild(WK.h("line", { x1: L + 74, x2: L + 92, y1: T + 8, y2: T + 8, stroke: "c2", "stroke-width": 2.2 }));
      text(L + 97, T + 12, "Kelly", "start", "c2");
    }
  }

  function finish() {
    timer = null;
    if (isOver(game)) results.push(result(game).how);
    draw();
    say();
  }

  // Play `times` tosses at the share on the slider, one after the other, or all at once for a
  // reader who asked for less motion.
  function go(times) {
    const f = share();
    last = [];
    const still = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (times === 1 || still || document.hidden) {
      last.push(...bet(game, f, times));
      finish();
      return;
    }
    let left = times;
    const pace = times > 10 ? PACE / 2 : PACE;
    const step = () => {
      last.push(...bet(game, f));
      left -= 1;
      if (left <= 0 || isOver(game)) {
        finish();
        return;
      }
      timer = setTimeout(step, pace);
      draw();
    };
    timer = setTimeout(step, 0);
    buttons();
  }

  function start(seed) {
    game = newGame(seed, rules);
    last = null;
    draw();
    say();
  }

  draw();
  say();
  // a hook for the browser checks: play a game whose coins are known, without the clock
  frame.root.fgGame = {
    start,
    bet: (percent, times = 1) => {
      slider.set(percent, true);
      chosen = true;
      last = bet(game, percent / 100, times);
      finish();
    },
    say: () => words.textContent,
    tiles: () => Object.values(tiles).map((t) => t.root.querySelector(".widget-stat-value").textContent),
  };
  return frame.root;
}
