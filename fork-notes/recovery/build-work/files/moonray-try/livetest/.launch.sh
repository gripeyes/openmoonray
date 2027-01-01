#!/bin/bash
# Try the NEW MoonRay build in Houdini 22 without replacing the installed one.
# Usage: houdini-new-moonray.sh [scalar|vectorized|xpu] [scene.hip]
# Own preferences, no other Houdini packages. The installed MoonRay stays untouched.
set -eo pipefail
here="/path/to/local-home/coding/moonray-try/livetest/.."
mode="${1:-vectorized}"
[ $# -gt 0 ] && shift
case "$mode" in scalar|vectorized|xpu) ;; *) echo "Mode must be scalar, vectorized or xpu"; exit 2;; esac
unset DYLD_LIBRARY_PATH DYLD_FALLBACK_LIBRARY_PATH HOUDINI_PATH PXR_PLUGINPATH_NAME PXR_PLUGIN_PATH PYTHONPATH
export MOONRAY_INSTALL_DIR="${NEW_MOONRAY:-$HOME/coding/moonray-build/install}"
export HOUDINI_INSTALL_DIR=/Applications/Houdini/Houdini22.0.508
export HFS="$HOUDINI_INSTALL_DIR/Frameworks/Houdini.framework/Versions/Current/Resources"
source "$MOONRAY_INSTALL_DIR/scripts/macOS/setupHoudini.sh"
# A separate preferences folder keeps your own packages (and the installed MoonRay) out.
export HOUDINI_USER_PREF_DIR="$here/prefs/houdini__HVER__"
mkdir -p "$here/prefs/houdini22.0"
export HOUDINI_PATH="/path/to/local-home/coding/moonray-try/livetest/hpath:$HOUDINI_PATH"
export HDMOONRAY_EXEC_MODE="$mode"
if [ -n "${TRY_PRINT:-}" ]; then export DYLD_PRINT_LIBRARIES=1; fi
if [ -n "${TRY_HYTHON:-}" ]; then exec "$HFS/bin/hython" "$@"; fi
echo "Starting Houdini with the new MoonRay, mode: $mode"
exec "$HOUDINI_INSTALL_DIR/Houdini FX 22.0.508.app/Contents/MacOS/houdinifx" -foreground "$@"
