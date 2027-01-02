// Run functions of the widgets under Node, for tests/test_widgets.py.
//
//   node call.mjs <folder of the series> < calls.json > results.json
//
// stdin holds a list of calls:
//
//   {"module": "metrics.js", "fn": "mae", "args": [[1, 2], [1, 4]]}
//
// An argument {"$file": "widgets/part05", "at": ["spread", "one"]} stands for that
// part of a saved file under artifacts/, read here as the browser reads it.
// "each": true calls the function once per list in args and returns the list of
// results. "draws": n, for a function that returns a generator, returns n draws.
//
// stdout holds the results in order. JSON has no NaN and no infinity: they go out
// as the strings "NaN", "Infinity" and "-Infinity".

import {readFileSync} from "node:fs";
import {resolve} from "node:path";
import {pathToFileURL} from "node:url";

const folder = resolve(process.argv[2]);
const files = new Map();

function saved(name) {
  if (!files.has(name)) files.set(name, JSON.parse(readFileSync(resolve(folder, "artifacts", `${name}.json`), "utf8")));
  return files.get(name);
}

function argument(value) {
  if (value === null || typeof value !== "object" || Array.isArray(value) || !("$file" in value)) return value;
  return (value.at ?? []).reduce((inner, key) => inner[key], saved(value.$file));
}

let text = "";
for await (const chunk of process.stdin) text += chunk;

const results = [];
for (const call of JSON.parse(text)) {
  const loaded = await import(pathToFileURL(resolve(folder, "widgets", call.module)).href);
  const fn = loaded[call.fn];
  if (typeof fn !== "function") throw new Error(`${call.module} has no function ${call.fn}`);
  const run = (args) => fn(...args.map(argument));
  let result = call.each ? call.args.map(run) : run(call.args);
  if (call.draws) result = Array.from({length: call.draws}, () => result());
  results.push(result);
}

const plain = (key, value) => (typeof value === "number" && !Number.isFinite(value) ? String(value) : value);
process.stdout.write(JSON.stringify(results, plain));
