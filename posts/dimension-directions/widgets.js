"use strict";
{
  const { mean, fmt, pct, point, line, text, bar, chart, histogram, mount } = Dimension;
  mount(
    "Variance by principal axis",
    () => [
      ["source", "Source", ["Equal", "Correlated", "Iris", "Wine", "Digits"], "Digits"],
      ["d", "Dimensions", [4, 16, 64, 256], 64],
      ["rho", "Correlation", [0, 0.1, 0.5, 0.9], 0.5],
      ["units", "Columns", ["Raw", "Standardised"]],
    ],
    ({ data, state, enable, body, stat, note }) => {
      const { source, d, rho, units } = state;
      const model = ["Equal", "Correlated"].includes(source);
      enable("d", model);
      enable("rho", source === "Correlated");
      enable("units", !model);
      const r = data.grid[model ? d + "/" + (source === "Equal" ? 0 : rho) : source + "/" + units];
      const w = r.spectrum.length,
        top = r.spectrum[0],
        s = chart(body, "Share of variance on each principal axis", 222);
      text(
        s,
        63,
        18,
        "Share of " + (model ? "population" : "training") + " variance",
        "start",
        "ink",
        15,
        true,
      );
      text(s, 630, 18, "First axis · " + pct(top), "end", "muted");
      for (const p of [0, 0.5, 1]) {
        text(s, 56, 164 - 124 * p, pct(top * p), "end", "muted", 12);
        line(s, 64, 160 - 124 * p, 634, 160 - 124 * p);
      }
      histogram(s, r.spectrum, 64, 160, 570, 124, top, "c1");
      for (const i of [1, Math.ceil(w / 2), w]) text(s, 64 + (570 * (i - 0.5)) / w, 180, i);
      text(s, 349, 207, "Axis in decreasing order of variance");
      stat("Effective d", fmt(r.dim, 2));
      stat("Gaussian CV of D²", fmt(Math.sqrt(2 / r.dim)));
      stat("Measured CV of D²", fmt(r.cv));
      stat("Sample rank / cap", r.rank + " / " + Math.min(r.n - 1, w));
      note(
        r.n +
          (model ? " simulated" : " training") +
          " rows. " +
          (model
            ? "Population spectrum, one finite sample for the measurements."
            : "Training spectrum. The Gaussian value is a benchmark.") +
          " The vertical scale follows the first axis.",
      );
    },
  );
}
