// Run against the static site after make render. See ENVIRONMENTS.md.
const assert = require("node:assert/strict");
const { chromium } = require("playwright");

const base = process.argv[2] || "http://localhost:8000/";
const pages = ["part-1-intuition", "part-2-jepa-from-scratch",
               "part-3-collapse-and-vjepa", "part-4-two-rooms"];
const button = (box, name) => box.getByRole("button", { name, exact: true });
const stats = box => box.locator(".widget-stat-value").allTextContents();

function slide(box, name, value) {
  return box.getByRole("slider", { name }).evaluate((input, v) => {
    input.value = v;
    input.dispatchEvent(new Event("input", { bubbles: true }));
  }, value);
}

async function intuition([pixels, scans]) {
  await slide(pixels, "Background noise", 0);
  await slide(pixels, "Masking ratio", 0);
  assert.deepEqual(await stats(pixels), ["1", "6 px", "1.00"]);
  await slide(pixels, "Masking ratio", 10);
  assert.deepEqual(await stats(pixels), ["10", "6 px", "0.50"]);
  assert.deepEqual(await stats(scans), ["(4, 8, 15)", "(4, 8, 15)"]);
  await slide(scans, "Ink cutoff", 6);
  assert.deepEqual(await stats(scans), ["(6, 8, 22)", "(4, 8, 19)"]);
}

async function images([ema, mask, neighbours]) {
  for (const tau of [0, 0.9, 0.999]) {
    await slide(ema, "Momentum", tau);
    const [a, b] = await ema.locator("polyline").evaluateAll(lines =>
      lines.map(line => line.getAttribute("points")));
    assert.equal(a === b, tau === 0);
  }
  const errors = await mask.evaluate(() => window.WK.data("jepa-patchErrors"));
  for (let d = 0; d < 10; d++) {
    await slide(mask, "Test digit", d);
    for (let k = 0; k < 9; k++) {
      await slide(mask, "Block position", k + 1);
      const mean = errors[k][d].reduce((a, b) => a + b, 0) / 4;
      assert.equal((await stats(mask))[1], mean.toFixed(3));
    }
  }
  for (const [mode, count] of [["JEPA only", 14], ["Pixels only", 26]]) {
    await button(neighbours, mode).click();
    const index = neighbours.getByRole("slider");
    assert.equal(await index.getAttribute("max"), String(count));
    for (let n = 1; n <= count; n++) {
      await slide(neighbours, "Example", n);
      const [label, raw, model] = await neighbours.locator("svg + strong").allTextContents();
      assert.equal(raw === label, mode === "Pixels only");
      assert.equal(model === label, mode === "JEPA only");
    }
  }
}

async function video([collapse, motion, strokes]) {
  for (const stop of ["OFF", "ON"]) {
    for (const ema of ["OFF", "ON"]) {
      await button(collapse.getByRole("group", { name: "Stop-Gradient" }), stop).click();
      await button(collapse.getByRole("group", { name: "EMA" }), ema).click();
      const [variance, loss] = (await stats(collapse)).map(Number);
      if (stop === "ON") assert(variance > 0.5);
      if (stop === "OFF" && ema === "OFF") assert(variance < 1e-6 && loss < 1e-6);
    }
  }
  await button(motion, "16 × 16").click();
  await slide(motion, "First frame", 7);
  assert.match(await motion.innerText(), /Target 7/);
  assert.equal(await motion.locator("svg").first().getAttribute("viewBox"), "0 0 16 16");
  const trials = await strokes.evaluate(() => window.WK.data("jepa-penTrials"));
  assert.equal(trials.length, 32);
  for (const [i, trial] of trials.entries()) {
    await slide(strokes, "Test stroke", i + 1);
    await button(strokes, trial[4] ? "B → A" : "A → B").click();
    assert.match(await strokes.innerText(), /Correct\./);
  }
}

async function rooms([world]) {
  async function run() {
    await button(world, "Run plan").click();
    await button(world, "Run plan").waitFor({ timeout: 8000 });
  }
  await run();
  assert.deepEqual(await stats(world), ["2", "0", "Row 2"]);
  await slide(world, "Look ahead", 12);
  await run();
  assert.match(await world.innerText(), /Goal reached in 11 moves/);
  await button(world, "Reset").click();
  await slide(world, "Look ahead", 12);
  await slide(world, "Actual opening", 5);
  await run();
  assert.match(await world.innerText(), /Prediction missed/);
  await button(world, "Learn layout").click();
  await run();
  assert.match(await world.innerText(), /Goal reached/);
}

async function check(browser, i) {
  const page = await browser.newPage();
  const errors = [];
  page.on("pageerror", error => errors.push(error.message));
  const response = await page.goto(new URL("posts/jepa-series/" + pages[i] + ".html", base).href);
  assert(response.ok());
  const widgets = page.locator(".widget-container");
  const count = [2, 3, 3, 1][i];
  await widgets.nth(count - 1).waitFor();
  await page.evaluate(() => window.MathJax.startup.promise);
  assert.equal(await page.locator("main .math mjx-container").count(),
               await page.locator("main .math").count());
  assert.equal(await page.locator("mjx-merror, .observablehq--error").count(), 0);
  await [intuition, images, video, rooms][i](await widgets.all());
  await page.locator(".quarto-color-scheme-toggle").first().evaluate(b => b.click());
  for (const width of [375, 320]) {
    await page.setViewportSize({ width, height: 900 });
    assert(await widgets.evaluateAll(list => list.every(w => w.scrollWidth <= w.clientWidth + 1)));
    assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
  }
  assert.deepEqual(errors, []);
  await page.close();
  console.log("Passed", pages[i]);
}

(async () => {
  const browser = await chromium.launch();
  try {
    for (let i = 0; i < pages.length; i++) await check(browser, i);
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
