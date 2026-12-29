#!/bin/bash
# sculpture.sh <direct|arras> <mode> : first picture, drags, edit time, memory and the host's longest wait.
# S is the scene, by default the exported sculpture, which is not in the repository. Its object to edit has to be
# /sopcreate1/sculpt, the one to move /sopcreate1/cloth. MOVE=1 drags the object only, SOAK=600 edits for ten minutes.
source "$(dirname "$0")/../env.sh"; free_or_stop; cd "$WORK"; use_houdini $2
[ -r "${S:=$WORK/veiled.usdc}" ] || { echo "no scene $S"; exit 2; }
S=$S PLUG=$(renderer $1) HDMOONRAY_INFO=1 limit ${LIM:-120} ./heavy > heavy-$1-$2.txt 2>&1
echo "== $1 $2 exit $?"; grep -E '^ROW|NOT CONV|rror' heavy-$1-$2.txt | cut -c1-230
