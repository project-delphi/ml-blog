#!/bin/bash
# Every check that needs neither Quarto nor a browser: the Python regression tests, then
# each lab's node check. Run it from anywhere; it needs the series venv and node.
#
#   series/how-machines-speak/checks/run_all.sh
#
# The node checks read checks/ref/*.json, which `-m hmspeak.runs.refs` writes; the last
# Python test fails if those files are not what the package computes today.
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=$(cd "$HERE/../../.." && pwd)
BAD=0

echo "== pytest"
"$REPO/.venv-how-machines-speak/bin/python" -m pytest "$HERE/../python/tests" -q -p no:cacheprovider || BAD=$((BAD + 1))

for check in "$HERE"/../widgets/check_*.mjs; do
  name=$(basename "$check")
  out=$(node "$check" 2>&1)
  code=$?
  echo "== $name: $(echo "$out" | tail -1)"
  if [ "$code" -ne 0 ]; then
    echo "$out" | grep -iE 'fail|error' | head -10
    BAD=$((BAD + 1))
  fi
done

echo "checks with problems: $BAD"
exit $BAD
