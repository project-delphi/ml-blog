#!/bin/sh
# Serve the rendered site and drive one page of the series in headless Chrome.
#
#   tests/browser/check.sh part-01-splits [--dark] [--shots <folder>] [--random 200]
#                                         [--steps <file.json>] [--width 1280]
#
# The server and the browser live only as long as this command. The ports are this
# series' own (web 8933, Chrome 9533): another session's check on the same ports
# would answer in its place. Set TSM_WEB_PORT or TSM_CHROME_PORT to move them.
set -eu

page="$1"
shift
here=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$here/../../../.." && pwd)
web="${TSM_WEB_PORT:-8933}"
chrome="${TSM_CHROME_PORT:-9533}"
url="http://127.0.0.1:$web/posts/ts-metrics-series/$page.html"

for port in "$web" "$chrome"; do
  if lsof -nP -iTCP:"$port" -sTCP:LISTEN >/dev/null 2>&1; then
    echo "port $port is in use: another check is running, or set TSM_WEB_PORT / TSM_CHROME_PORT" >&2
    exit 2
  fi
done

"$root/.venv-ts-metrics/bin/python" -I "$here/serve.py" "$root/docs" "$web" &
server=$!
trap 'kill "$server" 2>/dev/null || true' EXIT INT TERM

# The server answers for this page, and not with another site's 404.
tries=0
until curl -sf -o /dev/null "$url"; do
  tries=$((tries + 1))
  if [ "$tries" -gt 50 ]; then
    echo "no page at $url: render it first" >&2
    exit 2
  fi
  sleep 0.1
done

node "$here/browse.mjs" "$url" --port "$chrome" "$@"
