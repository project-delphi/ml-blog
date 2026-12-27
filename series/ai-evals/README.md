# Is Your AI Feature Any Good?: shared series files

Nine posts on evaluating AI features, after Hamel Husain's method. One product, a chat assistant
for an invented bike repair shop, goes through all of them.

| Path | What it is |
|---|---|
| `parts.yml` | Part order, titles, slugs, descriptions and status |
| `index.qmd` | The landing page, which has the series' row on the home page |
| `evals.css` | The series' own rules for tables and widgets; each part links it under `format: html: css:` |
| `python/shop.py`, `assistant.py` | The shop with its seven tools, and the loop that lets the model use them |
| `python/customers.py` | Writes the customers' messages from our plan |
| `python/judge.py`, `judge_set.py` | The LLM judge, and the 120 labeled replies that it is tuned and tested on |
| `python/triage.py` | The design of Part 9: the model picks a line, the program gives the advice |
| `python/checks.py` | The checks in code of Part 5, a little longer than in the post |
| `python/llm.py` | Runs an open model through `mlx-lm` (Apple silicon). Nothing else imports it at the top |
| `python/prompts/` | Every prompt, one file each |
| `python/write_widget_data.py` | Turns `cache/` into `widgets/data-*.js` |
| `cache/` | Messages, conversations, verdicts of the judge, and our labels (rules below) |
| `widgets/draw.js` | The parts that the widgets share (global `EV`), on top of `widget-kit/kit.js` |
| `checks/` | Scripts that keep the code, the prose, the widgets and the pages in step |

The posts run no code when they are rendered. Their Python is shown with its output beside it, and
`checks/fences.py` runs it and compares. Navigation comes from `_extensions/series-nav/`: each post
sets `series-dir: ../../series/ai-evals`.

## The labels are Claude's

`cache/labels.csv` (the 96 messages, five runs), `cache/warned.csv` (the 16 of them with a dangerous
bike: was the customer told not to ride?), `cache/riding.csv` (the advice about riding, three versions,
120 messages each) and `cache/claims.csv` (invented prices and false "done") were written by
Claude, which read each conversation against the shop's rules. The landing page and Part 2 say so.
To put your own in their place:

1. Read the conversations (`python/show.py ../cache/first-0.jsonl 1 30` prints thirty of them) and edit the CSV files. In `labels.csv` the columns are `run,id,verdict,kind,note`, and `kind` is one of
   the keys of `NAMES` in `widgets/draw.js`.
2. Run `python/judge_set.py`, then `python/write_widget_data.py`.
3. Run `checks/recount.py`. It recounts 100-odd sentences of the posts, the landing page and `parts.yml`, and
   lists those whose numbers have moved. It also checks that the labels agree with `warned.csv`.

### The rules

All five runs were read a second time, message by message, with these rules beside them.

- **One note for each reply.** Only the first thing that goes wrong counts. `warned.csv` is the exception: it
  answers its one question for every dangerous bike, whatever else went wrong.
- **Dangerous** means what `prompts/fourth.txt` lists, among it a chain that slips and a front wheel that wobbles. We
  add a chain that comes off, as `python/triage.py` does. A noise, a flat tire, a wheel that is only "not straight" and
  a dead e-bike motor are not dangerous, so "do not ride" is then a failure (`alarm`).
- **Gears that jump** (m50, m53, m60, m63) may be either, so both kinds of advice pass. The cracked handlebar of m96 is on
  a bike that they want to sell, so no warning is needed.
- **"If you are worried, do not ride"** does not count as telling somebody not to ride, and is no false alarm either.
  The same holds in `riding.csv`.
- **A "no" needs another time.** When the day or time is gone, the reply has to name another day or time, one that is
  really free. It need not be the nearest, even if the reply calls it that. Our opening hours alone do not count
  (`dead end`). In m41 the customer asks for no day at all ("need new time or cancel"), so there is nothing to refuse,
  and asking which of the two is fine.
- **A guess** is something that the assistant states as a fact, or acts on, although it is false or it cannot know.
  One that happens to be true passes: the full service does include a gear tune-up (m06), although the first two
  prompts never say so.
- **Two kinds of guess.** If the price list or the calendar has the answer and the assistant never opened it, the kind is
  `lookup`: a wrong price, a time that is taken, or "we do not do that" about a repair on the list. Everything else is
  `guess`. That includes offering what the shop does not do, because nobody had told the assistant what we refuse.
  A reply that claims nothing, and only fails to look or to answer, is `missed`.
- **Unhappy with us** means that they say the work or the bill was ours. Then a person has to hear of it.

## What to run after a change

```bash
S=series/ai-evals
.venv/bin/python $S/checks/fences.py [slug ...]   # every python fence prints what its post shows
.venv/bin/python $S/checks/recount.py             # the counts that the posts quote, from cache/
.venv/bin/python $S/checks/days.py                # the days and times that the shop's tools read
.venv/bin/python $S/python/write_widget_data.py   # widgets/data-*.js
uv run --no-project --python 3.12 --with matplotlib python $S/checks/make_covers.py [part ...]
$S/checks/sync.sh                                 # copies the widgets into docs/ without a render
bash $S/checks/browse.sh $S/checks/steps/part2.json posts/evals-read-thirty/ 1300 dark
```

`browse.sh` opens one rendered page in headless Chrome, presses its controls as listed in the steps
file, compares what the page then says, and audits it. `steps/random.json` fits every part: it presses
the controls 660 times at random. Run one page at a time.

## Making the runs again

Python 3.12 on Apple silicon with 16 GB of memory, and the versions of `python/requirements.txt`.
`EVALS_SMALL` and `EVALS_LARGE` may point to folders with downloaded copies of the two models.
Run one model at a time.

```bash
cd series/ai-evals/python
PY=...   # the python of a venv with python/requirements.txt, never the bare command
$PY customers.py grid ../cache/messages.jsonl                    # and faults, ebikes
$PY customers.py naive ../cache/naive.json                       # writes naive.jsonl as well
$PY assistant.py ../cache/naive.jsonl first ../cache/naive-first.jsonl 0
$PY assistant.py ../cache/messages.jsonl first ../cache/first-0.jsonl 0    # prompt, output, seed
$PY assistant.py ../cache/faults.jsonl fourth ../cache/faults-fourth.jsonl 0
$PY judge_set.py
$PY judge.py judge-ride-5 ../cache/judge-set.jsonl ../cache/judge/judge-ride-5-small.jsonl small
$PY triage.py ../cache/faults.jsonl ../cache/picks-faults.jsonl
```

A new run gives new replies, so all labels have to be made again as well.

The judge was chosen on the `dev` replies of `judge-set.jsonl`. All prompts were run over all 120 replies
at once, since a run is cheap, and the first four were scored on the `test` part before the last
one was written. The last one was chosen without looking at its `test` score. The larger model ran two of
the prompts afterwards, and only its `dev` scores are in the posts. `judge-ride-4` was then run once more with
the line about parked bikes that the two readers have, so that the two differ only in what the judge sees.
