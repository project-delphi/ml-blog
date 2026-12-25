// How Machines Learn to Speak — the arithmetic of Part 5's lab (which sound does a frame belong to?).
//
// Pure functions, no DOM: node checks them (check_align.mjs) against hmspeak/align.py.
// Every number here is constructed, small enough to multiply by hand.

export const TOKENS = ["m", "a", "s"];
// Constructed: one row of two numbers for each sound. A real model learns hundreds per sound.
export const E = [
  [0.2, 0.8],
  [0.9, 0.5],
  [0.4, 0.1],
];
export const START = [2, 3, 1];
export const HOPS = {
  toy: { hop: 240, fs: 24000, name: "10 ms a frame (the toy case: 24,000 Hz, hop 240)" },
  lj: { hop: 256, fs: 22050, name: "11.6 ms a frame (LJ Speech: 22,050 Hz, hop 256)" },
};
// Constructed attention patterns: six frames, three sounds, every row sums to 1.
export const SOFT = {
  clean: [[0.9, 0.1, 0], [0.7, 0.3, 0], [0.2, 0.8, 0], [0, 0.9, 0.1], [0, 0.7, 0.3], [0, 0.1, 0.9]],
  skip: [[0.9, 0.1, 0], [0.8, 0.2, 0], [0.5, 0.2, 0.3], [0.1, 0.1, 0.8], [0, 0.1, 0.9], [0, 0, 1]],
  repeat: [[0.9, 0.1, 0], [0.2, 0.8, 0], [0.8, 0.2, 0], [0.1, 0.9, 0], [0, 0.8, 0.2], [0, 0.1, 0.9]],
};

// Which sound each frame belongs to: durations [2, 3, 1] give [0, 0, 1, 1, 1, 2].
export const expand = (d) => d.flatMap((n, i) => Array(n).fill(i));
// The alignment matrix: one row per frame, one column per sound, a single 1 in each row.
export const alignment = (d) => expand(d).map((i) => TOKENS.map((_, j) => (i === j ? 1 : 0)));
export const matmul = (A, B) => A.map((row) => B[0].map((_, c) => row.reduce((s, v, k) => s + v * B[k][c], 0)));
// Speed: every length times alpha, rounded to whole frames (halves go up).
export const scale = (d, alpha) => d.map((n) => Math.floor(n * alpha + 0.5 + 1e-9));
export const frameMs = ({ hop, fs }) => (1000 * hop) / fs;
export const colSums = (A) => (A.length ? A[0].map((_, c) => A.reduce((s, row) => s + row[c], 0)) : TOKENS.map(() => 0));
// The sound each frame attends to most (the first one, when two tie).
export const focus = (A) => A.map((row) => row.indexOf(Math.max(...row)));

// Read a list of focused sounds as a listener would: which are never said, and does it go back?
export function verdict(path) {
  const skipped = TOKENS.map((_, i) => i).filter((i) => !path.includes(i));
  const back = path.some((v, i) => i > 0 && v < path[i - 1]);
  const said = path.filter((v, i) => i === 0 || v !== path[i - 1]);
  return { skipped, back, said, ok: !back && skipped.length === 0 };
}
