"use strict";
WK.mount("jepa-limits", (root, { frame, el, h, svg, stat, slider, toggle, data }) => {
  const fits = data("jepa-limits-data");
  const f = frame({ title: "Does prediction help recognition?" });
  const names = ["Wine", "Sonar", "Landsat"];
  const labels = [
    ["Cultivar 1", "Cultivar 2", "Cultivar 3"],
    ["Rock", "Cylinder"],
    ["Red soil", "Cotton", "Grey soil", "Damp grey soil", "Stubble", "Very damp grey soil"],
  ];
  const ids = [
    [1, 2, 3],
    [0, 1],
    [1, 2, 3, 4, 5, 7],
  ];
  function choose(label, options, value = 0) {
    const control = toggle({
      label,
      options: options.map((label, value) => ({ label, value })),
      value,
      onchange: draw,
    });
    f.controls.append(control.root);
    return control;
  }
  const dataset = choose("Dataset", names, 2);
  const mask = choose("Visible readings", ["Block", "Alternating"]);
  const tag = choose("Extra tag", ["None", "Separate", "Shared"]);
  const width = slider({ label: "Coordinates", min: 1, max: 4, step: 1, value: 1, oninput: draw });
  f.controls.append(width.root);
  const mode = choose("Plot", ["Label counts", "First coordinate"]);
  const chart = svg(350, 208, { "aria-label": "Held-out comparisons" });
  const key = el("div", { class: "limits-key" });
  const text = el("p", { role: "status" });
  const tiles = ["Train error", "Test error", "Code correct", "Readings correct"].map((label) =>
    stat({ label }),
  );
  f.stats.append(...tiles.map((t) => t.root));
  const reset = el("button", {
    type: "button",
    text: "Reset",
    class: "limits-reset",
    onclick: () => {
      for (const [control, v] of [
        [dataset, 2],
        [mask, 0],
        [tag, 0],
        [width, 1],
        [mode, 0],
      ])
        control.set(v, true);
      draw();
    },
  });
  f.root.querySelector(".widget-badge").replaceWith(reset);
  f.body.append(chart, key, text);
  window.jepaCompare(f, "Does lower prediction error guarantee more correct land labels?", [
    ["Yes", "The alternating mask makes a different target easier to predict. The code loses 409 correct labels."],
    ["Only if the code varies", "Both fits enforce variation. Neither rewards the distinction between cotton and soil."],
    ["No", "The code falls from 1,129 to 720 correct labels while the original readings improve. Check both scores.", true],
  ], ["Block mask", "Alternating mask"], i => {
    dataset.set(2, true);
    tag.set(0, true);
    width.set(1, true);
    mode.set(0, true);
    mask.set(i);
  });
  root.append(f.root);

  function label(x, y, word, anchor = "middle", size = 14) {
    chart.append(
      h("text", { x, y, "text-anchor": anchor, "font-size": size, fill: "ink" }, String(word)),
    );
  }
  function bars(fit, k) {
    const [n, baseline] = fit.scores[0];
    chart.setAttribute(
      "aria-label",
      "Correct labels using the visible readings and one to four learned coordinates",
    );
    for (let i = 0; i <= 4; i++) {
      const y = 22 + i * 38;
      const value = i === 0 ? baseline : fit.scores[i - 1][2];
      label(81, y + 5, i ? i + "D code" : "Readings", "end", 14);
      chart.append(
        h("rect", {
          x: 90,
          y: y - 10,
          width: 204,
          height: 20,
          rx: 3,
          fill: "muted",
          "fill-opacity": 0.12,
        }),
        h("rect", {
          x: 90,
          y: y - 10,
          width: (204 * value) / n,
          height: 20,
          rx: 3,
          fill: i === 0 ? "c2" : i === k ? "c1" : "muted",
          "fill-opacity": i === 0 || i === k ? 1 : 0.52,
        }),
      );
      label(345, y + 5, value, "end", 14);
    }
    label(90, 203, "0", "start");
    label(294, 203, n, "end");
  }
  function scatter(d, points) {
    const extent = Math.max(1, ...points.flatMap(([x, y]) => [Math.abs(x), Math.abs(y)]));
    const X = (x) => 175 + (x * 75) / extent;
    const Y = (y) => 92 - (y * 75) / extent;
    chart.setAttribute(
      "aria-label",
      "Predicted against observed first coordinate. The diagonal marks perfect prediction.",
    );
    chart.append(
      h("line", { x1: 93, x2: 257, y1: 92, y2: 92, stroke: "rule" }),
      h("line", { x1: 175, x2: 175, y1: 10, y2: 174, stroke: "rule" }),
      h("line", { x1: 93, x2: 257, y1: 174, y2: 10, stroke: "muted", "stroke-dasharray": "4 3" }),
    );
    label(175, 201, "Predicted →");
    label(47, 96, "Target ↑");
    for (const [x, y, c] of points) {
      const i = ids[d].indexOf(c);
      chart.append(
        h(
          "circle",
          {
            cx: X(x),
            cy: Y(y),
            r: 3.8,
            fill: "c" + (i + 1),
            stroke: "surface",
            "stroke-width": 0.55,
          },
          h("title", {}, labels[d][i] + " · predicted " + x + ", target " + y),
        ),
      );
    }
    labels[d].forEach((name, i) => {
      const swatch = svg(12, 12, { "aria-hidden": "true" });
      swatch.append(h("circle", { cx: 6, cy: 6, r: 5, fill: "c" + (i + 1) }));
      key.append(el("span", {}, swatch, name));
    });
  }
  function draw() {
    const d = dataset.get(),
      k = width.get(),
      m = mask.get(),
      t = tag.get();
    const fit = fits[6 * d + 3 * m + t];
    const [n, raw, hit, gain, lost, error, train] = fit.scores[k - 1];
    chart.replaceChildren();
    key.replaceChildren();
    if (mode.get()) scatter(d, fit.sample);
    else bars(fit, k);
    const stats = [train.toFixed(4), error.toFixed(4), hit + " / " + n, raw + " / " + n];
    tiles.forEach((tile, i) => tile.set(stats[i]));
    text.textContent =
      names[d] +
      " · " +
      gain +
      " right only with the code, " +
      lost +
      " right only with the readings. " +
      raw +
      " + " +
      gain +
      " − " +
      lost +
      " = " +
      hit +
      ".";
    const hint = [
      "The model sees only the original measurements.",
      "Each view gets an independent random number.",
      "Both views get the same random number. It can occupy the first coordinate.",
    ][t];
    f.note.textContent =
      hint +
      " " +
      (mode.get()
        ? "First coordinate only. The diagonal marks perfect prediction for the " +
          fit.sample.length +
          " rows shown."
        : "Bar length counts correct labels. The selected width is highlighted.") +
      " Errors average over " +
      k +
      (k === 1 ? " coordinate." : " coordinates.");
  }
  draw();
});
