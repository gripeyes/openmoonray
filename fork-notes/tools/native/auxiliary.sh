#!/bin/bash
# Test both odd buffers in fresh husk processes. Never let a fixture write to its source folder.
set -eo pipefail
source "$(dirname "$0")/env.sh"
free_or_stop
export HDMOONRAY_INFO=1 OIIO_THREADS=4
use_houdini "${MODE:-vectorized}"
mkdir -p "$WORK/aux"
cd "$WORK/aux"
for name in alpha_aux beauty_aux; do
    src="${FIXTURES:-/Applications/MoonRay/runtime-fixtures/moonray_rendervars}/$name.usda"
    sed -E "s|token productName = .*|token productName = \"$name.exr\"|" "$src" > "$name.usda"
    grep -Fq "token productName = \"$name.exr\"" "$name.usda"
    for ((i=1;i<=${COUNT:-20};++i)); do
        free_or_stop
        base="$name-${MODE:-vectorized}-$i"
        rm -f "$name.exr"
        limit 60 "$HFS/bin/husk" -R "$(renderer direct)" -s /Render/Settings -o "$name.exr" "$name.usda" > "$base.log" 2>&1
        ! grep -Ei 'fatal:|fatal error|render failed|segmentation fault|aborted|cannot draw|Native Metal stopped' "$base.log" || exit 1
        if [ "$MODE" = metal ]; then grep -q 'Native Metal finished in' "$base.log"; fi
        oiiotool --info -v --stats "$name.exr" > "$base.stats"
        if [ "$name" = beauty_aux ]; then
            grep -q 'channel list: R, G, B$' "$base.stats"
        else
            grep -q 'channel list: alpha_aux.Z$' "$base.stats"
        fi
        # These fixtures use uniform sampling. No adaptive odd samples exist.
        grep -q '| [*]*sampling_mode .* = 0--uniform' "$base.log"
        awk '/Stats (Min|Max):/ {seen++; for(i=3;i<NF;i++) if($i+0 != 0) exit 1} END{if(seen!=2) exit 1}' "$base.stats"
        awk '/Stats (Nan|Inf)Count:/ {seen++; for(i=3;i<=NF;i++) if($i+0) exit 1} END{if(!seen) exit 1}' "$base.stats"
        mv "$name.exr" "$base.exr"
        echo "$base passed"
    done
done
