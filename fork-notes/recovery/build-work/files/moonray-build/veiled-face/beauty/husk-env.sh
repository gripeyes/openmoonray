#!/bin/bash
set -euo pipefail
probe=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
prefix=$(cd "$1" && pwd -P)
shift
export MOONRAY_INSTALL_DIR="$prefix"
export HOUDINI_INSTALL_DIR=/Applications/Houdini/Houdini22.0.508
export HFS="$HOUDINI_INSTALL_DIR/Frameworks/Houdini.framework/Versions/Current/Resources"
export HOUDINI_PACKAGE_SKIP=1 HOUDINI_USER_PREF_DIR="$probe/prefs/houdini__HVER__" TMPDIR="$probe"
export HDMOONRAY_THREADS=4 HDMOONRAY_LOCAL_RESERVED_CORES=4 HOUDINI_MAXTHREADS=4 OIIO_THREADS=2
export OCIO="$HOME/coding/authored-DRTs/config-acescg-ocio2.4.ocio"
unset DYLD_LIBRARY_PATH DYLD_INSERT_LIBRARIES DYLD_FALLBACK_LIBRARY_PATH
export PYTHONPATH="${PYTHONPATH:-}"
set +u

source "$prefix/scripts/macOS/setupHoudini.sh"
set -u

exec "$HFS/bin/husk" "$@"
