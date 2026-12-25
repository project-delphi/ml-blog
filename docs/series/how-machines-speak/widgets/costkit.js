// costkit.js: the arithmetic of Part 10's calculator, with no page in it, so that node can
// check it (check_cost.mjs) against the same sums in Python (hmspeak/cost.py).
//
// The letters are the ones the page uses:
//   H  audio hours a month              h  audio hours per million characters
//   P  dollars per million characters   g  dollars per instance-hour
//   T  hours in the month               u  planned busy share of an always-on server
//   v  audio hours made per billed compute hour while busy  =  streams / RTF
//   RTF  the real-time factor: wall time / seconds of audio made, for one stream

// Published prices, read on the date given. A reader can type over every one of them.
export const READ_ON = "2026-12-24";
export const TARIFFS = [
  { id: "polly-neural", name: "Amazon Polly, Neural engine", price: 16 },
  { id: "polly-generative", name: "Amazon Polly, Generative engine", price: 30 },
  { id: "polly-standard", name: "Amazon Polly, Standard engine", price: 4 },
  { id: "polly-longform", name: "Amazon Polly, Long-Form engine", price: 100 },
  { id: "own", name: "my own tariff", price: null },
];
export const INSTANCE = { name: "g6.xlarge", gpu: "one NVIDIA L4", region: "US East (N. Virginia)", os: "Linux", price: 0.8048, minimumSeconds: 60 };
// Ways to turn characters into hours. Only the first is a formula; the rest are numbers
// that someone measured or published, each for its own text and voice.
export const RATES = [
  { id: "rule", name: "worked out from the two numbers on the left", value: null },
  { id: "ljspeech", name: "measured: all of LJ Speech (Part 3)", value: 18.28 },
  { id: "clip", name: "measured: this series' one clip", value: 19.47 },
  { id: "polly", name: "published: the example on AWS's price list", value: 83280 / 3600 },
  { id: "kokoro", name: "published: the rule of thumb on Kokoro's card", value: 1000 / 60 },
  { id: "own", name: "my own measurement", value: null },
];

export const START = {
  amount: 10_000_000, unit: "characters", language: "en", cpw: 6, wpm: 150, rate: "rule", ownRate: 18,
  tariff: "polly-neural", P: 16, g: INSTANCE.price, fixed: 0,
  rtf: 0.313, streams: 1, T: 730, busy: 70, starts: 30, startMinutes: 5, peak: 1, warm: "off",
};

const positive = (x) => Number.isFinite(x) && x > 0;
const atLeastZero = (x) => Number.isFinite(x) && x >= 0;

// Audio hours per million characters, from characters a word (spaces included) and words a minute.
export const hoursPerMillion = (cpw, wpm) => 1e6 / (cpw * wpm * 60);

// What is wrong with a set of inputs, in words; an empty list means they can be used.
export function problems(i) {
  const out = [];
  if (!atLeastZero(i.amount)) out.push("The amount of text must be a number, zero or more.");
  if (!positive(i.cpw)) out.push("Characters a word must be more than zero.");
  if (i.rate === "rule" && !positive(i.wpm)) out.push("Words a minute must be more than zero.");
  if (i.rate === "own" && !positive(i.ownRate)) out.push("Your measured hours per million characters must be more than zero.");
  if (!atLeastZero(i.P)) out.push("The tariff must be a number, zero or more.");
  if (!atLeastZero(i.g)) out.push("The price of an instance-hour must be a number, zero or more.");
  if (!atLeastZero(i.fixed)) out.push("Fixed costs must be a number, zero or more.");
  if (!positive(i.rtf)) out.push("The real-time factor must be more than zero.");
  if (!(Number.isFinite(i.streams) && i.streams >= 1)) out.push("There must be at least one stream.");
  if (!positive(i.T)) out.push("The month must have some hours in it.");
  if (!(positive(i.busy) && i.busy <= 100)) out.push("The busy share must be more than 0% and at most 100%.");
  if (!atLeastZero(i.starts) || !atLeastZero(i.startMinutes)) out.push("Starts and start-up minutes must be numbers, zero or more.");
  if (!(Number.isFinite(i.peak) && i.peak >= 0)) out.push("Peak listeners must be a number, zero or more.");
  return out;
}

// The whole calculation. Returns null when the inputs cannot be used.
export function plan(i) {
  if (problems(i).length) return null;
  const table = RATES.find((r) => r.id === i.rate);
  const h = i.rate === "rule" ? hoursPerMillion(i.cpw, i.wpm) : i.rate === "own" ? i.ownRate : table.value;
  const chars = i.unit === "words" ? i.amount * i.cpw : i.amount;
  const H = (chars / 1e6) * h;
  const u = i.busy / 100;
  const v = i.streams / i.rtf;

  // 1. the hosted service: so much for every character sent
  const api = (H * i.P) / h;

  // 2. batch compute: switch a machine on, make the audio, switch it off
  const work = (i.g * H) / v;
  const startup = H > 0 ? i.g * i.starts * (i.startMinutes / 60) : 0;
  const batch = { work, startup, fixed: i.fixed, total: work + startup + i.fixed, busyHours: H / v };

  // 3. always-on compute: enough servers to carry the month at the planned busy share
  const capacity = v * i.T * u;
  const forVolume = H > 0 ? Math.ceil(H / capacity - 1e-9) : 0;
  const keepWarm = i.warm === "on";
  const instances = Math.max(forVolume, keepWarm ? 1 : 0);
  const always = { instances, forVolume, each: i.g * i.T, fixed: i.fixed, total: i.g * i.T * instances + i.fixed, policy: keepWarm ? "one server stays on with no demand" : "everything is off with no demand" };

  // Where one always-on server costs what the service costs. It means something only if
  // one server can carry that much.
  const crossH = i.P > 0 ? ((i.g * i.T + i.fixed) * h) / i.P : Infinity;
  const crossing = { H: crossH, chars: Number.isFinite(crossH) ? (crossH / h) * 1e6 : Infinity, fits: crossH <= capacity + 1e-9 };

  const forPeak = Math.ceil(i.peak / i.streams - 1e-9);
  const flags = [];
  if (i.rtf >= 1) flags.push(`One stream is not faster than speech (RTF ${i.rtf}): a listener who hears the audio as it is made would wait.`);
  if (forPeak > instances) flags.push(`Peak: ${i.peak} listeners at once need ${forPeak} server${forPeak === 1 ? "" : "s"} at ${i.streams} stream${i.streams === 1 ? "" : "s"} each. The always-on bill counts ${instances}.`);
  if (Number.isFinite(crossH) && !crossing.fits) flags.push("The crossing point is more than one server can carry, so it is not a real break-even. Read the capacity steps instead.");
  if (i.unit === "words" && i.language !== "en") flags.push("Words were turned into characters with your own characters-a-word number. Check it on your own text.");

  const bills = [["api", api], ["batch", batch.total], ["always", always.total]];
  const cheapest = bills.reduce((best, b) => (b[1] < best[1] - 1e-9 ? b : best))[0];
  return { h, chars, H, u, v, api, perHourApi: i.P / h, perHourBatch: i.g / v, batch, capacity, always, crossing, forPeak, flags, cheapest };
}

// The always-on bill is a staircase. For each of the first `count` steps: how much audio it
// covers, what it costs, and from where on that step it is cheaper than the service.
export function steps(i, count = 4) {
  const p = plan(i);
  if (!p) return [];
  const out = [];
  for (let n = 1; n <= count; n++) {
    const from = (n - 1) * p.capacity;
    const to = n * p.capacity;
    const bill = i.g * i.T * n + i.fixed;
    const level = p.perHourApi > 0 ? bill / p.perHourApi : Infinity; // the H at which the service costs `bill`
    const cheaperFrom = level <= from ? from : level <= to ? level : null;
    out.push({ instances: n, from, to, bill, apiAtEnd: to * p.perHourApi, cheaperFrom, whole: level <= from });
  }
  return out;
}

// One point of each bill, for the chart: the cost of H audio hours a month.
export function billsAt(i, H) {
  const p = plan(i);
  if (!p) return null;
  const n = Math.max(H > 0 ? Math.ceil(H / p.capacity - 1e-9) : 0, i.warm === "on" ? 1 : 0);
  return { api: H * p.perHourApi, batch: (i.g * H) / p.v + (H > 0 ? i.g * i.starts * (i.startMinutes / 60) : 0) + i.fixed, always: i.g * i.T * n + i.fixed };
}
