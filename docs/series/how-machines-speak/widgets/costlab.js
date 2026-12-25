// How Machines Learn to Speak — Part 10's lab: a month of speech, paid for three ways.
//
// The reader types how much text there is, how fast it is spoken, what a hosted service
// charges per million characters, what a rented server costs per hour and how fast the model
// runs on it. The lab turns the text into audio hours and shows three monthly bills: the
// service, batch compute (on only while working) and always-on compute (a staircase of whole
// servers). Every box can be edited, every sum is written out, and nothing is fetched: the
// prices are numbers read on a date, not live quotes. The sums are in costkit.js.
//
//   costLab()

import * as K from "./speakkit.js";
import { START, TARIFFS, RATES, INSTANCE, READ_ON, plan, problems, steps, billsAt } from "./costkit.js";

const CSS = `
.hms-calc .hms-field{flex:1 1 170px;max-width:250px}
.hms-calc .hms-field.hms-wide{flex:2 1 300px;max-width:420px}
.hms-bills{width:100%;max-width:680px;height:auto;display:block;margin:.6rem 0 0}
.hms-flags{font-size:.88rem;margin:.5rem 0 0;padding-left:1.1rem}
.hms-flags li{margin:.2rem 0;color:var(--w-c4);font-weight:600}
`;
let styled = false;
const money = (x) => (Number.isFinite(x) ? `$${K.fmtNum(x, 2)}` : "–");
const hours = (x, d = 1) => (Number.isFinite(x) ? `${K.fmtNum(x, x >= 1000 ? 0 : d)} h` : "–");
const millions = (x) => `${K.fmtNum(x / 1e6, x >= 1e8 ? 0 : x >= 1e7 ? 1 : 2)} million`;
const NAMES = { api: "the hosted service", batch: "batch compute", always: "always-on compute" };

export function costLab() {
  const WK = window.WK;
  K.style();
  if (!styled) {
    styled = true;
    const s = document.createElement("style");
    s.textContent = CSS;
    document.head.appendChild(s);
  }
  const frame = WK.frame({ title: "A month of speech, paid for three ways", note: "" });
  frame.root.classList.add("hms-calc");
  const say = K.status();
  let inp = { ...START };
  let shownPlan = null;

  // ------------------------------------------------------------------------- the boxes
  const num = (key, label, attrs = {}) => {
    const f = K.numberField({ label, value: inp[key], min: 0, ...attrs, onchange: (v) => { inp[key] = v; after(key); draw(); } });
    return f;
  };
  const F = {
    amount: num("amount", "Text to speak each month", { step: 1000 }),
    cpw: num("cpw", "Characters in a word, spaces included", { step: 0.1 }),
    wpm: num("wpm", "Words spoken in a minute", { step: 1 }),
    ownRate: num("ownRate", "My measured audio hours per million characters", { step: 0.1 }),
    P: num("P", "Service: US$ per million characters", { step: 0.5 }),
    g: num("g", "Server: US$ per instance-hour", { step: 0.01 }),
    fixed: num("fixed", "Fixed costs of running it yourself, US$ a month", { step: 10 }),
    rtf: num("rtf", "RTF: seconds of work per second of audio, one stream", { step: 0.01 }),
    streams: num("streams", "Streams one server runs side by side", { step: 1, min: 1 }),
    T: num("T", "Hours in the month", { step: 1 }),
    busy: num("busy", "Planned busy share of an always-on server, %", { step: 5, max: 100 }),
    starts: num("starts", "Batch: starts a month", { step: 1 }),
    startMinutes: num("startMinutes", "Batch: billed minutes per start before any audio", { step: 1 }),
    peak: num("peak", "Most listeners served at the same moment", { step: 1 }),
  };
  const unitF = K.selectField({ label: "Counted in", value: inp.unit, options: [{ value: "characters", label: "characters" }, { value: "words", label: "words" }], onchange: (v) => { inp.unit = v; draw(); } });
  const langF = K.selectField({
    label: "Language of the text",
    value: inp.language,
    options: [{ value: "en", label: "English: 6 characters a word, 150 words a minute" }, { value: "other", label: "another language: enter your own two numbers" }],
    onchange: (v) => {
      inp.language = v;
      if (v === "en") { inp.cpw = START.cpw; inp.wpm = START.wpm; F.cpw.set(inp.cpw); F.wpm.set(inp.wpm); }
      draw();
    },
  });
  const rateF = K.selectField({ label: "Audio hours per million characters", value: inp.rate, options: RATES.map((r) => ({ value: r.id, label: r.value ? `${r.name}: ${r.value.toFixed(2)}` : r.name })), onchange: (v) => { inp.rate = v; draw(); } });
  const tariffF = K.selectField({
    label: `Service tariff, read on ${READ_ON}`,
    value: inp.tariff,
    options: TARIFFS.map((t) => ({ value: t.id, label: t.price === null ? t.name : `${t.name}: $${t.price}` })),
    onchange: (v) => {
      inp.tariff = v;
      const t = TARIFFS.find((x) => x.id === v);
      if (t.price !== null) { inp.P = t.price; F.P.set(t.price); }
      draw();
    },
  });
  const warmT = WK.toggle({ label: "With no demand, an always-on plan", value: inp.warm, options: [{ value: "off", label: "switches everything off" }, { value: "on", label: "keeps one server warm" }], onchange: (v) => { inp.warm = v; draw(); } });
  const resetB = K.button("Reset", () => {
    inp = { ...START };
    Object.entries(F).forEach(([k, f]) => f.set(inp[k]));
    unitF.set(inp.unit); langF.set(inp.language); rateF.set(inp.rate); tariffF.set(inp.tariff); warmT.set(inp.warm, true);
    draw();
  });
  [langF, rateF, tariffF].forEach((f) => f.root.classList.add("hms-wide"));
  // typing over a number that a menu had filled in moves the menu to "my own"
  function after(key) {
    if (key === "P") { inp.tariff = "own"; tariffF.set("own"); }
    if (key === "ownRate") { inp.rate = "own"; rateF.set("own"); }
    if ((key === "cpw" || key === "wpm") && inp.language === "en" && (inp.cpw !== START.cpw || inp.wpm !== START.wpm)) { inp.language = "other"; langF.set("other"); }
  }

  const W = 680, H = 300, L = 62, R = 560, TOP = 16, BOT = 258;
  const chart = WK.svg(W, H, { class: "hms-bills", role: "img" });
  const lines = WK.el("ol", { class: "hms-steps" });
  const flags = WK.el("ul", { class: "hms-flags", role: "status", "aria-live": "polite" });
  const stair = K.table({ caption: "", head: ["Always-on servers", "Carry up to", "Bill a month", "Cheaper than the service"], left: [3] });
  frame.body.append(
    K.sub("1. How much speech is it?"),
    K.row(F.amount.root, unitF.root, langF.root, F.cpw.root, F.wpm.root, rateF.root, F.ownRate.root),
    K.sub("2. What do the two price lists say?"),
    K.row(K.tag("sourced", `prices read on ${READ_ON}`), tariffF.root, F.P.root, F.g.root, F.fixed.root),
    K.sub("3. How fast is the model on that server?"),
    K.row(K.tag("toy", "a scenario, not a measurement"), F.rtf.root, F.streams.root, F.T.root, F.busy.root, F.starts.root, F.startMinutes.root, F.peak.root, warmT.root, K.row(resetB)),
    K.sub("The three bills as the month grows"),
    chart,
    lines,
    stair.root,
    flags,
  );
  const tile = (label) => { const s = WK.stat({ label, value: "–", hint: " " }); return { root: s.root, set: s.set, hint: s.root.querySelector(".widget-note") }; };
  const shown = { audio: tile("Audio in the month"), api: tile("Hosted service"), batch: tile("Batch compute: on only while working"), always: tile("Always-on compute"), best: tile("Cheapest on these numbers"), cross: tile("Service and one server cost the same at") };
  frame.stats.append(...Object.values(shown).map((t) => t.root));
  frame.root.insertBefore(say.root, frame.note);

  function drawChart(p) {
    WK.clear(chart);
    // round the ends of both axes up to 1, 2, 2.5 or 5 times a power of ten
    const nice = (v) => {
      const unit = 10 ** Math.floor(Math.log10(v));
      const m = v / unit;
      return (m <= 1 ? 1 : m <= 2 ? 2 : m <= 2.5 ? 2.5 : m <= 5 ? 5 : 10) * unit;
    };
    const xmax = nice(Math.max(2.2 * p.capacity, 1.3 * p.H, p.crossing.fits ? 1.3 * p.crossing.H : 0) || 1);
    const end = billsAt(inp, xmax);
    const ymax = nice(Math.max(end.api, end.batch, end.always, 1));
    const x = WK.lin([0, xmax], [L, R]);
    const y = WK.lin([0, ymax], [BOT, TOP]);
    K.line(chart, L, BOT, R, BOT);
    K.line(chart, L, TOP, L, BOT);
    for (let k = 0; k <= 4; k++) {
      const xv = (xmax * k) / 4;
      const yv = (ymax * k) / 4;
      K.line(chart, x(xv), BOT, x(xv), BOT + 5);
      K.label(chart, x(xv), BOT + 18, K.fmtInt(xv), { size: 11 });
      K.line(chart, L - 5, y(yv), L, y(yv));
      K.label(chart, L - 8, y(yv) + 4, `$${K.fmtInt(yv)}`, { anchor: "end", size: 11 });
    }
    K.label(chart, (L + R) / 2, H - 6, "audio hours in the month", { size: 11.5 });
    // the service: a straight line through zero
    K.line(chart, x(0), y(0), x(xmax), y(end.api), { stroke: "ink", "stroke-width": 2 });
    // batch: a straight line that starts at the start-up and fixed costs
    const b0 = billsAt(inp, xmax * 1e-6).batch;
    K.line(chart, x(0), y(b0), x(xmax), y(end.batch), { stroke: "c2", "stroke-width": 2, "stroke-dasharray": "7 4" });
    // always on: a staircase of whole servers
    let d = "";
    const last = Math.ceil(xmax / p.capacity - 1e-9);
    for (let n = 1; n <= Math.min(last, 400); n++) {
      const bill = inp.g * inp.T * n + inp.fixed;
      const from = (n - 1) * p.capacity;
      const to = Math.min(n * p.capacity, xmax);
      d += `${n === 1 ? "M" : "L"}${x(from).toFixed(1)},${y(bill).toFixed(1)}L${x(to).toFixed(1)},${y(bill).toFixed(1)}`;
    }
    chart.append(WK.h("path", { d, fill: "none", stroke: "c4", "stroke-width": 3 }));
    // labels at the right, kept apart
    const ends = [["service", end.api, "ink"], ["batch", end.batch, "c2"], ["always on", end.always, "c4"]].map(([t, v, c]) => ({ t, c, y: y(v) })).sort((a, b) => a.y - b.y);
    for (let k = 1; k < ends.length; k++) if (ends[k].y - ends[k - 1].y < 14) ends[k].y = ends[k - 1].y + 14;
    ends.forEach((e) => K.label(chart, R + 8, e.y + 4, e.t, { anchor: "start", size: 12, fill: e.c, weight: 600 }));
    // this month
    const now = billsAt(inp, p.H);
    K.line(chart, x(p.H), TOP, x(p.H), BOT, { stroke: "muted", "stroke-dasharray": "2 4" });
    K.label(chart, Math.min(x(p.H) + 6, R - 90), TOP + 10, `this month: ${hours(p.H)}`, { anchor: "start", size: 11, fill: "ink" });
    [[now.api, "ink"], [now.batch, "c2"], [now.always, "c4"]].forEach(([v, c]) => chart.append(WK.h("circle", { cx: x(p.H), cy: y(v), r: 4.5, fill: c, stroke: "surface", "stroke-width": 1.5 })));
    if (p.crossing.fits && p.crossing.H <= xmax) {
      const cy = y(inp.g * inp.T + inp.fixed);
      chart.append(WK.h("path", { d: `M${x(p.crossing.H)},${cy - 7}l7,7l-7,7l-7,-7z`, fill: "paper", stroke: "ink", "stroke-width": 1.5 }));
      K.label(chart, x(p.crossing.H) + 10, cy + 22, `same cost: ${hours(p.crossing.H, 0)}`, { anchor: "start", size: 11, fill: "ink" });
    }
    chart.setAttribute("aria-label", `Monthly bill against audio hours, from 0 to ${K.fmtInt(xmax)} hours. The service is a straight line from zero. Batch compute is a flatter dashed line. Always-on compute is a staircase that rises by ${money(inp.g * inp.T)} every ${hours(p.capacity, 0)}. This month, ${hours(p.H)}: service ${money(now.api)}, batch ${money(now.batch)}, always on ${money(now.always)}.`);
  }

  function draw() {
    const bad = problems(inp);
    const p = plan(inp);
    shownPlan = p;
    WK.clear(lines);
    WK.clear(flags);
    if (!p) {
      Object.values(shown).forEach((t) => { t.set("–"); t.hint.textContent = " "; });
      WK.clear(chart);
      stair.set([]);
      stair.caption("");
      say.fail(bad.join(" "));
      return;
    }
    const li = (text) => lines.append(WK.el("li", { text }));
    li(inp.unit === "words" ? `Text: ${K.fmtInt(inp.amount)} words × ${inp.cpw} characters a word = ${K.fmtInt(p.chars)} characters a month.` : `Text: ${K.fmtInt(p.chars)} characters a month.`);
    li(inp.rate === "rule"
      ? `Speech: 1,000,000 ÷ (${inp.cpw} characters × ${inp.wpm} words × 60 minutes) = ${p.h.toFixed(2)} audio hours per million characters, so ${hours(p.H)} a month.`
      : `Speech: ${p.h.toFixed(2)} audio hours per million characters (${RATES.find((r) => r.id === inp.rate).name}), so ${hours(p.H)} a month.`);
    li(`Service: ${millions(p.chars)} characters × ${money(inp.P)} = ${money(p.api)}. That is ${money(p.perHourApi)} for an hour of audio.`);
    li(`Speed: ${inp.streams} stream${inp.streams === 1 ? "" : "s"} ÷ RTF ${inp.rtf} = ${p.v.toFixed(2)} audio hours made in one billed hour. That is ${money(p.perHourBatch)} for an hour of audio.`);
    li(`Batch: ${hours(p.H)} ÷ ${p.v.toFixed(2)} = ${K.fmtNum(p.batch.busyHours, 1)} busy hours × $${inp.g} = ${money(p.batch.work)}; start-up, ${inp.starts} starts × ${inp.startMinutes} min = ${money(p.batch.startup)}${inp.fixed ? `; fixed ${money(inp.fixed)}` : ""}. Total ${money(p.batch.total)}.`);
    li(`Always on: one server carries ${p.v.toFixed(2)} × ${inp.T} hours × ${inp.busy}% = ${hours(p.capacity, 0)} of audio a month. This month needs ${p.always.forVolume}${p.always.instances > p.always.forVolume ? ", and one is kept warm" : ""}: ${p.always.instances} × $${inp.g} × ${inp.T}${inp.fixed ? ` + ${money(inp.fixed)}` : ""} = ${money(p.always.total)}.`);
    li(Number.isFinite(p.crossing.H)
      ? `Same cost: the service and one always-on server both cost ${money(inp.g * inp.T + inp.fixed)} at ${hours(p.crossing.H, 0)} a month (${millions(p.crossing.chars)} characters). One server ${p.crossing.fits ? "can carry that" : "cannot carry that"}.`
      : "Same cost: the service is free here, so no amount of audio makes a server cheaper.");

    const st = steps(inp, 4);
    stair.caption(`Each always-on server adds ${money(inp.g * inp.T)} a month and ${hours(p.capacity, 0)} of audio. The service costs ${money(p.perHourApi)} an audio hour.`);
    stair.set(st.map((s) => [String(s.instances), hours(s.to, 0), money(s.bill), s.whole ? "on the whole step" : s.cheaperFrom === null ? "nowhere on this step" : `from ${hours(s.cheaperFrom, 0)}`]));

    const bills = { api: p.api, batch: p.batch.total, always: p.always.total };
    const order = Object.entries(bills).sort((a, b) => a[1] - b[1]);
    shown.audio.set(hours(p.H));
    shown.audio.hint.textContent = `${millions(p.chars)} characters`;
    shown.api.set(money(p.api));
    shown.api.hint.textContent = `${money(p.perHourApi)} an audio hour`;
    shown.batch.set(money(p.batch.total));
    shown.batch.hint.textContent = `${K.fmtNum(p.batch.busyHours, 1)} busy hours, plus start-up`;
    shown.always.set(money(p.always.total));
    shown.always.hint.textContent = `${p.always.instances} server${p.always.instances === 1 ? "" : "s"}; ${p.always.policy}`;
    shown.best.set(order[1][1] - order[0][1] < 0.005 ? "a tie" : NAMES[p.cheapest]);
    shown.best.hint.textContent = order[1][1] - order[0][1] < 0.005 ? "the two lowest bills are equal" : `${money(order[1][1] - order[0][1])} a month under ${NAMES[order[1][0]]}`;
    shown.cross.set(Number.isFinite(p.crossing.H) ? hours(p.crossing.H, 0) : "never");
    shown.cross.hint.textContent = !Number.isFinite(p.crossing.H) ? "the service is free" : p.crossing.fits ? "one server can carry that" : "more than one server carries: not a real break-even";
    p.flags.forEach((f) => flags.append(WK.el("li", { text: f })));
    drawChart(p);
    say.say(`${hours(p.H)} of audio a month. Service ${money(p.api)}, batch compute ${money(p.batch.total)}, always-on compute ${money(p.always.total)} with ${p.always.instances} server${p.always.instances === 1 ? "" : "s"}.`);
  }

  frame.note.textContent =
    `All money is US dollars. Prices were read on ${READ_ON} and are not live: Amazon Polly's price list per million characters, and one ${INSTANCE.name} (${INSTANCE.gpu}) in ${INSTANCE.region}, ${INSTANCE.os}, on demand, billed by the second with a ${INSTANCE.minimumSeconds}-second minimum. ` +
    "The speed is a scenario: RTF 0.313 is what the authors of Qwen3-TTS report for one stream of their 1.7B model, on hardware they do not name. Nobody has published it for this server, so replace it with your own measurement. " +
    "Not counted: storage, data sent out, taxes, free allowances, and the hours of whoever runs the server. The service bills the characters you send; how it counts spaces and markup is in its own documents.";

  draw();
  frame.root.hmsCost = {
    read: () => ({
      inputs: { ...inp },
      plan: shownPlan && { H: shownPlan.H, h: shownPlan.h, api: shownPlan.api, batch: shownPlan.batch.total, always: shownPlan.always.total, instances: shownPlan.always.instances, capacity: shownPlan.capacity, crossing: shownPlan.crossing.H, fits: shownPlan.crossing.fits, cheapest: shownPlan.cheapest },
      tiles: Object.values(shown).map((t) => t.root.querySelector(".widget-stat-value").textContent),
      hints: Object.values(shown).map((t) => t.hint.textContent),
      lines: [...lines.children].map((l) => l.textContent),
      flags: [...flags.children].map((l) => l.textContent),
      rows: [...stair.root.querySelectorAll("tbody tr")].map((tr) => [...tr.children].map((c) => c.textContent)),
      status: say.root.textContent, error: say.root.dataset.kind === "error",
      marks: chart.querySelectorAll("circle").length,
    }),
  };
  return frame.root;
}
