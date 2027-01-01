#!/bin/bash
set -eo pipefail
scratch=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
stage=$(cd "$1" && pwd -P)
export MOONRAY_INSTALL_DIR="$stage"
export HOUDINI_INSTALL_DIR=/Applications/Houdini/Houdini22.0.508
export HFS="$HOUDINI_INSTALL_DIR/Frameworks/Houdini.framework/Versions/Current/Resources"
export HOUDINI_USER_PREF_DIR="$scratch/houdini-prefs"
export HOUDINI_PACKAGE_DIR="$scratch/houdini-packages"
export TMPDIR="$scratch"
export HDMOONRAY_EXEC_MODE=scalar
export USDIMAGINGGL_ENGINE_ENABLE_SCENE_INDEX=1
export HOUDINI_MAXTHREADS=4 OIIO_THREADS=2 OMP_NUM_THREADS=2
mkdir -p "$HOUDINI_USER_PREF_DIR" "$HOUDINI_PACKAGE_DIR" "$scratch/results"
source "$stage/scripts/macOS/setupHoudini.sh"
export DYLD_LIBRARY_PATH="$scratch/tbb"
export DYLD_PRINT_LIBRARIES=1
exec "$HFS/bin/hython" "$scratch/solaris.py" "$scratch/../src/testdata/sphere.usd" "$scratch/results/solaris.png"
