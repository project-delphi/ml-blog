"use strict";
{
  const { mean, fmt, pct, point, line, text, bar, chart, histogram, mount } = Dimension;
  function membership(data, n, d, f) {
    const side = Math.exp(Math.log(f) / d);
    const xy = data.xy.slice(0, n);
    const kind = xy.map((_, i) =>
      data.radii[d][i] <= side ? 2 : data.radii[2][i] <= side ? 1 : 0,
    );
    return {
      xy,
      side,
      kind,
      seen: kind.filter(Boolean).length,
      hits: kind.filter((v) => v === 2).length,
      chance: -Math.expm1(n * Math.log1p(-f)),
    };
  }
  mount(
    "Points inside the box",
    () => [
      ["n", "Rows", [100, 500, 1000], 500],
      ["d", "Dimensions", [2, 5, 10, 50, 100], 10],
      [
        "f",
        "Expected share",
        [
          [0.001, "0.1%"],
          [0.01, "1%"],
          [0.1, "10%"],
        ],
        0.01,
      ],
    ],
    ({ data, state, body, stat, note }) => {
      const { n, d, f } = state;
      const a = membership(data, +n, +d, +f);
      const s = chart(body, "First two coordinates with points checked in every dimension", 286);
      const width = 222,
        x = 62,
        y = 18;
      const factors = [0, 1, 2],
        colours = ["rule", "c1", "c3"];
      s.append(WK.h("rect", { x, y, width, height: width, fill: "paper", stroke: "muted" }));
      const k = ((1 - a.side) * width) / 2;
      s.append(
        WK.h("rect", {
          x: x + k,
          y: y + k,
          width: width - 2 * k,
          height: width - 2 * k,
          fill: "none",
          stroke: "accent",
          "stroke-width": 2,
        }),
      );
      factors.forEach((v) =>
        a.xy.forEach(([u, w], i) => {
          if (a.kind[i] === v)
            point(s, x + width * u, y + width * (1 - w), v === 2 ? 4.3 : 2.2, colours[v]);
        }),
      );
      text(s, x - 10, y + 5, "1", "end");
      text(s, x - 10, y + width + 4, "0", "end");
      text(s, x, y + width + 19, "0");
      text(s, x + width, y + width + 19, "1");
      text(s, x + width / 2, 275, "First coordinate");
      text(s, 0, 0, "Second coordinate");
      s.lastChild.setAttribute("transform", "translate(21 130) rotate(-90)");
      text(s, 341, 44, "First two coordinates", "start", "ink", 16, true);
      text(s, 341, 75, a.seen + " inside the square", "start", "ink", 20, true);
      line(s, 340, 95, 655, 95);
      ["Outside the square", "Fail a hidden coordinate", "Pass all " + d + " coordinates"].forEach(
        (t, i) => {
          const y = 125 + 35 * i;
          point(s, 349, y - 5, 6, colours[i]);
          text(s, 366, y, t, "start");
          text(s, 642, y, [n - a.seen, a.seen - a.hits, a.hits][i], "end", "ink", 16, true);
        },
      );
      text(s, 341, 240, "The outline has side " + fmt(a.side, 4) + ".", "start", "muted");
      stat("Actual hits", a.hits);
      stat("Expected hits", fmt(n * f, 1));
      stat("Pr(at least one)", pct(a.chance));
      note("One fixed sample. Larger samples keep the earlier rows.");
    },
  );
}
