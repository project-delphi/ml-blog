/* Sorting for the big-O table. Pressing a heading puts the smallest first, pressing it
 * again the largest, and a third press brings back the post's own order.
 *
 * Formulas in different letters have no order of their own, so a cost sorts by the value
 * of its formula at SIZES, the numbers that the post prints beside its symbols. The
 * formulas are read from the table, so an edited one needs no change here while it keeps
 * to sums, products, powers such as d^2, brackets, logs such as \log n or \log(nd), and
 * letters that have a size. Any other formula throws an error, as does a renamed row that
 * OWN still lists by its old name. The table then stays in the post's order.
 *
 * The post loads this file straight after the table, and it runs at once rather than in
 * WK.mount, because MathJax replaces the TeX as soon as the page is ready.
 */
"use strict";
{
  // From benchmark.py. S and m are read off its fitted regression tree and SVM.
  const SIZES = {
    n: 943,
    d: 36,
    L: 12,
    t: 25,
    b: 64,
    P: 36 * 32 + 32,
    "d_{max}": 36,
    h: 4,
    S: 31,
    B: 50,
    m: 849,
    k: 4,
    H: 10,
    W: 1,
    Q: 3 * 3 * 1 * 8,
    C_o: 8,
    A: 12 * 12 * 16 + 12 * 16 * 16,
  };
  // Two letters have a second meaning: d counts hidden units in the sequence models, and
  // t counts rounds in boosting.
  const OWN = {
    "Boosted trees": { t: 50 },
    "RNN / LSTM": { d: 16 },
    Transformer: { d: 16 },
    "Diagonal state space": { d: 16 },
    "Linear attention": { d: 16 },
  };

  /** The value of a formula such as d^2+b(Ld+L^2), given a number for each letter. The
   *  \( \) that Quarto puts around it reads as one more pair of brackets. */
  function evaluate(tex, size) {
    // The \S at the end keeps what the other patterns cannot read, such as / or \cdot. It
    // has no value, so the formula is refused instead of misread.
    const tokens = tex
      .replace(/\\(?=[()])/g, "")
      .replace(/\^\{(\d+)\}/g, "^$1")
      .match(/\\log|[A-Za-z](?:_\w|_\{\w+\})?|\d+|[+^()]|\S/g);
    const sum = () => {
      let total = product();
      while (tokens[0] === "+") {
        tokens.shift();
        total += product();
      }
      return total;
    };
    const ends = () => !tokens.length || tokens[0] === "+" || tokens[0] === ")";
    const product = () => {
      let total = factor();
      while (!ends()) total *= factor();
      return total;
    };
    const factor = () => {
      const token = tokens.shift();
      if (token === "\\log") {
        // \log nd could mean log(nd) or d log n, so it is refused without brackets.
        const bracketed = tokens[0] === "(";
        const log = Math.log2(factor());
        return bracketed || ends() ? log : NaN;
      }
      let value = token in size ? size[token] : Number(token);
      if (token === "(") {
        value = sum();
        tokens.shift();
      }
      if (tokens[0] === "^") {
        tokens.shift();
        value **= Number(tokens.shift());
      }
      return value;
    };
    const value = sum();
    if (!Number.isFinite(value))
      throw new Error("big-O table: unknown letter or notation in " + tex);
    return value;
  }

  // 33,948 in full, but 127 million or 1.71 billion
  const words = new Intl.NumberFormat("en-US", {
    notation: "compact",
    compactDisplay: "long",
    minimumSignificantDigits: 3,
    maximumSignificantDigits: 3,
  });
  const show = (v) => (v < 1e6 ? Math.round(v).toLocaleString("en-US") : words.format(v));

  const table = document.querySelector("#big-o table");
  const heads = [...table.tHead.rows[0].cells];
  const body = [...table.tBodies[0].rows];
  const nameOf = (tr) => tr.cells[0].textContent;
  for (const name in OWN)
    if (!body.some((tr) => nameOf(tr) === name))
      throw new Error("big-O table: OWN lists a row that is not there, " + name);
  const rows = body.map((tr) => {
    const size = { ...SIZES, ...OWN[nameOf(tr)] };
    const keys = [...tr.cells].map((td) => {
      const math = td.querySelector(".math");
      if (!math) return td.textContent.toLowerCase();
      const value = evaluate(math.textContent, size);
      td.title = show(value) + " at the sizes used for sorting";
      return value;
    });
    return { tr, keys };
  });

  let column = -1,
    sign = 0; // 1 smallest first, -1 largest first, 0 the post's order
  function sort(i) {
    sign = i !== column ? 1 : sign === 1 ? -1 : sign === -1 ? 0 : 1;
    column = i;
    // Array.sort is stable, so equal costs keep the post's order in both directions.
    const sorted = [...rows].sort(
      (a, b) => sign * ((a.keys[i] > b.keys[i]) - (a.keys[i] < b.keys[i])),
    );
    table.tBodies[0].append(...sorted.map((row) => row.tr));
    heads.forEach((th) => th.removeAttribute("aria-sort"));
    if (sign) heads[i].setAttribute("aria-sort", sign > 0 ? "ascending" : "descending");
  }

  heads.forEach((th, i) =>
    th.replaceChildren(
      WK.el("button", { type: "button", text: th.textContent, onclick: () => sort(i) }),
    ),
  );
}
