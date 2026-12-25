#!/bin/bash
# Open one rendered page in a fresh headless Chrome, run a list of steps on it and audit it.
# The site is served under /ml-blog/, as GitHub Pages serves it.
#
#   series/how-machines-speak/checks/browse.sh <steps.json> <path under /ml-blog/> [width] [theme]
#   series/how-machines-speak/checks/browse.sh checks/steps/part1.json posts/how-machines-speak-numbers-in-a-word/ 390 dark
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
SHOTS=${SHOTS:-${TMPDIR:-/tmp}/hmspeak/shots}
PORT=${PORT:-9341}
WEB=${WEB:-8766}
SITE="http://127.0.0.1:$WEB/ml-blog/"
mkdir -p "$SHOTS"

SERVER=
if ! curl -s -o /dev/null "$SITE"; then
  "$REPO/.venv/bin/python" "$HERE/serve_prefix.py" "$REPO/docs" "$WEB" >/dev/null 2>&1 &
  SERVER=$!
  for _ in $(seq 50); do
    curl -s -o /dev/null "$SITE" && break
    sleep 0.1
  done
fi

PROFILE=$(mktemp -d "${TMPDIR:-/tmp}/hmspeak-chrome.XXXXXX")
sed "s#SHOTDIR#$SHOTS#g" "$STEPS" >"$PROFILE.steps.json"
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new \
  --remote-debugging-port="$PORT" --user-data-dir="$PROFILE" --no-first-run \
  --autoplay-policy=no-user-gesture-required about:blank >/dev/null 2>&1 &
CHROME=$!
node "$HERE/cdp.mjs" "$PORT" "$SITE$PAGE" "$PROFILE.steps.json" "$WIDTH" "$HEIGHT" "$THEME"
CODE=$?
kill $CHROME $SERVER 2>/dev/null
wait $CHROME $SERVER 2>/dev/null
rm -rf "$PROFILE" "$PROFILE.steps.json"
exit $CODE
