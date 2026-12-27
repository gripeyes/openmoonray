#!/bin/bash
# Run only the compiled command-line client and its local execComp child.
set -euo pipefail

client=$(cd "$(dirname "$1")" && pwd -P)/$(basename "$1")
overlay=$(cd "$2" && pwd -P)
scenario=$3
install_prefix=${MOONRAY_TEST_PREFIX:-/Applications/MoonRay/installs/openmoonray}
repo=$(cd "$(dirname "$0")/../../.." && pwd -P)
fixture="$repo/fork-notes/build-01/smoke-native.rdla"

cd "$(dirname "$client")"
free_kib=$(df -Pk . | awk 'NR==2 {print $4}')
if (( free_kib < 10 * 1024 * 1024 )); then
    echo 'At least 10 GiB of free disk is required.' >&2
    exit 1
fi

export PATH="$install_prefix/bin:$PATH"
export ARRAS_SESSION_PATH="$install_prefix/sessions"
export RDL2_DSO_PATH="$install_prefix/rdl2dso"
export REZ_MOONRAY_ROOT="$install_prefix"
export OIIO_THREADS=1
export TMPDIR="$PWD"
# This private path contains patched runtime libraries for the test process.
export DYLD_LIBRARY_PATH="$overlay"
unset DYLD_INSERT_LIBRARIES DYLD_FALLBACK_LIBRARY_PATH MOONRAY_VIEWPORT_TRACE HDM_LOG_FILE
exec "$client" "$fixture" "$scenario"
