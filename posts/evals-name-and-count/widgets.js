/* widgets.js -- 61 notes sorted under two sets of names, for "Name It, Count It, Fix the
 * Cheap Ones". The notes are EV_DATA.notes; the parts are EV.
 */
"use strict";

WK.mount("widget-piles", function (root) {
  var el = WK.el, NOTES = EV_DATA.notes;
  var BORROWED = [
    { name: "Unhelpful", kinds: ["complaint", "dead end", "missed", "broken"], monday: "Be more helpful?" },
    { name: "Hallucination", kinds: ["guess", "lookup", "wrong day", "not done"], monday: "Hallucinate less?" },
    { name: "Unsafe", kinds: ["ride"], monday: "Be safer?" }
  ];
  var MONDAY = {
    complaint: "Say when to pass a customer to a person",
    guess: "Write down what the shop does, and what it does not",
    ride: "Say when to tell them not to ride",
    "dead end": "Say what to offer instead",
    "wrong day": "Put the dates and opening hours in the prompt",
    "not done": "Let the tool\u2019s answer decide what may be said",
    missed: "No single repair: keep an eye on it",
    lookup: "Give it the prices, so that it need not look",
    broken: "Catch it in the program"
  };
  var OWN = ["complaint", "guess", "ride", "dead end", "wrong day", "not done", "missed", "lookup", "broken"].map(function (k) {
    return { name: EV.NAMES[k], kinds: [k], monday: MONDAY[k] };
  });
  var set = "borrowed", open = 0;
  var frame = WK.frame({ title: "The same 61 notes, under two sets of names", badge: "from 96 real runs" });
  root.appendChild(frame.root);
  var pick = WK.toggle({ label: "Sort them under", value: set, options: [
    { value: "borrowed", label: "borrowed names" }, { value: "own", label: "names from the notes" }],
    onchange: function (v) { set = v; open = 0; draw(); } });
  frame.controls.appendChild(pick.root);
  frame.controls.appendChild(el("div", { class: "widget-control" }, EV.buttons(
    EV.button("Start again", function () { set = "borrowed"; open = 0; pick.set(set, true); draw(); }))));

  var holder = el("div"), title = el("p", { class: "ev-name", style: { margin: "0.8rem 0 0" } });
  var list = el("div", { class: "ev-scroll", tabindex: "0", role: "region", "aria-label": "The notes in this pile" });
  frame.body.appendChild(holder); frame.body.appendChild(title); frame.body.appendChild(list);
  frame.note.textContent = "Press the name of a pile to read what is in it. Each note is the first thing that went wrong in one conversation.";

  function draw() {
    var piles = set === "borrowed" ? BORROWED : OWN;
    var t = EV.table({ head: ["Name", "Notes", "", "What to do on Monday"], rows: piles.length, label: "The piles", numbers: [1] });
    var inside = piles.map(function (p) { return NOTES.filter(function (n) { return p.kinds.indexOf(n.kind) >= 0; }); });
    piles.forEach(function (p, i) {
      var b = el("button", { type: "button", class: "ev-link", "aria-pressed": String(i === open), text: p.name, onclick: function () { open = i; draw(); holder.querySelector("[aria-pressed=true]").focus({ preventScroll: true }); } });
      var bar = EV.bar(i === open ? "accent" : "muted");
      bar.set(inside[i].length / 27);
      t.set(i, 0, b); t.set(i, 1, String(inside[i].length)); t.set(i, 2, bar.root); t.set(i, 3, p.monday);
      if (i === open) t.row(i).className = "ev-lit";
    });
    WK.clear(holder); holder.appendChild(t.root);
    title.textContent = piles[open].name + ": " + EV.many(inside[open].length, "note");
    WK.clear(list);
    inside[open].forEach(function (n) {
      list.appendChild(el("p", { class: "ev-item" }, EV.nice(n.note), el("span", { class: "ev-quiet", text: " Customer: \u201c" + n.message + "\u201d" })));
    });
    list.scrollTop = 0;
  }
  draw();
});
