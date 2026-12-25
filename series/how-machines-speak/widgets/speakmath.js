// speakmath.js: the arithmetic that the labs of "How Machines Learn to Speak" share, as pure
// functions. No DOM and no audio, so node can check them (check_speakmath.mjs) against the
// Python reference in python/hmspeak/. speakkit.js adds the drawing and the playback.
//
// Conventions, the same as python/hmspeak/audio.py and stft.py:
//   - a sample is a signed 16-bit whole number, -32768 to 32767; as a float it is that / 32768
//   - no centring and no padding: 1 + floor((T - win) / hop) frames
//   - a periodic Hann window; frames are rows

export const FULL_SCALE = 32768;

// ---------------------------------------------------------------------------------- WAV files
// A mono or stereo 16-bit PCM WAV, read chunk by chunk. The samples come back as they are in
// the file, at the file's own rate: nothing is resampled here.
export function parseWav(buffer) {
  const view = new DataView(buffer);
  const tag = (o) => String.fromCharCode(view.getUint8(o), view.getUint8(o + 1), view.getUint8(o + 2), view.getUint8(o + 3));
  if (tag(0) !== "RIFF" || tag(8) !== "WAVE") throw new Error("not a WAV file");
  let fmt = null;
  let data = null;
  for (let o = 12; o + 8 <= view.byteLength; ) {
    const size = view.getUint32(o + 4, true);
    if (tag(o) === "fmt ") fmt = { code: view.getUint16(o + 8, true), channels: view.getUint16(o + 10, true), fs: view.getUint32(o + 12, true), bits: view.getUint16(o + 22, true) };
    if (tag(o) === "data") data = { offset: o + 8, bytes: Math.min(size, view.byteLength - o - 8) };
    o += 8 + size + (size % 2);
  }
  if (!fmt || !data) throw new Error("the WAV file has no fmt or data chunk");
  if (fmt.code !== 1 || fmt.bits !== 16) throw new Error("expected 16-bit PCM");
  const count = Math.floor(data.bytes / 2 / fmt.channels);
  const pcm = new Int16Array(count);
  for (let i = 0; i < count; i++) pcm[i] = view.getInt16(data.offset + 2 * i * fmt.channels, true);
  return { fs: fmt.fs, channels: fmt.channels, bits: fmt.bits, pcm, fileBytes: view.byteLength, payloadBytes: data.bytes, headerBytes: view.byteLength - data.bytes };
}

// A mono 16-bit PCM WAV file with the smallest header, 44 bytes, for the checks and for downloads.
export function encodeWav(pcm, fs) {
  const buffer = new ArrayBuffer(44 + 2 * pcm.length);
  const view = new DataView(buffer);
  const put = (o, s) => [...s].forEach((ch, i) => view.setUint8(o + i, ch.charCodeAt(0)));
  put(0, "RIFF");
  view.setUint32(4, 36 + 2 * pcm.length, true);
  put(8, "WAVEfmt ");
  view.setUint32(16, 16, true);
  view.setUint16(20, 1, true);
  view.setUint16(22, 1, true);
  view.setUint32(24, fs, true);
  view.setUint32(28, 2 * fs, true);
  view.setUint16(32, 2, true);
  view.setUint16(34, 16, true);
  put(36, "data");
  view.setUint32(40, 2 * pcm.length, true);
  pcm.forEach((v, i) => view.setInt16(44 + 2 * i, v, true));
  return buffer;
}

export const toFloat = (pcm) => Float32Array.from(pcm, (v) => v / FULL_SCALE);

// ------------------------------------------------------------------------------- bit depth
// Keep only `bits` bits per sample, on the same 16-bit scale. The step between neighbouring
// levels is 2^(16 - bits); each sample moves to the nearest level, and a level that a signed
// `bits`-bit number cannot hold is clipped to the largest one that it can.
export function requantise(pcm, bits) {
  const step = 2 ** (16 - bits);
  const top = 2 ** (bits - 1) - 1;
  const out = new Int16Array(pcm.length);
  for (let i = 0; i < pcm.length; i++) out[i] = Math.max(-top - 1, Math.min(top, Math.floor(pcm[i] / step + 0.5))) * step;
  return out;
}

export function rms(x, from = 0, to = x.length) {
  let sum = 0;
  for (let i = from; i < to; i++) sum += x[i] * x[i];
  return to > from ? Math.sqrt(sum / (to - from)) : 0;
}

// The RMS of the difference between two signals over [from, to).
export function rmsError(a, b, from = 0, to = a.length) {
  let sum = 0;
  for (let i = from; i < to; i++) sum += (a[i] - b[i]) * (a[i] - b[i]);
  return to > from ? Math.sqrt(sum / (to - from)) : 0;
}

export const db = (ratio) => (ratio > 0 ? 20 * Math.log10(ratio) : -Infinity);

// Signal-to-noise ratio in decibels over [from, to): the RMS of the clean signal over the RMS
// of the error. Infinity when nothing changed.
export function snrDb(clean, changed, from = 0, to = clean.length) {
  const noise = rmsError(clean, changed, from, to);
  return noise === 0 ? Infinity : db(rms(clean, from, to) / noise);
}

// ------------------------------------------------------------------------------ drawing data
// The smallest and largest sample in each of `columns` equal slices of [from, to): what a
// waveform drawing needs when there are more samples than pixels.
export function envelope(x, from, to, columns) {
  const lo = new Float64Array(columns);
  const hi = new Float64Array(columns);
  const span = (to - from) / columns;
  for (let c = 0; c < columns; c++) {
    const a = Math.floor(from + c * span);
    const b = Math.max(a + 1, Math.floor(from + (c + 1) * span));
    let mn = Infinity;
    let mx = -Infinity;
    for (let i = a; i < b && i < x.length; i++) {
      if (x[i] < mn) mn = x[i];
      if (x[i] > mx) mx = x[i];
    }
    lo[c] = mn === Infinity ? 0 : mn;
    hi[c] = mx === -Infinity ? 0 : mx;
  }
  return { lo, hi };
}

// ------------------------------------------------------------------------- frames and spectra
export const frameCount = (samples, win, hop) => (samples < win ? 0 : 1 + Math.floor((samples - win) / hop));

export function hann(win) {
  const w = new Float64Array(win);
  for (let n = 0; n < win; n++) w[n] = 0.5 - 0.5 * Math.cos((2 * Math.PI * n) / win);
  return w;
}

// The one-sided power spectrum |X[k]|^2, k = 0 .. nfft/2, of a real frame padded with zeros to
// nfft. A power of two takes the fast route; any other length takes the plain sum, which is
// the definition and is slow.
export function powerSpectrum(frame, nfft) {
  const bins = Math.floor(nfft / 2) + 1;
  const out = new Float64Array(bins);
  if ((nfft & (nfft - 1)) === 0) {
    const re = new Float64Array(nfft);
    const im = new Float64Array(nfft);
    re.set(frame.subarray ? frame.subarray(0, Math.min(frame.length, nfft)) : frame.slice(0, nfft));
    fft(re, im);
    for (let k = 0; k < bins; k++) out[k] = re[k] * re[k] + im[k] * im[k];
    return out;
  }
  for (let k = 0; k < bins; k++) {
    let a = 0;
    let b = 0;
    for (let n = 0; n < frame.length; n++) {
      const ph = (-2 * Math.PI * ((k * n) % nfft)) / nfft;
      a += frame[n] * Math.cos(ph);
      b += frame[n] * Math.sin(ph);
    }
    out[k] = a * a + b * b;
  }
  return out;
}

// In-place radix-2 FFT of a complex signal whose length is a power of two.
export function fft(re, im) {
  const n = re.length;
  for (let i = 1, j = 0; i < n; i++) {
    let bit = n >> 1;
    for (; j & bit; bit >>= 1) j ^= bit;
    j ^= bit;
    if (i < j) {
      [re[i], re[j]] = [re[j], re[i]];
      [im[i], im[j]] = [im[j], im[i]];
    }
  }
  for (let len = 2; len <= n; len <<= 1) {
    const ang = (-2 * Math.PI) / len;
    const wr = Math.cos(ang);
    const wi = Math.sin(ang);
    for (let i = 0; i < n; i += len) {
      let cr = 1;
      let ci = 0;
      for (let k = 0; k < len / 2; k++) {
        const a = i + k;
        const b = a + len / 2;
        const xr = re[b] * cr - im[b] * ci;
        const xi = re[b] * ci + im[b] * cr;
        re[b] = re[a] - xr;
        im[b] = im[a] - xi;
        re[a] += xr;
        im[a] += xi;
        [cr, ci] = [cr * wr - ci * wi, cr * wi + ci * wr];
      }
    }
  }
}

// The power spectrogram of float samples: rows are frames, columns are bins.
export function powerSpectrogram(x, win, hop, nfft = win) {
  const count = frameCount(x.length, win, hop);
  const w = hann(win);
  const frame = new Float64Array(win);
  const rows = [];
  for (let l = 0; l < count; l++) {
    for (let n = 0; n < win; n++) frame[n] = x[l * hop + n] * w[n];
    rows.push(powerSpectrum(frame, nfft));
  }
  return rows;
}

export const hzToMel = (f) => 2595 * Math.log10(1 + f / 700);
export const melToHz = (m) => 700 * (10 ** (m / 2595) - 1);

// Triangular filters of height 1, equally spaced in mels: nMels rows, nfft/2 + 1 columns.
export function melFilterbank(nMels, nfft, fs, fmin = 0, fmax = fs / 2) {
  const bins = Math.floor(nfft / 2) + 1;
  const m0 = hzToMel(fmin);
  const m1 = hzToMel(fmax);
  const centres = Array.from({ length: nMels + 2 }, (_, j) => melToHz(m0 + ((m1 - m0) * j) / (nMels + 1)));
  return Array.from({ length: nMels }, (_, j) => {
    const [lo, mid, hi] = [centres[j], centres[j + 1], centres[j + 2]];
    const row = new Float64Array(bins);
    for (let k = 0; k < bins; k++) {
      const f = (k * fs) / nfft;
      row[k] = Math.max(0, Math.min((f - lo) / (mid - lo), (hi - f) / (hi - mid)));
    }
    return row;
  });
}

// Pool one power spectrum into mel bands: the product of the row with the filter matrix.
export function melPool(power, bank) {
  const out = new Float64Array(bank.length);
  for (let j = 0; j < bank.length; j++) {
    let sum = 0;
    const row = bank[j];
    for (let k = 0; k < power.length; k++) if (row[k] !== 0) sum += power[k] * row[k];
    out[j] = sum;
  }
  return out;
}

// ---------------------------------------------------------------------------------- randomness
// A small seeded generator, so that a "random" example is the same on every visit.
export function mulberry32(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// A standard normal draw by the Box-Muller rule, from a generator of uniform numbers.
export function gaussian(rand) {
  const u = Math.max(rand(), 1e-12);
  return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * rand());
}

// ------------------------------------------------------------------------------------ numbers
export const fmtInt = (n) => Math.round(n).toLocaleString("en-GB");
export const fmtNum = (x, d = 2) => (Number.isFinite(x) ? x.toLocaleString("en-GB", { minimumFractionDigits: d, maximumFractionDigits: d }) : x > 0 ? "∞" : x < 0 ? "−∞" : "–");
export const fmtDb = (x, d = 1) => (Number.isFinite(x) ? `${x < 0 ? "−" : ""}${Math.abs(x).toFixed(d)} dB` : x > 0 ? "∞ dB" : "−∞ dB");
export const fmtMs = (seconds, d = 1) => `${(1000 * seconds).toFixed(d)} ms`;
export const fmtSec = (seconds, d = 3) => `${seconds.toFixed(d)} s`;
export const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
