#!/bin/bash
# Copy the widget scripts and the stylesheet into the rendered site, so that a change to them
# can be looked at without rendering again. `make render` does the same copy at the end.
cd "$(dirname "$0")/../../.." || exit 1
S=series/tabular-model
mkdir -p "docs/$S/widgets"
cp $S/widgets/*.js "docs/$S/widgets/"
cp $S/reads.css "docs/$S/"
for p in posts/tabular-model-*/widgets.js; do
  [ -d "docs/$(dirname "$p")" ] && cp "$p" "docs/$p"
done
[ -f $S/hub.js ] && [ -d "docs/$S" ] && cp $S/hub.js "docs/$S/"
exit 0
