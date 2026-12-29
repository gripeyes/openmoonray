#!/bin/bash
unset DYLD_LIBRARY_PATH DYLD_FALLBACK_LIBRARY_PATH HOUDINI_PATH PXR_PLUGINPATH_NAME PXR_PLUGIN_PATH PYTHONPATH HOUDINI_USER_PREF_DIR
export MOONRAY_INSTALL_DIR=${INST:-/Applications/MoonRay/installs/openmoonray} HOUDINI_INSTALL_DIR=/Applications/Houdini/Houdini22.0.508
export HFS=$HOUDINI_INSTALL_DIR/Frameworks/Houdini.framework/Versions/Current/Resources
source $MOONRAY_INSTALL_DIR/scripts/macOS/setupHoudini.sh
export HDMOONRAY_EXEC_MODE=$1 HDMOONRAY_THREADS=4 HDMOONRAY_LOCAL_RESERVED_CORES=4
exec perl -e 'alarm shift; exec @ARGV' ${LIM:-58} ${BIN:-./live}
