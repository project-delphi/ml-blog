---
paths:
  - "posts/*/slides.qmd"
  - "posts/*/slides.scss"
  - "posts/*/graph-data.js"
  - "posts/*/src/fetch_*.js"
---

# Slide decks

A post's talk version is `posts/<slug>/slides.qmd` with `format: revealjs`, published
beside it as `…/<slug>/slides.html` and linked from the post's opening.
`how-to-read-a-paper-in-the-age-of-ai` is the worked example.

- **The home listing takes only post entry files.** The root `index.qmd` lists
  `/posts/*/index.qmd` and `/posts/*/index.ipynb`, so a deck stays off the home page,
  the feed and the facets. Keep it that way (`rendering.md`).
- **`posts/_metadata.yml` reaches the deck.** Its `toc: true` inserts a contents slide,
  so a deck sets `toc: false`. Its kit.js include is wanted. A deck also sets
  `search: false` so the post stays the search hit.
- **The tokens come from the theme list.** A deck has no light/dark pair, so it picks
  one half: `[dark, ../../theme/dark.scss, ../../widget-kit/chrome.scss, slides.scss]`
  (or `default` with `light.scss`). `dark.scss` also sets reveal's own `$body-bg`,
  `$body-color` and `$link-color`, so the deck goes dark without naming a colour, and
  `slides.scss` styles against the tokens. A deck's `revealjs` format is the one place a
  `theme:` is allowed. Re-run the dataviz validator against the half you pick: a pair
  that separates on light can merge on dark.
- **`#` headings stack slides vertically.** A level-1 heading makes a section slide,
  and the slides under it become a vertical stack. Navigation stays linear, so
  presenting is unaffected, but `Reveal.slide(i)` no longer counts slides. A browser
  check should go to `Reveal.getIndices(Reveal.getSlides()[i])`.
- **Keyboard and swipe belong to Reveal.** A presenter's clicker sends arrow keys, which
  `WKStage` also binds on a focused canvas. A deck's scene removes the canvas `tabindex`
  once built and puts `data-prevent-swipe` on its mount, so a drag orbits and the next
  click still advances. Fragments, not buttons, step a scene: listen for Reveal's
  `fragmentshown`/`fragmenthidden`/`slidechanged` on `document` and read the slide's last
  visible `.fragment[data-pass]`.

`check_posts.py`, `render-post`, `freeze_realign.py` and `docs_query.py post` all look
only at `index.qmd`, so none of them checks a deck. Render it with
`"$(make -s which-quarto)" render posts/<slug>/slides.qmd` while iterating, and step
every slide in a browser before shipping.

A scene drawn from outside data reads a committed snapshot written by a fetch script
under `src/` (`graph-data.js`, from `src/fetch_citation_graph.js`), and the slide quotes
the snapshot's date. Re-fetching changes the numbers, so re-run `src/check_model.js`
afterwards and update any slide text that quotes them.

The first deck added `docs/site_libs/revealjs/` and three files under
`docs/site_libs/quarto-html/`. Later decks should change nothing under `site_libs/`.
