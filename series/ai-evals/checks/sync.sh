#!/bin/bash
# Copy the widget scripts and the stylesheet into the rendered site, so that a change to them
# can be looked at without rendering again. `make render` does the same copy at the end.
cd "$(dirname "$0")/../../.." || exit 1
S=series/ai-evals
# Only what a render has put there.
for f in $S/widgets/*.js; do
  [ -f "docs/$f" ] && cp "$f" "docs/$f"
done
cp $S/evals.css "docs/$S/"
for p in posts/evals-*/widgets.js; do
  [ -d "docs/$(dirname "$p")" ] && cp "$p" "docs/$p"
done
exit 0
