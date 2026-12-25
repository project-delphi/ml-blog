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
  switch (i) {
    case 0:
      await stats(box, "(5, 4)", "(5, 4)");
      await click(box.getByRole("group", { name: "Actual opening" }), "5");
      await change(box, "Moves", 1);
      await stats(box, "(4, 2)", "(4, 2)");
      await change(box, "Moves", 2);
      await stats(box, "(5, 2)", "(4, 2)");
      await change(box, "Moves", 4);
      await stats(box, "(5, 4)", "(4, 4)");
      await click(box.getByRole("group", { name: "Sign" }), "5");
      await stats(box, "(5, 4)", "(5, 4)");
      break;
    case 1:
      await stats(box, "(5, 4)", "(4, 4)");
      await click(box, "Lower");
      await change(box, "Moves", 3);
      await stats(box, "(4, 5)", "(5, 5)");
      await change(box, "Moves", 4);
      await stats(box, "(4, 4)", "(5, 4)");
      break;
    case 2:
      await stats(box, "15.94", "10.00", "5.94");
      await change(box, "multiplier", 0.9);
      await stats(box, "6.51", "10.00", "-3.49");
      await change(box, "multiplier", 1);
      await stats(box, "10.00", "10.00", "0.00");
      break;
    case 3:
      await stats(box, "0.45", "0.005", "0.005");
      await click(box, "−2");
      await stats(box, "-0.35", "0.045", "1.445");
      break;
    case 4:
      await stats(box, "0", "0");
      await click(box, "One frame");
      await stats(box, "-1", "0");
      await click(box, "From right");
      await stats(box, "-1", "-2");
      await click(box, "Two frames");
      await stats(box, "-2", "-2");
      break;
    case 5:
      await stats(box, "0.00", "0.50", "0.50");
      await change(box, "probability", 0.75);
      await stats(box, "1.00", "0.25", "0.75");
      break;
    case 6:
      await stats(box, "0.000", "3.000");
      await change(box, "cap", 2);
      await stats(box, "0.333", "0.333");
      await change(box, "cap", 1);
      await stats(box, "1.667", "1.667");
      break;
    case 7:
      await stats(box, "0.25", "RR", "1");
      await change(box, "Probability", 0.9);
      await stats(box, "0.81", "RR", "1");
      await click(box, "−2");
      await stats(box, "0.01", "LL", "1");
      break;
    case 8:
      await stats(box, "Left", "Right", "Right");
      await click(box, "Inspection");
      await stats(box, "Left", "Right", "Left");
      await change(box, "brightness", 1);
      await stats(box, "Tie", "Right", "Left");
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
      await click(box, "Compare routes");
      await click(box, "5");
      assert.match(await box.innerText(), /disagreement on move 2/);
      await click(box, "Lower");
      assert.match(await box.innerText(), /positions agree/);
      const memory = page.locator("#wm-retention");
      await stats(memory, "-0.9439", "0.9439", "100%");
      await click(memory, "Initial");
      await stats(memory, "-0.0033", "0.0033", "100%");
      await click(memory, "Erased");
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
  assert.equal(await widgets.count(), i === 9 ? 2 : 1);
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
  await checkControls(page, i);
  for (const dark of [false, true]) {
    if (dark)
      await page
        .locator(".quarto-color-scheme-toggle")
        .first()
        .evaluate((b) => b.click());
    for (const width of [1200, 375, 320]) {
      await page.setViewportSize({ width, height: 900 });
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
