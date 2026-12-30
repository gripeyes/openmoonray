# Sourced by the tools here. Set these before if your folders differ.
export NATIVE_TOOLS=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
export MOONRAY_BUILD=${MOONRAY_BUILD:-$HOME/coding/moonray-build}          # holds src, obj, install
export INST=${INST:-$MOONRAY_BUILD/install}                                # the MoonRay that is tested
export WORK=${WORK:-$HOME/coding/moonray-dev/native-test}                  # pictures and logs, never the repository
export HOUDINI_INSTALL_DIR=${HOUDINI_INSTALL_DIR:-/Applications/Houdini/Houdini22.0.508}
export HFS=$HOUDINI_INSTALL_DIR/Frameworks/Houdini.framework/Versions/Current/Resources
export MIN_FREE_GIB=${MIN_FREE_GIB:-2}
mkdir -p "$WORK"

# One heavy job at a time on this Mac
free_or_stop() {
    if pgrep -x 'husk|execComp|hindie|houdinifx|hython|moonray|swift-frontend|make' >/dev/null; then echo "REFUSED: another job runs"; exit 9; fi
    [ "$(df -g "$WORK" | awk 'NR==2{print $4}')" -ge "$MIN_FREE_GIB" ] || { echo "REFUSED: disk is nearly full"; exit 9; }
}
limit() { local s=$1; shift; perl -e 'alarm shift; exec @ARGV' "$s" "$@"; }

# MoonRay's own program, without Houdini
use_moonray() { source "$1/scripts/setup.sh" >/dev/null 2>&1; export RDL2_DSO_PATH=$1/rdl2dso; }

# Houdini's USD with the tested MoonRay and with preferences of its own
use_houdini() {
    unset DYLD_LIBRARY_PATH DYLD_FALLBACK_LIBRARY_PATH HOUDINI_PATH PXR_PLUGINPATH_NAME PXR_PLUGIN_PATH PYTHONPATH HOUDINI_USER_PREF_DIR
    export MOONRAY_INSTALL_DIR=$INST
    source "$INST/scripts/macOS/setupHoudini.sh" >/dev/null
    export HDMOONRAY_EXEC_MODE=$1 HDMOONRAY_THREADS=4 HDMOONRAY_LOCAL_RESERVED_CORES=4
    export HOUDINI_USER_PREF_DIR=$WORK/prefs/houdini__HVER__; mkdir -p "$WORK/prefs/houdini22.0"
}
renderer() { [ "$1" = direct ] && echo HdMoonrayRendererDebugPlugin || echo HdMoonrayRendererPlugin; }
