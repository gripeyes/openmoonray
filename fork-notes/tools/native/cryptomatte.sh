#!/bin/bash
# cryptomatte.sh : one Cryptomatte picture per mode through husk and the direct renderer, then coverage per object
source "$(dirname "$0")/env.sh"; free_or_stop; cp "$NATIVE_TOOLS"/live/*.usda "$WORK"; cd "$WORK"
for m in vectorized metal; do
    (use_houdini $m; limit 90 "$HFS/bin/husk" -R $(renderer direct) -s /Render/rs -o cr-$m.exr crypto.usda > cr-$m.log 2>&1; echo "$m exit $?")
done
python3 "$NATIVE_TOOLS/cryptomatte.py"
(use_houdini metal; limit 90 "$HFS/bin/husk" -R $(renderer direct) -s /Render/rs -o deep-flat.exr deep.usda > deep.log 2>&1; echo "deep exit $?")
oiiotool --info -v deep.exr 2>&1 | grep -iE 'deep|channel list' | head -3
