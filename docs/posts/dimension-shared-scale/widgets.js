"use strict";
{
  const { mean, fmt, pct, point, line, text, bar, chart, histogram, mount } = Dimension;
  const dims = [8, 32, 128, 512];
  mount(
    "One shared scale or separate scales",
    () => [
      ["a", "Scale change a", [0, 0.3, 0.6, 0.9], 0.6],
      ["d", "Dimensions", dims, 512],
      [
        "unit",
        "Row lengths",
        [
          [0, "As drawn"],
          [1, "Set to √d"],
        ],
      ],
    ],
    ({ data, state, body, stat, note }) => {
      const { a, d, unit } = state,
        pair = (n) => data.grid[[a, n, unit].join("/")];
      const s = chart(body, "Normalised squared distance and measured spread by dimension", 302);
      const colours = ["c3", "c2"];
      pair(d).forEach((r, i) => {
        const x = 45 + 338 * i,
          c = colours[i],
          title = i ? "Separate" : "Shared";
        text(s, x, 18, title + " scales", "start", c, 16, true);
        text(s, x + 274, 18, "CV " + fmt(r.cv), "end");
        for (const level of [0, 0.2, 0.4]) {
          const y = 144 - level * 275;
          text(s, x - 6, y + 4, Math.round(level * 100) + "%", "end", "muted", 12);
          line(s, x, y, x + 274, y);
        }
        histogram(s, r.counts, x, 144, 274, 110, 2400, c);
        const markers = i || +unit ? [1] : [1 - a, 1, 1 + Number(a)];
        for (const pos of markers)
          line(s, x + pos * 109.6, 34, x + pos * 109.6, 144, "ink", 1.4, "3 4");
        for (const v of [0, 0.5, 1, 1.5, 2, 2.5]) text(s, x + 109.6 * v, 161, v);
        text(s, x + 137, 180, "D² / (2d)");
      });
      text(s, 45, 212, "CV of D²", "start", "ink", 15, true);
      text(s, 45, 235, "by dimension", "start", "muted");
      for (const v of [0, 0.5, 1]) {
        const y = 269 - 68 * v;
        line(s, 205, y, 636, y);
        text(s, 198, y + 4, v, "end", "muted", 12);
      }
      dims.forEach((n, j) => {
        const x = 230 + 126 * j;
        pair(n).forEach((r, i) =>
          point(s, x + (i ? 4 : -4), 269 - 68 * r.cv, n == d ? 6 : 3.4, colours[i]),
        );
        text(s, x, 290, n, "middle", "ink", 14, n == d);
      });
      note(
        "6,000 pairs per panel. Dashed lines mark limiting peaks. The last bin includes the upper tail. Larger dots mark the selected dimension.",
      );
    },
  );
}
