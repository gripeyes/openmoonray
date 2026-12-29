#!/bin/bash
# run.sh <direct|arras> <mode> <tests> : live edits through Hydra without a window. PASS or FAIL per check.
# tests, with commas: basic drag pause size geo two cycle denoise aov mode switch look moved feature
source "$(dirname "$0")/../env.sh"; free_or_stop; cp "$NATIVE_TOOLS"/live/*.usda "$WORK"; cp -R "$WORK/scenes/tx" "$WORK" || exit 2; cd "$WORK"
f=live-$1-$2-$3.txt; use_houdini $2
S=${S:-$WORK/edit.usda} TX=$WORK/tx PLUG=$(renderer $1) T=$3 limit ${LIM:-120} ./stress > $f 2>&1; r=$?
echo "== $1 $2 $3 exit $r"; grep -E '^(PASS|FAIL|ALL|SOME|drag|first pic|closed|cycle|NO REND)|NOT CONV|rror|ssert' $f | cut -c1-210 | head -40
