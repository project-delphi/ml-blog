// The model of the lab on the page "Count the Heads". No drawing here, so that node can check it.
//
// You stake as Kelly would on a coin that lands heads with chance g: at even money that is 2g - 1.
// Beside you bets the learner of Part 5.3, who guesses the chance of a head as (h + 1)/(n + 2) after
// h heads in n tosses, and stakes as Kelly would if the guess were right. After h heads in n tosses,
// in any order, the learner holds
//
//     1 / ((n + 1) binom(n, h, g))
//
// times your money (Part 5.3, "An exact formula for the gap to the learner", upside down). If the coin
// is what you think, you are the Kelly gambler, and the chance that anybody ever holds r times your
// money is at most 1/r (Part 4.2). So the test stops you when the learner's lead reaches the bar r.

import { logBinomPmf, mulberry32 } from "./favkit.js";

export const TOSSES = 1000; // the length of a game in the lab
export const GAMES = 100; // the games that the picture draws
export const BELIEFS = [0.55, 0.6, 0.7]; // g: the chance of heads that you believe in, and stake by
export const TRUTHS = [0.4, 0.5, 0.55, 0.6, 0.65, 0.7]; // p: the chance of heads of the coin that is tossed
export const BARS = [10, 20, 100]; // r: how many times your money the learner must hold
export const SDS = 2; // the other rule: the count of heads is this many standard deviations from the middle
export const FLOOR = 0.01; // the lowest lead that the picture draws: within TOSSES the learner never falls below it

// The log of the learner's money over yours, after h heads in n tosses.
export const logLead = (n, h, g) => -Math.log(n + 1) - logBinomPmf(n, h, g);

// The learner's guess for a head before toss n + 1, and what one toss does to the lead.
export const guess = (n, h) => (h + 1) / (n + 2);
export const leadFactor = (n, h, g, head) => (head ? guess(n, h) / g : (1 - guess(n, h)) / (1 - g));

// The distance of the count from the middle, in standard deviations of the coin that you believe in.
export const sdsOff = (n, h, g) => (h - n * g) / Math.sqrt(n * g * (1 - g));

// The two rules. Each says whether the game stops after h heads in n tosses.
const TINY = 1e-12;
export const learnerRule = (g, bar) => {
  const need = Math.log(bar) - TINY;
  return (n, h) => logLead(n, h, g) >= need;
};
export const sdRule = (g, sds = SDS, from = 1) => (n, h) => n >= from && Math.abs(h - n * g) >= sds * Math.sqrt(n * g * (1 - g)) - TINY;
// A third one, for the page: your own money, at the stake f, is down to 1/bar of the start.
export const moneyRule = (f, bar) => {
  const up = Math.log1p(f);
  const down = Math.log1p(-f);
  const need = -Math.log(bar) + TINY;
  return (n, h) => h * up + (n - h) * down <= need;
};

// The counts that stop you after n tosses: `low` heads or fewer, or `high` heads or more. A side that
// cannot stop you yet has low = -1 or high = n + 1.
export function stopCounts(n, g, rule) {
  const mid = n * g;
  let low = -1;
  let high = n + 1;
  for (let h = 0; h <= n; h++) {
    if (!rule(n, h)) continue;
    if (h < mid) low = h;
    else if (high > n) high = h;
  }
  return { low, high };
}

// The chance that the rule has stopped the game by toss n, for n = 0 to `tosses`, on a coin that lands
// heads with chance p. Exact: it follows the chance of every count of heads that has not stopped yet.
export function stoppedBy(p, rule, tosses = TOSSES) {
  let alive = new Float64Array(tosses + 2);
  alive[0] = 1;
  const out = new Float64Array(tosses + 1);
  let done = 0;
  for (let n = 1; n <= tosses; n++) {
    const next = new Float64Array(tosses + 2);
    for (let h = 0; h < n; h++) {
      const a = alive[h];
      if (a === 0) continue;
      next[h] += a * (1 - p);
      next[h + 1] += a * p;
    }
    for (let h = 0; h <= n; h++) {
      if (next[h] > 0 && rule(n, h)) {
        done += next[h];
        next[h] = 0;
      }
    }
    alive = next;
    out[n] = done;
  }
  return out;
}

// The first toss by which a share of the games has stopped, or 0 if that never happens in the curve.
export function tossOfShare(curve, share = 0.5) {
  for (let n = 1; n < curve.length; n++) if (curve[n] >= share) return n;
  return 0;
}

// The chance that one look, after exactly n tosses, stops a game on a coin with chance p.
export function oneLook(n, p, rule) {
  let sum = 0;
  for (let h = 0; h <= n; h++) if (rule(n, h)) sum += Math.exp(logBinomPmf(n, h, p));
  return sum;
}

// The games of the picture. Each game has its own stream of luck, and a toss is a head when its number is
// below p. So a change of what you believe keeps the tosses, and a higher p turns tails into heads.
// For each game: the count of heads after every toss, and the first toss at which each rule stops it
// (0 if it never does).
export function games(g, p, bar, { count = GAMES, tosses = TOSSES, seed = 1961 } = {}) {
  const learner = learnerRule(g, bar);
  const sd = sdRule(g);
  const out = [];
  for (let i = 0; i < count; i++) {
    const rand = mulberry32(seed + 7919 * i);
    const heads = new Int16Array(tosses + 1);
    let h = 0;
    let byLearner = 0;
    let bySd = 0;
    for (let n = 1; n <= tosses; n++) {
      if (rand() < p) h++;
      heads[n] = h;
      if (!byLearner && learner(n, h)) byLearner = n;
      if (!bySd && sd(n, h)) bySd = n;
    }
    out.push({ heads, byLearner, bySd });
  }
  return out;
}

// What the tiles say, for a belief g, a coin p and a bar.
export function summary(g, p, bar, tosses = TOSSES) {
  const learner = stoppedBy(p, learnerRule(g, bar), tosses);
  const sd = stoppedBy(p, sdRule(g), tosses);
  return {
    right: Math.abs(g - p) < 1e-12,
    bound: 1 / bar,
    learner,
    sd,
    learnerEnd: learner[tosses],
    sdEnd: sd[tosses],
    learnerHalf: tossOfShare(learner),
    sdHalf: tossOfShare(sd),
  };
}

// --- how the lab prints ----------------------------------------------------------------------------
// A chance as "games in 100", with one decimal below 10.
export function fmtIn100(v) {
  const x = 100 * v;
  if (x >= 100 - 1e-9) return "100";
  if (x >= 99.95) return "more than 99.9";
  if (x >= 99.5) return x.toFixed(1);
  if (x >= 9.95) return String(Math.round(x));
  if (x < 0.05) return "fewer than 0.1";
  return String(Number(x.toFixed(1)));
}
// The learner's lead: "×0.46", "×22.3", "×1,940", "×3.1 × 10⁷".
const SUP = { "-": "⁻", 0: "⁰", 1: "¹", 2: "²", 3: "³", 4: "⁴", 5: "⁵", 6: "⁶", 7: "⁷", 8: "⁸", 9: "⁹" };
// a whole number as raised digits: -11 becomes ⁻¹¹
export const raised = (e) =>
  String(e)
    .split("")
    .map((c) => SUP[c])
    .join("");
// A small number in two digits, as 1.0 × 10⁻¹¹.
export function fmtTiny(v) {
  let e = Math.floor(Math.log10(v));
  let m = v / Math.pow(10, e);
  if (m >= 9.95) {
    m = 1;
    e += 1;
  }
  return `${m.toFixed(1)} × 10${raised(e)}`;
}
export function fmtLeadOf(log) {
  const x = Math.exp(log);
  if (log > Math.log(1e6)) {
    let e = Math.floor(log / Math.LN10);
    let m = Math.exp(log - e * Math.LN10);
    if (m >= 9.95) {
      m = 1;
      e += 1;
    }
    return `×${m.toFixed(1)} × 10${raised(e)}`;
  }
  if (x >= 100) return `×${Math.round(x).toLocaleString("en-US")}`;
  if (x >= 10) return `×${x.toFixed(1)}`;
  if (x >= 0.1) return `×${x.toFixed(2)}`;
  return `×${x.toPrecision(2)}`;
}
