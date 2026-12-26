# From Linear SCMs to Mixed-Effects Models: shared series files

| Path | What it is |
|---|---|
| `parts.yml` | Part order, titles, slugs and status |
| `index.qmd` | The landing page, which has the series' row on the home page: a Quarto listing of `parts.yml`, drawn by `../parts.ejs` |
| `data/` | The two real datasets as small CSV files, and `prepare_data.py`, which rebuilds them from their public copies |
| `widgets/model.js` | The arithmetic behind the widgets (global `LS`), free of drawing |
| `widgets/draw.js` | The drawing parts they share (global `LD`), on top of `widget-kit/kit.js` |
| `widgets/data.js` | The students the widgets draw, written by `checks/make_widget_data.py` |
| `tables.css` | Two rules for the tables of the posts; each post links it under `format: html: css:` |
| `checks/` | Scripts that keep the code, the prose and the widgets in step |

Navigation comes from `_extensions/series-nav/`: each post sets
`series-dir: ../../series/linear-scm-mixed-effects`.

## What to run after a change

Every part shows the functions it uses, so some of them appear in several posts, and the
widgets repeat the same estimators in JavaScript. The first three scripts keep them in step,
and the last one redraws the covers from the posts' numbers:

```bash
PY=.venv-linear-scm/bin/python
$PY series/linear-scm-mixed-effects/checks/posts.py               # runs all five posts' cells; same function, same code; the landing page's table
$PY series/linear-scm-mixed-effects/checks/make_widget_data.py    # rewrites widgets/data.js from the posts' own functions
node series/linear-scm-mixed-effects/checks/check_model.mjs       # the widgets' numbers against the posts' numbers
$PY series/linear-scm-mixed-effects/checks/make_covers.py         # the five cover.png files
```

`posts.py --prose` also prints every number the prose quotes, in its sentence. Numbers that a
post quotes from another part or from its widget, such as Part 4's "random effects reported
2.83", are typed by hand and no script checks them. After a change, read them against that
printout.

## How the tables are laid out

- The first column has a heading, and the true effect stands in the first row, in bold.
- A world keeps its column: world A, world B, then the real students.
- One table holds one kind of number, and the caption says how to read it.

## Two choices that are easy to undo by accident

- **The 23-school file, not the famous ten.** In the textbook's ten-school file, one private
  school decides the slope between schools: leave it out and the slope changes sign. In the
  23-school file, the order (inside schools < pooled < between schools) survives leaving out
  any one school.
- **Schools differ by 4 points and students by 8** in the simulated worlds of Parts 2 to 5.
  The real students show 4.5 and 8.6.
