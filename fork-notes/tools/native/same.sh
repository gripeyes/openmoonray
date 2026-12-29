#!/bin/bash
# Compare CPU pictures across two installs. Keep evidence for each scene and mode.
set -eo pipefail
source "$(dirname "$0")/env.sh"
free_or_stop
cd "$WORK/scenes"
other=$1; shift
[ "$#" -gt 0 ] && [ ! "$other" -ef "$INST" ] || exit 2
for s in "$@"; do
    for m in scalar vectorized; do
        base="$WORK/same-$s-$m"
        for I in "$other" "$INST"; do
            tag=old; if [ "$I" = "$INST" ]; then tag=new; fi
            (use_moonray "$I"
             python3 "$NATIVE_TOOLS/provenance.py" run --timeout 90 "$base-$tag" "$s.rdla" "$m" \
                "$I/bin/moonray" -scene_var pixel_samples 2)
        done
        tolerance=0; if [ "$m" = vectorized ]; then tolerance=0.03; fi
        echo "$s $m"
        oiiotool --fail "$tolerance" --failpercent 0 "$base-old.exr" "$base-new.exr" --diff
    done
done
