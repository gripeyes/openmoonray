#!/bin/bash
# husk.sh <install> <mode> <out> [renderer]
unset DYLD_LIBRARY_PATH DYLD_FALLBACK_LIBRARY_PATH HOUDINI_PATH PXR_PLUGINPATH_NAME PXR_PLUGIN_PATH PYTHONPATH HOUDINI_USER_PREF_DIR
export MOONRAY_INSTALL_DIR=$1 HOUDINI_INSTALL_DIR=/Applications/Houdini/Houdini22.0.508
export HFS=$HOUDINI_INSTALL_DIR/Frameworks/Houdini.framework/Versions/Current/Resources
source $1/scripts/macOS/setupHoudini.sh >/dev/null
export HDMOONRAY_EXEC_MODE=$2 HDMOONRAY_THREADS=4 HDMOONRAY_LOCAL_RESERVED_CORES=4 HOUDINI_USER_PREF_DIR=$HOME/coding/moonray-try/prefs/houdini__HVER__
s=$(date +%s); perl -e 'alarm 55; exec @ARGV' $HFS/bin/husk -R ${4:-HdMoonrayRendererPlugin} -c ${CAM:-/cam} -r 384 96 -o $3 ~/coding/moonray-dev/batch-46/hou/t.usda > $3.log 2>&1; echo "$3 exit $? $(( $(date +%s)-s )) s"; grep -iE 'error|fatal' $3.log | head -3 | cut -c1-160
