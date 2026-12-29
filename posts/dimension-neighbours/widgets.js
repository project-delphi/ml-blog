"use strict";
{
  const { mean, fmt, pct, point, line, text, bar, chart, histogram, mount } = Dimension;
  function result(data, { mode, q, k, m }) {
    const repeat = mode === "Repeat",
      multiplier = repeat ? Math.sqrt(1 + m / 64) : 1;
    const row = data.grid[(repeat ? "0" : m) + "/" + k];
    return { row, item: row.cases[q], multiplier };
  }
  mount(
    "Who gets a vote?",
    (data) => [
      ["q", "Query ID", data.queries, 42],
      ["k", "Neighbours", [1, 3, 5, 9], 5],
      ["mode", "Columns", ["Noise", "Repeat"]],
      ["m", "Added columns", [0, 64, 512, 2048, 4096], 2048],
    ],
    ({ data, state, body, stat, note }) => {
      const { q, k } = state,
        { row, item: r, multiplier } = result(data, state);
      const strip = WK.el("div", { class: "digits" });
      strip.style.setProperty("--count", +k + 1);
      [q, ...r.ids].forEach((id, i) => {
        const label = i ? r.labels[i - 1] : r.truth;
        const svg = WK.svg(8, 8, {
          "aria-label": (i ? "Neighbour " : "Query ") + id + ", digit " + label,
        });
        bar(svg, 0, 0, 8, 8, "paper");
        data.images[id].forEach((v, j) =>
          svg.append(
            WK.h("rect", {
              x: j % 8,
              y: Math.floor(j / 8),
              width: 1,
              height: 1,
              fill: label === r.truth ? "c2" : "c3",
              opacity: v / 16,
            }),
          ),
        );
        strip.append(
          WK.el(
            "div",
            {},
            WK.el("strong", { text: i ? label : "True " + label }),
            svg,
            WK.el("div", { text: "#" + id }),
            WK.el("div", { text: i ? fmt(r.distance[i - 1] * multiplier, 2) : "D" }),
          ),
        );
      });
      body.append(strip);
      stat("Vote", r.pred);
      stat("Query gap", pct(r.contrast));
      stat("Retained", r.kept + " / " + k);
      stat("Purity", pct(r.purity));
      stat("Pair CV of D²", fmt(row.cv));
      stat("Accuracy", pct(row.accuracy));
      note(
        "Query range " +
          fmt(r.lo * multiplier, 2) +
          "–" +
          fmt(r.hi * multiplier, 2) +
          ". Over all " +
          data.validation +
          " validation queries, " +
          pct(row.kept) +
          " retained, " +
          pct(row.purity) +
          " pure. " +
          (state.mode === "Repeat"
            ? 1 + state.m / 64 + " copies in total."
            : "Earlier noise columns stay fixed."),
      );
    },
  );
}
