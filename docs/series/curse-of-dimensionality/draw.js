/* Shared drawing and discrete controls for the distance experiments. */
"use strict";
const Dimension = (() => {
  const { h, el } = WK;
  const mean = (a) => a.reduce((s, x) => s + x, 0) / a.length;
  const fmt = (x, n = 3) => Number(x).toFixed(n);
  const pct = (x) => fmt(100 * x, 1) + "%";
  const point = (s, x, y, r = 4, fill = "c1") => s.append(h("circle", { cx: x, cy: y, r, fill }));
  const line = (s, x1, y1, x2, y2, stroke = "rule", width = 1, dash) =>
    s.append(
      h("line", { x1, y1, x2, y2, stroke, "stroke-width": width, "stroke-dasharray": dash }),
    );
  const text = (s, x, y, label, anchor = "middle", fill = "ink", size = 14, bold = false) =>
    s.append(
      h("text", {
        x,
        y,
        fill,
        "text-anchor": anchor,
        "font-size": size,
        "font-weight": bold ? 650 : 400,
        text: label,
      }),
    );
  const bar = (s, x, y, w, height, fill = "c1") =>
    s.append(h("rect", { x, y, width: w, height, fill }));
  function chart(body, label, height = 255) {
    const svg = WK.svg(690, height, { "aria-label": label });
    body.append(svg);
    return svg;
  }
  function histogram(s, counts, x, y, w, height, top, colour) {
    const width = w / counts.length;
    counts.forEach((v, i) => {
      const tall = (height * v) / top;
      bar(s, x + i * width, y - tall, Math.max(0.5, width - 1), tall, colour);
    });
    line(s, x, y, x + w, y, "muted");
  }
  function mount(title, fields, draw) {
    WK.mount("dimension", (root) => {
      const f = WK.frame({ title });
      const controls = {},
        data = WK.data("lab");
      let revealed = false;
      const initial = {};
      f.stats.setAttribute("aria-live", "polite");
      root.replaceChildren(f.root);
      for (const [id, label, values, value] of fields(data)) {
        const select = el("select", { "aria-label": label, id: "lab-" + id, onchange: update });
        for (const option of values) {
          const [key, name] = Array.isArray(option) ? option : [option, option];
          select.append(el("option", { value: key, text: name }));
        }
        select.value = value ?? select.options[0].value;
        initial[id] = select.value;
        controls[id] = select;
        f.controls.append(el("label", { text: label }, select));
      }
      f.controls.append(
        el("button", {
          type: "button",
          text: "Reset",
          onclick: () => {
            for (const id in controls) controls[id].value = initial[id];
            update();
          },
        }),
      );
      function update() {
        revealed = false;
        paint();
      }
      function paint() {
        const state = Object.fromEntries(Object.entries(controls).map(([k, s]) => [k, s.value]));
        f.body.replaceChildren();
        f.stats.replaceChildren();
        f.note.textContent = "";
        const stat = (label, value) =>
          f.stats.append(WK.stat({ label, value: String(value) }).root);
        const enable = (k, v) => {
          controls[k].disabled = !v;
          controls[k].parentNode.hidden = !v;
        };
        const reveal = () => {
          revealed = true;
          paint();
        };
        draw({
          data,
          state,
          body: f.body,
          stat,
          enable,
          note: (t) => {
            f.note.textContent = t;
          },
          revealed,
          reveal,
        });
      }
      paint();
    });
  }
  return { mean, fmt, pct, point, line, text, bar, chart, histogram, mount };
})();
