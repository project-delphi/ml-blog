// Checks Part 3's lab, "Watch the mean escape": the line, the gambler and the tiles at every
// setting, against a second calculation that follows the gamblers toss by toss, and every
// number that the post quotes from the lab. The lab is crowdLab() in crowdlab.js. Part 3.1
// shows it with the all-in crowd only, and Part 3.2 with both crowds.
//   node series/favorable-games/widgets/check_part3.mjs
import * as K from "./favkit.js";

let fails = 0;
let checks = 0;
function ok(cond, what) {
  checks++;
  if (!cond) {
    fails++;
    if (fails <= 30) console.log(`FAIL ${what}`);
  }
}
const near = (a, b, tol = 1e-9) => Math.abs(a - b) <= tol * Math.max(1, Math.abs(b));
const KINDS = ["allin", "doubling"];
const NMAX = 5; // the toss slider runs 0..5
const LAST = 16; // the lower panel shows 16 tosses
const RANGE = { allin: [0, 14], doubling: [-33, 5] }; // the upper panel's scale

// --- a second calculation ------------------------------------------------------------------
// Gambler g's luck is their place in the line: with u = (g - 0.5)/1000, toss k continues the
// run exactly when u < stay^k. Follow the money toss by toss, without the closed forms.
function follow(kind, g, last) {
  const u = (g - 0.5) / K.CROWD;
  const stay = kind === "allin" ? 0.6 : 0.5;
  const path = [kind === "allin" ? 1 : 0];
  let left = u; // the place, rescaled to 0..1 among those still in their run
  let running = true;
  let mine = 1;
  let kelly = 1;
  let money = 0;
  let bet = 1;
  for (let k = 1; k <= last; k++) {
    const goesOn = running && left < stay;
    if (kind === "allin") {
      if (running) {
        mine = goesOn ? mine * 2 : 0;
        kelly *= goesOn ? 1.2 : 0.8;
      }
      path.push(mine / kelly);
    } else {
      if (running) {
        money += goesOn ? -bet : bet;
        bet *= 2;
      }
      path.push(money);
    }
    if (goesOn) left /= stay;
    running = goesOn;
  }
  return path;
}

for (const kind of KINDS) {
  for (let g = 1; g <= K.CROWD; g++) {
    const want = follow(kind, g, LAST);
    const got = K.crowdPath(kind, g, LAST);
    ok(got.length === LAST + 1 && got.every((v, n) => near(v, want[n])), `${kind}: gambler ${g} toss by toss`);
    ok(got[LAST] === K.crowdLongRun(kind), `${kind}: gambler ${g} reaches the long run within the ${LAST} tosses shown`);
    for (let n = 0; n <= NMAX; n++) {
      const blocks = K.crowdBlocks(kind, n);
      const mine = blocks.find((b) => b.from <= (g - 0.5) / K.CROWD && (g - 0.5) / K.CROWD < b.to);
      ok(mine && mine.value === got[n], `${kind} n=${n}: the dot of gambler ${g} sits on their block`);
      const t = K.crowdTiles(kind, n, g);
      ok(Object.values(t).every((s) => /^[+−]?\$?[\d.,]+$/.test(s) && s.length <= 10), `${kind} n=${n} g=${g}: tiles ${JSON.stringify(t)}`);
    }
  }
  for (let n = 0; n <= LAST; n++) {
    const blocks = K.crowdBlocks(kind, n);
    const area = blocks.reduce((s, b) => s + (b.to - b.from) * b.value, 0);
    ok(near(area, K.crowdMean(kind), 1e-9), `${kind} n=${n}: the area is the mean (${area})`);
    ok(blocks[0].from === 0 && blocks[0].to === blocks[1].from && blocks[1].to === 1, `${kind} n=${n}: the blocks fill the line`);
  }
  const [lo, hi] = RANGE[kind];
  for (let n = 0; n <= NMAX; n++) {
    ok(K.crowdBlocks(kind, n).every((b) => b.value >= lo && b.value <= hi), `${kind} n=${n}: the blocks fit the panel`);
  }
}

// --- what the post tells the reader they will see --------------------------------------------
const tiles = (kind, n, g) => K.crowdTiles(kind, n, g);
// "say what will happen to the width of the block, to its height and to the mean. Only the
// mean stays where it is."
for (let n = 1; n <= NMAX; n++) {
  const [a, b] = [K.crowdBlocks("allin", n - 1)[0], K.crowdBlocks("allin", n)[0]];
  ok(b.to < a.to && b.value > a.value && tiles("allin", n, 300).mean === "1", `n=${n}: narrower, taller, mean 1`);
}
// "Number 300 has 1.667 times Kelly's money after one toss, and 2.778 times after two."
ok(["1.667", "2.778", "0", "0", "0"].every((v, i) => tiles("allin", i + 1, 300).mine === v), "gambler 300");
// "The path climbs for nine tosses, to (5/3)^9 = 99.23 times Kelly's money. The tenth toss takes all of it."
const ten = K.crowdPath("allin", 10, LAST);
ok(ten[9].toFixed(2) === "99.23" && Math.max(...ten) === ten[9] && ten.slice(10).every((v) => v === 0), "gambler 10");
// "After five tosses about 31 gamblers owe $31 each, everybody else is $1 ahead, and the mean
// is $0."
const five = K.crowdBlocks("doubling", 5);
ok(Math.round(1000 * five[0].to) === 31 && five[0].value === -31 && five[1].value === 1, "31 gamblers owe $31 each");
ok(tiles("doubling", 5, 300).mean === "$0" && tiles("doubling", 5, 300).longRun === "+$1", "doubling: mean $0, long run +$1");
// "Number 10 still owes $63 after six tosses. The seventh toss wins, and from then on this
// gambler is $1 ahead too."
const owing = K.crowdPath("doubling", 10, LAST);
ok(owing[6] === -63 && owing.slice(7).every((v) => v === 1), "doubling: gambler 10");
// Part 3.1, step 3: "Mean after n tosses says 1, wherever you put the sliders. Mean of the
// long run says 0." Part 3.2, step 3: "The doubling crowd has $0 along the way and +$1 in the
// long run. The all-in crowd has 1 along the way and 0 in the long run."
for (let n = 0; n <= NMAX; n++) {
  for (let g = 1; g <= K.CROWD; g++) {
    const a = tiles("allin", n, g);
    const d = tiles("doubling", n, g);
    ok(a.mean === "1" && a.longRun === "0", `all-in n=${n} g=${g}: mean 1, long run 0`);
    ok(d.mean === "$0" && d.longRun === "+$1", `doubling n=${n} g=${g}: mean $0, long run +$1`);
  }
}
// the lab opens at gambler 300 after two tosses
ok(JSON.stringify(tiles("allin", 2, 300)) === JSON.stringify({ mean: "1", mine: "2.778", end: "0", longRun: "0" }), "the opening tiles");

console.log(`${checks - fails}/${checks} checks passed`);
process.exit(fails ? 1 : 0);
