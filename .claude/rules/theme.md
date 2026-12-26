---
paths:
  - "theme/**"
  - "posts/*/post.css"
  - "widget-kit/chrome.scss"
  - "_quarto.yml"
---

# Theme and per-post styling

The site theme is a light/dark pair in `_quarto.yml`: `zephyr` plus `theme/light.scss`
or `theme/dark.scss`, plus `widget-kit/chrome.scss`. Both halves define the same
`--w-*` custom properties (ink, muted, rule, paper, surface, accent, and a categorical
series c1–c6) under different values, and the mermaid palette. Anything styled with
`var(--w-*)` follows the reader's toggle; anything with a hex value does not.

- **Never set `theme:` in a post's `html` format.** Quarto 1.6 cannot merge a
  document-level `theme:` with the project's pair: the render dies with
  `Path must be a string` on that post, after `docs/` is deleted. A slide deck's
  `revealjs` format is the one exception (`slide-decks.md`). Per-post styling goes in a
  plain CSS file via `css: post.css`, written against the tokens. The posts that
  carried a `theme:` from before the pair existed were converted with
  `make freeze-realign`, their `theme.scss` compiled to `post.css` with Quarto's bundled
  dart-sass (`/Applications/quarto/bin/tools/*/dart-sass/sass`).
- **A site-wide rule goes in `theme/math.css`, not the Sass pair, unless it needs a Sass
  variable.** Every `format: html` page links it after the theme, so an edit changes one
  file under `docs/`. Editing the pair renames the hashed Bootstrap sheets, which
  rewrites every page's `<link>` and breaks the styling of pages rendered on other open
  branches until they re-render. CI accepts that `site_libs/` change only if the PR
  commits exactly what a fresh render produces.
- **Fixed-colour figures sit on a card.** Figures and hand-rolled widgets that draw in
  fixed colours (the older `widgets.js` files, the aav diagrams) stay on a white or
  paper card in both schemes rather than being recoloured.
  `posts/aav-immune-response/post.css` is the worked example, and its header comment
  says which rules are fixed and why.
