#!/bin/bash
# Live Direct exercise on a COPY of the exported sculpture, with private Houdini startup files.
set -eo pipefail
source "$(dirname "$0")/../env.sh"
free_or_stop
src=${1:?pass the exported Veiled Face USD}
mode=${2:-metal}
base="$NATIVE_TOOLS/../../batch-36/window-test"
export LIVETEST=edits LIVETEST_TAG="direct-$mode" LIVETEST_DIR="$WORK/window"
export HDMOONRAY_INFO=1 HOUDINI_MAXTHREADS=4 OIDN_NUM_THREADS=4
d=$LIVETEST_DIR
mkdir -p "$d/hpath/python3.13libs" "$d/out"
cp "$src" "$d/veiled.usdc"
cp "$base/edit_lop.py" "$d/"
cp "$base/uiready.py" "$d/hpath/python3.13libs/"
# Reuse the edit sequence, select Direct and skip the Arras worker wait.
sed -e "s/'debug' not in n.lower()/('debug' in n.lower() or 'direct' in n.lower())/" \
    -e '/while not worker() and time.time()-t<30:/d' \
    -e "s/worker started after/direct viewport after/" \
    -e 's/limit=20/limit=9/' "$base/livetest.py" > "$d/livetest.py"
use_houdini "$mode"
export HOUDINI_PATH="$d/hpath:$HOUDINI_PATH"
export HOUDINI_USER_PREF_DIR="$d/prefs/houdini__HVER__"
mkdir -p "$d/prefs/houdini22.0"
out="$d/out/$LIVETEST_TAG"
rm -f "$out/result.txt"
free_or_stop
limit 210 "$HOUDINI_INSTALL_DIR/Houdini FX 22.0.508.app/Contents/MacOS/houdinifx" -foreground >"$out.console.log" 2>&1
cat "$out/result.txt"
grep -q FINISHED "$out/result.txt"
if grep -E 'LOP errors|first change NONE|COVERED|TIME LIMIT|total diff 0\.0 |after resume 0\.0$' "$out/result.txt"; then exit 1; fi
if [ "$mode" = metal ]; then
    if grep -Ei 'cannot draw|Native Metal stopped|falling back to CPU' "$out.console.log"; then exit 1; fi
    grep -q 'Native Metal finished in' "$out.console.log"
fi
