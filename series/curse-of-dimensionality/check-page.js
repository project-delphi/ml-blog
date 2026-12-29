/* Evaluate in a built post in the browser. Exercise the native selects and reset. */
(async () => {
  const one = (selector) => document.querySelector(selector);
  const all = (selector) => Array.from(document.querySelectorAll(selector));
  const root = one("#dimension");
  const part = Number(one(".series-nav-top")?.innerText.match(/Part (\d+)/)?.[1]);
  if (!root?.querySelector(".widget-container")) throw Error("Missing lab " + root?.innerText);
  await document.fonts.ready;
  await window.MathJax?.startup?.promise;
  const fails = [];
  const check = (ok, message) => {
    if (!ok && !fails.includes(message)) fails.push(message);
  };
  const select = (id) => one("#lab-" + id);
  const reset = () => root.querySelector(".widget-controls button").click();
  const values = () => Array.from(root.querySelectorAll(".widget-stat-value"), (e) => e.innerText);
  const start = values().join("|");
  const word = () => root.innerText;
  const seen = () => [...root.querySelectorAll("svg text")].map((e) => e.textContent).join(" ");
  let count = 0,
    maxHeight = 0;
  function inspect() {
    count++;
    const frame = one("#dimension .widget-container");
    maxHeight = Math.max(maxHeight, Math.round(frame.getBoundingClientRect().height));
    check(!/NaN|undefined|Infinity|failed to load/.test(word()), "invalid value");
    check(frame.scrollWidth <= frame.clientWidth + 1, "frame overflow");
    for (const el of frame.querySelectorAll("select,button,.widget-stat,.digits div")) {
      check(
        el.scrollWidth <= el.clientWidth + 2,
        "clipped " + el.tagName + " " + el.textContent.slice(0, 20),
      );
    }
    for (const svg of frame.querySelectorAll("svg")) {
      const outer = svg.getBoundingClientRect();
      const boxes = [];
      for (const t of svg.querySelectorAll("text")) {
        const b = t.getBoundingClientRect();
        check(
          b.left >= outer.left - 1 &&
            b.right <= outer.right + 1 &&
            b.top >= outer.top - 2 &&
            b.bottom <= outer.bottom + 2,
          "clipped text " + t.textContent,
        );
        for (const [r, label] of boxes) {
          if (
            Math.min(r.right, b.right) - Math.max(r.left, b.left) > 1 &&
            Math.min(r.bottom, b.bottom) - Math.max(r.top, b.top) > 2
          )
            check(false, "overlap " + label + " / " + t.textContent);
        }
        boxes.push([b, t.textContent]);
      }
    }
    if (part === 7) {
      const grid = one("#dimension .matrix svg");
      const full = grid.querySelector('path[opacity="1"]');
      const legend = getComputedStyle(one("#dimension .key")).backgroundImage;
      check(
        grid.viewBox.baseVal.width === 106 &&
          full.getAttribute("d").includes("M0 0h1v1h-1z") &&
          legend.includes(getComputedStyle(full).fill) &&
          legend.includes(getComputedStyle(grid.querySelector("rect")).fill),
        "Gram colour",
      );
    }
  }
  function set(fields) {
    for (const [key, v] of Object.entries(fields)) {
      const e = select(key);
      e.value = v;
      check(e.selectedIndex >= 0, "missing option " + key + " " + v);
      e.dispatchEvent(new Event("change", { bubbles: true }));
    }
    inspect();
  }
  function reveal() {
    const button = root.querySelector(".reveal-answer");
    check(Boolean(button) && seen().includes("Predict first"), "prediction prompt");
    button?.click();
    check(!seen().includes("Predict first"), "reveal");
    inspect();
  }
  inspect();
  for (const el of root.querySelectorAll("select")) {
    for (const opt of el.options) set({ [el.id.slice(4)]: opt.value });
    reset();
  }
  for (const extreme of [0, -1]) {
    for (const e of root.querySelectorAll("select")) {
      if (!e.disabled) set({ [e.id.slice(4)]: Array.from(e.options).at(extreme).value });
    }
    reset();
  }
  const data = WK.data("lab");
  const pct = (v) => (100 * v).toFixed(1) + "%";
  const fixed = (v, d = 3) => v.toFixed(d);
  switch (part) {
    case 1:
      set({ d: 2 });
      check(values()[0] === "3", "2D hits");
      set({ d: 100 });
      check(
        values()[0] === "6" && seen().includes("461 inside") && seen().includes("455"),
        "hidden hits",
      );
      break;
    case 2:
      set({ law: "Gaussian", units: "Raw", d: 64, n: 8 });
      const first = values();
      set({ n: 2048 });
      check(
        +values()[0] <= +first[0] && +values()[1] >= +first[1] && values()[2] === first[2],
        "query range",
      );
      set({ units: "Normalised" });
      check(
        values()[0] === fixed(data.grid["Gaussian/64"].extremes[2048][0] / Math.sqrt(128)),
        "scaled distance",
      );
      set({ law: "Bits", d: 4 });
      check(values()[0] === "0.000" && values()[3] === "100.0%", "duplicate");
      break;
    case 3:
      set({ source: "Equal", d: 256 });
      check(values()[3] === "159 / 159", "rank cap");
      set({ source: "Correlated", rho: 0.5 });
      check(values()[0] === fixed(256 / (1 + 255 * 0.25), 2), "correlation");
      set({ source: "Digits", units: "Raw" });
      const before = values();
      set({ units: "Standardised" });
      check(+values()[1] < +before[1] && +values()[2] > +before[2], "Digits reversal");
      break;
    case 4:
      set({ law: "t(5)", d: 16 });
      check(values()[0] === fixed(Math.sqrt(10 / 32)), "fourth moment");
      set({ law: "t(3)", n: 4096 });
      check(values()[0] === "Infinite" && seen().includes("No finite"), "infinite variance");
      break;
    case 5:
      set({ d: 8, a: 0.6, unit: 0 });
      set({ d: 512 });
      check(root.querySelectorAll("line[stroke-dasharray]").length === 4, "three peaks");
      set({ unit: 1 });
      check(root.querySelectorAll("line[stroke-dasharray]").length === 2, "normalised peaks");
      check(
        data.grid["0.6/512/1"].every((r) => Math.abs(r.cv - 1 / Math.sqrt(512)) < 0.003),
        "normalised spread",
      );
      break;
    case 6:
      set({ q: 42, k: 5, m: 2048, mode: "Noise" });
      const a = values();
      check(
        a[0] === "1" &&
          a[2] === "0 / 5" &&
          a[3] === "60.0%" &&
          root.querySelectorAll(".digits svg").length === 6,
        "correct vote",
      );
      set({ q: 1 });
      check(values()[0] === "6" && parseFloat(values()[1]) > parseFloat(a[1]), "changed vote");
      set({ mode: "Repeat", m: 0 });
      const b = values();
      set({ m: 4096 });
      check(values().join() === b.join() && word().includes("65 copies"), "repetition");
      break;
    case 7:
      set({ m: 0, factor: 1 });
      const clean = parseFloat(values()[3]);
      for (const factor of [0.0625, 0.25, 1, 4, 16]) {
        set({ m: 1024, factor });
        check(
          parseFloat(values()[3]) < clean &&
            values()[3] === pct(data.grid[1024].scores[factor].accuracy),
          "retuning",
        );
      }
      break;
    case 8:
      set({ name: "Digits", init: "Uniform", seed: 0, k: 8, m: 0 });
      const pair = data.grid["Digits/8/0/Uniform"][0];
      check(
        values()[1] === pair.map((x) => pct(x.accuracy)).join(" → ") && +values()[2] > 0,
        "paired run",
      );
      set({ name: "Wine", k: 32, m: 128 });
      const scores = () => values()[1].split(" → ").map(parseFloat);
      check(scores()[0] > scores()[1], "Wine seed 0");
      set({ seed: 1 });
      check(scores()[1] > scores()[0], "Wine seed 1");
      break;
    case 9:
      reveal();
      const gain = () => parseFloat(values()[0]);
      check(gain() > 0, "selection");
      set({ name: "Weak signal", m: 0, method: "PCA", model: "Logistic" });
      reveal();
      const loss = gain();
      set({ method: "Standardise" });
      reveal();
      check(loss < 0 && gain() > 0, "low variance label");
      break;
    default:
      check(false, "part number");
  }
  reset();
  check(
    start === values().join("|") && (!select("method") || !!root.querySelector(".reveal-answer")),
    "reset",
  );
  const cover = one("main img[src*='cover.png']");
  await cover?.decode();
  check(cover?.naturalWidth === 1200 && cover?.naturalHeight === 630, "cover dimensions");
  check(Math.abs(cover.width / cover.height - 1200 / 630) < 0.02, "cover fit");
  check(document.documentElement.scrollWidth <= innerWidth, "page overflow");
  check(
    all("main .cell-code").some((e) => e.getBoundingClientRect().height > 0),
    "visible Python",
  );
  check(
    all("main .cell-output").some((e) => e.innerText.trim()),
    "cell output",
  );
  check(!one("mjx-merror,.cell-output-error,.cell-output-stderr"), "math or code error");
  check(
    !/\{python\}|\{\{<|@setup|@lab|Traceback|\$\$/.test(one("main").innerText),
    "source leakage",
  );
  const math = all("main mjx-container");
  check(math.length > 0, "math typesetting");
  const main = one("main").getBoundingClientRect();
  for (const el of [...math, ...all("main pre,main table")]) {
    if (!el.offsetWidth) continue;
    const b = el.getBoundingClientRect();
    check(
      el.scrollWidth <= el.clientWidth + 4 && b.right <= main.right + 3 && b.left >= main.left - 3,
      "wide " + el.tagName + " " + el.textContent.trim().slice(0, 18),
    );
  }
  const nav = all(".series-nav-bottom a").map((a) => a.pathname);
  check(nav.length === (part === 1 || part === 9 ? 2 : 3), "navigation");
  return {
    part,
    theme: document.body.className.includes("quarto-dark") ? "dark" : "light",
    width: innerWidth,
    count,
    maxHeight,
    math: math.length,
    nav,
    start,
    fails: fails.slice(0, 10),
  };
})();
