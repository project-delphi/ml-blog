# How Machines Learn to Speak: shared series assets

A hub and eleven parts (`posts/how-machines-speak-*`) explain text-to-speech to a second-
or third-year computer science student. Every part has one lab that runs in the reader's
browser, with no model download and no microphone. This folder holds everything the
pages share.

| Path | What it is |
|---|---|
| `index.qmd`, `parts.yml`, `parts.ejs` | The hub: the opening lab, three reading routes, the dated map, the glossary, and a listing of `parts.yml`. It is the series' only row on the home page |
| `cover.png` | The hub's cover, drawn by `hmspeak.runs.covers` from the real clip |
| `references.bib` | The series bibliography. Web sources carry the date they were read |
| `audio/` | The audio the pages play, with `manifest.json`: source, licence, checksum, transcript and what was done to each file |
| `cache/` | Results the pages read, so that no render needs the corpus or a model |
| `python/hmspeak/` | The mathematics of each part, one module per part, each the twin of a lab's `*kit.js` |
| `python/hmspeak/runs/` | Light scripts that write `cache/`, `audio/`, `checks/ref/` and the hub's cover |
| `python/synth/` | The two optional scripts that need speech models: synthesis and timing |
| `python/tests/` | Hand-worked regression tests of the numbers the pages quote |
| `python/requirements-synthesis.txt` | Pinned packages for the optional synthesis venv |
| `widgets/speakkit.js`, `speakmath.js` | What the labs share: buttons, tables, one audio player, WAV reading, number formats |
| `widgets/<name>lab.js`, `<name>kit.js` | One lab and its pure logic. The table below maps them to parts |
| `widgets/<name>data.js` | Facts a lab shows, written by Python (`clipdata`, `rowsdata`, `listendata`, `fitdata`). `mapdata.js` is written by hand |
| `widgets/check_<name>.mjs` | A lab's logic tested under node against `checks/ref/<name>.json`, which Python writes |
| `checks/steps/*.json`, `browse.sh`, `cdp.mjs` | Each page driven in a real headless Chrome under the `/ml-blog/` prefix |
| `checks/run_all.sh`, `browse_all.sh` | All checks without a browser; all pages in a browser |
| `data/` | Git-ignored: the corpus archive, the model files, and research notes with long quotations |
| `notebook.md` | State of the work and its decisions. **Start here** |

Navigation comes from `_extensions/series-nav/`: each post sets
`series-dir: ../../series/how-machines-speak`.

## Parts and labs

| Page | Slug | Lab | Python twin | Node check |
|---|---|---|---|---|
| Hub | `series/how-machines-speak/` | `hublab.js` (the sentence), `maplab.js` (the map) | — | `check_map.mjs` |
| 1 | `how-machines-speak-numbers-in-a-word` | `pcmlab.js` | `audio.py` | `check_pcm.mjs` |
| 2 | `how-machines-speak-waveform-to-image` | `speclab.js` | `stft.py` | `check_spec.mjs` |
| 3 | `how-machines-speak-where-labels-come-from` | `datalab.js` | `rows.py` | `check_data.mjs` |
| 4 | `how-machines-speak-before-deep-learning` | `unitlab.js` | `units.py` | `check_unit.mjs` |
| 5 | `how-machines-speak-wavenet-tacotron-fastspeech` | `alignlab.js` | `align.py` | `check_align.mjs` |
| 6 | `how-machines-speak-many-correct-outputs` | `mixlab.js` | `mix.py` | `check_mix.mjs` |
| 7 | `how-machines-speak-speech-as-language` | `codelab.js` | `codes.py` | `check_code.mjs` |
| 8 | `how-machines-speak-noise-to-speech` | `flowlab.js` | `flow.py` | `check_flow.mjs` |
| 9 | `how-machines-speak-which-system-spoke` | `listenlab.js` | `listen.py` | `check_listen.mjs` |
| 10 | `how-machines-speak-laptop-or-gpu` | `costlab.js` | `cost.py` | `check_cost.mjs` |
| 11 | `how-machines-speak-where-useful` | `fitlab.js` | `fit.py` | `check_fit.mjs` |

## Render and preview

`ENVIRONMENTS.md` has the venv and the kernel. Then, from the repository root:

```bash
make render-post SLUG=how-machines-speak-numbers-in-a-word   # one part; runs its cells
make render                                                  # the whole site, with the hub
make serve                                                   # a static server for docs/
```

The hub runs no Python, and `make render` builds it with everything else.

## Checks

```bash
series/how-machines-speak/checks/run_all.sh          # 51 Python tests, 12 node checks
series/how-machines-speak/checks/browse_all.sh       # every page in Chrome, 1300 px, light
series/how-machines-speak/checks/browse_all.sh 390 dark
series/how-machines-speak/checks/browse.sh \
  series/how-machines-speak/checks/steps/part7.json posts/how-machines-speak-speech-as-language/
```

The browser runs need the pages in `docs/` and Google Chrome. Each one serves `docs/`
under `/ml-blog/`, as GitHub Pages does, presses the lab's real controls, and then
audits the page: console messages, failed requests, sideways overflow, empty labs,
unresolved citations and raw dollar signs all fail it. Set `SHOTS`, `LOGS` and `TMPDIR`
to choose where pictures, logs and Chrome's profile go.

Each part's first code cell also asserts the numbers its prose quotes, so a render fails
when the text and the code disagree.

## Regenerating what is committed

No render needs any of this. Run a line only when its inputs change, and render the
parts that read its output afterwards.

```bash
PY=.venv-how-machines-speak/bin/python

# From the corpus archive, unpacked in data/raw/extract/LJSpeech-1.1/ (see below)
$PY -I -m hmspeak.runs.corpus_stats    # cache/ljspeech-stats.csv.gz        (Part 3)
$PY -I -m hmspeak.runs.prepare_audio   # audio/, audio/manifest.json, cache/rows.json,
                                       # widgets/clipdata.js

# From committed files only
$PY -m hmspeak.rows                    # widgets/rowsdata.js                 (Part 3)
$PY -m hmspeak.listen                  # widgets/listendata.js               (Part 9)
$PY -m hmspeak.fit                     # widgets/fitdata.js                  (Part 11)
$PY -m hmspeak.runs.refs               # checks/ref/*.json, read by the node checks
MPLBACKEND=Agg $PY -m hmspeak.runs.covers                # cover.png of the hub
node series/how-machines-speak/widgets/check_map.mjs --write   # the map's table in index.qmd

# With the optional synthesis venv and the model files (see below)
SYN=.venv-how-machines-speak-synth/bin/python
$SYN series/how-machines-speak/python/synth/make_synth.py              # audio/synth/, cache/synth.json
$SYN series/how-machines-speak/python/synth/make_synth.py --rows-only  # cache/rows-heard.json only
$SYN series/how-machines-speak/python/synth/bench_local.py             # cache/bench.json: Kokoro, Piper
$SYN series/how-machines-speak/python/synth/bench_local.py --add espeak
```

Two of these change what the pages say. Piper draws its noise inside the model, so
`make_synth.py` writes different readings on every run, and Parts 6 and 9 measure the
committed files. `bench_local.py` times this machine: run it when nothing else is busy,
and expect other numbers on another computer. Both record the machine, the package
versions and the date beside their results.

## What stays out of git

| What | Where it goes | Where it comes from |
|---|---|---|
| The LJ Speech archive, 2.75 GB | `data/raw/`, unpacked to `data/raw/extract/LJSpeech-1.1/` | the download on <https://keithito.com/LJ-Speech-Dataset/> |
| `en_US-ljspeech-high.onnx` and its `.onnx.json`, 114 MB | `data/models/` | <https://huggingface.co/rhasspy/piper-voices/tree/main/en/en_US/ljspeech/high> |
| `kokoro-v1.0.onnx`, 326 MB, and `voices-v1.0.bin`, 28 MB | `data/models/` | <https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0> |
| Research notes with long quotations from papers | `data/research/` | written during the work; the pages cite the papers themselves |

`cache/synth.json` holds the checksums of the model files that made the committed audio.
`bench_local.py --add espeak` also needs the `espeak-ng` program (`brew install
espeak-ng`).

## Audio and licences

| Files | Source | Licence |
|---|---|---|
| `audio/LJ020-0104.wav`, `audio/rows/*.wav` | LJ Speech 1.1: Linda Johnson reading for LibriVox, cut by Keith Ito. Byte-for-byte copies | Public domain |
| `audio/synth/piper-*.wav` | Made here with Piper's `en_US-ljspeech-high` voice, a VITS model trained on LJ Speech | The voice's model card sets no terms on its output. The program is GPL-3.0-or-later, and none of it is in the repository |
| `audio/synth/kokoro-*.wav` | Made here with Kokoro-82M v1.0, voice `af_heart` | The model is Apache-2.0 |

The manifest declares no separate licence for the synthesised clips: that choice is the
site owner's. No file imitates a named living person, and no page records the reader. The broken rows
of Part 3 are built in the browser from the committed clips.

## Measured, made up, and quoted

The pages mark every number as one of three kinds, and the checks keep them apart.

| Kind | Examples |
|---|---|
| **Measured** here | the clip's samples, levels, pitch and spectrogram (Parts 1, 2); all 13,100 LJ Speech clips (Part 3); the lengths of the two *master*s (Part 5); the lengths and pitches of the synthesised readings (Part 6); what a recogniser heard (Parts 3, 9); speed and memory of three programs on one laptop (Parts 10, 11) |
| **Made up** for the page | the toy second at 24,000 samples a second; the unit costs of Part 4; the lengths 2, 3, 1 of Part 5; the two pitches of Part 6; the codebooks and scores of Part 7; the two clouds of Part 8; the 120 votes of Part 9's second half; the workloads of Parts 10 and 11 |
| **Quoted** from a source | every listening score, model size, price and date, each with its citation |
