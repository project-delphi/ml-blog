// How Machines Learn to Speak — the arithmetic of Part 6's lab (many correct outputs).
//
// Pure functions, no DOM: node checks them (check_mix.mjs) against hmspeak/mix.py.
// The mixture is a toy. The six renderings are measured.

import { mulberry32, gaussian } from "./speakmath.js";

export const CENTRE = 200; // Hz
export const SIGMA = 12; // Hz
// Measured (hmspeak.mix.renderings): one sentence, the recording and five renderings by one model.
export const RENDERINGS = [
  { name: "The recording", file: "LJ020-0104.wav", seconds: 3.15, pitch: 190, noise: null },
  { name: "Model, sample 1", file: "synth/piper-master-1.wav", seconds: 2.64, pitch: 199, noise: 0.667 },
  { name: "Model, sample 2", file: "synth/piper-master-2.wav", seconds: 2.69, pitch: 192, noise: 0.667 },
  { name: "Model, sample 3", file: "synth/piper-master-3.wav", seconds: 2.82, pitch: 188, noise: 0.667 },
  { name: "Model, sample 4", file: "synth/piper-master-4.wav", seconds: 2.87, pitch: 191, noise: 0.667 },
  { name: "Model, noise off", file: "synth/piper-master-still.wav", seconds: 2.67, pitch: 187, noise: 0 },
];

export const modes = (delta) => [CENTRE - delta / 2, CENTRE + delta / 2];
export const mean = (delta, weight) => weight * modes(delta)[0] + (1 - weight) * modes(delta)[1];
export const common = (delta, weight) => modes(delta)[weight >= 0.5 ? 0 : 1];
export const normalPdf = (y, mu, sigma = SIGMA) => Math.exp(-0.5 * ((y - mu) / sigma) ** 2) / (sigma * Math.sqrt(2 * Math.PI));
export const pdf = (y, delta, weight) => weight * normalPdf(y, modes(delta)[0]) + (1 - weight) * normalPdf(y, modes(delta)[1]);
// What a squared-error loss charges, on average, for always answering c.
export const expectedSquaredError = (c, delta, weight) => SIGMA ** 2 + weight * (modes(delta)[0] - c) ** 2 + (1 - weight) * (modes(delta)[1] - c) ** 2;

// erf to about 1e-7 (Abramowitz and Stegun 7.1.26).
export function erf(x) {
  const s = x < 0 ? -1 : 1;
  const a = Math.abs(x);
  const t = 1 / (1 + 0.3275911 * a);
  const poly = ((((1.061405429 * t - 1.453152027) * t + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t;
  return s * (1 - poly * Math.exp(-a * a));
}
export const normalCdf = (y, mu, sigma = SIGMA) => 0.5 * (1 + erf((y - mu) / (sigma * Math.SQRT2)));
// The share of utterances that land within `radius` Hz of c.
export function shareWithin(c, delta, weight, radius = SIGMA) {
  const [lo, hi] = modes(delta);
  return weight * (normalCdf(c + radius, lo) - normalCdf(c - radius, lo)) + (1 - weight) * (normalCdf(c + radius, hi) - normalCdf(c - radius, hi));
}

// n utterances, drawn with a seed: first choose the way, then vary around it.
export function draws(delta, weight, n, seed) {
  const rand = mulberry32(seed);
  const [lo, hi] = modes(delta);
  const out = [];
  for (let i = 0; i < n; i++) {
    const way = rand() < weight ? 0 : 1;
    out.push({ way, y: (way === 0 ? lo : hi) + SIGMA * gaussian(rand) });
  }
  return out;
}
export const countWithin = (ys, c, radius = SIGMA) => ys.filter((d) => Math.abs(d.y - c) <= radius).length;
export const meanSquared = (ys, c) => ys.reduce((s, d) => s + (d.y - c) ** 2, 0) / ys.length;

// A stretch and a shift: z = scale·u + shift, with u standard normal. Its density at z.
export const affineDensity = (z, scale, shift) => normalPdf((z - shift) / scale, 0, 1) / Math.abs(scale);
