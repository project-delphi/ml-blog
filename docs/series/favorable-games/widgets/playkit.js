// playkit.js: the model behind the play labs of the Favorable Games series ("the table, live").
// Pure functions: no DOM and no globals, so node can check every number that a lab shows
// (`node series/favorable-games/widgets/check_play.mjs`). The drawing is in playlab.js.
//
// A lab plays one game for a hundred gamblers, round by round. Each round has a few
// *outcomes* with fixed chances (heads or tails; which horse wins). A *row* is one random
// variable of the post's table. For every row the lab shows the value in your game now, the
// mean and the variance that the formulas give, and the average and the variance of the
// hundred gamblers' own values.

import { mulberry32, kellyAtOdds, criticalAtOdds, growthAt, oddsAfterCut, stoneBet, bestChance, DEADLINE } from "./favkit.js";

// --- small tools ----------------------------------------------------------------------------

// Mean and variance of a variable that takes values[i] with the chance chances[i].
export function moments(values, chances) {
  let mean = 0;
  for (let i = 0; i < values.length; i++) if (chances[i] > 0) mean += chances[i] * values[i];
  let variance = 0;
  for (let i = 0; i < values.length; i++) if (chances[i] > 0) variance += chances[i] * (values[i] - mean) ** 2;
  return { mean, variance };
}

const logSumExp = (logs) => {
  let top = -Infinity;
  for (const v of logs) if (v > top) top = v;
  if (top === -Infinity) return -Infinity;
  let s = 0;
  for (const v of logs) s += Math.exp(v - top);
  return top + Math.log(s);
};

// log(e^a - e^b) for a >= b.
const logDiffExp = (a, b) => (b === -Infinity ? a : a > b ? a + Math.log1p(-Math.exp(b - a)) : -Infinity);

// The luck of a game: one uniform number for every gambler and every round. Round k of
// gambler g lands on the first outcome whose cumulative chance is above the number, so a
// change of the chances keeps the luck, and so does a change of the stake. Gambler g draws
// from the same stream as gambler g of Part 1's first lab.
export function luck(nGamblers, nRounds, seed) {
  const out = [];
  for (let g = 0; g < nGamblers; g++) {
    const rand = mulberry32(seed + 7919 * g);
    const u = new Float64Array(nRounds);
    for (let k = 0; k < nRounds; k++) u[k] = rand();
    out.push(u);
  }
  return out;
}

export function outcomeOf(u, chances) {
  let cum = 0;
  for (let i = 0; i < chances.length - 1; i++) {
    cum += chances[i];
    if (u < cum) return i;
  }
  return chances.length - 1;
}

// --- a steady game: the same bet in every round ---------------------------------------------
//
// steadyGame({ outcomes: [{ name, chance }], rows, track }) -> game
//
// A row is { tex, words, unit, kind, values, ... }. `values[i]` is what the row's per-round
// variable takes when the round lands on outcome i. The kinds:
//   "round"    the variable of the round itself                    (H_k, V_k, W_k)
//   "average"  the average of the first n of them                  (the average step)
//   "sum"      their sum                                           (the number of heads, L_n)
//   "product"  their product, kept as a log so that it cannot overflow   (S_n, the ratio)
//   "peak"     the largest value that the product has had so far
//   "frozen"   the product, stopped for good the first time it is `level` or more
//   "count"    fn(h, n): a function of the number of rounds that landed on outcome 0
//   "hit"      the number of the round in which the product first was `level` or more;
//              no value before that
//   "climbs"   how many times the product has gone from `from` or less up to `to` or more
// A row may bring its own formulas: theory(n) -> { mean, variance } or null.
// `track` names the row whose paths the lab draws; it must be a "sum", or a "product" (whose
// log is drawn).
//
// game.read(state) gives every row's value now; rows of the kinds product, peak and frozen
// give the natural log of the value (see row.log). game.theory(n) gives { mean, variance }
// for every row after n rounds, or null where no formula is shown; for a log row it gives
// { logMean, logVariance } as well.

const LOG_KINDS = { product: true, peak: true, frozen: true };

export function steadyGame({ outcomes, rows, track, uniform = false }) {
  const chances = outcomes.map((o) => o.chance);
  const prepared = rows.map((row) => {
    const r = { ...row, log: !!LOG_KINDS[row.kind] };
    if (row.values) {
      r.m = moments(row.values, chances);
      if (r.log || row.kind === "hit" || row.kind === "climbs") {
        // logs of the first and second moment of one factor
        r.logM1 = Math.log(r.m.mean);
        r.logM2 = Math.log(r.m.variance + r.m.mean ** 2);
        r.logValues = row.values.map((v) => Math.log(v));
      }
    }
    return r;
  });
  const frozenTheory = new Map();

  function start() {
    const fresh = (r) =>
      r.kind === "frozen"
        ? { log: 0, done: false }
        : r.kind === "peak"
          ? { log: 0, peak: 0 }
          : r.kind === "hit"
            ? { log: 0, at: Math.log(r.level) <= 1e-12 ? 0 : NaN }
            : r.kind === "climbs"
              ? { log: 0, low: Math.log(r.from) >= -1e-12, count: 0 }
              : 0;
    return { n: 0, last: -1, heads: 0, acc: prepared.map(fresh) };
  }

  function step(state, i) {
    state.n += 1;
    state.last = i;
    if (i === 0) state.heads += 1;
    prepared.forEach((r, j) => {
      if (r.kind === "average" || r.kind === "sum") state.acc[j] += r.values[i];
      else if (r.kind === "product") state.acc[j] += r.logValues[i];
      else if (r.kind === "peak") {
        const a = state.acc[j];
        a.log += r.logValues[i];
        if (a.log > a.peak) a.peak = a.log;
      } else if (r.kind === "frozen") {
        const a = state.acc[j];
        if (!a.done) {
          a.log += r.logValues[i];
          if (a.log >= Math.log(r.level) - 1e-12) a.done = true;
        }
      } else if (r.kind === "hit") {
        const a = state.acc[j];
        a.log += r.logValues[i];
        if (Number.isNaN(a.at) && a.log >= Math.log(r.level) - 1e-12) a.at = state.n;
      } else if (r.kind === "climbs") {
        const a = state.acc[j];
        a.log += r.logValues[i];
        if (a.low && a.log >= Math.log(r.to) - 1e-12) {
          a.count += 1;
          a.low = false;
        } else if (!a.low && a.log <= Math.log(r.from) + 1e-12) a.low = true;
      }
    });
  }

  function read(state) {
    return prepared.map((r, j) => {
      if (state.n === 0 && (r.kind === "round" || r.kind === "average")) return NaN;
      switch (r.kind) {
        case "round":
          return r.values[state.last];
        case "average":
          return state.acc[j] / state.n;
        case "sum":
        case "product":
          return state.acc[j];
        case "peak":
          return state.acc[j].peak;
        case "frozen":
          return state.acc[j].log;
        case "hit":
          return state.acc[j].at;
        case "climbs":
          return state.acc[j].count;
        case "count":
          return r.fn(state.heads, state.n);
        default:
          return NaN;
      }
    });
  }

  // The frozen product after n rounds, for a game with two outcomes: follow the chance of
  // every number of wins among the gamblers who are still moving, and set aside those who
  // have stopped.
  function frozenMoments(r, nMax) {
    const key = prepared.indexOf(r);
    if (frozenTheory.has(key) && frozenTheory.get(key).length > nMax) return frozenTheory.get(key);
    const [up, down] = r.logValues;
    const stop = Math.log(r.level) - 1e-12;
    const p = chances[0];
    let alive = new Float64Array(nMax + 2);
    alive[0] = 1;
    let m1 = 0; // what the stopped gamblers add to the mean and to the mean square
    let m2 = 0;
    let stopped = 0;
    const out = [{ mean: 1, variance: 0, stopped: 0 }];
    for (let n = 1; n <= nMax; n++) {
      const next = new Float64Array(nMax + 2);
      for (let h = 0; h < n; h++) {
        if (alive[h] === 0) continue;
        next[h + 1] += alive[h] * p;
        next[h] += alive[h] * (1 - p);
      }
      let a1 = 0;
      let a2 = 0;
      for (let h = 0; h <= n; h++) {
        if (next[h] === 0) continue;
        const lg = h * up + (n - h) * down;
        if (lg >= stop) {
          m1 += next[h] * Math.exp(lg);
          m2 += next[h] * Math.exp(2 * lg);
          stopped += next[h];
          next[h] = 0;
        } else {
          a1 += next[h] * Math.exp(lg);
          a2 += next[h] * Math.exp(2 * lg);
        }
      }
      alive = next;
      const mean = m1 + a1;
      out.push({ mean, variance: m2 + a2 - mean * mean, stopped });
    }
    frozenTheory.set(key, out);
    return out;
  }

  // The mean and the variance of fn(h, n) when h is binomial.
  function countMoments(r, n) {
    const p = chances[0];
    const vals = [];
    const ch = [];
    for (let h = 0; h <= n; h++) {
      vals.push(r.fn(h, n));
      ch.push(Math.exp(logBinomial(n, h, p)));
    }
    return moments(vals, ch);
  }

  function theory(n) {
    return prepared.map((r) => {
      if (r.noTheory) return null;
      if (r.theory) return r.theory(n);
      switch (r.kind) {
        case "round":
          return n === 0 ? null : { mean: r.m.mean, variance: r.m.variance };
        case "average":
          return n === 0 ? null : { mean: r.m.mean, variance: r.m.variance / n };
        case "sum":
          return { mean: n * r.m.mean, variance: n * r.m.variance };
        case "product": {
          const logMean = n * r.logM1;
          const logVariance = logDiffExp(n * r.logM2, 2 * n * r.logM1);
          return { logMean, logVariance, mean: Math.exp(logMean), variance: Math.exp(logVariance) };
        }
        case "frozen": {
          if (outcomes.length !== 2) return null;
          const t = frozenMoments(r, Math.max(n, r.rounds || n))[n];
          return { ...t, logMean: Math.log(t.mean), logVariance: Math.log(Math.max(t.variance, 0)) };
        }
        case "count":
          return n === 0 && r.fromOne ? null : countMoments(r, n);
        default:
          return null;
      }
    });
  }

  const trackIndex = prepared.findIndex((r) => r.key === track);
  if (trackIndex < 0) throw new Error(`no row with the key ${track}`);

  // The mean and the variance of what the lab draws: the tracked sum, or the log of the
  // tracked product. Null when a factor can be 0, because then the log has no mean.
  function trackMoments(n) {
    const r = prepared[trackIndex];
    const steps = r.kind === "product" ? r.logValues : r.values;
    if (steps.some((v, i) => chances[i] > 0 && !Number.isFinite(v))) return null;
    const m = moments(steps, chances);
    return { mean: n * m.mean, variance: n * m.variance };
  }

  // With thousands of outcomes of equal chance, a round is found by its number.
  const pick = uniform ? (u) => Math.min(chances.length - 1, Math.floor(u * chances.length)) : (u) => outcomeOf(u, chances);
  return { outcomes, chances, rows: prepared, start, step, read, theory, trackIndex, trackMoments, pick };
}

// --- a small game with a strategy that looks at the money: every sequence is followed ---------
//
// smallGame({ outcomes, rows, track, rounds, start, step, read }) -> game
//
// start() gives a fresh state, step(state, i) plays one round that lands on outcome i, and
// read(state) gives the value of every row. The game has only a few rounds, so the mean and
// the variance of a row after n rounds are sums over all the sequences of n outcomes.
export function smallGame({ outcomes, rows, track, rounds, start, step, read }) {
  const chances = outcomes.map((o) => o.chance);
  const memo = new Map();
  function theory(n) {
    const k = Math.min(n, rounds);
    if (memo.has(k)) return memo.get(k);
    const m1 = rows.map(() => 0);
    const m2 = rows.map(() => 0);
    (function walk(state, depth, chance) {
      if (chance === 0) return;
      if (depth === k) {
        read(state).forEach((v, j) => {
          m1[j] += chance * v;
          m2[j] += chance * v * v;
        });
        return;
      }
      chances.forEach((c, i) => {
        const next = structuredClone(state);
        step(next, i);
        walk(next, depth + 1, chance * c);
      });
    })(start(), 0, 1);
    const out = rows.map((r, j) => (r.noTheory || (r.kind === "round" && k === 0) ? null : { mean: m1[j], variance: Math.max(0, m2[j] - m1[j] ** 2) }));
    memo.set(k, out);
    return out;
  }
  const trackIndex = rows.findIndex((r) => r.key === track);
  if (trackIndex < 0) throw new Error(`no row with the key ${track}`);
  return { outcomes, chances, rows: rows.map((r) => ({ ...r, log: false })), start, step, read, theory, trackIndex, trackMoments: () => null, pick: (u) => outcomeOf(u, chances) };
}

const LOG_FACT = [0];
function logFact(k) {
  while (LOG_FACT.length <= k) LOG_FACT.push(LOG_FACT[LOG_FACT.length - 1] + Math.log(LOG_FACT.length));
  return LOG_FACT[k];
}

export function logBinomial(n, h, p) {
  if (p <= 0) return h === 0 ? 0 : -Infinity;
  if (p >= 1) return h === n ? 0 : -Infinity;
  return logFact(n) - logFact(h) - logFact(n - h) + h * Math.log(p) + (n - h) * Math.log1p(-p);
}

// --- playing a game ---------------------------------------------------------------------------

// Play `game` for every gambler of `lucky` (see luck) through all its rounds.
// Returns values[row][gambler][n], the value of each row after n rounds, n = 0, 1, ..., N.
export function simulate(game, lucky) {
  const nRounds = lucky[0].length;
  const values = game.rows.map(() => lucky.map(() => new Float64Array(nRounds + 1)));
  const outcomes = lucky.map(() => new Int16Array(nRounds + 1).fill(-1));
  lucky.forEach((u, g) => {
    const state = game.start();
    let now = game.read(state);
    for (let r = 0; r < now.length; r++) values[r][g][0] = now[r];
    for (let k = 1; k <= nRounds; k++) {
      const i = game.pick(u[k - 1]);
      game.step(state, i);
      outcomes[g][k] = i;
      now = game.read(state);
      for (let r = 0; r < now.length; r++) values[r][g][k] = now[r];
    }
  });
  return { values, outcomes, nRounds, nGamblers: lucky.length };
}

// The value of every row for every gambler after n rounds, without the rounds before:
// values[row][gambler]. For the lab's sweeps, which need one moment of many games.
export function snapshot(game, lucky, n) {
  const values = game.rows.map(() => new Float64Array(lucky.length));
  lucky.forEach((u, g) => {
    const state = game.start();
    for (let k = 0; k < n; k++) game.step(state, game.pick(u[k]));
    game.read(state).forEach((v, r) => {
      values[r][g] = v;
    });
  });
  return values;
}

// The average and the variance of the gamblers' values of one row. For a log row `col`
// holds logs, and the result is the average and the variance of the values themselves,
// given as logs too.
export function crowdOf(col, isLog) {
  const G = col.length;
  for (let g = 0; g < G; g++) if (Number.isNaN(col[g])) return null;
  // when all of them have the same value there is no rounding to do
  if (!isLog && col.every((v) => v === col[0])) return { mean: col[0], variance: 0 };
  if (!isLog) {
    let mean = 0;
    for (let g = 0; g < G; g++) mean += col[g] / G;
    let variance = 0;
    for (let g = 0; g < G; g++) variance += (col[g] - mean) ** 2 / G;
    return { mean, variance };
  }
  const logMean = logSumExp(col) - Math.log(G);
  const logSquare = logSumExp(Array.from(col, (v) => 2 * v)) - Math.log(G);
  const logVariance = logDiffExp(logSquare, 2 * logMean);
  return { logMean, logVariance, mean: Math.exp(logMean), variance: Math.exp(logVariance) };
}

// The same for one row of a game played by `simulate`, after n rounds.
export function crowd(sim, game, row, n) {
  return crowdOf(
    sim.values[row].map((path) => path[n]),
    game.rows[row].log,
  );
}

// --- how a lab prints a number ----------------------------------------------------------------

const SUP = { "-": "⁻", 0: "⁰", 1: "¹", 2: "²", 3: "³", 4: "⁴", 5: "⁵", 6: "⁶", 7: "⁷", 8: "⁸", 9: "⁹" };
const sup = (e) => String(e).split("").map((c) => SUP[c]).join("");

// A power of ten for an axis: 1, 10, 10², 10⁻³.
export function fmtPower(k) {
  return k === 0 ? "1" : k === 1 ? "10" : `10${sup(k)}`;
}

// A number with about four significant figures: 0.0201, 1.04, 60, 23,600, 3.3 × 10⁸.
export function fmtNumber(x) {
  if (x === null || x === undefined || Number.isNaN(x)) return "–";
  if (x === 0) return "0";
  if (!Number.isFinite(x)) return x > 0 ? "∞" : "−∞";
  return fmtFromLog(Math.log(Math.abs(x)), x < 0);
}

// The same, for a positive number given by its natural log (which may be far outside what a
// double can hold as a number).
export function fmtFromLog(ln, negative = false) {
  if (Number.isNaN(ln)) return "–";
  if (ln === -Infinity) return "0";
  const sign = negative ? "−" : "";
  const d = ln / Math.LN10;
  if (d >= -5 && d < 6) {
    const x = Math.exp(ln);
    let s;
    if (x >= 1000) s = Math.round(x).toLocaleString("en-US");
    else if (x >= 100) s = x.toFixed(1);
    else if (x >= 10) s = x.toFixed(2);
    else if (x >= 1) s = x.toFixed(3);
    else s = x.toPrecision(3);
    if (s.includes(".")) s = s.replace(/0+$/, "").replace(/\.$/, "");
    return s === "0" ? "0" : sign + s;
  }
  let e = Math.floor(d);
  let mant = Math.pow(10, d - e).toFixed(1);
  if (mant === "10.0") {
    mant = "1.0";
    e += 1;
  }
  return `${sign}${mant} × 10${sup(e)}`;
}

// --- the 3D picture of Parts 1 and 2: every stake on the same coins ---------------------------

// The total growth L_n of each stake in `stakes`, on one gambler's coins: heights[j][n].
// A win multiplies the fortune by 1 + (o - 1) f and a loss by 1 - f.
export function stakeLandscape(u, p, o, stakes) {
  const N = u.length;
  return stakes.map((f) => {
    const up = Math.log1p((o - 1) * f);
    const down = Math.log1p(-f);
    const path = new Float64Array(N + 1);
    for (let k = 1; k <= N; k++) path[k] = path[k - 1] + (u[k - 1] < p ? up : down);
    return path;
  });
}

// --- the labs, one for each post ----------------------------------------------------------------
//
// PLAY[name] = { title, note, controls, rounds, roundWord, build(params) -> game, ... }.
// A control is { key, label, min, max, step, value, fmt }; fmt is "pct", "x2" or "x3".

const pct = "pct";

// The note under a lab. `rounds` is the plural of the lab's word for a round.
const labNote = (rounds) =>
  `Play moves what you choose under “Play moves”. On the ${rounds}, the picture draws the random variable that you clicked in the table, for each of 100 gamblers: thin lines for the hundred, and the bold green line for you, gambler number 1. On a slider, Play runs that slider over its whole range, and the picture draws the same random variable after n ${rounds} against the slider: a purple dot for the hundred’s average and a green dot for you, at every value that the slider has passed. In both pictures the amber line is the mean that the formulas give, and the amber band reaches one standard deviation to either side of it. A fortune is drawn on a log scale, without a band. Bars: how many of the hundred have each value now. In the table, “its value now” is the value in your game, “what the formulas say” is the mean, the variance and the standard deviation for your sliders after n ${rounds}, and “the hundred gamblers” is the average and the variance of the gamblers’ hundred values. A variance is in squared units. Moving a slider keeps the coins.`;

// One bet on one coin, at any odds. Shared by several labs.
function coin(p, o, f) {
  return {
    outcomes: [
      { name: "heads", chance: p },
      { name: "tails", chance: 1 - p },
    ],
    v: [1 + (o - 1) * f, 1 - f],
  };
}

const two = (p, names = ["heads", "tails"]) => [
  { name: names[0], chance: p },
  { name: names[1], chance: 1 - p },
];
const signed = (x, d = 4) => (Number.isFinite(x) ? (x >= 0 ? "+" : "−") + Math.abs(x).toFixed(d) : x > 0 ? "+∞" : "−∞");
const pc = (x, d = 1) => `${(100 * x).toFixed(d)}%`;

// The race of Part 8 and of the companion posts: three horses and their chances.
export const RACE = { names: ["Ada wins", "Byte wins", "Cobol wins"], chances: [0.5, 0.3, 0.2], odds: [2, 4, 4] };

// Part 8: all the money on the three horses. Cobol gets what the two sliders leave, and at
// least 2%.
export function raceShares(a, b) {
  const most = 0.98;
  const k = a + b > most ? most / (a + b) : 1;
  return [a * k, b * k, 1 - (a + b) * k];
}

// Many Horses: the stakes a on Ada at odds 1.95 and b on Byte at 3.80, and a reserve.
export function horseFactors(a, b) {
  const reserve = 1 - a - b;
  return [reserve + 1.95 * a, reserve + 3.8 * b, reserve];
}

// Part 10's small world.
export const WORLD = {
  names: ["stocks rise", "stocks stay", "stocks fall"],
  chances: [0.55, 0.2, 0.25],
  stocks: [1.25, 1, 0.75],
  option: [2.5, 0, 0],
};
export function worldFactors(s, o) {
  return WORLD.stocks.map((d, i) => 1 - s - o + s * d + o * WORLD.option[i]);
}

// Bets That Overlap: the six orders of arrival of Ada (0), Byte (1) and Cobol (2). The chance
// of an order is the chance of its winner, times the chance of the second among the rest.
export const ORDERS = (() => {
  const horses = ["Ada", "Byte", "Cobol"];
  const names = [];
  const chances = [];
  const first = [];
  const placed = [];
  for (let i = 0; i < 3; i++) {
    for (let j = 0; j < 3; j++) {
      if (j === i) continue;
      const k = 3 - i - j;
      names.push(`${horses[i]}, ${horses[j]}, ${horses[k]}`);
      chances.push((RACE.chances[i] * RACE.chances[j]) / (1 - RACE.chances[i]));
      first.push(i);
      placed.push(i === 1 || j === 1);
    }
  }
  return { names, chances, first, placed };
})();

// The factor of a race for the stakes w on Byte to win (3.80) and l on Byte to place (1.60),
// with a commission δ on what the race wins as a whole.
export function overlapFactors(w, l, c) {
  return ORDERS.first.map((h, i) => {
    const net = w * ((h === 1 ? 3.8 : 0) - 1) + l * ((ORDERS.placed[i] ? 1.6 : 0) - 1);
    return 1 + (net > 0 ? net * (1 - c) : net);
  });
}

// The stake with the largest growth rate on the bag of days, among the stakes 0%, 5%, 10%
// and so on up to 700%, which are the stakes that Part 9's program tries.
const BAG_BEST = new WeakMap();
export function bagBest(bag) {
  const { extra, bill } = bag;
  if (!BAG_BEST.has(bag)) {
    let top = -Infinity;
    let best = 0;
    for (let i = 0; i <= 140; i++) {
      const f = i / 20;
      let g = 0;
      for (let d = 0; d < extra.length; d++) g += Math.log1p(bill[d] + f * extra[d]);
      if (g > top) {
        top = g;
        best = f;
      }
    }
    BAG_BEST.set(bag, best);
  }
  return BAG_BEST.get(bag);
}

// Part 11.4: the football match of Part 11.3. Three bets: a back of the home team at 2.10, a lay
// of the draw at 3.60 and a lay of the away team at 4.00. The share of a lay is the liability that
// you put up. The commission is taken from what you win in a match as a whole, as in the overlap lab.
export const MATCH = {
  names: ["home win", "draw", "away win"],
  chances: [0.5, 0.22, 0.28],
  backHome: 2.1,
  layDraw: 3.6,
  layAway: 4.0,
};
// What $1 in each bet becomes in each outcome.
const layPays = (oLay) => oLay / (oLay - 1);
export const MATCH_BETS = {
  home: [MATCH.backHome, 0, 0],
  draw: [layPays(MATCH.layDraw), 0, layPays(MATCH.layDraw)],
  away: [layPays(MATCH.layAway), layPays(MATCH.layAway), 0],
};
export function matchFactors(h, d, a, c) {
  return [0, 1, 2].map((i) => {
    const net = h * (MATCH_BETS.home[i] - 1) + d * (MATCH_BETS.draw[i] - 1) + a * (MATCH_BETS.away[i] - 1);
    return 1 + (net > 0 ? net * (1 - c) : net);
  });
}


export const PLAY = {
  // Part 1: the coin at even money. The rows are those of the part's table.
  part1: {
    title: "Play it: the table of this part, toss by toss",
    note:
      labNote("tosses") +
      " The 3D picture shows your own coins at every stake at once: the surface is the mean of the total growth, n μ(f; p), and the lines are what your coins gave at the stakes 5%, 10%, and so on up to 95%.",
    roundWord: "toss",
    rounds: 500,
    landscape: true,
    controls: [
      { key: "p", label: "Chance of heads, p", short: "the chance, p", min: 0.4, max: 0.8, step: 0.01, value: 0.6, fmt: "x2" },
      { key: "f", label: "Stake, f", short: "the stake, f", min: 0, max: 0.95, step: 0.01, value: 0.2, fmt: "x2" },
    ],
    odds: () => 2,
    build({ p, f }) {
      const { outcomes, v } = coin(p, 2, f);
      const w = v.map(Math.log);
      return steadyGame({
        outcomes,
        track: "L",
        rows: [
          { key: "H", tex: "H_k", words: "this toss as a number: 1 for heads, 0 for tails", kind: "round", values: [1, 0] },
          { key: "heads", tex: "H_1 + \\cdots + H_n", words: "the number of heads so far", kind: "sum", values: [1, 0] },
          { key: "V", tex: "V_k", words: "the factor of this toss", kind: "round", values: v },
          { key: "W", tex: "W_k = \\log V_k", words: "the log factor of this toss", kind: "round", values: w },
          { key: "Wbar", tex: "\\overline{W}_n", words: "the average step so far", kind: "average", values: w },
          { key: "L", tex: "L_n = \\log Z_n", words: "your total growth: the log of your multiple", kind: "sum", values: w, deep: true },
          { key: "S", tex: "S_n", words: "your fortune, starting from $1", kind: "product", values: v, unit: "$" },
        ],
      });
    },
  },

  // Part 2: any odds, and the friend's cut γ (the control's key is c), which divides the odds by 1 + γ.
  part2: {
    title: "Play it: any odds, with a cut",
    note:
      labNote("tosses") +
      " The cut γ divides the odds by 1 + γ, and the lab works with the odds after the cut, o/(1 + γ). The 3D picture shows your own coins at every stake at once: the surface is the mean of the total growth, n μ(f; p, o), and the lines are what your coins gave at the stakes 5%, 10%, and so on up to 95%.",
    roundWord: "toss",
    growthName: "μ(f; p, o)",
    rounds: 500,
    landscape: true,
    controls: [
      { key: "p", label: "Chance of a win, p", short: "the chance, p", min: 0.05, max: 0.95, step: 0.01, value: 0.4, fmt: "x2" },
      { key: "o", label: "Odds, o", short: "the odds, o", min: 1.1, max: 6, step: 0.05, value: 3, fmt: "x2" },
      { key: "c", label: "The friend's cut, γ", short: "the cut, γ", min: 0, max: 0.25, step: 0.01, value: 0, fmt: pct },
      { key: "f", label: "Stake, f", short: "the stake, f", min: 0, max: 0.95, step: 0.01, value: 0.1, fmt: "x2" },
    ],
    odds: ({ o, c }) => oddsAfterCut(o, c),
    build({ p, o, c, f }) {
      const net = oddsAfterCut(o, c);
      const { outcomes, v } = coin(p, net, f);
      outcomes[0].name = "a win";
      outcomes[1].name = "a loss";
      const w = v.map(Math.log);
      return steadyGame({
        outcomes,
        track: "L",
        rows: [
          { key: "D", tex: "D_k", words: "what a dollar on this toss brings back", kind: "round", values: [net, 0], unit: "$" },
          { key: "V", tex: "V_k", words: "the factor of this toss", kind: "round", values: v },
          { key: "W", tex: "W_k = \\log V_k", words: "the log factor of this toss", kind: "round", values: w },
          { key: "Wbar", tex: "\\overline{W}_n", words: "the average of your log factors so far", kind: "average", values: w },
          { key: "L", tex: "L_n", words: "your total growth: the log of your multiple", kind: "sum", values: w, deep: true },
          { key: "S", tex: "S_n", words: "your fortune, starting from $1", kind: "product", values: v, unit: "$" },
        ],
      });
    },
  },

  // Part 3: your fortune divided by Kelly's, on the same coins. At a stake of 100% one tail
  // leaves nothing.
  part3: {
    title: "Play it: your ratio to Kelly, toss by toss",
    note:
      labNote("tosses") +
      " The ratio to Kelly is your fortune divided by the fortune of a gambler who stakes the best fraction on the same coins. A ratio is drawn on a log scale, like a fortune. At a stake of 100% the first tail leaves you with nothing, and your line leaves the picture at the bottom.",
    roundWord: "toss",
    rounds: 500,
    fortuneLabel: "Your ratio to Kelly now",
    belowLabel: "Gamblers behind Kelly",
    fortune: (sim, game, n) => fmtFromLog(sim.values[game.trackIndex][0][n]),
    controls: [
      { key: "p", label: "Chance of heads, p", short: "the chance, p", min: 0.5, max: 0.8, step: 0.01, value: 0.6, fmt: "x2" },
      { key: "f", label: "Your stake, f", short: "your stake, f", min: 0, max: 1, step: 0.01, value: 0.5, fmt: "x2" },
    ],
    tiles: [
      { label: "Kelly's stake, f*", value: ({ p }) => pc(kellyAtOdds(p, 2)) },
      { label: "Your growth per toss, minus Kelly's", value: ({ p, f }) => signed(growthAt(f, p, 2) - growthAt(kellyAtOdds(p, 2), p, 2)) },
    ],
    build({ p, f }) {
      const k = kellyAtOdds(p, 2);
      const v = [1 + f, 1 - f];
      const vs = [1 + k, 1 - k];
      const r = [v[0] / vs[0], v[1] / vs[1]];
      return steadyGame({
        outcomes: two(p),
        track: "R",
        rows: [
          { key: "R1", tex: "V_k / V_k^*", words: "what this toss multiplies your ratio by", kind: "round", values: r },
          { key: "S", tex: "S_n", words: "your fortune, starting from $1", kind: "product", values: v, unit: "$" },
          { key: "Sk", tex: "S_n^*", words: "Kelly’s fortune, starting from $1", kind: "product", values: vs, unit: "$" },
          { key: "R", tex: "S_n / S_n^*", words: "your ratio to Kelly", kind: "product", values: r },
        ],
      });
    },
  },

  // Part 4: the largest ratio so far, the frozen gambler, and the climbs.
  part4: {
    title: "Play it: the largest ratio, the frozen gambler and the climbs",
    seed: 1963,
    note:
      labNote("tosses") +
      " The largest ratio and the climbs have no simple formula, so their formula cells are empty. The frozen gambler plays like you until the ratio is r or more for the first time, and bets like Kelly from then on, so that the ratio stays where it is. A climb is counted each time the ratio has gone from 0.5 or less up to 1 or more.",
    roundWord: "toss",
    rounds: 500,
    fortuneLabel: "Your ratio to Kelly now",
    belowLabel: "Gamblers behind Kelly",
    fortune: (sim, game, n) => fmtFromLog(sim.values[game.trackIndex][0][n]),
    controls: [
      { key: "p", label: "Chance of heads, p", short: "the chance, p", min: 0.5, max: 0.8, step: 0.01, value: 0.6, fmt: "x2" },
      { key: "f", label: "Your stake, f", short: "your stake, f", min: 0, max: 0.95, step: 0.01, value: 0.5, fmt: "x2" },
      { key: "r", label: "The level, r", short: "the level, r", min: 1.25, max: 8, step: 0.25, value: 2, fmt: "x2" },
    ],
    tiles: [
      {
        label: "Gamblers whose ratio has been r or more",
        value: ({ r }, { sim, game, n }) => {
          const j = game.rows.findIndex((row) => row.key === "peak");
          return `${sim.values[j].filter((path) => path[n] >= Math.log(r) - 1e-12).length} of 100`;
        },
      },
      {
        label: "The chance of that, and the most it can be, 1/r",
        value: ({ r }, { game, n }) => `${pc(game.theory(n)[game.rows.findIndex((row) => row.key === "F")].stopped)}, at most ${pc(1 / r)}`,
      },
    ],
    build({ p, f, r }) {
      const k = kellyAtOdds(p, 2);
      const ratio = [(1 + f) / (1 + k), (1 - f) / (1 - k)];
      return steadyGame({
        outcomes: two(p),
        track: "R",
        rows: [
          { key: "R1", tex: "V_k / V_k^*", words: "what this toss multiplies your ratio by", kind: "round", values: ratio },
          { key: "R", tex: "S_n / S_n^*", words: "your ratio to Kelly", kind: "product", values: ratio },
          { key: "peak", tex: "\\max_{k \\le n} S_k / S_k^*", words: "the largest ratio that you have had so far", kind: "peak", values: ratio, noTheory: true },
          { key: "F", tex: "F_n", words: "the frozen ratio: yours, stopped at r", kind: "frozen", values: ratio, level: r },
          { key: "M", tex: "M", words: "your climbs from 0.5 to 1 so far", kind: "climbs", values: ratio, from: 0.5, to: 1, noTheory: true },
        ],
      });
    },
  },

  // Part 5: the gap to Kelly at a steady stake, and the learner's guess.
  part5: {
    title: "Play it: the gap to Kelly, and the learner’s guess",
    note:
      labNote("tosses") +
      " The gap is Kelly’s fortune divided by yours, so its log is Kelly’s total growth minus yours. The learner does not know the coin: after n tosses with h heads the guess is (h + 1)/(n + 2), and the stake on heads is twice the guess minus 1. The learner sees the same tosses as you.",
    roundWord: "toss",
    rounds: 500,
    fortuneLabel: "Your gap to Kelly now",
    belowLabel: "Gamblers ahead of Kelly",
    fortune: (sim, game, n) => fmtFromLog(sim.values[game.trackIndex][0][n]),
    controls: [
      { key: "p", label: "Chance of heads, p", short: "the chance, p", min: 0.5, max: 0.8, step: 0.01, value: 0.6, fmt: "x2" },
      { key: "f", label: "Your steady stake, f", short: "your stake, f", min: 0, max: 0.95, step: 0.01, value: 0.3, fmt: "x2" },
    ],
    tiles: [
      { label: "Your shortfall per toss", value: ({ p, f }) => (growthAt(kellyAtOdds(p, 2), p, 2) - growthAt(f, p, 2)).toFixed(4) },
      {
        label: "Tosses until growth and luck are level",
        value: ({ p, f }) => {
          const k = kellyAtOdds(p, 2);
          const m = moments([Math.log((1 + k) / (1 + f)), Math.log((1 - k) / (1 - f))], [p, 1 - p]);
          return m.mean > 1e-12 ? Math.round(m.variance / m.mean ** 2).toLocaleString("en-US") : "–";
        },
      },
    ],
    build({ p, f }) {
      const k = kellyAtOdds(p, 2);
      const gap = [(1 + k) / (1 + f), (1 - k) / (1 - f)];
      const logs = gap.map(Math.log);
      const guess = (h, n) => (h + 1) / (n + 2);
      return steadyGame({
        outcomes: two(p),
        track: "L",
        rows: [
          { key: "G1", tex: "V_k^* / V_k", words: "what this toss multiplies the gap by", kind: "round", values: gap },
          { key: "g", tex: "\\log(V_k^* / V_k)", words: "what this toss adds to the log of the gap", kind: "round", values: logs },
          { key: "L", tex: "L_n^* - L_n", words: "the log of the gap: Kelly’s total growth minus yours", kind: "sum", values: logs },
          { key: "Gn", tex: "G_n", words: "the learner’s guess of the chance of heads", kind: "count", fn: guess },
          { key: "stake", tex: "2G_n - 1", words: "the learner’s stake on heads", kind: "count", fn: (h, n) => 2 * guess(h, n) - 1 },
          { key: "Mn", tex: "\\mu(2G_n - 1)", words: "the growth rate of the learner’s stake", kind: "count", fn: (h, n) => growthAt(2 * guess(h, n) - 1, p, 2) },
        ],
      });
    },
  },

  // Part 6: a fortune that doubles or halves, and the number of plays to a goal.
  part6: {
    title: "Play it: the race to a goal, play by play",
    note:
      labNote("plays") +
      " In this game your fortune doubles with chance p and halves otherwise, like the Kelly gambler’s in the two-thirds game. T(x) is the number of the play on which your fortune is x or more for the first time, and x is d doublings away. A gambler who has not arrived has no T(x) yet, and the hundred’s average appears when all of them have arrived.",
    roundWord: "play",
    rounds: 100,
    newLuckWord: "New luck",
    controls: [
      { key: "p", label: "Chance of a doubling, p", short: "the chance, p", min: 0.5, max: 0.9, step: 1 / 60, value: 2 / 3, fmt: "x3" },
      { key: "d", label: "Doublings to the goal, d", short: "the doublings, d", min: 1, max: 10, step: 1, value: 1, fmt: "int" },
    ],
    tiles: [
      { label: "The goal, x", value: ({ d }) => `$${(2 ** Math.round(d)).toLocaleString("en-US")}` },
      {
        label: "Gamblers who have arrived",
        value: (params, { sim, game, n }) => {
          const j = game.rows.findIndex((row) => row.key === "T");
          return `${sim.values[j].filter((path) => !Number.isNaN(path[n])).length} of 100`;
        },
      },
      { label: "Doublings per play, 2p − 1", value: ({ p }) => (2 * p - 1).toFixed(3) },
    ],
    build({ p, d }) {
      const goal = Math.round(d);
      const edge = 2 * p - 1;
      return steadyGame({
        outcomes: two(p, ["a doubling", "a halving"]),
        track: "S",
        rows: [
          { key: "w", tex: "\\log_2 V_k", words: "what this play adds to the number of doublings", kind: "round", values: [1, -1] },
          { key: "D", tex: "\\log_2 S_n", words: "your doublings so far", kind: "sum", values: [1, -1] },
          { key: "S", tex: "S_n", words: "your fortune, starting from $1", kind: "product", values: [2, 0.5], unit: "$" },
          {
            key: "T",
            tex: "T(x)",
            words: "the number of plays that your race took",
            kind: "hit",
            values: [2, 0.5],
            level: 2 ** goal,
            blank: "not yet",
            theory: () => (edge > 1e-9 ? { mean: goal / edge, variance: (4 * p * (1 - p) * goal) / edge ** 3 } : null),
          },
        ],
      });
    },
  },

  // Part 7: a goal, a deadline, and the best bets against Kelly's.
  part7: {
    title: "Play it: a few tosses to reach $1,000",
    note: "Play moves what you choose under “Play moves”. On the tosses, the picture draws the random variable that you clicked in the table, for each of 100 gamblers: thin lines for the hundred, and the bold green line for you, gambler number 1. On a slider, Play runs that slider over its whole range, and the picture draws the same random variable after n tosses against the slider: a purple dot for the hundred’s average and a green dot for you. The amber line is the mean that the formulas give, and the amber band reaches one standard deviation to either side of it. Here the formulas are sums over every sequence of heads and tails. With the best plan you make Breiman’s bet on every toss: just enough to land on the nearest stepping stone. If your money doesn’t pay for a single ticket any more, you keep it. Kelly stakes the fraction 2p − 1 of the money. After the deadline nobody bets. A variance is in squared units, here dollars squared. Moving a slider keeps the coins.",
    roundWord: "toss",
    rounds: 5,
    sweepRounds: 5,
    fortuneLabel: "Your money now, with the best plan",
    belowLabel: "Gamblers at the goal now",
    fortune: (sim, game, n) => `$${Math.round(sim.values[1][0][n]).toLocaleString("en-US")}`,
    below: (sim, game, n) => {
      const at = (j) => sim.values[j].filter((path) => path[n] >= DEADLINE.goal - 1e-9).length;
      return `${at(1)} best, ${at(2)} Kelly`;
    },
    controls: [
      { key: "p", label: "Chance of heads, p", short: "the chance, p", min: 0.5, max: 0.9, step: 0.01, value: 0.6, fmt: "x2" },
      { key: "m", label: "You start with", short: "the money", min: 100, max: 900, step: 25, value: 500, fmt: "usd" },
      { key: "t", label: "Tosses before the deadline", short: "the deadline", min: 1, max: 5, step: 1, value: 3, fmt: "int" },
    ],
    tiles: [
      { label: "Best chance of reaching $1,000", value: ({ p, m, t }) => pc(bestChance(p, Math.round(t), m)) },
      {
        label: "Kelly’s chance of reaching it",
        value: ({ p, m, t }) => {
          const n = Math.round(t);
          const k = 2 * p - 1;
          let chance = 0;
          for (let h = 0; h <= n; h++) if (m * (1 + k) ** h * (1 - k) ** (n - h) >= DEADLINE.goal - 1e-9) chance += Math.exp(logBinomial(n, h, p));
          return pc(chance);
        },
      },
    ],
    build({ p, m, t }) {
      const deadline = Math.round(t);
      const kelly = 2 * p - 1;
      // Breiman's bet with `left` tosses to go, and nothing if the money buys no ticket any more
      const betOf = (left, money) =>
        money >= DEADLINE.goal || money < DEADLINE.goal / 2 ** left ? 0 : stoneBet(left, money);
      return smallGame({
        outcomes: two(p),
        track: "B",
        rounds: 5,
        rows: [
          { key: "tails", tex: "n - (H_1 + \\cdots + H_n)", words: "the number of tails so far", kind: "state" },
          { key: "B", tex: "S_n", words: "your money, with the best plan", kind: "state", unit: "$" },
          { key: "K", tex: "S_n^*", words: "Kelly’s money on the same tosses", kind: "state", unit: "$" },
        ],
        start: () => ({ n: 0, tails: 0, best: m, kelly: m }),
        step(state, i) {
          if (state.n < deadline) {
            const bet = betOf(deadline - state.n, state.best);
            state.best += i === 0 ? bet : -bet;
            state.kelly *= i === 0 ? 1 + kelly : 1 - kelly;
          }
          if (i === 1) state.tails += 1;
          state.n += 1;
        },
        read: (state) => [state.tails, state.best, state.kelly],
      });
    },
  },

  // Part 8: three horses at the odds 2, 4 and 4, and all your money on them.
  part8: {
    title: "Play it: three horses, and how you split your money",
    note:
      labNote("races") +
      " Ada wins with chance 0.5, Byte with 0.3 and Cobol with 0.2, and the odds are 2, 4 and 4. You bet all your money in every race: a share on Ada, a share on Byte, and the rest on Cobol. If the two sliders add up to more than 98%, the lab shrinks both so that Cobol keeps 2%.",
    roundWord: "race",
    rounds: 500,
    newLuckWord: "New races",
    controls: [
      { key: "a", label: "Your share on Ada", short: "the share on Ada", min: 0.02, max: 0.96, step: 0.01, value: 0.5, fmt: pct },
      { key: "b", label: "Your share on Byte", short: "the share on Byte", min: 0.02, max: 0.96, step: 0.01, value: 0.3, fmt: pct },
    ],
    tiles: [
      { label: "Your share on Cobol", value: ({ a, b }) => pc(raceShares(a, b)[2], 0) },
      { label: "Growth per race", value: ({ a, b }) => signed(moments(raceShares(a, b).map((s, i) => Math.log(s * RACE.odds[i])), RACE.chances).mean) },
      { label: "The most that a split can have", value: () => signed(moments(RACE.chances.map((s, i) => Math.log(s * RACE.odds[i])), RACE.chances).mean) },
    ],
    build({ a, b }) {
      const v = raceShares(a, b).map((s, i) => s * RACE.odds[i]);
      const w = v.map(Math.log);
      return steadyGame({
        outcomes: RACE.names.map((name, i) => ({ name, chance: RACE.chances[i] })),
        track: "L",
        rows: [
          { key: "D", tex: "D_{\\text{Byte}}", words: "what a dollar on Byte brings back", kind: "round", values: [0, RACE.odds[1], 0], unit: "$" },
          { key: "V", tex: "V_k", words: "your factor in this race", kind: "round", values: v },
          { key: "W", tex: "W_k = \\log V_k", words: "the log of that factor", kind: "round", values: w },
          { key: "Wbar", tex: "\\overline{W}_n", words: "the average of your log factors so far", kind: "average", values: w },
          { key: "L", tex: "L_n", words: "your total growth: the log of your multiple", kind: "sum", values: w, deep: true },
          { key: "S", tex: "S_n", words: "your fortune, starting from $1", kind: "product", values: v, unit: "$" },
        ],
      });
    },
  },

  // Part 9: days drawn from the bag of 8,516 days. `data` is { extra, bill }, as fractions.
  part9: {
    title: "Play it: draw days from the bag",
    note:
      labNote("days") +
      " Each day is one slip drawn from the bag of 8,516 days, and put back. A slip carries the extra of its day and the interest of its day, and the factor of the day is 1 + interest + stake × extra. Your stake f is the share of your money in stocks, and above 100% you borrow. The lab plays 1,260 days, which is five years.",
    roundWord: "day",
    rounds: 1260,
    sweepRounds: 1260,
    newLuckWord: "New days",
    controls: [{ key: "f", label: "Stake in stocks, f", short: "the stake, f", min: 0, max: 8, step: 0.05, sweepStep: 0.1, value: 1, fmt: pct }],
    tiles: [
      { label: "Growth per year at your stake", value: ({ f }, { game }) => signed(252 * game.rows[2].m.mean, 3) },
      { label: "Best stake of the bag", value: (params, { game }) => pc(bagBest(game.bag), 0) },
    ],
    build({ f }, data) {
      const y = data.extra;
      const v = y.map((e, i) => 1 + data.bill[i] + f * e);
      const w = v.map(Math.log);
      const game = steadyGame({
        outcomes: y.map((e, i) => ({ name: `${e >= 0 ? "+" : "−"}${Math.abs(100 * e).toFixed(2)}%`, chance: 1 / y.length, i })),
        uniform: true,
        track: "L",
        rows: [
          { key: "Y", tex: "Y_k", words: "the extra of this day", kind: "round", values: y },
          { key: "V", tex: "V_k", words: "the factor of this day: 1 + interest + f × extra", kind: "round", values: v },
          { key: "W", tex: "\\log V_k", words: "the log factor of this day", kind: "round", values: w },
          { key: "sum", tex: "Y_1 + \\cdots + Y_n", words: "the extras so far, added up", kind: "sum", values: y },
          { key: "L", tex: "L_n", words: "your total growth: the log of your multiple", kind: "sum", values: w, deep: true },
          { key: "S", tex: "S_n", words: "your fortune, starting from $1", kind: "product", values: v, unit: "$" },
        ],
      });
      game.bag = data;
      return game;
    },
  },

  // Part 10: the small world with three kinds of year, and a split between savings, stocks
  // and an option.
  part10: {
    title: "Play it: savings, stocks and an option, year by year",
    note:
      labNote("years") +
      " The small world has three kinds of year. Stocks rise to $1.25 with chance 0.55, stay at $1.00 with chance 0.20, and fall to $0.75 with chance 0.25. The option pays $2.50 in a rising year and nothing otherwise. What you put in neither is in savings, which stay as they are. If the two sliders add up to more than 100%, the rest is a loan.",
    roundWord: "year",
    rounds: 200,
    sweepRounds: 50,
    newLuckWord: "New years",
    controls: [
      { key: "s", label: "Share in stocks", short: "the share in stocks", min: 0, max: 1, step: 0.01, value: 0.7, fmt: pct },
      { key: "o", label: "Share in options", short: "the share in options", min: 0, max: 0.5, step: 0.01, value: 0.1, fmt: pct },
    ],
    tiles: [
      { label: "In savings", value: ({ s, o }) => (1 - s - o >= -1e-9 ? pc(Math.max(0, 1 - s - o), 0) : `a loan of ${pc(s + o - 1, 0)}`) },
      { label: "Growth per year", value: ({ s, o }) => signed(moments(worldFactors(s, o).map(Math.log), WORLD.chances).mean) },
    ],
    build({ s, o }) {
      const v = worldFactors(s, o);
      const w = v.map(Math.log);
      return steadyGame({
        outcomes: WORLD.names.map((name, i) => ({ name, chance: WORLD.chances[i] })),
        track: "L",
        rows: [
          { key: "Ds", tex: "D_{\\text{stocks}}", words: "what $1 in stocks becomes this year", kind: "round", values: WORLD.stocks, unit: "$" },
          { key: "Do", tex: "D_{\\text{option}}", words: "what $1 in options becomes this year", kind: "round", values: WORLD.option, unit: "$" },
          { key: "V", tex: "V", words: "your factor for this year", kind: "round", values: v },
          { key: "W", tex: "\\log V", words: "the log of that factor", kind: "round", values: w },
          { key: "L", tex: "L_n", words: "your total growth: the log of your multiple", kind: "sum", values: w, deep: true },
          { key: "S", tex: "S_n", words: "your fortune, starting from $1", kind: "product", values: v, unit: "$" },
        ],
      });
    },
  },

  part11: {
    title: "Play it: backs and lays on a football match, match by match",
    note:
      labNote("matches") +
      " The home team wins with chance 0.5, the match is drawn with chance 0.22, and the away team wins with chance 0.28. You can back the home team at 2.10, lay the draw at 3.60 and lay the away team at 4.00. The share of a lay is the liability that you put up: $1 of it becomes $1.385 or $1.333 if the outcome that you laid doesn’t happen. What you put in no bet stays in your pocket. The commission is taken from what you win in a match as a whole: your winnings minus your stakes, if that is more than nothing.",
    roundWord: "match",
    roundWords: "matches",
    rounds: 500,
    newLuckWord: "New matches",
    controls: [
      { key: "d", label: "Lay the draw at 3.60", short: "the lay of the draw", min: 0, max: 0.5, step: 0.002, value: 0.208, fmt: "pct1" },
      { key: "a", label: "Lay the away team at 4.00", short: "the lay of the away team", min: 0, max: 0.25, step: 0.005, value: 0, fmt: "pct1" },
      { key: "h", label: "Back the home team at 2.10", short: "the back of the home team", min: 0, max: 0.25, step: 0.005, value: 0, fmt: "pct1" },
      { key: "c", label: "Commission on a winning match, δ", short: "the commission, δ", min: 0, max: 0.1, step: 0.01, value: 0, fmt: pct },
    ],
    tiles: [
      { label: "In your pocket", value: ({ h, d, a }) => pc(1 - h - d - a) },
      { label: "Growth per match", value: ({ h, d, a, c }) => signed(moments(matchFactors(h, d, a, c).map(Math.log), MATCH.chances).mean) },
    ],
    build({ h, d, a, c }) {
      const v = matchFactors(h, d, a, c);
      const w = v.map(Math.log);
      return steadyGame({
        outcomes: MATCH.names.map((name, i) => ({ name, chance: MATCH.chances[i] })),
        track: "L",
        rows: [
          { key: "N", tex: "N_{n,2}", words: "the number of draws so far", kind: "sum", values: [0, 1, 0] },
          { key: "Dd", tex: "D_2^{\\text{lay}}", words: "what $1 that you put up in the lay of the draw becomes", kind: "round", values: MATCH_BETS.draw, unit: "$" },
          { key: "Dh", tex: "D_1", words: "what $1 on the home team becomes", kind: "round", values: MATCH_BETS.home, unit: "$" },
          { key: "V", tex: "V_k", words: "your factor in this match", kind: "round", values: v },
          { key: "W", tex: "W_k = \\log V_k", words: "the log of that factor", kind: "round", values: w },
          { key: "L", tex: "L_n", words: "your total growth: the log of your multiple", kind: "sum", values: w, deep: true },
          { key: "S", tex: "S_n", words: "your fortune, starting from $1", kind: "product", values: v, unit: "$" },
        ],
      });
    },
  },

  // Many Horses, One Wallet: the race with the cut, two bets and a reserve.
  horses: {
    title: "Play it: two bets and a reserve, race by race",
    note:
      labNote("races") +
      " Ada wins with chance 0.5, Byte with 0.3 and Cobol with 0.2. The odds are 1.95 on Ada and 3.80 on Byte. What you stake on neither is your reserve, and nobody bets on Cobol here.",
    roundWord: "race",
    rounds: 500,
    newLuckWord: "New races",
    controls: [
      { key: "a", label: "Stake on Ada", short: "the stake on Ada", min: 0, max: 0.4, step: 0.001, sweepStep: 0.004, value: 0.042, fmt: "pct1" },
      { key: "b", label: "Stake on Byte", short: "the stake on Byte", min: 0, max: 0.4, step: 0.001, sweepStep: 0.004, value: 0.065, fmt: "pct1" },
    ],
    tiles: [
      { label: "Your reserve", value: ({ a, b }) => pc(1 - a - b) },
      { label: "Growth per race", value: ({ a, b }) => signed(moments(horseFactors(a, b).map(Math.log), RACE.chances).mean) },
    ],
    build({ a, b }) {
      const v = horseFactors(a, b);
      const w = v.map(Math.log);
      return steadyGame({
        outcomes: RACE.names.map((name, i) => ({ name, chance: RACE.chances[i] })),
        track: "L",
        rows: [
          { key: "N", tex: "N_{\\text{Byte}}", words: "the number of races that Byte has won", kind: "sum", values: [0, 1, 0] },
          { key: "DB", tex: "D_{\\text{Byte}}", words: "what a dollar on Byte brings back", kind: "round", values: [0, 3.8, 0], unit: "$" },
          { key: "DA", tex: "D_{\\text{Ada}}", words: "what a dollar on Ada brings back", kind: "round", values: [1.95, 0, 0], unit: "$" },
          { key: "V", tex: "V_k", words: "your factor in this race", kind: "round", values: v },
          { key: "W", tex: "W_k = \\log V_k", words: "the log of that factor", kind: "round", values: w },
          { key: "L", tex: "L_n", words: "your total growth: the log of your multiple", kind: "sum", values: w, deep: true },
          { key: "S", tex: "S_n", words: "your fortune, starting from $1", kind: "product", values: v, unit: "$" },
        ],
      });
    },
  },

  // Where the Cut Hides: one coin, and odds that carry the cut.
  cut: {
    title: "Play it: the same coin at two prices",
    note: labNote("tosses") + " The cut is in the odds: fair odds for an even bet are 2, and a bookmaker who keeps a cut pays less, 1.91 for example.",
    roundWord: "toss",
    rounds: 500,
    controls: [
      { key: "p", label: "Chance of heads, p", short: "the chance, p", min: 0.5, max: 0.7, step: 0.01, value: 0.55, fmt: "x2" },
      { key: "o", label: "Odds, o", short: "the odds, o", min: 1.7, max: 2.2, step: 0.01, value: 2, fmt: "x2" },
      { key: "f", label: "Stake, f", short: "the stake, f", min: 0, max: 0.5, step: 0.005, value: 0.1, fmt: "pct1" },
    ],
    odds: ({ o }) => o,
    build({ p, o, f }) {
      const { outcomes, v } = coin(p, o, f);
      const w = v.map(Math.log);
      return steadyGame({
        outcomes,
        track: "L",
        rows: [
          { key: "D", tex: "D_k", words: "what a dollar on heads brings back", kind: "round", values: [o, 0], unit: "$" },
          { key: "V", tex: "V_k", words: "the factor of this toss", kind: "round", values: v },
          { key: "W", tex: "W_k", words: "the log factor of this toss", kind: "round", values: w },
          { key: "Wbar", tex: "\\overline{W}_n", words: "the average of your log factors so far", kind: "average", values: w },
          { key: "L", tex: "L_n", words: "your total growth: the log of your multiple", kind: "sum", values: w, deep: true },
          { key: "S", tex: "S_n", words: "your fortune, starting from $1", kind: "product", values: v, unit: "$" },
        ],
      });
    },
  },

  // Bets That Overlap: Byte to win and Byte to place, over the six orders of arrival.
  overlap: {
    title: "Play it: a win bet and a place bet on the same horse",
    note:
      labNote("races") +
      " A race ends in one of six orders of arrival. Byte to win pays 3.80 if Byte is first, and Byte to place pays 1.60 if Byte is first or second. What you stake on neither stays in your pocket. The commission is taken from what you win in a race as a whole: your winnings minus your stakes, if that is more than nothing.",
    roundWord: "race",
    rounds: 500,
    newLuckWord: "New races",
    controls: [
      { key: "w", label: "Stake on Byte to win", short: "the win stake", min: 0, max: 0.3, step: 0.005, value: 0.025, fmt: "pct1" },
      { key: "l", label: "Stake on Byte to place", short: "the place stake", min: 0, max: 0.6, step: 0.005, value: 0.11, fmt: "pct1" },
      { key: "c", label: "Commission on a winning race, δ", short: "the commission, δ", min: 0, max: 0.2, step: 0.01, value: 0, fmt: pct },
    ],
    tiles: [
      { label: "In your pocket", value: ({ w, l }) => pc(1 - w - l) },
      { label: "Growth per race", value: ({ w, l, c }) => signed(moments(overlapFactors(w, l, c).map(Math.log), ORDERS.chances).mean) },
    ],
    build({ w, l, c }) {
      const v = overlapFactors(w, l, c);
      const logs = v.map(Math.log);
      const win = ORDERS.first.map((h) => (h === 1 ? 3.8 : 0));
      const place = ORDERS.placed.map((yes) => (yes ? 1.6 : 0));
      return steadyGame({
        outcomes: ORDERS.names.map((name, i) => ({ name, chance: ORDERS.chances[i] })),
        track: "L",
        rows: [
          { key: "Dw", tex: "D_{\\text{win}}", words: "what a dollar on Byte to win brings back", kind: "round", values: win, unit: "$" },
          { key: "Dp", tex: "D_{\\text{place}}", words: "what a dollar on Byte to place brings back", kind: "round", values: place, unit: "$" },
          { key: "both", tex: "D_{\\text{win}} + D_{\\text{place}}", words: "a dollar on each", kind: "round", values: win.map((x, i) => x + place[i]), unit: "$" },
          { key: "V", tex: "V", words: "your factor for this race", kind: "round", values: v },
          { key: "W", tex: "W = \\log V", words: "the log of that factor", kind: "round", values: logs },
          { key: "L", tex: "L_n", words: "your total growth: the log of your multiple", kind: "sum", values: logs, deep: true },
          { key: "S", tex: "S_n", words: "your fortune, starting from $1", kind: "product", values: v, unit: "$" },
        ],
      });
    },
  },

  // Kelly and Markowitz: the return of a toss, its log, and the rule of thumb between them.
  meanvar: {
    title: "Play it: the return, its log, and the rule of thumb",
    note: labNote("tosses") + " The rule of thumb says that the mean of the log factor is close to the mean of the return minus half the mean of its square.",
    roundWord: "toss",
    rounds: 500,
    controls: [
      { key: "p", label: "Chance of heads, p", short: "the chance, p", min: 0.5, max: 0.8, step: 0.01, value: 0.6, fmt: "x2" },
      { key: "f", label: "Stake, f", short: "the stake, f", min: 0, max: 0.95, step: 0.01, value: 0.2, fmt: "x2" },
    ],
    odds: () => 2,
    tiles: [
      {
        label: "Mean of X minus half the mean of its square",
        value: ({ p, f }) => signed((2 * p - 1) * f - 0.5 * f * f),
      },
    ],
    build({ p, f }) {
      const x = [f, -f];
      const w = x.map((r) => Math.log1p(r));
      return steadyGame({
        outcomes: two(p),
        track: "L",
        rows: [
          { key: "X", tex: "X", words: "your return on this toss", kind: "round", values: x },
          { key: "W", tex: "W = \\log(1 + X)", words: "the log factor of this toss", kind: "round", values: w },
          { key: "Wbar", tex: "\\overline{W}_n", words: "the average of your log factors so far", kind: "average", values: w },
          { key: "L", tex: "L_n", words: "your total growth: the log of your multiple", kind: "sum", values: w, deep: true },
          { key: "S", tex: "S_n", words: "your fortune, starting from $1", kind: "product", values: x.map((r) => 1 + r), unit: "$" },
        ],
      });
    },
  },
};

// What a lab's tiles show about the bet itself: the growth rate of the stake, the best stake
// and the brink. `o` is the odds after any cut.
export function betSummary(p, o, f) {
  return {
    growth: growthAt(f, p, o),
    best: kellyAtOdds(p, o),
    brink: criticalAtOdds(p, o),
    bestGrowth: growthAt(kellyAtOdds(p, o), p, o),
  };
}
