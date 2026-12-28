#!/bin/bash
# run.sh edits|recovery vectorized|xpu : own preferences, new build, never saves the scene
d=$(cd "$(dirname "$0")" && pwd -P); export LIVETEST=$1 LIVETEST_DIR=$d LIVETEST_TAG=$1-$2
awk -v h="$d/.." -v p="$d/hpath" '/^here=/{print "here=\"" h "\"";next} {print} /^mkdir -p/{print "export HOUDINI_PATH=\"" p ":$HOUDINI_PATH\""}' "$d/../houdini-new-moonray.sh" > "$d/.launch.sh"
mkdir -p "$d/out/$1-$2"; rm -f "$d/out/$1-$2/result.txt"
export HDM_LOG_FILE=$d/out/$1-$2.hdm.log; s=$(date +%s)
bash "$d/.launch.sh" $2 > "$d/out/$1-$2.console.log" 2>&1 & p=$!
# hard limit: this script's own Houdini is ended, never anyone else's
( for i in {1..90}; do [ -s "$d/out/$1-$2/result.txt" ] && break; sleep 1; done; sleep ${LIVETEST_KILL:-150}; if kill -0 $p 2>/dev/null; then echo "HARD LIMIT, ending my Houdini"; sample $p 1 -file "$d/out/$1-$2.stuck.txt" >/dev/null 2>&1; kill $p; sleep 3; kill -9 $p 2>/dev/null; fi ) & g=$!
wait $p; rc=$?; pkill -P $g 2>/dev/null; kill $g 2>/dev/null
echo "exit $rc after $(( $(date +%s)-s ))s"; cat "$d/out/$1-$2/result.txt"
