"use strict";

WK.mount("widget-moe", function (root, WK) {
  const {el, h, lin, fmt} = WK;
  const data = WK.data("moe");
  const colours = ["c1", "c2", "c3", "c4", "c5", "c6", "muted", "ink"];
  const sum = a => a.reduce((x, y) => x + y, 0);
  const average = a => sum(a) / a.length;
  const grid = (lo, hi, n) => Array.from({length: n + 1}, (_, i) => lo + (hi - lo) * i / n);
  const logistic = s => 1 / (1 + Math.exp(-s));
  const normal = (y, m, v) => Math.exp(-0.5 * (y - m) ** 2 / v) / Math.sqrt(2 * Math.PI * v);
  const time = x => {
    const minutes = Math.round(60 * (8 + x));
    return Math.floor(minutes / 60) + ":" + String(minutes % 60).padStart(2, "0") + " am";
  };

  // A fixed model is a one-row version of the posterior sample. Combine
  // the means and gates within a draw before averaging over draws.
  function predict(draws, x) {
    const rows = draws.map(([a, b, v, c, d, u, intercept, slope]) => {
      const p = logistic(intercept + slope * x);
      const m = a + b * x, n = c + d * x;
      return {p, m, n, v, u, mean: p * m + (1 - p) * n};
    });
    const ps = rows.map(r => r.p).sort((a,b) => a - b);
    const quantile = q => ps[Math.round(q * (ps.length - 1))];
    return {x, rows, p: average(ps), lo: quantile(0.05), hi: quantile(0.95),
            mean: average(rows.map(r => r.mean))};
  }

  function density(rows, y) {
    let first = 0, second = 0;
    for (const {p, m, n, v, u} of rows) {
      first += p * normal(y, m, v);
      second += (1 - p) * normal(y, n, u);
    }
    return {y, first: first / rows.length, second: second / rows.length,
            total: (first + second) / rows.length};
  }

  function route(logits, k) {
    const top = logits.map((_, i) => i).sort((a, b) => logits[b] - logits[a]).slice(0, k);
    const raw = logits.map((s, i) => top.includes(i) ? Math.exp(s - logits[top[0]]) : 0);
    const total = sum(raw);
    const weights = raw.map(w => w / total);
    const terms = weights.map((w, i) => w * data.outputs[i]);
    return {weights, terms, output: sum(terms)};
  }

  const frame = WK.frame({title: "Routing and prediction"});
  root.append(frame.root);
  frame.stats.remove();
  const reset = el("button", {type: "button", class: "moe-reset", text: "Reset"});
  frame.root.querySelector(".widget-badge").replaceWith(reset);
  const names = ["Classical", "Neural / LLM", "Bayesian"];
  const tabs = el("div", {role: "tablist", "aria-label": "Mixture model"});
  frame.controls.append(tabs);
  const panels = names.map((name, i) => {
    const id = "moe-" + i;
    const button = el("button", {type: "button", role: "tab", id: id + "-tab",
      "aria-controls": id, text: name, onclick: () => select(i)});
    button.addEventListener("keydown", event => {
      const next = {ArrowRight: (i+1)%3, ArrowLeft: (i+2)%3, Home: 0, End: 2}[event.key];
      if (next !== undefined) {
        event.preventDefault();
        select(next);
        tabs.children[next].focus();
      }
    });
    const panel = el("div", {role: "tabpanel", id, "aria-labelledby": button.id});
    tabs.append(button);
    frame.body.append(panel);
    return i === 1 ? neural(panel) : regression(panel, i === 2);
  });
  function select(index) {
    panels.forEach(({panel}, i) => {
      panel.hidden = i !== index;
      tabs.children[i].setAttribute("aria-selected", String(i === index));
      tabs.children[i].tabIndex = i === index ? 0 : -1;
    });
    frame.note.textContent = panels[index].note;
    reset.onclick = panels[index].reset;
  }
  select(0);

  function regression(panel, bayes) {
    const controls = el("div", {class: "moe-controls"});
    const departure = WK.slider({label: "Departure", min: -2, max: 2, step: 0.1,
      value: 0, fmt: time, oninput: draw});
    controls.append(departure.root);
    const prior = WK.slider({label: "Route 1 at 8 am", min: 5, max: 95, step: 5,
      value: 75, fmt: v => v + "%", oninput: draw});
    const slope = WK.slider({label: "Logit slope", min: -4, max: 4, step: 0.1,
      value: -1.5, fmt: v => v.toFixed(1), oninput: draw});
    const size = WK.toggle({label: "Trips in training sample", value: 40, onchange: draw,
      options: Object.keys(data.fits).map(n => ({label: n, value: Number(n)}))});
    if (bayes) controls.append(size.root);
    else controls.append(prior.root, slope.root);
    const svg = WK.svg(680, 352);
    const summary = el("div", {class: "visually-hidden", "aria-live": "polite"});
    panel.append(controls, svg, summary);
    const X = lin([-2, 2], [46, 414]), Y = lin([0, 35], [216, 41]);
    const G = lin([0, 1], [318, 252]), D = lin([0, 0.18], [454, 656]);

    function label(x, y, text, anchor="start", fill="muted", bold=false) {
      svg.append(h("text", {x, y, text, fill, "text-anchor": anchor,
        "font-weight": bold ? 650 : 400, "font-size": bold ? 14 : 13}));
    }
    function line(x1, y1, x2, y2, stroke="rule", width=1, dash) {
      svg.append(h("line", {x1, y1, x2, y2, stroke, "stroke-width": width,
        "stroke-dasharray": dash}));
    }
    function curve(points, stroke, width, opacity=1, fill="none", alpha=0, clip) {
      svg.append(h("path", {d: "M" + points.map(p => p.join(",")).join("L"),
        stroke, fill, "fill-opacity": alpha, "stroke-width": width, opacity,
        "stroke-linejoin": "round", "clip-path":clip}));
    }
    function draw() {
      const x = departure.get(), p = prior.get()/100;
      const draws = bayes ? data.fits[size.get()] :
        [[10, 1, 6.25, 20, 2, 6.25, Math.log(p/(1-p)), slope.get()]];
      const fit = grid(-2, 2, 80).map(t => predict(draws, t));
      const at = predict(draws, x);
      const pdf = grid(0, 35, 175).map(y => density(at.rows, y));
      // Midpoint quadrature over the right tail, including unplotted times.
      const late = sum(grid(15.05, 74.95, 599).map(y => density(at.rows, y).total)) * 0.1;
      const result = "Route 1 probability " + fmt.pct(at.p,1) +
        (bayes ? ", 90% credible interval from " + fmt.pct(at.lo) + " to " + fmt.pct(at.hi) : "") +
        ", mean " + at.mean.toFixed(2) + " minutes at " + time(x) + ", chance of exceeding 15 minutes " + fmt.pct(late, 1);
      summary.textContent = result;
      WK.clear(svg);
      svg.setAttribute("aria-label", "Journey times, gate and predictive density. " + result);
      label(3, 19, "Minutes", "start", "ink", true);
      ["Route 1", "Route 2", "Mean"].forEach((name, i) => {
        const start = 106 + 108*i, colour = ["c1","c2","ink"][i];
        line(start, 14, start+20, 14, colour, 3);
        label(start+26, 19, name, "start", colour, true);
      });
      label(454, 19, bayes ? "Predictive density" : "Conditional density", "start", "ink", true);
      for (const y of [0, 10, 20, 30]) {
        line(X(-2), Y(y), D(0.18), Y(y));
        label(34, Y(y)+4, y, "end");
      }
      for (const v of [0, 0.08, 0.16]) {
        line(D(v), Y(0), D(v), Y(35));
        label(D(v), 233, String(v), "middle");
      }
      for (const v of [0, 0.5, 1]) {
        line(X(-2), G(v), X(2), G(v));
        label(38, G(v)+4, fmt.pct(v), "end");
      }
      label(46, 242, bayes ? "P(route 1)  ·  90% credible band" : "P(route 1)", "start", "c1", true);
      for (let hour = 6; hour <= 10; hour++) {
        const pos = X(hour-8);
        line(pos,Y(0),pos,Y(35));
        line(pos,G(0),pos,G(1));
        label(pos, 341, hour + " am", "middle");
      }
      if (bayes) {
        svg.append(h("clipPath", {id:"moe-lines"}, h("rect", {
          x:X(-2), y:Y(35), width:X(2)-X(-2), height:Y(0)-Y(35)})));
        for (const [a, b] of data.trips.slice(0, size.get()))
          svg.append(h("circle", {cx:X(a), cy:Y(b), r:2.1, fill:"muted", opacity:0.32}));
        curve([...fit.map(t => [X(t.x), G(t.hi)]),
          ...fit.slice().reverse().map(t => [X(t.x), G(t.lo)])], "none", 0, 1, "c1", 0.19);
      }
      for (const [i,key] of ["m", "n"].entries()) {
        const colour = colours[i];
        for (let j=0; j<draws.length; j+=5) {
          const segment = [fit[0],fit[fit.length-1]].map(t => [X(t.x),Y(t.rows[j][key])]);
          curve(segment, colour, bayes ? 1.25 : 2.6, bayes ? 0.17 : 1, "none", 0, bayes ? "url(#moe-lines)" : null);
        }
        const component = i === 0 ? "first" : "second";
        curve(pdf.map(t => [D(t[component]), Y(t.y)]), colour, 1.6, 1, colour, 0.18);
      }
      curve(fit.map(t => [X(t.x),Y(t.mean)]), "ink", 3);
      curve(fit.map(t => [X(t.x),G(t.p)]), "c1", 2.6);
      curve(pdf.map(t => [D(t.total),Y(t.y)]), "ink", 2.3);
      line(X(x), Y(0), X(x), Y(35), "muted", 1.4, "4 3");
      line(X(x), G(0), X(x), G(1), "muted", 1.4, "4 3");
      line(X(x), Y(at.mean), D(0.18), Y(at.mean), "ink", 1.4, "4 3");
      for (const [cy,fill] of [[Y(at.mean),"ink"],[G(at.p),"c1"]])
        svg.append(h("circle", {cx:X(x),cy,r:5,fill,stroke:"surface","stroke-width":1.5}));
      const stats = [["Route 1",fmt.pct(at.p,1)], ["Mean",at.mean.toFixed(2) + " min"],
        bayes ? ["90% gate interval",fmt.pct(at.lo)+"–"+fmt.pct(at.hi)] :
        ["Route 2",fmt.pct(1-at.p,1)], ["P(time > 15 min)",fmt.pct(late,1)]];
      stats.forEach(([name,value],i) => {
        const y = 258 + 27*i;
        label(454, y, name);
        label(661, y, value, "end", ["c1","ink",bayes ? "c1" : "c2"][i], true);
      });
    }
    draw();
    return {panel, note: bayes ?
      "Dots are trips. Faint lines show 40 draws. The density averages all 200 draws." :
      "The dashed lines mark departure and mean. Shading shows each route’s contribution to the density.",
      reset() {
        departure.set(0,true); prior.set(75,true); slope.set(-1.5,true);
        size.set(40,true); draw();
      }};
  }

  function neural(panel) {
    const k = WK.slider({label: "Top-K", min:1, max:8, step:1, value:2, oninput:draw});
    const fraction = el("strong"), output = el("strong");
    panel.append(el("div", {class:"moe-controls"}, k.root,
      el("div", {class:"moe-result", "aria-live":"polite"}, fraction, output)));
    const table = el("div", {class:"moe-rows"});
    panel.append(table);
    table.append(el("div", {class:"moe-row moe-head"},
      ...["Expert", "Router logit", "Weight", "Value", "Weighted"].map(text => el("span", {text}))));
    const rows = data.logits.map((s, i) => {
      const control = WK.slider({label:"Expert " + (i+1) + " logit", min:-4, max:4,
        value:s, step:"any", oninput:draw});
      // The first logit starts at log(3), off the decimal slider grid.
      const value = el("span"), bar = el("span"), weight = el("span"), term = el("span");
      const row = el("div", {class:"moe-row"},
        el("strong", {text:"E"+(i+1)}), el("div", {class:"moe-logit"}, control.input, value),
        el("div", {class:"moe-weight"}, el("div", {class:"moe-track"}, bar), weight),
        el("span", {text:data.outputs[i]}), term);
      row.style.setProperty("--expert", WK.cssVar(colours[i]));
      table.append(row);
      return {control, value, bar, weight, term, row};
    });
    function draw() {
      const {weights, terms, output: y} = route(rows.map(r => r.control.get()), k.get());
      fraction.textContent = k.get() + "/8 active (" + fmt.pct(k.get()/8, k.get()%2 ? 1 : 0) + ")";
      output.textContent = "Output " + y.toFixed(2);
      rows.forEach((r,i) => {
        const w = weights[i];
        r.row.classList.toggle("active", w > 0);
        r.value.textContent = r.control.get().toFixed(2);
        r.bar.style.width = fmt.pct(w, 4);
        r.weight.textContent = w && w < 0.0005 ? "<0.1%" : fmt.pct(w, 1);
        r.term.textContent = w ? terms[i].toFixed(2) : "—";
      });
    }
    draw();
    return {panel, note: "Ties favour lower indices. Inactive values are hypothetical. We round after summing.",
      reset() {
        rows.forEach((r,i) => r.control.set(data.logits[i],true));
        k.set(2);
      }};
  }
});
