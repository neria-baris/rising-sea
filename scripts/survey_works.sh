#!/bin/sh
# Data stage: survey stages up to moves (no critic), P works at a time.
# Usage: sh scripts/survey_works.sh [WORK ...]   (from the repo root; default: the first works; P=2 by default)
# Every stage skips work already done. Higher concurrency hits rate limits.
P=${P:-2}
WORKS=${*:-"sga1 sga4_1 ega1 fga tohoku esquisse deligne_weil1 deligne_weil2 deligne_hodge2 deligne_hodge3 illusie_1 weil1949 weil1951"}
run() {
  w=$1
  python -I survey.py extract "$w" --jobs 4 >> "corpus/$w/log.txt" 2>&1
  [ -f "corpus/$w/period.json" ] || python -I survey.py period "$w" >> "corpus/$w/log.txt" 2>&1
  python -I survey.py dossier "$w" --jobs 2 >> "corpus/$w/log.txt" 2>&1
  python -I survey.py moves "$w" >> "corpus/$w/log.txt" 2>&1
  echo "$w done: $(ls corpus/$w/dossiers 2>/dev/null | wc -l) dossier groups, $(grep -c FAILED corpus/$w/log.txt) failures"
}
for w in $WORKS; do echo "$w"; done | xargs -P "$P" -I{} sh -c "$(declare -f run); run {}"
