#!/bin/bash
# run.sh <direct|arras> <mode> <tests> : live edits through Hydra without a window. PASS or FAIL per check.
# tests, with commas: basic drag pause size geo instances two cycle denoise aov mode switch look moved feature
source "$(dirname "$0")/../env.sh"; free_or_stop; cp "$NATIVE_TOOLS"/live/*.usda "$WORK"; cp -R "$WORK/scenes/tx" "$WORK" || exit 2; cd "$WORK"
export HDMOONRAY_INFO=1
f=live-$1-$2-$3.txt; use_houdini $2
S=${S:-$WORK/edit.usda} TX=$WORK/tx PLUG=$(renderer $1) T=$3 limit ${LIM:-120} ./stress > $f 2>&1; r=$?
echo "== $1 $2 $3 exit $r"; grep -E '^(PASS|FAIL|ALL|SOME|drag|first pic|closed|cycle|NO REND)|NOT CONV|Error:|ssert' $f | cut -c1-210 | head -40

[ "$r" -eq 0 ] && grep -q '^ALL PASS' "$f" || exit 1
if [ "$2" = metal ]; then
    if grep -Ei 'cannot draw|Native Metal stopped|falling back to CPU' "$f"; then exit 1; fi
    grep -q 'Native Metal finished in' "$f" || { echo "No native completion recorded"; exit 1; }
fi
