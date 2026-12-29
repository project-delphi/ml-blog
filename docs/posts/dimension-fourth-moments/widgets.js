"use strict";
{
  const { mean, fmt, pct, point, line, text, bar, chart, histogram, mount } = Dimension;
  mount(
    "Sixteen estimates of the CV of D²",
    (data) => [
      ["law", "Coordinates", Object.keys(data.kurtosis), "t(5)"],
      ["d", "Dimensions", [4, 16, 64, 128], 16],
      ["n", "Pairs per run", [128, 1024, 4096], 1024],
    ],
    ({ data, state, body, stat, note }) => {
      const { law, d, n } = state,
        k = data.kurtosis[law];
      const values = data.grid[[law, d, n].join("/")],
        sorted = [...values].sort((a, b) => a - b);
      const theory = k === null ? null : Math.sqrt((4 + k) / (2 * d));
      const max = 1.12 * Math.max(theory, ...values),
        x = (i) => 64 + 37 * i,
        y = (v) => 177 - (146 * v) / max;
      const s = chart(body, "Independent estimates and population reference, when finite", 229);
      for (const p of [0, 0.5, 1]) {
        line(s, 55, y(max * p), 634, y(max * p));
        text(s, 49, y(max * p) + 5, fmt(max * p, 2), "end", "muted");
      }
      if (theory !== null) line(s, 55, y(theory), 634, y(theory), "c3", 2.5, "7 3");
      values.forEach((v, i) => {
        point(s, x(i), y(v), 5, "c1");
        text(s, x(i), 195, i + 1);
      });
      text(s, 55, 16, "Sample CV of D²", "start", "ink", 15, true);
      text(
        s,
        635,
        16,
        theory === null ? "No finite reference" : "Dashed line · theory",
        "end",
        "muted",
      );
      text(s, 342, 221, "Simulation run");
      stat("Population CV", theory === null ? "Infinite" : fmt(theory));
      stat("Run median", fmt(mean(sorted.slice(7, 9))));
      stat("Smallest", fmt(sorted[0]));
      stat("Largest", fmt(sorted[15]));
      note(
        "The vertical scale adapts. " +
          (theory === null
            ? "Every dot is a finite sample. The fourth moment does not exist."
            : "Each run adds pairs to its earlier sample."),
      );
    },
  );
}
