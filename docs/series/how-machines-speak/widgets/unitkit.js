// How Machines Learn to Speak — the arithmetic of Part 4's lab (choosing recorded pieces).
//
// Pure functions, no DOM: node can check them (check_unit.mjs) against the Python
// reference (hmspeak/units.py). The sound is real, cut from the clip. The costs are
// made up, small enough to add by hand.

export const UNITS = ["ma", "s", "ter"];
export const NAMES = ["A", "B"];
export const WHERE = { A: "first “Master”", B: "second “master”" };
// Start and end of each piece in seconds, estimated by eye from the spectrogram.
export const CUTS = {
  A: [[0.02, 0.25], [0.25, 0.345], [0.345, 0.475]],
  B: [[2.195, 2.45], [2.45, 2.545], [2.545, 2.7]],
};
// Made-up: how badly each piece fits what the sentence wants at that place.
export const TARGET = { A: [1, 2, 4], B: [3, 1, 1] };
// Made-up: the cost of changing recording after piece 0 and after piece 1.
export const JOIN = [4, 1];
// Measured on the clip (hmspeak.units.measured): length, level, median pitch.
export const MEASURED = {
  A: [{ ms: 230, db: -18.9, pitch: 229 }, { ms: 95, db: -24.9, pitch: null }, { ms: 130, db: -24.9, pitch: 195 }],
  B: [{ ms: 255, db: -24.6, pitch: 176 }, { ms: 95, db: -30.7, pitch: null }, { ms: 155, db: -27.0, pitch: 151 }],
};

export const joinCost = (boundary, left, right) => (left === right ? 0 : JOIN[boundary]);

export function allPaths() {
  const out = [];
  for (const a of NAMES) for (const b of NAMES) for (const c of NAMES) out.push(a + b + c);
  return out;
}

export function cost(path, w) {
  let target = 0;
  let join = 0;
  for (let i = 0; i < path.length; i++) {
    target += TARGET[path[i]][i];
    if (i > 0) join += joinCost(i - 1, path[i - 1], path[i]);
  }
  return { target, join, total: target + w * join };
}

// Every path, cheapest first. Totals closer than 1e-9 count as a tie.
export function ranked(w) {
  return allPaths()
    .map((path) => ({ path, ...cost(path, w) }))
    .sort((p, q) => (Math.abs(p.total - q.total) > 1e-9 ? p.total - q.total : p.path < q.path ? -1 : 1));
}

export function cheapest(w) {
  const r = ranked(w);
  return r.filter((p) => Math.abs(p.total - r[0].total) <= 1e-9);
}

// Dynamic programming. best[i][k]: the cheapest total of any path that ends at piece i
// in recording k. back[i][k]: the recording it came from. steps: the sums, for showing.
export function viterbi(w) {
  const best = [NAMES.map((k) => TARGET[k][0])];
  const back = [[null, null]];
  const steps = [];
  for (let i = 1; i < UNITS.length; i++) {
    const row = [];
    const came = [];
    NAMES.forEach((k) => {
      const options = NAMES.map((j, jj) => best[i - 1][jj] + w * joinCost(i - 1, j, k));
      const jj = options[1] < options[0] - 1e-9 ? 1 : 0;
      row.push(options[jj] + TARGET[k][i]);
      came.push(NAMES[jj]);
      steps.push({ i, k, options, from: NAMES[jj], target: TARGET[k][i], value: options[jj] + TARGET[k][i] });
    });
    best.push(row);
    back.push(came);
  }
  const last = best[best.length - 1];
  let k = last[1] < last[0] - 1e-9 ? 1 : 0;
  let path = NAMES[k];
  for (let i = UNITS.length - 1; i > 0; i--) {
    const from = back[i][NAMES.indexOf(path[0])];
    path = from + path;
  }
  return { best, back, steps, path, total: last[k] };
}

// Take each piece in turn by its own cost plus the join to the piece just taken.
export function greedy(w) {
  let path = TARGET.A[0] <= TARGET.B[0] ? "A" : "B";
  for (let i = 1; i < UNITS.length; i++) {
    const a = TARGET.A[i] + w * joinCost(i - 1, path[i - 1], "A");
    const b = TARGET.B[i] + w * joinCost(i - 1, path[i - 1], "B");
    path += b < a - 1e-9 ? "B" : "A";
  }
  return path;
}

export const joins = (path) => [0, 1].filter((i) => path[i] !== path[i + 1]).length;

const piece = (x, fs, k, i) => x.subarray(Math.round(CUTS[k][i][0] * fs), Math.round(CUTS[k][i][1] * fs));

// Glue the three pieces of a path. The cross-fade is used only where the recording changes.
export function concatenate(x, fs, path, fadeMs = 0) {
  const n = Math.round((fadeMs / 1000) * fs);
  let out = Float32Array.from(piece(x, fs, path[0], 0));
  const marks = [];
  for (let i = 1; i < path.length; i++) {
    let next = piece(x, fs, path[i], i);
    if (path[i] !== path[i - 1] && n > 0) {
      for (let s = 0; s < n; s++) {
        const ramp = (s + 1) / (n + 1);
        const at = out.length - n + s;
        out[at] = out[at] * (1 - ramp) + next[s] * ramp;
      }
      next = next.subarray(n);
    }
    marks.push(out.length);
    const joined = new Float32Array(out.length + next.length);
    joined.set(out, 0);
    joined.set(next, out.length);
    out = joined;
  }
  return { samples: out, marks };
}

// The size of the step in the waveform at a join, as a share of full scale.
export function stepAt(x, fs, path, boundary) {
  const left = piece(x, fs, path[boundary], boundary);
  const right = piece(x, fs, path[boundary + 1], boundary + 1);
  return Math.abs(right[0] - left[left.length - 1]);
}

// A state that repeats with probability `stay` lasts 1 / (1 - stay) frames on average.
export const expectedFrames = (stay) => 1 / (1 - stay);
