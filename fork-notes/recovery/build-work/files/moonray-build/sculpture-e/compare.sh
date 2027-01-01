#!/bin/bash
set -euo pipefail
out=$(cd "${1:?gallery result directory}" && pwd -P)
tool=$(command -v oiiotool)
cd "$out"
labels=(installed-scalar new-scalar new-vector new-gpu)
for name in "${labels[@]}"; do
    "$tool" --threads 2 "$name.exr" --ch R,G,B --colorconvert linear sRGB -d uint8 -o "$name.png"
    "$tool" --threads 2 "$name.exr" --ch R,G,B --stats >"$name.stats"
done
"$tool" --threads 2 installed-scalar.png new-scalar.png new-vector.png new-gpu.png \
    --mosaic:pad=6 2x2 -d uint8 -o comparison.png
pairs=(installed-scalar:new-scalar new-scalar:new-vector new-vector:new-gpu)
for pair in "${pairs[@]}"; do
    left="${pair%:*}"; right="${pair#*:}"
    diff="$left--$right"
    "$tool" --threads 2 "$left.exr" "$right.exr" --sub --abs --ch R,G,B --stats >"$diff.stats"
    "$tool" --threads 2 "$left.exr" "$right.exr" --sub --abs --ch R,G,B --mulc 10 \
        --colorconvert linear sRGB --resize 480x270 -d uint8 -o "$diff.png"
done
"$tool" --threads 2 installed-scalar--new-scalar.png new-scalar--new-vector.png new-vector--new-gpu.png \
    --mosaic:pad=6 3x1 -d uint8 -o differences.png
