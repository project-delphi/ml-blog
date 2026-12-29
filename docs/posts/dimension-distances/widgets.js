"use strict";
{
  const { mean, fmt, pct, point, line, text, bar, chart, histogram, mount } = Dimension;
  mount(
    "Independent pairs and one query",
    () => [
      ["law", "Rows", ["Bits", "Gaussian"], "Gaussian"],
      ["d", "Dimensions", [4, 16, 64, 256], 64],
      ["n", "Candidates", [8, 128, 2048], 128],
      ["units", "Distance", ["Raw", "Normalised"], "Normalised"],
    ],
    ({ data, state, body, stat, note }) => {
      const { law, d, n, units } = state;
      const r = data.grid[law + "/" + d],
        scale = units === "Raw" ? 1 : r.scale;
      const [near, far] = r.extremes[n].map((x) => x / scale);
      const top = Math.max(...r.counts),
        right = r.right / scale,
        x = (v) => 58 + (570 * v) / right;
      const s = chart(
        body,
        "Histogram of independent pairs and query range on a shared distance axis",
        270,
      );
      text(s, 58, 17, "4,096 independent pairs", "start", "ink", 15, true);
      text(s, 628, 17, "Peak bin · " + top + " pairs", "end", "muted");
      histogram(s, r.counts, 58, 146, 570, 112, top, "c1");
      for (let i = 0; i <= 4; i++) text(s, x((i * right) / 4), 165, fmt((i * right) / 4, 2));
      text(s, 58, 194, "One query · " + n + " candidates", "start", "ink", 15, true);
      line(s, 58, 214, 628, 214);
      line(s, x(near), 214, x(far), 214, "c3", 4);
      for (const a of [near, far]) point(s, x(a), 214, 6, "c3");
      text(s, 343, 251, units === "Raw" ? "Euclidean distance D" : "D / √E[D²]");
      stat("Nearest", fmt(near));
      stat("Farthest", fmt(far));
      stat("Pair CV of D²", fmt(r.cv));
      stat("Relative gap", pct(far ? (far - near) / far : 0));
      note(
        "Gap = (farthest − nearest) / farthest, zero if both vanish. The histogram stays fixed as candidates change.",
      );
    },
  );
}
