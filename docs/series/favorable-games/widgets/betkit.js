// betkit.js: the rules of the game that opens Part 1.1, as pure functions. No DOM, so node can
// play it (check_betgame.mjs). betgame.js draws it.
//
// A game is a list of coins that is fixed when the game starts, and hidden: the reader's bets
// can't change it, and Kelly plays the same coins. A share is a share of what the player holds
// at that moment.

import { mulberry32 } from "./favkit.js";

export const RULES = { money: 25, chance: 0.6, tosses: 100, kelly: 0.2, least: 0.01 };

// A new game: its coins (1 for heads), the reader's money after every toss so far, and the
// shares that they bet.
export function newGame(seed, rules = RULES) {
  const rand = mulberry32(seed);
  const coins = Array.from({ length: rules.tosses }, () => (rand() < rules.chance ? 1 : 0));
  return { rules, seed, coins, money: [rules.money], shares: [] };
}

export const tossesSoFar = (game) => game.shares.length;
export const moneyNow = (game) => game.money[game.money.length - 1];
export const isBroke = (game) => moneyNow(game) === 0;
export const isOver = (game) => isBroke(game) || tossesSoFar(game) >= game.rules.tosses;
export const headsSoFar = (game) => game.coins.slice(0, tossesSoFar(game)).reduce((a, b) => a + b, 0);

// What a bet of this share leaves after one toss. Less than a cent is nothing.
function after(money, share, head, rules) {
  const left = money * (head ? 1 + share : 1 - share);
  return left < rules.least ? 0 : left;
}

// Bet a share of the money on the next toss, up to `times` times. Changes the game, and gives
// the tosses that were played, each with what it won (or, below 0, lost).
export function bet(game, share, times = 1) {
  const played = [];
  for (let i = 0; i < times && !isOver(game); i++) {
    const head = game.coins[tossesSoFar(game)];
    const before = moneyNow(game);
    const now = after(before, share, head, game.rules);
    game.money.push(now);
    game.shares.push(share);
    played.push({ head: head === 1, won: now - before });
  }
  return played;
}

// The money of a gambler who bets the same share on every toss of these coins.
export function steady(coins, share, rules = RULES) {
  const path = [rules.money];
  for (const head of coins) path.push(after(path[path.length - 1], share, head, rules));
  return path;
}

// The toss on which a path of money reaches 0, or null.
export function brokeAt(path) {
  const k = path.indexOf(0);
  return k < 0 ? null : k;
}

// How a finished game went, against Kelly on the same coins.
export function result(game) {
  const kelly = steady(game.coins, game.rules.kelly, game.rules);
  const allIn = steady(game.coins, 1, game.rules);
  const you = moneyNow(game);
  const theirs = kelly[kelly.length - 1];
  const level = Math.abs(you - theirs) < 1e-9 * Math.max(1, theirs);
  return {
    kelly,
    allInBroke: brokeAt(allIn),
    allInEnd: allIn[allIn.length - 1],
    heads: game.coins.reduce((a, b) => a + b, 0),
    how: isBroke(game) ? "broke" : level ? "level" : you > theirs ? "ahead" : "behind",
  };
}

// --- words --------------------------------------------------------------------------------------

export function fmtMoney(x) {
  if (x >= 1e6) return "$" + Number((x / 1e6).toPrecision(3)).toLocaleString("en-US") + " million";
  if (x >= 1000) return "$" + Math.round(x).toLocaleString("en-US");
  return "$" + x.toFixed(2);
}

// a ratio above 1 as a reader would say it: 1.01, 3.4, 12
const times = (x) => x.toFixed(x < 2 ? 2 : x < 10 ? 1 : 0);

// What the lab says when a game is over.
export function verdict(game) {
  const r = result(game);
  const theirs = fmtMoney(r.kelly[r.kelly.length - 1]);
  if (r.how === "broke")
    return `You went broke on toss ${tossesSoFar(game)}. Kelly could go on, and ended with ${theirs}.`;
  if (r.how === "level") return "You bet as Kelly did on every toss, so you ended level.";
  if (r.how === "ahead")
    return `You ended ahead of Kelly this time, with ${times(moneyNow(game) / r.kelly[r.kelly.length - 1])} times as much money. In a game of ${game.rules.tosses} tosses luck can do that. Play again, and see how often you end ahead, and by how much.`;
  return "Kelly ended ahead of you, on the same heads and tails. Only the bets were different.";
}

// The count over the games of this visit. A game that went broke is one that Kelly won.
export function tally(results) {
  const count = (how) => results.filter((r) => r === how).length;
  const parts = [`Games so far: ${results.length}`, `ahead of Kelly: ${count("ahead")}`];
  if (count("level")) parts.push(`level: ${count("level")}`);
  if (count("broke")) parts.push(`broke: ${count("broke")}`);
  return parts.join(", ") + ".";
}
