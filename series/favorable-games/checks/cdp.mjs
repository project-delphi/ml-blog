// usage: node cdp.mjs <chromeDebugPort> <url> <steps.json>
// steps: [{eval: "js returning a JSON-able value"}, {shot: "css selector", file: "out.png"}, {wait: ms}]
import { readFileSync, writeFileSync } from "node:fs";

const [port, url, stepsFile] = process.argv.slice(2);
const steps = JSON.parse(readFileSync(stepsFile, "utf8"));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

let target;
for (let i = 0; i < 50 && !target; i++) {
  try {
    const list = await (await fetch(`http://127.0.0.1:${port}/json`)).json();
    target = list.find((t) => t.type === "page");
  } catch { /* chrome not up yet */ }
  if (!target) await sleep(200);
}
if (!target) { console.error("no page target"); process.exit(2); }

const ws = new WebSocket(target.webSocketDebuggerUrl);
let id = 0;
const pending = new Map();
const logs = [];
ws.onmessage = (ev) => {
  const m = JSON.parse(ev.data);
  if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
  if (m.method === "Runtime.exceptionThrown") logs.push("EXCEPTION " + JSON.stringify(m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text));
  if (m.method === "Runtime.consoleAPICalled" && ["error", "warning"].includes(m.params.type))
    logs.push(m.params.type.toUpperCase() + " " + m.params.args.map((a) => a.value ?? a.description).join(" "));
  if (m.method === "Log.entryAdded" && m.params.entry.level === "error") logs.push("LOG " + m.params.entry.text + " " + (m.params.entry.url || ""));
};
await new Promise((r) => { ws.onopen = r; });
const send = (method, params = {}) => new Promise((r) => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });

await send("Runtime.enable");
await send("Log.enable");
await send("Page.enable");
await send("Emulation.setDeviceMetricsOverride", { width: 1300, height: 1000, deviceScaleFactor: 1, mobile: false });
await send("Page.navigate", { url });
for (let i = 0; i < 100; i++) {
  const r = await send("Runtime.evaluate", { expression: "document.readyState", returnByValue: true });
  if (r.result?.result?.value === "complete" && i > 2) break;
  await sleep(200);
}
await sleep(800);

for (const s of steps) {
  if (s.wait) { await sleep(s.wait); continue; }
  if (s.eval) {
    const r = await send("Runtime.evaluate", { expression: s.eval, returnByValue: true, awaitPromise: true });
    const v = r.result?.exceptionDetails ? "THREW " + JSON.stringify(r.result.exceptionDetails.exception?.description) : r.result?.result?.value;
    console.log((s.label || "eval") + ": " + (typeof v === "string" ? v : JSON.stringify(v)));
  }
  if (s.shot) {
    const r = await send("Runtime.evaluate", {
      expression: `(() => { const e = document.querySelector(${JSON.stringify(s.shot)}); if (!e) return null; e.scrollIntoView({block: "start"}); const b = e.getBoundingClientRect(); return {x: b.left + scrollX, y: b.top + scrollY, w: b.width, h: b.height}; })()`,
      returnByValue: true,
    });
    const b = r.result?.result?.value;
    if (!b) { console.log("shot: no element " + s.shot); continue; }
    await sleep(400);
    const img = await send("Page.captureScreenshot", { format: "png", captureBeyondViewport: true, clip: { x: b.x, y: b.y, width: b.w, height: Math.min(b.h, 4000), scale: 1 } });
    writeFileSync(s.file, Buffer.from(img.result.data, "base64"));
    console.log("shot: " + s.file + " " + Math.round(b.w) + "x" + Math.round(b.h));
  }
}
console.log("console: " + (logs.length ? logs.join("\n  ") : "clean"));
ws.close();
process.exit(0);
