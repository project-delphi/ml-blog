// Checks the lab of Part 2 (speckit.js) against the Python reference in
// checks/ref/speclab.json and checks/ref/stft.json, and against hand calculations.
//   node series/how-machines-speak/widgets/check_spec.mjs
import fs from "node:fs";
import * as M from "./speakmath.js";
import * as S from "./speckit.js";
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
const ref = JSON.parse(fs.readFileSync(here("../checks/ref/speclab.json"), "utf8"));
const stft = JSON.parse(fs.readFileSync(here("../checks/ref/stft.json"), "utf8"));
const bytes = fs.readFileSync(here(`../audio/${CLIP.file}`));
const wav = M.parseWav(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength));
const x = M.toFloat(wav.pcm);
const fsr = wav.fs;

// --- how many frames, at every setting the lab offers ------------------------------------------
for (const c of ref.counts) ok(S.shape(x.length, c.win, c.win / c.div).frames === c.frames, `frames at window ${c.win}, hop ${c.win / c.div}`);
ok(ref.counts.length === S.WINDOWS.length * S.HOP_DIVS.length, "every window and hop of the lab has a reference");
for (const c of stft.frame_counts) ok(M.frameCount(c.samples, c.win, c.hop) === c.frames, `frames of ${c.samples} samples at ${c.win}/${c.hop}`);

// --- the one-second toy, by hand ---------------------------------------------------------------
const toy = S.shape(24000, 600, 240);
ok(toy.frames === 98 && toy.frames === 1 + Math.floor((24000 - 600) / 240), "the toy has 98 frames");
ok(toy.bins === 301, "a frame of 600 gives 301 bins");
ok(toy.covered === 23880 && toy.left === 120, "the toy's frames reach sample 23,879 and leave 120 samples");
ok(S.shape(24000, 600, 240, 600, "mel").columns === 80, "the mel picture has 80 columns");
ok(S.shape(599, 600, 240).frames === 0 && S.shape(600, 600, 240).frames === 1, "a frame must fit");
ok(1 + Math.floor((48000 - 1200) / 300) === 157 && S.shape(48000, 1200, 300).frames === 157 && S.shape(48000, 1200, 300).bins === 601, "the exercise: 157 frames of 601 bins");

// --- four samples by the definition -----------------------------------------------------------
const four = M.powerSpectrum(Float64Array.from([1, 0, -1, 0]), 4);
ok(near(Math.sqrt(four[0]), 0) && near(Math.sqrt(four[1]), 2) && near(Math.sqrt(four[2]), 0, 1e-9), "the four-sample DFT has sizes 0, 2, 0");

// --- the real clip at the lab's opening settings ----------------------------------------------
const d = ref.default;
const lin = S.analyse(x, d.win, d.hop, "linear", fsr);
const mel = S.analyse(x, d.win, d.hop, "mel", fsr);
ok(lin.rows.length === d.frames && lin.rows[0].length === d.bins, "the opening picture is 540 by 257");
ok(mel.rows.length === d.frames && mel.rows[0].length === 80, "the mel picture is 540 by 80");
ok(near(lin.max, ref.max_power, 1e-9), "the largest power in the picture");
ok(near(mel.max, ref.max_mel, 1e-9), "the largest mel value in the picture");
for (const [name, p] of Object.entries(ref.places)) {
  const l = S.frameNear(p.middle, d.win, d.hop, d.frames);
  ok(l === p.frame, `the frame at the ${name}`);
  const a = S.loudest(lin.rows[l], "linear", d.win, fsr);
  const b = S.loudest(mel.rows[l], "mel", d.win, fsr);
  ok(a.index === p.loudest_bin && near(a.power, p.loudest_bin_power, 1e-9), `the loudest bin at the ${name}`);
  ok(b.index === p.loudest_band && near(b.power, p.loudest_band_power, 1e-9), `the loudest band at the ${name}`);
  let hi = 0;
  let all = 0;
  lin.rows[l].forEach((v, k) => {
    all += v;
    if (S.binHz(k, d.win, fsr) >= 4000) hi += v;
  });
  ok(near(hi / all, p.share_above_4khz, 1e-9), `the share of power above 4 kHz at the ${name}`);
}
ok(CLIP.landmarks.vowel && CLIP.landmarks.hiss && CLIP.landmarks.pause, "the three places exist in the clip data");
ok(Math.round((CLIP.landmarks.vowel.from + CLIP.landmarks.vowel.to) / 2) === ref.places.vowel.middle, "the lab and the reference point at the same sample");
const centres = S.melCentres(80, fsr);
ok(centres.every((c, j) => near(c, ref.mel_centres[j], 1e-9)), "the centres of the 80 mel bands");

// --- small parts --------------------------------------------------------------------------------
ok(near(S.resolutionHz(512, 22050), 86.1328125), "two bins of a 512-sample frame are 86 Hz");
ok(S.toDb(1, 1, -70) === 0 && S.toDb(1e-9, 1, -70) === -70 && near(S.toDb(0.01, 1, -70), -20), "decibels and the floor");
ok(S.ramp(0).join() === "0,0,4" && S.ramp(1).join() === "252,253,191" && S.ramp(2).join() === "252,253,191", "the colour ramp is clamped");
ok(S.frameNear(0, 512, 128, 540) === 0 && S.frameNear(1e9, 512, 128, 540) === 539, "a frame index stays inside the picture");

// --- what the page types by hand ---------------------------------------------------------------
// --- mel bands that hold no bin: a short frame cannot fill 80 of them --------------------------
ok(S.emptyBands(128, 22050) === 16 && S.emptyBands(256, 22050) === 4 && [512, 1024, 2048].every((w) => S.emptyBands(w, 22050) === 0), "empty mel bands: 16 at 128 samples, 4 at 256, none from 512");

const pagePath = here("../../../posts/how-machines-speak-waveform-to-image/index.qmd");
if (fs.existsSync(pagePath)) {
  const page = fs.readFileSync(pagePath, "utf8").replace(/\s+/g, " ");
  const says = (s) => ok(page.includes(s), `the page says: ${s}`);
  says("= 1 + 97 = 98");
  says("The 98 frames reach sample 23,879. The last 120 samples");
  says("3 here, and 301 for a frame of 600");
  says("$157 \\times 80 = 12{,}560$");
  says("$24{,}000 / 1{,}200 = 20$ Hz");
  ok(157 * 80 === 12560 && 24000 / 1200 === 20 && 11 * 24000 / 600 === 440, "the sums of the exercise and of the code box");
}

console.log(`${checks - fails} of ${checks} checks passed`);
process.exit(fails ? 1 : 0);
