#!/bin/bash
# precompile_gpu.sh [prefix] : makes the GPU programs that ordinary scenes need, so that nobody waits for them.
# Run once after an installation and after a macOS update. They are kept in ~/Library/Caches/MoonRay.
# Another scene reuses them when it needs no feature that they lack.
set -eo pipefail
tools=$(cd "$(dirname "$0")" && pwd -P); prefix=${1:-/Applications/MoonRay/installs/openmoonray}
keys=${KEYS:-$(python3 "$tools/native/features.py" "$tools/../../moonray/moonray/lib/rendering/rt/gpu/metal/native/NativeTypes.h")}
work=$(mktemp -d); trap 'rm -rf "$work"' EXIT
cat > "$work/scene.rdla" <<'S'
SceneVariables { ["image_width"] = 16, ["image_height"] = 16, ["pixel_samples"] = 1, ["camera"] = PerspectiveCamera("c") {},
    ["layer"] = Layer("l"), }
b = SphereGeometry("s") { ["node_xform"] = translate(0, 0, -5), ["radius"] = 1 }
g = GeometrySet("g") { b }
e = RectLight("e") { ["node_xform"] = translate(0, 0, 3) }
Layer("l") { {b, "", DwaBaseMaterial("m") {}, LightSet("ls") { e }} }
S
source "$prefix/scripts/setup.sh" >/dev/null 2>&1; export RDL2_DSO_PATH=$prefix/rdl2dso
MOONRAY_NATIVE_PRECOMPILE=$keys "$prefix/bin/moonray" -info -exec_mode metal -in "$work/scene.rdla" -out "$work/o.exr" > "$work/log" 2>&1 || { tail -5 "$work/log"; exit 1; }
grep -oE 'GPU programs [0-9]+ (ready|failed) after .*|cannot draw .*' "$work/log" || { echo "Nothing was made"; tail -5 "$work/log"; exit 1; }
