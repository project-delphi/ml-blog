// distlab.js: the drawing of the distribution lab, "One random variable, and its whole
// distribution". The numbers are in distkit.js, which check_distlab.mjs checks; this file only
// shows them. A page mounts the lab in an OJS cell:
//
//   import {distLab} from "../widgets/distlab.js"
//   distLab()
//
// Buttons choose the random variable, the number of tosses n, the chance of heads p, the odds o
// and the stake f. The picture draws every value with its chance, and the table lists the
// properties of the distribution, each with its formula in letters. `odds: false` leaves the
// odds at even money and takes their buttons away, for a page of Part 1.
// It needs the widget kit (window.WK), which every page of the series loads.

import { VARS, NS, PS, OS, FS, START, varOf, rows, bars, fmtValue, modeHolds } from "./distkit.js";
import { betSummary, fmtNumber } from "./playkit.js";

const W = 720;
const H = 310;
const L = 56;
const R = 20;
const T = 46;
const B = 44;

const CSS = `
.fg-dist-caption{font-size:.86rem;color:var(--w-ink);margin:.2rem 0 .3rem}
.fg-dist-off{opacity:.45}
.fg-dist-scroll{overflow-x:auto;max-width:100%}
.fg-dist-table{width:100%;border-collapse:collapse;font-size:.8rem;margin:.9rem 0 0;font-variant-numeric:tabular-nums}
.fg-dist-table th,.fg-dist-table td{padding:.34rem .4rem;border-bottom:1px solid var(--w-rule);vertical-align:top;text-align:left}
.fg-dist-table thead th{font-weight:600;color:var(--w-muted);border-bottom:1px solid var(--w-ink)}
.fg-dist-table th:first-child,.fg-dist-table td:first-child{width:46%}
.fg-dist-table td.fg-dist-value{font-weight:700;color:var(--w-c1);white-space:nowrap}
.fg-dist-table td.fg-dist-letters{min-width:11rem}
.fg-dist-words{display:block;color:var(--w-muted);font-weight:400}
.fg-dist-legend{font-size:.8rem;color:var(--w-muted);margin:.7rem 0 0}
.fg-dist-tiles{margin:.6rem 0 0}
`;
let styled = false;
function style() {
  if (styled) return;
  styled = true;
  const s = document.createElement("style");
  s.textContent = CSS;
  document.head.appendChild(s);
}

// Typeset the TeX in `node` once it is on the page and MathJax is ready.
function typeset(node, tries = 0) {
  const mj = window.MathJax;
  if (node.isConnected && mj && mj.typesetPromise) {
    const ready = mj.startup && mj.startup.promise ? mj.startup.promise : Promise.resolve();
    ready.then(() => mj.typesetPromise([node])).catch(() => {});
  } else if (tries < 100) {
    setTimeout(() => typeset(node, tries + 1), 100);
  }
}

// --- the formulas in letters, one set for each random variable --------------------------------
const F = String.raw;
const SKEW1 = F`\dfrac{q - p}{\sqrt{pq}}`;
const KURT1 = F`3 + \dfrac{1 - 6pq}{pq}`;
const SKEWN = F`\dfrac{q - p}{\sqrt{npq}}`;
const KURTN = F`3 + \dfrac{1 - 6pq}{npq}`;
const UP = F`1 + (o - 1)f`;
const COUNTED = F`\text{counted from the chances}`;
const LETTERS = {
  H: {
    support: F`0 \text{ and } 1`,
    mean: "p",
    median: F`1 \text{ if } p > \tfrac{1}{2}, \text{ and else } 0`,
    mode: F`1 \text{ if } p \ge q, \text{ and else } 0`,
    variance: "pq",
    sd: F`\sqrt{pq}`,
    cv: F`\sqrt{q / p}`,
    skew: SKEW1,
    kurt: KURT1,
    atMean: F`P(H = 1) = p`,
  },
  N: {
    support: F`0, 1, \dots, n`,
    mean: "np",
    median: F`\lfloor np \rfloor \text{ or } \lceil np \rceil`,
    mode: F`\lfloor (n + 1)p \rfloor`,
    variance: "npq",
    sd: F`\sqrt{npq}`,
    cv: F`\sqrt{q / (np)}`,
    skew: SKEWN,
    kurt: KURTN,
    atMean: F`P(N_n \ge np)`,
  },
  V: {
    support: F`1 - f \text{ and } ${UP}`,
    mean: F`1 + (po - 1)f`,
    median: F`${UP} \text{ if } p > \tfrac{1}{2}, \text{ and else } 1 - f`,
    mode: F`${UP} \text{ if } p \ge q, \text{ and else } 1 - f`,
    variance: F`o^2 f^2 pq`,
    sd: F`of\sqrt{pq}`,
    cv: F`\dfrac{of\sqrt{pq}}{1 + (po - 1)f}`,
    skew: SKEW1,
    kurt: KURT1,
    atMean: F`P(H = 1) = p`,
  },
  W: {
    support: F`\log(1 - f) \text{ and } \log[${UP}]`,
    mean: F`\mu(f; p, o)`,
    median: F`\log[${UP}] \text{ if } p > \tfrac{1}{2}, \text{ and else } \log(1 - f)`,
    mode: F`\log[${UP}] \text{ if } p \ge q, \text{ and else } \log(1 - f)`,
    variance: F`\sigma(f; p, o)^2`,
    sd: F`\sigma(f; p, o)`,
    cv: null,
    skew: SKEW1,
    kurt: KURT1,
    atMean: F`P(H = 1) = p`,
  },
  Wbar: {
    support: F`\log(1 - f) \text{ to } \log[${UP}]`,
    mean: F`\mu(f; p, o)`,
    median: F`\tfrac{1}{n}\log z_n(h; f, o) \text{ at the median } h \text{ of } N_n`,
    mode: F`\tfrac{1}{n}\log z_n(h; f, o) \text{ at } h = \lfloor (n + 1)p \rfloor`,
    variance: F`\sigma(f; p, o)^2 / n`,
    sd: F`\sigma(f; p, o) / \sqrt{n}`,
    cv: null,
    skew: SKEWN,
    kurt: KURTN,
    atMean: F`P(N_n \ge np)`,
  },
  L: {
    support: F`n\log(1 - f) \text{ to } n\log[${UP}]`,
    mean: F`n\,\mu(f; p, o)`,
    median: F`\log z_n(h; f, o) \text{ at the median } h \text{ of } N_n`,
    mode: F`\log z_n(h; f, o) \text{ at } h = \lfloor (n + 1)p \rfloor`,
    variance: F`n\,\sigma(f; p, o)^2`,
    sd: F`\sigma(f; p, o)\sqrt{n}`,
    cv: null,
    skew: SKEWN,
    kurt: KURTN,
    atMean: F`P(N_n \ge np)`,
  },
  Z: {
    support: F`(1 - f)^n \text{ to } [${UP}]^n`,
    mean: F`[1 + (po - 1)f]^n`,
    median: F`z_n(h; f, o) \text{ at the median } h \text{ of } N_n`,
    mode: F`z_n(h; f, o) \text{ at } h = \lfloor (n + 1)p \rfloor`,
    variance: F`\mathbb{E}[V^2]^n - \mathbb{E}[V]^{2n}`,
    sd: F`\sqrt{\operatorname{Var}[Z_n]}`,
    cv: F`\sqrt{\bigl(\mathbb{E}[V^2] / \mathbb{E}[V]^2\bigr)^n - 1}`,
    skew: F`\dfrac{\mathbb{E}\bigl[(Z_n - \mathbb{E}[Z_n])^3\bigr]}{\operatorname{SD}[Z_n]^3}`,
    kurt: F`\dfrac{\mathbb{E}\bigl[(Z_n - \mathbb{E}[Z_n])^4\bigr]}{\operatorname{SD}[Z_n]^4}`,
    atMean: F`P\bigl(Z_n \ge \mathbb{E}[Z_n]\bigr)`,
  },
  S: {
    support: F`S_0 (1 - f)^n \text{ to } S_0 [${UP}]^n`,
    mean: F`S_0\,[1 + (po - 1)f]^n`,
    median: F`S_0\, z_n(h; f, o) \text{ at the median } h \text{ of } N_n`,
    mode: F`S_0\, z_n(h; f, o) \text{ at } h = \lfloor (n + 1)p \rfloor`,
    variance: F`S_0^2 \operatorname{Var}[Z_n]`,
    sd: F`S_0 \operatorname{SD}[Z_n]`,
    cv: F`\text{the same as for } Z_n`,
    skew: F`\text{the same as for } Z_n`,
    kurt: F`\text{the same as for } Z_n`,
    atMean: F`P\bigl(Z_n \ge \mathbb{E}[Z_n]\bigr)`,
  },
};
const LEGEND = F`In the letters, \(q = 1 - p\), and \(n\) is the number of tosses. \(\mu(f; p, o) = p \log[1 + (o - 1)f] + q \log(1 - f)\) is the growth rate of the stake, and \(\sigma(f; p, o) = \sqrt{pq}\,\bigl(\log[1 + (o - 1)f] - \log(1 - f)\bigr)\) is the standard deviation of one log factor. \(\mathbb{E}[V] = 1 + (po - 1)f\) and \(\mathbb{E}[V^2] = p\,[1 + (o - 1)f]^2 + q\,(1 - f)^2\) are the means of the factor and of its square. \(z_n(h; f, o) = [1 + (o - 1)f]^h (1 - f)^{n - h}\) is what \(h\) heads in \(n\) tosses make of a dollar. \(\lfloor x \rfloor\) is \(x\) rounded down, and \(\lceil x \rceil\) is \(x\) rounded up. When two values tie for the mode, the letters name the larger one. \(S_0\) is the money at the start, \$${START} here.`;

const SUP = { "-": "⁻", 0: "⁰", 1: "¹", 2: "²", 3: "³", 4: "⁴", 5: "⁵", 6: "⁶", 7: "⁷", 8: "⁸", 9: "⁹" };
const tens = (k) => (k === 0 ? "1" : k === 1 ? "10" : "10" + String(k).split("").map((c) => SUP[c]).join(""));

// Ticks of a money axis that is given in log10: 1, 2, 5 while it is short, powers of ten after
// that, or when `powers` asks for them.
function moneyTicks(lo, hi, powers = false) {
  const out = [];
  if (hi - lo < 3.2 && !powers) {
    for (let k = Math.floor(lo); k <= hi; k++) for (const m of [1, 2, 5]) if (Math.log10(m) + k >= lo && Math.log10(m) + k <= hi) out.push({ d: Math.log10(m) + k, label: fmtNumber(m * Math.pow(10, k)) });
    return out;
  }
  const step = [1, 2, 5, 10, 20, 50, 100, 200].find((s) => (hi - lo) / s <= 7) || 500;
  for (let k = Math.ceil(lo / step) * step; k <= hi; k += step) out.push({ d: k, label: tens(k) });
  return out;
}

const pct = (v, digits = 1) => `${Number((100 * v).toFixed(digits))}%`;
// a brink just under 100% is not printed as 100%
const pctBelow = (v) => (v < 1 && pct(v) === "100%" ? "99.9%" : pct(v));
const NO_LOG = new Set(["variance", "sd", "skew", "kurt", "atMean"]);

export function distLab({ key = "Z", n = 100, p = 0.6, o = 2, f = 0.2, odds = true } = {}) {
  const WK = window.WK;
  style();
  const frame = WK.frame({
    title: "One random variable, and its whole distribution",
    note: "Each bar is one value that the random variable can take, and its height is the chance of that value. The dark bars hold the middle half of all games, from the first quartile to the third. The odds count the stake: at the odds 3, a dollar on heads brings back $3 if the coin lands heads. Every number counts every way that the tosses can land, and nothing is simulated.",
  });
  const state = { key, n, p, o, f };
  const pick = (name, label, options) => {
    const t = WK.toggle({
      label,
      options,
      value: state[name],
      onchange: (v) => {
        state[name] = v;
        draw();
      },
    });
    return t;
  };
  const vT = pick("key", "Random variable", VARS.map((v) => ({ value: v.key, label: v.label })));
  const nT = pick("n", "Tosses, n", NS.map((v) => ({ value: v, label: v.toLocaleString("en-US") })));
  const pT = pick("p", "Chance of heads, p", PS.map((v) => ({ value: v, label: v.toFixed(2) })));
  const oT = pick("o", "Odds, o", OS.map((v) => ({ value: v, label: v === 2 ? "2, even money" : String(v) })));
  const fT = pick("f", "Stake, f", FS.map((v) => ({ value: v, label: v === 1 ? "100%, all in" : pct(v) })));
  frame.controls.append(vT.root, nT.root, pT.root, ...(odds ? [oT.root] : []), fT.root);

  const caption = WK.el("p", { class: "fg-dist-caption" });
  const chart = WK.svg(W, H, { "aria-label": "The values of the random variable, each with its chance" });
  frame.body.append(caption, chart);

  const tile = (label) => {
    const s = WK.stat({ label, value: "–", hint: " " });
    return { root: s.root, set: s.set, hint: s.root.querySelector(".widget-note") };
  };
  const shown = {
    edge: tile("The edge of the bet, po − 1"),
    best: tile("Its best stake, f*"),
    growth: tile("The growth rate of your stake, μ(f; p, o)"),
    brink: tile("The brink"),
  };
  frame.body.append(WK.el("div", { class: "widget-stats fg-dist-tiles" }, ...Object.values(shown).map((t) => t.root)));

  // the table of properties: the names and the formulas change with the variable, the values with everything
  const table = WK.el("table", { class: "fg-dist-table" });
  table.appendChild(
    WK.el("thead", {}, WK.el("tr", {}, WK.el("th", { text: "Property" }), WK.el("th", { text: "Its value now" }), WK.el("th", { text: "In letters" }))),
  );
  const body = WK.el("tbody");
  table.appendChild(body);
  const legend = WK.el("p", { class: "fg-dist-legend", text: LEGEND });
  frame.body.append(WK.el("div", { class: "fg-dist-scroll" }, table), legend);
  typeset(legend);
  let cells = null;
  let lettersOf = null;

  function build(list) {
    WK.clear(body);
    cells = {};
    for (const row of list) {
      const value = WK.el("td", { class: "fg-dist-value" });
      const words = WK.el("span", { class: "fg-dist-words" });
      const tex = LETTERS[state.key][row.key];
      const letters = WK.el("td", { class: "fg-dist-letters", text: tex === undefined ? F`\(${COUNTED}\)` : tex === null ? "–" : F`\(${tex}\)` });
      body.appendChild(WK.el("tr", {}, WK.el("td", {}, WK.el("b", { text: row.name }), words), value, letters));
      cells[row.key] = { value, words, letters };
    }
    lettersOf = state.key;
    typeset(body);
  }

  function draw() {
    const { key, n, p, o, f } = state;
    const spec = varOf(key);
    const { d, list } = rows(key, n, p, o, f);
    if (lettersOf !== key) build(list);
    for (const row of list) {
      cells[row.key].value.textContent = row.value;
      cells[row.key].words.textContent = row.words;
      // at a stake of 100% the log of a tail is −∞, and these formulas in letters no longer hold
      const off = f >= 1 && (row.key === "mode" ? !modeHolds(d, n, p) : !!spec.log && NO_LOG.has(row.key));
      cells[row.key].letters.classList.toggle("fg-dist-off", off);
    }
    nT.root.classList.toggle("fg-dist-off", !!spec.one);
    // the bet
    const bet = betSummary(p, o, f);
    const edge = p * o - 1;
    shown.edge.set((edge > 0 ? "+" : edge < 0 ? "−" : "") + pct(Math.abs(edge)));
    shown.edge.hint.textContent = edge > 0 ? "what a dollar on heads earns on average" : edge < 0 ? "a dollar on heads loses this on average" : "a fair bet";
    shown.best.set(pct(bet.best, 2));
    shown.best.hint.textContent = bet.best === 0 ? "no edge, no bet" : Math.abs(f - bet.best) < 1e-9 ? "your stake is the best one" : `your stake is ${fmtNumber(Number((f / bet.best).toPrecision(3)))} times it`;
    shown.growth.set(f >= 1 ? "none" : (bet.growth > 0 ? "+" : "") + fmtNumber(Number(bet.growth.toPrecision(3))));
    shown.growth.hint.textContent = f >= 1 ? "a single tail takes everything" : bet.growth > 0 ? "a toss: the gambler in the middle grows" : "a toss: the gambler in the middle shrinks";
    shown.brink.set(bet.best === 0 ? "none" : pctBelow(bet.brink));
    shown.brink.hint.textContent = bet.best === 0 ? "every stake shrinks your money in a long game" : f > bet.brink ? "your stake is past it" : "your stake is below it";
    // the words above the picture
    const view = bars(d);
    const parts = [`${spec.label} is ${spec.words}.`];
    if (spec.one) parts.push("It belongs to a single toss, so the number of tosses plays no part.");
    if (spec.money && !view.broken) parts.push("The values are drawn on a log scale: each step to the right multiplies them by the same number.");
    if (view.from > 0 || view.to < d.points.x.length - 1) parts.push("The picture leaves out the values at both ends that together have a chance below one in a thousand.");
    if (view.group > 1) parts.push(`Each bar gathers ${view.group} neighbouring values.`);
    if (view.broken) parts.push(spec.money ? "A single tail leaves nothing, so there are only two values, and the axis has a gap between them." : "A single tail leaves nothing, and the log of nothing is −∞. So there are only two values, and the axis has a gap between them.");
    caption.textContent = parts.join(" ");
    paint(d, view, spec);
  }

  function paint(d, view, spec) {
    WK.clear(chart);
    const text = (px, py, s, anchor = "middle", fill = "muted", size = 12) => chart.appendChild(WK.h("text", { x: px, y: py, "text-anchor": anchor, "font-size": size, fill }, s));
    const list = view.bars;
    const top = Math.max(...list.map((b) => b.chance));
    const y = WK.lin([0, top * 1.12], [H - B, T]);
    for (const t of WK.ticks(0, top * 1.12, 4)) {
      chart.appendChild(WK.h("line", { x1: L, x2: W - R, y1: y(t), y2: y(t), stroke: "rule", "stroke-width": 1 }));
      text(L - 6, y(t) + 4, String(Number(t.toPrecision(3))), "end");
    }
    text(L - 6, T - 12, "chance", "end");
    const label = (stat) => fmtValue(spec.key, stat);
    const wrap = (v) => (spec.money ? { log: v, neg: false } : { v });
    const inHalf = (b) => b.hi >= d.at.q1 && b.lo <= d.at.q3;
    let x; // where a value stands
    let width;
    if (view.broken) {
      // two values with a gap between them
      const where = [L + 0.3 * (W - R - L), L + 0.7 * (W - R - L)];
      x = (v) => (v === -Infinity ? where[0] : where[1]);
      width = 46;
      const mid = (where[0] + where[1]) / 2;
      for (const dx of [-5, 5]) chart.appendChild(WK.h("line", { x1: mid + dx - 4, x2: mid + dx + 4, y1: H - B + 8, y2: H - B - 8, stroke: "muted", "stroke-width": 1.4 }));
    } else {
      const lo = list[0].x0;
      const hi = list[list.length - 1].x1;
      const gap = list.length > 1 ? (list[1].x0 - list[0].x0) : Math.max(1, Math.abs(lo));
      const pad = Math.max(0.6 * gap, 0.04 * (hi - lo));
      const sx = WK.lin([lo - pad, hi + pad], [L, W - R]);
      x = sx;
      width = Math.max(1.5, Math.min(46, 0.82 * (sx(lo + gap) - sx(lo))));
    }
    chart.appendChild(WK.h("line", { x1: L, x2: W - R, y1: H - B, y2: H - B, stroke: "ink", "stroke-width": 1 }));
    for (const b of list) {
      const cx = (x(b.x0) + x(b.x1)) / 2;
      const w = Math.max(width, x(b.x1) - x(b.x0) + width);
      chart.appendChild(WK.h("rect", { x: cx - w / 2, y: y(b.chance), width: w, height: Math.max(0, H - B - y(b.chance)), fill: "c1", "fill-opacity": inHalf(b) ? 0.9 : 0.4 }));
    }
    // the axis: the values themselves while they are few, ticks after that
    if (list.length <= 11) {
      for (const b of list) text((x(b.x0) + x(b.x1)) / 2, H - B + 16, label(wrap(b.x0)), "middle", "muted", list.length > 6 ? 10.5 : 12);
    } else if (spec.money) {
      const lo10 = x.domain[0] / Math.LN10;
      const hi10 = x.domain[1] / Math.LN10;
      // where each mark and its label go, and whether the label has room beside the one before it
      const placed = (marks) => {
        let right = -Infinity;
        return marks.map((t) => {
          const px = x(t.d * Math.LN10);
          const words = (spec.unit || "") + t.label;
          const half = 3.6 * words.length;
          const atEnd = px + half > W - 2;
          const room = (atEnd ? px - 2 * half : px - half) >= right + 8;
          if (room) right = atEnd ? px : px + half;
          return { px, words, atEnd, room };
        });
      };
      let marks = moneyTicks(lo10, hi10);
      if (marks.length < 2) marks = WK.ticks(lo10, hi10, 4).map((d10) => ({ d: d10, label: fmtNumber(Number(Math.pow(10, d10).toPrecision(2))) }));
      let axis = placed(marks);
      if (axis.some((m) => !m.room)) {
        // too crowded for 1, 2, 5: powers of ten alone, if there are two of them
        const powers = placed(moneyTicks(lo10, hi10, true));
        if (powers.filter((m) => m.room).length >= 2) axis = powers;
      }
      for (const m of axis) {
        chart.appendChild(WK.h("line", { x1: m.px, x2: m.px, y1: H - B, y2: H - B + 5, stroke: "ink", "stroke-width": 1 }));
        if (m.room) text(m.px, H - B + 18, m.words, m.atEnd ? "end" : "middle");
      }
    } else {
      for (const t of WK.ticks(x.domain[0], x.domain[1], 7)) {
        const px = x(t);
        chart.appendChild(WK.h("line", { x1: px, x2: px, y1: H - B, y2: H - B + 5, stroke: "ink", "stroke-width": 1 }));
        text(px, H - B + 18, fmtNumber(t));
      }
    }
    text((L + W - R) / 2, H - 6, `the values of ${spec.label}`);
    // the median and the mean
    const mark = (stat, name, row, colour, dash, side) => {
      if (stat === null) return;
      const v = "v" in stat ? stat.v : stat.log;
      const words = `${name} ${label(stat)}`;
      const py = 14 + 15 * row;
      if (view.broken && !list.some((b) => b.x0 === v)) {
        // a mean that is neither of the two values has no place on a broken axis
        text(W - R, py, `${words}, which no game ends at`, "end", colour);
        return;
      }
      const px = x(v);
      if (px < L - 0.5 || px > W - R + 0.5) {
        const left = px < L;
        text(left ? L : W - R, py, left ? `← ${words}` : `${words} →`, left ? "start" : "end", colour);
        return;
      }
      chart.appendChild(WK.h("line", { x1: px, x2: px, y1: py + 5, y2: H - B, stroke: colour, "stroke-width": 1.6, ...(dash ? { "stroke-dasharray": "5 4" } : {}) }));
      // the label stands on the side away from the other mark, unless the edge of the picture is too near
      const room = 8 * words.length;
      const anchor = side === "end" ? (px - room < L ? "start" : "end") : px + room > W - R ? "end" : "start";
      text(px + (anchor === "end" ? -5 : 5), py, words, anchor, colour);
    };
    const place = (stat) => (stat === null ? NaN : "v" in stat ? stat.v : stat.log);
    const meanRight = !(place(d.mean) < place(d.median));
    mark(d.mean, "mean", 0, "c3", true, meanRight ? "start" : "end");
    mark(d.median, "median", 1, "ink", false, meanRight ? "end" : "start");
  }

  draw();
  // a hook for the browser checks: set the buttons, and read what the lab shows
  frame.root.fgDist = {
    set: (next) => {
      for (const [name, t] of [["key", vT], ["n", nT], ["p", pT], ["o", oT], ["f", fT]])
        if (next[name] !== undefined) {
          state[name] = next[name];
          t.set(next[name], true);
        }
      draw();
    },
    read: () => ({
      caption: caption.textContent,
      rows: Object.fromEntries(Object.entries(cells).map(([k, c]) => [k, c.value.textContent])),
      tiles: Object.values(shown).map((t) => t.root.querySelector(".widget-stat-value").textContent),
      bars: chart.querySelectorAll("rect").length,
    }),
  };
  return frame.root;
}
