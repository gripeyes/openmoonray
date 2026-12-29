#!/bin/bash
# build.sh : compiles stress.cc and heavy.cc against Houdini's USD, into $WORK
source "$(dirname "$0")/../env.sh"; cd "$NATIVE_TOOLS/live"
V=$HOUDINI_INSTALL_DIR/Frameworks/Houdini.framework/Versions/Current; H=$V/Libraries; T=$V/Resources/toolkit/include
P=$HOUDINI_INSTALL_DIR/Frameworks/Python.framework/Versions/3.13/Python
L=(-L$H -lpxr_python -Wl,-undefined,dynamic_lookup)
for l in usdImagingGL usd sdf gf tf vt hd hdx ar cameraUtil glf hgi js plug trace work arch usdImaging usdGeom usdShade; do [ -e $H/libpxr_$l.dylib ] && L+=(-lpxr_$l); done
for n in ${LIVE_TARGETS:-stress heavy}; do
    clang++ -std=c++20 -O1 -w -isystem $T -isystem $T/python3.13 $n.cc "${L[@]}" $H/libhboost_python313.dylib $H/libtbb.dylib $P -Wl,-rpath,$H -o "$WORK/$n" || exit 1
    install_name_tool -change @rpath/Python $P "$WORK/$n" 2>/dev/null; codesign -f -s - "$WORK/$n" 2>/dev/null
done; echo built
