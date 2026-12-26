#!/bin/bash
# Open a rendered page in a fresh headless Chrome, run a list of steps on it, and print what
# they return. "SHOTDIR" in the steps becomes the screenshot folder.
#   SHOTS=<folder> series/favorable-games/checks/page_shots.sh <steps.json> <url>
# docs/ is served on port 8765. If nobody serves it, this script does, and stops afterwards.
# A Chrome profile that has been used many times once stopped running the page's OJS cells,
# so every run gets a new one.
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=$(cd "$HERE/../../.." && pwd)
SHOTS=${SHOTS:-${TMPDIR:-/tmp}/favgames/shots}
PORT=${PORT:-9338}
SITE=$(echo "$2" | sed -E 's#^(https?://[^/]+)/.*#\1/#')
mkdir -p "$SHOTS"

SERVER=
if ! curl -s -o /dev/null "$SITE"; then
  "$REPO/.venv/bin/python" "$HERE/serve_docs.py" "$REPO/docs" 8765 >/dev/null 2>&1 &
  SERVER=$!
  for _ in $(seq 50); do
    curl -s -o /dev/null "$SITE" && break
    sleep 0.1
  done
fi

PROFILE=$(mktemp -d "${TMPDIR:-/tmp}/favgames-chrome.XXXXXX")
sed "s#SHOTDIR#$SHOTS#g" "$1" >"$PROFILE.steps.json"
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new \
  --remote-debugging-port="$PORT" --user-data-dir="$PROFILE" --no-first-run about:blank >/dev/null 2>&1 &
CHROME=$!
node "$HERE/cdp.mjs" "$PORT" "$2" "$PROFILE.steps.json" | tee "$PROFILE.log"
CODE=${PIPESTATUS[0]}
# A page with a problem, a step that threw or a message in the console is a failure.
if grep -qE '"problems":\["|THREW|no element|EXCEPTION|LOG ' "$PROFILE.log"; then
  echo "THE PAGE HAS PROBLEMS"
  CODE=1
fi
kill $CHROME $SERVER
wait $CHROME $SERVER 2>/dev/null
rm -rf "$PROFILE" "$PROFILE.steps.json" "$PROFILE.log"
exit $CODE
