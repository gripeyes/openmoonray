#!/bin/bash
# build.sh [target...] : copies the sources to the build folder, compiles what changed and stages it.
# Needs the owner's yes, like every build. Pauses while SpektraSynthetic compiles or memory is short.
# Targets are folders of the build, for example moonray/moonray/lib/rendering/all. Without any: everything of ours.
source "$(dirname "$0")/env.sh"; R=$(cd "$NATIVE_TOOLS/../../.." && pwd -P)/moonray; S=$MOONRAY_BUILD/src/moonray; O=$MOONRAY_BUILD/obj; L=$WORK/build.log
for m in moonray hydra/hdMoonray moonray_arras/mcrt_computation moonshine scene_rdl2 moonray_dcc_plugins; do rsync -rc --exclude .git "$R/$m/" "$S/$m/" 2>/dev/null; done
export MOONRAY_WORK_ROOT=$MOONRAY_BUILD ISPC=${ISPC:-/Applications/MoonRay/installs/bin/ispc} SDKROOT=$(xcrun --show-sdk-path)
[ $# -gt 0 ] || set -- moonray/moonray/lib/rendering/all moonray/moonray/lib/application/all moonray/moonray/cmd/all moonray/moonray_arras/all moonray/hydra/hdMoonray/all moonray/moonshine/dso/material/all
busy() { pgrep -x 'swift-frontend|husk|execComp|houdinifx' >/dev/null; }
while busy; do sleep 5; done
set -m; nice -n 10 make -f CMakeFiles/Makefile2 -C "$O" -j2 "$@" > "$L" 2>&1 & p=$!
while kill -0 $p 2>/dev/null; do
    [ "$(df -g "$MOONRAY_BUILD" | awk 'NR==2{print $4}')" -lt $((MIN_FREE_GIB + 1)) ] && { kill -TERM -- -$p; echo "stopped, disk low"; exit 3; }
    f=$(memory_pressure -Q | awk '/free percentage/{print $NF+0}')
    if [ "$f" -lt 20 ] || pgrep -x swift-frontend >/dev/null; then kill -STOP -- -$p; else kill -CONT -- -$p; fi 2>/dev/null
    sleep 3
done
wait $p; r=$?; echo "make exit $r"; grep -iE 'error[: ]|\*\*\*' "$L" | head -12; [ $r = 0 ] || exit $r
cd "$O"; for d in moonray/moonray/lib/rendering moonray/moonray/lib/application moonray/moonray/cmd moonray/hydra moonray/moonray_arras moonray/moonshine/dso/material; do
    cmake --install $d --prefix "$INST" > "$WORK/install.log" 2>&1 || { echo "staging failed in $d"; tail -3 "$WORK/install.log"; exit 1; }
done
# The Houdini nodes are generated files, nothing to compile
for d in otls docs soho; do rsync -rc "$R/moonray_dcc_plugins/houdini/$d/" "$INST/plugin/houdini/$d/"; done; echo "staged in $INST"
