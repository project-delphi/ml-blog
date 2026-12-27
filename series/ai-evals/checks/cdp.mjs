// Drive one rendered page in headless Chrome over the DevTools protocol, and audit it.
//   node cdp.mjs <chromeDebugPort> <url> <steps.json> [width] [height] [theme]
// Steps, in order:
//   {wait: ms}
//   {eval: "js", label}            the value is printed; a promise is awaited
//   {click: "css selector", nth}   a real mouse press at the middle of the element
//   {key: "ArrowRight", on: "css"} focus the element, then a real key press
//   {shot: "css selector", file}   a PNG of the element
//   {expect: "js", label}          must return true, or the run fails
//   {button: "Next", in: "css"}    a real mouse press on the button with that text
//   {range: "css", nth, value}     moves a slider, as dragging it does
//   {drag: "css", nth, dx, dy}     presses the element, moves the mouse and lets go
//   {has: "words", in: "css"}      the element's text must match this regular expression
// After the steps the page is audited: console messages, requests that failed, sideways
// overflow of the page, labs that did not mount, unresolved cross-references and citations.
import { readFileSync, writeFileSync } from "node:fs";

const [port, url, stepsFile, width = "1300", height = "1000", theme = "light"] = process.argv.slice(2);
const steps = JSON.parse(readFileSync(stepsFile, "utf8"));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const W = Number(width);
const mobile = W < 600;

let target;
for (let i = 0; i < 60 && !target; i++) {
  try {
    const list = await (await fetch(`http://127.0.0.1:${port}/json`)).json();
    target = list.find((t) => t.type === "page");
  } catch {
    /* chrome is not up yet */
  }
  if (!target) await sleep(200);
}
if (!target) {
  console.error("no page target");
  process.exit(2);
}

const ws = new WebSocket(target.webSocketDebuggerUrl);
let id = 0;
const pending = new Map();
const logs = [];
const failed = [];
const requests = new Map();
ws.onmessage = (ev) => {
  const m = JSON.parse(ev.data);
  if (m.id && pending.has(m.id)) {
    pending.get(m.id)(m);
    pending.delete(m.id);
  }
  if (m.method === "Runtime.exceptionThrown") logs.push("EXCEPTION " + JSON.stringify(m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text));
  if (m.method === "Runtime.consoleAPICalled" && ["error", "warning"].includes(m.params.type)) logs.push(m.params.type.toUpperCase() + " " + m.params.args.map((a) => a.value ?? a.description).join(" "));
  if (m.method === "Log.entryAdded" && m.params.entry.level === "error") logs.push("LOG " + m.params.entry.text + " " + (m.params.entry.url || ""));
  if (m.method === "Network.requestWillBeSent") requests.set(m.params.requestId, m.params.request.url);
  if (m.method === "Network.responseReceived" && m.params.response.status >= 400) failed.push(`${m.params.response.status} ${m.params.response.url}`);
  if (m.method === "Network.loadingFailed" && !m.params.canceled) failed.push(`FAILED ${requests.get(m.params.requestId) || "?"} ${m.params.errorText}`);
};
await new Promise((r) => {
  ws.onopen = r;
});
const send = (method, params = {}) =>
  new Promise((r) => {
    const i = ++id;
    pending.set(i, r);
    ws.send(JSON.stringify({ id: i, method, params }));
  });
const evaluate = async (expression) => {
  const r = await send("Runtime.evaluate", { expression, returnByValue: true, awaitPromise: true, userGesture: true });
  if (r.result?.exceptionDetails) return "THREW " + JSON.stringify(r.result.exceptionDetails.exception?.description || r.result.exceptionDetails.text);
  return r.result?.result?.value;
};

await send("Runtime.enable");
await send("Log.enable");
await send("Network.enable");
await send("Page.enable");
await send("Emulation.setDeviceMetricsOverride", { width: W, height: Number(height), deviceScaleFactor: 1, mobile });
if (mobile) await send("Emulation.setTouchEmulationEnabled", { enabled: true });
await send("Page.navigate", { url });
for (let i = 0; i < 100; i++) {
  const v = await evaluate("document.readyState");
  if (v === "complete" && i > 2) break;
  await sleep(200);
}
await sleep(800);
if (theme === "dark") {
  await evaluate("(() => { if (!document.body.classList.contains('quarto-dark')) window.quartoToggleColorScheme(); })()");
  await sleep(400);
}

let bad = 0;
// Bring the element to the middle of the window, wait for the page to settle, then measure.
const pick = (sel, nth) => `[...document.querySelectorAll(${JSON.stringify(sel)})][${nth}]`;
const box = async (sel, nth = 0) => {
  const there = await evaluate(`(() => { const e = ${pick(sel, nth)}; if (!e) return false; e.scrollIntoView({block: "center", behavior: "instant"}); return true; })()`);
  if (!there) return null;
  await sleep(150);
  return evaluate(`(() => { const b = ${pick(sel, nth)}.getBoundingClientRect(); return {x: b.left, y: b.top, w: b.width, h: b.height, sx: scrollX, sy: scrollY}; })()`);
};

for (const s of steps) {
  if (s.wait) {
    await sleep(s.wait);
    continue;
  }
  if (s.eval) {
    const v = await evaluate(s.eval);
    console.log((s.label || "eval") + ": " + (typeof v === "string" ? v : JSON.stringify(v)));
    if (typeof v === "string" && v.startsWith("THREW")) bad++;
  }
  if (s.expect) {
    const v = await evaluate(s.expect);
    if (v !== true) bad++;
    console.log((v === true ? "ok   " : "FAIL ") + (s.label || s.expect) + (v === true ? "" : " -> " + JSON.stringify(v)));
  }
  if (s.button) {
    // mark the button, so that the press goes through the same path as a click step
    await evaluate(`(() => { document.querySelectorAll("[data-pressme]").forEach((e) => e.removeAttribute("data-pressme"));
      const b = [...document.querySelectorAll(${JSON.stringify((s.in || "body") + " button")})].filter((e) => e.textContent.trim().replace(/\u2019/g, "'") === ${JSON.stringify(s.button)} && !e.disabled)[${s.nth || 0}];
      if (b) b.setAttribute("data-pressme", "1"); })()`);
    s.click = "[data-pressme]";
    s.name = s.button;
    s.nth = 0;
  }
  if (s.range) {
    const v = await evaluate(`(() => { const e = ${pick(s.range, s.nth || 0)}; if (!e) return "no slider"; e.value = ${s.value}; e.dispatchEvent(new Event("input", { bubbles: true })); return e.value; })()`);
    if (Number(v) !== s.value) {
      console.log(`FAIL range ${s.range}: ${v}`);
      bad++;
    }
    await sleep(s.then || 150);
  }
  if (s.has) {
    const v = await evaluate(`(document.querySelector(${JSON.stringify(s.in || "main")}) || {}).textContent`);
    const ok = typeof v === "string" && new RegExp(s.has, s.flags || "").test(v.replace(/\s+/g, " ").replace(/\u2019/g, "'").replace(/\u2060/g, ""));
    if (!ok) bad++;
    console.log((ok ? "ok   " : "FAIL ") + (s.label || s.has) + (ok ? "" : " -> " + String(v).replace(/\s+/g, " ").slice(0, s.max || 900)));
  }
  if (s.click) {
    const b = await box(s.click, s.nth || 0);
    if (!b) {
      console.log("FAIL click: no element " + (s.name || s.click));
      bad++;
      continue;
    }
    await sleep(150);
    const x = b.x + b.w / 2;
    const y = b.y + b.h / 2;
    await send("Input.dispatchMouseEvent", { type: "mousePressed", x, y, button: "left", clickCount: 1 });
    await send("Input.dispatchMouseEvent", { type: "mouseReleased", x, y, button: "left", clickCount: 1 });
    await sleep(s.then || 250);
  }
  if (s.drag) {
    const b = await box(s.drag, s.nth || 0);
    const x = b.x + b.w / 2;
    const y = b.y + b.h / 2;
    await send("Input.dispatchMouseEvent", { type: "mousePressed", x, y, button: "left", clickCount: 1 });
    for (let i = 1; i <= 8; i++) await send("Input.dispatchMouseEvent", { type: "mouseMoved", x: x + (s.dx * i) / 8, y: y + (s.dy * i) / 8, button: "left", buttons: 1 });
    await send("Input.dispatchMouseEvent", { type: "mouseReleased", x: x + s.dx, y: y + s.dy, button: "left", clickCount: 1 });
    await sleep(200);
  }
  if (s.key) {
    if (s.on) await evaluate(`document.querySelectorAll(${JSON.stringify(s.on)})[${s.nth || 0}].focus()`);
    for (let i = 0; i < (s.times || 1); i++) {
      await send("Input.dispatchKeyEvent", { type: "keyDown", key: s.key, code: s.code || s.key, windowsVirtualKeyCode: s.vk || 0 });
      await send("Input.dispatchKeyEvent", { type: "keyUp", key: s.key, code: s.code || s.key, windowsVirtualKeyCode: s.vk || 0 });
    }
    await sleep(s.then || 250);
  }
  if (s.shot) {
    const b = await box(s.shot, s.nth || 0);
    if (!b) {
      console.log("FAIL shot: no element " + s.shot);
      bad++;
      continue;
    }
    await sleep(400);
    const img = await send("Page.captureScreenshot", { format: "png", captureBeyondViewport: true, clip: { x: b.x + b.sx, y: b.y + b.sy, width: b.w, height: Math.min(b.h, s.max || 4000), scale: 1 } });
    writeFileSync(s.file, Buffer.from(img.result.data, "base64"));
    console.log("shot: " + s.file + " " + Math.round(b.w) + "x" + Math.round(b.h));
  }
}

const audit = await evaluate(`(() => {
  const main = document.querySelector("main") || document.body;
  const vw = document.documentElement.clientWidth;
  const text = main.textContent;
  const wide = [...main.querySelectorAll(".widget-container, table, mjx-container[display], pre, img, svg")]
    .filter((e) => { const b = e.getBoundingClientRect(); const scroller = e.closest(".table-responsive, .cell-output-display, pre, .sourceCode"); return b.width > 0 && b.right > vw + 1 && !(scroller && scroller !== e && scroller.getBoundingClientRect().right <= vw + 1); })
    .map((e) => e.tagName.toLowerCase() + ":" + (e.className.baseVal ?? e.className).toString().slice(0, 30) + ":" + e.textContent.trim().slice(0, 30));
  // anything in a widget that sticks out of its frame is cut off, whatever the page width
  const clipped = [...document.querySelectorAll(".widget-container *")]
    .filter((e) => { const w = e.closest(".widget-container").getBoundingClientRect(), b = e.getBoundingClientRect(); return b.width > 0 && !e.closest("svg") && !e.closest(".ev-scroll") && (b.right > w.right + 1 || b.left < w.left - 1); })
    .map((e) => e.tagName.toLowerCase() + ":" + e.textContent.trim().slice(0, 30)).slice(0, 5);
  return {
    title: document.title,
    clipped,
    theme: document.body.classList.contains("quarto-dark") ? "dark" : "light",
    viewport: vw,
    pageOverflow: document.documentElement.scrollWidth - vw,
    wide,
    labs: document.querySelectorAll(".widget-container").length,
    labsEmpty: [...document.querySelectorAll(".widget-container")].filter((w) => !w.querySelector("svg, table, button")).length,
    ojsErrors: [...document.querySelectorAll(".observablehq--error, .ojs-error, .callout-important .observablehq--inspect")].map((e) => e.textContent.slice(0, 120)),
    mathErrors: document.querySelectorAll("mjx-merror, .mjx-merror").length,
    rawDollars: [...main.querySelectorAll("p, li, td")].filter((p) => /\\$[^$\\d][^$]*\\$/.test(p.textContent)).map((p) => p.textContent.slice(0, 60)),
    unresolved: text.match(/\\?@[\\w-]+|\\?\\?\\?|\\(\\?\\)/g) || [],
    cites: document.querySelectorAll("#refs > div").length,
    nav: [...document.querySelectorAll(".series-nav a, nav.series-nav a")].length,
    brokenImages: [...document.images].filter((i) => i.complete && i.naturalWidth === 0).map((i) => i.getAttribute("src")),
    h1: document.querySelectorAll("h1").length,
  };
})()`);
console.log("audit: " + JSON.stringify(audit));
console.log("requests failed: " + (failed.length ? failed.join("\n  ") : "none"));
console.log("console: " + (logs.length ? logs.join("\n  ") : "clean"));
const auditBad = typeof audit !== "object" || audit.pageOverflow > 1 || audit.wide.length || audit.clipped.length || audit.labsEmpty > 0 || audit.ojsErrors.length || audit.mathErrors || audit.unresolved.length || audit.brokenImages.length || audit.rawDollars.length;
if (auditBad || failed.length || logs.length || bad) {
  console.log("THE PAGE HAS PROBLEMS");
  ws.close();
  process.exit(1);
}
console.log("PAGE OK");
ws.close();
process.exit(0);
