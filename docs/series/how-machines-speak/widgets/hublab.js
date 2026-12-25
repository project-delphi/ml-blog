// hublab.js: the two small labs of the landing page of "How Machines Learn to Speak".
//
//   stressPuzzle()      one written sentence, seven places to lean on, seven meanings.
//                       Typography only: no sound is measured here.
//   hearClip({wav})     the series' real recording with its measured pitch, word by word.
//
// A page mounts them in OJS cells:
//
//   import {stressPuzzle, hearClip} from "./widgets/hublab.js"
//   stressPuzzle()
//   hearClip({wav: await FileAttachment("audio/LJ020-0104.wav").url()})
//
// They need the widget kit (window.WK).

import { CLIP } from "./clipdata.js";
import * as K from "./speakkit.js";

// The sentence, and what the speaker is denying when the stress falls on each word.
export const STRESS = [
  { word: "I", reading: "Somebody said it. It was not me." },
  { word: "didn't", reading: "You claim that I said it. I never did." },
  { word: "say", reading: "I may have hinted at it, or written it down. I never said it." },
  { word: "she", reading: "I said that somebody stole the money. I did not say it was her." },
  { word: "stole", reading: "She has the money. Perhaps she borrowed it." },
  { word: "the", reading: "She stole some money. Not this money." },
  { word: "money.", reading: "She stole something. It was not the money." },
];

const CSS = `
.hms-stress-line{font-size:1.35rem;line-height:1.5;margin:.2rem 0 .6rem;color:var(--w-ink)}
.hms-stress-line strong{font-weight:800;text-transform:uppercase;letter-spacing:.03em;text-decoration:underline;
  text-decoration-thickness:3px;text-underline-offset:5px;text-decoration-color:var(--w-accent)}
.hms-stress-reading{min-height:3.2em;border-left:3px solid var(--w-accent);padding:.35rem .8rem;margin:.6rem 0 0;
  background:var(--w-paper);color:var(--w-ink)}
.hms-stress-reading[data-hidden="true"]{color:var(--w-muted);font-style:italic}
`;
let styled = false;
function style() {
  K.style();
  if (styled) return;
  styled = true;
  const s = document.createElement("style");
  s.textContent = CSS;
  document.head.appendChild(s);
}

export function stressPuzzle() {
  const WK = window.WK;
  style();
  const frame = WK.frame({
    title: "Where does the stress fall?",
    badge: "try it",
    note: "This is type on a screen. No sound was measured here: you supplied the voice. The recording further down the page is measured.",
  });
  let chosen = null;
  let open = false;
  const seen = new Set();
  const buttons = STRESS.map((s, i) =>
    WK.el("button", {
      type: "button",
      class: "hms-word",
      text: s.word,
      "aria-pressed": "false",
      "aria-label": `Put the stress on “${s.word.replace(".", "")}”`,
      onclick: () => {
        chosen = i;
        open = false;
        draw();
      },
    }),
  );
  const line = WK.el("p", { class: "hms-stress-line", "aria-live": "polite" });
  const reading = WK.el("p", { class: "hms-stress-reading", role: "status", "aria-live": "polite" });
  const show = K.button(
    "Show what it implies",
    () => {
      open = true;
      seen.add(chosen);
      draw();
    },
    { primary: true },
  );
  const reset = K.button("Reset", () => {
    chosen = null;
    open = false;
    seen.clear();
    draw();
  });
  const count = WK.stat({ label: "Meanings found", value: "0 of 7", hint: "one string of letters" });
  frame.controls.append(WK.el("div", { class: "hms-words", role: "group", "aria-label": "Choose the word that carries the stress" }, ...buttons));
  frame.body.append(line, K.row(show, reset), reading);
  frame.stats.append(count.root);

  function draw() {
    WK.clear(line);
    STRESS.forEach((s, i) => {
      buttons[i].setAttribute("aria-pressed", String(i === chosen));
      line.append(i === chosen ? WK.el("strong", { text: s.word }) : s.word, i < STRESS.length - 1 ? " " : "");
    });
    show.enable(chosen !== null && !open);
    reading.dataset.hidden = String(!open);
    reading.textContent =
      chosen === null ? "Choose a word to lean on. Say the sentence that way in your head." : open ? STRESS[chosen].reading : "Before you look: what is the speaker denying?";
    count.set(`${seen.size} of 7`);
  }
  draw();
  frame.root.hmsStress = {
    choose: (i) => buttons[i].click(),
    show: () => show.click(),
    read: () => ({ chosen, open, seen: seen.size, line: line.textContent, strong: line.querySelector("strong")?.textContent || null, reading: reading.textContent }),
  };
  return frame.root;
}

const W = 720;
const H = 300;
const L = 52;
const R = 14;

export function hearClip({ wav } = {}) {
  const WK = window.WK;
  style();
  const frame = WK.frame({
    title: "One real voice, measured",
    badge: "measured",
    note: `Recording: ${CLIP.source}, read by ${CLIP.speaker}, public domain. Pitch: measured every 10 ms from 40 ms of sound. A dot is missing where the sound has no pitch, as in a hiss or a pause. The word boundaries are estimates placed by eye.`,
  });
  const say = K.status();
  frame.root.insertBefore(say.root, frame.note);
  say.say("Loading the recording…");
  const medians = CLIP.pitch.wordMedian;
  const tiles = [
    WK.stat({ label: "The first “Master”", value: `${medians[0]} Hz`, hint: "median pitch" }),
    WK.stat({ label: "The second “master”", value: `${medians[7]} Hz`, hint: "the same six letters" }),
    WK.stat({ label: "“them”", value: `${medians[6]} Hz`, hint: "median pitch" }),
    WK.stat({ label: "“these”", value: `${medians[1]} Hz`, hint: "the lowest word" }),
  ];
  frame.stats.append(...tiles.map((t) => t.root));
  const chart = WK.svg(W, H, { "aria-label": `The waveform of the sentence, and under it the pitch of the voice in every word. Median pitch per word, in hertz: ${CLIP.words.map((w, i) => `${w.name.replace(/[,.]/g, "")} ${medians[i]}`).join(", ")}.` });
  frame.body.append(chart);
  K.loadWav(wav).then(build, (err) => {
    say.fail(`${err.message}. The table of pitches under this lab does not need the sound.`);
    paint(null, null);
  });
  return frame.root;

  function paint(rec, cursor) {
    WK.clear(chart);
    const total = CLIP.samples;
    const fs = CLIP.fs;
    const x = WK.lin([0, total], [L, W - R]);
    const waveTop = 20;
    const waveBottom = 100;
    const pTop = 128;
    const pBottom = H - 36;
    const f = WK.lin([100, 350], [pBottom, pTop]);
    K.label(chart, L, 12, "the waveform", { anchor: "start", fill: "ink" });
    K.label(chart, L, pTop - 10, "the pitch of the voice, in cycles a second (Hz)", { anchor: "start", fill: "c2" });
    if (rec) {
      let peak = 1;
      for (let i = 0; i < total; i++) peak = Math.max(peak, Math.abs(rec.pcm[i]));
      const y = WK.lin([-peak, peak], [waveBottom, waveTop]);
      const env = K.envelope(rec.pcm, 0, total, W - L - R);
      chart.appendChild(WK.h("path", { d: K.bandPath(env.lo, env.hi, L, W - R, y), fill: "ink", stroke: "ink", "stroke-width": 0.6 }));
    }
    for (const v of [100, 150, 200, 250, 300, 350]) {
      K.line(chart, L, f(v), W - R, f(v), { stroke: "rule" });
      K.label(chart, L - 6, f(v) + 4, String(v), { anchor: "end" });
    }
    CLIP.words.forEach((w, i) => {
      const a = x(w.from);
      const b = x(w.to);
      K.line(chart, a, waveTop, a, pBottom, { stroke: "rule", "stroke-dasharray": "2 3" });
      K.label(chart, (a + b) / 2, H - 18, w.name, { fill: "ink", size: 13 });
      K.label(chart, (a + b) / 2, H - 3, `${medians[i]} Hz`, { fill: "c2", size: 11 });
      K.line(chart, a + 3, f(medians[i]), b - 3, f(medians[i]), { stroke: "c2", "stroke-width": 5, "stroke-opacity": 0.28 });
    });
    const { hop, win, f0 } = CLIP.pitch;
    f0.forEach((v, i) => {
      if (v !== null) chart.appendChild(WK.h("circle", { cx: x(i * hop + win / 2), cy: f(Math.min(350, v)), r: 2.3, fill: "c2" }));
    });
    if (cursor !== null && cursor !== undefined) K.line(chart, x(cursor), waveTop, x(cursor), pBottom, { stroke: "c4", "stroke-width": 2 });
  }

  function build(rec) {
    const IDLE = "Press Play, or choose one word to hear it alone.";
    let cursor = null;
    let now = { what: "", word: null }; // what sounds, and which word button it belongs to
    const press = (i) => wordButtons.forEach((b, j) => b.setAttribute("aria-pressed", String(j === i)));
    const audio = K.player({
      onTime: (n) => {
        cursor = n;
        paint(rec, cursor);
      },
      onState: (s) => {
        pause.textContent = s === "paused" ? "Resume" : "Pause";
        pause.enable(s === "playing" || s === "paused");
        if (s === "ended" || s === "stopped") {
          cursor = null;
          paint(rec, null);
          press(null);
          say.say(IDLE);
        } else {
          press(now.word);
          say.say(`${s === "paused" ? "Paused" : "Playing"} ${now.what}.`);
        }
      },
    });
    // The status line and the pressed word follow the player, so a sound that fails to start
    // marks nothing, and a sound that replaces another takes the mark with it.
    const start = (from, to, what, word = null) => {
      now = { what, word };
      return audio.play(rec.float, rec.fs, from, to).catch((err) => {
        audio.stop();
        press(null);
        say.fail(`The sound could not start: ${err.message}. The chart shows the same recording.`);
      });
    };
    const play = K.button("Play the sentence", () => start(0, rec.pcm.length, "the whole sentence"), { primary: true });
    const pause = K.button("Pause", () => (audio.state === "paused" ? audio.resume() : audio.pause()));
    pause.enable(false);
    const wordButtons = CLIP.words.map((w, i) =>
      WK.el("button", {
        type: "button",
        class: "hms-word",
        text: w.name,
        "aria-pressed": "false",
        "aria-label": `Play the word “${w.name.replace(/[,.]/g, "")}”, median pitch ${medians[i]} hertz`,
        onclick: () => start(w.from, w.to, `“${w.name.replace(/[,.]/g, "")}”, median pitch ${medians[i]} Hz`, i),
      }),
    );
    frame.controls.append(K.row(play, pause), WK.el("div", { class: "hms-words", role: "group", "aria-label": "Play one word" }, ...wordButtons));
    paint(rec, null);
    say.say(IDLE);
    frame.root.hmsHear = { play: () => play.click(), word: (i) => wordButtons[i].click(), stop: () => audio.stop(), state: () => audio.state, status: () => say.root.textContent };
  }
}
