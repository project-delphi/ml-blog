#!/bin/bash
# Open a rendered page in a fresh headless Chrome, run a list of steps on it, and print what
# they return. "SHOTDIR" in the steps becomes the screenshot folder.
#   SHOTS=<folder> series/favorable-games/checks/page_shots.sh <steps.json> <url>
# docs/ must be served first. A Chrome profile that has been used many times once stopped
# running the page's OJS cells, so every run gets a new one.
HERE=$(cd "$(dirname "$0")" && pwd)
SHOTS=${SHOTS:-${TMPDIR:-/tmp}/favgames/shots}
PORT=${PORT:-9338}
mkdir -p "$SHOTS"
PROFILE=$(mktemp -d "${TMPDIR:-/tmp}/favgames-chrome.XXXXXX")
sed "s#SHOTDIR#$SHOTS#g" "$1" >"$PROFILE.steps.json"
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new \
  --remote-debugging-port="$PORT" --user-data-dir="$PROFILE" --no-first-run about:blank >/dev/null 2>&1 &
CHROME=$!
node "$HERE/cdp.mjs" "$PORT" "$2" "$PROFILE.steps.json"
CODE=$?
kill $CHROME
wait $CHROME 2>/dev/null
rm -rf "$PROFILE" "$PROFILE.steps.json"
exit $CODE
