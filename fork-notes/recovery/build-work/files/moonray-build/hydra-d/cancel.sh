#!/bin/bash
set -eo pipefail
scratch=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
export MOONRAY_INSTALL_DIR=$(cd "${1:?staged prefix}" && pwd -P)
export HOUDINI_INSTALL_DIR=/Applications/Houdini/Houdini22.0.508
export HFS="$HOUDINI_INSTALL_DIR/Frameworks/Houdini.framework/Versions/Current/Resources"
export HOUDINI_USER_PREF_DIR="$scratch/prefs/houdini__HVER__" HOUDINI_PACKAGE_SKIP=1 TMPDIR="$scratch"
export HDMOONRAY_THREADS=4 HDMOONRAY_EXEC_MODE=scalar HDMOONRAY_LOCAL_RESERVED_CORES=4
export USDIMAGINGGL_ENGINE_ENABLE_SCENE_INDEX=1 HOUDINI_MAXTHREADS=4 OIIO_THREADS=2 OMP_NUM_THREADS=2
source "$MOONRAY_INSTALL_DIR/scripts/macOS/setupHoudini.sh"
exec "$HFS/bin/husk" -R HdMoonrayRendererPlugin -f 1 -n 1 -r 512 512 -o "$scratch/cancel.exr" "$scratch/beauty.usda"
