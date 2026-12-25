// Run with Playwright against make serve. See ENVIRONMENTS.md.
const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const base = new URL("posts/world-models-series/", process.argv[2] || "http://localhost:8000/");
const pages = [
  "index",
  "part-1-transitions",
  "part-1a-linear",
  "part-1b-controller",
  "part-2-from-scratch",
  "part-2a-mixtures",
  "part-3-dreams",
  "part-4-imagination",
  "part-5-targets",
  "part-6-two-rooms",
];
const click = (box, name) => box.getByRole("button", { name, exact: true }).click();
const change = (box, name, value) =>
  box.getByRole("slider", { name }).evaluate((el, v) => {
    el.value = v;
    el.dispatchEvent(new Event("input", { bubbles: true }));
  }, value);
async function stats(box, ...expected) {
  assert.deepEqual(await box.locator(".widget-stat-value").allTextContents(), expected);
}

async function checkControls(page, i) {
  const box = page.locator(".widget-container").first();
  if (i < 9) {
    const controls = box.locator(".widget-controls");
    const answers = box.locator(".wm-task button");
    const feedback = box.locator(".wm-task [role=status]");
    assert(await controls.isHidden());
    await click(box, "Explore");
    assert(await controls.isVisible());
    await click(box, "Predict");
    assert(await controls.isHidden());
    const correct = [1, 1, 1, 1, 0, 2, 2, 1, 0][i];
    for (const n of [0, 1, 2]) {
      await answers.nth(n).click();
      assert(await controls.isVisible());
      assert((await feedback.textContent()).startsWith(n === correct ? "Correct." : "Try again."));
      assert.equal(await answers.nth(n).getAttribute("aria-pressed"), "true");
    }
    const cases = [
      ["(5, 2)", "(4, 2)"],
      ["(4, 5)", "(5, 5)"],
      ["2.10", "2.00", "0.10"],
      ["-0.35", "0.045", "1.445"],
      ["0", "0"],
      ["1.00", "0.25", "0.75"],
      ["0.000", "3.000"],
      ["0.6400", "RR", "1"],
      ["Left", "Right", "Right"],
    ];
    await stats(box, ...cases[i]);
    await click(box, "Reset");
    assert.equal(await feedback.textContent(), "");
  }
  switch (i) {
    case 0:
      await stats(box, "(5, 4)", "(5, 4)");
      await click(box.getByRole("group", { name: "Actual opening" }), "5");
      await click(box, "Start");
      await click(box, "Next move");
      await stats(box, "(4, 2)", "(4, 2)");
      await click(box, "Next move");
      assert.match(await box.locator(".wm-log [aria-current]").textContent(), /2 · R/);
      await stats(box, "(5, 2)", "(4, 2)");
      await change(box, "Moves", 4);
      await stats(box, "(5, 4)", "(4, 4)");
      await click(box.getByRole("group", { name: "Sign" }), "5");
      await stats(box, "(5, 4)", "(5, 4)");
      break;
    case 1: {
      await stats(box, "(5, 4)", "(4, 4)");
      await click(box, "Lower");
      await change(box, "Moves", 3);
      await stats(box, "(4, 5)", "(5, 5)");
      await change(box, "Moves", 4);
      await stats(box, "(4, 4)", "(5, 4)");
      const backup = page.locator("#wm-backup");
      for (const expected of [
        ["0.000", "0.000"],
        ["0.000", "0.810"],
        ["0.729", "0.810"],
      ]) {
        await click(backup, "Next update");
        await stats(backup, ...expected);
      }
      await click(backup, "Blocked");
      await stats(backup, "0.000", "0.000");
      await click(backup, "Open");
      await stats(backup, "0.729", "0.810");
      await click(backup, "Start");
      await stats(backup, "0.000", "0.000");
      break;
    }
    case 2:
      await stats(box, "15.94", "10.00", "5.94");
      await click(box, "Measured state");
      await stats(box, "10.00", "10.00", "0.00");
      await click(box, "Rollout");
      await change(box, "multiplier", 0.9);
      await stats(box, "6.51", "10.00", "-3.49");
      await change(box, "multiplier", 1);
      await stats(box, "10.00", "10.00", "0.00");
      break;
    case 3:
      await stats(box, "0.45", "0.005", "0.005");
      await change(box, "Step size", 0.25);
      await stats(box, "0.50", "0.000", "0.000");
      await change(box, "Step size", 0.2);
      await click(box, "−2");
      await stats(box, "-0.35", "0.045", "1.445");
      break;
    case 4:
      await stats(box, "0", "0");
      await click(box, "One frame");
      await stats(box, "-1", "0");
      await click(box, "Brake using model");
      await stats(box, "0", "1");
      await click(box, "Two frames");
      await click(box, "Brake using model");
      await stats(box, "0", "0");
      await click(box, "One frame");
      await click(box, "From right");
      await stats(box, "-1", "-2");
      await click(box, "Two frames");
      await stats(box, "-2", "-2");
      break;
    case 5: {
      await stats(box, "0.00", "0.50", "0.50");
      await change(box, "probability", 0.75);
      await stats(box, "1.00", "0.25", "0.75");
      await click(box, "Run 20 trips");
      const batch = box.locator(".wm-trials span");
      assert.equal(await batch.count(), 20);
      const first = await batch.allTextContents();
      const hits = await box.locator(".caught").count();
      assert.equal(hits, first.filter((v) => v === "R").length);
      await click(box, "Left");
      assert.deepEqual(await batch.allTextContents(), first);
      assert.equal(await box.locator(".caught").count(), 20 - hits);
      await click(box, "Right");
      await change(box, "probability", 1);
      await click(box, "Run 20 trips");
      assert.equal(await box.locator(".caught").count(), 20);
      break;
    }
    case 6:
      await stats(box, "0.000", "3.000");
      await click(box, "Bench data");
      await stats(box, "3.000", "3.000");
      await change(box, "cap", 2);
      await stats(box, "0.333", "0.333");
      await change(box, "cap", 1);
      await stats(box, "1.667", "1.667");
      break;
    case 7:
      await stats(box, "0.2500", "RR", "1");
      await change(box, "Probability", 0.9);
      await stats(box, "0.8100", "RR", "1");
      await click(box, "−2");
      await stats(box, "0.0100", "LL", "1");
      await click(box, "Reset");
      await click(box, "Train 20 steps");
      assert.match(await box.locator(".wm-reading").textContent(), /20 updates/);
      assert.match(await box.locator(".wm-reading").textContent(), /0\.934/);
      await click(box, "−2");
      assert.match(await box.locator(".wm-reading").textContent(), /0\.0011/);
      const p = box.getByRole("slider");
      const before = Number(await p.inputValue());
      await click(box, "Train 1 step");
      assert(Number(await p.inputValue()) < before);
      await click(box, "Reset");
      await click(box, "−2");
      await click(box, "Train 1 step");
      assert(Math.abs(Number(await p.inputValue()) - 1 / (1 + Math.exp(0.25))) < 1e-6);
      break;
    case 8:
      await stats(box, "Left", "Right", "Right");
      await click(box, "Inspection");
      await stats(box, "Left", "Right", "Left");
      await change(box, "brightness", 1);
      await stats(box, "Tie", "Right", "Left");
      await change(box, "brightness", 0.5);
      await stats(box, "Right", "Right", "Left");
      break;
    case 9: {
      for (const row of [2, 5]) {
        await page.evaluate((door) => {
          Math.random = () => (door === 2 ? 0.1 : 0.9);
        }, row);
        await click(box, "Show cue");
        assert.match(await box.innerText(), new RegExp("Opening in row " + row));
        await click(box, "Hide cue");
        assert.doesNotMatch(await box.innerText(), /row [25]/i);
        for (const letter of row === 2 ? "URDD" : "DDRU")
          await click(box, { U: "Up", D: "Down", R: "Right" }[letter]);
        assert.match(await box.innerText(), /Delivered/);
        await click(box, "New trial");
      }
      await click(box, "Show cue");
      await click(box, "Hide cue");
      for (let n = 0; n < 4; n++) await click(box, "Up");
      assert.match(await box.innerText(), /First different move · 1/);
      await click(box, "Retry row");
      assert.match(await box.innerText(), /Opening in row 5/);
      await click(box, "Compare routes");
      await click(box, "5");
      assert.match(await box.innerText(), /disagreement on move 2/);
      await click(box, "Lower");
      assert.match(await box.innerText(), /positions agree/);
      const memory = page.locator("#wm-retention");
      await stats(memory, "-0.9439", "0.9439", "100%");
      await click(memory, "Initial");
      await stats(memory, "-0.0033", "0.0033", "100%");
      await click(memory, "Round to 0.01");
      await stats(memory, "0.0000", "0.0000", "50%");
      await click(memory, "Fitted");
      await stats(memory, "-0.9400", "0.9400", "100%");
      await click(memory, "Erased");
      const noise = page.locator("#wm-noise");
      await stats(noise, "80%", "20%", "50%");
      await change(noise, "reliability", 0.5);
      await stats(noise, "50%", "50%", "50%");
      await change(noise, "reliability", 0);
      await stats(noise, "0%", "100%", "50%");
      await stats(memory, "0.0000", "0.0000", "50%");
    }
  }
}

async function test(browser, i) {
  const page = await browser.newPage();
  page.setDefaultTimeout(8000);
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  const response = await page.goto(new URL(pages[i] + ".html", base).href);
  assert(response.ok(), pages[i]);
  const widgets = page.locator(".widget-container");
  await widgets.first().waitFor();
  assert.equal(await widgets.count(), i === 9 ? 3 : i === 1 ? 2 : 1);
  const links = await page.locator("main a[href]").evaluateAll((els) => els.map((a) => a.href));
  if (!i)
    for (const slug of pages.slice(1))
      assert(links.includes(new URL(slug + ".html", base).href), slug);
  else assert(links.some((href) => href === base.href || href === base.href + "index.html"));
  assert(
    await page
      .locator("main img")
      .evaluateAll((els) => els.length > 0 && els.every((img) => img.naturalWidth > 0)),
  );
  await page.evaluate(() => window.MathJax.startup.promise);
  assert.equal(
    await page.locator("main .math mjx-container").count(),
    await page.locator("main .math").count(),
  );
  assert.equal(await page.locator("mjx-merror").count(), 0);
  if (i) {
    const code = page.locator("main details.code-fold");
    assert.equal(await code.count(), [0, 3, 2, 2, 3, 3, 3, 2, 2, 5][i], pages[i]);
    assert.equal(
      await code
        .locator("summary")
        .first()
        .innerText()
        .then((t) => t.trim() === "Code"),
      false,
    );
    const summary = code.first().locator("summary");
    await summary.click();
    assert(await code.first().locator("pre").isVisible());
    await summary.click();
  }
  await checkControls(page, i);
  for (const dark of [false, true]) {
    if (dark)
      await page
        .locator(".quarto-color-scheme-toggle")
        .first()
        .evaluate((b) => b.click());
    for (const [width, height] of [[1280, 720], [1440, 900], [1920, 1080]]) {
      await page.setViewportSize({ width, height });
      assert(
        await widgets.evaluateAll((els) => els.every((el) => el.scrollWidth <= el.clientWidth + 1)),
        [pages[i], width, "widget"],
      );
      assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), [
        pages[i],
        width,
        "page",
      ]);
    }
  }
  assert.deepEqual(errors, []);
  await page.close();
  console.log("Passed", pages[i]);
}

(async () => {
  const browser = await chromium.launch();
  try {
    for (let i = 0; i < pages.length; i++) await test(browser, i);
  } finally {
    await browser.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
