"use strict";
{
  const { mean, fmt, pct, point, line, text, bar, chart, histogram, mount } = Dimension;
  mount(
    "The same centres before and after fitting",
    (data) => [
      ["name", "Data", ["Digits", "Wine"]],
      ["k", "Centres", [8, 32]],
      ["m", "Noise", [0, 128]],
      ["init", "Start", ["Uniform", "Greedy ++"]],
      ["seed", "Seed", data.seeds],
    ],
    ({ data, state, body, stat, note }) => {
      const { name, k, m, init, seed } = state;
      const runs = data.grid[[name, k, m, init].join("/")],
        s = chart(body, "Paired changes for eight initialisations", 254);
      for (const [i, key] of ["distortion", "accuracy"].entries()) {
        const left = 93 + 336 * i,
          right = left + 185;
        const val = (r) => r[key] * (i ? 100 : 1);
        const series = runs.flat().map(val),
          low = Math.min(...series),
          high = Math.max(...series);
        const pad = Math.max((high - low) * 0.08, 0.5),
          y = (v) => 203 - ((v - low + pad) * 151) / (high - low + 2 * pad);
        text(
          s,
          left + 90,
          21,
          i ? "Validation accuracy (%)" : "Training mean D²",
          "middle",
          "ink",
          16,
          true,
        );
        for (const v of [low - pad, (low + high) / 2, high + pad]) {
          text(s, left - 18, y(v) + 4, fmt(v, 1), "end", "muted", 13);
          line(s, left - 8, y(v), right + 9, y(v));
        }
        const order = data.seeds.filter((x) => x !== +seed).concat(+seed);
        order.forEach((j) => {
          const hot = j === +seed,
            c = hot ? "c3" : "c1",
            a = y(val(runs[j][0])),
            b = y(val(runs[j][1]));
          line(s, left, a, right, b, c, hot ? 3.6 : 1.2);
          point(s, left, a, hot ? 5 : 3, c);
          point(s, right, b, hot ? 5 : 3, c);
        });
        text(s, left, 229, "Seed");
        text(s, right, 229, "Fitted");
      }
      const [a, b] = runs[seed],
        gain = mean(runs.map(([u, v]) => v.accuracy - u.accuracy));
      stat("This seed · mean D²", fmt(a.distortion, 2) + " → " + fmt(b.distortion, 2));
      stat("This seed · accuracy", pct(a.accuracy) + " → " + pct(b.accuracy));
      stat("Mean gain (points)", fmt(100 * gain, 2));
      note(
        "The heavy line marks seed " +
          seed +
          ". Lines can coincide. The validation rows stay fixed.",
      );
    },
  );
}
