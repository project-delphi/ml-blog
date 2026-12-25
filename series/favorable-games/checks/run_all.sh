#!/bin/bash
# The automatic checks of the whole series, without a render: the numbers and the lab of every
# part, and the tests of the package.
#   series/favorable-games/checks/run_all.sh            all eleven parts
#   series/favorable-games/checks/run_all.sh 3 4        some of them
# Three lanes run side by side. The exit code is 0 only if every check passed.
cd "$(dirname "$0")/../../.." || exit 2
LOGS=${LOGS:-${TMPDIR:-/tmp}/favgames}/all
PY=$PWD/.venv-favorable-games/bin/python
F=series/favorable-games
[ $# -gt 0 ] && PARTS=("$@") || PARTS=(1 2 3 4 5 6 7 8 9 10 11)
rm -rf "$LOGS"
mkdir -p "$LOGS"

(for n in "${PARTS[@]}"; do
  nice -n 10 "$PY" $F/checks/part${n}_prose.py >"$LOGS/numbers$n.log" 2>&1
  echo $? >"$LOGS/numbers$n.code"
done) &
(for n in "${PARTS[@]}"; do
  nice -n 10 node $F/widgets/check_part$n.mjs >"$LOGS/lab$n.log" 2>&1
  echo $? >"$LOGS/lab$n.code"
done) &
(cd $F && nice -n 10 "$PY" -m pytest -q python/tests >"$LOGS/pytest.log" 2>&1
  echo $? >"$LOGS/pytest.code") &
# The play labs under the tables of random variables, and the tables themselves, for all
# fifteen posts at once. The tables are read from the frozen records. Then the labs that
# follow the number of tosses, for every page that has one, the betting game of page 1.1, the
# ride of page 1.5, the ticket game of page 7.2, the distribution lab of the variables page, and
# the page that counts the heads, with its lab and its Python.
(nice -n 10 node $F/widgets/check_play.mjs >"$LOGS/play.log" 2>&1
  echo $? >"$LOGS/play.code"
  nice -n 10 "$PY" $F/checks/rv_tables.py >"$LOGS/tables.log" 2>&1
  echo $? >"$LOGS/tables.code"
  nice -n 10 "$PY" $F/checks/letters.py >"$LOGS/letters.log" 2>&1
  echo $? >"$LOGS/letters.code"
  nice -n 10 "$PY" $F/checks/reading_time.py >"$LOGS/reading.log" 2>&1
  echo $? >"$LOGS/reading.code"
  nice -n 10 node $F/widgets/check_nlab.mjs >"$LOGS/nlab.log" 2>&1
  echo $? >"$LOGS/nlab.code"
  nice -n 10 node $F/widgets/check_betgame.mjs >"$LOGS/betgame.log" 2>&1
  echo $? >"$LOGS/betgame.code"
  nice -n 10 node $F/widgets/check_ridelab.mjs >"$LOGS/ridelab.log" 2>&1
  echo $? >"$LOGS/ridelab.code"
  nice -n 10 node $F/widgets/check_ticketgame.mjs >"$LOGS/ticketgame.log" 2>&1
  echo $? >"$LOGS/ticketgame.code"
  nice -n 10 node $F/widgets/check_distlab.mjs >"$LOGS/distlab.log" 2>&1
  echo $? >"$LOGS/distlab.code"
  nice -n 10 node $F/widgets/check_headslab.mjs >"$LOGS/headslab.log" 2>&1
  echo $? >"$LOGS/headslab.code"
  nice -n 10 "$PY" $F/checks/heads_page.py >"$LOGS/headspage.log" 2>&1
  echo $? >"$LOGS/headspage.code") &
wait

BAD=0
report() { # what, file
  code=$(cat "$LOGS/$2.code")
  [ "$code" = 0 ] || BAD=1
  echo "$1: exit $code, $(tail -1 "$LOGS/$2.log")"
  grep -h 'FAIL' "$LOGS/$2.log" | head -5
}
for n in "${PARTS[@]}"; do
  report "part $n, numbers" "numbers$n"
  report "part $n, lab" "lab$n"
done
report "tests" pytest
report "play labs" play
report "tables of random variables" tables
report "table of letters" letters
report "reading time and boxes" reading
report "labs over the tosses" nlab
report "betting game" betgame
report "ride lab" ridelab
report "ticket game" ticketgame
report "distribution lab" distlab
report "count the heads" headslab
report "count the heads, its Python" headspage
exit $BAD
