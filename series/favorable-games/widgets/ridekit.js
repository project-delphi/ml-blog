// ridekit.js: the maths of the lab on Part 1.5, "One game, and how deep it falls", as pure
// functions. No DOM, so node can check them (check_ridelab.mjs). ridelab.js draws them.
//
// A game is a list of 100 draws, whole numbers from 0 to 9,999, and toss k is a head when its
// draw is below 10,000 p. So one list of draws serves every coin and every stake: a better coin
// turns a few tails into heads, and a stake changes only what each toss is worth.

import { mulberry32, coinGrowth, growthStar } from "./favkit.js";
import { chanceFall, fmtChance } from "./nkit.js";

export const TOSSES = 100;

// The game of the figure on the page: 100 draws of NumPy's default_rng(638), cut to four digits.
export const FIRST = [
  3055, 6722, 7895, 5616, 3078, 3990, 789, 6275, 5088, 201, 988, 4920, 3325, 4488, 431, 9699, 6568, 1428, 297, 1477,
  9755, 6787, 980, 7138, 3741, 2536, 4021, 7746, 218, 8450, 7138, 365, 7086, 8383, 3480, 6399, 5452, 2098, 6437, 9149,
  3382, 305, 4920, 8076, 4212, 8033, 5253, 3710, 7876, 707, 5134, 8670, 3177, 9082, 8584, 8031, 6352, 9495, 8630, 1283,
  8614, 643, 1127, 4558, 1702, 8717, 7613, 4512, 1065, 3237, 4421, 1404, 6147, 5889, 1520, 8456, 642, 397, 8507, 9454,
  9886, 5087, 5682, 2533, 7029, 9059, 8907, 3000, 2137, 4799, 1313, 4811, 8758, 1050, 4025, 5510, 5662, 6768, 6947, 1490,
];

export function newDraws(seed, n = TOSSES) {
  const rand = mulberry32(seed);
  return Array.from({ length: n }, () => Math.floor(10000 * rand()));
}

// The same draws in another order: as many heads as before, on every coin.
export function shuffled(draws, seed) {
  const rand = mulberry32(seed);
  const out = draws.slice();
  for (let i = out.length - 1; i > 0; i--) {
    const j = Math.floor(rand() * (i + 1));
    [out[i], out[j]] = [out[j], out[i]];
  }
  return out;
}

export const headsOf = (draws, p) => draws.map((u) => u < Math.round(10000 * p));

// One dollar, played at the stake f: the money after every toss, the most held so far, and the
// deepest fall, from the toss where the money was at its highest to the toss where it was lowest.
export function play(draws, p, f) {
  const heads = headsOf(draws, p);
  const money = [1];
  const most = [1];
  let top = 0;
  let deepest = { share: 1, from: 0, at: 0 };
  heads.forEach((head, i) => {
    const now = money[i] * (head ? 1 + f : 1 - f);
    money.push(now);
    if (now > money[top]) top = i + 1;
    most.push(money[top]);
    if (now / money[top] < deepest.share - 1e-12) deepest = { share: now / money[top], from: top, at: i + 1 };
  });
  return { heads, count: heads.filter(Boolean).length, money, most, deepest, end: money[money.length - 1] };
}

// --- the chance of ever being down to the share x of the start, in a game without end ---------

// The number t > 0 at which p(1 + f)^-t + (1 - p)(1 - f)^-t = 1, for a stake above 0 with a
// growth rate above 0. With this t the mean of Z^-t stays 1 from toss to toss.
export function fallPower(f, p) {
  const g = (t) => p * Math.exp(-t * Math.log1p(f)) + (1 - p) * Math.exp(-t * Math.log1p(-f)) - 1;
  let hi = 1;
  while (g(hi) < 0) hi *= 2;
  let lo = hi;
  while (g(lo) >= 0 && lo > 1e-12) lo /= 2;
  for (let i = 0; i < 200; i++) {
    const mid = (lo + hi) / 2;
    if (g(mid) < 0) lo = mid;
    else hi = mid;
  }
  return (lo + hi) / 2;
}

// Follow every game for N tosses and take out those that reach x. The mean of Z^-t over all games,
// stopped where they reach x, is 1 for ever, so what the stopped games do not yet make up belongs
// to the games that are still to fall. They overshoot the line like the ones before them, so the
// chance in the long run is the chance so far, divided by the share of the mean so far.
export function everDown(f, p, x, N = 1500) {
  if (f <= 0) return { p: 0, q: 1 };
  if (coinGrowth(f, p) <= 1e-12) return { p: 1, q: 0 };
  const t = fallPower(f, p);
  const a = Math.log1p(f);
  const b = Math.log1p(-f);
  const lx = Math.log(x) + 1e-12;
  const dist = new Float64Array(N + 2);
  dist[0] = 1;
  let lo = 0;
  let hi = 0;
  let fell = 0;
  let share = 0;
  for (let n = 1; n <= N; n++) {
    const need = Math.max(0, Math.floor((lx - n * b) / (a - b)) + 1);
    hi += 1;
    for (let h = hi; h >= lo; h--) {
      const chance = p * (h > 0 ? dist[h - 1] : 0) + (1 - p) * dist[h];
      if (h < need) {
        fell += chance;
        share += chance * Math.exp(-t * (h * a + (n - h) * b));
        dist[h] = 0;
      } else dist[h] = chance;
    }
    if (need > lo) lo = need;
    if (hi < lo) hi = lo;
    while (hi > lo && dist[hi] < 1e-300) dist[hi--] = 0;
  }
  const ever = Math.min(1, fell / share);
  return { p: ever, q: 1 - ever };
}

// --- the tiles -------------------------------------------------------------------------------

export const fmtMoney = (x) => {
  if (x >= 1e6) return "$" + Number((x / 1e6).toPrecision(3)).toLocaleString("en-US") + " million";
  if (x >= 1000) return "$" + Math.round(x).toLocaleString("en-US");
  if (x >= 0.01) return "$" + x.toFixed(2);
  return "less than a cent";
};
export const fmtShare = (v) => (v >= 0.995 ? "100%" : v >= 0.0995 ? `${Math.round(100 * v)}%` : v >= 0.001 ? `${(100 * v).toPrecision(2)}%` : "less than 0.1%");
const near = (c) => (c.q > 0 && c.q < 0.005 ? "above 0.99" : fmtChance({ ...c, logp: Math.log(c.p), logq: Math.log(c.q) }));

// What the four tiles say: the deepest fall of the game that is drawn, and three numbers that
// count every game that could be played.
export function tiles(draws, p, f) {
  const { deepest } = play(draws, p, f);
  const growth = coinGrowth(f, p) / growthStar(p);
  return {
    fall: { value: deepest.at === 0 ? "none" : `to ${fmtShare(deepest.share)}`, hint: deepest.at === 0 ? " " : `of the most held, from toss ${deepest.from} to toss ${deepest.at}` },
    most: { value: near(chanceFall(TOSSES, f, p, 0.5, TOSSES)), hint: `within ${TOSSES} tosses` },
    start: { value: near(everDown(f, p, 0.5)), hint: "in a game without end" },
    growth: { value: growth < 0 ? "it shrinks" : `${Math.round(100 * growth)}%`, hint: growth < 0 ? "past the brink" : "of the best growth rate" },
  };
}
