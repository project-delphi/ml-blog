// datakit.js: the arithmetic of the lab of Part 3, "Which rows would you keep?". No page, no
// drawing: check_data.mjs runs these functions under node against the Python reference.

import { mulberry32 } from "./speakmath.js";

// Lower-case words with punctuation removed; digits and apostrophes are kept.
export const words = (text) =>
  text
    .toLowerCase()
    .replace(/’/g, "'")
    .replace(/[^a-z0-9']+/g, " ")
    .trim()
    .split(" ")
    .filter(Boolean);

// The fewest substitutions, deletions and insertions that turn the reference words into the
// heard words: {s, d, i, n}, where n is the number of reference words.
export function editCounts(ref, hyp) {
  const R = ref.length;
  const H = hyp.length;
  const cost = Array.from({ length: R + 1 }, (_, i) => {
    const row = new Array(H + 1).fill(0);
    row[0] = i;
    return row;
  });
  for (let j = 0; j <= H; j++) cost[0][j] = j;
  for (let i = 1; i <= R; i++) for (let j = 1; j <= H; j++) cost[i][j] = Math.min(cost[i - 1][j - 1] + (ref[i - 1] === hyp[j - 1] ? 0 : 1), cost[i - 1][j] + 1, cost[i][j - 1] + 1);
  let i = R;
  let j = H;
  const out = { s: 0, d: 0, i: 0, n: R };
  while (i > 0 || j > 0) {
    if (i > 0 && j > 0 && cost[i][j] === cost[i - 1][j - 1] + (ref[i - 1] === hyp[j - 1] ? 0 : 1)) {
      if (ref[i - 1] !== hyp[j - 1]) out.s++;
      i--;
      j--;
    } else if (i > 0 && cost[i][j] === cost[i - 1][j] + 1) {
      out.d++;
      i--;
    } else {
      out.i++;
      j--;
    }
  }
  return out;
}

// Word error rate: (substitutions + deletions + insertions) / words in the reference.
export function wer(reference, heard) {
  const c = editCounts(words(reference), words(heard));
  return (c.s + c.d + c.i) / c.n;
}

// Judge every row. A row is rejected when its sound is the same as an earlier row's, when its
// longest inner silence is over the limit, or when the label and the recogniser disagree on
// more than the allowed share of words. `limits` = {silence (s), wer (0..1)}.
export function judge(rows, limits) {
  const seen = new Map();
  return rows.map((row) => {
    const reasons = [];
    if (seen.has(row.sha)) reasons.push({ rule: "duplicate", text: `same sound as ${seen.get(row.sha)}` });
    else seen.set(row.sha, row.id);
    if (row.silence > limits.silence + 1e-9) reasons.push({ rule: "silence", text: `a silence of ${row.silence.toFixed(2)} s` });
    if (row.wer > limits.wer + 1e-9) reasons.push({ rule: "wer", text: `the recogniser disagrees on ${Math.round(100 * row.wer)}% of the words` });
    return { row, kept: reasons.length === 0, reasons };
  });
}

export function summary(judged) {
  const kept = judged.filter((j) => j.kept);
  const broken = judged.filter((j) => j.row.kind === "broken");
  const real = judged.filter((j) => j.row.kind === "real");
  return {
    rows: judged.length,
    kept: kept.length,
    keptSeconds: kept.reduce((a, j) => a + j.row.seconds, 0),
    allSeconds: judged.reduce((a, j) => a + j.row.seconds, 0),
    brokenCaught: broken.filter((j) => !j.kept).length,
    broken: broken.length,
    realLost: real.filter((j) => !j.kept).length,
    real: real.length,
  };
}

// What the silence limit alone would keep of the whole LJ Speech corpus. `table` holds one
// entry per measured silence value: [seconds of silence, clips, total seconds].
export function corpusKept(table, maxSilence) {
  let clips = 0;
  let seconds = 0;
  let allClips = 0;
  let allSeconds = 0;
  for (const [s, c, t] of table) {
    allClips += c;
    allSeconds += t;
    if (s <= maxSilence + 1e-9) {
      clips += c;
      seconds += t;
    }
  }
  return { clips, hours: seconds / 3600, allClips, allHours: allSeconds / 3600 };
}

// ------------------------------------------------------------------ six made-up speakers
// A teaching fixture, not data: six speakers, six clips each, every clip five seconds long.
// The numbers are the made-up share of words on which a recogniser disagrees with the label.
// Speakers S5 and S6 have an accent that the made-up recogniser hears badly.
export const CLIP_SECONDS = 5;
export const FIXTURE = [
  { speaker: "S1", accent: "A", wer: [0, 3, 5, 0, 8, 4] },
  { speaker: "S2", accent: "A", wer: [2, 0, 6, 3, 0, 9] },
  { speaker: "S3", accent: "A", wer: [4, 7, 0, 2, 5, 0] },
  { speaker: "S4", accent: "A", wer: [0, 5, 3, 10, 0, 6] },
  { speaker: "S5", accent: "B", wer: [12, 25, 18, 9, 31, 22] },
  { speaker: "S6", accent: "B", wer: [28, 15, 11, 35, 19, 24] },
];
export const PER_SPEAKER = FIXTURE[0].wer.length;
export const FIXTURE_CLIPS = FIXTURE.length * PER_SPEAKER;

// Which fixture clips survive the recogniser limit (a share, 0..1).
export function fixtureKept(maxWer) {
  const perSpeaker = FIXTURE.map((s) => s.wer.map((w) => w / 100 <= maxWer + 1e-9));
  const count = (rows) => rows.reduce((a, r) => a + r.filter(Boolean).length, 0);
  const kept = count(perSpeaker);
  const keptB = count(perSpeaker.filter((_, i) => FIXTURE[i].accent === "B"));
  const allB = FIXTURE.filter((s) => s.accent === "B").length * PER_SPEAKER;
  return {
    perSpeaker,
    kept,
    speakersLeft: perSpeaker.filter((r) => r.some(Boolean)).length,
    shareB: kept ? keptB / kept : 0,
    shareBBefore: allB / FIXTURE_CLIPS,
    minutes: (kept * CLIP_SECONDS) / 60,
  };
}

// Hold out six clips for testing. "random": six clips drawn from all 36. "speaker": every
// clip of one speaker. Returns a 6 x 6 table of booleans, true = in the test set.
export function split(kind, seed) {
  const rand = mulberry32(seed);
  const test = FIXTURE.map(() => new Array(PER_SPEAKER).fill(false));
  if (kind === "speaker") {
    test[Math.floor(rand() * FIXTURE.length)].fill(true);
    return test;
  }
  const order = Array.from({ length: FIXTURE_CLIPS }, (_, k) => k);
  for (let k = order.length - 1; k > 0; k--) {
    const j = Math.floor(rand() * (k + 1));
    [order[k], order[j]] = [order[j], order[k]];
  }
  for (const k of order.slice(0, PER_SPEAKER)) test[Math.floor(k / PER_SPEAKER)][k % PER_SPEAKER] = true;
  return test;
}

// How many test clips have a speaker who also has clips in the training set.
export function leaks(test) {
  let leaked = 0;
  let total = 0;
  test.forEach((row) => {
    const inTest = row.filter(Boolean).length;
    total += inTest;
    if (inTest < row.length) leaked += inTest;
  });
  return { leaked, total, speakersInTest: test.filter((r) => r.some(Boolean)).length };
}
