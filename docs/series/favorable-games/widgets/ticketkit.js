// ticketkit.js: the rules of the game of Part 7.2, as pure functions. No DOM, so node can play it
// (check_ticketgame.mjs). ticketgame.js draws it.
//
// The reader needs $1,000, and there is time for three tosses. The coins are fixed when a game
// starts, and hidden. A ticket is a sequence of the three tosses. "The tickets that you own" with
// a bet are the sequences on which you win if you make this bet now and play Breiman's bets
// afterwards, which is as well as anybody can play.

import { mulberry32, bestChance, mostToBet, stoneBet, binomialEndpoints, fmtDollars } from "./favkit.js";

export const RULES = { goal: 1000, tosses: 3, chance: 0.6, start: 500, least: 150, most: 950, startStep: 50, betStep: 10 };

export function newGame(seed, start = RULES.start, rules = RULES) {
  const rand = mulberry32(seed);
  const coins = Array.from({ length: rules.tosses }, () => (rand() < rules.chance ? 1 : 0));
  return { rules, seed, coins, money: [start], bets: [] };
}

export const tossesMade = (game) => game.bets.length;
export const tossesLeft = (game) => game.rules.tosses - game.bets.length;
export const moneyNow = (game) => game.money[game.money.length - 1];
export const record = (game) => game.coins.slice(0, tossesMade(game)).map((c) => (c ? "H" : "T")).join("");
export const ticketPrice = (game) => game.rules.goal / 2 ** tossesLeft(game);
export const isThere = (game) => moneyNow(game) >= game.rules.goal;
// Over at the goal, and as soon as the money buys no ticket any more. (With no toss left a
// ticket costs the goal itself.)
export const isOver = (game) => isThere(game) || moneyNow(game) < ticketPrice(game);

const cents = (x) => Math.round(100 * x) / 100;
export const mostNow = (game) => (isOver(game) ? 0 : mostToBet(moneyNow(game), game.rules.goal));
export const breimansBet = (game) => (isOver(game) ? 0 : cents(stoneBet(tossesLeft(game), moneyNow(game), game.rules.goal)));
export const bestNow = (game) => bestChance(game.rules.chance, tossesLeft(game), moneyNow(game), game.rules.goal);

// All the sequences of n tosses, the ones with the fewest tails first.
export function sequences(n) {
  const all = Array.from({ length: 2 ** n }, (_, i) =>
    Array.from({ length: n }, (_, k) => ((i >> (n - 1 - k)) & 1 ? "T" : "H")).join("")
  );
  const tails = (s) => s.split("T").length - 1;
  return all.sort((a, b) => tails(a) - tails(b) || (a < b ? -1 : 1));
}

// The sequences of the n tosses that are left with which this money wins, by Breiman's bets.
export function wins(n, money, goal = RULES.goal) {
  if (money >= goal) return sequences(n);
  if (n === 0 || money <= 0) return [];
  const bet = cents(stoneBet(n, money, goal));
  return [...wins(n - 1, money + bet, goal).map((s) => "H" + s), ...wins(n - 1, money - bet, goal).map((s) => "T" + s)];
}

// The tickets that you own if you bet this much on heads now, as sequences of all the tosses.
export function owned(game, bet) {
  const n = tossesLeft(game);
  const money = moneyNow(game);
  const goal = game.rules.goal;
  const so = record(game);
  if (isThere(game)) return sequences(n).map((s) => so + s);
  if (n === 0) return [];
  return [
    ...wins(n - 1, money + bet, goal).map((s) => so + "H" + s),
    ...wins(n - 1, money - bet, goal).map((s) => so + "T" + s),
  ];
}

// The chance of a sequence that begins with the tosses made so far, from here on.
function chanceOf(game, name) {
  const p = game.rules.chance;
  return [...name.slice(tossesMade(game))].reduce((c, letter) => c * (letter === "H" ? p : 1 - p), 1);
}

// Every ticket of the game: can it still come up, do you own it with this bet, and how likely is
// it from here on?
export function tickets(game, bet) {
  const mine = new Set(owned(game, bet));
  const so = record(game);
  return sequences(game.rules.tosses).map((name) => {
    const alive = name.startsWith(so);
    return { name, alive, owned: alive && mine.has(name), chance: alive ? chanceOf(game, name) : 0 };
  });
}

export const chanceNow = (game, bet) => tickets(game, bet).reduce((sum, t) => sum + (t.owned ? t.chance : 0), 0);

// The stepping stones with this many tosses left, in dollars.
export const stones = (n, goal = RULES.goal) => binomialEndpoints(n).map((e) => goal * e);
export const onStone = (money, n, goal = RULES.goal) => stones(n, goal).some((s) => Math.abs(s - money) < 1e-9);

// Bet this much on heads, and toss the coin. Changes the game.
export function toss(game, bet) {
  const head = game.coins[tossesMade(game)] === 1;
  const now = moneyNow(game) + (head ? bet : -bet);
  game.bets.push(bet);
  game.money.push(now);
  return { head, bet };
}

// --- words ---------------------------------------------------------------------------------------

const COUNT = ["no toss", "one toss", "two tosses", "three tosses"];
export const leftWords = (n) => `${COUNT[n]} left`;

// What the last toss did, in a pair: the bold word, and the rest of the sentence.
export function tossWords(last) {
  const face = last.head ? "Heads." : "Tails.";
  if (last.bet === 0) return [face, "You had no bet on this toss."];
  return [face, `You ${last.head ? "win" : "lose"} ${fmtDollars(last.bet)}.`];
}

// Where the game stands, after the words about the last toss.
export function standWords(game) {
  const n = tossesLeft(game);
  const money = fmtDollars(moneyNow(game));
  if (isThere(game)) return `You hold ${money}. You are at the goal!`;
  if (moneyNow(game) === 0) return "You hold $0, and the game is lost.";
  if (isOver(game))
    return n === 0
      ? `You hold ${money}, and there is no toss left. The game is lost.`
      : `You hold ${money} with ${leftWords(n)}, and a ticket costs ${fmtDollars(ticketPrice(game))}. So you can't get there any more.`;
  return `You hold ${money} with ${leftWords(n)}, and a ticket costs ${fmtDollars(ticketPrice(game))}.`;
}

export const tally = (results) => `Games so far: ${results.length}, at the goal: ${results.filter(Boolean).length}.`;
