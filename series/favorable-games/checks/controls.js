// Press every button, choose every option, move every slider and tick every box of every lab on
// the page, and name the ones that change nothing. page_steps.py runs this in the browser as its
// last step.
//
// Why it exists: "One step" of the play lab did nothing for as long as Play moved the tosses,
// which is how the lab opens. The checks in node call the lab's own functions, so they never
// pressed the button (2026-12-24).
//
// A button with aria-disabled="true" is skipped, because the games switch their buttons off until
// you have chosen a bet. So the buttons are pressed once at first, and again after the sliders.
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
  const drawn = (e) => e.getClientRects().length > 0;
  const words = (e) => e.textContent.trim().replace(/\s+/g, " ");
  const problems = [];
  const labs = [...document.querySelectorAll(".widget-container")];
  let pressed = 0;

  for (const lab of labs) {
    lab.scrollIntoView();
    await sleep(400);
    const title = words(lab.querySelector(".widget-title") || lab).slice(0, 60);
    const press = async (what, act, ms) => {
      pressed += 1;
      if (!(await changes(lab, act, ms))) problems.push(`${title}: ${what}`);
    };
    // the buttons that are not a choice of a toggle, in the state that the lab is in now
    const buttons = async (state) => {
      const all = () => lab.querySelectorAll("button:not(.widget-toggle-btn)");
      for (let i = 0; i < all().length; i++) {
        const b = all()[i];
        if (b.disabled || b.getAttribute("aria-disabled") === "true" || !drawn(b)) continue;
        await press(`${words(b)} (${state})`, () => b.click(), 900);
        const running = [...all()].find((e) => /pause/i.test(e.textContent));
        if (running) running.click();
      }
    };
    await buttons("at first");
    for (const s of lab.querySelectorAll("input[type=range]")) {
      if (!drawn(s) || s.disabled || QUIET.includes(s.getAttribute("aria-label"))) continue;
      const was = s.value;
      const move = (v) => {
        s.value = v;
        s.dispatchEvent(new Event("input", { bubbles: true }));
      };
      await press(`the slider "${s.getAttribute("aria-label")}"`, () => move(Number(was) < Number(s.max) ? s.max : s.min), 700);
      move(was);
      await sleep(60);
    }
    await buttons("after the sliders");
    const groups = lab.querySelectorAll(".widget-toggle").length;
    for (let g = 0; g < groups; g++) {
      const options = () => lab.querySelectorAll(".widget-toggle")[g].querySelectorAll("button");
      for (let i = 0; i < options().length; i++) {
        const b = options()[i];
        if (!drawn(b) || b.getAttribute("aria-pressed") === "true") continue;
        await press(`the choice "${words(b)}"`, () => b.click(), 900);
        await buttons(words(b));
      }
      if (options().length && drawn(options()[0])) options()[0].click();
      await sleep(100);
    }
    for (const box of lab.querySelectorAll("input[type=checkbox]"))
      if (drawn(box)) await press(`the box "${words(box.closest("label") || lab)}"`, () => box.click(), 700);
  }
  return JSON.stringify({ labs: labs.length, pressed, problems });
})()
