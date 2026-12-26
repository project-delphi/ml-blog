/* The home page's tags, in the groups of scripts/categories.txt.
 *
 * Quarto prints one alphabetical list. index.qmd puts categories.txt in the page as
 * #category-groups: a blank line there starts a group, and the first name of a group is its
 * general one. This moves Quarto's entries into those groups, and makes the general name find
 * every row of its group, so AI finds the posts tagged LLM or Claude.
 *
 * The clicks and the links to index.html#category=... stay Quarto's own. A tag that the file
 * does not name goes to the end, so nothing can go missing.
 */
"use strict";

(function () {
  const box = document.querySelector(".quarto-listing-category");
  const file = document.getElementById("category-groups");
  if (!box || !file) return;

  // Quarto writes the tags in base64, over URI-encoded text.
  const decode = (code) => decodeURIComponent(atob(code));
  const encode = (text) => btoa(encodeURIComponent(text));

  const entries = new Map();
  for (const el of box.querySelectorAll(".category")) {
    entries.set(decode(el.dataset.category), el);
  }

  // "" is the name Quarto gives to All, which leads the first group.
  const groups = [[""]];
  for (const line of file.textContent.trim().split("\n").map((s) => s.trim())) {
    if (!line) groups.push([]);
    else if (!line.startsWith("#")) groups[groups.length - 1].push(line);
  }
  const named = new Set(groups.flat());
  const unnamed = [...entries.keys()].filter((name) => !named.has(name));

  for (const names of [...groups, unnamed]) {
    const here = names.filter((name) => entries.has(name));
    if (!here.length) continue;
    const group = document.createElement("div");
    group.className = "category-group";
    group.append(...here.map((name) => entries.get(name)));
    box.append(group);
  }

  // The rows stand further down the page, so they are not here yet. Quarto reads their tags
  // on DOMContentLoaded, and this event is the last one before that.
  const widen = () => {
    const rows = [...document.querySelectorAll(".quarto-post[data-categories]")];
    const tags = rows.map((row) => new Set(decode(row.dataset.categories).split(",")));
    for (const [general, ...kinds] of groups) {
      if (!general || !entries.has(general)) continue;
      for (const t of tags) if (kinds.some((kind) => t.has(kind))) t.add(general);
      const count = tags.filter((t) => t.has(general)).length;
      entries.get(general).querySelector(".quarto-category-count").textContent = `(${count})`;
    }
    rows.forEach((row, i) => (row.dataset.categories = encode([...tags[i]].join(","))));
  };
  document.addEventListener("readystatechange", widen, { once: true });
})();
