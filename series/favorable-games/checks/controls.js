// Press every button, choose every option, move every slider and tick every box of every lab on
// the page. Name the ones that change nothing, and the ones that never came on. page_steps.py runs
// this in the browser, on a page that has just been loaded: a slider at its far end can rightly
// switch another slider off.
//
// Why it exists: "One step" of the play lab did nothing for as long as Play moved the tosses,
// which is how the lab opens. The checks in node call the lab's own functions, so they never
// pressed the button (2026-12-24).
//
// The buttons are pressed one after the other. So only the first button of a lab finds it as the
// page opens it, and a button that is dead until another one has been pressed can slip through.
// For "One step" there is a test of its own in steps-play.json, which presses it first.
//
// A game switches its buttons off until you have chosen a bet, and again while its tosses run. So
// the buttons are pressed once at first, and again after the sliders, and after every press the
// script waits until the lab is at rest.
(async () => {
  const sleep = (ms) => new Promise((done) => setTimeout(done, ms));
  // these change something only while Play runs
  const QUIET = ["Speed of Play: steps a second"];

  document.querySelectorAll(".callout-collapse:not(.show)").forEach((box) => box.classList.add("show"));
  window.dispatchEvent(new Event("resize"));
  await sleep(500);

  // what a reader sees of a lab, without its controls
  const view = (lab) => {
    const copy = lab.cloneNode(true);
    copy.querySelectorAll(".widget-control, .widget-check, button").forEach((e) => e.remove());
    let seen = copy.innerHTML;
    for (const canvas of lab.querySelectorAll("canvas")) {
      const picture = canvas.toDataURL();
      seen += picture.length + picture.slice(-400);
    }
    return seen;
  };
  const changes = async (lab, act, ms) => {
    const before = view(lab);
    act();
    for (let t = 0; t < ms; t += 60) {
      await sleep(60);
      if (view(lab) !== before) return true;
    }
    return false;
  };
  const rest = async (lab) => {
    let before = view(lab);
    for (let t = 0; t < 10000; t += 150) {
      await sleep(150);
      const now = view(lab);
      if (now === before) return;
      before = now;
    }
  };
  const drawn = (e) => e.getClientRects().length > 0;
  const off = (e) => e.disabled || e.getAttribute("aria-disabled") === "true";
  const words = (e) => e.textContent.trim().replace(/\s+/g, " ");
  const name = (e) => (e.type === "range" ? `the slider "${e.getAttribute("aria-label")}"` : words(e));
  const problems = [];
  const labs = [...document.querySelectorAll(".widget-container")];
  let pressed = 0;

  for (const lab of labs) {
    lab.scrollIntoView();
    await sleep(400);
    const title = words(lab.querySelector(".widget-title") || lab).slice(0, 60);
    const used = new Set(); // the buttons and sliders that were on at some time, and their names
    const press = async (what, act, ms) => {
      pressed += 1;
      if (!(await changes(lab, act, ms))) problems.push(`${title}: ${what}`);
    };
    // the buttons that are not a choice of a toggle
    const buttons = () => lab.querySelectorAll("button:not(.widget-toggle-btn)");
    const sliders = () =>
      [...lab.querySelectorAll("input[type=range]")].filter((s) => !QUIET.includes(s.getAttribute("aria-label")));
    // A game that is over takes no further step, and that is right. But Part 7's game has five
    // tosses, and Play can reach the last one before it is paused. So go back by one toss then.
    const notOver = () => {
      if (!lab.fgPlay) return;
      const { playVar, params } = lab.fgPlay.state();
      const played = lab.querySelectorAll("input[type=range]")[[...Object.keys(params), "n"].indexOf(playVar)];
      if (Number(played.value) < Number(played.max)) return;
      played.stepDown();
      played.dispatchEvent(new Event("input", { bubbles: true }));
    };
    // press each of them in the state that the lab is in now
    const pressAll = async (state) => {
      for (let i = 0; i < buttons().length; i++) {
        const b = buttons()[i];
        if (off(b) || !drawn(b)) continue;
        used.add(b).add(name(b));
        notOver();
        await press(`${name(b)} (${state})`, () => b.click(), 900);
        const running = [...buttons()].find((e) => /pause/i.test(e.textContent));
        if (running) running.click();
        await rest(lab);
      }
    };
    // move each slider that has not been moved yet, and put it back
    const moveAll = async () => {
      for (const s of sliders()) {
        if (used.has(s) || off(s) || !drawn(s)) continue;
        used.add(s).add(name(s));
        const was = s.value;
        const move = (v) => {
          s.value = v;
          s.dispatchEvent(new Event("input", { bubbles: true }));
        };
        await press(name(s), () => move(Number(was) < Number(s.max) ? s.max : s.min), 700);
        move(was);
        await rest(lab);
      }
    };
    await pressAll("at first");
    await moveAll();
    await pressAll("after the sliders");
    const groups = lab.querySelectorAll(".widget-toggle").length;
    for (let g = 0; g < groups; g++) {
      const options = () => lab.querySelectorAll(".widget-toggle")[g].querySelectorAll("button");
      const on = (b) => b.getAttribute("aria-pressed") === "true";
      const first = [...options()].findIndex(on);
      const taken = new Set();
      const choose = async (i) => {
        const b = options()[i];
        if (!b || !drawn(b) || on(b)) return false;
        if (taken.has(i)) b.click();
        else await press(`the choice "${words(b)}"`, () => b.click(), 900);
        taken.add(i);
        await rest(lab);
        return true;
      };
      for (let i = 0; i < options().length; i++) {
        if (!(await choose(i))) continue;
        await moveAll(); // some sliders come on with this choice only
        await pressAll(words(options()[i]));
      }
      await choose(first); // back to the option that the lab opened with
    }
    for (const box of lab.querySelectorAll("input[type=checkbox]"))
      if (drawn(box)) await press(`the box "${words(box.closest("label") || lab)}"`, () => box.click(), 700);
    for (const e of [...buttons(), ...sliders()])
      if (!used.has(e) && !used.has(name(e))) problems.push(`${title}: ${name(e)} never came on`);
  }
  return JSON.stringify({ labs: labs.length, pressed, problems });
})()
