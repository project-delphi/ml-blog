"use strict";

WK.mount("widget-submissions", (root, WK) => {
  // Keep the worked table available even if scripts are disabled.
  const table = root.querySelector("table");
  const rows = Array.from(table.tBodies[0].rows);
  const frame = WK.frame({ title: "Three test results" });
  const maxChance = 99;
  const forecast = WK.slider({
    label: "Chance of C passing", min: 1, max: maxChance, step: 1, value: 90,
    fmt: value => value + "%", oninput: draw
  });
  const unit = WK.toggle({
    label: "Loss units", value: "nats", onchange: draw,
    options: [{ value: "nats", label: "Nats" }, { value: "bits", label: "Bits" }]
  });
  const reset = WK.el("button", {
    class: "nat-reset", type: "button",
    text: "Reset", onclick() {
      forecast.set(90, true);
      unit.set("nats");
    }
  });
  frame.controls.append(forecast.root, unit.root, reset);
  frame.body.append(table);
  const total = WK.stat({ label: "Total loss" });
  const mean = WK.stat({ label: "Mean loss per program" });
  frame.stats.append(total.root, mean.root);
  frame.stats.setAttribute("aria-live", "polite");
  root.replaceChildren(frame.root);

  // A and B passed. C failed, so its probability is the complement.
  function score(chance, units) {
    const probabilities = [0.9, 0.5, (100 - chance) / 100];
    const scale = units === "bits" ? Math.LN2 : 1;
    const losses = probabilities.map(p => -Math.log(p) / scale);
    const sum = losses.reduce((a, b) => a + b, 0);
    // Keep the scale fixed as C changes. A and B always have the same losses.
    const maxLoss = -Math.log((100 - maxChance) / 100) / scale;
    return { probabilities, losses, sum, average: sum / losses.length, maxLoss };
  }

  function draw() {
    const chance = forecast.get();
    const units = unit.get();
    const { probabilities, losses, sum, average, maxLoss } = score(chance, units);
    forecast.input.setAttribute("aria-valuetext", chance + "%");
    table.tHead.rows[0].cells[4].textContent = "Loss (" + units + ")";
    rows[2].cells[1].textContent = chance + "%";
    rows[2].cells[3].textContent = probabilities[2].toFixed(2);
    rows.forEach((row, i) => {
      row.cells[4].textContent = losses[i].toFixed(3);
      row.cells[4].style.setProperty("--length", 100 * losses[i] / maxLoss + "%");
    });
    total.set(sum.toFixed(3) + " " + units);
    mean.set(average.toFixed(3) + " " + units);
    const ratio = losses[2] / losses[0];
    const difference = Math.abs(losses[2] - losses[0]).toFixed(3);
    frame.note.textContent = chance === 10 ? "A and C cost the same." :
      "C costs " + ratio.toFixed(2) + " times as much as A (" +
      difference + " " + units + (chance > 10 ? " more)." : " less).");
  }
  draw();
});

WK.mount("widget-product", (root, WK) => {
  const frame = WK.frame({
    title: "Repeating one probability",
    note: "Keep the probability fixed and increase the count. The total grows, but the mean stays fixed."
  });
  const probability = WK.slider({
    label: "Probability of each result", min: 0.01, max: 0.99, step: 0.01,
    value: 0.1, fmt: value => value.toFixed(2), oninput: draw
  });
  const count = WK.slider({
    label: "Number of results", min: 1, max: 10000, step: 1,
    value: 1000, fmt: value => value.toLocaleString("en-US"), oninput: draw
  });
  const product = WK.stat({ label: "Product in double precision" });
  const total = WK.stat({ label: "Total loss (nats)" });
  const mean = WK.stat({ label: "Mean loss (nats per result)" });
  frame.controls.append(probability.root, count.root);
  frame.stats.append(product.root, total.root, mean.root);
  frame.stats.setAttribute("aria-live", "polite");
  root.append(frame.root);

  function draw() {
    const p = probability.get();
    const n = count.get();
    const likelihood = p ** n;
    const loss = -Math.log(p);
    product.set(likelihood === 0 ? "0 (underflow)" :
      likelihood < 0.001 ? likelihood.toExponential(3) : likelihood.toPrecision(4));
    total.set((n * loss).toFixed(3));
    mean.set(loss.toFixed(3));
  }
  draw();
});
