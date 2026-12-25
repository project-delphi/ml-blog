// How Machines Learn to Speak — the arithmetic of Part 8's lab (from noise to a target, in steps).
//
// Pure functions, no DOM: node checks them (check_flow.mjs) against hmspeak/flow.py.
// A toy in two dimensions. Each "text" has two right answers (two small clouds of points).
// Noise z is standard normal. The straight path is m_t = (1 - t) z + t a, and the velocity
// a network would be trained to give at (m, t) is the average of a - z over every pair
// (z, a) whose path passes through m at time t. For clouds that are Gaussian, that average
// has a closed form, so the lab needs no trained network.

import { mulberry32, gaussian } from "./speakmath.js";

export const SPREAD = 0.15; // how wide each right answer is
export const TARGETS = {
  A: { name: "Text A", modes: [[1.5, 1.0], [1.5, -1.0]], weights: [0.5, 0.5] },
  B: { name: "Text B", modes: [[-1.5, 0.6], [-0.4, -1.4]], weights: [0.5, 0.5] },
};
export const STEPS = [1, 2, 4, 8, 16, 32];

// The best possible velocity at point m and time t for one text: E[a - z | m_t = m].
export function velocity(m, t, cond) {
  const { modes, weights } = TARGETS[cond];
  const s2 = (1 - t) ** 2 + (t * SPREAD) ** 2; // variance of m_t around t·mode
  const k = (t * SPREAD ** 2 - (1 - t)) / s2;
  const logw = modes.map((mu, i) => Math.log(weights[i]) - ((m[0] - t * mu[0]) ** 2 + (m[1] - t * mu[1]) ** 2) / (2 * s2));
  const top = Math.max(...logw);
  const w = logw.map((l) => Math.exp(l - top));
  const total = w.reduce((a, b) => a + b, 0);
  const v = [0, 0];
  modes.forEach((mu, i) => {
    const share = w[i] / total;
    v[0] += share * (mu[0] + k * (m[0] - t * mu[0]));
    v[1] += share * (mu[1] + k * (m[1] - t * mu[1]));
  });
  return v;
}

// Euler's method: N equal steps from t = 0 to t = 1. Returns every position on the way.
export function euler(z, steps, cond) {
  const path = [[z[0], z[1]]];
  let m = [z[0], z[1]];
  for (let i = 0; i < steps; i++) {
    const v = velocity(m, i / steps, cond);
    m = [m[0] + v[0] / steps, m[1] + v[1] / steps];
    path.push(m);
  }
  return path;
}

// Where a point is at time t along its Euler path (straight between the steps).
export function along(path, t) {
  const steps = path.length - 1;
  const x = Math.min(steps, Math.max(0, t * steps));
  const i = Math.min(steps - 1, Math.floor(x));
  const f = x - i;
  return [path[i][0] + f * (path[i + 1][0] - path[i][0]), path[i][1] + f * (path[i + 1][1] - path[i][1])];
}

export function noise(n, seed) {
  const rand = mulberry32(seed);
  return Array.from({ length: n }, () => [gaussian(rand), gaussian(rand)]);
}

// One training pair: the second of the noise points, and one right answer drawn independently.
export function pair(seed, cond) {
  const z = noise(2, seed)[1];
  const rand = mulberry32(seed * 7919 + 211);
  const { modes, weights } = TARGETS[cond];
  const mu = modes[rand() < weights[0] ? 0 : 1];
  const a = [mu[0] + SPREAD * gaussian(rand), mu[1] + SPREAD * gaussian(rand)];
  return { z, a };
}
export const onPath = (z, a, t) => [(1 - t) * z[0] + t * a[0], (1 - t) * z[1] + t * a[1]];
export const pairVelocity = (z, a) => [a[0] - z[0], a[1] - z[1]];

export function stats(points) {
  const n = points.length;
  const mean = [0, 0];
  for (const p of points) { mean[0] += p[0] / n; mean[1] += p[1] / n; }
  let xx = 0, yy = 0, xy = 0;
  for (const p of points) { xx += (p[0] - mean[0]) ** 2 / n; yy += (p[1] - mean[1]) ** 2 / n; xy += ((p[0] - mean[0]) * (p[1] - mean[1])) / n; }
  return { mean, cov: [xx, xy, yy] };
}

// Mean and covariance of everything that counts as right for a text.
export function targetStats(cond) {
  const { modes, weights } = TARGETS[cond];
  const mean = [0, 0];
  modes.forEach((mu, i) => { mean[0] += weights[i] * mu[0]; mean[1] += weights[i] * mu[1]; });
  let xx = SPREAD ** 2, yy = SPREAD ** 2, xy = 0;
  modes.forEach((mu, i) => { xx += weights[i] * (mu[0] - mean[0]) ** 2; yy += weights[i] * (mu[1] - mean[1]) ** 2; xy += weights[i] * (mu[0] - mean[0]) * (mu[1] - mean[1]); });
  return { mean, cov: [xx, xy, yy] };
}

// How many points are within `radius` of some right answer.
export function nearAnswer(points, cond, radius = 3 * SPREAD) {
  return points.filter((p) => TARGETS[cond].modes.some((mu) => Math.hypot(p[0] - mu[0], p[1] - mu[1]) <= radius)).length;
}
