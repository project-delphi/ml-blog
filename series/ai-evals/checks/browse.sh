#!/bin/bash
# Open one rendered page in a fresh headless Chrome, run a list of steps on it and audit it.
# The site is served under /ml-blog/, as GitHub Pages serves it.
#
#   series/ai-evals/checks/browse.sh <steps.json> <path under /ml-blog/> [width] [theme]
#   series/ai-evals/checks/browse.sh checks/steps/part2.json posts/evals-read-thirty/ 1300 dark
#
# "SHOTDIR" in the steps becomes $SHOTS. One Chrome at a time: the script is not for
# running in parallel. A Chrome profile that has been used many times once stopped running
# a page's OJS cells, so every run gets a new one.
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=$(cd "$HERE/../../.." && pwd)
STEPS=$1
PAGE=$2
WIDTH=${3:-1300}
THEME=${4:-light}
HEIGHT=1000
[ "$WIDTH" -lt 600 ] && HEIGHT=844
SHOTS=${SHOTS:-${TMPDIR:-/tmp}/aievals/shots}
# Ports of this series' own, so a check of another series on the same machine cannot
# steer this Chrome or answer for this server.
PORT=${PORT:-9617}
WEB=${WEB:-8917}
SITE="http://127.0.0.1:$WEB/ml-blog/"
mkdir -p "$SHOTS"

# Whatever already answers on these ports is not ours: it may serve another checkout's docs/,
# or be another check's browser.
for p in "$WEB" "$PORT"; do
  if curl -s -o /dev/null "http://127.0.0.1:$p/"; then
    echo "THE PAGE HAS PROBLEMS: port $p is taken. Set WEB= (the site) or PORT= (Chrome) to a free one."
    exit 2
  fi
done
"$REPO/.venv/bin/python" "$HERE/serve_prefix.py" "$REPO/docs" "$WEB" >/dev/null 2>&1 &
SERVER=$!
# also when the run is interrupted: a server or a browser that lives on would block the next one
cleanup() {
  kill $CHROME $SERVER 2>/dev/null
  wait $CHROME $SERVER 2>/dev/null
  [ -n "$PROFILE" ] && rm -rf "$PROFILE" "$PROFILE.steps.json"
}
trap cleanup EXIT
trap 'exit 130' INT TERM
for _ in $(seq 50); do
  curl -sf -o /dev/null "$SITE" && break
  sleep 0.1
done
if ! curl -sf -o /dev/null "$SITE"; then
  echo "THE PAGE HAS PROBLEMS: nothing serves $SITE"
  exit 2
fi

PROFILE=$(mktemp -d "${TMPDIR:-/tmp}/aievals-chrome.XXXXXX")
sed "s#SHOTDIR#$SHOTS#g" "$STEPS" >"$PROFILE.steps.json"
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new \
  --remote-debugging-port="$PORT" --user-data-dir="$PROFILE" --no-first-run \
  --autoplay-policy=no-user-gesture-required about:blank >/dev/null 2>&1 &
CHROME=$!
node "$HERE/cdp.mjs" "$PORT" "$SITE$PAGE" "$PROFILE.steps.json" "$WIDTH" "$HEIGHT" "$THEME"
exit $?
