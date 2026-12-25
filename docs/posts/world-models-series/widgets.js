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

  // A guess loads a reproducible example. Free exploration never requires a guess.
  const tasks = {
    cover: {
      question:
        "The sign says row 2. The opening is in row 5. On which move of U R D D will the model first be wrong?",
      settings: [0, 1, 2],
      answers: [
        ["Move 1", "Up stays on the left of the wall. Both paths reach (4, 2)."],
        [
          "Move 2",
          "Right is the first attempt to cross. The model crosses, but the robot stays at (4, 2).",
          true,
        ],
        [
          "Move 4",
          "By the last move the robot has already missed the crossing. Follow the two dots back to the first attempt to cross.",
        ],
      ],
    },
    moves: {
      question:
        "The table expects a wall at row 5. The building has a door there. What happens on the third move of D D R U?",
      settings: [1, 3],
      answers: [
        [
          "Both cross",
          "Only the building has a gap in row 5. The table still returns the starting square for this move.",
        ],
        [
          "Only the robot",
          "The table predicts a blocked move at (4, 5). The robot reaches (5, 5).",
          true,
        ],
        [
          "Only the model",
          "That happens at the old door in row 2. This route reaches the new door.",
        ],
      ],
    },
    drift: {
      question:
        "The model multiplies speed by 1.10. Starting at position 0 with speed 1, when does the first position error appear?",
      settings: [1.1, 2, 0],
      answers: [
        [
          "Tick 1",
          "The old speed moves the cart by 1. The new speed is wrong, but has yet to move the cart.",
        ],
        [
          "Tick 2",
          "The second tick adds 1.10 to the first metre. The model reaches 2.10 and the cart reaches 2.",
          true,
        ],
        [
          "Never",
          "Restarting from measurements would hide the mistake. A rollout reuses the erroneous speed.",
        ],
      ],
    },
    gradient: {
      question:
        "The model thinks the motor gain is −2. The motor gain is +2. After a step of size 0.20, which cost falls?",
      settings: [1, 0.2],
      answers: [
        [
          "Both",
          "The update sends a negative command. The model predicts forward motion, but the cart moves away.",
        ],
        [
          "Model only",
          "The weight changes from 0.25 to −0.35. The motor cost rises from 0.125 to 1.445.",
          true,
        ],
        [
          "Neither",
          "Subtracting the gradient moves the weight downhill on the model curve. Its cost falls from 1.125 to 0.045.",
        ],
      ],
    },
    camera: {
      question:
        "The previous pixel was −1 and the current pixel is 0. Which pulse keeps the cart at 0 for one more tick?",
      settings: [0, -1, 0],
      answers: [
        [
          "−1",
          "The cart moved one pixel to the right. Subtract one from its speed before it moves again.",
          true,
        ],
        ["0", "Zero pulse keeps the current speed. The cart would reach +1."],
        ["+1", "That pulse doubles the speed. The cart would reach +2."],
      ],
    },
    mixture: {
      question:
        "Three quarters of the carts go right. The tracks are at −2 and +2 metres. Where should the catcher wait?",
      settings: [0.75, 1],
      answers: [
        ["−2 m", "The left track receives only one cart in four on average."],
        ["+1 m", "That is the mean reading. No track passes through the mean."],
        [
          "+2 m",
          "The right track has probability 0.75. The mean reading falls between tracks.",
          true,
        ],
      ],
    },
    transfer: {
      question:
        "A line fits the first three commands perfectly. Which cap will that line choose to serve bays 1, 2 and 3?",
      settings: [3, 0],
      answers: [
        ["Cap 1", "The line predicts misses at bays 2 and 3. Their squared errors add to 5."],
        [
          "Cap 2",
          "This is the best cap on the motor. The line has never seen the cut-out and predicts one miss with this cap.",
        ],
        [
          "Cap 3",
          "The line extrapolates to 3 metres, giving zero predicted error. The actual motor trips at that command.",
          true,
        ],
      ],
    },
    tree: {
      question:
        "A policy independently chooses right with probability 0.8 on both ticks. How often does it reach +2?",
      settings: [0.8, 0],
      answers: [
        ["40%", "The second move also has an 80% chance of going right. Multiply 0.8 by 0.8."],
        ["64%", "Only RR pays. Its probability is 0.8 × 0.8 = 0.64.", true],
        ["80%", "That is the chance of one right move. The second can still undo the first."],
      ],
    },
    lamp: {
      question:
        "The light is worth two camera units. Which bay looks closer to the bright right bay?",
      settings: [0, 2],
      answers: [
        [
          "Left · lit",
          "The camera charges 1 for the wrong bay and 4 for the missing light. Delivery still rewards the right bay.",
          true,
        ],
        [
          "Right · dark",
          "That is the right delivery. The camera also charges for the missing light.",
        ],
        [
          "Tie",
          "The errors tie when the light is worth one camera unit. Try reducing the brightness.",
        ],
      ],
    },
  };

  const button = (text, onclick) => el("button", { type: "button", text, onclick });
  function challenge(task, load) {
    const feedback = el("div", { role: "status" });
    const choices = el("div", { class: "wm-actions" });
    const buttons = task.answers.map(([text, reason, correct], i) => {
      const b = button(text, () => {
        load(task.settings);
        buttons.forEach((other, j) => other.setAttribute("aria-pressed", String(i === j)));
        feedback.replaceChildren(
          el("strong", { text: correct ? "Correct. " : "Try again. " }),
          reason,
        );
      });
      b.setAttribute("aria-pressed", "false");
      return b;
    });
    choices.append(...buttons);
    return {
      root: el(
        "div",
        { class: "wm-task" },
        el("p", {}, el("strong", { text: "Predict first. " }), task.question),
        choices,
        feedback,
      ),
      clear() {
        feedback.replaceChildren();
        buttons.forEach((b) => b.setAttribute("aria-pressed", "false"));
      },
    };
  }

  function experiment(id, title, inputs, metrics, paint) {
    WK.mount("wm-" + id, (root) => {
      const f = frame({ title });
      const plot = svg(360, 192, { "aria-label": title });
      plot.style.maxWidth = "29rem";
      plot.style.margin = "auto";
      const controls = inputs.map((o) =>
        o.options ? toggle({ ...o, onchange: changed }) : slider({ ...o, oninput: changed }),
      );
      const tiles = metrics.map((label) => stat({ label }));
      const actions = el("div", { class: "wm-actions" });
      const log = el("div");
      const reading = el("div", { class: "wm-reading", role: "status" });
      const reset = button("Reset", () => load(inputs.map((o) => o.value)));
      const task = tasks[id] && challenge(tasks[id], load);
      const headerActions = el("div", { class: "wm-actions" }, reset);
      f.root.querySelector(".widget-badge").replaceWith(headerActions);
      function showResults(visible) {
        for (const part of [reset, f.controls, f.body, f.stats, f.note]) part.hidden = !visible;
      }
      if (task) {
        task.root.id = "wm-predict-" + id;
        f.controls.before(task.root);
        const mode = button("Explore", () => {
          task.root.hidden = !task.root.hidden;
          mode.textContent = task.root.hidden ? "Predict" : "Explore";

          task.clear();
          showResults(task.root.hidden);
        });
        mode.setAttribute("aria-controls", task.root.id);

        headerActions.prepend(mode);
        showResults(false);
      }
      f.controls.append(...controls.map((c) => c.root));
      f.body.append(plot, actions, log, reading);
      f.stats.append(...tiles.map((t) => t.root));
      root.append(f.root);

      let samples = [];
      let training = null;
      const get = (i) => controls[i].get();
      const go = (index, value) => controls[index].set(value);
      let next;
      if (id === "cover" || id === "moves" || id === "backup") {
        const index = id === "cover" ? 2 : 1;
        next = button(id === "backup" ? "Next update" : "Next move", () =>
          go(index, get(index) + 1),
        );
        actions.append(
          button("Start", () => go(index, 0)),
          next,
        );
      }
      if (id === "camera")
        actions.append(button("Brake using model", () => go(1, get(2) ? 0 : get(0) ? 1 : -1)));
      if (id === "mixture")
        actions.append(
          button("Run 20 trips", () => {
            samples = range(20).map(() => Math.random());
            changed();
          }),
        );
      if (id === "tree") {
        function train(steps) {
          const p = get(0);
          if (p === 0 || p === 1) return;
          let w = Math.log(p / (1 - p));
          const sign = get(1) ? -1 : 1;
          for (let i = 0; i < steps; i++) {
            const q = 1 / (1 + Math.exp(-sign * w));
            w += sign * 2 * q * q * (1 - q);
          }
          controls[0].set(1 / (1 + Math.exp(-w)), true);
          training = { steps, before: p };
          task.clear();
          draw();
        }
        actions.append(
          button("Train 1 step", () => train(1)),
          button("Train 20 steps", () => train(20)),
        );
      }

      function changed() {
        training = null;
        task?.clear();
        draw();
      }
      function load(settings) {
        showResults(true);
        samples = [];
        settings.forEach((value, i) => controls[i].set(value, true));
        changed();
      }
      function draw() {
        plot.replaceChildren();
        const [values, note, explanation = ""] = paint(plot, ...controls.map((c) => c.get()));
        tiles.forEach((t, i) => t.set(String(values[i])));
        f.note.textContent = note;
        reading.textContent = explanation;
        if (training) {
          const unit = training.steps === 1 ? "update" : "updates";
          reading.textContent =
            training.steps +
            " " +
            unit +
            " · P(right) changed from " +
            training.before.toFixed(4) +
            " to " +
            get(0).toFixed(4) +
            ". " +
            explanation;
        }
        if (id === "backup") next.disabled = get(1) === 3;
        if (id === "cover" || id === "moves") {
          const n = get(controls.length - 1);
          next.disabled = n === 4;
          const letters = routes[get(0)];
          const model = trace(id === "cover" ? openings[get(0)] : 2, letters);
          const real = trace(id === "cover" ? openings[get(1)] : 5, letters);
          log.className = "wm-log";
          log.replaceChildren(
            ...range(4).map((i) =>
              el("span", {
                "aria-current": n === i + 1 ? "step" : null,
                text:
                  i +
                  1 +
                  " · " +
                  letters[i] +
                  (i < n
                    ? "\n" + position([model[i + 1]]) + "\n" + position([real[i + 1]])
                    : "\n—\n—"),
              }),
            ),
          );
          reading.textContent = "Move log · Model position first, observed position second.";
        }
        if (id === "mixture") {
          const branch = samples.map((u) => Number(u < get(0)));
          const caught = branch.filter((side) => side === get(1)).length;
          log.className = branch.length ? "wm-trials" : "";
          log.replaceChildren(
            ...branch.map((side) =>
              el("span", { class: side === get(1) ? "caught" : "", text: side ? "R" : "L" }),
            ),
          );
          reading.textContent =
            "Expected catches per 20 trips · " +
            (20 * (get(1) ? get(0) : 1 - get(0))).toFixed(0) +
            (branch.length
              ? ". Caught " +
                caught +
                " of 20. Highlighted letters mark catches. Moving the slider reuses these draws."
              : ". Run a batch to compare.");
        }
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
    [
      scale("Speed multiplier", 0.8, 1.2, 0.01, 1.1, fixed),
      scale("Ticks", 1, 15, 1, 10),
      choice("Input", ["Rollout", "Measured state"]),
    ],
    ["Predicted · m", "Observed · m", "Error · m"],
    (plot, a, n, measured) => {
      const predicted = [0];
      for (let i = 0; i < n; i++) predicted.push(measured ? i + 1 : predicted[i] + a ** i);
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
        measured
          ? "The measured speed resets to 1. The model predicts a speed of " +
            fixed(a) +
            " but the position curves coincide."
          : "Tick " +
            n +
            " · " +
            fixed(predicted[n - 1]) +
            " m + " +
            fixed(a ** (n - 1)) +
            " m ≈ " +
            fixed(end) +
            " m. The next speed estimate is " +
            fixed(a ** n) +
            ".",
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
        "Weight · 0.25 − " +
          fixed(eta) +
          " × (" +
          fixed(grad) +
          ") = " +
          fixed(w) +
          ". Model position " +
          fixed(b * w) +
          ". Motor position " +
          fixed(2 * w) +
          ".",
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
        "Actual speed " +
          speed +
          " plus pulse " +
          u +
          " gives " +
          actual +
          ". " +
          (actual === 0
            ? "The cart stops."
            : Math.abs(actual) === 2
              ? "The pulse doubled the speed."
              : "The cart is still moving."),
      ];
    },
  );

  experiment(
    "mixture",
    "A forecast for two tracks",
    [
      scale("Right exit probability", 0, 1, 0.05, 0.5, fixed),
      choice("Catcher", ["Left", "Right"], 1),
    ],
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
    [scale("Command cap", 1, 3, 1, 3), choice("Model", ["Line", "Bench data"])],
    ["Model MSE", "Motor MSE"],
    (plot, c, bench) => {
      let model = 0,
        motor = 0;
      for (let g = 1; g <= 3; g++) {
        const u = Math.min(g, c),
          real = u > 2 ? 0 : u,
          forecast = bench ? real : u,
          y = 44 + (g - 1) * 51;
        model += (g - forecast) ** 2;
        motor += (g - real) ** 2;
        plot.append(
          label(36, y + 5, "Bay " + g),
          line(90, y, 330, y),
          line(90 + 80 * g, y - 18, 90 + 80 * g, y + 18, "ink", 2),
          dot(90 + 80 * forecast, y - 7, "c1", 6),
          dot(90 + 80 * real, y + 7, "c2", 6),
        );
      }
      for (let i = 0; i <= 3; i++) plot.append(label(90 + i * 80, 181, i));
      plot.append(label(126, 16, "Model", "c1"), label(256, 16, "Motor", "c2"));
      return [
        [(model / 3).toFixed(3), (motor / 3).toFixed(3)],
        "Ticks mark requested metres. Each pair of dots shows where the cart stops.",
        (bench
          ? "With command 3 recorded, the model selects cap 2."
          : "The fitted line selects cap 3.") +
          " At cap " +
          c +
          " the motor’s three squared errors are " +
          [1, 2, 3].map((g) => (g - (Math.min(g, c) === 3 ? 0 : Math.min(g, c))) ** 2).join(", ") +
          ".",
      ];
    },
  );

  experiment(
    "tree",
    "Weight the four futures",
    [
      scale("Probability of right", 0, 1, "any", 0.5, (p) => p.toFixed(4)),
      choice("Goal", ["+2", "−2"]),
    ],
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
          label(307, y + 5, mass[i].toFixed(4), colour),
        );
      }
      for (const [x, y, t] of [
        [25, 93, "0"],
        [110, 48, "+1"],
        [110, 138, "−1"],
      ])
        plot.append(dot(x, y, "ink", 16), label(x, y + 5, t, "paper", 14));
      return [
        [(q * q).toFixed(4), left ? "LL" : "RR", "1"],
        "The highlighted path earns 1. The four numbers are path probabilities under the policy.",
        "Success · " +
          q.toFixed(4) +
          " × " +
          q.toFixed(4) +
          " ≈ " +
          (q * q).toFixed(4) +
          ". Weight gradient " +
          ((left ? -1 : 1) * 2 * q * q * (1 - q)).toFixed(4) +
          "." +
          (p === 0 || p === 1
            ? " At this limit the gradient is zero. Move the slider away from the endpoint to train."
            : ""),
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
        "Camera costs · left 1² = 1, right " +
          fixed(brightness) +
          "² ≈ " +
          fixed(brightness ** 2) +
          ". " +
          (inspect
            ? "Position ignores the lamp, so it sends an inspector to the dark bay."
            : "Position alone identifies the delivery bay."),
      ];
    },
  );

  experiment(
    "backup",
    "How far does the reward travel?",
    [choice("Crossing in the model", ["Open", "Blocked"]), scale("Updates", 0, 3, 1, 0)],
    ["Value of first move", "Crossing value"],
    (plot, blocked, count) => {
      const states = trace(2, routes[0]);
      const values = [0, 0, 0, 1];
      const x = (i) => 42 + 92 * i;
      let equation =
        "Only the last move has earned a reward. The other three values start at zero.";
      for (let step = 1; step <= count; step++) {
        const i = 3 - step;
        const successor = i === 1 && blocked ? i : i + 1;
        const best = values[successor];
        values[i] = 0.9 * best;
        equation =
          "Update " +
          step +
          " at " +
          position([states[i]]) +
          " · 0.9 × " +
          best.toFixed(3) +
          " = " +
          values[i].toFixed(3) +
          ".";
        if (i === 1 && blocked) equation += " The robot stays at (4, 2).";
      }
      for (let i = 0; i < 4; i++) {
        const active = i === 3 - count;
        const fill = active ? "c1" : "muted";
        const y = 134 - values[i] * 80;
        plot.append(
          label(x(i), 18, position([states[i]])),
          label(x(i), 40, ["Up", "Right", "Down", "Down"][i], fill),
          h("rect", { x: x(i) - 24, y, width: 48, height: Math.max(2, 134 - y), fill, rx: 2 }),
          label(x(i), 157, values[i].toFixed(3), active ? "c1" : "ink", 16),
        );
        if (i < 3)
          plot.append(
            label(
              x(i) + 46,
              97,
              blocked && i === 1 ? "×" : "←",
              blocked && i === 1 ? "c2" : "ink",
              22,
            ),
          );
      }
      plot.append(label(180, 185, "Credit moves from the last action to the first", "muted", 13));
      return [
        [values[0].toFixed(3), values[1].toFixed(3)],
        "The bars show values along the upper route. Changing the crossing repeats the updates from the original estimates.",
        equation,
      ];
    },
  );

  experiment(
    "noise",
    "When should the robot reverse the sign?",
    [scale("Sign reliability", 0, 1, 0.05, 0.8, fixed)],
    ["Follow", "Reverse", "Ignore"],
    (plot, r) => {
      const rates = [r, 1 - r, 0.5];
      rates.forEach((v, i) => {
        const y = 32 + 51 * i;
        plot.append(
          label(40, y + 5, ["Follow", "Reverse", "Ignore"][i]),
          h("rect", {
            x: 89,
            y: y - 12,
            width: 250,
            height: 24,
            rx: 4,
            fill: "muted",
            "fill-opacity": 0.1,
          }),
          h("rect", {
            x: 89,
            y: y - 12,
            width: 250 * v,
            height: 24,
            rx: 4,
            fill: v === Math.max(...rates) ? "c1" : "muted",
          }),
        );
      });
      plot.append(
        line(214, 10, 214, 155, "ink"),
        label(99, 179, "0%"),
        label(214, 179, "50%"),
        label(331, 179, "100%"),
      );
      return [
        rates.map((v) => Math.round(v * 100) + "%"),
        "A fixed upper route wins half the time because both openings are equally likely.",
        r === 0.5
          ? "The sign carries no information about the opening. All three rules tie."
          : r > 0.5
            ? "Follow the sign. Its chance of being correct exceeds one half."
            : "Reverse the sign. Its mistakes are more predictable than a coin flip.",
      ];
    },
  );

  // Rounded checkpoints printed by the NumPy fit in the lab.
  experiment(
    "retention",
    "Follow the cue through blank frames",
    [
      choice("Weights", ["Fitted", "Initial", "Erased"]),
      scale("Blank frames", 1, 12, 1, 8),
      choice("Readout", ["Full precision", "Round to 0.01"]),
    ],
    ["Upper cue", "Lower cue", "Route success"],
    (plot, mode, n, rounded) => {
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
      const raw = memory.at(-1),
        h = rounded ? Math.round(100 * raw) / 100 : raw;
      return [
        [(-h).toFixed(4), h.toFixed(4), h > 0 ? "100%" : "50%"],
        "Input weight " +
          w +
          ", recurrent weight " +
          r +
          ". Positive memory selects the lower route. Ties select the upper route.",
        "The lower sign leaves " +
          raw.toFixed(5) +
          " in memory. The controller reads " +
          h.toFixed(rounded ? 2 : 5) +
          ". " +
          (h === 0
            ? "Both signs now trigger the upper route."
            : "The signs still select different routes."),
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
    actions.className = "wm-actions";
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
      const focus =
        phase === "play"
          ? actions.querySelector("button[data-key='" + letter + "']")
          : actions.firstChild;
      focus.focus({ preventScroll: true });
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
            actions.firstChild.focus({ preventScroll: true });
          }),
        );
      } else if (phase === "cue") {
        message.textContent = "Opening in row " + door + ".";
        actions.append(
          button("Hide cue", () => {
            phase = "play";
            draw();
            actions.firstChild.focus({ preventScroll: true });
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
        const solution = routes[openings.indexOf(door)];
        const miss = Array.from(letters).findIndex((a, i) => a !== solution[i]);
        const hit = points.findIndex(
          ([x, y], i) => i > 0 && x === points[i - 1][0] && y === points[i - 1][1],
        );
        f.note.textContent =
          miss < 0
            ? "All four moves match the shortest route. Try the other opening in Compare routes."
            : "First different move · " +
              (miss + 1) +
              ". You chose " +
              letters[miss] +
              ". The only winning route is " +
              solution +
              "." +
              (hit > 0 ? " Move " + hit + " was blocked." : " No spare move remains for a detour.");
        actions.append(
          button("Retry row", () => {
            letters = "";
            phase = "cue";
            draw();
            actions.firstChild.focus({ preventScroll: true });
          }),
          button("New trial", () => {
            reset();
            actions.firstChild.focus({ preventScroll: true });
          }),
        );
      }
    }
    f.controls.append(mode.root, route.root, opening.root);
    f.body.append(plot, message, actions);
    root.append(f.root);
    reset();
  });
})();
