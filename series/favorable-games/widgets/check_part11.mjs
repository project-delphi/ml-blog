// Do Part 11's labs show what the posts say they show?
//
// Part 11 has no lab of its own: its pages use the n-lab of nkit.js (11.1 to 11.3) and the play lab
// of playkit.js (11.4). So this runs the two shared checks, which cover the labs of every part,
// Part 11's included, and passes on their failures. Exits 1 on any failure.
//
//     node series/favorable-games/widgets/check_part11.mjs

import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const here = fileURLToPath(new URL(".", import.meta.url));
let bad = 0;
const summary = [];
for (const check of ["check_nlab.mjs", "check_play.mjs"]) {
  const run = spawnSync(process.execPath, [here + check], { encoding: "utf8", maxBuffer: 1 << 26 });
  const lines = `${run.stdout || ""}${run.stderr || ""}`.trim().split("\n");
  lines.filter((line) => line.startsWith("FAIL")).forEach((line) => console.log(line));
  summary.push(`${check}: ${lines[lines.length - 1]}`);
  if (run.status !== 0) bad = 1;
}
console.log(summary.join("; "));
process.exit(bad);
