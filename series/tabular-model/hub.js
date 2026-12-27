/* hub.js -- the route selector of the series page: 50, 60 or 75 hours. Plain DOM, because
 * the page does not load the widget kit's drawing parts. The hours add up to the totals in
 * the buttons, and checks/check_model.mjs tests that they do.
 */
"use strict";

var HUB = (function () {
  var parts = [
    ["call-fell", "The Market Rose. Why Did the Call Fall?", 4, "Pick a call that is traded today, and split its price on three evenings in a row."],
    ["two-dates", "Every Row Has Two Dates", 4, "Add a leak of your own to a small table, and write the test that catches it."],
    ["six-examples", "What Six Examples Can Teach", 4, "Start from another belief and find out how many examples it takes until nobody can tell."],
    ["learn-the-calculation", "Two Knobs Learn Bayes' Rule", 4, "Derive the slope of the Brier score, and train with it."],
    ["make-a-table", "How to Make a Table Nobody Has Seen", 4, "Let the gauge misread three times in ten, and predict the new weight before you run it."],
    ["one-day-reads-another", "One Day Reads Another", 4, "Give the days a third number and find an arrow that uses it."],
    ["train-then-freeze", "Train It Once, Then Freeze It", 4, "Practise on tables of mixed lengths, and test on a single row again."],
    ["shuffle", "Which Shuffles Does a Model Notice?", 4, "Run the shuffled-answers control on a model that you have trained yourself."],
    ["cell-column-row", "A Cell Asks Its Column, Then Its Row", 4, "Add the way back from rows to cells to the skeleton, and run a second round."],
    ["through-causilo", "Follow 27.56 Through Causilo 1.5", 4, "Draw the network from memory, with every shape, and compare with Figure 4 of the report."],
    ["which-to-trust", "Which Model Would You Trust?", 5, ""],
    ["return-to-the-call", "A Good Forecast Is Not a Good Trade", 5, ""]
  ];
  var projects = [
    ["Two released models on a table of your own", "You report the loss, the settings, the time and the memory of both, on the same rows.", 5],
    ["Summaries for columns and rows, built and tested", "Your block gives the same answer after a swap of columns, and a question never changes another question's answer.", 5],
    ["Another market, another question", "You repeat Part 11 with another definition of a big move, and name the test period before you look.", 5]
  ];
  /** The hours of every part on a route, and the total. */
  function plan(route) {
    var hours = parts.map(function (p, i) { return p[2] + (route !== "core" && i < 10 ? 1 : 0); });
    var extra = route === "research" ? projects.map(function (p) { return p[2]; }) : [];
    return { hours: hours, extra: extra, total: hours.concat(extra).reduce(function (a, b) { return a + b; }, 0) };
  }
  return { parts: parts, projects: projects, plan: plan };
})();

if (typeof module !== "undefined") module.exports = HUB;
else (function () {
  var root = document.getElementById("hub-route");
  if (!root) return;
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text !== undefined) e.textContent = text.replace(/'/g, "\u2019"); return e; }
  var ROUTES = [["core", "Core, 50 hours", "Every part, its widgets, its code, one section of a paper and a recall test the next day."],
    ["recommended", "Recommended, 60 hours", "Two parts a week for six weeks, with one investigation of an hour for each of Parts 1 to 10."],
    ["research", "Research, 75 hours", "The recommended route and then three projects of five hours. Each has a test that tells you when it is done."]];
  var bar = el("div", "rm-buttons"), note = el("p"), holder = el("div"), buttons = {};
  note.setAttribute("aria-live", "polite");
  bar.setAttribute("role", "group"); bar.setAttribute("aria-label", "Choose a route");
  ROUTES.forEach(function (r) {
    var b = el("button", "rm-button", r[1]); b.type = "button";
    b.addEventListener("click", function () { draw(r); }); buttons[r[0]] = b; bar.appendChild(b);
  });
  root.appendChild(bar); root.appendChild(note); root.appendChild(holder);
  function draw(r) {
    var p = HUB.plan(r[0]), week = r[0] !== "core";
    Object.keys(buttons).forEach(function (k) { buttons[k].setAttribute("aria-pressed", String(k === r[0])); });
    note.textContent = r[2] + " Total: " + p.total + " hours.";
    var t = el("table", "table table-striped"), head = el("tr"), body = el("tbody");
    (week ? ["Week", "Part", "One more hour", "Hours"] : ["Part", "Hours"]).forEach(function (h) { var th = el("th", "", h); th.scope = "col"; head.appendChild(th); });
    var thead = el("thead"); thead.appendChild(head); t.appendChild(thead); t.appendChild(body);
    HUB.parts.forEach(function (x, i) {
      var tr = el("tr"), link = el("a", "", (i + 1) + " · " + x[1]), cell = el("td");
      link.href = "../../posts/tabular-model-" + x[0] + "/index.html"; cell.appendChild(link);
      if (week) tr.appendChild(el("td", "", String(Math.floor(i / 2) + 1)));
      tr.appendChild(cell);
      if (week) tr.appendChild(el("td", "", x[3] || "included in the five hours"));
      tr.appendChild(el("td", "", String(p.hours[i]))); body.appendChild(tr);
    });
    if (p.extra.length) HUB.projects.forEach(function (x, i) {
      var tr = el("tr"); tr.appendChild(el("td", "", String(7 + i))); tr.appendChild(el("td", "", "Project: " + x[0])); tr.appendChild(el("td", "", "Done when: " + x[1])); tr.appendChild(el("td", "", String(x[2]))); body.appendChild(tr);
    });
    holder.textContent = ""; holder.appendChild(t);
  }
  draw(ROUTES[0]);
})();
