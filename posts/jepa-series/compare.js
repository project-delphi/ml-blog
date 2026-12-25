"use strict";

// A prediction runs the second case. Readers can replay either case or keep
// exploring with the ordinary controls. The lesson supplies the live controls.
window.jepaCompare = function (frame, question, answers, cases, run) {
  const { el } = window.WK;
  const button = (text, onclick) => el("button", { type: "button", text, onclick });
  const prompt = el("strong", { text: question });
  const choices = el("div", { class: "jp-buttons", role: "group", "aria-label": question });
  const feedback = el("div", { role: "status" });
  const replay = el("div", { class: "jp-buttons", role: "group", "aria-label": "Compare settings" });
  const panel = el("div", { class: "jp-check" }, prompt, choices, feedback, replay);
  const mark = (group, index) => Array.from(group.children).forEach((b, i) =>
    b.setAttribute("aria-pressed", String(i === index)));
  function show(index) {
    run(index);
    mark(replay, index);
  }
  cases.forEach((name, i) => replay.append(button(name, () => show(i))));
  replay.hidden = true;
  answers.forEach(([name, reason, correct], i) => {
    choices.append(button(name, () => {
      mark(choices, i);
      feedback.textContent = (correct ? "Correct. " : "Check again. ") + reason;
      replay.hidden = false;
      show(1);
    }));
  });
  mark(choices, -1);
  function clearPreset(event) {
    if (!panel.contains(event.target)) mark(replay, -1);
  }
  frame.root.addEventListener("input", clearPreset);
  frame.root.addEventListener("click", clearPreset);
  frame.root.classList.add("jp-experiment");
  frame.controls.before(panel);
};
