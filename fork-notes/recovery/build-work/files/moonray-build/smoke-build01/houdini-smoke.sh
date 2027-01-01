#!/bin/bash
set -euo pipefail
prefix="${1:?staged prefix}"
out="${2:?fresh output directory}"
export HOUDINI_INSTALL_DIR=/Applications/Houdini/Houdini22.0.508
source_dir=/Applications/MoonRay/source/openmoonray-v2026.51.0
exec /bin/bash "$source_dir/building/scripts/smoke-test-houdini.sh" "$prefix" "$out" scalar vectorized xpu
