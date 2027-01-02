// Drive one rendered page in headless Chrome and report what a reader would see.
//
//   node browse.mjs <url> [--dark] [--width 1280] [--shots <folder>] [--page]
//                   [--random 200] [--steps <file.json>] [--port 9533]
//                   [--profile <folder>]
//
// --shots saves a picture of the first widget, and with --page of the whole article.
//
// No packages: Chrome's debugging protocol over Node's own WebSocket. The script
// prints one JSON object: the page's headings (so a page from another session shows
// at once), console errors, failed requests, each widget's tiles, the answers to the
// steps, and the faults that random presses turned up. It exits 1 if there is any
// error or fault.
//
// A step is one of
//   {"click": "<selector>"}            press a button
//   {"set": "<selector>", "value": 5}  move a slider or a menu
//   {"read": "<selector>"}             text of every match
//   {"eval": "<expression>"}           any expression, its value in the report
//   {"shot": "<name>", "of": "<selector>"}   a picture of one element

import {spawn} from "node:child_process";
import {mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync} from "node:fs";
import {tmpdir} from "node:os";
import {join} from "node:path";

const args = process.argv.slice(2);
const url = args[0];
const flag = (name, fallback) => {
  const at = args.indexOf(`--${name}`);
  return at < 0 ? fallback : args[at + 1];
};
const has = (name) => args.includes(`--${name}`);
const port = +flag("port", 9533);
const width = +flag("width", 1280);
const shots = flag("shots", null);
const random = +flag("random", 0);
const steps = flag("steps", null) ? JSON.parse(readFileSync(flag("steps"), "utf8")) : [];
const profile = flag("profile", null) ?? mkdtempSync(join(tmpdir(), "tsm-chrome-"));
const CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";

if (!url) {
  console.error("usage: node browse.mjs <url> [--dark] [--shots dir] [--random n] [--steps file]");
  process.exit(2);
}

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

const chrome = spawn(
  CHROME,
  [
    "--headless=new",
    `--remote-debugging-port=${port}`,
    `--user-data-dir=${profile}`,
    "--no-first-run",
    "--no-default-browser-check",
    "--hide-scrollbars",
    `--window-size=${width},900`,
    "about:blank",
  ],
  {stdio: "ignore"},
);

function stop(code) {
  chrome.kill("SIGKILL");
  if (!flag("profile", null)) rmSync(profile, {recursive: true, force: true});
  process.exit(code);
}

async function connect() {
  for (let attempt = 0; attempt < 80; attempt++) {
    try {
      const pages = await (await fetch(`http://127.0.0.1:${port}/json`)).json();
      const page = pages.find((p) => p.type === "page");
      if (page) return page.webSocketDebuggerUrl;
    } catch {
      // Chrome is not listening yet
    }
    await sleep(150);
  }
  throw new Error("Chrome did not start");
}

// A failure before the report begins still has to take Chrome and its profile down.
const socketUrl = await connect().catch((error) => {
  console.error(error.message);
  stop(2);
});
const socket = new WebSocket(socketUrl);
const waiting = new Map();
const report = {url, headings: [], errors: [], failed: [], tiles: {}, steps: [], faults: []};
let nextId = 1;
// Attach the handlers in the same tick as the socket is made: an event is lost otherwise.
const opened = new Promise((resolve, reject) => {
  socket.onopen = resolve;
  socket.onerror = reject;
});
socket.onmessage = (event) => {
  const message = JSON.parse(event.data);
  if (message.id && waiting.has(message.id)) {
    const {resolve, reject} = waiting.get(message.id);
    waiting.delete(message.id);
    message.error ? reject(new Error(message.error.message)) : resolve(message.result);
    return;
  }
  if (message.method === "Runtime.exceptionThrown") {
    const detail = message.params.exceptionDetails;
    report.errors.push(detail.exception?.description ?? detail.text);
  } else if (message.method === "Runtime.consoleAPICalled" && message.params.type === "error") {
    report.errors.push(message.params.args.map((a) => a.value ?? a.description ?? "").join(" "));
  } else if (message.method === "Log.entryAdded" && message.params.entry.level === "error") {
    report.errors.push(`${message.params.entry.text} ${message.params.entry.url ?? ""}`.trim());
  } else if (message.method === "Network.loadingFailed" && !message.params.canceled) {
    report.failed.push(`${message.params.errorText} ${requests.get(message.params.requestId) ?? ""}`.trim());
  } else if (message.method === "Network.requestWillBeSent") {
    requests.set(message.params.requestId, message.params.request.url);
  } else if (message.method === "Network.responseReceived" && message.params.response.status >= 400) {
    report.failed.push(`${message.params.response.status} ${message.params.response.url}`);
  }
};
const requests = new Map();
await opened.catch(() => {
  console.error("no connection to Chrome's debugging port");
  stop(2);
});

function send(method, params = {}) {
  const id = nextId++;
  socket.send(JSON.stringify({id, method, params}));
  return new Promise((resolve, reject) => waiting.set(id, {resolve, reject}));
}

async function evaluate(expression) {
  const result = await send("Runtime.evaluate", {expression, returnByValue: true, awaitPromise: true});
  if (result.exceptionDetails) {
    throw new Error(result.exceptionDetails.exception?.description ?? result.exceptionDetails.text);
  }
  return result.result.value;
}

async function shot(name, selector) {
  if (!shots) return;
  mkdirSync(shots, {recursive: true});
  const box = await evaluate(`(() => {
    const node = document.querySelector(${JSON.stringify(selector)});
    if (!node) return null;
    node.scrollIntoView({block: "start"});
    const r = node.getBoundingClientRect();
    return {x: r.x + window.scrollX, y: r.y + window.scrollY, width: r.width, height: r.height};
  })()`);
  if (!box) {
    report.faults.push(`no element for the picture ${name}: ${selector}`);
    return;
  }
  await sleep(250);
  const picture = await send("Page.captureScreenshot", {
    format: "png",
    clip: {...box, scale: 1},
    captureBeyondViewport: true,
  });
  writeFileSync(join(shots, `${name}.png`), Buffer.from(picture.data, "base64"));
}

// What the random presses look for, run inside the page after every press.
const AUDIT = `(() => {
  const faults = [];
  for (const widget of document.querySelectorAll(".tsm-widget")) {
    const name = [...widget.classList].find((c) => c.startsWith("tsm-") && c !== "tsm-widget" && c !== "tsm-wide") ?? "widget";
    const text = widget.innerText;
    const bad = text.match(/NaN|undefined|Infinity|\\[object/);
    if (bad) faults.push(name + ": the text shows " + bad[0]);
    for (const svg of widget.querySelectorAll("svg")) {
      const frame = svg.getBoundingClientRect();
      if (frame.width === 0) continue;
      const labels = [...svg.querySelectorAll("text")].filter((t) => t.textContent.trim() && t.getBoundingClientRect().width > 0);
      const boxes = labels.map((t) => ({t: t.textContent.trim(), r: t.getBoundingClientRect(), axis: t.closest("[aria-label$='axis tick label']") !== null}));
      for (const {t, r} of boxes) {
        if (r.right > frame.right + 14 || r.left < frame.left - 14) faults.push(name + ": the label '" + t + "' leaves its chart");
      }
      for (let i = 0; i < boxes.length; i++) {
        for (let j = i + 1; j < boxes.length; j++) {
          const a = boxes[i].r, b = boxes[j].r;
          const overlapX = Math.min(a.right, b.right) - Math.max(a.left, b.left);
          const overlapY = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
          if (overlapX > 2 && overlapY > 3) faults.push(name + ": '" + boxes[i].t + "' is printed over '" + boxes[j].t + "'");
        }
      }
    }
  }
  return [...new Set(faults)];
})()`;

// One random press: a toggle button, a slider position or a menu entry.
const PRESS = `((seed) => {
  let s = seed;
  const next = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
  const controls = [...document.querySelectorAll(".tsm-widget button, .tsm-widget input[type=range], .tsm-widget select, .tsm-widget input[type=checkbox]")]
    .filter((node) => !node.disabled && node.getBoundingClientRect().width > 0);
  if (!controls.length) return "no controls";
  const node = controls[Math.floor(next() * controls.length)];
  if (node.tagName === "BUTTON") { node.click(); return "click " + node.textContent.trim(); }
  if (node.tagName === "SELECT") {
    node.selectedIndex = Math.floor(next() * node.options.length);
    node.dispatchEvent(new Event("change", {bubbles: true}));
    return "choose " + node.value;
  }
  if (node.type === "checkbox") { node.click(); return "tick " + (node.getAttribute("aria-label") ?? ""); }
  const min = +node.min, max = +node.max, step = +node.step || 1;
  const edge = next();
  const value = edge < 0.12 ? min : edge > 0.88 ? max : min + Math.round((next() * (max - min)) / step) * step;
  node.value = value;
  node.dispatchEvent(new Event("input", {bubbles: true}));
  return "set " + (node.getAttribute("aria-label") ?? "") + " to " + node.value;
})`;

try {
  await send("Runtime.enable");
  await send("Log.enable");
  await send("Network.enable");
  await send("Page.enable");
  await send("Emulation.setDeviceMetricsOverride", {width, height: 900, deviceScaleFactor: 1, mobile: false});
  await send("Page.navigate", {url});
  for (let i = 0; i < 100; i++) {
    if ((await evaluate("document.readyState")) === "complete" && (await evaluate("location.href")) !== "about:blank") break;
    await sleep(100);
  }
  if (has("dark")) {
    await evaluate("window.quartoToggleColorScheme && window.quartoToggleColorScheme()");
    await sleep(300);
  }
  // Every OJS widget has drawn once its box holds a chart or a table.
  const expected = await evaluate(`document.querySelectorAll("[id^='ojs-cell']").length`);
  for (let i = 0; i < 150; i++) {
    const drawn = await evaluate(`document.querySelectorAll(".tsm-widget svg, .tsm-widget table").length`);
    const failed = await evaluate(`document.querySelectorAll(".observablehq--error").length`);
    if ((drawn > 0 && expected > 0) || failed > 0) break;
    await sleep(100);
  }
  await sleep(600);
  report.headings = await evaluate(`[...document.querySelectorAll("h1.title, h2")].map((h) => h.textContent.trim())`);
  report.theme = await evaluate(`document.body.classList.contains("quarto-dark") ? "dark" : "light"`);
  report.widgets = await evaluate(`[...document.querySelectorAll(".tsm-widget")].map((w) => w.className)`);
  report.ojsErrors = await evaluate(`[...document.querySelectorAll(".observablehq--error")].map((e) => e.textContent.trim().slice(0, 300))`);
  report.requireJs = await evaluate(`[...document.scripts].filter((s) => /require(\\.min)?\\.js/.test(s.src)).length`);
  report.images = await evaluate(`[...document.images].map((i) => ({src: i.getAttribute("src"), ok: i.complete && i.naturalWidth > 0, shown: Math.round(i.getBoundingClientRect().width), natural: i.naturalWidth}))`);
  report.overflow = await evaluate(`document.documentElement.scrollWidth - document.documentElement.clientWidth`);
  report.tiles = await evaluate(`Object.fromEntries([...document.querySelectorAll(".tsm-widget")].map((w, i) => [i, [...w.querySelectorAll(".widget-stat")].map((t) => t.innerText.replace(/\\n+/g, " | "))]))`);
  report.faults.push(...(await evaluate(AUDIT)));
  const mark = has("dark") ? "dark" : "light";
  // The guide has no widget: nothing to picture there.
  if (report.widgets.length > 0) await shot(`widget-${mark}`, ".tsm-widget");
  if (has("page")) await shot(`page-${mark}`, "main.content, main");

  for (const step of steps) {
    if (step.click) {
      const found = await evaluate(`(() => { const n = document.querySelector(${JSON.stringify(step.click)}); if (!n) return false; n.click(); return true; })()`);
      if (!found) report.faults.push(`step: nothing to click at ${step.click}`);
    } else if (step.set) {
      const found = await evaluate(`(() => {
        const n = document.querySelector(${JSON.stringify(step.set)});
        if (!n) return false;
        n.value = ${JSON.stringify(step.value)};
        n.dispatchEvent(new Event(n.tagName === "SELECT" ? "change" : "input", {bubbles: true}));
        return true;
      })()`);
      if (!found) report.faults.push(`step: nothing to set at ${step.set}`);
    } else if (step.read) {
      await sleep(80);
      report.steps.push({read: step.read, text: await evaluate(`[...document.querySelectorAll(${JSON.stringify(step.read)})].map((n) => (n.innerText ?? n.textContent ?? "").replace(/\\n+/g, " | "))`)});
    } else if (step.eval) {
      await sleep(80);
      report.steps.push({eval: step.eval, value: await evaluate(step.eval)});
    } else if (step.shot) {
      await sleep(120);
      await shot(`${step.shot}-${mark}`, step.of ?? ".tsm-widget");
    }
  }

  if (random > 0) {
    const opening = await evaluate(`document.querySelector(".tsm-widget")?.innerText ?? ""`);
    const seen = new Set();
    for (let i = 0; i < random; i++) {
      const did = await evaluate(`${PRESS}(${i * 7919 + 17})`);
      await sleep(25);
      for (const fault of await evaluate(AUDIT)) {
        if (!seen.has(fault)) {
          seen.add(fault);
          report.faults.push(`after "${did}": ${fault}`);
        }
      }
    }
    report.random = {presses: random, changed: opening !== (await evaluate(`document.querySelector(".tsm-widget")?.innerText ?? ""`))};
    await shot(`random-${mark}`, ".tsm-widget");
  }
} catch (problem) {
  report.errors.push(String(problem.stack ?? problem));
}

report.errors = [...new Set(report.errors)];
report.failed = [...new Set(report.failed)];
console.log(JSON.stringify(report, null, 1));
const bad = report.errors.length + report.failed.length + report.faults.length + (report.ojsErrors?.length ?? 0);
stop(bad ? 1 : 0);
