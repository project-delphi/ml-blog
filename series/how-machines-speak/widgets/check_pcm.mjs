// Checks the shared arithmetic (speakmath.js) and the lab of Part 1 (pcmkit.js) against the
// Python reference in checks/ref/pcm.json, against hand calculations, and against every
// number that the page writes about its lab.
//   node series/how-machines-speak/widgets/check_pcm.mjs
import fs from "node:fs";
import * as M from "./speakmath.js";
import * as P from "./pcmkit.js";
import { CLIP } from "./clipdata.js";

let fails = 0;
let checks = 0;
function ok(cond, what) {
  checks++;
  if (!cond) {
    fails++;
    console.log(`FAIL ${what}`);
  }
}
const near = (a, b, tol = 1e-9) => Math.abs(a - b) <= tol * Math.max(1, Math.abs(b));
const here = (p) => new URL(p, import.meta.url);
const ref = JSON.parse(fs.readFileSync(here("../checks/ref/pcm.json"), "utf8"));
const bytes = fs.readFileSync(here(`../audio/${CLIP.file}`));
const wav = M.parseWav(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength));

// --- the file ---------------------------------------------------------------------------------
ok(wav.fs === ref.fs && wav.fs === CLIP.fs, "the sample rate of the file");
ok(wav.pcm.length === ref.samples && wav.pcm.length === CLIP.samples, "the number of samples");
ok(wav.fileBytes === ref.file_bytes && wav.payloadBytes === ref.payload_bytes, "the bytes of the file and of its samples");
ok(wav.payloadBytes === 2 * wav.pcm.length, "two bytes per sample");
ok(ref.first16.every((v, i) => wav.pcm[i] === v), "the first sixteen samples");
ok(CLIP.words.every((w, i) => w.from < w.to && (i === 0 || CLIP.words[i - 1].to <= w.from) && w.to <= wav.pcm.length), "the words are in order and inside the clip");

// a file written here reads back the same
const round = M.parseWav(M.encodeWav(wav.pcm.subarray(0, 1000), 24000));
ok(round.fs === 24000 && round.headerBytes === 44 && round.pcm.every((v, i) => v === wav.pcm[i]), "encodeWav and parseWav agree");

// --- the reference second: 24 kHz, mono, 16 bits -------------------------------------------------
ok(P.payloadBytes(24000, 16) === 48000, "one second at 24 kHz and 16 bits is 48,000 bytes of samples");
ok(P.payloadBytes(24000, 8) === 24000 && P.payloadBytes(24000, 16, 2) === 96000, "bytes at 8 bits, and in stereo");
ok(M.encodeWav(new Int16Array(24000), 24000).byteLength === 48044, "and 48,044 bytes as a WAV file with the smallest header");

// --- floats ---------------------------------------------------------------------------------------
const f = M.toFloat(Int16Array.from([-32768, -16384, 0, 16384, 32767]));
ok(f[0] === -1 && f[1] === -0.5 && f[2] === 0 && f[3] === 0.5 && near(f[4], 32767 / 32768, 1e-7), "a float is the whole number over 32,768");

// --- fewer bits -----------------------------------------------------------------------------------
// by hand: at 4 bits the step is 4,096; 5,000 is nearer to 4,096 than to 8,192; 32,767 would
// round to 32,768, which a signed 4-bit number cannot hold, so it stays at 7 x 4,096
const hand = M.requantise(Int16Array.from([5000, -5000, 2047, 2048, -2048, -2049, 32767, -32768, 0]), 4);
ok([4096, -4096, 0, 4096, 0, -4096, 28672, -32768, 0].every((v, i) => hand[i] === v), "requantise by hand at 4 bits");
ok(M.requantise(wav.pcm, 16).every((v, i) => v === wav.pcm[i]), "16 bits changes nothing");
for (const [bits, row] of Object.entries(ref.bits)) {
  const b = Number(bits);
  const q = M.requantise(wav.pcm, b);
  const step = 2 ** (16 - b);
  ok(row.first16.every((v, i) => q[i] === v), `the first sixteen samples at ${b} bits`);
  let mx = -Infinity;
  let mn = Infinity;
  let worst = 0;
  const levels = new Set();
  for (let i = 0; i < q.length; i++) {
    mx = Math.max(mx, q[i]);
    mn = Math.min(mn, q[i]);
    worst = Math.max(worst, Math.abs(q[i] - wav.pcm[i]));
    levels.add(q[i]);
  }
  ok(mx === row.max && mn === row.min, `the largest and smallest value at ${b} bits`);
  ok(q.every((v) => v % step === 0) && levels.size <= 2 ** b, `at ${b} bits every value is a multiple of ${step}, and there are at most ${2 ** b} of them`);
  ok(worst <= step / 2, `no sample moves by more than half a step at ${b} bits`);
  for (const [name, [from, to]] of Object.entries(ref.spans)) {
    const st = P.selectionStats(wav.pcm, q, wav.fs, from, to, b);
    const want = row[name];
    ok(near(st.signalRms, want.signal_rms, 1e-9) && near(st.errorRms, want.error_rms, 1e-9), `RMS of signal and error, ${name}, ${b} bits`);
    ok(want.snr_db === null ? st.snr === Infinity : near(st.snr, want.snr_db, 1e-9), `signal over error, ${name}, ${b} bits`);
    ok(st.count === to - from && st.levels === 2 ** b && st.step === step && near(st.seconds, (to - from) / wav.fs), `the counts of ${name} at ${b} bits`);
  }
}

// --- the selection ----------------------------------------------------------------------------------
const stops = P.lengthStops(wav.pcm.length, wav.fs);
ok(stops[0] === 16 && stops[stops.length - 1] === wav.pcm.length && stops.every((v, i) => i === 0 || v > stops[i - 1]), "the length stops rise from 16 samples to the whole clip");
ok(stops[P.nearestStop(stops, 50)] === 48 && stops[P.nearestStop(stops, 1e9)] === wav.pcm.length, "the nearest stop");
for (const [from, len] of [[-50, 100], [0, 16], [wav.pcm.length - 5, 100], [1000, 1e9], [12.4, 48]]) {
  const s = P.clampSelection(from, len, wav.pcm.length);
  ok(s.from >= 0 && s.to <= wav.pcm.length && s.to - s.from === Math.min(len, wav.pcm.length), `a selection stays inside the clip (${from}, ${len})`);
}
const views = P.presets(CLIP);
ok(views.sentence.from === 0 && views.sentence.to === wav.pcm.length && views.samples.to - views.samples.from === 48, "the zoom presets");
for (const v of Object.values(views)) ok(stops.includes(v.to - v.from) || v.to - v.from === views.vowel.to - views.vowel.from || v.to - v.from === views.cycles.to - views.cycles.from, "a preset's length is a stop of the slider");
const rows = P.sampleRows(wav.pcm, M.requantise(wav.pcm, 8), wav.fs, views.samples.from, 8);
ok(rows.length === 8 && rows.every((r, i) => r.n === views.samples.from + i && r.value === wav.pcm[r.n] && near(r.float, r.value / 32768) && r.error === r.reduced - r.value && near(r.ms, (1000 * r.n) / wav.fs)), "the rows of the table");

// --- the envelope that the drawing uses ---------------------------------------------------------------
const env = M.envelope(wav.pcm, 0, wav.pcm.length, 644);
let top = -Infinity;
let bottom = Infinity;
for (const v of wav.pcm) {
  top = Math.max(top, v);
  bottom = Math.min(bottom, v);
}
ok(Math.max(...env.hi) === top && Math.min(...env.lo) === bottom, "the envelope keeps the largest and the smallest sample");

// --- what the page types by hand ------------------------------------------------------------------------
// The clip's own numbers reach the page from Python cells, which use the functions that
// checks/ref/pcm.json was written with. The made-up cases are typed, so they are checked here.
const pagePath = here("../../../posts/how-machines-speak-numbers-in-a-word/index.qmd");
if (fs.existsSync(pagePath)) {
  const page = fs.readFileSync(pagePath, "utf8").replace(/\s+/g, " ");
  const says = (s) => ok(page.includes(s), `the page says: ${s}`);
  says(`| 24,000 × 2 | ${M.fmtInt(P.payloadBytes(24000, 16))} |`);
  says(`| 48,000 + 44 | ${M.fmtInt(M.encodeWav(new Int16Array(24000), 24000).byteLength)} |`);
  says(`24,000 × 4 = ${M.fmtInt(24000 * 4)}`);
  says(`${M.fmtInt(P.payloadBytes(60 * 48000, 24, 2))} bytes`);
  says(`they are $2^{16-4} = 4{,}096$ apart`);
  ok(2 ** (16 - 4) === 4096 && 4096 / 2 === 2048 && page.includes("up to 2,048"), "the levels at 4 bits");
  ok(128000 / 8 === 16000 && 22050 * 2 === 44100 && page.includes("16,000 bytes") && page.includes("takes 44,100"), "bytes a second of the MP3 and of the WAV");
  ok(near(6.02 * 8 + 1.76, 49.92, 1e-9) && page.includes("49.9 dB at 8 bits"), "the rule of thumb at 8 bits");
  ok(near(ref.bits["12"].clip.snr_db - ref.bits["8"].clip.snr_db, 24, 0.05), "from 12 bits to 8 bits the clip loses about 24 dB");
}

console.log(`${checks - fails} of ${checks} checks passed`);
process.exit(fails ? 1 : 0);
