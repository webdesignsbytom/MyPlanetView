#!/bin/bash
cd "C:/Users/User/AppData/Local/Temp/claude/s/193080717140/scratchpad" || exit 1
run() { echo "=== $* ==="; timeout 2400 node campaign4.mjs "$@" --results after-results.jsonl 2>&1; }
run --browser chrome --site mock --plan after --reps 1
run --browser chrome --site mock --plan after --reps 1 --variations 1
run --browser msedge --site mock --plan after --reps 1
run --browser firefox --site mock --plan after --reps 1
pair() {
  rm -f stop-load
  echo "=== pair: both windows with the $1 sea ==="
  timeout 900 node loadWindow2.mjs map 420 "$1" &
  LOADER=$!
  sleep 90
  if [ "$1" = old ]; then timeout 900 node campaign4.mjs --browser chrome --site mock --plan afterPair --reps 1 --oldSea 1 --results after-results.jsonl 2>&1
  else timeout 900 node campaign4.mjs --browser chrome --site mock --plan afterPair --reps 1 --results after-results.jsonl 2>&1; fi
  touch stop-load
  wait $LOADER
  rm -f stop-load
}
pair new
pair old
echo "=== AFTER DONE ==="
