// speclab.js: the lab of Part 2, "From a waveform to a picture". One real recording, cut into
// overlapping frames; the picture that the frames make (a spectrogram), and the spectrum of
// the one frame the reader points at. The reader changes the length of the frame, the step
// between frames, and whether the frequency axis is FFT bins or 80 mel bands. The arithmetic is in
// speckit.js and speakmath.js, which check_spec.mjs checks.
//
//   import {specLab} from "../../series/how-machines-speak/widgets/speclab.js"
//   specLab({wav: await FileAttachment("../../series/how-machines-speak/audio/LJ020-0104.wav").url()})

import { CLIP } from "./clipdata.js";
import * as K from "./speakkit.js";
import { WINDOWS, HOP_DIVS, N_MELS, shape, frameNear, analyse, emptyBands, toDb, binHz, melCentres, resolutionHz, loudest, ramp } from "./speckit.js";

const W = 720;
const L = 62;
const R = 14;
const WH = 96; // waveform
const SH = 236; // spectrogram
const PH = 216; // spectrum of one frame
const START = { win: 512, div: 4, bands: "linear", floor: -70, place: "vowel" };
const TOY = { samples: 24000, win: 600, hop: 240 };

export function specLab({ wav } = {}) {
  const WK = window.WK;
  K.style();
  const frame = WK.frame({ title: "From a waveform to a picture", note: "" });
  const say = K.status();
  frame.root.insertBefore(say.root, frame.note);
  say.say("Loading the recording…");
  K.loadWav(wav).then(
    (rec) => build(rec),
    (err) => say.fail(`${err.message}. The figures under this lab show the same recording.`),
  );
  return frame.root;

  function build(rec) {
    const { float, fs } = rec;
    const total = float.length;
    const mid = (span) => Math.round((span.from + span.to) / 2);
    const places = { vowel: mid(CLIP.landmarks.vowel), hiss: mid(CLIP.landmarks.hiss), pause: mid(CLIP.landmarks.pause) };
    let win = START.win;
    let div = START.div;
    let bands = START.bands;
    let floor = START.floor;
    let at = places[START.place]; // the sample at the middle of the frame the reader points at
    let spec = null; // {rows, max}
    let sh = null;
    let empty = 0; // mel bands that hold no bin at this frame length
    let cursor = null;
    let painted = ""; // the settings that the stored picture was painted for
    let pictureUrl = "";
    const hop = () => win / div;
    const ms = (samples, d = 1) => `${((1000 * samples) / fs).toFixed(d)} ms`;

    // ---------------------------------------------------------------- controls
    const placeButtons = [
      ["vowel", "the “ee” of these"],
      ["hiss", "the “s” of Master"],
      ["pause", "the pause"],
    ].map(([key, text]) => WK.el("button", { type: "button", class: "hms-word", text, "aria-pressed": "false", "data-place": key, onclick: () => move(places[key]) }));
    const placeRow = WK.el("div", { class: "hms-words", role: "group", "aria-label": "Point the frame at a sound" }, ...placeButtons);
    const winT = WK.toggle({ label: "Length of a frame (the window)", value: win, options: WINDOWS.map((v) => ({ value: v, label: `${v} samples` })), onchange: (v) => { win = v; recompute(); } });
    const hopT = WK.toggle({
      label: "Step between frames (the hop)",
      value: div,
      options: HOP_DIVS.map((d) => ({ value: d, label: d === 1 ? "1 window" : `1/${d} window` })),
      onchange: (v) => { div = v; recompute(); },
    });
    const bandT = WK.toggle({
      label: "Frequency axis of the picture",
      value: bands,
      options: [
        { value: "linear", label: "Every FFT bin" },
        { value: "mel", label: `${N_MELS} mel bands` },
      ],
      onchange: (v) => { bands = v; recompute(); },
    });
    const floorS = WK.slider({ label: "Quietest level shown (the floor)", min: -100, max: -30, step: 5, value: floor, fmt: (v) => K.fmtDb(v, 0), oninput: (v) => { floor = v; draw(); } });
    const frameS = WK.slider({ label: "Frame", min: 0, max: 1, step: 1, value: 0, fmt: (l) => `l = ${K.fmtInt(l)}`, oninput: (l) => { at = l * hop() + win / 2; draw(); } });

    const audio = K.player({
      onTime: (n) => { cursor = n; paintCursor(); },
      onState: (s) => {
        pauseB.textContent = s === "paused" ? "Resume" : "Pause";
        pauseB.enable(s === "playing" || s === "paused");
        if (s === "ended" || s === "stopped") { cursor = null; paintCursor(); }
      },
    });
    const start = (from, to) => audio.play(float, fs, K.clamp(from, 0, total - 1), K.clamp(to, 1, total)).catch((err) => say.fail(`The sound could not start: ${err.message}. The pictures do not need it.`));
    const playAll = K.button("Play the clip", () => start(0, total), { primary: true });
    const pauseB = K.button("Pause", () => (audio.state === "paused" ? audio.resume() : audio.pause()));
    pauseB.enable(false);
    const playNear = K.button("Play 0.4 s around the frame", () => { const l = current(); start(l * hop() - 0.2 * fs, l * hop() + win + 0.2 * fs); });
    const resetB = K.button("Reset", () => {
      audio.stop();
      win = START.win; div = START.div; bands = START.bands; floor = START.floor; at = places[START.place];
      winT.set(win, true); hopT.set(div, true); bandT.set(bands, true); floorS.set(floor, true);
      fields.samples.set(TOY.samples); fields.win.set(TOY.win); fields.hop.set(TOY.hop);
      count();
      recompute();
    });
    frame.controls.append(placeRow, winT.root, hopT.root, bandT.root, floorS.root, frameS.root, K.row(playAll, pauseB, playNear, resetB));

    // ------------------------------------------------------------------ figure
    const wave = WK.svg(W, WH, { "aria-label": "The whole recording as a waveform. The shaded stretch is the frame being analysed." });
    const pic = WK.svg(W, SH, { "aria-label": "The spectrogram: time runs left to right, frequency runs upwards, and a brighter cell holds more power." });
    const one = WK.svg(W, PH, { "aria-label": "The spectrum of the one frame that is highlighted above." });
    const picTitle = K.sub("");
    const oneTitle = K.sub("");
    frame.body.append(K.sub("The waveform, and the frame you are pointing at"), WK.el("div", { class: "hms-plot" }, wave), picTitle, WK.el("div", { class: "hms-plot" }, pic), oneTitle, WK.el("div", { class: "hms-plot" }, one));
    const x = WK.lin([0, total], [L, W - R]);
    const env = K.envelope(float, 0, total, W - L - R);
    const canvas = document.createElement("canvas");
    for (const target of [wave, pic]) {
      const go = (px) => move(x.invert(K.clamp(px, L, W - R)));
      WK.drag(target, target, { start: go, move: go });
      target.style.touchAction = "pan-y"; // a finger moving up or down still scrolls the page
    }

    const tile = (label) => {
      const s = WK.stat({ label, value: "–", hint: " " });
      return { root: s.root, set: s.set, hint: s.root.querySelector(".widget-note") };
    };
    const shown = { shape: tile("Shape of the picture"), hop: tile("One step in time"), grid: tile("Distance between bins"), apart: tile("Two tones show as two peaks if they differ by about") };
    frame.stats.append(...Object.values(shown).map((t) => t.root));

    // the frame-count sum, for numbers the reader types
    const sum = WK.el("p", { class: "widget-note", role: "status", "aria-live": "polite" });
    const fields = {
      samples: K.numberField({ label: "Samples in the signal, T", value: TOY.samples, min: 1, max: 10000000, step: 1, onchange: count }),
      win: K.numberField({ label: "Samples in a frame (and FFT length)", value: TOY.win, min: 2, max: 65536, step: 1, onchange: count }),
      hop: K.numberField({ label: "Samples in a step, the hop", value: TOY.hop, min: 1, max: 65536, step: 1, onchange: count }),
    };
    const counter = WK.el("div", {}, K.sub("Count the frames of any signal"), WK.el("div", { class: "hms-row" }, K.tag("toy", "toy numbers"), fields.samples.root, fields.win.root, fields.hop.root), sum);
    frame.root.insertBefore(counter, say.root);

    // ------------------------------------------------------------------ actions
    const current = () => frameNear(at, win, hop(), sh.frames);
    function move(sample) {
      at = K.clamp(sample, 0, total - 1);
      draw();
    }
    function recompute() {
      spec = analyse(float, win, hop(), bands, fs);
      sh = shape(total, win, hop(), win, bands);
      empty = bands === "mel" ? emptyBands(win, fs) : 0;
      frameS.input.max = String(sh.frames - 1);
      draw();
    }

    function paintPicture() {
      const cols = sh.columns;
      canvas.width = sh.frames;
      canvas.height = cols;
      const g = canvas.getContext("2d");
      const img = g.createImageData(sh.frames, cols);
      for (let l = 0; l < sh.frames; l++) {
        const row = spec.rows[l];
        for (let k = 0; k < cols; k++) {
          const t = 1 - toDb(row[k], spec.max, floor) / floor;
          const [r, gr, b] = ramp(t);
          const i = 4 * ((cols - 1 - k) * sh.frames + l);
          img.data[i] = r; img.data[i + 1] = gr; img.data[i + 2] = b; img.data[i + 3] = 255;
        }
      }
      g.putImageData(img, 0, 0);
    }

    function paintCursor() {
      for (const [svg, top, bottom] of [[wave, 18, WH - 16], [pic, 8, SH - 46]]) {
        const old = svg.querySelector(".hms-cursor");
        if (old) old.remove();
        if (cursor !== null) svg.appendChild(WK.h("line", { class: "hms-cursor", x1: x(cursor), x2: x(cursor), y1: top, y2: bottom, stroke: "c4", "stroke-width": 2 }));
      }
    }

    function drawWave(l) {
      WK.clear(wave);
      const top = 18;
      const bottom = WH - 16;
      const y = WK.lin([-1, 1], [bottom, top]);
      let peak = 0;
      for (let c = 0; c < env.lo.length; c++) peak = Math.max(peak, -env.lo[c], env.hi[c]);
      const ys = (v) => y(v / peak);
      const a = l * hop();
      wave.appendChild(WK.h("rect", { x: x(a), y: top, width: Math.max(2, x(a + win) - x(a)), height: bottom - top, fill: "accent", "fill-opacity": 0.3, stroke: "accent", "stroke-width": 1 }));
      wave.appendChild(WK.h("path", { d: K.bandPath(env.lo, env.hi, L, W - R, ys), fill: "ink" }));
      for (const w of CLIP.words) K.label(wave, x((w.from + w.to) / 2), 11, w.name.replace(/[,.]/g, ""), { size: 10 });
      K.label(wave, L - 6, (top + bottom) / 2 + 4, "pressure", { anchor: "end", size: 11 });
      for (const t of WK.ticks(0, total / fs, 6)) K.label(wave, x(t * fs), WH - 2, `${t.toFixed(1)} s`, { size: 10 });
    }

    function drawPicture(l) {
      WK.clear(pic);
      const top = 8;
      const bottom = SH - 46;
      // Column l is one hop wide and sits under the middle of frame l, so that a column, the
      // box of its frame and the playing cursor agree. The strips at the two ends, where no
      // whole frame is centred, stay empty.
      pic.appendChild(WK.h("rect", { x: L, y: top, width: W - L - R, height: bottom - top, fill: "paper", stroke: "rule" }));
      pic.appendChild(WK.h("image", { href: pictureUrl, x: x((win - hop()) / 2), y: top, width: x(sh.frames * hop()) - x(0), height: bottom - top, preserveAspectRatio: "none", style: "image-rendering:pixelated" }));
      const cols = sh.columns;
      const yk = WK.lin([0, cols], [bottom, top]);
      if (bands === "mel") {
        const centres = melCentres(N_MELS, fs);
        for (const j of [0, 19, 39, 59, 79]) {
          K.label(pic, L - 6, yk(j + 0.5) + 4, `${K.fmtInt(centres[j])} Hz`, { anchor: "end", size: 10 });
          K.line(pic, L - 4, yk(j + 0.5), L, yk(j + 0.5));
        }
      } else {
        for (const f of [0, 2000, 4000, 6000, 8000, 10000]) {
          const yy = yk((f / (fs / 2)) * (cols - 1) + 0.5);
          K.label(pic, L - 6, yy + 4, f === 0 ? "0 Hz" : `${f / 1000} kHz`, { anchor: "end", size: 10 });
          K.line(pic, L - 4, yy, L, yy);
        }
      }
      const a = l * hop();
      pic.appendChild(WK.h("rect", { x: x(a), y: top, width: Math.max(2, x(a + win) - x(a)), height: bottom - top, fill: "none", stroke: "paper", "stroke-width": 1.5 }));
      for (const t of WK.ticks(0, total / fs, 6)) K.label(pic, x(t * fs), bottom + 13, `${t.toFixed(1)} s`, { size: 10 });
      // the scale of the colours, in words and in steps
      const steps = 24;
      const lx = L + 150;
      const lw = 260;
      const ly = SH - 16;
      for (let i = 0; i < steps; i++) {
        const [r, g, b] = ramp(i / (steps - 1));
        pic.appendChild(WK.h("rect", { x: lx + (lw * i) / steps, y: ly - 9, width: lw / steps + 0.5, height: 10, style: `fill:rgb(${r},${g},${b})` }));
      }
      K.label(pic, lx - 6, ly, `${K.fmtDb(floor, 0)} or quieter`, { anchor: "end", size: 10 });
      K.label(pic, lx + lw + 6, ly, "0 dB: the loudest cell of the picture", { anchor: "start", size: 10 });
    }

    function drawOne(l) {
      WK.clear(one);
      const top = 12;
      const bottom = PH - 34;
      const row = spec.rows[l];
      const n = row.length;
      const y = WK.lin([floor, 0], [bottom, top]);
      for (const d of WK.ticks(floor, 0, 5)) {
        K.line(one, L, y(d), W - R, y(d));
        K.label(one, L - 6, y(d) + 4, K.fmtDb(d, 0), { anchor: "end", size: 10 });
      }
      const xs = WK.lin([0, n - 1 + (bands === "mel" ? 1 : 0)], [L, W - R]);
      let d = "";
      if (bands === "mel") {
        for (let j = 0; j < n; j++) {
          const v = y(toDb(row[j], spec.max, floor));
          d += `${j ? "L" : "M"}${xs(j).toFixed(1)},${v.toFixed(1)}L${xs(j + 1).toFixed(1)},${v.toFixed(1)}`;
        }
        const centres = melCentres(N_MELS, fs);
        for (const j of [0, 19, 39, 59, 79]) K.label(one, xs(j + 0.5), bottom + 14, `band ${j + 1}: ${K.fmtInt(centres[j])} Hz`, { size: 10, anchor: j === 0 ? "start" : j === 79 ? "end" : "middle" });
      } else {
        for (let k = 0; k < n; k++) d += `${k ? "L" : "M"}${xs(k).toFixed(1)},${y(toDb(row[k], spec.max, floor)).toFixed(1)}`;
        for (const f of [0, 2000, 4000, 6000, 8000, 10000]) K.label(one, xs((f / (fs / 2)) * (n - 1)), bottom + 14, f === 0 ? "0 Hz" : `${f / 1000} kHz`, { size: 10 });
      }
      one.appendChild(WK.h("path", { d, fill: "none", stroke: "c2", "stroke-width": 1.6 }));
      K.label(one, (L + W - R) / 2, PH - 4, bands === "mel" ? "mel band (low to high)" : "frequency", { size: 11 });
    }

    function count() {
      const t = Math.floor(fields.samples.get());
      const w = Math.floor(fields.win.get());
      const h = Math.floor(fields.hop.get());
      if (!(t >= 1 && w >= 2 && h >= 1)) {
        sum.textContent = "Type three whole numbers: at least 1 sample, a frame of at least 2, a step of at least 1.";
        return;
      }
      const s = shape(t, w, h);
      if (!s.frames) {
        sum.textContent = `A frame of ${K.fmtInt(w)} samples does not fit in ${K.fmtInt(t)} samples, so there are 0 frames.`;
        return;
      }
      sum.textContent =
        `1 + ⌊(${K.fmtInt(t)} − ${K.fmtInt(w)}) ÷ ${K.fmtInt(h)}⌋ = ${K.fmtInt(s.frames)} whole frames. ` +
        `⌊${K.fmtInt(w)} ÷ 2⌋ + 1 = ${K.fmtInt(s.bins)} bins in each. ` +
        `The frames reach sample ${K.fmtInt(s.covered - 1)}, so the last ${K.fmtInt(s.left)} ${s.left === 1 ? "sample fits" : "samples fit"} in no whole frame. ` +
        `The power matrix is ${K.fmtInt(s.frames)} × ${K.fmtInt(s.bins)} = ${K.fmtInt(s.frames * s.bins)} numbers; ${N_MELS} mel filters turn it into ${K.fmtInt(s.frames)} × ${N_MELS} = ${K.fmtInt(s.frames * N_MELS)}.`;
    }

    function draw() {
      const l = current();
      frameS.set(l, true);
      const a = l * hop();
      placeButtons.forEach((b) => b.setAttribute("aria-pressed", String(frameNear(places[b.dataset.place], win, hop(), sh.frames) === l)));
      const key = `${win}/${div}/${bands}/${floor}`;
      if (key !== painted) {
        paintPicture();
        pictureUrl = canvas.toDataURL("image/png");
        painted = key;
      }
      drawWave(l);
      drawPicture(l);
      drawOne(l);
      paintCursor();
      const top = loudest(spec.rows[l], bands, win, fs);
      picTitle.textContent = bands === "mel" ? `The mel spectrogram: ${K.fmtInt(sh.frames)} frames across, ${N_MELS} bands up` : `The spectrogram: ${K.fmtInt(sh.frames)} frames across, ${K.fmtInt(sh.bins)} bins up`;
      oneTitle.textContent = `The spectrum of frame ${K.fmtInt(l)}: samples ${K.fmtInt(a)} to ${K.fmtInt(a + win - 1)}`;
      shown.shape.set(`${K.fmtInt(sh.frames)} × ${K.fmtInt(sh.columns)}`);
      shown.shape.hint.textContent = bands === "mel" ? `frames × mel bands, pooled from ${K.fmtInt(sh.bins)} bins` : `frames × bins; ${K.fmtInt(win)} ÷ 2 + 1 = ${K.fmtInt(sh.bins)} bins`;
      shown.hop.set(ms(hop()));
      shown.hop.hint.textContent = `${K.fmtInt(hop())} samples; a frame lasts ${ms(win)}`;
      shown.grid.set(`${K.fmtNum(fs / win, 1)} Hz`);
      shown.grid.hint.textContent = `${K.fmtInt(fs)} ÷ ${K.fmtInt(win)}, the FFT length`;
      shown.apart.set(`${K.fmtNum(resolutionHz(win, fs), 0)} Hz`);
      shown.apart.hint.textContent = "two bins: set by how long the frame lasts";
      const where = bands === "mel" ? `band ${top.index + 1} of ${N_MELS}, centred near ${K.fmtInt(top.hz)} Hz` : `bin ${K.fmtInt(top.index)}, ${K.fmtInt(binHz(top.index, win, fs))} Hz`;
      say.say(`Frame ${K.fmtInt(l)} of ${K.fmtInt(sh.frames)} starts at ${ms(a)} and lasts ${ms(win)}. Its strongest part is ${where}, ${K.fmtDb(-toDb(top.power, spec.max, -200))} under the loudest cell of the picture.` + (empty ? ` At this frame length the bins are ${K.fmtNum(fs / win, 0)} Hz apart, further than the lowest mel bands are wide: ${empty} of the ${N_MELS} bands hold no bin, and stay dark whatever the sound.` : ""));
      const rate = K.deviceRate();
      frame.note.textContent =
        `Window: Hann. FFT length: the frame length, with no zero padding. No centring and no padding at the ends, so a frame that would run past the last sample is not made. Decibels are 10 log₁₀ of power over the largest power in the picture. ` +
        `Mel bands: ${N_MELS} triangles of height 1, equally spaced in mels from 0 Hz to ${K.fmtInt(fs / 2)} Hz. Recording: ${CLIP.source}, ${CLIP.speaker}, public domain, ${K.fmtInt(fs)} samples a second.` +
        (rate ? ` Your sound device runs at ${K.fmtInt(rate)} samples a second; the pictures use the file's samples.` : "");
    }

    recompute();
    count();
    frame.root.hmsSpec = {
      read: () => ({ win, hop: hop(), bands, floor, empty, frames: sh.frames, columns: sh.columns, l: current(), state: audio.state, tiles: Object.values(shown).map((t) => t.root.querySelector(".widget-stat-value").textContent), status: say.root.textContent, sum: sum.textContent }),
      top: () => loudest(spec.rows[current()], bands, win, fs),
      stop: () => audio.stop(),
    };
  }
}
