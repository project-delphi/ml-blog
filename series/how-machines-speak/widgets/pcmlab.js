// pcmlab.js: the lab of Part 1, "Zoom in until you can count". It shows one real recording as
// the numbers that it is: the whole sentence, a selection that the reader moves and resizes,
// the samples of that selection in a table, and the same samples kept at fewer bits. The
// numbers are in pcmkit.js and speakmath.js, which check_pcm.mjs checks; this file shows them.
// A page mounts the lab in an OJS cell:
//
//   import {pcmLab} from "../../series/how-machines-speak/widgets/pcmlab.js"
//   pcmLab({wav: await FileAttachment("../../series/how-machines-speak/audio/LJ020-0104.wav").url()})
//
// It needs the widget kit (window.WK), which every post loads.

import { CLIP } from "./clipdata.js";
import * as K from "./speakkit.js";
import { lengthStops, nearestStop, clampSelection, presets, payloadBytes, selectionStats, sampleRows } from "./pcmkit.js";

const W = 720;
const L = 62;
const R = 14;
const OH = 104; // the overview
const DH = 250; // the detail
const TABLE_ROWS = 8;
const START = { preset: "sentence", bits: 8, listen: "original" };

export function pcmLab({ wav } = {}) {
  const WK = window.WK;
  K.style();
  const frame = WK.frame({
    title: "Zoom in until you can count",
    note: "",
  });
  const say = K.status();
  frame.root.insertBefore(say.root, frame.note);
  say.say("Loading the recording…");
  K.loadWav(wav).then(
    (rec) => build(rec),
    (err) => say.fail(`${err.message}. The figure and the table under this lab show the same recording.`),
  );
  return frame.root;

  function build(rec) {
    const { pcm, float, fs } = rec;
    const total = pcm.length;
    const stops = lengthStops(total, fs);
    const views = presets(CLIP);
    let sel = { ...views[START.preset] };
    let bits = START.bits;
    let listen = START.listen;
    let q = K.requantise(pcm, bits);
    let qFloat = K.toFloat(q);
    let cursor = null;

    // ------------------------------------------------------------------ controls
    const words = WK.el(
      "div",
      { class: "hms-words", role: "group", "aria-label": "The words of the recording. Choose one to select it." },
      ...CLIP.words.map((w) => WK.el("button", { type: "button", class: "hms-word", text: w.name, "aria-pressed": "false", onclick: () => choose(w.from, w.to) })),
      WK.el("button", { type: "button", class: "hms-word", text: "(the pause)", "aria-pressed": "false", onclick: () => choose(CLIP.landmarks.pause.from, CLIP.landmarks.pause.to) }),
      WK.el("button", { type: "button", class: "hms-word", text: "(the “s” of Master)", "aria-pressed": "false", onclick: () => choose(CLIP.landmarks.hiss.from, CLIP.landmarks.hiss.to) }),
    );
    const zoom = WK.toggle({
      label: "Zoom",
      value: START.preset,
      options: [
        { value: "sentence", label: "Sentence" },
        { value: "vowel", label: "One vowel" },
        { value: "cycles", label: "A few cycles" },
        { value: "samples", label: "48 samples" },
      ],
      onchange: (v) => choose(views[v].from, views[v].to),
    });
    const startS = WK.slider({ label: "Selection starts at sample", min: 0, max: total - 1, step: 1, value: sel.from, fmt: (v) => K.fmtInt(v), oninput: (v) => choose(v, v + (sel.to - sel.from), true) });
    const lenS = WK.slider({
      label: "Selection length",
      min: 0,
      max: stops.length - 1,
      step: 1,
      value: nearestStop(stops, sel.to - sel.from),
      fmt: (i) => `${K.fmtInt(stops[i])} samples`,
      oninput: (i) => choose(sel.from, sel.from + stops[i], true),
    });
    const lenValue = lenS.root.querySelector(".widget-control-value");
    const startValue = startS.root.querySelector(".widget-control-value");
    const bitS = WK.slider({ label: "Bits kept per sample", min: 2, max: 16, step: 1, value: bits, fmt: (v) => `${v} bits`, oninput: (v) => setBits(v) });
    const listenT = WK.toggle({
      label: "Listen to",
      value: listen,
      options: [
        { value: "original", label: "The recording, 16 bits" },
        { value: "reduced", label: `${bits} bits` },
      ],
      onchange: (v) => {
        listen = v;
        audio.stop();
        draw();
      },
    });
    const reducedBtn = listenT.root.querySelectorAll("button")[1];

    const audio = K.player({
      onTime: (n) => {
        cursor = n;
        paintCursor();
      },
      onState: (s) => {
        pauseB.textContent = s === "paused" ? "Resume" : "Pause";
        pauseB.enable(s === "playing" || s === "paused");
        if (s === "ended" || s === "stopped") {
          cursor = null;
          paintCursor();
        }
        if (s === "playing") describe();
      },
    });
    const source = () => (listen === "reduced" ? qFloat : float);
    const start = (from, to) =>
      audio.play(source(), fs, from, to).catch((err) => say.fail(`The sound could not start: ${err.message}. The numbers on this page do not need it.`));
    const playSel = K.button("Play the selection", () => start(sel.from, sel.to), { primary: true });
    const playAll = K.button("Play the whole clip", () => start(0, total));
    const pauseB = K.button("Pause", () => (audio.state === "paused" ? audio.resume() : audio.pause()));
    pauseB.enable(false);
    const resetB = K.button("Reset", () => {
      audio.stop();
      bitS.set(START.bits, true);
      setBits(START.bits, true);
      listen = START.listen;
      listenT.set(listen, true);
      choose(views[START.preset].from, views[START.preset].to);
    });
    frame.controls.append(words, zoom.root, startS.root, lenS.root, bitS.root, listenT.root, K.row(playSel, pauseB, playAll, resetB));

    // -------------------------------------------------------------------- figure
    const over = WK.svg(W, OH, { "aria-label": "The whole recording as a waveform. The shaded stretch is the selection." });
    const detail = WK.svg(W, DH, { "aria-label": "The samples of the selection, in the recording and at the chosen number of bits." });
    frame.body.append(K.sub("The whole clip"), WK.el("div", { class: "hms-plot" }, over), K.sub("The selection"), WK.el("div", { class: "hms-plot" }, detail));
    const xo = WK.lin([0, total], [L, W - R]);
    const whole = K.envelope(pcm, 0, total, W - L - R);
    let peakAll = 0;
    for (let i = 0; i < total; i++) peakAll = Math.max(peakAll, Math.abs(pcm[i]));
    WK.drag(over, over, {
      start: (x) => choose(xo.invert(x) - (sel.to - sel.from) / 2, xo.invert(x) + (sel.to - sel.from) / 2, true),
      move: (x) => choose(xo.invert(x) - (sel.to - sel.from) / 2, xo.invert(x) + (sel.to - sel.from) / 2, true),
    });
    over.style.touchAction = "pan-y"; // a finger moving up or down still scrolls the page

    const tile = (label) => {
      const s = WK.stat({ label, value: "–", hint: " " });
      return { root: s.root, set: s.set, hint: s.root.querySelector(".widget-note") };
    };
    const shown = { count: tile("Samples in the selection"), time: tile("That lasts"), levels: tile("Levels a sample can take"), error: tile("Signal over error, in the selection"), whole: tile("Signal over error, in the whole clip") };
    frame.stats.append(...Object.values(shown).map((t) => t.root));
    const tbl = K.table({ caption: "", head: ["Sample n", "Time", "In the file (16 bits)", "As a fraction of full scale", "Kept", "Error"], left: [] });
    frame.root.insertBefore(tbl.root, say.root);

    // ------------------------------------------------------------------- actions
    function choose(from, to, quiet = false) {
      sel = clampSelection(from, Math.round(to - from), total);
      const length = sel.to - sel.from;
      // The start can go no further than leaves room for the selection; when the selection is
      // the whole clip there is nowhere to go, and the slider says so by being off.
      startS.input.max = String(Math.max(0, total - length));
      startS.input.disabled = length >= total;
      startS.set(sel.from, true);
      if (length >= total) startValue.textContent = "0: the selection is the whole clip";
      if (!quiet) lenS.set(nearestStop(stops, length), true);
      // A word is rarely one of the slider's stops: the readout gives the real length.
      lenValue.textContent = `${K.fmtInt(length)} samples`;
      const hit = Object.entries(views).find(([, v]) => v.from === sel.from && v.to === sel.to);
      zoom.set(hit ? hit[0] : null, true);
      audio.stop();
      draw();
    }
    function setBits(v, quiet = false) {
      bits = v;
      q = K.requantise(pcm, bits);
      qFloat = K.toFloat(q);
      reducedBtn.textContent = `${bits} bits`;
      audio.stop();
      if (!quiet) draw();
    }

    // -------------------------------------------------------------------- drawing
    let cursorLines = [];
    function paintCursor() {
      cursorLines.forEach((l) => l.remove());
      cursorLines = [];
      if (cursor === null) return;
      cursorLines.push(K.line(over, xo(cursor), 8, xo(cursor), OH - 22, { stroke: "c4", "stroke-width": 2 }));
      if (cursor >= sel.from && cursor <= sel.to && sel.to > sel.from) {
        const xd = WK.lin([sel.from, sel.to], [L, W - R]);
        cursorLines.push(K.line(detail, xd(cursor), 10, xd(cursor), DH - 44, { stroke: "c4", "stroke-width": 2 }));
      }
    }

    function drawOverview() {
      WK.clear(over);
      const y = WK.lin([-peakAll * 1.05, peakAll * 1.05], [OH - 24, 8]);
      over.appendChild(WK.h("rect", { x: xo(sel.from), y: 4, width: Math.max(2, xo(sel.to) - xo(sel.from)), height: OH - 24, fill: "accent", "fill-opacity": 0.16, stroke: "accent", "stroke-width": 1 }));
      over.appendChild(WK.h("path", { d: K.bandPath(whole.lo, whole.hi, L, W - R, y), fill: "ink", stroke: "ink", "stroke-width": 0.6 }));
      for (let t = 0; t <= total / fs; t += 0.5) {
        K.line(over, xo(t * fs), OH - 24, xo(t * fs), OH - 20, { stroke: "muted" });
        K.label(over, xo(t * fs), OH - 7, `${t.toFixed(1)} s`);
      }
      for (const w of CLIP.words) K.label(over, xo((w.from + w.to) / 2), 13, w.name.replace(/[,.]/g, ""), { size: 10 });
      K.label(over, L - 6, OH / 2 - 6, "air pressure", { anchor: "end", size: 10 });
    }

    function drawDetail(st) {
      WK.clear(detail);
      const { from, to } = sel;
      const count = to - from;
      const top = 10;
      const bottom = DH - 44;
      let peak = st.peak;
      for (let i = from; i < to; i++) peak = Math.max(peak, Math.abs(q[i]));
      peak = Math.max(peak, 4) * 1.12;
      const y = WK.lin([-peak, peak], [bottom, top]);
      const x = WK.lin([from, to], [L, W - R]);
      const xc = (n) => x(n + 0.5); // a sample sits in the middle of its own slot
      const few = count <= 400;
      // the levels that a sample may take at this number of bits, while they are few enough to see
      const lines = (2 * peak) / st.step;
      if (lines <= 44) {
        for (let lv = Math.ceil(-peak / st.step) * st.step; lv <= peak; lv += st.step) K.line(detail, L, y(lv), W - R, y(lv), { stroke: "c4", "stroke-opacity": 0.35, "stroke-dasharray": "2 3" });
      }
      for (const v of WK.ticks(-peak, peak, 4)) {
        K.line(detail, L - 4, y(v), L, y(v), { stroke: "muted" });
        K.label(detail, L - 7, y(v) + 4, K.fmtInt(v), { anchor: "end" });
      }
      K.line(detail, L, y(0), W - R, y(0), { stroke: "rule" });
      if (few) {
        const pts = (a) => Array.from({ length: count }, (_, i) => `${xc(from + i).toFixed(1)},${y(a[from + i]).toFixed(1)}`).join(" ");
        // what is kept, as steps: a held value for each sample's slot
        let d = "";
        for (let i = 0; i < count; i++) d += `${i ? "L" : "M"}${x(from + i).toFixed(1)},${y(q[from + i]).toFixed(1)}L${x(from + i + 1).toFixed(1)},${y(q[from + i]).toFixed(1)}`;
        if (bits < 16) detail.appendChild(WK.h("path", { d, fill: "none", stroke: "c4", "stroke-width": 1.6, "stroke-dasharray": "5 3" }));
        detail.appendChild(WK.h("polyline", { points: pts(pcm), fill: "none", stroke: "ink", "stroke-width": 1, "stroke-opacity": 0.45 }));
        if (count <= 130) for (let i = 0; i < count; i++) detail.appendChild(WK.h("circle", { cx: xc(from + i), cy: y(pcm[from + i]), r: count <= 64 ? 3 : 2, fill: "ink" }));
      } else {
        const cols = W - L - R;
        const a = K.envelope(pcm, from, to, cols);
        detail.appendChild(WK.h("path", { d: K.bandPath(a.lo, a.hi, L, W - R, y), fill: "ink", stroke: "ink", "stroke-width": 0.6 }));
        if (bits < 16) {
          const b = K.envelope(q, from, to, cols);
          detail.appendChild(WK.h("path", { d: K.bandPath(b.lo, b.hi, L, W - R, y), fill: "none", stroke: "c4", "stroke-width": 1, "stroke-dasharray": "4 3" }));
        }
      }
      // the time axis, in the unit that fits, and the sample numbers at both ends
      const seconds = count / fs;
      const unit = seconds >= 0.5 ? { k: 1, name: "s", d: 2 } : { k: 1000, name: "ms", d: seconds >= 0.02 ? 0 : 2 };
      for (const t of WK.ticks((from / fs) * unit.k, (to / fs) * unit.k, 6)) {
        const n = (t / unit.k) * fs;
        if (n < from || n > to) continue;
        K.line(detail, x(n), bottom, x(n), bottom + 4, { stroke: "muted" });
        K.label(detail, x(n), bottom + 17, `${t.toFixed(unit.d)} ${unit.name}`);
      }
      K.label(detail, L, DH - 6, `sample ${K.fmtInt(from)}`, { anchor: "start" });
      K.label(detail, W - R, DH - 6, `sample ${K.fmtInt(to - 1)}`, { anchor: "end" });
      // the key
      const ky = DH - 6;
      const kx = W / 2 - 150;
      K.line(detail, kx, ky - 4, kx + 22, ky - 4, { stroke: "ink", "stroke-width": 2 });
      K.label(detail, kx + 28, ky, "the recording", { anchor: "start", fill: "ink" });
      if (bits < 16) {
        K.line(detail, kx + 130, ky - 4, kx + 152, ky - 4, { stroke: "c4", "stroke-width": 1.6, "stroke-dasharray": "5 3" });
        K.label(detail, kx + 158, ky, `kept at ${bits} bits`, { anchor: "start", fill: "c4" });
      }
    }

    function describe() {
      const rate = K.deviceRate();
      const device = rate ? ` Your sound device runs at ${K.fmtInt(rate)} samples a second, so the browser converts on the way out; the numbers here are the file's.` : "";
      frame.note.textContent = `File: ${K.fmtInt(fs)} samples a second, ${rec.bits} bits a sample, ${rec.channels} channel, ${K.fmtInt(total)} samples, ${K.fmtInt(rec.fileBytes)} bytes of which ${K.fmtInt(rec.headerBytes)} are header. Recording: ${CLIP.source}, ${CLIP.speaker}, public domain. The word boundaries are estimates placed by eye.${device}`;
    }

    function draw() {
      const st = selectionStats(pcm, q, fs, sel.from, sel.to, bits);
      const all = selectionStats(pcm, q, fs, 0, total, bits);
      [...words.children].forEach((b, i) => {
        const w = i < CLIP.words.length ? CLIP.words[i] : i === CLIP.words.length ? CLIP.landmarks.pause : CLIP.landmarks.hiss;
        b.setAttribute("aria-pressed", String(w.from === sel.from && w.to === sel.to));
      });
      shown.count.set(K.fmtInt(st.count));
      shown.count.hint.textContent = `n = ${K.fmtInt(sel.from)} to ${K.fmtInt(sel.to - 1)}`;
      shown.time.set(st.seconds >= 1 ? K.fmtSec(st.seconds, 3) : K.fmtMs(st.seconds, st.seconds >= 0.02 ? 1 : 2));
      shown.time.hint.textContent = `${K.fmtInt(st.count)} ÷ ${K.fmtInt(fs)} s, from ${K.fmtSec(st.startSeconds)}`;
      shown.levels.set(K.fmtInt(st.levels));
      shown.levels.hint.textContent = bits === 16 ? "2¹⁶: every level of the file" : `2^${bits}, one every ${K.fmtInt(st.step)} of the file's levels`;
      shown.error.set(bits === 16 ? "no error" : K.fmtDb(st.snr));
      shown.error.hint.textContent = bits === 16 ? "the recording itself" : st.snr <= 0 ? `the error (${K.fmtNum(st.errorRms, 0)}) is larger than the signal (${K.fmtNum(st.signalRms, 0)})` : `signal ${K.fmtNum(st.signalRms, 0)}, error ${K.fmtNum(st.errorRms, 0)}, both RMS`;
      shown.whole.set(bits === 16 ? "no error" : K.fmtDb(all.snr));
      shown.whole.hint.textContent = `${K.fmtInt(payloadBytes(total, bits))} bytes of samples at ${bits} bits`;
      const rows = sampleRows(pcm, q, fs, sel.from, TABLE_ROWS);
      tbl.caption(`The first ${rows.length} samples of the selection. “Kept” is the value at ${bits} bits, on the file's scale.`);
      tbl.set(rows.map((r) => [K.fmtInt(r.n), `${r.ms.toFixed(3)} ms`, K.fmtInt(r.value), r.float.toFixed(5), K.fmtInt(r.reduced), (r.error > 0 ? "+" : r.error < 0 ? "−" : "") + K.fmtInt(Math.abs(r.error))]));
      drawOverview();
      drawDetail(st);
      paintCursor();
      describe();
      const erased = bits < 16 && q.subarray(sel.from, sel.to).every((v) => v === 0);
      const what =
        bits === 16
          ? "Nothing is thrown away at 16 bits."
          : erased
            ? `At ${bits} bits every sample in this stretch is rounded to zero: the sound here has been erased.`
            : st.snr <= 0
              ? `At ${bits} bits the error in this stretch is larger than the sound itself.`
              : `At ${bits} bits the sound in this stretch is ${K.fmtDb(st.snr)} above the error.`;
      if (erased) shown.error.hint.textContent = "every kept sample is 0, so the error is the whole sound";
      say.say(`Selected: ${K.fmtInt(st.count)} samples, ${K.fmtSec(st.startSeconds)} to ${K.fmtSec(st.endSeconds)}. ${what} The play buttons sound ${listen === "reduced" ? `the ${bits}-bit version` : "the recording as it is"}.`);
    }

    choose(sel.from, sel.to);
    // a hook for the browser checks
    frame.root.hmsPcm = {
      set: ({ from, to, bits: b, listen: l } = {}) => {
        if (b !== undefined) {
          bitS.set(b, true);
          setBits(b, true);
        }
        if (l !== undefined) {
          listen = l;
          listenT.set(l, true);
        }
        if (from !== undefined) choose(from, to);
        else draw();
      },
      read: () => ({ sel, bits, listen, state: audio.state, tiles: Object.values(shown).map((t) => t.root.querySelector(".widget-stat-value").textContent), status: say.root.textContent }),
      play: () => start(sel.from, sel.to),
      stop: () => audio.stop(),
    };
  }
}
