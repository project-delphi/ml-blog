"use strict";

(() => {
  const { h, el, svg, frame, slider, toggle, stat } = WK;
  const range = (n) => Array.from({ length: n }, (_, i) => i);
  const fixed = (n) => n.toFixed(2);
  const line = (x1, y1, x2, y2, stroke = "rule", width = 1) =>
    h("line", { x1, y1, x2, y2, stroke, "stroke-width": width });
  const label = (x, y, text, fill = "ink", size = 15) =>
    h("text", { x, y, fill, "font-size": size, "text-anchor": "middle" }, String(text));
  const dot = (cx, cy, fill, r = 5) => h("circle", { cx, cy, r, fill });
  const path = (xy, stroke, width = 3) =>
    h("polyline", {
      points: xy.map((p) => p.join(",")).join(" "),
      fill: "none",
      stroke,
      "stroke-width": width,
      "stroke-linejoin": "round",
      "stroke-linecap": "round",
    });
  const choice = (label, names, value = 0) => ({
    label,
    options: names.map((label, value) => ({ label, value })),
    value,
  });
  const scale = (label, min, max, step, value, fmt = String) => ({
    label,
    min,
    max,
    step,
    value,
    fmt,
  });

  // Each drawing reads the current controls, including on its initial render.
  function experiment(id, title, inputs, metrics, paint) {
    WK.mount("wm-" + id, (root) => {
      const f = frame({ title });
      const plot = svg(360, 192, { "aria-label": title });
      plot.style.maxWidth = "34rem";
      plot.style.margin = "auto";
      const controls = inputs.map((o) =>
        o.options ? toggle({ ...o, onchange: draw }) : slider({ ...o, oninput: draw }),
      );
      const tiles = metrics.map((label) => stat({ label }));
      f.controls.append(...controls.map((c) => c.root));
      f.body.append(plot);
      f.stats.append(...tiles.map((t) => t.root));
      f.note.setAttribute("aria-live", "polite");
      root.append(f.root);
      function draw() {
        plot.replaceChildren();
        const [values, note] = paint(plot, ...controls.map((c) => c.get()));
        tiles.forEach((t, i) => t.set(String(values[i])));
        f.note.textContent = note;
      }
      draw();
    });
  }

  const dirs = { U: [0, -1], D: [0, 1], L: [-1, 0], R: [1, 0] };
  const routes = ["URDD", "DDRU"];
  const openings = [2, 5];
  function trace(door, letters) {
    const points = [[4, 3]];
    for (const letter of letters) {
      const [x, y] = points.at(-1),
        [dx, dy] = dirs[letter];
      const blocked = 2 * x + dx === 9 && y !== door;
      points.push(
        blocked ? [x, y] : [Math.max(1, Math.min(8, x + dx)), Math.max(1, Math.min(6, y + dy))],
      );
    }
    return points;
  }
  const position = (points) => "(" + points.at(-1).join(", ") + ")";
  function board(plot, offset, door, points, colour, title) {
    const X = (x) => offset + 18 + (x - 1) * 20,
      Y = (y) => 44 + (y - 1) * 20;
    plot.append(label(offset + 88, 18, title, colour));
    for (const x of range(8))
      for (const y of range(6)) {
        plot.append(
          h("rect", {
            x: X(x + 1) - 9,
            y: Y(y + 1) - 9,
            width: 18,
            height: 18,
            fill: "muted",
            "fill-opacity": 0.12,
          }),
        );
      }
    for (let row = 1; row <= 6; row++) {
      if (row !== door)
        plot.append(line(X(4.5), Y(row) - 10, X(4.5), Y(row) + 10, door ? "ink" : "muted", 3));
    }
    plot.append(
      path(
        points.map(([x, y]) => [X(x), Y(y)]),
        colour,
      ),
      h("rect", {
        x: X(5) - 6,
        y: Y(4) - 6,
        width: 12,
        height: 12,
        fill: "none",
        stroke: "ink",
        "stroke-width": 2,
        transform: "rotate(45 " + X(5) + " " + Y(4) + ")",
      }),
      dot(X(points.at(-1)[0]), Y(points.at(-1)[1]), colour),
    );
  }
  function compare(plot, belief, door, route, n) {
    const actions = routes[route].slice(0, n);
    const a = trace(openings[belief], actions),
      b = trace(openings[door], actions);
    board(plot, 0, openings[belief], a, "c1", "Model");
    board(plot, 184, openings[door], b, "c2", "Building");
    plot.append(label(180, 181, actions.split("").join("  ") || "Start"));
    const miss = a.findIndex(([x, y], i) => x !== b[i][0] || y !== b[i][1]);
    return [
      [position(a), position(b)],
      "Route " +
        routes[route] +
        ". " +
        (miss < 0 ? "The positions agree so far." : "First disagreement on move " + miss + ".") +
        " The diamond marks the goal.",
    ];
  }
  const doorControl = choice("Actual opening", ["2", "5"]);
  const routeControl = choice("Route", ["Upper", "Lower"]);
  const ticks = scale("Moves", 0, 4, 1, 4);
  experiment(
    "cover",
    "Which route does the sign suggest?",
    [choice("Sign", ["2", "5"]), doorControl, ticks],
    ["Predicted", "Observed"],
    (plot, sign, door, n) => compare(plot, sign, door, sign, n),
  );
  experiment(
    "moves",
    "Test the table fitted in row 2",
    [routeControl, ticks],
    ["Predicted", "Observed"],
    (plot, route, n) => compare(plot, 0, 1, route, n),
  );

  experiment(
    "drift",
    "How far does the cart travel?",
    [scale("Speed multiplier", 0.8, 1.2, 0.01, 1.1, fixed), scale("Ticks", 1, 15, 1, 10)],
    ["Predicted · m", "Observed · m", "Error · m"],
    (plot, a, n) => {
      const predicted = [0];
      for (let i = 0; i < n; i++) predicted.push(predicted[i] + a ** i);
      const end = predicted[n],
        top = Math.max(n, end);
      const X = (i) => 36 + (265 * i) / n,
        Y = (v) => 160 - (126 * v) / top;
      for (const v of [0, top / 2, top])
        plot.append(line(34, Y(v), 301, Y(v)), label(16, Y(v) + 4, v.toFixed(1), "muted", 12));
      plot.append(
        path(
          predicted.map((p, i) => [X(i), Y(p)]),
          "c1",
        ),
        line(36, 160, 301, Y(n), "c2", 2),
        dot(301, Y(end), "c1"),
        label(80, 17, "Prediction", "c1"),
        label(245, 17, "Observation", "c2"),
        label(36, 182, 0),
        label(180, 182, "Tick"),
        label(301, 182, n),
      );
      return [
        [fixed(end), fixed(n), fixed(end - n)],
        "Speeds start at 1. The cart coasts without any further pulses.",
      ];
    },
  );

  experiment(
    "gradient",
    "Update the weight through a frozen model",
    [choice("Model gain", ["+2", "−2"]), scale("Step size", 0, 0.3, 0.01, 0.2, fixed)],
    ["New weight", "Model cost", "Motor cost"],
    (plot, reverse, eta) => {
      const b = reverse ? -2 : 2,
        grad = b * (b * 0.25 - 1),
        w = 0.25 - eta * grad;
      const cost = (gain, x) => 0.5 * (gain * x - 1) ** 2;
      const X = (x) => 32 + (x + 0.7) * 210,
        Y = (y) => 155 - (118 * y) / 3;
      for (const x of [-0.5, 0, 0.5]) plot.append(line(X(x), 22, X(x), 155), label(X(x), 177, x));
      plot.append(line(32, 155, 326, 155));
      for (const [gain, col] of [
        [2, "c2"],
        [b, "c1"],
      ]) {
        plot.append(
          path(
            range(141).map((i) => {
              const x = i / 100 - 0.7;
              return [X(x), Y(cost(gain, x))];
            }),
            col,
          ),
          dot(X(w), Y(cost(gain, w)), col, 6),
        );
      }
      plot.append(
        label(91, 15, "Model", "c1"),
        label(258, 15, "Motor", "c2"),
        line(X(0.25), 28, X(0.25), 155, "muted", 1.5),
      );
      return [
        [fixed(w), cost(b, w).toFixed(3), cost(2, w).toFixed(3)],
        "Gradient " +
          fixed(grad) +
          ". The vertical line marks the initial weight. Dots show cost after the update." +
          (reverse ? "" : " The curves coincide."),
      ];
    },
  );

  experiment(
    "camera",
    "Brake at the centre pixel",
    [
      choice("Approach", ["From left", "From right"]),
      scale("Pulse", -1, 1, 1, -1),
      choice("Predictor", ["Two frames", "One frame"]),
    ],
    ["Predicted pixel", "Observed pixel"],
    (plot, right, u, blind) => {
      const speed = right ? -1 : 1;
      const guess = (blind ? 0 : speed) + u,
        actual = speed + u;
      [-speed, 0, guess, actual].forEach((z, i) => {
        plot.append(
          label(
            45,
            30 + 40 * i,
            ["Previous", "Current", "Predicted", "Observed"][i],
            i === 2 ? "c1" : i === 3 ? "c2" : "ink",
            14,
          ),
        );
        for (let x = -4; x <= 4; x++)
          plot.append(
            h("rect", {
              x: 94 + 28 * (x + 4),
              y: 10 + 40 * i,
              width: 25,
              height: 29,
              rx: 2,
              fill: x === z ? (i === 3 ? "c2" : "c1") : "muted",
              "fill-opacity": x === z ? 1 : 0.12,
            }),
          );
      });
      for (let x = -4; x <= 4; x++) plot.append(label(106 + 28 * (x + 4), 180, x, "muted", 13));
      return [
        [guess, actual],
        blind
          ? "The previous image is visible to us. The predictor sees only the current image and pulse."
          : "The predictor subtracts the previous position to recover speed.",
      ];
    },
  );

  experiment(
    "mixture",
    "A forecast for two tracks",
    [scale("Right exit probability", 0, 1, 0.05, 0.5, fixed)],
    ["Mean · m", "Left exit", "Right exit"],
    (plot, p) => {
      const mean = 4 * p - 2;
      const X = (x) => 180 + 41 * x,
        Y = (y) => 153 - 131 * y;
      const density = (x) => Math.exp(-0.5 * (x / 0.4) ** 2) / (0.4 * Math.sqrt(2 * Math.PI));
      for (let x = -4; x <= 4; x++) plot.append(label(X(x), 176, x, "muted", 13));
      const xy = range(201).map((i) => {
        const x = i / 25 - 4;
        return [X(x), Y((1 - p) * density(x + 2) + p * density(x - 2))];
      });
      plot.append(
        line(16, 153, 344, 153),
        path(xy, "c1"),
        line(X(mean), 22, X(mean), 153, "c2", 2),
        label(X(mean), 15, "Mean", "c2"),
      );
      return [
        [fixed(mean), fixed(1 - p), fixed(p)],
        "The curve shows density per metre. The vertical line marks the mean landing.",
      ];
    },
  );

  experiment(
    "transfer",
    "Compare all three trips",
    [scale("Command cap", 1, 3, 1, 3)],
    ["Model MSE", "Motor MSE"],
    (plot, c) => {
      let model = 0,
        motor = 0;
      for (let g = 1; g <= 3; g++) {
        const u = Math.min(g, c),
          real = u > 2 ? 0 : u,
          y = 44 + (g - 1) * 51;
        model += (g - u) ** 2;
        motor += (g - real) ** 2;
        plot.append(
          label(36, y + 5, "Bay " + g),
          line(90, y, 330, y),
          line(90 + 80 * g, y - 18, 90 + 80 * g, y + 18, "ink", 2),
          dot(90 + 80 * u, y - 7, "c1", 6),
          dot(90 + 80 * real, y + 7, "c2", 6),
        );
      }
      for (let i = 0; i <= 3; i++) plot.append(label(90 + i * 80, 181, i));
      plot.append(label(126, 16, "Model", "c1"), label(256, 16, "Motor", "c2"));
      return [
        [(model / 3).toFixed(3), (motor / 3).toFixed(3)],
        "Ticks mark requested metres. Each pair of dots shows where the cart stops.",
      ];
    },
  );

  experiment(
    "tree",
    "Weight the four futures",
    [scale("Probability of right", 0, 1, 0.05, 0.5, fixed), choice("Goal", ["+2", "−2"])],
    ["Expected reward", "Best sequence", "Search reward"],
    (plot, p, left) => {
      const q = left ? 1 - p : p;
      const mass = [p * p, p * (1 - p), (1 - p) * p, (1 - p) ** 2];
      for (let i = 0; i < 4; i++) {
        const y = 26 + 45 * i,
          mid = i < 2 ? 48 : 138,
          win = i === (left ? 3 : 0);
        const colour = win ? "c1" : "muted";
        plot.append(
          line(25, 93, 110, mid, i < 2 !== Boolean(left) ? "c1" : "rule", 3),
          line(110, mid, 207, y, colour, win ? 4 : 1.5),
          dot(207, y, colour),
          label(240, y + 5, ["RR", "RL", "LR", "LL"][i], colour),
          label(307, y + 5, mass[i].toFixed(3), colour),
        );
      }
      for (const [x, y, t] of [
        [25, 93, "0"],
        [110, 48, "+1"],
        [110, 138, "−1"],
      ])
        plot.append(dot(x, y, "ink", 16), label(x, y + 5, t, "paper", 14));
      return [
        [fixed(q * q), left ? "LL" : "RR", "1"],
        "The highlighted path earns 1. The four numbers are path probabilities under the policy.",
      ];
    },
  );

  experiment(
    "lamp",
    "Choose the better destination",
    [choice("Task", ["Delivery", "Inspection"]), scale("Lamp brightness", 0, 3, 0.25, 2, fixed)],
    ["Camera prefers", "Position prefers", "Reward prefers"],
    (plot, inspect, brightness) => {
      const scores = [1, brightness ** 2];
      for (let i = 0; i < 2; i++) {
        const x = 10 + 176 * i;
        plot.append(
          label(x + 82, 20, i ? "Right · dark" : "Left · lit"),
          h("rect", { x, y: 32, width: 164, height: 80, fill: "muted", "fill-opacity": 0.1 }),
          dot(x + 82, 54, "muted", 13),
          dot(x + 82, 54, "paper", 11),
          h("circle", {
            cx: x + 82,
            cy: 54,
            r: 11,
            fill: "c2",
            "fill-opacity": i ? 0 : brightness / 3,
          }),
          line(x + 18, 93, x + 146, 93, "ink", 2),
          dot(x + 30 + 104 * i, 93, "c1", 10),
          label(x + 82, 136, "Camera   " + fixed(scores[i])),
          label(x + 82, 158, "Position   " + (1 - i)),
          label(x + 82, 180, "Reward   " + (inspect ? 1 - i : i), "c1"),
        );
      }
      return [
        [
          brightness === 1 ? "Tie" : brightness > 1 ? "Left" : "Right",
          "Right",
          inspect ? "Left" : "Right",
        ],
        "Camera and position scores are costs. Lower wins. Reward is higher for the desired outcome.",
      ];
    },
  );

  // Rounded checkpoints printed by the NumPy fit in the lab.
  experiment(
    "retention",
    "Follow the cue through blank frames",
    [choice("Weights", ["Fitted", "Initial", "Erased"]), scale("Blank frames", 1, 12, 1, 8)],
    ["Upper cue", "Lower cue", "Route success"],
    (plot, mode, n) => {
      const [w, r] = [
        [0.7678, 1.8782],
        [0.2, 0.6],
        [0.7678, 0],
      ][mode];
      const memory = [Math.tanh(w)];
      for (let i = 0; i < n; i++) memory.push(Math.tanh(r * memory.at(-1)));
      const X = (i) => 34 + (296 * i) / n,
        Y = (h) => 85 - 65 * h;
      for (const y of [-1, 0, 1]) plot.append(line(34, Y(y), 330, Y(y)), label(16, Y(y) + 4, y));
      for (const sign of [-1, 1]) {
        const values = memory.map((m, i) => [X(i), Y(sign * m)]);
        const col = sign === 1 ? "c2" : "c1";
        plot.append(path(values, col), ...values.map(([x, y]) => dot(x, y, col, 4)));
      }
      plot.append(label(36, 178, "Cue"), label(177, 178, "Blank frames"), label(330, 178, n));
      const h = memory.at(-1);
      return [
        [(-h).toFixed(4), h.toFixed(4), h > 0 ? "100%" : "50%"],
        "Input weight " +
          w +
          ", recurrent weight " +
          r +
          ". Positive memory selects the lower route. Ties select the upper route.",
      ];
    },
  );

  WK.mount("wm-memory", (root) => {
    const f = frame({ title: "Four moves after the sign goes dark" });
    const mode = toggle({ ...choice("Experiment", ["Play", "Compare routes"]), onchange: reset });
    const route = toggle({ ...routeControl, onchange: draw }),
      opening = toggle({ ...doorControl, onchange: draw });
    const plot = svg(360, 192, { "aria-label": "Robot, wall and destination" });
    const actions = el("div", {
      style: { display: "flex", gap: ".4rem", flexWrap: "wrap", justifyContent: "center" },
    });
    const message = el("p", {
      "aria-live": "polite",
      style: { textAlign: "center", fontWeight: "bold" },
    });
    const button = (text, onclick) =>
      el("button", {
        type: "button",
        text,
        onclick,
        style: {
          color: "var(--w-ink)",
          background: "var(--w-paper)",
          padding: ".45rem .65rem",
          border: "1px solid var(--w-muted)",
          borderRadius: ".45rem",
        },
      });
    let phase, door, letters;
    function reset() {
      phase = "ready";
      door = null;
      letters = "";
      draw();
    }
    function step(letter) {
      letters += letter;
      if (letters.length === 4) phase = "done";
      draw();
      if (phase === "play")
        actions.querySelector("button[data-key='" + letter + "']").focus({ preventScroll: true });
    }
    function draw() {
      actions.replaceChildren();
      plot.replaceChildren();
      const comparing = mode.get() === 1;
      route.root.hidden = opening.root.hidden = !comparing;
      if (comparing) {
        const [, note] = compare(plot, route.get(), opening.get(), route.get(), 4);
        message.textContent =
          "Route expects row " +
          openings[route.get()] +
          ". Opening in row " +
          openings[opening.get()] +
          ".";
        f.note.textContent = note;
        return;
      }
      const points = trace(door, letters);
      const visible = phase === "done" || phase === "cue";
      board(
        plot,
        92,
        visible ? door : null,
        points,
        "c1",
        visible ? "Row " + door : "Opening hidden",
      );
      plot.append(label(180, 180, "Moves left · " + (4 - letters.length)));
      f.note.textContent =
        "The dot is the robot. The diamond marks the goal. A grey divider hides the doorway.";
      if (phase === "ready") {
        message.textContent = "The robot starts at (4, 3).";
        actions.append(
          button("Show cue", () => {
            door = Math.random() < 0.5 ? 2 : 5;
            phase = "cue";
            draw();
          }),
        );
      } else if (phase === "cue") {
        message.textContent = "Opening in row " + door + ".";
        actions.append(
          button("Hide cue", () => {
            phase = "play";
            draw();
          }),
        );
      } else if (phase === "play") {
        message.textContent = position(points) + " · " + (letters || "Choose a move");
        for (const [key, name] of Object.entries({ U: "Up", D: "Down", L: "Left", R: "Right" })) {
          const control = button(name, () => step(key));
          control.dataset.key = key;
          actions.append(control);
        }
      } else {
        message.textContent =
          (position(points) === "(5, 4)" ? "Delivered" : "Missed") +
          " · " +
          letters +
          " · " +
          position(points);
        actions.append(button("New trial", reset));
      }
    }
    f.controls.append(mode.root, route.root, opening.root);
    f.body.append(plot, message, actions);
    root.append(f.root);
    reset();
  });
})();
