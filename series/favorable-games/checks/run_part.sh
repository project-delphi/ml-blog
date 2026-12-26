#!/bin/bash
# Every automatic check of one part, side by side: its numbers, its lab, spelling, lint and
# the render.
#   series/favorable-games/checks/run_part.sh 3 favorable-games-fatou [norender]
# A single-post render also rewrites four root files of docs/ (listing, feed, search,
# sitemap). They are put back afterwards: only a project render writes them correctly, and
# another session may have uncommitted changes in them.
cd "$(dirname "$0")/../../.." || exit 2
LOGS=${LOGS:-${TMPDIR:-/tmp}/favgames}
ROOT_DOCS="index.html index.xml search.json sitemap.xml"
N=$1
SLUG=$2
MODE=${3:-}
C=series/favorable-games/checks
W=series/favorable-games/widgets
mkdir -p "$LOGS/root-docs"

render() {
  if pgrep -f 'quarto.*render' >/dev/null; then
    echo "another quarto render is running"
    return 3
  fi
  for f in $ROOT_DOCS; do cp "docs/$f" "$LOGS/root-docs/$f"; done
  nice -n 10 make render-post SLUG="$SLUG" >"$LOGS/p$N-quarto.log" 2>&1
  code=$?
  for f in $ROOT_DOCS; do cp "$LOGS/root-docs/$f" "docs/$f"; done
  grep -E 'Output created' "$LOGS/p$N-quarto.log"
  grep -inE 'error|not found|traceback|unresolved' "$LOGS/p$N-quarto.log" | head
  return $code
}

if [ "$MODE" != norender ]; then
  render >"$LOGS/p$N-render.log" 2>&1 &
  P_RENDER=$!
fi
nice -n 10 .venv-favorable-games/bin/python "$C/part${N}_prose.py" >"$LOGS/p$N-prose.log" 2>&1 &
P_PROSE=$!
node "$W/check_part$N.mjs" >"$LOGS/p$N-widget.log" 2>&1 &
P_WIDGET=$!
uv run --no-project --with codespell codespell --ignore-words .codespell-ignore \
  "posts/$SLUG/index.qmd" "$C/part${N}_prose.py" "$W/check_part$N.mjs" >"$LOGS/p$N-spell.log" 2>&1 &
P_SPELL=$!
uv run --no-project --with ruff ruff check "$C/part${N}_prose.py" >"$LOGS/p$N-ruff.log" 2>&1 &
P_RUFF=$!

BAD=0
report() { # name, pid, log
  wait "$2"
  code=$?
  [ $code -ne 0 ] && BAD=1
  echo "$1 exit $code: $(grep -v '^Installed\|^Using' "$3" | tail -1)"
  grep -h 'FAIL\|Error' "$3" | head -20
}
report prose $P_PROSE "$LOGS/p$N-prose.log"
report widget $P_WIDGET "$LOGS/p$N-widget.log"
report codespell $P_SPELL "$LOGS/p$N-spell.log"
report ruff $P_RUFF "$LOGS/p$N-ruff.log"
[ "$MODE" != norender ] && report render $P_RENDER "$LOGS/p$N-render.log"
exit $BAD
