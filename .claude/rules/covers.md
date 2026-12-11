---
paths:
  - "posts/*/cover.png"
  - "posts/*/cover-source.txt"
  - "scripts/make_cover.py"
  - "scripts/cover_sources.yml"
---

# Covers

Every post gets a `./cover.png`. Choose its source in this order:

1. **If** the post writes `cover.png` during its own render — `poor-persons-bayesian`,
   `tensor-factorizations`, `uses-of-tensor-factorizations`, all marked `skip: true` in
   `scripts/cover_sources.yml` — leave that file alone.
2. **Else if** the post has an in-post raster — a committed plot or photo, or a freeze
   figure under `_freeze/posts/<slug>/index/figure-html/` — copy the figure carrying the
   post's **main claim**, not simply the first image in the folder.
3. **Else** find a [Wikimedia Commons](https://commons.wikimedia.org/) image whose
   `LicenseShortName` is public domain, CC0, CC BY, CC BY-SA, Apache, MIT, or BSD —
   never NC or ND, and never a hotlinked Google result. Record the Commons title, page
   URL, and licence in `./cover-source.txt`.
4. **Else** stop. Do **not** draw a purple title card, category pill, or logomark.

Fit it with the shared generator; do not paste a title overlay on top. `--no-project`
matters: plain `uv run` in this repo deletes and re-syncs `.venv` first.

```bash
uv run --no-project --python 3.12 --with pillow --with pyyaml \
  python scripts/make_cover.py posts/<slug> --source <repo-relative-path>
  # or: --commons "File:Some_image.jpg"
uv run --no-project --python 3.12 --with pillow --with pyyaml \
  python scripts/make_cover.py --all
```

The default fills 1200×630 and centre-crops, which suits a wide figure and decapitates a
portrait: pass `--fit contain` for those, and look at the result rather than trusting
one run. Record the choice in `scripts/cover_sources.yml` (`source:` / `commons:` /
`skip: true`, plus `fit:`) so `--all` reproduces it and a later single-post run does not
silently re-crop. Do not add a per-post `src/make_cover.py`, and do not edit a
freeze-backed `index.qmd` merely to repoint `image:`.
