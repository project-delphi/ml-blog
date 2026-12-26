/* The home page's tags, in the groups of scripts/categories.txt.
 *
 * Quarto prints one alphabetical list. This moves its entries and makes none, so the counts,
 * the clicks and the links to index.html#category=... stay Quarto's own. index.qmd puts
 * categories.txt in the page as #category-groups: a blank line there starts a group, and
 * theme/listing.css sets the first name of a group in bold.
 *
 * A tag that the file does not name goes to the end, so nothing can go missing.
 */
"use strict";

(function () {
  const box = document.querySelector(".quarto-listing-category");
  const file = document.getElementById("category-groups");
  if (!box || !file) return;

  const entries = new Map();
  for (const el of box.querySelectorAll(".category")) {
    entries.set(decodeURIComponent(atob(el.dataset.category)), el);
  }

  // "" is the name Quarto gives to All, which leads the first group.
  const groups = [[""]];
  for (const line of file.textContent.trim().split("\n").map((s) => s.trim())) {
    if (!line) groups.push([]);
    else if (!line.startsWith("#")) groups[groups.length - 1].push(line);
  }
  groups.push([...entries.keys()]);

  for (const names of groups) {
    const group = document.createElement("div");
    group.className = "category-group";
    for (const name of names) {
      if (!entries.has(name)) continue;
      group.append(entries.get(name));
      entries.delete(name);
    }
    if (group.children.length) box.append(group);
  }
})();
