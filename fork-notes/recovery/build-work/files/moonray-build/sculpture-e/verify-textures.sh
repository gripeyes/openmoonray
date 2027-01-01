#!/bin/bash
set -euo pipefail
probe=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
root=$(cd "$probe/.." && pwd -P)
stage="$root/install"
unset DYLD_LIBRARY_PATH DYLD_INSERT_LIBRARIES DYLD_FALLBACK_LIBRARY_PATH
export RDL2_DSO_PATH="$stage/rdl2dso" MOONRAY_CLASS_PATH="$stage/shader_json" REZ_MOONRAY_ROOT="$stage" OIIO_THREADS=2
cd "$probe"
for mode in scalar vectorized xpu; do
    for image in source mipmapped; do
        "$stage/bin/moonray" -threads 4 -exec_mode "$mode" -in "$image.rdla" -out "$image-$mode.exr" >"$image-$mode.log" 2>&1
    done
    grep -m 1 'OIIO could not sample texture.*Stone_basecolor.1001.png.*tiled, mipmapped .tx' "source-$mode.log"
    if grep -q 'OIIO could not sample texture' "mipmapped-$mode.log"; then exit 1; fi
done
