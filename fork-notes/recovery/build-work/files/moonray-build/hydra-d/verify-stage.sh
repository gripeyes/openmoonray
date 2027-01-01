#!/bin/bash
set -euo pipefail
probe=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
root=$(cd "$probe/.." && pwd -P)
run="$root/ui-build01/hou.sh"
src="$root/src/testdata/sphere.usd"
export HDMOONRAY_THREADS=4 HDMOONRAY_LOCAL_RESERVED_CORES=4 HDMOONRAY_EXEC_MODE=scalar
export OIIO_THREADS=2 OMP_NUM_THREADS=2
bash "$run" hython "$probe/rendervars-husk.py" "$src" "$probe/hda-aov-staged.usda" >"$probe/hda-aov-staged.log" 2>&1
for case in denoise-on denoise-off blur-off; do
    denoise=0
    blur=1
    [[ "$case" == "denoise-on" ]] && denoise=1
    [[ "$case" == "blur-off" ]] && blur=0
    HDMOONRAY_ENABLE_DENOISE=$denoise HDMOONRAY_ENABLE_DENOISE_OIDN=0 HDMOONRAY_ENABLE_MOTION_BLUR=$blur \
        bash "$run" husk -R HdMoonrayRendererPlugin -j 4 -f 1 -n 1 -o "$probe/$case.exr" \
        "$probe/hda-aov-staged.usda" >"$probe/$case.log" 2>&1
    test -s "$probe/$case.exr"
    grep -E 'Render time |Total time |Cannot transform|Denoiser:' "$probe/$case.log" | tail -6
done
