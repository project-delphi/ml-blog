#!/bin/bash
# Run every page's browser steps, one page and one Chrome at a time, and print a verdict
# for each. The pages must be rendered into docs/ first.
#
#   series/how-machines-speak/checks/browse_all.sh [width] [theme]
#   series/how-machines-speak/checks/browse_all.sh 390 dark
#
# The full output of each run goes to $LOGS/<page>-<width>-<theme>.log. The script exits
# with the number of pages that had problems.
HERE=$(cd "$(dirname "$0")" && pwd)
WIDTH=${1:-1300}
THEME=${2:-light}
LOGS=${LOGS:-${TMPDIR:-/tmp}/hmspeak/logs}
mkdir -p "$LOGS"

PAGES="
hub:series/how-machines-speak/
part1:posts/how-machines-speak-numbers-in-a-word/
part2:posts/how-machines-speak-waveform-to-image/
part3:posts/how-machines-speak-where-labels-come-from/
part4:posts/how-machines-speak-before-deep-learning/
part5:posts/how-machines-speak-wavenet-tacotron-fastspeech/
part6:posts/how-machines-speak-many-correct-outputs/
part7:posts/how-machines-speak-speech-as-language/
part8:posts/how-machines-speak-noise-to-speech/
part9:posts/how-machines-speak-which-system-spoke/
part10:posts/how-machines-speak-laptop-or-gpu/
part11:posts/how-machines-speak-where-useful/
"

BAD=0
for entry in $PAGES; do
  name=${entry%%:*}
  page=${entry#*:}
  log="$LOGS/$name-$WIDTH-$THEME.log"
  "$HERE/browse.sh" "$HERE/steps/$name.json" "$page" "$WIDTH" "$THEME" >"$log" 2>&1
  code=$?
  verdict=$(grep -E '^(PAGE OK|THE PAGE HAS PROBLEMS)' "$log" | tail -1)
  failed=$(grep -cE '^ *(FAIL|not ok|✗)' "$log")
  echo "$name  $WIDTH $THEME  exit $code  ${verdict:-no verdict}  failed steps: $failed"
  [ "$code" -ne 0 ] && BAD=$((BAD + 1))
done
exit $BAD
