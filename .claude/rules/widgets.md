---
paths:
  - "posts/*/widgets.js"
  - "posts/*/widget-data/**"
  - "posts/*/model.js"
  - "posts/*/src/check_model.js"
  - "widget-kit/**"
  - "_extensions/r-wasm/**"
---

# Widgets

## The kit

New widgets are built on `widget-kit/kit.js` (one global, `WK`; contract and a worked
example in `widget-kit/README.md`). Every post loads the kit through
`posts/_metadata.yml`; the post lists its `widgets.js` under `resources:` and loads it
with a `<script src>` in a `{=html}` block next to the mount div. That needs no Python
cell, so a prose-only post can carry a widget, and a change to `widgets.js` or the kit
is republished by any project render without re-executing anything. Colour is a token
name, never a hex value. `attention` is the first post on the kit.

## 3D scenes

A 3D widget adds `widget-kit/stage.js` (one global, `WKStage`: three.js from a pinned
CDN URL, loaded lazily, with a drag-to-orbit camera and token-coloured helpers) between
the kit and the post's own scripts. `collinearity` is the worked example: its numbers
live in `model.js`, apart from the drawing, and `node posts/collinearity/src/check_model.js`
prints every figure the prose quotes from a widget. Run that script after touching a
`model.js`, and keep every quoted number in a stat tile, since the scene is absent when
three.js does not load.

## Older sidecars sit outside the freeze hash

A shrinking set of older posts still print their `widgets.js` (and usually
`widget-data/*.json`) into an inline `<script>` from a Python cell. Derive the current
list rather than trusting a written one, since each migration PR shortens it:

```bash
grep -l 'widgets.js").read_text()' posts/*/index.qmd
```

(`aav-immune-response` loads its bundle as a resource but predates the kit.)

For those posts Quarto hashes `index.qmd` **alone**, so editing the sidecar leaves
`_freeze/` valid and a project render keeps serving the old bundle with no warning.
**Re-render that post explicitly**, with its real venv, before committing. Do not delete
`_freeze/posts/<slug>/` instead: `check_freeze` returns clean when a non-legacy record is
simply absent, so `make check-posts` stays green while `docs/` still serves the old
bundle. `.venv/bin/python scripts/docs_query.py widget <slug>` says whether the served
bundle is current. Each remaining post moves to the kit in its own PR, which is also
when it gets its one re-execution.

## Browser-run Python exercises

These use the vendored `_extensions/r-wasm/live/`, only in `numpy-to-jax`, via
`engine: jupyter`, `format: live-html`, and a `pyodide:` package list. Don't reinvent
it as a hand-rolled widget, and don't edit the vendored extension.
