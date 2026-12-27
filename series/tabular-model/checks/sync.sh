#!/bin/bash
# Copy the widget scripts and the stylesheet into the rendered site, so that a change to them
# can be looked at without rendering again. `make render` does the same copy at the end.
cd "$(dirname "$0")/../../.." || exit 1
S=series/tabular-model
# Only what a render has put there: data-reader.js is for the tests, and no page loads it.
for f in $S/widgets/*.js; do
  [ -f "docs/$f" ] && cp "$f" "docs/$f"
done
cp $S/reads.css "docs/$S/"
for p in posts/tabular-model-*/widgets.js; do
  [ -d "docs/$(dirname "$p")" ] && cp "$p" "docs/$p"
done
[ -f $S/hub.js ] && [ -d "docs/$S" ] && cp $S/hub.js "docs/$S/"
exit 0
