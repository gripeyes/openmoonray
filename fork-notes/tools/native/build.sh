#!/bin/bash
# build.sh [target...] : copies the sources to the build folder, compiles what changed and stages it.
# Needs the owner's yes, like every build. Pauses while SpektraSynthetic compiles or memory is short.
# Targets are folders of the build, for example moonray/moonray/lib/rendering/all. Without any: everything of ours.
source "$(dirname "$0")/env.sh"; R=$(cd "$NATIVE_TOOLS/../../.." && pwd -P)/moonray; S=$MOONRAY_BUILD/src/moonray; O=$MOONRAY_BUILD/obj; L=$WORK/build.log
[[ "$INST" == "$MOONRAY_BUILD/install" && -d "$O" ]] || { echo "Use a staged build tree"; exit 1; }
free_or_stop
for m in materialx_shaders mcrt_denoise moonray hydra/hdMoonray moonray_arras/mcrt_computation moonshine scene_rdl2 moonray_dcc_plugins; do rsync -rcl --exclude .git --exclude .DS_Store "$R/$m/" "$S/$m/" || exit 1; done
export MOONRAY_WORK_ROOT=$MOONRAY_BUILD ISPC=${ISPC:-/Applications/MoonRay/installs/bin/ispc} SDKROOT=$(xcrun --show-sdk-path)
[ $# -gt 0 ] || set -- moonray/materialx_shaders/all moonray/mcrt_denoise/all moonray/moonray/lib/rendering/all moonray/moonray/lib/application/all moonray/moonray/cmd/all moonray/moonray_arras/all moonray/hydra/hdMoonray/all moonray/moonshine/dso/material/all
busy() { pgrep -x 'swift-frontend|husk|execComp|hindie|houdinifx' >/dev/null; }
while busy; do sleep 5; done
# Invoking Makefile2 directly bypasses CMake's normal dependency check.
# Refresh changed source build rules before requesting the incremental targets.
if find "$S" \( -name CMakeLists.txt -o -name '*.cmake' -o -name '*.in' \) -newer "$O/Makefile" -print -quit | grep -q .; then
    bash "$MOONRAY_BUILD/configure.sh" > "$WORK/configure.log" 2>&1 || { tail -12 "$WORK/configure.log"; exit 1; }
fi
set -m; nice -n 10 make -f CMakeFiles/Makefile2 -C "$O" -j2 "$@" > "$L" 2>&1 & p=$!
while kill -0 $p 2>/dev/null; do
    [ "$(df -g "$MOONRAY_BUILD" | awk 'NR==2{print $4}')" -lt $((MIN_FREE_GIB + 1)) ] && { kill -TERM -- -$p; echo "stopped, disk low"; exit 3; }
    f=$(memory_pressure -Q | awk '/free percentage/{print $NF+0}')
    if [ "$f" -lt 20 ] || pgrep -x swift-frontend >/dev/null; then kill -STOP -- -$p; else kill -CONT -- -$p; fi 2>/dev/null
    sleep 3
done
wait $p; r=$?; echo "make exit $r"; grep -iE 'error[: ]|\*\*\*' "$L" | head -12; [ $r = 0 ] || exit $r
cd "$O"; for d in moonray/materialx_shaders moonray/mcrt_denoise moonray/moonray/lib/rendering moonray/moonray/lib/application moonray/moonray/cmd moonray/hydra moonray/moonray_arras moonray/moonshine moonray/moonshine_usd; do
    cmake --install $d --prefix "$INST" > "$WORK/install.log" 2>&1 || { echo "staging failed in $d"; tail -3 "$WORK/install.log"; exit 1; }
done
# The Houdini nodes are generated files, nothing to compile
for d in otls docs soho python3.13libs toolbar; do rsync -rc --exclude .DS_Store "$R/moonray_dcc_plugins/houdini/$d/" "$INST/plugin/houdini/$d/" || exit 1; done
if [ -n "$OIDN_SDK" ] || [ -d "$INST/lib/oidn-2.5.1" ]; then
    bash "$NATIVE_TOOLS/stage-oidn.sh" "${OIDN_SDK:-$INST/lib/oidn-2.5.1}" || exit 1
fi
echo "staged in $INST"
