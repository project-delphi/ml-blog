// How Machines Learn to Speak — the landing page's map: fifty years, six families, one question.
//
// A timeline from 1975 to today with one lane a family of methods. Each mark is a milestone,
// and its shape says what kind: a circle for a working system being shown, a square for a
// paper, a triangle for a product or a public release. Choosing one answers the series'
// standing question in two halves (what does it predict, and how does that become sound?),
// names the families whose milestones lie on both sides of that date, and links to the part
// whose experiment shows the idea. The data is mapdata.js; nothing is fetched.
//
//   eraMap()

import * as K from "./speakkit.js";
import { FROM, TO, LANES, KINDS, PARTS, MILESTONES, byDate, span, lanesAt, linkOf } from "./mapdata.js";

const CSS = `
.hms-map{width:100%;height:auto;display:block;margin:.4rem 0 0}
.hms-map .hms-mark{cursor:pointer}
.hms-map .hms-mark:hover .hms-shape{stroke-width:2.5}
.hms-mapcard{border-left:4px solid var(--w-accent);padding:.5rem .9rem;margin:.6rem 0 0;background:var(--w-paper)}
.hms-mapcard h4{margin:0;font-size:1.05rem;line-height:1.3}
.hms-mapcard .hms-kind{font-size:.86rem;color:var(--w-muted);margin:.15rem 0 0}
.hms-mapcard dl{display:grid;grid-template-columns:max-content 1fr;gap:.3rem .9rem;font-size:.93rem;margin:.5rem 0 0}
.hms-mapcard dt{font-weight:700;color:var(--w-muted)}
.hms-mapcard dd{margin:0}
.hms-mapcard p{font-size:.9rem;margin:.5rem 0 0}
.hms-maplegend{font-size:.84rem;color:var(--w-muted);margin:.3rem 0 0}
.hms-mapfield{flex:3 1 320px;max-width:520px}
`;
let styled = false;
const SHAPE = { invented: "●", published: "■", adopted: "▲" };
const W = 760;
const TOP = 26;
const ROW = 46;
const PAD = 16;
const H = TOP + ROW * LANES.length + 8;

export function eraMap() {
  const WK = window.WK;
  const el = WK.el;
  K.style();
  if (!styled) {
    styled = true;
    const s = document.createElement("style");
    s.textContent = CSS;
    document.head.appendChild(s);
  }
  const frame = WK.frame({ title: "Fifty years, six families, one question", badge: "sourced", note: "" });
  const list = byDate();
  const START = list.findIndex((m) => m.id === "wavenet");
  let at = START;

  // ------------------------------------------------------------------------- the controls
  const menu = K.selectField({
    label: "A milestone",
    options: list.map((m) => ({ value: m.id, label: `${m.date}: ${m.name}` })),
    value: list[at].id,
    onchange: (id) => {
      at = list.findIndex((m) => m.id === id);
      draw();
    },
  });
  menu.root.classList.add("hms-mapfield");
  const step = (d) => () => {
    at = (at + d + list.length) % list.length;
    draw();
  };
  const earlier = K.button("◀ Earlier", step(-1), { label: "The milestone before this one" });
  const later = K.button("Later ▶", step(1), { label: "The milestone after this one", primary: true });
  const reset = K.button("Reset", () => {
    at = START;
    draw();
  });
  frame.controls.append(menu.root, earlier, later, reset);

  // ------------------------------------------------------------------------- the chart
  const svg = WK.svg(W, H, { class: "hms-map", role: "img" });
  const x = WK.lin([FROM, TO], [PAD, W - PAD]);
  const mid = (k) => TOP + ROW * k + 29;
  for (let y = 1975; y <= 2025; y += 5) {
    K.line(svg, x(y), TOP - 6, x(y), H - 4, { stroke: "rule", "stroke-width": 1 });
    K.label(svg, x(y), 12, String(y), { size: 11 });
  }
  const guide = K.line(svg, 0, TOP - 6, 0, H - 4, { stroke: "ink", "stroke-width": 1.2, "stroke-dasharray": "4 3" });
  const marks = new Map();
  LANES.forEach((lane, k) => {
    const colour = `c${k + 1}`;
    const [a, b] = span(lane.id);
    K.label(svg, PAD, mid(k) - 15, lane.name, { anchor: "start", size: 11.5, fill: "ink", weight: 600 });
    K.line(svg, x(a), mid(k), x(b), mid(k), { stroke: colour, "stroke-width": 5, "stroke-linecap": "round", opacity: 0.45 });
    for (const m of MILESTONES.filter((q) => q.lane === lane.id)) {
      const cx = x(m.when);
      const cy = mid(k) + { invented: -9, published: 0, adopted: 9 }[m.kind];
      const g = WK.h("g", { class: "hms-mark", "data-id": m.id });
      g.appendChild(WK.h("title", {}, `${m.date}: ${m.name} (${KINDS[m.kind]})`));
      // a wide, invisible target under the small shape
      g.appendChild(WK.h("circle", { cx, cy, r: 11, fill: "paper", opacity: 0 }));
      const attrs = { class: "hms-shape", fill: colour, stroke: "paper", "stroke-width": 1.2 };
      const shape =
        m.kind === "invented"
          ? WK.h("circle", { cx, cy, r: 5.5, ...attrs })
          : m.kind === "published"
            ? WK.h("rect", { x: cx - 5, y: cy - 5, width: 10, height: 10, ...attrs })
            : WK.h("path", { d: `M${cx} ${cy - 6.5} L${cx + 6.5} ${cy + 5} L${cx - 6.5} ${cy + 5} Z`, ...attrs });
      g.appendChild(shape);
      g.addEventListener("click", () => {
        at = list.findIndex((q) => q.id === m.id);
        draw();
      });
      svg.appendChild(g);
      marks.set(m.id, { g, shape, cx, cy });
    }
  });
  const ring = svg.appendChild(WK.h("circle", { r: 10, fill: "none", stroke: "ink", "stroke-width": 2.4, "pointer-events": "none" }));

  const legend = el("p", { class: "hms-maplegend", text: `${SHAPE.invented} ${KINDS.invented}   ${SHAPE.published} ${KINDS.published}   ${SHAPE.adopted} ${KINDS.adopted}. A bar runs from a family's first milestone on this map to its last, not to its last use.` });
  const card = el("div", { class: "hms-mapcard", role: "status", "aria-live": "polite" });

  const tile = (label, hint = "") => {
    const t = WK.stat({ label, value: "–", hint });
    frame.stats.appendChild(t.root);
    return t;
  };
  const shown = { n: tile("Milestone", `of ${list.length}, in date order`), when: tile("Date in its source"), alive: tile("Families under way at that date", "between their first and last milestone here") };

  function draw() {
    const m = list[at];
    const lane = LANES.find((l) => l.id === m.lane);
    const mark = marks.get(m.id);
    menu.set(m.id);
    guide.setAttribute("x1", mark.cx);
    guide.setAttribute("x2", mark.cx);
    ring.setAttribute("cx", mark.cx);
    ring.setAttribute("cy", mark.cy);
    const around = lanesAt(m.when).map((id) => LANES.find((l) => l.id === id).name);
    svg.setAttribute("aria-label", `A timeline from ${FROM} to today with six families of methods as rows. Selected: ${m.date}, ${m.name}.`);
    WK.clear(card);
    card.append(
      el("h4", { text: `${m.date}: ${m.name}` }),
      el("p", { class: "hms-kind", text: `${SHAPE[m.kind]} ${KINDS[m.kind]} · ${lane.name}. ${lane.gist}` }),
      el("dl", {}, el("dt", { text: "What does it predict?" }), el("dd", { text: m.predicts }), el("dt", { text: "How does that become sound?" }), el("dd", { text: m.sound })),
      el("p", {}, around.length > 1 ? `Eras overlap. At this date, ${around.length} families are between their first and last milestone on this map: ${around.join("; ")}.` : "At this date, this is the only family between its first and last milestone on this map."),
      el("p", {}, el("strong", { text: "Try the idea: " }), el("a", { href: linkOf(m), text: `Part ${m.part}, where you ${PARTS[m.part].lab}` }), "."),
    );
    shown.n.set(String(at + 1));
    shown.when.set(m.date);
    shown.alive.set(String(around.length));
  }

  frame.body.append(svg, legend, card);
  frame.note.textContent =
    "Dates are those of the sources: a paper's first public version, a conference year, or the date on a company's page. The list is a selection that this series can source, and it leaves out much good work. Its answers are this series' summaries of those sources.";
  draw();
  frame.root.hmsMap = {
    choose: (id) => {
      at = list.findIndex((m) => m.id === id);
      draw();
    },
    read: () => {
      const m = list[at];
      return { id: m.id, index: at, name: m.name, date: m.date, kind: m.kind, lane: m.lane, link: card.querySelector("a").getAttribute("href"), around: lanesAt(m.when), card: card.textContent, marks: marks.size };
    },
  };
  return frame.root;
}
