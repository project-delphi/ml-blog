"use strict";
{
  const { mean, fmt, pct, point, line, text, bar, chart, histogram, mount } = Dimension;
  function summary(rows, index) {
    const scores = rows.map((x) => x.accuracy[index]);
    return {
      scores,
      accuracy: mean(scores),
      sd: Math.sqrt(mean(scores.map((x) => (x - mean(scores)) ** 2))),
      dim: mean(rows.map((x) => x.dim)),
      cv: mean(rows.map((x) => x.cv)),
      kept: mean(rows.map((x) => x.kept)),
    };
  }
  mount(
    "Predict the change in validation accuracy",
    (data) => [
      ["name", "Data", ["Digits", "Wine", "Weak signal"]],
      ["m", "Noise", [0, 128], 128],
      ["method", "Representation", data.methods, "Select"],
      ["model", "Classifier", data.models],
    ],
    ({ data, state, body, stat, note, revealed, reveal }) => {
      const { name, m, method, model } = state,
        key = name + "/" + m + "/";
      const get = (label) => summary(data.grid[key + label], data.models.indexOf(model));
      const original = get("Original"),
        chosen = get(method);
      const s = chart(
        body,
        "Geometry and split accuracies compared with the original representation",
        215,
      );
      const both = revealed || method === "Original";
      const labels = ["Mean ± SD", "Effective d", "CV of D²", "Retained"];
      const cols = [230, 385, 495, 607];
      labels.forEach((v, i) => text(s, cols[i], 21, v, "middle", "muted"));
      for (const [j, label] of ["Original", method].entries()) {
        const r = get(label),
          c = j ? "c2" : "c1",
          y = 53 + 31 * j;
        if (j && method === "Original") continue;
        text(s, 8, y, label, "start", c, 15, true);
        [
          j && !both ? "Predict first" : pct(r.accuracy) + " ± " + fmt(100 * r.sd, 1),
          fmt(r.dim, 1),
          fmt(r.cv),
          pct(r.kept),
        ].forEach((v, i) => text(s, cols[i], y, v));
        if (j && !both) continue;
        r.scores.forEach((v, i) => {
          const x = 24 + i * 225;
          text(s, x, 119 + 24 * j, pct(v), "start", c, 13);
          bar(s, x + 51, 109 + 24 * j, 129, 10, "rule");
          bar(s, x + 51, 109 + 24 * j, 129 * v, 10, c);
          if (!j) text(s, x + 92, 174, "Split " + (i + 1));
        });
      }
      text(s, 345, 201, "Validation accuracy · bars run from 0 to 100%");
      if (!both)
        body.append(
          WK.el("button", {
            class: "reveal-answer",
            type: "button",
            text: "Better or worse? Reveal accuracy",
            onclick: reveal,
          }),
        );
      else if (method !== "Original")
        stat(
          "Mean change in percentage points",
          fmt(100 * (chosen.accuracy - original.accuracy), 2),
        );
      note(
        "SD in percentage points over three splits. Retention compares five neighbours with the unperturbed original. Geometry uses training rows.",
      );
    },
  );
}
