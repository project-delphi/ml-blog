// How Machines Learn to Speak — Part 11's lab: which options survive your constraints?
//
// The reader picks a use (a screen reader, a narrated book, a phone agent ...). The lab fills
// in the hard requirements that use starts from, and the reader edits them: no network, text
// that must stay put, no graphics card, a wait budget, a storage budget, a language, a named
// person's voice, hand-fixed pronunciation, commercial use. A small table of six ways to make
// speech is filtered. Every exclusion gives its reason, every fact says how it is known
// (measured here, sourced, or unverified), and "no verified match" is an allowed answer. A
// soft preference only reorders. Nothing is fetched and nothing is sent: the table is
// fitdata.js, written by Python, and the filter is fitkit.js.
//
//   fitLab()

import * as K from "./speakkit.js";
import { FIT, CONSTRAINTS, workload, option, parseLimit, active, factFor, explore, reasons, nextStep, headline, edited, MARK, VERDICT } from "./fitkit.js";

const CSS = `
.hms-fit .hms-field{flex:1 1 190px;max-width:330px}
.hms-fit .hms-field.hms-wide{flex:2 1 280px;max-width:420px}
.hms-brief{display:grid;grid-template-columns:max-content 1fr;gap:.3rem .9rem;font-size:.92rem;margin:.6rem 0 0}
.hms-brief dt{font-weight:700;color:var(--w-muted)}
.hms-brief dd{margin:0}
.hms-checks{display:flex;flex-wrap:wrap;gap:.2rem 1.3rem;margin:.2rem 0 .5rem}
.hms-check{display:flex;align-items:center;gap:.45rem;font-size:.92rem;min-height:2rem;cursor:pointer}
.hms-check input{width:1.1rem;height:1.1rem;accent-color:var(--w-accent);flex:none}
.hms-check input:focus-visible{outline:3px solid var(--w-accent);outline-offset:2px}
.hms-how{display:inline-block;font-size:.68rem;font-weight:700;letter-spacing:.04em;text-transform:uppercase;border:1px solid var(--w-muted);
  border-radius:3px;padding:0 .3rem;margin-left:.4rem;white-space:nowrap;color:var(--w-muted);text-indent:0;vertical-align:.08em}
.hms-how[data-how="measured"]{color:var(--w-ink);border-color:var(--w-ink)}
.hms-how[data-how="unverified"],.hms-how[data-how="guess"]{border-style:dashed}
.hms-fit .hms-limit-error{color:var(--w-c4);font-weight:600;font-size:.8rem;min-height:1.1em}
.hms-grid caption{white-space:normal}
.hms-grid td,.hms-grid thead th{white-space:normal;text-align:left;vertical-align:top}
.hms-grid td[data-state="fail"]{font-weight:700;color:var(--w-c4)}
.hms-grid tr[data-on="no"] td,.hms-grid tr[data-on="no"] th{color:var(--w-muted);font-weight:400}
.hms-grid thead th[data-verdict="excluded"]{font-weight:400;text-decoration:line-through}
.hms-grid tr.hms-verdict-row td,.hms-grid tr.hms-verdict-row th{font-weight:700;border-top:2px solid var(--w-rule)}
.hms-cards{display:grid;gap:.6rem;margin:.6rem 0 0}
.hms-card{border:1px solid var(--w-rule);border-left:6px solid var(--w-muted);border-radius:6px;padding:.6rem .85rem;background:var(--w-surface)}
.hms-card[data-verdict="match"]{border-left-color:var(--w-c2)}
.hms-card[data-verdict="unverified"]{border-left-style:dashed;border-left-color:var(--w-c3)}
.hms-card[data-verdict="excluded"]{border-left-color:var(--w-c4)}
.hms-card h4{margin:0;font-size:1rem;line-height:1.3}
.hms-card .hms-kind{font-size:.84rem;color:var(--w-muted);margin:.1rem 0 0}
.hms-card .hms-verdict{font-weight:700;margin:.3rem 0 0;font-size:.95rem}
.hms-card ul{margin:.3rem 0 0;padding:0;list-style:none;font-size:.88rem}
.hms-card li{margin:.2rem 0;padding-left:1.5rem;text-indent:-1.5rem}
.hms-card li[data-state="fail"]{font-weight:600}
.hms-card .hms-next{font-size:.9rem;margin:.45rem 0 0;padding-top:.4rem;border-top:1px dashed var(--w-rule)}
.hms-card details{font-size:.86rem;margin:.4rem 0 0}
.hms-card summary{cursor:pointer;color:var(--w-muted)}
.hms-closing{font-size:.95rem;margin:.4rem 0 0}
.hms-closing q{font-style:italic}
`;
let styled = false;
const SHORT_VERDICT = { match: "✓ match", unverified: "? unverified", excluded: "✗ excluded" };
const cap = (t) => t.charAt(0).toUpperCase() + t.slice(1);
const HOW_WORD = { measured: "measured here", sourced: "sourced", unverified: "unverified", guess: "this page's guess", documented: "a published measure" };
const PART9 = "../how-machines-speak-which-system-spoke/";
const PART10 = "../how-machines-speak-laptop-or-gpu/";

export function fitLab() {
  const WK = window.WK;
  const el = WK.el;
  K.style();
  if (!styled) {
    styled = true;
    const s = document.createElement("style");
    s.textContent = CSS;
    document.head.appendChild(s);
  }
  const frame = WK.frame({ title: "Which options survive your constraints?", badge: `facts read on ${FIT.readOn}`, note: "" });
  frame.root.classList.add("hms-fit");
  const say = K.status();
  const chip = (how) => el("span", { class: "hms-how", "data-how": how, text: HOW_WORD[how] });

  let work = FIT.workloads[0];
  let needs = { ...work.needs };
  let order = "listed";
  const limitError = { wait: null, space: null };

  // ------------------------------------------------------------------------- the controls
  const pick = K.selectField({
    label: "A use to start from",
    options: FIT.workloads.map((w) => ({ value: w.id, label: w.name })),
    value: work.id,
    onchange: (id) => {
      work = workload(id);
      needs = { ...work.needs };
      limitError.wait = limitError.space = null;
      fill();
      draw();
    },
  });
  pick.root.classList.add("hms-wide");
  const reset = K.button("Reset", () => {
    needs = { ...work.needs };
    order = "listed";
    limitError.wait = limitError.space = null;
    fill();
    draw();
  }, { label: "Reset the requirements to this use's starting set" });
  frame.controls.append(pick.root, reset);

  const brief = el("dl", { class: "hms-brief" });
  const changed = el("p", { class: "hms-status" });

  const switches = {};
  const checks = el("div", { class: "hms-checks", role: "group", "aria-label": "Yes-or-no requirements" });
  for (const c of CONSTRAINTS.filter((x) => x.kind === "switch")) {
    const input = el("input", { type: "checkbox" });
    input.addEventListener("change", () => {
      needs[c.key] = input.checked;
      draw();
    });
    switches[c.key] = input;
    checks.appendChild(el("label", { class: "hms-check" }, input, el("span", { text: c.label })));
  }

  const limits = {};
  const limitRow = K.row();
  for (const c of CONSTRAINTS.filter((x) => x.kind === "limit")) {
    const input = el("input", { type: "text", inputmode: "decimal", autocomplete: "off", placeholder: "no limit" });
    const err = el("span", { class: "hms-limit-error", id: `hms-fit-${c.key}-error`, role: "alert" });
    input.setAttribute("aria-describedby", err.id);
    input.addEventListener("input", () => {
      const got = parseLimit(input.value);
      needs[c.key] = got.value;
      limitError[c.key] = got.error;
      draw();
    });
    limits[c.key] = { input, err };
    limitRow.appendChild(el("label", { class: "hms-field" }, el("span", { text: `${c.label}, in ${c.unit} (empty = no limit)` }), input, err));
  }
  const language = K.selectField({
    label: "Language it must speak",
    options: Object.entries(FIT.languages).map(([value, label]) => ({ value, label })),
    value: needs.language,
    onchange: (v) => {
      needs.language = v;
      draw();
    },
  });
  limitRow.appendChild(language.root);

  const prefer = K.selectField({
    label: "Put the survivors in this order",
    options: FIT.orders.map((o) => ({ value: o.id, label: o.name })),
    value: order,
    onchange: (v) => {
      order = v;
      draw();
    },
  });

  // Write the current requirements into the boxes (after a new use, or Reset).
  function fill() {
    for (const [key, input] of Object.entries(switches)) input.checked = !!needs[key];
    for (const [key, { input }] of Object.entries(limits)) input.value = needs[key] === null ? "" : String(needs[key]);
    language.set(needs.language);
    prefer.set(order);
    pick.set(work.id);
  }

  // ------------------------------------------------------------------------- the results
  const tile = (label, hint = "") => {
    const t = WK.stat({ label, value: "–", hint });
    frame.stats.appendChild(t.root);
    return t;
  };
  const shown = {
    match: tile("Verified matches", "pass every requirement that is on"),
    unverified: tile("Cannot be verified yet", "no failure, and a fact is missing"),
    excluded: tile("Excluded", "fail one requirement or more"),
    on: tile("Hard requirements on", `of ${CONSTRAINTS.length}`),
  };

  const gridBody = el("tbody");
  const gridHead = el("tr");
  const gridCaption = el("caption");
  const grid = el("div", { class: "hms-scroll" }, el("table", { class: "hms-table hms-grid" }, gridCaption, el("thead", {}, gridHead), gridBody));
  const cards = el("div", { class: "hms-cards" });
  const closing = el("p", { class: "hms-closing" });

  const value = (key, fact) => {
    if (fact.v === null) return "unverified";
    if (key === "wait") return `${K.fmtInt(fact.v)} ms`;
    if (key === "space") return `${K.fmtNum(fact.v, fact.v % 1 ? 1 : 0)} MB`;
    return fact.v ? "yes" : "no";
  };
  const linkTo = (which) =>
    which === "listen"
      ? [el("a", { href: PART9, text: "The blind listening test of Part 9" }), " is the tool."]
      : which === "cost"
        ? [el("a", { href: PART10, text: "The calculator of Part 10" }), " is the tool."]
        : [el("a", { href: PART9, text: "The blind listening test of Part 9" }), " and ", el("a", { href: PART10, text: "the calculator of Part 10" }), " are the tools."];

  let last = null;
  function draw() {
    const res = explore(needs, order);
    last = res;

    // the use, in three lines
    WK.clear(brief);
    brief.append(
      el("dt", { text: "The task" }), el("dd", { text: work.task }),
      el("dt", { text: "A failure you could observe" }), el("dd", { text: work.failure }),
      el("dt", { text: "How you would know it works" }), el("dd", {}, work.criterion, chip(work.basis === "documented" ? "documented" : "guess")),
    );
    const diff = edited(needs, work);
    changed.textContent = diff.length
      ? `You have changed ${diff.length === 1 ? "one requirement" : `${diff.length} requirements`} from this use's starting set: ${diff.map((k) => CONSTRAINTS.find((c) => c.key === k).short).join(", ")}. Reset puts them back.`
      : "These are the requirements this use starts from. Each one is yours to change.";
    for (const [key, { err }] of Object.entries(limits)) err.textContent = limitError[key] || "";

    // the numbers
    shown.match.set(String(res.counts.match));
    shown.unverified.set(String(res.counts.unverified));
    shown.excluded.set(String(res.counts.excluded));
    shown.on.set(String(res.on));
    const bad = limitError.wait || limitError.space;
    if (bad) say.fail(`${bad} Until then that limit is off. ${headline(res.counts)}`);
    else say.say(headline(res.counts));

    // the table of facts: a column an option, in the order of the verdicts, and a row a
    // requirement, with a mark wherever the requirement is on
    WK.clear(gridHead);
    gridHead.appendChild(el("th", { scope: "col", text: "Requirement" }));
    for (const row of res.rows) gridHead.appendChild(el("th", { scope: "col", "data-verdict": row.verdict, text: option(row.id).short }));
    gridCaption.textContent = `Every fact the filter reads, for ${FIT.languages[needs.language]}. A mark shows a requirement that is on: ${MARK.pass} passes, ${MARK.fail} fails, ${MARK.unknown} cannot be told. Grey rows are requirements that are off.`;
    WK.clear(gridBody);
    CONSTRAINTS.forEach((c, k) => {
      const on = active(c.key, needs);
      const name = c.key === "language" ? FIT.languages[needs.language] : c.kind === "limit" && on ? `${c.short} at most ${K.fmtNum(needs[c.key], needs[c.key] % 1 ? 1 : 0)} ${c.unit}` : c.short;
      const tr = el("tr", { "data-on": on ? "yes" : "no" }, el("th", { scope: "row", text: cap(name) }));
      for (const row of res.rows) {
        const opt = option(row.id);
        const chk = row.checks[k];
        const fact = factFor(opt, c.key, needs);
        const text = chk.state === "off" ? value(c.key, fact) : `${MARK[chk.state]} ${value(c.key, fact)}`;
        tr.appendChild(el("td", { "data-state": chk.state, title: `${fact.say} (${HOW_WORD[fact.how]})`, text }));
      }
      gridBody.appendChild(tr);
    });
    gridBody.appendChild(el("tr", { class: "hms-verdict-row" }, el("th", { scope: "row", text: "Verdict" }), ...res.rows.map((row) => el("td", { "data-verdict": row.verdict, text: SHORT_VERDICT[row.verdict] }))));

    // one card an option, in order: the verdict, the reason for it, and what to do next
    WK.clear(cards);
    for (const row of res.rows) {
      const opt = option(row.id);
      const card = el("section", { class: "hms-card", "data-verdict": row.verdict, "data-option": opt.id });
      card.append(el("h4", { text: opt.name }), el("p", { class: "hms-kind", text: `${cap(opt.kind)}. ${cap(opt.who)}.` }), el("p", { class: "hms-verdict", text: VERDICT[row.verdict] }));
      const list = el("ul");
      for (const r of reasons(opt, row, needs)) list.appendChild(el("li", { "data-state": r.state }, `${r.mark} ${r.text}`, chip(r.how)));
      card.appendChild(list);
      const next = nextStep(opt, row, work, needs);
      if (next) {
        const p = el("p", { class: "hms-next" }, el("strong", { text: "Next experiment. " }));
        if (next.first.length) p.append(`First settle what is unverified: ${next.first.join("; ")}. Then: `);
        p.append(`${next.then} `, ...linkTo(next.link), ` Keep in mind: ${next.caveat}`);
        card.appendChild(p);
      }
      const facts = el("ul");
      for (const c of CONSTRAINTS) {
        const fact = factFor(opt, c.key, needs);
        facts.appendChild(el("li", {}, `${c.key === "language" ? FIT.languages[needs.language] : c.label}: ${fact.say}.`, chip(fact.how)));
      }
      card.appendChild(el("details", {}, el("summary", { text: `Every fact about this option, for ${FIT.languages[needs.language]}` }), facts));
      cards.appendChild(card);
    }

    // back to the series' sentence
    WK.clear(closing);
    closing.append(
      el("q", { text: "I didn't say she stole the money." }),
      ` ${work.ask} `,
      "To answer with evidence, ",
      el("a", { href: PART9, text: "run the blind listening test" }),
      " on your own sentences, and ",
      el("a", { href: PART10, text: "price the survivors" }),
      ".",
    );
  }

  frame.body.append(
    brief,
    K.sub("Hard requirements: one failure excludes an option"),
    changed,
    checks,
    limitRow,
    K.sub("Soft preference: it reorders, and never excludes"),
    K.row(prefer.root),
    say.root,
    K.sub("The table of facts"),
    grid,
    K.sub("Each option's verdict, with its reasons"),
    cards,
    K.sub("Back to the opening sentence"),
    closing,
  );
  frame.note.textContent =
    `Six options, chosen because this series ran them or read their owners' documents on ${FIT.readOn}; they are examples, not a ranking, and many other systems exist. ` +
    `“Measured here” means timed on ${FIT.machine}, for one 45-character sentence; another machine is another measurement. “Sourced” is the owner's own statement or a paper's. ` +
    "“Unverified” means nobody checked: such a fact can neither pass a requirement nor fail it. A verified match has passed your requirements. It has not passed a listening test.";

  fill();
  draw();

  frame.root.hmsFit = {
    read: () => ({
      workload: work.id,
      needs: { ...needs },
      order,
      headline: headline(last.counts),
      counts: { ...last.counts },
      on: last.on,
      edited: edited(needs, work),
      errors: { ...limitError },
      rows: last.rows.map((r) => ({ id: r.id, verdict: r.verdict, states: Object.fromEntries(r.checks.map((c) => [c.key, c.state])), next: nextStep(option(r.id), r, work, needs) !== null })),
    }),
  };
  return frame.root;
}
