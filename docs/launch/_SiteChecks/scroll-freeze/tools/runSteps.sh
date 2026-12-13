#!/bin/bash
cd "C:/Users/User/AppData/Local/Temp/claude/s/193080717140/scratchpad"
node campaign3.mjs --browser chrome --site mock --plan seaSteps --reps 3 --results seasteps-results.jsonl
node campaign3.mjs --browser chrome --site mock --plan seaSteps --reps 3 --variations 1 --results seasteps-results.jsonl
node campaign3.mjs --browser firefox --site mock --plan seaSteps --reps 3 --results seasteps-results.jsonl
echo ALL-DONE
