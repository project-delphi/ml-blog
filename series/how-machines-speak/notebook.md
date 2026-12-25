# How Machines Learn to Speak: working notebook

Internal. Not rendered (the project renders only `*.qmd` and `*.ipynb`) and not a
resource, so it never reaches `docs/`. **Start here after a context reset.**

## The job

Ravi's brief, 2026-12-24 (`tts-quarto-claude-prompt.md`, attached to the thread): a hub
and eleven parts on text-to-speech for a second- or third-year CS student, British
English, every part with one lab, real audio, verified sources, browser-tested. Two
standing instructions for this run:

- "Let's manage resources on the computer": the machine was at load 62 on 10 cores when
  the work started (other sessions render in other worktrees). One render at a time,
  `nice`, no parallel Chrome, no heavy model runs side by side.
- Tokens are doubled until Jan 3 and the week resets at 02:00 on 2026-12-25, so research
  and review agents are fine in batches of four to six.
- The brief said no commit, no push, no publish. **Superseded:** Ravi, 2026-12-24 about
  20:10, mid-run: "use git worktrees and get this shipped". So: commit on the worktree
  branch as the work goes, then PR, review and merge when the series passes its checks.
- Six research agents at once used up the five-hour token window in forty minutes and
  stalled the run for three hours. Write labs and prose in the main thread; keep agents
  for the two resumed research reports, the final render and one review round.

## Where the work is

- Worktree `/Users/ravikalia/Code/github.com/ml-blog-wt-tts`, branch
  `post/how-machines-learn-to-speak`, cut from `origin/main` (`6f462ce9`). The main
  checkout sits on a stale branch with another session's files, so it is left alone.
- `.venv` there is a symlink to the main checkout's `.venv`.
- Series folder `series/how-machines-speak/`; posts `posts/how-machines-speak-*/`.
- Kernel `how-machines-speak-blog` over `.venv-how-machines-speak` (in the worktree).
- Raw downloads in `series/how-machines-speak/data/raw/` (git-ignored by `data/`).
- Research reports with quotes and URLs: `data/research/*.md` (git-ignored: long quotes from papers; five files, written by
  research agents on 2026-12-24). Read the matching file before writing a part.

## Decisions

| Topic | Decision | Why |
|---|---|---|
| Unit name | "Part N", as the `series-nav` extension prints | the extension is shared by three series; the brief's "chapter" is generic |
| Home page | one row, the hub; pages excluded with `!/posts/how-machines-speak-*/index.qmd` | `.claude/rules/posts.md`: a series longer than about ten parts takes one row |
| Status | not drafts; `status: published` in `parts.yml` | nothing is public until Ravi merges; the listing check needs real rows |
| Categories | `Voice` plus one or two that fit the part, all already in `scripts/categories.txt` | the brief asks to reuse existing ones |
| Citations | `references.bib` in the series folder, `@key`, `## References` with `#refs` | as Favorable Games does |
| Labs | ES modules in `widgets/`, mounted from an OJS cell, on `window.WK` | the Favorable Games pattern; pure maths in `*kit.js`, checked by `check_*.mjs` under node |
| Python | every part executes a few light cells in the series venv | static figure for readers without JavaScript; numbers come from code |
| Register | A (narrative, claim headings where they help), plain words | teaching series; memory notes on clarity |
| Real clip | LJ Speech `LJ020-0104`, "Master these, and do not let them master you." | public domain, 3.2 s, a pause, the word "master" twice |
| Toy case | one second, 24 kHz, mono, 16 bit | the brief; kept apart from the clip's 22,050 Hz |

## Notation (use the same letters on every page)

| Symbol | Meaning | Shape / unit |
|---|---|---|
| $x$ | text: characters or phones $x_1 \dots x_N$ | $N$ tokens |
| $y$ | waveform samples $y[n]$, $n = 0 \dots T-1$ | $T$ samples; $f_s$ samples per second |
| $M$ | acoustic frames (mel spectrogram), row = frame, column = band | $L \times 80$ |
| $c$ | codec indices $c[l, q]$ | $L$ frames $\times$ $Q$ codebooks, each in $0 \dots K-1$ |
| $s$ | conditioning: speaker, prompt, style | varies |
| $z$ | a latent or a noise draw | varies |
| $d_i$ | duration of token $i$ in frames | whole numbers, $\sum d_i = L$ |
| $m_t$ | the moving point of flow matching (papers write $x_t$) | same shape as $M$; 2 numbers in the toy |

Time runs left to right in every plot; frames are rows in every matrix. Tags on numbers:
**measured** (computed from the real clip), **toy** (hand-built), **sourced** (quoted and
cited). Tags on tensors: observed, learned, predicted, sampled.

## Plan and state

1. Inspect the repo. **Done.**
2. Vertical slice: hub, real clip, Part 1 and its lab, rendered and browser-checked.
3. The other ten parts, each: Python reference, lab kit + node check, prose, render.
4. Checks: pytest, node checks, browser steps with the `/ml-blog/` prefix, light + dark.
5. Student review, then speech-researcher review (agents, batches of four).
6. Project render, final diff inspection, report.

Progress log (newest last):

- 2026-12-24 15:20: worktree made; conventions read; six research agents started.
- 2026-12-24 15:40: mirror `MikhailT/lj-speech` differs from the official sample by 0.1 s,
  so the official archive is being downloaded once (2.75 GB, to `data/raw/`).
- 2026-12-24 16:00: spend limit hit; five research agents stopped. Reports on disk:
  `latent-codec-diffusion.md`, `deployment-and-pricing.md`, `applications.md` (complete
  enough to write from). `classical-and-first-neural.md` and `evaluation.md` were
  resumed at 20:00 with a "write up now" instruction. `assets-and-tools.md` was dropped.
- 2026-12-24 20:20: **vertical slice done.** The official archive is unpacked in
  `data/raw/extract/LJSpeech-1.1/` (git-ignored); the committed clip is byte-identical to
  the official `LJ020-0104.wav` (sha256 17853ccc…1cc6). Part 1 and the hub render, and
  pass `checks/browse.sh` under the `/ml-blog/` prefix (1300 px light, 390 px dark):
  play, pause, resume, end, zoom, keyboard on the bits slider, reset, console clean.
  The browser run caught a null caption that the node checks could not see.
- Browser checks: `series/how-machines-speak/checks/browse.sh <steps.json> <page path>
  [width] [theme]`, steps in `checks/steps/`. Set `TMPDIR` and `SHOTS` to the scratchpad.
- 2026-12-24 evening to 2026-12-25 00:30: Parts 2 to 11 written, each with its Python
  twin, lab, node check, browser steps and render. The hub got its three routes, the
  dated map (24 milestones, `widgets/mapdata.js`) and the glossary.
- 2026-12-25 00:30: editorial pass, read once as a student and once as a speech
  researcher. Deeper material moved into collapsed callouts in Parts 1 to 4 and 7. Two
  claims tightened: Parts 8 and 9 said listeners scored all three model families close
  to recordings, and the pages quote no such score for the codec language models.
- 2026-12-25: `python/tests/test_numbers.py` (44 tests, hand-worked expectations),
  `checks/run_all.sh` and `checks/browse_all.sh` added. The runner found two stale page
  checks in `check_pcm.mjs` the same hour.
- 2026-12-25 02:00: code review of PR #366 by two readers, one on the labs and one on
  the package. 21 findings, 18 fixed (commit `bb9e8641`): a start slider that did
  nothing in the opening state, a spectrogram drawn half a frame off its frames, a half
  bit rounded away, an empty number box read as zero, play buttons with no pause, a
  silence counted in frames of 10 ms that are 9.98 ms long, and a leak count quoted
  from one seed. The tests grew from 44 to 51. Three findings are left on purpose and
  listed in the PR: the pitch search's range (documented, not changed), Piper's
  unverified languages in Part 11, and the timings taken on a busy machine.
- Lesson from that round: `browse_all.sh` takes width and theme as two arguments. A
  zsh loop over `"1300 dark"` passes one, and every page then runs in light mode at a
  wrong width with only Part 11 complaining. Read the log names before the verdicts.

## Limits that the hand-over must state

- **Word counts.** The brief asks for 600 to 1,000 words of main prose. Counted without
  code, callouts, tables, display maths and the numbered lab steps, Parts 2 and 3 are
  about 1,250 and 1,190, Part 4 is 1,024, and the rest are under 1,000.
- **One machine, one day.** Every timing in Parts 10 and 11 is from one laptop on
  2026-12-24, with other work running. The pages say so beside each number.
- **Two small open models.** The synthesised audio is Piper and Kokoro-82M on a CPU. No
  codec language model and no flow-matching model was run: Parts 7 and 8 use toys and
  quote the papers.
- **No listening test was run.** Part 9's lab collects only the reader's own votes, and
  its second half is a made-up tally and says so.
- **Unverified cells.** Part 11's table marks what no source settled as unverified, and
  its last callout lists what could not be found.
- **Licence of the synthesised clips.** `audio/manifest.json` declares none; that is
  Ravi's choice.

## Lessons

- A check that reads a page's sentences breaks when the sentence becomes a table. Run
  `checks/run_all.sh` after every editorial pass, not only after code changes.
- A browser step that counts links must count inside the table body: Quarto adds an
  anchor to the table's own caption.
- `checks/browse.sh` starts and stops its own static server, so nothing is left running.
