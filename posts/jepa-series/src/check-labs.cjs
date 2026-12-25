// Run against the static site after make render. See ENVIRONMENTS.md.
const assert = require("node:assert/strict");
const { chromium } = require("playwright");

const base = process.argv[2] || "http://localhost:8000/";
const pages = ["index", "part-1-intuition", "part-1a-linear-jepa", "part-1b-neural-network",
               "part-2-jepa-from-scratch", "part-2b-regularization",
               "part-3-collapse-and-vjepa", "part-4-two-rooms", "part-5-limits"];
const button = (box, name) => box.getByRole("button", { name, exact: true });
const stats = box => box.locator(".widget-stat-value").allTextContents();

function slide(box, name, value) {
  return box.getByRole("slider", { name }).evaluate((input, v) => {
    input.value = v;
    input.dispatchEvent(new Event("input", { bubbles: true }));
  }, value);
}

async function guide([pictures, loss]) {
  assert.deepEqual(await stats(pictures), ["1.41", "2.00"]);
  await slide(pictures, "Position weight", 0);
  assert.deepEqual(await stats(pictures), ["1.41", "0.00"]);
  await button(pictures, "Centre / dark").click();
  assert.deepEqual(await stats(pictures), ["1.00", "1.00"]);
  await button(pictures, "Centre / split").click();
  for (const a of [0, 0.5, 1]) {
    await slide(pictures, "Position weight", a);
    assert.deepEqual(await stats(pictures), ["1.22", "0.00"]);
  }
  for (const [x, y, squared, absolute] of [[3, 1, 5, 3], [3, 0, 4, 2],
    [2, 1, 2, 2], [1, 0, 0, 0], [0.5, -1, 1.25, 1.5]]) {
    await slide(loss, "first coordinate", x);
    await slide(loss, "second coordinate", y);
    for (const [model, value] of [["I-JEPA", squared], ["V-JEPA", absolute],
      ["V-JEPA 2", absolute], ["2-AC", 3 * absolute]]) {
      await button(loss, model).click();
      assert.deepEqual(await stats(loss), [`(${x-1}, ${y})`, String(value), String(squared/2)]);
    }
  }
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

async function linear([units, rotation]) {
  for (const [s, winner] of [[1, "u"], [1.8, "Tie"], [2, "v"]]) {
    await slide(units, "Second sensor scale", s);
    assert.deepEqual(await stats(units), ["u", winner]);
  }
  for (const angle of [0, 15, 45, 90]) {
    await slide(rotation, "Rotation", angle);
    const moment = Math.cos(2 * angle * Math.PI/180)**2;
    assert.deepEqual(await stats(rotation), ["0.000", moment.toFixed(3)]);
  }
}

async function network([net]) {
  assert.deepEqual(await stats(net), ["1.000", "0.195"]);
  assert.match(await net.innerText(), /guess = \(0.5, 1.625\)/);
  await button(net, "0 1").click();
  assert.equal((await stats(net))[0], "0.500");
  await button(net, "1 0").click();
  assert.deepEqual(await stats(net), ["0.000", "0.000"]);
  await button(net, "1 1").click();
  await slide(net, "Step size", 0);
  assert.deepEqual(await stats(net), ["1.000", "1.000"]);
  await slide(net, "Step size", 1.5);
  assert(Number((await stats(net))[1]) > 1);
}

async function distribution([lab]) {
  assert.deepEqual(await stats(lab), ["0.030", "0.100", "0.000", "0.030"]);
  await slide(lab, "Scale s", 0);
  assert.equal((await stats(lab))[3], "0.000");
  assert.match(await lab.innerText(), /1 distinct vector/);
  await slide(lab, "Spread weight", 1);
  assert.equal((await stats(lab))[3], "1.000");
  await slide(lab, "Scale s", 1);
  assert.equal((await stats(lab))[3], "0.130");
  await slide(lab, "Copy amount", 1);
  assert.match(await lab.innerText(), /2 distinct vectors/);
  await slide(lab, "Redundancy weight", 1);
  assert.equal((await stats(lab))[3], "0.835");
  await slide(lab, "Copy amount", 0);
  assert.match(await lab.innerText(), /4 distinct vectors/);
  assert.equal((await stats(lab))[3], "0.130");
}

async function images([ema, mask, neighbours]) {
  for (const tau of [0, 0.9, 0.999]) {
    await slide(ema, "Momentum", tau);
    const [a, b] = await ema.locator("polyline").evaluateAll(lines =>
      lines.map(line => line.getAttribute("points")));
    assert.equal(a === b, tau === 0);
  }
  await mask.locator("details summary").click();
  const errors = await mask.evaluate(() => window.WK.data("jepa-patchErrors"));
  const [guesses, targets] = await mask.evaluate(() => window.WK.data("jepa-patchVectors"));
  for (let n = 0; n < 4; n++) {
    await slide(mask, "Hidden patch", n + 1);
    for (let k = 0; k < 16; k++) {
      await slide(mask, "Feature number", k + 1);
      const squared = (guesses[4][0][n][k] - targets[4][0][n][k]) ** 2;
      assert((await mask.innerText()).includes("≈ " + squared.toFixed(3)));
    }
  }
  for (let d = 0; d < 10; d++) {
    await slide(mask, "Test digit", d);
    for (let k = 0; k < 9; k++) {
      await slide(mask, "Block position", k + 1);
      const mean = errors[k][d].reduce((a, b) => a + b, 0) / 4;
      for (let n = 0; n < 4; n++) {
        const squares = guesses[k][d][n].map((v, i) => (v - targets[k][d][n][i])**2);
        assert(Math.abs(squares.reduce((a, b) => a + b, 0)/16 - errors[k][d][n]) < 1e-5);
      }
      const start = 4 * Math.floor(k / 3) + k % 3;
      assert.deepEqual(await stats(mask), [
        [0, 1, 4, 5].map(n => start + n).join(" · "), mean.toFixed(3)
      ]);
    }
  }
  await mask.locator("details summary").click();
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
  await slide(world, "Look ahead", 4);
  await run();
  assert.deepEqual(await stats(world), ["2", "0", "Row 2"]);
  await slide(world, "Look ahead", 5);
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

async function limits([box]) {
  const fits = await box.evaluate(() => WK.data("jepa-limits-data"));
  assert.equal(fits.length, 18);
  const start = ["0.0633", "0.0663", "1129 / 2000", "1460 / 2000"];
  assert.deepEqual(await stats(box), start);
  const datasets = ["Wine", "Sonar", "Landsat"];
  const masks = ["Block", "Alternating"];
  const tags = ["None", "Separate", "Shared"];
  const plot = box.locator(".widget-body > svg");
  const select = name => button(box, name).click();
  for (const [d, name] of datasets.entries()) {
    await select(name);
    for (const [m, mask] of masks.entries()) {
      await select(mask);
      for (const [t, tag] of tags.entries()) {
        await select(tag);
        const { scores, sample } = fits[6*d + 3*m + t];
        assert.equal(scores.length, 4);
        const n = [178, 208, 2000][d];
        const baseline = [[158, 170], [142, 146], [1460, 1518]][d][m];
        assert.equal(scores[0][1], baseline);
        assert.equal(scores[0][2], [
          143, 143, 62, 147, 146, 62, 98, 95, 103, 115, 115, 103,
          1129, 1128, 366, 720, 717, 366,
        ][6*d + 3*m + t]);
        await select("Label counts");
        for (const [i, row] of scores.entries()) {
          const [size, raw, hit, gain, lost, test, train] = row;
          assert.equal(size, n);
          assert.equal(hit, raw + gain - lost);
          await slide(box, "Coordinates", i+1);
          assert.deepEqual(await stats(box), [
            train.toFixed(4), test.toFixed(4), hit + " / " + n, raw + " / " + n,
          ]);
          const length = await plot.locator("rect").nth(2*i+3).getAttribute("width");
          assert(Math.abs(Number(length)/204 - hit/n) < 1e-6);
        }
        await select("First coordinate");
        assert.equal(await plot.locator("circle").count(), [36, 42, 60][d]);
        assert.equal(await box.locator(".limits-key span").count(), [3, 2, 6][d]);
        assert(sample.every(([x, y]) => x === y) === (tag === "Shared"));
        if (tag === "Shared") assert.deepEqual(scores[0].slice(5), [0, 0]);
      }
    }
  }
  assert.equal(fits[0].scores[1][2], 167);
  assert.equal(fits[3].scores[3][2], 166);
  assert.equal(fits[12].scores[3][2], 1107);
  await button(box, "Reset").press("Enter");
  assert.deepEqual(await stats(box), start);
  assert.equal(await plot.locator("rect").count(), 10);
}

// Verify every explanation and replay both cases against the live readouts.
// These checks run last because a replay deliberately changes the controls.
async function compareCases(page, i) {
  const box = page.locator(".jp-experiment");
  assert.equal(await box.count(), 1);
  const groups = box.locator(".jp-check [role=group]");
  const answers = groups.first().getByRole("button");
  const presets = groups.last().getByRole("button");
  const correct = ["Centre and dark", "Width and area", "Regression only",
    "Only the teacher’s answer", "It falls", "Redundancy", "Both approach zero",
    "5 moves", "No"][i];
  assert.equal(await answers.count(), 3);
  assert(await groups.last().isHidden());
  const replies = new Set();
  for (const answer of await answers.all()) {
    await answer.press("Enter");
    assert.equal(await answer.getAttribute("aria-pressed"), "true");
    const reply = await box.locator(".jp-check [role=status]").innerText();
    assert.equal(reply.startsWith("Correct."), await answer.innerText() === correct);
    replies.add(reply);
  }
  assert.equal(replies.size, 3);
  assert.equal(await presets.count(), 2);
  for (const n of [0, 1]) {
    await presets.nth(n).click();
    assert.equal(await presets.nth(n).getAttribute("aria-pressed"), "true");
    const values = await stats(box);
    if (i === 6) {
      assert(n ? Number(values[0]) < 1e-6 : Number(values[0]) > 0.5);
    } else {
      const [tile, before, after] = [
        [1, "0.00", "1.00"], [0, "(4, 8, 15)", "(6, 8, 22)"],
        [1, "u", "v"], [0, "1.000", "0.500"], [1, "0.619", "0.275"],
        [3, "0.130", "0.835"], null, [1, "0", "5"],
        [2, "1129 / 2000", "720 / 2000"],
      ][i];
      assert.equal(values[tile], n ? after : before, pages[i]);
    }
  }
  const slider = box.getByRole("slider").first();
  await slider.press(await slider.inputValue() === await slider.getAttribute("min") ? "End" : "Home");
  assert.equal(await groups.last().locator('[aria-pressed="true"]').count(), 0);
}

async function check(browser, i) {
  const page = await browser.newPage();
  const errors = [];
  page.on("pageerror", error => errors.push(error.message));
  const series = new URL("posts/jepa-series/", base);
  const response = await page.goto(new URL(i ? pages[i] + ".html" : "", series).href);
  assert(response.ok());
  const links = await page.locator("main a[href]").evaluateAll(list => list.map(a => a.href));
  if (i === 0) {
    for (const name of pages.slice(1)) assert(links.includes(new URL(name + ".html", series).href));
  } else {
    assert(links.some(url => url === series.href || url === series.href + "index.html"));
  }
  if (pages[i] === "part-5-limits") {
    const archive = new URL("limits.npz", series).href;
    assert(links.includes(archive));
    assert((await page.request.head(archive)).ok());
    const answers = page.locator("main .callout-tip");
    assert.equal(await answers.count(), 3);
    for (const answer of await answers.all()) {
      await answer.locator(".callout-header").click();
      await answer.locator(".callout-body").waitFor({ state: "visible", timeout: 2500 });
    }
  }
  for (const pane of await page.locator("main .callout-note").all()) {
    const contents = pane.locator(".callout-body").first();
    assert(await contents.isHidden());
    const heading = pane.locator(".callout-header").first();
    await heading.click();
    await contents.waitFor({state: "visible", timeout: 2500});
    await pane.locator(".collapse.show").first().waitFor({timeout: 2500});
    await heading.click();
    await contents.waitFor({state: "hidden", timeout: 2500});
  }
  const widgets = page.locator(".widget-container");
  const count = [2, 2, 2, 1, 3, 1, 3, 1, 1][i];
  await widgets.nth(count - 1).waitFor();
  assert.equal(await widgets.count(), count);
  await page.evaluate(() => window.MathJax.startup.promise);
  assert.equal(await page.locator("main .math mjx-container").count(),
               await page.locator("main .math").count());
  assert.equal(await page.locator("mjx-merror, .observablehq--error").count(), 0);
  await [guide, intuition, linear, network, images, distribution, video, rooms, limits][i](await widgets.all());
  for (const switchTheme of [false, true]) {
    if (switchTheme) await page.locator(".quarto-color-scheme-toggle").first().evaluate(b => b.click());
    for (const [width, height] of [[1280, 720], [1440, 900], [1920, 1080]]) {
      await page.setViewportSize({ width, height });
      assert(await widgets.evaluateAll(list => list.every(w => w.scrollWidth <= w.clientWidth + 1)));
      assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
      if (pages[i] === "part-5-limits") {
        const controls = await widgets.locator(".widget-controls").boundingBox();
        const chart = await widgets.locator(".widget-body > svg").boundingBox();
        const scores = await widgets.locator(".widget-stats").boundingBox();
        assert(controls.x + controls.width <= chart.x);
        assert(scores.y + scores.height - controls.y <= height - 80);
      }
      if (i === 0) {
        const rows = page.locator(".jepa-models tbody tr");
        assert.equal(await rows.count(), 4);
        assert.equal(await rows.first().evaluate(row => getComputedStyle(row).display),
                     "table-row");
      }
    }
  }
  await compareCases(page, i);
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
