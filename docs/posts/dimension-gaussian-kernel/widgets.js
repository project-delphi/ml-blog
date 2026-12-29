"use strict";
{
  const { fmt, pct, bar, mount } = Dimension;
  mount(
    "Wine similarities by cultivar",
    () => [
      ["m", "Noise columns", [0, 16, 128, 1024], 0],
      ["factor", "γ × median D²", [0.0625, 0.25, 1, 4, 16], 1],
    ],
    ({ data, state, body, stat, note }) => {
      const { factor, m } = state,
        r = data.grid[m],
        v = r.scores[factor],
        n = r.matrix.length;
      const wrap = WK.el("div", { class: "matrix" });
      // Group cells by opacity. Both ends of the scale then follow the same
      // live theme tokens as the legend, even while a stylesheet is loading.
      const grid = WK.svg(n, n, {
        "shape-rendering": "crispEdges",
        "aria-label": "Training similarity matrix by cultivar, A, B, C on both axes",
      });
      bar(grid, 0, 0, n, n, "paper");
      const paths = Array(256).fill("");
      r.matrix.forEach((row, i) =>
        row.forEach((d, j) => {
          const level = Math.round(255 * Math.exp(-factor * d));
          paths[level] += "M" + j + " " + i + "h1v1h-1z";
        }),
      );
      paths.forEach((d, level) => {
        if (d) grid.append(WK.h("path", { d, fill: "c1", opacity: level / 255 }));
      });
      wrap.append(
        grid,
        WK.el(
          "div",
          {},
          WK.el("strong", { text: "Rows and columns" }),
          ...data.sizes.map((v, i) => WK.el("div", { text: "ABC"[i] + " · " + v + " wines" })),
          WK.el("br"),
          "Similarity",
          WK.el("div", { class: "key" }),
          WK.el(
            "div",
            { class: "swatch" },
            WK.el("span", { text: "0" }),
            WK.el("span", { text: "1" }),
          ),
        ),
      );
      body.append(wrap);
      const show = (x) => (x < 0.001 ? x.toExponential(2) : fmt(x, 4));
      stat("Diagonal", "1");
      stat("Off-diagonal mean", show(v.mean));
      stat("Off-diagonal SD", show(v.sd));
      stat("Validation", pct(v.accuracy));
      note(
        "Training median D² = " +
          fmt(r.median, 2) +
          ". γ = " +
          v.gamma.toPrecision(4) +
          ". SVM with C = 10. " +
          data.validation +
          " validation wines.",
      );
    },
  );
}
