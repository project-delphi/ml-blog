// speakkit.js: what the labs of "How Machines Learn to Speak" share on the page: one audio
// player, buttons, tags, tables, a status line and a little chart furniture. The arithmetic is
// in speakmath.js. Everything draws with the site's widget kit (window.WK) and its colour
// tokens, so the reader's light or dark theme repaints a lab without a redraw.
//
// Colours, the same in every lab:
//   c1 text and tokens      c2 acoustic features (frames, spectra)   c3 latents and noise
//   c4 predicted or generated   c5 codes and codebooks   ink the recorded waveform
// A predicted or generated line is also dashed, so that nothing depends on colour alone.

export * from "./speakmath.js";
import { toFloat, parseWav } from "./speakmath.js";

const CSS = `
.hms-row{display:flex;flex-wrap:wrap;gap:.5rem;align-items:center;flex:1 1 100%}
.hms-btn{font:inherit;font-size:.88rem;font-weight:600;padding:.38rem .95rem;border-radius:999px;
  border:1px solid var(--w-rule);background:var(--w-paper);color:var(--w-ink);cursor:pointer;line-height:1.3}
.hms-btn:hover{border-color:var(--w-accent)}
.hms-btn:focus-visible{outline:3px solid var(--w-accent);outline-offset:1px}
.hms-btn[aria-disabled="true"]{opacity:.45;cursor:default}
.hms-btn[aria-pressed="true"]{background:var(--w-accent);color:var(--w-surface);border-color:var(--w-accent)}
.hms-btn-primary{background:var(--w-accent);color:var(--w-surface);border-color:var(--w-accent)}
.hms-status{font-size:.86rem;color:var(--w-muted);margin:.5rem 0 0;min-height:1.3em}
.hms-status[data-kind="error"]{color:var(--w-c4);font-weight:600}
.hms-tag{display:inline-block;font-size:.68rem;font-weight:700;letter-spacing:.04em;text-transform:uppercase;
  padding:.05rem .45rem;border-radius:4px;border:1px solid var(--w-rule);color:var(--w-muted);
  background:var(--w-paper);vertical-align:middle;white-space:nowrap}
.hms-tag[data-kind="measured"]{border-color:var(--w-c2);color:var(--w-c2)}
.hms-tag[data-kind="toy"]{border-color:var(--w-c3);color:var(--w-c3)}
.hms-tag[data-kind="sourced"]{border-color:var(--w-c5);color:var(--w-c5)}
.hms-scroll{overflow-x:auto;max-width:100%}
#refs a{overflow-wrap:anywhere}
.hms-split{display:grid;grid-template-columns:minmax(240px,360px) 1fr;gap:1rem;align-items:start}
@media (max-width:640px){.hms-split{grid-template-columns:1fr !important}}
.hms-steps{font-size:.86rem;font-variant-numeric:tabular-nums;margin:0;padding-left:1.2rem}
.hms-steps li{margin:.2rem 0}
.hms-play{font:inherit;font-size:.78rem;padding:.05rem .5rem;border-radius:999px;border:1px solid var(--w-rule);background:var(--w-paper);color:var(--w-ink);cursor:pointer}
.hms-play:focus-visible{outline:3px solid var(--w-accent);outline-offset:1px}
.hms-table{border-collapse:collapse;font-size:.84rem;font-variant-numeric:tabular-nums;width:100%;margin:.6rem 0 0}
.hms-table caption{caption-side:top;text-align:left;color:var(--w-muted);font-size:.84rem;padding:0 0 .3rem}
.hms-table th,.hms-table td{padding:.22rem .55rem;border-bottom:1px solid var(--w-rule);text-align:right;white-space:nowrap}
.hms-table th{color:var(--w-muted);font-weight:600}
.hms-table th:first-child,.hms-table td:first-child{text-align:left}
.hms-table td.hms-left,.hms-table th.hms-left{text-align:left;white-space:normal}
.hms-words{display:flex;flex-wrap:wrap;gap:.3rem;flex:1 1 100%}
.hms-word{font:inherit;font-size:.95rem;padding:.15rem .55rem;border-radius:6px;border:1px solid var(--w-rule);
  background:var(--w-surface);color:var(--w-ink);cursor:pointer}
.hms-word:hover{border-color:var(--w-accent)}
.hms-word:focus-visible{outline:3px solid var(--w-accent);outline-offset:1px}
.hms-word[aria-pressed="true"]{background:var(--w-accent);color:var(--w-surface);border-color:var(--w-accent)}
.hms-plot{position:relative}
.hms-plot svg{touch-action:pan-y}
.hms-field{display:flex;flex-direction:column;gap:.2rem;font-size:.82rem;color:var(--w-muted);flex:1 1 150px}
.hms-field input,.hms-field select{font:inherit;font-size:.92rem;color:var(--w-ink);background:var(--w-surface);
  border:1px solid var(--w-rule);border-radius:6px;padding:.25rem .45rem;width:100%;font-variant-numeric:tabular-nums}
.hms-field input:focus-visible,.hms-field select:focus-visible{outline:3px solid var(--w-accent);outline-offset:1px}
.hms-sub{font-size:.8rem;font-weight:700;letter-spacing:.04em;text-transform:uppercase;color:var(--w-muted);margin:1rem 0 .3rem}
`;

let styled = false;
export function style() {
  if (styled || typeof document === "undefined") return;
  styled = true;
  const s = document.createElement("style");
  s.textContent = CSS;
  document.head.appendChild(s);
}

const WK = () => window.WK;

// ------------------------------------------------------------------------------- small parts
// A real <button>. `aria-disabled` and not `disabled`, so that the keyboard keeps its place.
export function button(text, onclick, { primary = false, label = null, pressed = null } = {}) {
  style();
  const b = WK().el("button", {
    type: "button",
    class: "hms-btn" + (primary ? " hms-btn-primary" : ""),
    text,
    "aria-label": label,
    "aria-pressed": pressed === null ? null : String(pressed),
    onclick: (ev) => {
      if (ev.currentTarget.getAttribute("aria-disabled") !== "true") onclick(ev);
    },
  });
  b.enable = (on) => b.setAttribute("aria-disabled", String(!on));
  return b;
}

export const row = (...kids) => (style(), WK().el("div", { class: "hms-row" }, ...kids));
export const sub = (text) => (style(), WK().el("div", { class: "hms-sub", text }));

// Where a number comes from: measured on the real recording, built by hand, or quoted.
export function tag(kind, text = kind) {
  style();
  return WK().el("span", { class: "hms-tag", "data-kind": kind, text });
}

// One line under a lab that says in words what it shows now. Screen readers hear it change.
export function status() {
  style();
  const p = WK().el("p", { class: "hms-status", role: "status", "aria-live": "polite" });
  return {
    root: p,
    say: (text) => {
      p.dataset.kind = "info";
      p.textContent = text;
    },
    fail: (text) => {
      p.dataset.kind = "error";
      p.textContent = text;
    },
  };
}

// A table of numbers that scrolls inside the lab when it is wider than the column.
// `left` lists the columns that hold words, not numbers.
export function table({ caption, head, left = [0] }) {
  style();
  const k = WK();
  const cls = (i) => (left.includes(i) ? "hms-left" : null);
  const body = k.el("tbody");
  // An empty caption still makes the element, so that a lab can fill it in later.
  const cap = caption === null || caption === undefined ? null : k.el("caption", { text: caption });
  const root = k.el(
    "div",
    { class: "hms-scroll" },
    k.el("table", { class: "hms-table" }, cap, k.el("thead", {}, k.el("tr", {}, ...head.map((h, i) => k.el("th", { scope: "col", class: cls(i), text: h })))), body),
  );
  return {
    root,
    caption: (text) => {
      if (cap) cap.textContent = text;
    },
    set(rows) {
      k.clear(body);
      for (const r of rows) body.appendChild(k.el("tr", {}, ...r.map((v, i) => k.el(i === 0 ? "th" : "td", { scope: i === 0 ? "row" : null, class: cls(i), text: String(v) }))));
    },
  };
}

// A labelled number box with a unit in its label.
export function numberField({ label, value, min, max, step = "any", onchange }) {
  style();
  const k = WK();
  const input = k.el("input", { type: "number", value, min, max, step, inputmode: "decimal" });
  // An empty box is not a zero: Number("") is 0, so it is caught first.
  const get = () => {
    if (input.value.trim() === "") return NaN;
    const v = Number(input.value);
    return Number.isFinite(v) ? v : NaN;
  };
  input.addEventListener("input", () => onchange && onchange(get()));
  return { root: k.el("label", { class: "hms-field" }, k.el("span", { text: label }), input), input, get, set: (v) => { input.value = v; } };
}

export function selectField({ label, options, value, onchange }) {
  style();
  const k = WK();
  const input = k.el("select", {}, ...options.map((o) => k.el("option", { value: o.value, text: o.label, selected: o.value === value })));
  input.value = value;
  input.addEventListener("change", () => onchange && onchange(input.value));
  return { root: k.el("label", { class: "hms-field" }, k.el("span", { text: label }), input), input, get: () => input.value, set: (v) => { input.value = v; } };
}

// ------------------------------------------------------------------------------ chart parts
// A text label in an SVG chart.
export function label(svg, x, y, s, { anchor = "middle", fill = "muted", size = 12, weight = null } = {}) {
  return svg.appendChild(WK().h("text", { x, y, "text-anchor": anchor, "font-size": size, "font-weight": weight, fill }, s));
}

export function line(svg, x1, y1, x2, y2, attrs = {}) {
  return svg.appendChild(WK().h("line", { x1, y1, x2, y2, stroke: "rule", "stroke-width": 1, ...attrs }));
}

// A filled band between the smallest and the largest sample of every column: a waveform seen
// from far away.
export function bandPath(lo, hi, x0, x1, y) {
  const n = lo.length;
  const xs = (c) => (x0 + ((x1 - x0) * (c + 0.5)) / n).toFixed(1);
  let d = "";
  for (let c = 0; c < n; c++) d += `${c ? "L" : "M"}${xs(c)},${y(hi[c]).toFixed(1)}`;
  for (let c = n - 1; c >= 0; c--) d += `L${xs(c)},${y(lo[c]).toFixed(1)}`;
  return d + "Z";
}

// ------------------------------------------------------------------------------------ audio
// One recording, as the file holds it.
export async function loadWav(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`the recording did not load (${res.status})`);
  const wav = parseWav(await res.arrayBuffer());
  return { ...wav, float: toFloat(wav.pcm), seconds: wav.pcm.length / wav.fs };
}

// One player for the whole page: starting a sound stops the one before it. It plays float
// samples at the rate they were recorded at; the browser converts to the rate of the sound
// device, and `deviceRate()` says what that is.
let ctx = null;
let active = null;

function context() {
  const AC = window.AudioContext || window.webkitAudioContext;
  if (!AC) throw new Error("this browser has no Web Audio");
  if (!ctx) ctx = new AC();
  return ctx;
}

export const deviceRate = () => (ctx ? ctx.sampleRate : null);

// A browser lets a page start sound only from inside a press. A handler that must fetch a
// file before it can play calls this first, while the press still counts.
export function unlock() {
  try {
    const ac = context();
    if (ac.state !== "running") ac.resume().catch(() => {});
  } catch {
    /* play() says what is wrong */
  }
}

// Wake the sound device, and say so in words when the browser will not.
function awake(ac) {
  if (ac.state === "running") return Promise.resolve();
  return Promise.race([
    ac.resume(),
    new Promise((_, no) => setTimeout(() => no(new Error("the browser did not let the sound start; press the button again")), 3000)),
  ]);
}

export function stopAll() {
  if (active) active.stop();
}

// player({onTime, onState}) -> {play, pause, resume, stop, state}
//   play(samples, fs, from, to): play samples [from, to) of a Float32Array
//   onTime(index) is called on every animation frame with the sample that sounds now
//   onState("playing" | "paused" | "stopped" | "ended") after every change
export function player({ onTime = () => {}, onState = () => {} } = {}) {
  let source = null;
  let current = null; // {samples, fs, from, to, startedAt, startIndex}
  let state = "stopped";
  let raf = 0;

  const set = (s) => {
    state = s;
    onState(s);
  };
  const position = () => (current ? Math.min(current.to, current.startIndex + Math.floor((ctx.currentTime - current.startedAt) * current.fs)) : 0);
  const tick = () => {
    if (state !== "playing") return;
    onTime(position());
    raf = requestAnimationFrame(tick);
  };
  const halt = () => {
    cancelAnimationFrame(raf);
    if (source) {
      source.onended = null;
      try {
        source.stop();
      } catch {
        /* it had not started */
      }
      source.disconnect();
      source = null;
    }
  };

  async function start(samples, fs, from, to) {
    const ac = context();
    await awake(ac);
    if (active && active !== api) active.stop();
    halt();
    active = api;
    const count = Math.max(1, to - from);
    const buffer = ac.createBuffer(1, count, fs);
    buffer.copyToChannel(samples.subarray(from, to), 0);
    source = ac.createBufferSource();
    source.buffer = buffer;
    source.connect(ac.destination);
    current = { ...(current || {}), samples, fs, to, startedAt: ac.currentTime, startIndex: from };
    if (current.from === undefined) current.from = from;
    source.onended = () => {
      halt();
      onTime(current.to);
      set("ended");
    };
    source.start();
    set("playing");
    tick();
  }

  const api = {
    get state() {
      return state;
    },
    async play(samples, fs, from = 0, to = samples.length) {
      current = { from };
      await start(samples, fs, from, to);
    },
    pause() {
      if (state !== "playing") return;
      const at = position();
      halt();
      current.startIndex = at;
      set("paused");
    },
    async resume() {
      if (state !== "paused") return;
      await start(current.samples, current.fs, current.startIndex, current.to);
    },
    stop() {
      if (state === "stopped") return;
      halt();
      set("stopped");
    },
  };
  return api;
}

// Several play buttons over one player. The button of the sound that is playing reads
// "Pause" and then "Resume"; every other button keeps its own words, and pressing one of
// those starts its sound from the beginning.
//   load(id)  -> {samples, fs, what}; it may fetch. `what` finishes the sentence "Playing …"
//   idle()    -> the sentence the status line goes back to when nothing sounds
//   without   -> what still works with no sound, for the error line
export function playSet({ say, load, idle, without }) {
  const buttons = new Map();
  let now = null;
  let what = "";
  let ticket = 0;
  const relabel = () =>
    buttons.forEach(({ button, text, name }, id) => {
      const mine = id === now;
      const word = mine && p.state === "playing" ? "Pause" : mine && p.state === "paused" ? "Resume" : text;
      button.textContent = word;
      if (name) button.setAttribute("aria-label", `${word}: ${name}`);
      button.setAttribute("aria-pressed", String(mine && p.state === "playing"));
    });
  const p = player({
    onState: (s) => {
      if (s === "ended" || s === "stopped") {
        now = null;
        say.say(idle());
      } else say.say(`${s === "paused" ? "Paused" : "Playing"} ${what}`);
      relabel();
    },
  });
  const report = (err) => {
    p.stop(); // an earlier sound must not go on under buttons that all say "Play"
    now = null;
    relabel();
    say.fail(`The sound could not start: ${err.message}. ${without}`);
  };
  async function press(id) {
    if (now === id && p.state === "playing") return p.pause();
    if (now === id && p.state === "paused") return p.resume().catch(report);
    unlock();
    const mine = ++ticket;
    try {
      const got = await load(id);
      if (mine !== ticket) return; // another button was pressed while this file loaded
      now = id;
      what = got.what;
      await p.play(got.samples, got.fs, 0, got.samples.length);
    } catch (err) {
      if (mine === ticket) report(err);
    }
  }
  return {
    press,
    get now() {
      return now;
    },
    get state() {
      return p.state;
    },
    // Stop the sound, and forget a file that is still loading.
    stop() {
      ticket++;
      p.stop();
    },
    // Put a button under this set. `name` says which sound it is, for a screen reader, when
    // the button's own words do not.
    add(id, button, name = null) {
      buttons.set(id, { button, text: button.textContent, name });
      relabel();
      return button;
    },
    clear: () => buttons.clear(),
  };
}
