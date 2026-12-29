#!/bin/bash
# cryptomatte.sh : one Cryptomatte picture per mode through husk and the direct renderer, then coverage per object
set -eo pipefail
export HDMOONRAY_INFO=1
source "$(dirname "$0")/env.sh"; free_or_stop; cp "$NATIVE_TOOLS"/live/*.usda "$WORK"; cd "$WORK"
for m in vectorized metal; do
    rm -f "cr-$m.exr"
    (use_houdini $m; limit 90 "$HFS/bin/husk" -R $(renderer direct) -s /Render/rs -o cr-$m.exr crypto.usda > cr-$m.log 2>&1; echo "$m exit $?")
    test -s "cr-$m.exr"
done
if grep -Ei 'cannot draw|Native Metal stopped|falling back to CPU' cr-metal.log; then exit 1; fi
grep -q 'Native Metal finished in' cr-metal.log || { echo "No native completion recorded"; exit 1; }
python3 "$NATIVE_TOOLS/cryptomatte.py"
# Deep is a CPU routing test until native deep transport is implemented.
rm -f deep.exr deep-flat.exr
(use_houdini vectorized; limit 90 "$HFS/bin/husk" -R $(renderer direct) -s /Render/rs -o deep-flat.exr deep.usda > deep.log 2>&1; echo "deep exit $?")
test -s deep.exr
oiiotool --info -v deep.exr | grep -i 'deep .*openexr'
