#!/bin/bash
# WORK=/path/to/scratch run.sh <timer|posted>
# Opens a visible Houdini Indie window for some seconds. Ask the owner first.
set -eo pipefail
case "$1" in timer|posted) ;; *) echo 'Usage: WORK=/path/to/scratch run.sh <timer|posted>' >&2; exit 2 ;; esac
: "${WORK:?set WORK to a scratch directory}"
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
source "$here/../../../tools/native/env.sh"
free_or_stop
WORK=$(cd "$WORK" && pwd -P)
export QUIT_MODE=$1
QUIT_RUN=$(mktemp -d "$WORK/quit-$1.XXXXXX")
export QUIT_RUN
mkdir -p "$QUIT_RUN/hpath/python3.13libs" "$QUIT_RUN/prefs/houdini22.0" "$QUIT_RUN/tmp"
cp "$here/uiready.py" "$QUIT_RUN/hpath/python3.13libs/"
unset DYLD_LIBRARY_PATH DYLD_FALLBACK_LIBRARY_PATH PXR_PLUGINPATH_NAME PXR_PLUGIN_PATH PYTHONPATH HOUDINI_PACKAGE_DIR
export HOUDINI_USER_PREF_DIR="$QUIT_RUN/prefs/houdini__HVER__" HOUDINI_PATH="$QUIT_RUN/hpath:&"
# Keeps Houdini's crash log with the run. The one of trial 16 was lost from /tmp.
export HOUDINI_TEMP_DIR="$QUIT_RUN/tmp" TMPDIR="$QUIT_RUN/tmp" HOUDINI_MAXTHREADS=4
cd "$QUIT_RUN"
status=0
limit 90 "$HOUDINI_INSTALL_DIR"/Houdini\ Indie\ *.app/Contents/MacOS/hindie -foreground >console.log 2>&1 || status=$?
printf 'EXIT %s\n' "$status" | tee exit.txt
echo "$QUIT_RUN"
if grep -q 'quit requested' quit.log 2>/dev/null; then cat quit.log; else echo 'QUIT NEVER REACHED: this run does not count'; status=1; fi
cat tmp/crash*_log.txt 2>/dev/null | head -30 || true
exit "$status"
