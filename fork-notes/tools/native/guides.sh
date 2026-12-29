#!/bin/bash
# Keep the guide AOVs identical and change only which guides Direct passes to OIDN.
set -eo pipefail
source "$(dirname "$0")/env.sh"
free_or_stop
export HDMOONRAY_INFO=1 OIDN_VERBOSE=2 OIDN_NUM_THREADS=4 OIIO_THREADS=4
mode=${MODE:-vectorized}
use_houdini "$mode"
cp "$NATIVE_TOOLS"/live/{native,crypto,guides}.usda "$WORK/"
mkdir -p "$WORK/guides-$mode"
cd "$WORK/guides-$mode"
for kind in plain beauty albedo both; do
    export HDMOONRAY_ENABLE_DENOISE_OIDN=0 HDMOONRAY_DENOISE_ALBEDO_GUIDING=0 HDMOONRAY_DENOISE_NORMAL_GUIDING=0
    case "$kind" in
        beauty|albedo|both) export HDMOONRAY_ENABLE_DENOISE_OIDN=1 ;;
    esac
    case "$kind" in
        albedo|both) export HDMOONRAY_DENOISE_ALBEDO_GUIDING=1 ;;
    esac
    if [ "$kind" = both ]; then export HDMOONRAY_DENOISE_NORMAL_GUIDING=1; fi
    free_or_stop
    stem=guide-$kind
    rm -f "$stem.exr"
    limit 90 "$HFS/bin/husk" -R "$(renderer direct)" -s /Render/rs -o "$stem.exr" ../guides.usda > "$stem.log" 2>&1
    test -s "$stem.exr"
    if [ "$mode" = metal ]; then
        grep -q 'Native Metal finished in' "$stem.log"
        if grep -Ei 'cannot draw|falling back|Native Metal stopped' "$stem.log"; then exit 1; fi
    fi
    if grep -Ei 'Denoising failed|Error: |render failed|aborted' "$stem.log"; then exit 1; fi
    oiiotool --info -v --stats "$stem.exr" > "$stem.stats"
    grep 'channel list' "$stem.stats"
done
if grep -q '^Inputs:' guide-plain.log; then exit 1; fi
grep -Eq '^Inputs: hdr:f3 *$' guide-beauty.log
grep -Eq '^Inputs: hdr:f3 alb:f3 *$' guide-albedo.log
grep -Eq '^Inputs: hdr:f3 alb:f3 nrm:f3 *$' guide-both.log
for kind in beauty albedo both; do
    grep -q 'Open Image Denoise 2.5.1' "guide-$kind.log"
    oiiotool --fail 0 guide-plain.exr --ch A "guide-$kind.exr" --ch A --diff
done
