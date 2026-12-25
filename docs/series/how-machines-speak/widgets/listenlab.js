// How Machines Learn to Speak — Part 9's lab: a blind A/B test, and what its votes can show.
//
// Part one plays five pairs in a seeded random order, with a coin deciding which clip is
// called A. Four pairs are the same text from two systems; one is a control, the recording
// against a coarse copy of itself, and is tallied apart. The reader votes before the lab
// says which was which. Part two takes wins, losses and ties (made up, or the reader's own)
// and shows what they can prove: shares with two denominators, a sign test, and a 95%
// interval that widens when the votes come from few listeners. The sums are in listenkit.js.
//
//   listenLab({audio: {"LJ020-0104.wav": url, "synth/piper-master-1.wav": url, …}})

import * as K from "./speakkit.js";
import { LISTEN } from "./listendata.js";
import { order, level, matchGains, tally, analyse, TARGET_RMS, CEILING } from "./listenkit.js";

const START = { a: 62, b: 38, ties: 20, listeners: 20, rho: 0.3, match: "on" };
const CSS = `
.hms-trial{border:1px solid var(--w-rule);border-radius:10px;padding:.8rem 1rem;background:var(--w-surface);margin:.4rem 0}
.hms-trial h4{margin:0 0 .25rem;font-size:.95rem}
.hms-trial blockquote{margin:.2rem 0 .7rem;padding:0 0 0 .8rem;border-left:3px solid var(--w-c1);font-size:1.02rem}
.hms-trial .hms-row{margin:.35rem 0}
.hms-trial [hidden]{display:none !important}
.hms-reveal{margin:.7rem 0 0;padding:.6rem .8rem;border-radius:8px;background:var(--w-paper);font-size:.88rem}
.hms-reveal p{margin:.3rem 0}
.hms-ipa{font-size:.82rem;color:var(--w-muted)}
.hms-votes{width:100%;max-width:660px;height:auto;display:block}
.hms-verdict{font-size:.9rem;margin:.4rem 0 0}
`;
let styled = false;
const pct = (x) => (Number.isFinite(x) ? `${Math.round(100 * x)}%` : "–");
const pval = (p) => (p < 0.001 ? "p < 0.001" : `p = ${p.toFixed(3)}`);
const newSeed = () => 1 + Math.floor(Math.random() * 9999);

export function listenLab({ audio = {} } = {}) {
  const WK = window.WK;
  K.style();
  if (!styled) {
    styled = true;
    const s = document.createElement("style");
    s.textContent = CSS;
    document.head.appendChild(s);
  }
  const frame = WK.frame({ title: "Vote blind, then ask what the votes can prove", note: "" });
  const say = K.status();
  const N = LISTEN.pairs.length;
  const name = (system) => LISTEN.systems[system].name;

  // --------------------------------------------------------------------------- part one
  let seed = newSeed();
  let trials = order(N, seed);
  let index = 0;
  let votes = [];
  let voted = false;
  let heard = { A: false, B: false };
  let nowSide = null;
  let match = START.match === "on";
  let last = null; // what the last press of Play did, for the checks
  let ticket = 0;
  const files = new Map();

  const trial = () => trials[index];
  const pairNow = () => LISTEN.pairs[trial().pair];
  const clipOf = (side, t = trial()) => {
    const p = LISTEN.pairs[t.pair];
    return (side === "A") !== t.flipped ? p.first : p.second;
  };

  async function samples(clip) {
    const key = `${clip.file}|${clip.bits || 16}`;
    if (!files.has(key)) {
      const url = audio[clip.file];
      if (!url) throw new Error(`${clip.file} is not on this page`);
      const wav = await K.loadWav(url);
      const float = clip.bits ? K.toFloat(K.requantise(wav.pcm, clip.bits)) : wav.float;
      files.set(key, { float, fs: wav.fs, level: level(float) });
    }
    return files.get(key);
  }

  // The status line follows the player, so that it never says "Playing" over silence.
  let sounding = "";
  const player = K.player({
    onState: (s) => {
      if (s === "playing") say.say(`Playing ${sounding}`);
      if (s === "paused") say.say(`Paused ${sounding}`);
      if (s === "ended") say.say(voted ? `That was ${nowSide}. Your vote for this pair is already counted.` : heard.A && heard.B ? "You have heard both clips. Vote, or listen again." : `That was ${nowSide}. Listen to the other clip, then vote.`);
      if (s === "ended" || s === "stopped") nowSide = null;
      refresh();
    },
  });

  async function press(side) {
    if (index >= N) return;
    if (nowSide === side && player.state === "playing") return player.pause();
    if (nowSide === side && player.state === "paused") return player.resume().catch((err) => say.fail(`The sound did not play: ${err.message}.`));
    K.unlock();
    const mine = ++ticket;
    try {
      const both = await Promise.all([samples(clipOf("A")), samples(clipOf("B"))]);
      if (mine !== ticket) return;
      const g = match ? matchGains(both.map((c) => c.level)) : { gains: [1, 1], limited: false };
      const which = side === "A" ? 0 : 1;
      const src = both[which];
      const out = Float32Array.from(src.float, (v) => v * g.gains[which]);
      nowSide = side;
      sounding = `${side}. ${match ? "Both clips of this pair are set to the same level." : "The clips play at the level their files store."}`;
      last = { side, gain: g.gains[which], gains: g.gains, limited: g.limited, fs: src.fs, peak: level(out).peak, rms: level(out).rms, device: null };
      await player.play(out, src.fs);
      heard[side] = true; // only a clip that did start counts as heard
      last.device = K.deviceRate();
    } catch (err) {
      player.stop();
      nowSide = null;
      say.fail(`The sound did not play: ${err.message}.`);
    }
    refresh();
  }

  function vote(choice) {
    if (voted || index >= N) return;
    if (choice !== "skip" && !(heard.A && heard.B)) return;
    const t = trial();
    const p = pairNow();
    votes.push({ id: p.id, kind: p.kind, first: p.first.system, second: p.second.system, flipped: t.flipped, choice });
    voted = true;
    say.say(choice === "skip" ? "Skipped. A skip is counted nowhere." : "Vote recorded. It cannot be changed now that the names are shown.");
    refresh();
    nextB.focus();
  }

  function next() {
    ticket++;
    player.stop();
    index++;
    voted = false;
    heard = { A: false, B: false };
    nowSide = null;
    say.say(index >= N ? "All five pairs are done." : `Pair ${index + 1} of ${N}. Listen to both clips, then vote.`);
    refresh();
    (index >= N ? againB : playA).focus();
  }

  function restart(s) {
    ticket++;
    player.stop();
    seed = s;
    seedF.set(seed);
    trials = order(N, seed);
    index = 0;
    votes = [];
    voted = false;
    heard = { A: false, B: false };
    nowSide = null;
    last = null;
    say.say(`A new order, from seed ${seed}. Listen to both clips, then vote.`);
    refresh();
  }

  const matchT = WK.toggle({
    label: "Match the loudness of the two clips",
    value: START.match,
    options: [{ value: "on", label: "On" }, { value: "off", label: "Off" }],
    onchange: (v) => {
      match = v === "on";
      ticket++;
      player.stop();
      say.say(match ? "Loudness matched: both clips of a pair play at the same level." : "Loudness as stored: the louder file will sound louder.");
      refresh();
    },
  });
  const seedF = K.numberField({ label: "Seed of the order", value: seed, min: 1, max: 9999, step: 1, onchange: (v) => { if (Number.isFinite(v) && v >= 1 && v <= 9999 && Math.floor(v) !== seed) restart(Math.floor(v)); } });
  const orderB = K.button("New order", () => restart(newSeed()));
  const resetB = K.button("Reset", () => {
    stats = { a: START.a, b: START.b, ties: START.ties, listeners: START.listeners, rho: START.rho };
    mine = false;
    Object.entries(sliders).forEach(([k, s]) => s.set(stats[k], true));
    matchT.set(START.match, true);
    match = true;
    restart(newSeed());
    drawStats();
  });
  frame.controls.append(matchT.root, seedF.root, K.row(orderB, resetB));

  const head = WK.el("h4", {});
  const quote = WK.el("blockquote", {});
  const playA = K.button("Play A", () => press("A"));
  const playB = K.button("Play B", () => press("B"));
  [playA, playB].forEach((b) => { b.style.minWidth = "9ch"; });
  const ballot = {
    A: K.button("I prefer A", () => vote("A"), { pressed: false }),
    B: K.button("I prefer B", () => vote("B"), { pressed: false }),
    none: K.button("No preference", () => vote("none"), { pressed: false }),
    skip: K.button("Skip this pair", () => vote("skip"), { pressed: false }),
  };
  const hint = WK.el("span", { class: "hms-ipa" });
  const reveal = WK.el("div", { class: "hms-reveal", "aria-live": "polite" });
  const nextB = K.button("Next pair", next, { primary: true });
  const againB = K.button("Start again with a new order", () => { restart(newSeed()); playA.focus(); }, { primary: true });
  const playRow = K.row(playA, playB);
  const voteRow = K.row(...Object.values(ballot), hint);
  const card = WK.el("div", { class: "hms-trial" }, head, quote, playRow, voteRow, reveal, K.row(nextB, againB));
  const log = K.table({ caption: "Your votes", head: ["Pair", "Text", "A was", "B was", "You preferred"], left: [0, 1, 2, 3, 4] });
  const counts = WK.el("p", { class: "hms-verdict" });
  frame.body.append(K.sub("Part one: five pairs, heard blind"), K.row(K.tag("measured", "real clips")), card, log.root, counts);

  const errorsOf = (c) => {
    const e = c.errors.s + c.errors.d + c.errors.i;
    return `${e} of ${c.words} words wrong`;
  };
  const fileLine = (c) => `${K.fmtInt(c.fs)} samples a second, ${c.seconds.toFixed(2)} s`;

  function showReveal() {
    WK.clear(reveal);
    const v = votes[votes.length - 1];
    const p = pairNow();
    const A = clipOf("A");
    const B = clipOf("B");
    const line = (text, cls) => reveal.append(WK.el("p", { class: cls || null, text }));
    line(v.choice === "skip" ? "You skipped this pair." : v.choice === "none" ? "You had no preference." : `You preferred ${v.choice}, which was ${name(clipOf(v.choice).system)}.`);
    line(`A was ${name(A.system)}: ${LISTEN.systems[A.system].detail}. File: ${fileLine(A)}.`);
    line(`B was ${name(B.system)}: ${LISTEN.systems[B.system].detail}. File: ${fileLine(B)}.`);
    const device = K.deviceRate();
    if (device) line(`Your sound device runs at ${K.fmtInt(device)} samples a second, so the browser converted ${A.fs === device && B.fs === device ? "neither file" : A.fs === device || B.fs === device ? "one of the files" : "both files"} on the way out.`);
    if (p.kind === "systems") {
      line(`A recogniser heard A as “${A.heard}” (${errorsOf(A)}) and B as “${B.heard}” (${errorsOf(B)}).`);
      line("What differed besides the model: the voice (Piper's was trained on one reader's audiobooks, Kokoro's is one of the voices it ships with), the sample rate, the level the files were stored at, and the front end that turned the text into the sounds below. A vote is for the whole package.");
      line(`Sounds A worked from: ${A.said}`, "hms-ipa");
      line(`Sounds B worked from: ${B.said}`, "hms-ipa");
    } else {
      const coarse = p.second;
      line(`This was the control pair: one voice, one recording. The ${coarse.bits}-bit copy sits ${coarse.snrDb.toFixed(1)} dB above its own rounding error, so it hisses. The vote is counted apart from the systems.`);
    }
  }

  function refresh() {
    const done = index >= N;
    const sys = tally(votes, "systems");
    const con = tally(votes, "control");
    head.textContent = done ? "All five pairs are done" : `Pair ${index + 1} of ${N}`;
    quote.textContent = done ? "Your tally is below. Part two can take your votes and say what they show." : `“${pairNow().text}”`;
    playRow.hidden = voteRow.hidden = done;
    for (const [side, b] of [["A", playA], ["B", playB]]) {
      const mineNow = nowSide === side;
      b.textContent = mineNow && player.state === "playing" ? `Pause ${side}` : mineNow && player.state === "paused" ? `Resume ${side}` : `Play ${side}`;
      b.setAttribute("aria-pressed", String(mineNow && player.state === "playing"));
    }
    const ready = heard.A && heard.B;
    const cast = voted ? votes[votes.length - 1].choice : null;
    for (const [k, b] of Object.entries(ballot)) {
      b.enable(!voted && !done && (k === "skip" || ready));
      b.setAttribute("aria-pressed", String(cast === k));
    }
    hint.textContent = done || voted ? "" : ready ? "You can replay either clip as often as you like." : "Play both clips before you vote.";
    reveal.hidden = !voted || done;
    if (voted && !done) showReveal();
    nextB.hidden = !voted || done;
    nextB.textContent = index === N - 1 ? "See the tally" : "Next pair";
    againB.hidden = !done;

    log.root.hidden = votes.length === 0;
    log.set(votes.map((v, i) => {
      const t = trials[i];
      const said = v.choice === "skip" ? "skipped" : v.choice === "none" ? "no preference" : `${v.choice}: ${name(clipOf(v.choice, t).system)}`;
      return [`${i + 1}${v.kind === "control" ? " (control)" : ""}`, LISTEN.pairs[t.pair].text, name(clipOf("A", t).system), name(clipOf("B", t).system), said];
    }));
    const c = votes.find((v) => v.kind === "control");
    const conText = !c ? "not heard yet" : c.choice === "skip" ? "skipped" : c.choice === "none" ? "no preference" : `you preferred ${name(Object.keys(con.wins).find((k) => con.wins[k] === 1))}`;
    counts.textContent = votes.length === 0
      ? "No votes yet."
      : `Systems: ${name("kokoro")} preferred ${sys.wins.kokoro || 0}, ${name("piper")} preferred ${sys.wins.piper || 0}, no preference ${sys.ties}, skipped ${sys.skips}. Control pair: ${conText}.`;
    mineB.enable(sys.judged > 0);
    frame.root.dataset.pair = String(index);
  }

  // --------------------------------------------------------------------------- part two
  let stats = { a: START.a, b: START.b, ties: START.ties, listeners: START.listeners, rho: START.rho };
  let mine = false;
  let shownStats = null;
  const moved = (k) => (v) => { stats[k] = v; mine = false; drawStats(); };
  const sliders = {
    a: WK.slider({ label: "Votes that preferred A", min: 0, max: 200, step: 1, value: stats.a, fmt: (v) => `${v} votes`, oninput: moved("a") }),
    b: WK.slider({ label: "Votes that preferred B", min: 0, max: 200, step: 1, value: stats.b, fmt: (v) => `${v} votes`, oninput: moved("b") }),
    ties: WK.slider({ label: "Votes with no preference (ties)", min: 0, max: 200, step: 1, value: stats.ties, fmt: (v) => `${v} votes`, oninput: moved("ties") }),
    listeners: WK.slider({ label: "Listeners who cast the votes", min: 1, max: 100, step: 1, value: stats.listeners, fmt: (v) => `${v} listener${v === 1 ? "" : "s"}`, oninput: moved("listeners") }),
    rho: WK.slider({ label: "How alike two votes of one listener are", min: 0, max: 1, step: 0.05, value: stats.rho, fmt: (v) => `${v.toFixed(2)}${v === 0 ? " (like strangers)" : v === 1 ? " (copies)" : ""}`, oninput: moved("rho") }),
  };
  const mineB = K.button("Use my votes from part one", () => {
    const sys = tally(votes, "systems");
    if (!sys.judged) return;
    stats = { ...stats, a: sys.wins.kokoro || 0, b: sys.wins.piper || 0, ties: sys.ties, listeners: 1 };
    ["a", "b", "ties", "listeners"].forEach((k) => sliders[k].set(stats[k], true));
    mine = true;
    drawStats();
  });
  const whose = WK.el("span", { class: "hms-ipa" });
  const W = 660, H = 138, X0 = 170, X1 = 640;
  const x = WK.lin([0, 1], [X0, X1]);
  const chart = WK.svg(W, H, { class: "hms-votes", role: "img" });
  const verdict = WK.el("p", { class: "hms-verdict", role: "status", "aria-live": "polite" });
  frame.body.append(
    K.sub("Part two: what can a set of votes prove?"),
    K.row(K.tag("toy", "made-up votes"), mineB, whose),
    WK.el("div", { class: "widget-controls" }, ...Object.values(sliders).map((s) => s.root)),
    chart,
    verdict,
  );
  const tile = (label) => { const s = WK.stat({ label, value: "–", hint: " " }); return { root: s.root, set: s.set, hint: s.root.querySelector(".widget-note") }; };
  const shown = {
    decided: tile("A's share of the decided votes"),
    all: tile("A's share of all the votes"),
    sign: tile("Sign test on the decided votes"),
    plain: tile("95% interval, votes counted as independent"),
    worth: tile("What the votes are worth, grouped by listener"),
    wide: tile("95% interval, grouped by listener"),
  };
  frame.stats.append(...Object.values(shown).map((t) => t.root));
  frame.root.insertBefore(say.root, frame.note);

  const where = (iv) => (iv[0] > 0.5 ? "all above 50%" : iv[1] < 0.5 ? "all below 50%" : "holds 50%");

  function drawStats() {
    const r = analyse(stats);
    shownStats = r;
    whose.textContent = mine ? `Your votes: A is ${name("kokoro")}, B is ${name("piper")}, and there is one listener.` : "A and B are two made-up systems.";
    WK.clear(chart);
    K.line(chart, X0, 112, X1, 112);
    for (const t of [0, 0.25, 0.5, 0.75, 1]) {
      K.line(chart, x(t), 112, x(t), 117);
      K.label(chart, x(t), 131, pct(t), { size: 11 });
    }
    K.line(chart, x(0.5), 20, x(0.5), 112, { stroke: "ink", "stroke-dasharray": "3 4" });
    K.label(chart, x(0.5), 13, "50%: no lead", { size: 11, fill: "ink" });
    const bar = (y, iv, title, stroke, dash) => {
      K.label(chart, X0 - 10, y + 4, title, { anchor: "end", size: 11.5, fill: "ink" });
      if (r.n === 0) return;
      K.line(chart, x(iv[0]), y, x(iv[1]), y, { stroke, "stroke-width": 7, "stroke-dasharray": dash, "stroke-linecap": "butt" });
      K.line(chart, x(iv[0]), y - 8, x(iv[0]), y + 8, { stroke, "stroke-width": 2 });
      K.line(chart, x(iv[1]), y - 8, x(iv[1]), y + 8, { stroke, "stroke-width": 2 });
      chart.append(WK.h("circle", { cx: x(r.shares.decided), cy: y, r: 5, fill: "ink", stroke: "surface", "stroke-width": 1.5 }));
      K.label(chart, x(iv[0]) - 6, y - 11, pct(iv[0]), { anchor: "end", size: 10.5 });
      K.label(chart, x(iv[1]) + 6, y - 11, pct(iv[1]), { anchor: "start", size: 10.5 });
    };
    bar(50, r.plain, "votes independent", "c2", null);
    bar(88, r.wide, "grouped by listener", "c4", "9 4");
    if (r.n === 0) K.label(chart, x(0.5) + 10, 72, "no decided votes: nothing to estimate", { anchor: "start", size: 12 });
    chart.setAttribute("aria-label", r.n === 0 ? "No decided votes, so no interval is drawn." : `A's share of the decided votes is ${pct(r.shares.decided)}. Counted as independent votes, the 95% interval runs from ${pct(r.plain[0])} to ${pct(r.plain[1])}. Grouped by listener it runs from ${pct(r.wide[0])} to ${pct(r.wide[1])}. A dashed line marks 50%.`);

    shown.decided.set(pct(r.shares.decided));
    shown.decided.hint.textContent = `${stats.a} of ${r.n}; ties left out`;
    shown.all.set(pct(r.shares.all));
    shown.all.hint.textContent = `${stats.a} of ${r.all}; ties in the denominator`;
    shown.sign.set(r.n ? pval(r.p) : "–");
    shown.sign.hint.textContent = r.n ? `a fair coin is this uneven ${r.p >= 0.9995 ? "every time" : `${(100 * r.p).toFixed(r.p < 0.1 ? 1 : 0)}% of the time`}` : "no decided votes";
    shown.plain.set(r.n ? `${pct(r.plain[0])} to ${pct(r.plain[1])}` : "–");
    shown.plain.hint.textContent = r.n ? where(r.plain) : " ";
    shown.worth.set(r.n ? `${K.fmtNum(r.group.effective, 1)} of ${r.n}` : "–");
    shown.worth.hint.textContent = r.n ? `${K.fmtNum(r.group.perListener, 1)} decided votes a listener` : " ";
    shown.wide.set(r.n ? `${pct(r.wide[0])} to ${pct(r.wide[1])}` : "–");
    shown.wide.hint.textContent = r.n ? where(r.wide) : " ";
    const lead = stats.a === stats.b ? "neither" : stats.a > stats.b ? "A" : "B";
    verdict.textContent = r.n === 0
      ? "There are no decided votes, so there is nothing to test."
      : lead === "neither"
        ? `The decided votes split evenly, ${stats.a} each. Nothing here separates the systems.`
        : `${lead} leads ${Math.max(stats.a, stats.b)} to ${Math.min(stats.a, stats.b)}. If the two were equally liked, a split this uneven would turn up ${r.p < 0.001 ? "less than 0.1%" : `${(100 * r.p).toFixed(r.p < 0.1 ? 1 : 0)}%`} of the time (${pval(r.p)}). ` +
          `Grouped by listener, the ${r.n} votes are worth ${K.fmtNum(r.group.effective, 1)}, and the interval from ${pct(r.wide[0])} to ${pct(r.wide[1])} ${r.wideClear ? "stays clear of 50%: the lead holds up." : "holds 50%: the lead could be luck."}`;
  }

  frame.note.textContent =
    `Clips: made for this series on ${LISTEN.made} with two open systems run on a laptop, Piper (voice en_US-ljspeech-high) and Kokoro-82M 1.0 (voice af_heart); the recording is LJ Speech LJ020-0104, public domain. “Heard” is the output of one recogniser (${LISTEN.recogniser}). ` +
    `Loudness match: each clip is scaled so that its level over the whole file (RMS) is ${Math.round(100 * TARGET_RMS)}% of full scale, and both gains come down together if any sample would pass ${Math.round(100 * CEILING)}%. That is a rough match, not a model of hearing. ` +
    "Your votes stay in this page's memory: nothing is sent or stored, and a reload forgets them. The votes in part two are made up unless you load your own.";

  refresh();
  drawStats();
  say.say(`Pair 1 of ${N}. Listen to both clips, then vote.`);
  frame.root.hmsListen = {
    read: () => ({
      seed, index, voted, heard: { ...heard }, match, playing: nowSide, state: player.state, last,
      order: trials.map((t) => ({ id: LISTEN.pairs[t.pair].id, flipped: t.flipped })),
      votes: votes.map((v) => ({ ...v })),
      systems: tally(votes, "systems"), control: tally(votes, "control"),
      stats: { ...stats }, mine, p: shownStats.p, plain: shownStats.plain, wide: shownStats.wide, effective: shownStats.group.effective,
      tiles: Object.values(shown).map((t) => t.root.querySelector(".widget-stat-value").textContent),
      hints: Object.values(shown).map((t) => t.hint.textContent),
      head: head.textContent, reveal: reveal.hidden ? "" : reveal.textContent, counts: counts.textContent, verdict: verdict.textContent, status: say.root.textContent,
      rows: log.root.querySelectorAll("tbody tr").length,
    }),
    stop: () => player.stop(),
  };
  return frame.root;
}
