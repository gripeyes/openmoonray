#!/bin/bash
set -eo pipefail
scratch=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
export MOONRAY_INSTALL_DIR="$scratch/../install"
export HOUDINI_INSTALL_DIR=/Applications/Houdini/Houdini22.0.508
export HFS="$HOUDINI_INSTALL_DIR/Frameworks/Houdini.framework/Versions/Current/Resources"
export HOUDINI_PACKAGE_SKIP=1 HOUDINI_USER_PREF_DIR="$scratch/prefs/houdini__HVER__" TMPDIR="$scratch"
export HOUDINI_MAXTHREADS=4 OIIO_THREADS=2
export HDMOONRAY_THREADS=4 HDMOONRAY_EXEC_MODE=scalar HDMOONRAY_LOCAL_RESERVED_CORES=4 HDMOONRAY_INFO=1 HDMOONRAY_LOGLEVEL=4

source "$MOONRAY_INSTALL_DIR/scripts/macOS/setupHoudini.sh"
if [[ -n "${MOONRAY_PANEL_PROBE:-}" ]]; then export HOUDINI_PATH="$scratch:$HOUDINI_PATH"; fi
exe=$1;shift
exec "$HFS/bin/$exe" "$@"
