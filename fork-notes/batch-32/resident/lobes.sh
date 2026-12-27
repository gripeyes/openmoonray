#!/bin/sh
set -eu
cd "$(dirname "$0")"

if [ -z "${ISPC:-}" ]; then
    ISPC=$(command -v ispc || true)
    ISPC=${ISPC:-/Applications/MoonRay/installs/bin/ispc}
fi
python3 gen.py lobes.ispc
"$ISPC" --arch=aarch64 --target=neon-i32x4 --target-os=macos -O2 --wno-perf \
    lobes.ispc -h lobes_ispc.h -o lobes_ispc.o
"${CXX:-clang++}" -std=c++17 -O3 lobes.cc lobes_ispc.o -o lobes
