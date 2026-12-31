#!/bin/bash
# WORK=/path/to/scratch workflow.sh <mode> <prefix> <showcase.hip> [preferences to copy]
# The showcase comes from build_moonray_showcase.py of the texture builder.
# With a preferences folder its packages load as they do for the artist. Otherwise ATB names the texture builder.
set -eo pipefail
here=$(cd "$(dirname "$0")" && pwd -P); mode=$1; export INST=$(cd "$2" && pwd -P); hip=$3; user=$4
source "$here/../../env.sh"; free_or_stop
export WORKFLOW_RUN=$(mktemp -d "$WORK/workflow-$mode.XXXXXX"); cd "$WORKFLOW_RUN"; echo "$WORKFLOW_RUN"
mkdir -p hpath/python3.13libs prefs/houdini22.0 tmp textures
cp "$here/workflow_test.py" hpath/python3.13libs/
echo 'import workflow_test; workflow_test.start()' > hpath/python3.13libs/uiready.py
cp "$hip" showcase.hip; export WORKFLOW_HIP=$PWD/showcase.hip WORKFLOW_TEXTURES=$PWD/textures
oiiotool --pattern checker:width=32:height=32:color1=.8,.3,.1:color2=.2,.1,.05 256x256 3 -d uint8 -o textures/panel_BaseColor.png
oiiotool --pattern checker:width=16:height=16:color1=.6,.6,.6:color2=.2,.2,.2 256x256 3 -d uint8 -o textures/panel_Roughness.png
if [ -n "$user" ]; then
    unset PYTHONPATH HOUDINI_PATH PXR_PLUGINPATH_NAME PXR_PLUGIN_PATH HOUDINI_PACKAGE_SKIP
    rsync -a --exclude backup --exclude dso.cache --exclude stats "$user/" prefs/houdini22.0/
    export HOUDINI_PATH="$PWD/hpath:&"
else
    export HOUDINI_PACKAGE_SKIP=1; use_houdini "$mode"
    export HOUDINI_PATH="$PWD/hpath:$HOUDINI_PATH" PYTHONPATH="$ATB/python:$PYTHONPATH" HOUDINI_OTLSCAN_PATH="$ATB/otls;&"
fi
export HOUDINI_USER_PREF_DIR="$PWD/prefs/houdini__HVER__" HOUDINI_TEMP_DIR="$PWD/tmp"
export WORKFLOW_MODE=$mode HDM_LOG_FILE="$PWD/hydra.log" MOONRAY_NATIVE_PROFILE=1 HDMOONRAY_THREADS=4 HDMOONRAY_INFO=1 HOUDINI_MAXTHREADS=4 HOUDINI_NO_START_PAGE_SPLASH=1
status=0; [ -n "$OCIO" ] || echo "No OCIO is set. The texture builder will ask for it."
app=("$HOUDINI_INSTALL_DIR"/Houdini\ Indie\ *.app/Contents/MacOS/hindie)
unset HFS  # Houdini finds itself, as when it starts from the Finder
limit 230 "${app[0]}" -foreground > console.log 2>&1 || status=$?
cat result.tsv; grep -hoE "Executing an? [a-z]+ render|making the GPU programs|Rendering with native Metal|Native Metal finished|cannot draw[^:]*: .{0,90}" console.log hydra.log | sort | uniq -c || true; echo "exit $status, crash logs: $(ls tmp | grep -ci crash)"
[ $status = 0 ] && grep -q FINISHED result.tsv && ! grep -q FAIL result.tsv && [ "$(ls tmp | grep -ci crash)" = 0 ]
