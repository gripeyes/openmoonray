#!/bin/bash
set -eo pipefail
scratch=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
export MOONRAY_INSTALL_DIR=$(cd "${1:?staged prefix}" && pwd -P)
export MOONRAY_HYDRA_D="$scratch"
export MOONRAY_HYDRA_SCENE="${2:?USD scene}"
export HOUDINI_INSTALL_DIR=/Applications/Houdini/Houdini22.0.508
export HFS="$HOUDINI_INSTALL_DIR/Frameworks/Houdini.framework/Versions/Current/Resources"
export HOUDINI_USER_PREF_DIR="$scratch/gui-prefs/houdini__HVER__" HOUDINI_PACKAGE_DIR="$scratch/packages"
export TMPDIR="$scratch" HOUDINI_PACKAGE_SKIP=1 HOUDINI_MAXTHREADS=4 OIIO_THREADS=2
export HDMOONRAY_EXEC_MODE=scalar HDMOONRAY_LOCAL_RESERVED_CORES=4
source "$MOONRAY_INSTALL_DIR/scripts/macOS/setupHoudini.sh"
export HOUDINI_PATH="$scratch/gui:${HOUDINI_PATH:-&}"
exec "$HFS/bin/houdini" -foreground
