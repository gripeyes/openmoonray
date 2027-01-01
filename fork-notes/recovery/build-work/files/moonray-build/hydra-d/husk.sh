#!/bin/bash
set -eo pipefail
scratch=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
stage=$(cd "${1:?staged prefix}" && pwd -P)
export MOONRAY_INSTALL_DIR="$stage"
export HOUDINI_INSTALL_DIR=/Applications/Houdini/Houdini22.0.508
export HFS="$HOUDINI_INSTALL_DIR/Frameworks/Houdini.framework/Versions/Current/Resources"
export HOUDINI_USER_PREF_DIR="$scratch/prefs/houdini__HVER__" HOUDINI_PACKAGE_SKIP=1 TMPDIR="$scratch"
export HDMOONRAY_THREADS=4 HDMOONRAY_EXEC_MODE=scalar HDMOONRAY_LOCAL_RESERVED_CORES=4
export HDMOONRAY_ENABLE_DENOISE=1 HDMOONRAY_ENABLE_DENOISE_OIDN=1
export USDIMAGINGGL_ENGINE_ENABLE_SCENE_INDEX=1 HOUDINI_MAXTHREADS=4 OIIO_THREADS=2 OMP_NUM_THREADS=2
mkdir -p "$scratch/prefs" "$scratch/packages"
source "$stage/scripts/macOS/setupHoudini.sh"
"$HFS/bin/hython" "$scratch/scene.py" "${2:?USD scene}" "$scratch"
cd "$scratch"
for case in beauty aov; do
    "$HFS/bin/husk" -R HdMoonrayRendererPlugin -f 1 -n 1 -o "$scratch/$case.exr" "$scratch/$case.usda" > "$scratch/$case.log" 2>&1
    test -s "$scratch/$case.exr"
done
